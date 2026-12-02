"""ROADMAP 2.378 stage 4b -- the see-through structure layer (`page_strokes.StructureLayer`, `page_ledger.piece_ink` / `label_share`), STAGED GATHER, read by nothing.

Sean 2026-12-01: a staff line and a barline are seen first and LABEL their ink; where a clef, a sharp or a note runs into one, the overlap is the later mark's
and the line still stands. NEVER: the label is an owner; a mark gains more than the overlap itself.

The two controls are REAL pixels cut from the saved pages by `benchmarks/claim-order-2026-12/stage4b_fixtures.py` (`data_structure_layer_2_378_s4b.npz`):
  * Brahms p3 system 1 staff 3, the bass clef printed just before the first barline (Sean: "yes bass clef"; `out/print/clef-barline-2376/`);
  * Brahms p8, the detector's rest box `glyph/8/1/5/9/3` -- the manager's look: the barline's edge, not a rest.
Each is shown to FAIL where it should: with no structure layer on the page map (the planted fault) the clef gains nothing and the sliver's ink is not seen as
barline. The cut itself is checked on a small drawn page (an invariant of the carve, not a page rule).
"""
from __future__ import annotations

import json
import pathlib
import types

import numpy as np
import pytest

from tools.omr.staged import page_ledger as PL
from tools.omr.staged import page_strokes as PS

DATA = pathlib.Path(__file__).with_name("data_structure_layer_2_378_s4b.npz")


def _page_map(case: str, structure: bool = True):
    z = np.load(DATA)
    meta = json.loads(str(z["meta"]))[case]
    x0, y0, x1, y1 = meta["rect"]
    h, w = y1 - y0, x1 - x0
    H, W = y1 + 5, x1 + 5
    canvas = np.full((H, W), 255, np.uint8)
    ink = np.unpackbits(z["%s/canvas" % case])[: h * w].reshape(h, w).astype(bool)
    canvas[y0:y1, x0:x1][ink] = 0
    bits = np.zeros((H, W), np.uint8)
    bits[y0:y1, x0:x1] = z["%s/bits" % case]
    masks = []
    for m in meta["masks"]:
        mh, mw = m["shape"]
        arr = np.unpackbits(z["%s/mask_%d" % (case, m["ordinal"])])[: mh * mw].reshape(mh, mw).astype(bool)
        masks.append((arr, m["mx"], m["my"]))
    rules = [dict(rows_y=np.array(r["rows_y"], np.int32), xc=np.array(r["xc"], np.int32), rule_width_px=r["rule_width_px"],
                  ys=np.array(r["ys"], np.int32), xs=np.array(r["xs"], np.int32)) for r in meta["rules"]]
    st = PS.StructureLayer(bits, rules, int(((bits & PS.STAFF_LINE_BIT) > 0).sum()), int(((bits & PS.BARLINE_BIT) > 0).sum())) if structure else None
    pm = types.SimpleNamespace(assembly=types.SimpleNamespace(canvas=canvas), structure=st, masks=masks, scale=meta["scale"], sp=meta["sp"],
                               strokes=[])
    return pm, meta


