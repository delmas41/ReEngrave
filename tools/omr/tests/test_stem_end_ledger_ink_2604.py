"""ROADMAP 2.604 -- a hollow head beyond the staff, found at a stem's end, is kept when its ledger lines are PRINTED (counted from the ink
at the head's own x). STAGED: `stem_end_ledger_ink.read` (GATHER's fact) and `notehead_precision._stem_end_ledger_ink_kept` (the one
exception to the `stem_end_ink_unladdered` refusal), flag `OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK` (landed ON 2026-12-21: deny-list, unset = ON).

Every control is REAL page pixels (fixture `stem_end_ledger_ink_2604.npz`, cut from the 600-dpi raster around boxes the pipeline filed):
 - six heads Probe AB found lost on Sean's Litolff truth pages, refused `stem_end_ink_unladdered` today (p10 Violin II 1/9/5/1 and
   1/9/6/6, p10 1/0/1/5, 1/3/8/8, 1/0/0/17, p4 0/3/11/12): kept with the switch ON, refused with it OFF;
 - Brahms p1 0/4/0/28, a far stem-end box that is a beam piece (rightly refused): refused both ways; FOUND if "a rung is short" is
   loosened (the control can fail);
 - Litolff p8 0/0/15/12, a stem end filed on the staff above, whose only ledger line is the next staff's: refused; a rule that asks
   only "is there a rung-like row at the head" would keep it (the control can fail);
 - Litolff p10 1/0/2/10, a far head written right today: read as laddered (the count only adds; it never refuses).
"""
import pathlib

import numpy as np
import pytest

from tools.omr.staged import stem_end_ledger_ink as SL
from tools.omr.staged.adjudicators import notehead_precision as NP

FIX = pathlib.Path(__file__).parent / "fixtures" / "stem_end_ledger_ink_2604.npz"
LOST = ("lost_10_1_9_5_1", "lost_10_1_9_6_6", "lost_10_1_0_1_5", "lost_10_1_3_8_8", "lost_10_1_0_0_17", "lost_4_0_3_11_12")
#: `_unladdered`'s own `ledger_expected` for each lost head on today's step (the 2.603 OFF record of pp 4/10)
EXPECTED = {"lost_10_1_9_5_1": 1, "lost_10_1_9_6_6": 1, "lost_10_1_0_1_5": 2, "lost_10_1_3_8_8": 1, "lost_10_1_0_0_17": 2,
            "lost_4_0_3_11_12": 1}


def _case(name):
    z = np.load(FIX)
    sh = tuple(int(v) for v in z[name + "__shape"])
    ink = np.unpackbits(z[name + "__ink"], axis=1)[:, :sh[1]].astype(bool)
    other = [float(v) for v in z[name + "__other_ys"]] if name + "__other_ys" in z.files else None
    return ink, [float(v) for v in z[name + "__head"]], [float(v) for v in z[name + "__ys"]], float(z[name + "__sp"]), other


class _Row:
    def __init__(self, value, detail, rid="obs:x"):
        self.value, self.detail, self.id = value, detail, rid


class _Ev:
    def __init__(self, rows):
        self._rows = rows

    def rows(self, q, **_kw):
        return list(self._rows) if q == NP.Q.STEM_END_HEAD_LEDGER_INK else []


@pytest.mark.parametrize("name", LOST)
def test_lost_head_reads_its_printed_rungs(name):
    ink, head, ys, sp, _ = _case(name)
    f = SL.read(ink, head, ys, sp)
    assert f["read"] and f["printed"] >= EXPECTED[name]
    assert SL.keeps(f["printed"], f, EXPECTED[name])


@pytest.mark.parametrize("name", LOST)
def test_lost_head_kept_on_refused_off(name, monkeypatch):
    ink, head, ys, sp, _ = _case(name)
    f = SL.read(ink, head, ys, sp)
    ev = _Ev([_Row(f["printed"], {k: v for k, v in f.items() if k != "printed"})])
    monkeypatch.setenv(SL.ENV, "0")
    assert NP._stem_end_ledger_ink_kept(ev, {"ledger_expected": EXPECTED[name]}) is None        # OFF: refused as before
    monkeypatch.setenv(SL.ENV, "1")
    kept = NP._stem_end_ledger_ink_kept(ev, {"ledger_expected": EXPECTED[name]})
    assert kept is not None and kept[0] == SL.KEPT_DETAIL


def test_no_fact_no_exception(monkeypatch):
    monkeypatch.setenv(SL.ENV, "1")
    assert NP._stem_end_ledger_ink_kept(_Ev([]), {"ledger_expected": 1}) is None


