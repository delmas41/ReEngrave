"""ROADMAP 2.531 -- a whole rest hangs from a line, a half rest sits on one (`OMR_REST_LINE_AND_SIDE`, ON). STAGED ADJUDICATE.

Controls are REAL rows cut from saved records (`benchmarks/rest-line-and-side-2531-2026-12/real_rows.json`): the page stroke under each rest
box, with its two ends in steps from its staff's lines at their own x. Whole rests: Sean's bar truth (Litolff Clarinets bar 67, "a whole note
rest hanging off the bottom of the staff") and eleven whole-rest claim tiles he answered (2.288 r1/r3). Noteheads: the two 2.288 r3 tiles he
named "eighth note" that carry a `restWhole` box. Half rests: four Mozart (Baerenreiter) blocks -- the kind is OUR LOOK at the print, not his
(his answered bars hold no half rest)."""
import json
import pathlib

import pytest

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged.adjudicators import rhythm as R

ROWS = json.loads((pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "rest-line-and-side-2531-2026-12" / "real_rows.json").read_text())


def _view(r):
    p = r["page_stroke"]
    b = p["bbox_page_px"]
    return BS.StrokeView(ordinal=p["ordinal"], kind=p["kind"], box=(b[0], b[1], b[2] - b[0], b[3] - b[1]), length=0.0, thickness=0.0,
                         sagitta=None, angle=0.0, touches=(), space_px=p["staff_space_local_px"], ends=tuple(p["ends"]),
                         end_steps=tuple(p["end_steps_from_top"]))


def _by(truth):
    return [r for r in ROWS if r["truth"] == truth]


def test_rows_are_there():
    assert len(_by("whole")) >= 12 and len(_by("half")) >= 4 and len(_by("notehead")) >= 2


@pytest.mark.parametrize("r", _by("whole"), ids=lambda r: r["subject"])
def test_a_whole_rest_hangs_from_its_line(r):
    m = R.rest_line_and_side(_view(r))
    assert m["side"] == "hangs", m
    assert m["margin_steps"] > 0


@pytest.mark.parametrize("r", _by("half"), ids=lambda r: r["subject"])
def test_a_half_rest_sits_on_its_line(r):
    m = R.rest_line_and_side(_view(r))
    assert m["side"] == "sits", m
    assert m["margin_steps"] < 0


@pytest.mark.parametrize("r", _by("notehead"), ids=lambda r: r["subject"])
def test_a_notehead_is_never_read_as_a_rest_block(r):
    m = R.rest_line_and_side(_view(r))
    assert m["side"] == "cannot_tell", m


def test_the_slot_alone_fails_where_the_measure_is_needed():
    """The control that can fail: the same rows through today's slot test (the staff-wide height, no line and side) hold out or misread
    the held-out whole rest of Sean's bar 67 and the four half rests -- what the measure reads them as is not what the slot says."""
    need = [r for r in ROWS if r["subject"] in ("glyph/3/1/1/2/9", "glyph/7/0/2/5/6", "glyph/6/0/1/0/20", "glyph/17/1/1/4/4", "glyph/5/1/7/1/2")]
    assert len(need) == 5
    for r in need:
        slot = R._rest_slot_verdict(r["cls"], r["today"]["staffwide_step"])
        measured = "restWhole" if R.rest_line_and_side(_view(r))["side"] == "hangs" else "restHalf"
        slot_writes = r["cls"] if slot == R.SLOT_NOT_CONTRADICTED else None      # other / neither: held out
        assert slot_writes != measured, (r["subject"], slot)


def test_flag_is_on_by_default_and_deny_list(monkeypatch):
    monkeypatch.delenv(R.REST_LINE_AND_SIDE_ENV, raising=False)
    assert R.rest_line_and_side_enabled()
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(R.REST_LINE_AND_SIDE_ENV, off)
        assert not R.rest_line_and_side_enabled()
    monkeypatch.setenv(R.REST_LINE_AND_SIDE_ENV, "1")
    assert R.rest_line_and_side_enabled()


def test_cannot_tell_when_both_edges_or_neither_stand_on_a_line():
    base = dict(ordinal=1, kind="blob", length=0.0, thickness=0.0, sagitta=None, angle=0.0, touches=(), space_px=16.0,
                ends=(100.0, 108.0, 120.0, 108.0), end_steps=(1.0, 1.0))         # top line at y=100, half space 8 px
    # a block filling one space exactly: top on line 0, bottom on line 2 -> both edges on lines
    m = R.rest_line_and_side(BS.StrokeView(box=(100.0, 100.0, 22.0, 16.0), **base))
    assert m["side"] == "cannot_tell"
    # a block centred on a line, both edges a half step off -> neither edge on a line
    m = R.rest_line_and_side(BS.StrokeView(box=(100.0, 111.0, 22.0, 10.0), **base))
    assert m["side"] == "cannot_tell"
