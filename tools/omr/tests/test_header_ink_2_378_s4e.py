"""ROADMAP 2.378 stage 4e -- with `OMR_HEADER_OWN_INK` the start of a staff is read in the order it is printed: the clef, then the key signature, then the time signature (STAGED GATHER).

The rule as a musician says it: the key signature is the run of flats or sharps right after the clef and it ends where that run ends -- it never needs to know where the time signature
is; the time signature is the numbers (or C / cut C) after the key, read from the ink the clef and the key have left. NEVER: a key accidental taken from the time signature's ink; a
time signature read from key-accidental ink (the detector draws `timeSig*` boxes on key flats); a time signature's own ink set aside as if it were the key's.

Real-pixel controls (`benchmarks/claim-order-2026-12/stage4e_fixtures.py` -> `data_header_ink_2_378_s4e.npz`), each SEEN FAILING by a planted fault in the same test:
  * `p3_s0_key_c`         Brahms p3 staff 0: treble clef, three flats, then a printed common-time C. The key run, with NO meter edge, is the three flats and not the C; the C keeps every
                          pixel of its own ink when the key's ink is set aside.
  * `p3_s13_ts_on_flats`  Brahms p3 staff 13: the detector's `timeSig1` box stands ON the second flat. With the key's ink set aside the box holds almost nothing.
The order itself (the call sequence, the claim-order data, the replay's order) is tested on the code, with planted faults.
"""
from __future__ import annotations

import json
import pathlib
import types

import numpy as np
import pytest

from tools.omr.staged import claim_order as CO
from tools.omr.staged import claim_order_replay as RP
from tools.omr.staged import header_ink as HI
from tools.omr.staged import key_object as KO
from tools.omr.staged import meter_object as MO
from tools.omr.staged import page_strokes as PS

DATA = pathlib.Path(__file__).with_name("data_header_ink_2_378_s4e.npz")


def _case(case: str):
    """`(page-map stand-in, meta, raw raster)` of a case, the page's own pixels in page coordinates (0 = ink; the raw raster keeps its staff lines)."""
    z = np.load(DATA)
    meta = json.loads(str(z["meta"]))[case]
    x0, y0, x1, y1 = meta["rect"]
    h, w = y1 - y0, x1 - x0
    H, W = y1 + 5, x1 + 5

    def put(name):
        a = np.full((H, W), 255, np.uint8)
        a[y0:y1, x0:x1][np.unpackbits(z["%s/%s" % (case, name)])[: h * w].reshape(h, w).astype(bool)] = 0
        return a

    canvas, raw = put("canvas"), put("raw")
    bits = np.zeros((H, W), np.uint8)
    bits[y0:y1, x0:x1] = z["%s/bits" % case]
    masks = []
    for j, m in enumerate(meta["masks"]):
        mh, mw = m["shape"]
        masks.append((np.unpackbits(z["%s/mask_%d" % (case, j)])[: mh * mw].reshape(mh, mw).astype(bool), m["mx"], m["my"]))
    rules = [dict(rows_y=np.array(r["rows_y"], np.int32), xc=np.array(r["xc"], np.int32), rule_width_px=r["rule_width_px"],
                  ys=np.array(r["ys"], np.int32), xs=np.array(r["xs"], np.int32)) for r in meta["rules"]]
    st = PS.StructureLayer(bits, rules, int(((bits & PS.STAFF_LINE_BIT) > 0).sum()), int(((bits & PS.BARLINE_BIT) > 0).sum()))
    strokes = [types.SimpleNamespace(box=tuple(s["box"]), kind=s["kind"], end_steps=s.get("end_steps"), length_sp=s.get("length_sp")) for s in meta["strokes"]]
    pm = types.SimpleNamespace(assembly=types.SimpleNamespace(canvas=canvas), structure=st, masks=masks, scale=meta["scale"], sp=meta["sp"], strokes=strokes)
    return pm, meta, raw


def _pieces(res):
    return [[round(q[k]) for k in ("x0", "y0", "x1", "y1")] for q in res["pieces"]]