class TestTheBassClefBeforeTheBarlineP3:
    """Brahms p3, system 1, staff 3: the clef's right-hand dots stand against the thin rule (page x 1963-1981 on these rows)."""

    def _clef(self, pm, meta):
        x0, y0, x1, y1 = meta["rect"]
        return (1895, 4765, 1990, 4885)

    def test_with_structure_the_clef_gains_the_overlap_and_only_the_overlap(self):
        pm, meta = _page_map("p3_bass_clef")
        rect = self._clef(pm, meta)
        without = PL.piece_ink(pm, None, rect, with_structure=False)
        with_ = PL.piece_ink(pm, None, rect, with_structure=True)
        assert without["given_back"].sum() == 0 and without["runs"] == []
        gained = with_["ink"] & ~without["ink"]
        assert gained.sum() > 0                                    # the clef's ink with the overlap is bigger
        assert (gained == with_["given_back"]).all()               # ... by exactly what was given back
        assert (with_["ink"] & without["ink"]).sum() == without["ink"].sum()   # nothing the clef already held is taken
        # every pixel given back is the barline's label (the carve's own pixel), never a staff line or paper
        ox, oy = with_["origin"]
        ys, xs = np.nonzero(with_["given_back"])
        assert ((pm.structure.bits[ys + oy, xs + ox] & PS.BARLINE_BIT) > 0).all()
        assert [r["kind"] for r in with_["runs"]] == ["barline"] and with_["runs"][0]["px"] == int(with_["given_back"].sum())

    def test_a_mark_gains_no_more_than_the_overlap_the_rule_stays_whole_on_the_page(self):
        pm, meta = _page_map("p3_bass_clef")
        rect = self._clef(pm, meta)
        with_ = PL.piece_ink(pm, None, rect, with_structure=True)
        rule = meta["rules"][0]
        share = PL.label_share(pm, rect)
        # the label layer itself is untouched by asking for the overlap: the rule's labelled pixels are all still labelled
        assert share["barline"] >= with_["given_back"].sum() > 0
        assert share["barline"] == int(((pm.structure.bits[rect[1]:rect[3], rect[0]:rect[2]] & PS.BARLINE_BIT) > 0).sum())
        # far fewer than the rule's own run: the clef did not take the barline
        assert with_["given_back"].sum() < 0.1 * share["barline"] and rule["xc"]

    def test_the_control_fails_with_no_structure_layer_the_planted_fault(self):
        pm, meta = _page_map("p3_bass_clef", structure=False)
        got = PL.piece_ink(pm, None, self._clef(pm, meta), with_structure=True)
        assert got["given_back"].sum() == 0 and got["runs"] == []          # the same call gives the clef nothing: the assertion above can fail
        assert PL.label_share(pm, self._clef(pm, meta))["barline"] == 0


class TestTheSliverOnTheBarlinesEdgeP8:
    """Brahms p8, `glyph/8/1/5/9/3`: box [4429.2, 5464.9, 4437.8, 5504.8] page px; almost all its ink is the barline's."""
    BOX = (4429.2, 5464.9, 4437.8, 5504.8)

    def test_almost_all_of_the_boxs_ink_is_labelled_barline(self):
        pm, _meta = _page_map("p8_sliver")
        s = PL.label_share(pm, self.BOX)
        assert s["total"] > 100
        assert s["barline"] / s["total"] >= 0.8, s
        assert len(s["barline_rules"]) == 1

    def test_the_control_fails_on_a_box_that_is_not_on_a_rule(self):
        pm, _meta = _page_map("p8_sliver")
        x0, y0, x1, y1 = self.BOX
        s = PL.label_share(pm, (x0 - 60, y0, x1 - 60, y1))                  # the same box 60 px to the left: paper, not the rule
        assert s["barline"] == 0
        assert PL.label_share(_page_map("p8_sliver", structure=False)[0], self.BOX)["barline"] == 0

    def test_no_piece_ink_is_given_back_to_a_rect_with_no_piece_against_the_rule(self):
        pm, _meta = _page_map("p8_sliver")
        got = PL.piece_ink(pm, None, self.BOX, with_structure=True)
        # whatever pieces stand there, the rule is never handed whole to one that only lies near it
        assert got["given_back"].sum() < 0.5 * PL.label_share(pm, self.BOX)["barline"]


class TestTheCutKeepsWhatItTook:
    """`carve_columns(removed=...)`: the removed pixels are returned beside the unchanged cut (a drawn page: an invariant, not a page rule)."""

    def _page(self):
        c = np.full((120, 200), 255, np.uint8)
        c[10:110, 100:104] = 0                                              # the rule, 4 px wide
        c[50:60, 90:100] = 0                                                # a head touching it on the left
        return c

    def test_the_canvas_and_the_rules_are_the_same_with_and_without_removed(self):
        col = [dict(system=0, slope=0.0, intercept=101.5, y0=10, y1=110)]
        a, b = self._page(), self._page()
        out_a = PS.carve_columns(a, col, 10.0)
        took: list = []
        out_b = PS.carve_columns(b, col, 10.0, took)
        assert (a == b).all() and out_a == out_b and len(took) == len(out_b) == 1
        orig = self._page()
        assert ((orig == 0).sum() == (a == 0).sum() + took[0]["ys"].size)   # carved + left = all the ink
        assert (orig[took[0]["ys"], took[0]["xs"]] == 0).all() and (a[took[0]["ys"], took[0]["xs"]] == 255).all()

    def test_the_head_beside_the_rule_gets_its_pad_pixels_back_and_the_rule_is_not_theirs(self):
        col = [dict(system=0, slope=0.0, intercept=101.5, y0=10, y1=110)]
        canvas = self._page()
        took: list = []
        PS.carve_columns(canvas, col, 10.0, took)
        raw = types.SimpleNamespace(page=types.SimpleNamespace(binary=self._page()), staves=[])
        st = PS.build_structure(raw, canvas, took)
        assert st.barline_px == took[0]["ys"].size
        pm = types.SimpleNamespace(assembly=types.SimpleNamespace(canvas=canvas), structure=st, masks=[], scale=1.0, sp=10.0, strokes=[])
        # a piece = the head, as one reduced-frame mask on the drawn page (scale 1: the mask is the page's own pixels)
        head = np.zeros((10, 10), bool)
        head[:, :] = True
        pm.masks = [(head, 90, 50)]
        no = PL.piece_ink(pm, [0], (80, 40, 120, 70), with_structure=False)
        yes = PL.piece_ink(pm, [0], (80, 40, 120, 70), with_structure=True)
        gained = int((yes["ink"] & ~no["ink"]).sum())
        assert 0 < gained < 10 * 4                                           # the pad pixels beside it, never the rule's whole width
        assert int(((st.bits & PS.BARLINE_BIT) > 0).sum()) == took[0]["ys"].size   # the label layer still holds the whole rule


