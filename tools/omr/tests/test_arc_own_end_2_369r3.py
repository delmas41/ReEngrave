"""ROADMAP 2.369 r3 (a) -- the arc's own end is the arc, not a note (flag `OMR_ARC_OWN_END_IS_NOT_A_NOTE`, built OFF, now default ON). STAGED ADJUDICATE.

Controls from REAL judged marks (CLAUDE rule 7): Sean's 2026-11-29 sheets of runs no detector box witnesses (`out/print/arc-ledger/`), the six whole
arcs whose end the page binder refuses `unread_ink_at_end`. `data/arc_own_end_2_369r3.json.gz` holds, per tile, the binder's REAL inputs captured on a
re-adjudication of the tile's saved page (`benchmarks/arc-unwitnessed-2026-11/r3_capture.py`, `r3_fixture.py`): the run's curve, the staff's heads and
ADJUDICATE's `usable` answer for each, the unread ink list, the facing ends of the staff's other runs.

  * Brahms 3, 8, 13, 24 (Sean: slur, tie, slur, slur): the "unread note" is the arc's own end blob; OFF the end is refused, ON it is not;
  * Brahms 8 and 24 then bind both ends; Brahms 13's other end would bind a note 9.7 spaces past its ink -- held, never written to that note;
  * Litolff 5 and 23 (Sean: ties): the unread blob is a barline/staff-line junction beside the line -- the rule never sets it aside (the control
    that fails if the rule were "any blob near the end").
"""
from __future__ import annotations

import functools
import gzip
import json
import os
import pathlib
from unittest import mock

from tools.omr.staged import page_arc_bind as PB

DATA = pathlib.Path(__file__).parent / "data" / "arc_own_end_2_369r3.json.gz"


@functools.lru_cache(maxsize=1)
def _tiles():
    return {(t["plate"], t["tile"]): t for t in json.loads(gzip.decompress(DATA.read_bytes()).decode())}


def _bind(t, on: bool):
    env = {PB.ENV_OWN_END_NOT_A_NOTE: "1" if on else "0", "OMR_ARC_SECOND_IS_NOT_BETWEEN": "1", "OMR_ARC_END_AT_STEM_INK": "1",
           "OMR_ARC_END_AT_REACHED_COLUMN": "1"}
    others = {k: [tuple(p) for p in v] for k, v in t["others"].items()}
    with mock.patch.dict(os.environ, env):
        binder = PB.closest_binder(others, {}, ink_ends=t["ink_ends"])
        return binder(t["heads"], t["sp"], lambda k: t["usable"].get(k, False), t["end_pitch"], t["alt"], t["d"], t["unread"])


def _why(e):
    return e.get("unbound") or ("head" if e.get("head") else "edge" if e.get("edge") else None)


def test_off_reproduces_the_captured_answer():
    for t in _tiles().values():
        b = _bind(t, on=False)
        assert (_why(b["left"]), _why(b["right"])) == (_why(t["answer"]["left"]), _why(t["answer"]["right"])), (t["plate"], t["tile"])


def test_off_refuses_each_at_unread_ink():
    for t in _tiles().values():
        b = _bind(t, on=False)
        assert PB.ENV_OWN_END_NOT_A_NOTE and "unread_ink_at_end" in (_why(b["left"]), _why(b["right"])), (t["plate"], t["tile"])


def test_the_unread_blob_lies_on_the_arcs_own_line_for_brahms_only():
    for (plate, tile), t in _tiles().items():
        b = _bind(t, on=False)
        side = "left" if _why(b["left"]) == "unread_ink_at_end" else "right"
        x, y = b[side]["unread_xy"]
        on = PB.on_own_line({"cx": x, "cy": y}, t["d"]["trace"], t["sp"])
        assert on == (plate == "brahms"), (plate, tile, x, y)


def test_on_brahms_8_and_24_bind_both_ends():
    for key in (("brahms", 8), ("brahms", 24)):
        b = _bind(_tiles()[key], on=True)
        assert b["left"].get("head") and b["right"].get("head"), key
        assert b.get("own_line_ink")


def test_on_brahms_3_end_is_no_longer_unread_ink():
    b = _bind(_tiles()[("brahms", 3)], on=True)
    assert "unread_ink_at_end" not in (_why(b["left"]), _why(b["right"]))


def test_on_brahms_13_far_end_is_held_never_the_far_note():
    t = _tiles()[("brahms", 13)]
    off = _bind(t, on=False)
    assert float(off["right"]["distance_spaces"]) > PB.END_REACH_SPACES          # OFF: the far note is there, hidden behind the refused left end
    b = _bind(t, on=True)
    assert b["left"].get("head")                                                  # the own-end blob no longer refuses the left end
    assert b["right"].get("unbound") == "far_note_after_own_line"                 # ... and the far note is not taken


def test_on_litolff_barline_junctions_stay_refused():
    for key in (("litolff", 5), ("litolff", 23)):
        t = _tiles()[key]
        on, off = _bind(t, on=True), _bind(t, on=False)
        assert (_why(on["left"]), _why(on["right"])) == (_why(off["left"]), _why(off["right"])), key
        assert "unread_ink_at_end" in (_why(on["left"]), _why(on["right"]))


def test_a_narrowed_head_and_another_staffs_note_are_never_set_aside():
    t = _tiles()[("brahms", 8)]
    b = _bind(t, on=False)
    side = "left" if _why(b["left"]) == "unread_ink_at_end" else "right"
    x, y = b[side]["unread_xy"]
    for extra in ({"ordinal": "narrowed:glyph/x"}, {"other_staff": True}, {"ledger": True}):
        u = dict(cx=x, cy=y, w=10, h=10, **extra)
        assert PB.not_own_line([u], t["d"]["trace"], t["sp"]) == [u]
