"""ROADMAP 2.422 (`OMR_ARC_PIECE_AT_SYSTEM_EDGE`, default ON since 2026-12-11; STAGED ADJUDICATE `page_arc_bind.closest_binder`): a piece of arc that runs out past the
first note of its staff on a system -- nothing of the staff before it but the clef and key -- is the second half of an arc from the previous system; its
outer end is the system's edge (page-facts, Sean 2026-11-05 / 2026-11-13: "An arc across a system break is ONE arc in two pieces").

Each control replays the binder's EXACT inputs for one REAL page-arc run (fixture `data/arc_piece_at_system_edge_2_422.json`, captured from the
20261210-night records re-adjudicated on the lane's tree): the heads and stem tips of the run's staff, ADJUDICATE's usable verdicts, the unread-ink guard
(with `ownership._page_binding`'s header marks), the facing ends of the staff's other runs, the run's own trace.

  YES  Brahms p5 Flute (two ties, one long slur), p5 Clarinet, p8 Violin 1: the pickup pieces of arcs from the previous system, looked at on the print
       (`out/print/2422-arcs/brahms_00_*`, `brahms_07_*`, `brahms_14_*`). OFF each is refused (`one_head_both_ends` / `end_far_beyond_head`), so EXPORT's
       join finds no pickup; ON the outer end is the edge and the other end keeps its note.
  NEVER mid-system refused ends with notes of the staff beyond them (Brahms p5, Litolff p16) stay as they were; Sean's r7b tile 4 (a note held in doubt
       at the end: "cannot tell", never the edge) stays.
"""
import json
import os

import pytest

from tools.omr.staged import page_arc_bind as PB

with open(os.path.join(os.path.dirname(__file__), "data", "arc_piece_at_system_edge_2_422.json")) as _f:
    FX = json.load(_f)["cases"]

YES = [k for k in FX if k.startswith("yes_")]
NEVER = [k for k in FX if k.startswith("never_")]


def _bind(case, on, strip_header=False):
    old = os.environ.get(PB.ENV_PIECE_AT_SYSTEM_EDGE)
    os.environ[PB.ENV_PIECE_AT_SYSTEM_EDGE] = "1" if on else "0"
    try:
        unread = [dict(u) for u in case["unread"]]
        if strip_header:
            for u in unread:
                u.pop("header", None)
        usable = case["usable"]
        heads = [dict(h) for h in case["heads"]]
        return PB.closest_binder(case["others"], None, case["ink_ends"])(heads, float(case["sp"]), lambda k: usable.get(k, True), case["end_pitch"],
                                                                         case["alt"], dict(case["d"]), unread)
    finally:
        if old is None:
            os.environ.pop(PB.ENV_PIECE_AT_SYSTEM_EDGE, None)
        else:
            os.environ[PB.ENV_PIECE_AT_SYSTEM_EDGE] = old


def test_flag_default_on(monkeypatch):
    monkeypatch.delenv(PB.ENV_PIECE_AT_SYSTEM_EDGE, raising=False)
    assert PB.piece_at_system_edge_enabled()
    for v in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(PB.ENV_PIECE_AT_SYSTEM_EDGE, v)
        assert not PB.piece_at_system_edge_enabled()


@pytest.mark.parametrize("name", YES)
def test_yes_off_the_pickup_is_refused(name):
    """The fault, on the real rows: OFF the pickup's outer end names no note and is not the edge -- nothing for the join to pick up."""
    b = _bind(FX[name], on=False)
    assert b["left"].get("edge") is not True
    assert b["left"].get("unbound") in PB.PIECE_EDGE_REFUSALS


@pytest.mark.parametrize("name", YES)
def test_yes_on_the_pickup_starts_at_the_edge_and_ends_at_its_note(name):
    c = FX[name]
    b = _bind(c, on=True)
    assert b["left"].get("edge") is True
    assert b["right"].get("head") == c["stop"]


def test_yes_the_clef_top_is_no_note_only_by_the_header_mark():
    """Control that can fail: the Flute tie below its note is held off the edge by the top of the treble clef (note-like ink nobody read, above the staff
    where the clef's own claimed box stops). Without `_page_binding`'s header mark it is still a note there and the end stays refused."""
    c = FX["yes_brahms_p5_flute_tie_below"]
    assert any(u.get("header") for u in c["unread"])
    b = _bind(c, on=True, strip_header=True)
    assert b["left"].get("edge") is not True


@pytest.mark.parametrize("name", NEVER)
def test_never_an_end_with_a_note_beyond_it_is_the_edge(name):
    c = FX[name]
    off, on = _bind(c, on=False), _bind(c, on=True)
    assert off["left"] == on["left"] and off["right"] == on["right"]
    assert on["left"].get("edge") is not True and on["right"].get("edge") is not True


def test_never_r7b_tile4_a_note_held_in_doubt_stays_cannot_tell():
    """Sean's r7b tile 4 (Brahms p0, `0/0/9/0/7`, a real note narrowed under a word's claim): the end says "cannot tell", never the edge -- ON as OFF."""
    from tools.omr.tests import test_arc_ends_r7_2_305 as R7
    os.environ[PB.ENV_PIECE_AT_SYSTEM_EDGE] = "1"
    try:
        b = R7._bind(R7.FX["r7b_tile4"])
    finally:
        os.environ.pop(PB.ENV_PIECE_AT_SYSTEM_EDGE, None)
    assert b["left"].get("edge") is not True
    assert b["left"].get("unbound") == "unread_ink_at_end"


def test_nothing_beyond_reads_a_head_or_stem_outside_the_end_and_never_inside():
    """The boundary, named both ways: a read note whose head or stem lies farther out than the end is beyond it (never the edge); one standing inside the
    end, however near, is the piece's own note; note-like ink nobody read counts by the binder's own look-behind, unless it is in the header."""
    sp = 20.0
    head_inside = {"key": "h", "cx": 140.0, "w": 30.0}
    tip_inside = {"key": "h", "cx": 126.0, "w": 0.0, "tip": True}
    assert PB.nothing_beyond(100.0, -1, [head_inside, tip_inside], None, [], sp)
    assert not PB.nothing_beyond(100.0, -1, [{"key": "g", "cx": 110.0, "w": 30.0}], None, [], sp)          # its box starts at 95, before the end
    assert not PB.nothing_beyond(100.0, -1, [{"key": "g", "cx": 99.0, "w": 0.0, "tip": True}], None, [], sp)
    unread_near = {"cx": 125.0, "w": 10.0}                                                                  # 1.25 sp inside: the binder's look-behind
    assert not PB.nothing_beyond(100.0, -1, [], None, [unread_near], sp)
    assert PB.nothing_beyond(100.0, -1, [], None, [dict(unread_near, header=True)], sp)
    assert PB.nothing_beyond(100.0, -1, [], None, [dict(unread_near, other_staff=True)], sp)