def test_fewer_rungs_than_the_step_needs_stays_refused(monkeypatch):
    monkeypatch.setenv(SL.ENV, "1")
    ev = _Ev([_Row(1, {"needed": 2})])
    assert NP._stem_end_ledger_ink_kept(ev, {"ledger_expected": 2}) is None


def test_beam_piece_refused_and_found_if_short_is_loosened(monkeypatch):
    ink, head, ys, sp, _ = _case("beam_piece_brahms_1_0_4_0_28")
    f = SL.read(ink, head, ys, sp)
    assert f["read"] and f["needed"] >= 1 and f["printed"] < f["needed"] and f["stopped"] == "a_long_stroke"
    monkeypatch.setattr(SL, "FAR_INK_MAX", 1.01)            # the nevers loosened: a long stroke counted as a rung
    monkeypatch.setattr(SL, "REACH_MAX_SP", 99.0)           # (round 2: the reach refuses it too)
    g = SL.read(ink, head, ys, sp)
    assert g["printed"] >= g["needed"]                       # the control can fail


def test_other_staffs_ledger_line_refused():
    ink, head, ys, sp, _other = _case("other_staffs_ledger_8_0_0_15_12")
    f = SL.read(ink, head, ys, sp)
    assert f["read"] and f["needed"] >= 3 and f["printed"] == 0
    # a rule that asked only "is a rung-like row inked across the head's own column" would keep it
    cy = int(round((head[1] + head[3]) / 2.0))
    cx = (head[0] + head[2]) / 2.0
    naive = max(SL._row_share(ink, y, cx - SL.COLUMN_HALF_SP * sp, cx + SL.COLUMN_HALF_SP * sp) for y in range(cy - 3, cy + 4))
    assert naive >= SL.COVER_MIN


def test_right_head_unchanged():
    ink, head, ys, sp, _ = _case("right_10_1_0_2_10")
    f = SL.read(ink, head, ys, sp)
    assert f["read"] and f["printed"] == f["needed"] == 2


def test_inside_the_staff_is_not_read():
    ink, head, ys, sp, _ = _case("right_10_1_0_2_10")
    mid = (ys[1] + ys[2]) / 2.0
    h = [head[0], mid - 5, head[2], mid + 5]
    assert SL.read(ink, h, ys, sp) == {"read": False, "why": "inside_the_staff"}


def test_flag_is_a_deny_list(monkeypatch):
    for v, on in (("", False), ("0", False), ("no", False), ("off", False), ("false", False), ("1", True), ("on", True)):
        monkeypatch.setenv(SL.ENV, v)
        assert SL.enabled() is on
    monkeypatch.delenv(SL.ENV, raising=False)
    assert SL.enabled() is True      # landed ON 2026-12-21: unset = ON


# ROADMAP 2.604 round 2 -- the never written INTO the rung reader: a ledger line is a short LEVEL stroke centred on its head and stops a
# little past it on both sides; a hairpin's two strokes come together at its tip and run on, on one side, far past a head's width.
# Real pixels (fixture `stem_end_ledger_ink_2604_r2.npz`): Brahms p1 1/0/4/4/22, a decrescendo's closed tip at a stem end (round 1's
# reader read 2 printed rungs there -- only an earlier beam-piece refusal kept it out); Litolff p4 4/1/7/11/2, the longest real rung
# measured (one ledger under the two heads of a second, written right today: 2.41 spaces on one side).
FIX2 = pathlib.Path(__file__).parent / "fixtures" / "stem_end_ledger_ink_2604_r2.npz"


def _case2(name):
    z = np.load(FIX2)
    sh = tuple(int(v) for v in z[name + "__shape"])
    ink = np.unpackbits(z[name + "__ink"], axis=1)[:, :sh[1]].astype(bool)
    return ink, [float(v) for v in z[name + "__head"]], [float(v) for v in z[name + "__ys"]], float(z[name + "__sp"])


def test_hairpin_tip_kept_by_round_one_refused_by_the_reach(monkeypatch):
    ink, head, ys, sp = _case2("hairpin_tip_brahms_1_0_4_4_22")
    monkeypatch.setattr(SL, "REACH_MAX_SP", 99.0)          # round 1's reader: "a rung is short" by the averaged far paper alone
    r1 = SL.read(ink, head, ys, sp)
    assert r1["needed"] == 2 and r1["printed"] == 2 and SL.keeps(r1["printed"], r1, 2)      # the control fails without the never
    monkeypatch.undo()
    f = SL.read(ink, head, ys, sp)
    assert f["printed"] == 0 and f["stopped"] == "runs_on_past_the_head" and not SL.keeps(f["printed"], f, 2)
    assert max(f["rungs"][0]["reach_sp"]) > SL.REACH_MAX_SP