class TestTheKeyRunEndsWhereItsRunEnds:
    """Brahms p3 staff 0. The window the flag gives the key object is the clef's edge plus `WINDOW_REACH_SPACES`: no meter edge."""

    def _run(self, kb=None, reach=None):
        pm, meta, raw = _case("p3_s0_key_c")
        sp, xs = meta["sp_staff"], meta["clef_right"]
        hi = xs + (reach if reach is not None else KO.WINDOW_REACH_SPACES) * sp
        return KO.staff_run(raw, meta["lines"], sp, xs, hi, kb if kb is not None else meta["key_boxes"], clef=meta["clef_kind"]), meta, pm

    def test_the_run_is_the_three_flats_and_the_c_is_not_in_it(self):
        res, meta, pm = self._run()
        assert len(res["pieces"]) == 3
        assert max(q["x1"] for q in res["pieces"]) < 900                          # the last flat ends at 885
        band = (slice(int(meta["lines"][0] - meta["sp_staff"]), int(meta["lines"][4] + meta["sp_staff"])), slice(945, 1000))
        assert int((pm.assembly.canvas[band] == 0).sum()) > 500                   # the C is there, inside the window the key reads (it is not out of reach)
        assert 945 < meta["clef_right"] + KO.WINDOW_REACH_SPACES * meta["sp_staff"]

    def test_the_run_stays_three_with_a_wider_window_too(self):
        res, _m, _p = self._run(reach=16.0)
        assert len(res["pieces"]) == 3

    def test_the_control_fails_when_both_stops_are_taken_away(self, monkeypatch):
        """PLANTED: a detector `key*` box on the C's ink, the run gap widened to 4 spaces AND the fixed-order stem chain (`OMR_KEY_OBJECT_COUNTS_FLATS`, 2.302) switched off: the C is
        taken into the run. The run ends by TWO things that need no meter: the gap to the next piece (`RUN_GAP_SPACES`) and the flats' fixed order (the stems chain).
        With only the gap widened the stems chain still ends it at three."""
        pm, meta, raw = _case("p3_s0_key_c")
        top = int(meta["lines"][0] - 2 * meta["sp_staff"])
        ys, xs = np.nonzero(pm.assembly.canvas[top:int(meta["lines"][4]), 945:1000] == 0)
        c_box = [945 + float(xs.min()), top + float(ys.min()), 945 + float(xs.max()), top + float(ys.max())]
        kb = list(meta["key_boxes"]) + [c_box]
        real, _m, _p = self._run(kb=kb)
        assert len(real["pieces"]) == 3                                           # with the real gap (2 spaces) the C is out
        old = KO.RUN_GAP_SPACES
        try:
            KO.RUN_GAP_SPACES = 4.0
            gap_only, _m, _p = self._run(kb=kb)
            monkeypatch.setenv(KO.ENV_COUNTS_FLATS if hasattr(KO, "ENV_COUNTS_FLATS") else "OMR_KEY_OBJECT_COUNTS_FLATS", "0")
            planted, _m, _p = self._run(kb=kb)
        finally:
            KO.RUN_GAP_SPACES = old
        assert len(gap_only["pieces"]) == 3
        assert len(planted["pieces"]) > 3 and any(q["x0"] >= 945 for q in planted["pieces"])      # the C (and what follows it) is in the run


class TestTheTimeSignatureKeepsItsOwnInkAndNothingOfTheKeys:
    def _set_aside(self, case, rect_override=None):
        pm, meta, raw = _case(case)
        rect = rect_override or meta["rows"][0]["rect"]
        named = HI.own_strokes(pm, rect, HI.OWNER_KEY)["named"]
        ly, sp = meta["lines"], meta["sp_staff"]
        win = (int(rect[0]) - 20, int(ly[0] - 1.5 * sp), int(max(rect[2], meta["rect"][2] - 10)), int(ly[4] + 1.5 * sp))
        out = raw.copy()
        n = HI.left_in_window(out, pm, win, named)
        return pm, meta, raw, out, named, n

    def test_a_real_printed_c_keeps_every_pixel_of_its_own_ink_and_the_flats_go(self):
        pm, meta, raw, out, named, n = self._set_aside("p3_s0_key_c")
        sp, ly = meta["sp_staff"], meta["lines"]
        band = (slice(int(ly[0] - sp), int(ly[4] + sp)), slice(945, 1000))
        assert int((raw[band] == 0).sum()) > 500
        assert (out[band] == 0).sum() == (raw[band] == 0).sum()                  # the C: not one pixel set aside
        flats = (slice(int(ly[0] - sp), int(ly[4] + sp)), slice(790, 890))
        assert (out[flats] == 0).sum() < 0.5 * (raw[flats] == 0).sum()             # the three flats are set aside for the reader after them
        assert n > 1000

    def test_the_control_fails_when_the_keys_rectangle_is_drawn_over_the_c(self):
        """PLANTED: the key claim rectangle 170 px too wide (it reaches the C): the C's strokes are named by the key and set aside, so the time signature reader would never see them."""
        meta = _case("p3_s0_key_c")[1]
        r = list(meta["rows"][0]["rect"])
        wide = [r[0], r[1], 1100.0, r[3]]
        pm, meta, raw, out, named, n = self._set_aside("p3_s0_key_c", rect_override=wide)
        sp, ly = meta["sp_staff"], meta["lines"]
        band = (slice(int(ly[0] - sp), int(ly[4] + sp)), slice(945, 1000))
        assert (out[band] == 0).sum() < (raw[band] == 0).sum()                    # the C is gone: the assertion above can fail

    def test_a_detector_time_signature_box_on_key_flats_holds_almost_nothing_once_the_key_is_set_aside(self):
        pm, meta, raw, out, named, n = self._set_aside("p3_s13_ts_on_flats")
        x0, y0, x1, y1 = (int(round(v)) for v in meta["timesig_boxes"][0]["box"])
        ly, sp = meta["lines"], meta["sp_staff"]
        thick = min(MO._line_thickness(raw, ly, x0 - 30, x1 + 30), 0.5 * sp)

        def ink(a):
            return int(MO._ink_without_bare_lines(a, ly, y0, y1, x0, x1, thick).sum())

        before, after = ink(raw), ink(out)
        assert before > 400                                                        # the box is on real ink: a flat's
        assert after < 0.1 * before                                                 # ... and it is the key's, so nothing is left for a time signature to be read from

    def test_the_control_fails_when_the_key_is_not_named(self):
        """PLANTED: the order of 4a/4c (the time signature read before the key, so no key ink to set aside): the box still holds the flat's ink."""
        pm, meta, raw = _case("p3_s13_ts_on_flats")
        ly, sp = meta["lines"], meta["sp_staff"]
        x0, y0, x1, y1 = (int(round(v)) for v in meta["timesig_boxes"][0]["box"])
        out = raw.copy()
        HI.left_in_window(out, pm, (700, int(ly[0] - 1.5 * sp), 1000, int(ly[4] + 1.5 * sp)), [])
        thick = min(MO._line_thickness(out, ly, x0 - 30, x1 + 30), 0.5 * sp)
        assert int(MO._ink_without_bare_lines(out, ly, y0, y1, x0, x1, thick).sum()) > 400

    def test_with_the_flag_the_time_signature_sets_the_clef_the_column_and_the_key_aside(self):
        assert set(HI.SET_ASIDE["gather_meter_object"]) == {HI.OWNER_CLEF, HI.OWNER_COLUMN, HI.OWNER_KEY}


