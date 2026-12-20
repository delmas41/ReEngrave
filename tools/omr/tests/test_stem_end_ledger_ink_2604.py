"""ROADMAP 2.604 -- a hollow head beyond the staff, found at a stem's end, is kept when its ledger lines are PRINTED (counted from the ink
at the head's own x). STAGED: `stem_end_ledger_ink.read` (GATHER's fact) and `notehead_precision._stem_end_ledger_ink_kept` (the one
exception to the `stem_end_ink_unladdered` refusal), flag `OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK` (built OFF).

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
    monkeypatch.delenv(SL.ENV, raising=False)
    assert NP._stem_end_ledger_ink_kept(ev, {"ledger_expected": EXPECTED[name]}) is None        # OFF: refused as today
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
    monkeypatch.setattr(SL, "FAR_INK_MAX", 1.01)            # the never loosened: a long stroke counted as a rung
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


def test_flag_is_an_allow_list(monkeypatch):
    for v, on in (("", False), ("0", False), ("no", False), ("1", True), ("on", True)):
        monkeypatch.setenv(SL.ENV, v)
        assert SL.enabled() is on
    monkeypatch.delenv(SL.ENV, raising=False)
    assert SL.enabled() is False