def test_longest_real_rung_still_counted():
    ink, head, ys, sp = _case2("second_on_one_ledger_4_1_7_11_2")
    f = SL.read(ink, head, ys, sp)
    assert f["printed"] == f["needed"] == 2 and f["stopped"] is None
    assert 2.0 < max(f["rungs"][0]["reach_sp"]) <= SL.REACH_MAX_SP


@pytest.mark.parametrize("name", LOST)
def test_lost_heads_rungs_all_stop_within_reach(name):
    ink, head, ys, sp, _ = _case(name)
    f = SL.read(ink, head, ys, sp)
    assert all(max(r["reach_sp"]) <= SL.REACH_MAX_SP for r in f["rungs"] if "reach_sp" in r)


# ROADMAP 2.604 round 2, fault A -- the real rows of Litolff p2 Flutes bars 44-45 (round 1's ON re-adjudication of the saved gather):
# run 51 (`glyph/2/1/0/10/3`, the arc over the two chords) bound its left end to the KEPT head `glyph/2/1/0/10/9` (step unread:
# `far_head_ledger_unread`, the ledger-box reader "count does not fit"; local position -6.04, its box's) and its right end to the read
# `glyph/2/1/0/11/2` (ledger step -6, local position -7.16): local_dy 0.56 sp >= 0.435 -> "different" -> a slur where Sean has his tie
# E flat to E flat. With the switch OFF the left end was open (`unread_ink_at_end`, the kept head's own ink), so the kept head took no
# held end; the kind came from a place the pipeline marks unread.
P2_LEFT, P2_RIGHT = ("glyph/2/1/0/10/9", None), ("glyph/2/1/0/11/2", -6)


def test_p2_flutes_44_45_slur_from_a_kept_heads_box_place_is_unread():
    kept = frozenset({"glyph/2/1/0/10/9"})
    # round 1 (no kept set reaches the binder): the slur stands -- the control fails without the rule
    assert SL.arc_relation_at_kept_head("different", "positions_local", P2_LEFT, P2_RIGHT, frozenset()) == "different"
    assert SL.arc_relation_at_kept_head("different", "positions_local", P2_LEFT, P2_RIGHT, kept) == "unread"


def test_kept_head_relation_never_touches_what_it_should_not():
    kept = frozenset({"glyph/2/1/0/10/9"})
    # positions that agree still make the tie (round 1's p10 ties at kept heads)
    assert SL.arc_relation_at_kept_head("same", "positions_local", P2_LEFT, P2_RIGHT, kept) == "same"
    # two READ steps that differ stay a slur; an arc with no kept head is untouched
    assert SL.arc_relation_at_kept_head("different", None, ("glyph/2/1/0/10/9", -7), P2_RIGHT, kept) == "different"
    assert SL.arc_relation_at_kept_head("different", "positions_local", ("glyph/x", None), P2_RIGHT, kept) == "different"


# ROADMAP 2.604 round 2, small item -- Litolff p4 Oboe bar 94 (his "F5+Ab5/2~"): the kept ring box `glyph/4/0/1/11/14` is the printed
# A flat that the detector box `glyph/4/0/1/11/12` (decided ledger place -2, stem obs:090423) already writes. Round 1 left it unwritten only
# because GATHER's box-overlap twin rule grouped it with `glyph/4/0/1/11/13` -- the F5 dyad head, ANOTHER note -- and the F5 box was the
# more confident: had the ring box been the more confident, the F5 would have gone and the A flat been written twice. The real rows:
P4_KEPT_READ = {"head_from": "ink", "source": "chord_head_ring", "side": -1, "dist_sp": 0.921, "needed": 1, "space_px": 15.75, "edge_y": 566.5}
P4_STEM = "obs:090423"


def test_p4_kept_ring_box_is_the_read_ab_seen_again_by_its_ink():
    assert SL.ink_step(P4_KEPT_READ) == -2
    mates = [("glyph/4/0/1/11/12", P4_STEM, -2), ("glyph/4/0/1/11/13", P4_STEM, 0)]
    assert SL.doubles_a_read_head(SL.ink_step(P4_KEPT_READ), P4_STEM, mates) == "glyph/4/0/1/11/12"
    # the never: another place, another stem, or an unread place is no double
    assert SL.doubles_a_read_head(-1, P4_STEM, mates) is None
    assert SL.doubles_a_read_head(-2, "obs:other", mates) is None
    assert SL.doubles_a_read_head(None, P4_STEM, mates) is None


def test_ink_step_below_the_staff():
    assert SL.ink_step({"side": 1, "dist_sp": 1.03}) == 10
    assert SL.ink_step({"side": 1, "dist_sp": 0.48}) == 9
    assert SL.ink_step({}) is None