class TestTheOrderIsOnTheCodeAndOnTheList:
    OWN = {"gather_clef_pagewide", "gather_claimed_register", "gather_key_signature_claim", "gather_key_object", "gather_clef_slot_claim", "gather_meter_object"}

    def test_off_the_time_signature_is_read_first_and_on_it_is_read_last(self):
        off = [n for n, _ in CO.gather_call_sequence(self.OWN)]
        on = [n for n, _ in CO.gather_call_sequence(self.OWN, own_ink=True)]
        assert off[0] == "gather_meter_object" and on[-1] == "gather_meter_object"
        assert off[1:] == on[:-1]                                                   # nothing else moved
        assert on.index("gather_clef_pagewide") < on.index("gather_key_object") < on.index("gather_meter_object")

    def test_the_claim_order_data_agrees_with_the_code_and_the_default_list_still_describes_today(self):
        assert not [k for k in CO.findings() if k.startswith("a2")]
        assert [c.name for c in CO.CLAIM_ORDER][4:7] == ["meter_object", "text_meter", "clef"]    # today: the time signature (2.707: its numerals where no box was drawn), then the clef
        assert CO.HEADER_ORDER_WITH[1][0] == "clef" and CO.HEADER_ORDER_WITH[1][-2:] == ("meter_object", "text_meter")

    def test_the_check_fails_when_the_list_puts_the_time_signature_before_the_key(self, monkeypatch):
        """PLANTED: HEADER_ORDER_WITH with the meter first."""
        flag, names, asks = CO.HEADER_ORDER_WITH
        monkeypatch.setattr(CO, "HEADER_ORDER_WITH", (flag, ("meter_object",) + tuple(n for n in names if n != "meter_object"), asks))
        assert "a2:order_with" in CO.findings()

    def test_the_check_fails_when_the_key_asks_a_claim_nothing_has_filed_yet(self, monkeypatch):
        """PLANTED: the key object asks for the time signature's claim with the flag ON, which is read after it."""
        flag, names, asks = CO.HEADER_ORDER_WITH
        monkeypatch.setattr(CO, "HEADER_ORDER_WITH", (flag, names, dict(asks, key_object=("clef", "meter"))))
        assert "a2:asks_with:key_object>meter" in CO.findings()

    def test_the_replay_reads_in_the_order_the_flag_gives(self, monkeypatch):
        monkeypatch.setenv(HI.ENV, "0")        # 2.378 landing: the default is ON since 2026-12-02; this test asserts the OFF arm
        off = RP.reader_order()
        monkeypatch.setenv(HI.ENV, "1")
        on = RP.reader_order()
        tail = ["gather_page_claims", "gather_text_word_echo_claims", "gather_page_arcs"]                       # stage 5: the word / bracket claims (2.707: and the echoed words') and the page arcs come after the header, flag or no flag
        assert off[-3:] == tail and on[-3:] == tail
        header_on = on[:-3]
        assert off[:3] == ["gather_barline_claim", "gather_meter_object", "gather_text_meter_claims"] and header_on[-2:] == ["gather_meter_object", "gather_text_meter_claims"] and on[0] == "gather_barline_claim"
        assert sorted(off) == sorted(on)
