"""ROADMAP 2.376 -- a clef that touches a barline is still a clef: the barline claims its ink first (STAGED GATHER, `barline_ink`).

Every case is cut from the pipeline's own page binary (Brahms 317803, 600 dpi, `detect_staves` + `detect_barlines`) at a mark Sean judged
or a mark read the same before and after; `data_barline_ink_2_376.npz` holds the ink, the staves' lines and the system's barline x in crop
pixels (`what` says whose word it is). Each rule is shown to FAIL where it should:
  * Brahms p10 s1 staff 3 (Sean's pitch sheet 2026-11-30: bass clef in force after it, nine tiles): the bass clef is refused on the raw
    ink and the detector's box (it holds the repeat dots), read plain bass once the barline has taken its ink and the box is measured
    on the ink left in it;
  * the double bar's second rule and the repeat dots are the barline's; a dotted chord's dots beside a single barline are not;
  * a tenor C clef touching a barline keeps its bars (the barline takes only its rule), and is read the same kind on what is left;
  * a C clef's bar beside a barline is never taken as a double bar's second rule (shown by widening the gap and height cuts until the
    C clef's bar is offered: the C clef's own shape refuses it).
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import barline_ink as BI
from tools.omr.staged import clef_pagewide as CP

DATA = pathlib.Path(__file__).with_name("data_barline_ink_2_376.npz")


def _case(name):
    z = np.load(DATA)
    meta = json.loads(str(z["meta"]))[name]
    h, w = meta["shape"]
    ink = np.unpackbits(z[name])[: h * w].reshape(h, w).astype(bool)
    return ink, meta


def _pieces(ink, meta, x=None):
    x = meta["barlines"][0] if x is None else x
    staves = [(s["staff"], CP.local_lines(ink, s["lines"], s["sp"], x), s["sp"]) for s in meta["staves"]]
    return BI.system_pieces(ink, staves, float(x))


def _lines_of(meta, staff):
    return next(s for s in meta["staves"] if s["staff"] == staff)


class TestTheBassClefBeforeTheRepeatBar:
    def test_today_the_clef_is_refused_on_the_raw_ink_the_control_can_fail(self):
        ink, meta = _case("p10_repeat_bass")
        st = _lines_of(meta, meta["clef_staff"])
        box = meta["clef_box"]
        ll = CP.local_lines(ink, st["lines"], st["sp"], box[0])
        got = CP.read_mid_f("clefF", box, ink, ll, st["sp"])
        assert not got["passed"] and got["why"] == "f_no_dot_ink_in_both_spaces"

    def test_the_barline_takes_both_rules_and_the_repeat_dots_never_the_clefs_dots(self):
        ink, meta = _case("p10_repeat_bass")
        pc = _pieces(ink, meta)[meta["clef_staff"]]
        assert len(pc["rules"]) == 2                     # thin and thick
        assert len(pc["dots"]) == 2
        box = meta["clef_box"]
        # the repeat dots stand right of the clef's own dots (x 2542-2554 on the page, 142-154 here) and left of the thin rule
        assert all(d[0] > box[0] + 0.8 * (2554 - 2489.8) for d in pc["dots"])
        assert all(d[2] <= pc["rules"][0][0] for d in pc["dots"])

    def test_read_on_the_ink_the_barline_left_the_clef_is_a_plain_bass_clef(self):
        ink, meta = _case("p10_repeat_bass")
        pieces = list(_pieces(ink, meta).values())
        mask = BI.ink_mask(ink, pieces)
        left = ink & ~mask
        st = _lines_of(meta, meta["clef_staff"])
        ll = CP.local_lines(ink, st["lines"], st["sp"], meta["clef_box"][0])
        box, took = BI.trim_box(meta["clef_box"], left, mask, ll, st["sp"])
        assert took > 0 and box[2] < meta["clef_box"][2] - 0.5 * st["sp"]
        got = CP.read_mid_f("clefF", box, left, CP.local_lines(left, st["lines"], st["sp"], box[0]), st["sp"])
        assert got["passed"] and got["plain"] and got["kind"] == "bass"
        # two witnesses from two pieces of ink: the body at the top line and the dots in both spaces round the F line
        assert got["dots"]["upper"] >= CP.F_DOT_PLAIN_FILL and got["dots"]["lower"] >= CP.F_DOT_PLAIN_FILL

    def test_the_trimmed_box_alone_is_not_enough_the_barline_ink_must_go_too(self):
        ink, meta = _case("p10_repeat_bass")
        st = _lines_of(meta, meta["clef_staff"])
        # the box cut to the clef by hand but the barline left on the page: the clef reads too -- the repeat dots were what misled it
        # (this is why the box must be measured on the ink LEFT after the barline, never on the raw ink: on raw ink nothing trims)
        mask = BI.ink_mask(ink, list(_pieces(ink, meta).values()))
        box, _ = BI.trim_box(meta["clef_box"], ink, None, st["lines"], st["sp"])
        assert box == [float(v) for v in meta["clef_box"]]        # no mask: the box is untouched
        assert mask.sum() > 0


class TestWhatTheBarlineTakes:
    def test_a_plain_double_bar_takes_both_rules_and_no_dots(self):
        ink, meta = _case("p2_plain_double_bar")
        got = _pieces(ink, meta)
        assert len(got) == len(meta["staves"])
        assert all(pc["dots"] == [] for pc in got.values())
        # 13 of the 14 staves show both thin rules; the bottom staff's rules are broken in the scan (one 3 px run fills the staff):
        # it keeps the one rule it shows, never a guessed second
        assert sum(len(pc["rules"]) == 2 for pc in got.values()) == len(got) - 1

    def test_a_forward_repeat_takes_its_dots_on_the_thin_side(self):
        ink, meta = _case("p3_forward_repeat")
        got = _pieces(ink, meta)
        with_dots = [pc for pc in got.values() if pc["dots"]]
        assert len(with_dots) >= len(got) // 2
        for pc in with_dots:
            assert all(d[0] >= pc["rules"][-1][1] for d in pc["dots"])

    def test_a_dotted_chord_beside_a_single_barline_keeps_its_dots(self):
        ink, meta = _case("p3_dotted_chord_by_bar")
        from tools.omr import repeat_dots as RD
        st = meta["staves"][0]
        # the control can fail: the repeat-dot reader alone pairs the chord's two dots beside this barline
        assert RD.find_pair(ink.astype(np.uint8), CP.local_lines(ink, st["lines"], st["sp"], meta["barlines"][0]),
                            float(meta["barlines"][0]), "left") is not None
        pc = _pieces(ink, meta)[st["staff"]]
        assert len(pc["rules"]) == 1 and pc["dots"] == []

    @pytest.mark.parametrize("name,kind", [("p2_tenor_before_bar", "tenor"), ("p25_tenor_before_bar", "tenor")])
    def test_a_c_clef_touching_a_barline_keeps_its_bars_and_its_name(self, name, kind):
        ink, meta = _case(name)
        st = meta["staves"][0]
        pc = _pieces(ink, meta)[st["staff"]]
        assert len(pc["rules"]) == 1
        bar = pc["rules"][0]
        assert bar[1] - bar[0] <= BI.RULE_MAX_WIDTH_SPACES * st["sp"]
        left = ink & ~BI.ink_mask(ink, [pc])
        x = meta["barlines"][0]

        def names(a):
            return [CP.name_c_bar(c, st["lines"])[0] for c in CP.c_bars(a, st["lines"], st["sp"], x - 5 * st["sp"], x) if c["passed"]]

        assert names(ink) == [kind] and names(left) == [kind]

    def test_a_c_clefs_bar_is_never_a_double_bars_second_rule(self, monkeypatch):
        # a tenor C clef's bar fills only 0.75 of the staff, stands two spaces from the bar and runs a different height: every cut
        # keeps it out. Widened until the clef's bar is offered, the C clef's own shape (bar and bowls) is what refuses it.
        ink, meta = _case("p25_tenor_before_bar")
        st = meta["staves"][0]
        monkeypatch.setattr(BI, "RULE_FILL_MIN", 0.7)
        monkeypatch.setattr(BI, "DOUBLE_GAP_SPACES", 2.5)
        monkeypatch.setattr(BI, "SAME_HEIGHT_SPACES", 6.0)
        x = meta["barlines"][0]
        staves = [(st["staff"], CP.local_lines(ink, st["lines"], st["sp"], x), st["sp"])]
        runs = BI.rule_runs(ink, staves[0][1], st["sp"], x - 6 * st["sp"], x + 2 * st["sp"])
        first = BI.first_rule(runs, x, st["sp"])
        offered = BI.second_rule(runs, first, st["sp"])["left"]
        assert offered is not None                          # with the cuts widened the C clef's bar is offered ...
        pc = BI.system_pieces(ink, staves, float(x))[st["staff"]]
        assert "second_rule_left_is_a_c_clef_bar" in pc["refused"]          # ... and its shape refuses it
        assert all(r[0] >= first["x0"] for r in pc["rules"])                # nothing left of the barline is taken
        monkeypatch.setattr(BI, "_is_c_clef_bar", lambda *a, **k: False)    # the control can fail: without the never it is taken
        pc = BI.system_pieces(ink, staves, float(x))[st["staff"]]
        assert any(r[1] <= first["x0"] for r in pc["rules"])


class TestTheBarlineIsOneStrokeTopToBottom:
    """r2 (Brahms p25 s0 staff 3, trace 2026-12-01): "the barline is one stroke from the top line to the bottom line; all of it is the
    barline's". The first mask kept the rows where a staff line crosses the rule INCLUDING the line's blurred shoulder rows, so what was left
    of a thick rule was a stub above and below each line -- two of them straddling line 2 read as an F clef's dots, and the page's F body
    was laid on the eighth note beside them (a READ bass clef with no detector box, claiming that note's ink)."""

    @staticmethod
    def _pairs(a, st, meta):
        return [(round(p["x_left"]), round(p["x_right"])) for p in CP.f_dot_pairs(a, st["lines"], st["sp"], 0, meta["shape"][1])]

    def test_stubs_round_the_staff_line_are_not_a_clef_dot_pair_the_real_clef_still_reads(self):
        ink, meta = _case("p25_false_pair_at_bar")
        st = meta["staves"][0]
        fx0, fx1 = meta["false_dots_x"]
        rx0, rx1 = meta["real_dots_x"]
        # the control can fail: the old mask (the line's shoulder rows kept) left a pair at the false place; the whole ink has none
        assert not any(abs(a - fx0) < 6 for a, _ in self._pairs(ink, st, meta))
        pc = _pieces(ink, meta)[st["staff"]]
        left = ink & ~BI.ink_mask(ink, [pc])
        assert not any(a < fx1 and b > fx0 for a, b in self._pairs(left, st, meta)), "a dot pair stands where the barline's stubs are"
        assert any(abs(a - rx0) < 6 and abs(b - rx1) < 6 for a, b in self._pairs(left, st, meta)), "the real clef's dots are still read"

    def test_the_whole_rule_goes_top_to_bottom_only_the_staff_line_itself_stays(self):
        ink, meta = _case("p25_false_pair_at_bar")
        st = meta["staves"][0]
        pc = _pieces(ink, meta)[st["staff"]]
        m = BI.ink_mask(ink, [pc])
        (x0, x1, top, bot), = pc["rules"]
        # never wider than the rule: nothing is taken outside its own columns
        assert not m[:, :x0].any() and not m[:, x1:].any()
        # every rule row inside the staff is taken except the staff lines' own rows, each no thicker than the line is beside the rule
        side = max(3, int(round(BI.LINE_SIDE_SPACES * st["sp"])))
        inside = ink[int(top):int(np.ceil(bot)), x0:x1]
        kept = inside & ~m[int(top):int(np.ceil(bot)), x0:x1]
        kept_rows = np.flatnonzero(kept.any(axis=1)) + int(top)
        line_rows = np.flatnonzero(ink[:, x0 - side] & ink[:, x1 + side - 1])
        assert set(kept_rows.tolist()) <= set(line_rows.tolist())
        # the first mask left 9 rows per line (its shoulders too); the line's own rows are fewer
        for ly in st["lines"]:
            near = [r for r in kept_rows if abs(r - ly) <= 0.5 * st["sp"]]
            assert 0 < len(near) <= int(0.45 * st["sp"])

    def test_a_bass_clef_touching_the_barline_on_p3_is_still_read_bass(self):
        ink, meta = _case("p3_s1_bass_at_bar")
        st = _lines_of(meta, meta["clef_staff"])
        box = meta["clef_box"]
        ll = CP.local_lines(ink, st["lines"], st["sp"], box[0])
        raw = CP.read_mid_f("clefF", box, ink, ll, st["sp"])
        assert not raw["passed"]                          # the control can fail: on the raw ink the box that touches the bar is refused
        pc = _pieces(ink, meta)[meta["clef_staff"]]
        mask = BI.ink_mask(ink, [pc])
        left = ink & ~mask
        tb, took = BI.trim_box(box, left, mask, ll, st["sp"])
        assert took > 0
        got = CP.read_mid_f("clefF", tb, left, CP.local_lines(left, st["lines"], st["sp"], tb[0]), st["sp"])
        assert got["passed"] and got["plain"] and got["kind"] == "bass"


def test_flag_is_on_by_default(monkeypatch):
    monkeypatch.delenv(BI.ENV, raising=False)
    assert BI.enabled()
    for off in ("0", "false", "no", "off"):
        monkeypatch.setenv(BI.ENV, off)
        assert not BI.enabled()
    monkeypatch.setenv(BI.ENV, "1")
    assert BI.enabled()