class TestTheReplaysPureParts:
    """`claim_order_replay`: the order the header readers are called in, and the row comparison/merge (drawn rows; the page controls are in the FINDINGS)."""

    def test_the_readers_are_called_in_claim_orders_order(self, monkeypatch):
        from tools.omr.staged import header_ink as HI
        monkeypatch.setenv(HI.ENV, "0")        # 2.378 landing: the default is ON since 2026-12-02; this test asserts the OFF arm
        from tools.omr.staged import claim_order as CO
        from tools.omr.staged import claim_order_replay as RP
        order = RP.reader_order()
        assert sorted(order) == sorted(RP.REREAD)
        assert order == list(dict.fromkeys(c.reader for c in CO.CLAIM_ORDER if c.reader in RP.REREAD))       # the word and bracket claimants share one reader: called once

    def _row(self, i, x, owner="clef"):
        return {"id": "obs:%d" % i, "subject": "staff/1/0/0", "quantity": "claimed_area", "value": "k", "reader": "cv_claimed_register", "frame": "page",
                "score": None, "detail": {"owner": owner, "x": x, "owner_row": "obs:1"}, "basis": []}

    def test_equal_rows_are_equal_whatever_the_ids_and_a_changed_value_is_reported(self):
        from tools.omr.staged import claim_order_replay as RP
        old = {"observations": [self._row(3, 10)], "abstentions": []}
        same = RP._compare([("cv_claimed_register", "claimed_area", "clef")], old, [self._row(90, 10)])
        assert same["all_equal"]
        diff = RP._compare([("cv_claimed_register", "claimed_area", "clef")], old, [self._row(90, 11)])     # the planted change: the control can fail
        assert not diff["all_equal"] and diff["pairs"]["cv_claimed_register:claimed_area:clef"]["first_differences"][0]["diff"][0][0] == "/detail/x"

    def test_a_reread_that_changes_nothing_gives_back_the_saved_rows_with_their_own_ids(self):
        from tools.omr.staged import claim_order_replay as RP
        from tools.omr.staged.review import rerun as RR
        other = self._row(1, 5, "bracket")
        old_row = self._row(3, 10)
        keep = {"observations": [other], "abstentions": []}
        rec = {"observations": [other, old_row], "abstentions": []}
        fresh = {"observations": [dict(other), self._row(2, 10)], "abstentions": []}
        out, info = RP._merge(rec, keep, {"observations": [old_row], "abstentions": []}, fresh, {"obs:1": "obs:1"}, RR)
        assert [r["id"] for r in out["observations"]] == ["obs:1", "obs:3"] and info["verbatim"] == 1 and info["new_ids"] == 0
        fresh["observations"][1] = self._row(2, 99)                                                    # a changed row is the fresh one, numbered after every saved id
        out, info = RP._merge(rec, keep, {"observations": [old_row], "abstentions": []}, fresh, {"obs:1": "obs:1"}, RR)
        assert info["new_ids"] == 1 and out["observations"][-1]["id"] == "obs:4" and out["observations"][-1]["detail"]["x"] == 99
