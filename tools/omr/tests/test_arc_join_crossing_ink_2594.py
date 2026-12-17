"""ROADMAP 2.594 r4: two pieces of one printed arc cut where a stem or a barline crosses it are one arc (`OMR_ARC_JOIN_ACROSS_CROSSING_INK`, OFF).
Real cases only: the two runs' `Q.PAGE_ARC` details, the page strokes and notehead boxes around the junction, from the saved Litolff p2-3 / Brahms p1 records."""
import gzip
import json
import pathlib
import types

import pytest

from tools.omr.staged import page_arc_bind as PB

DATA = pathlib.Path(__file__).with_name("data_arc_join_crossing_ink_2594.json.gz")
CASES = {(c["plate"], c["page"], c["a"]["detail"]["ordinal"], c["b"]["detail"]["ordinal"]): c for c in json.load(gzip.open(DATA, "rt"))}


def _items(c):
    return [(types.SimpleNamespace(id=c["a"]["row"]), dict(c["a"]["detail"])), (types.SimpleNamespace(id=c["b"]["row"]), dict(c["b"]["detail"]))]


def _join(c, strokes=None):
    return PB.join_across_crossing_ink(_items(c), c["strokes"] if strokes is None else strokes, c["heads"])


def test_default_off(monkeypatch):
    monkeypatch.delenv(PB.ENV_JOIN_ACROSS_CROSSING_INK, raising=False)
    assert PB.join_across_crossing_ink_enabled() is False
    monkeypatch.setenv(PB.ENV_JOIN_ACROSS_CROSSING_INK, "1")
    assert PB.join_across_crossing_ink_enabled() is True


def test_slur_cut_by_a_stem_is_one_arc():
    # Brahms p1 runs 101 -> 118: one slur over a half note whose stem cuts it (read on the print); turn -9.7 degrees, gap 1.58 spaces
    c = CASES[("brahms", 1, 101, 118)]
    out = _join(c)
    assert len(out) == 1
    row, d = out[0]
    assert row.id == c["a"]["row"]
    assert d["joined"][0]["row"] == c["b"]["row"] and d["joined"][0]["crossing"]["kind"] == "stem"
    assert d["ends"][0] == c["a"]["detail"]["ends"][0] and d["ends"][1] == c["b"]["detail"]["ends"][1]
    assert set(d["witnesses"]) == set(c["a"]["detail"]["witnesses"]) | set(c["b"]["detail"]["witnesses"])
    assert len(d["points"]) == len(c["a"]["detail"]["points"]) + len(c["b"]["detail"]["points"])


def test_the_crossing_ink_is_what_joins_it():
    # the control can fail: the same two pieces with the stroke map emptied are left as two
    c = CASES[("brahms", 1, 101, 118)]
    assert len(_join(c, strokes=[])) == 2


@pytest.mark.parametrize("key", [("litolff", 2, 8, 10), ("litolff", 3, 28, 38), ("brahms", 1, 41, 42)])
def test_two_arcs_meeting_at_a_note_stay_two(key):
    # a stem (Litolff p2, Brahms) or a barline (Litolff p3 28 -> 38) stands between them, but the ink turns 22 to 58 degrees: two ties meeting at a note
    assert len(_join(CASES[key])) == 2


def test_the_turn_is_what_keeps_meeting_ties_apart(monkeypatch):
    # the control can fail: with the straight-side bound opened past Litolff p2's 22-degree turn, the two ties would be joined
    c = CASES[("litolff", 2, 8, 10)]
    monkeypatch.setattr(PB, "JOIN_TURN_DEG", 30.0)
    assert len(_join(c)) == 1


def test_a_staff_line_crossing_is_not_this_rule():
    # Brahms p1 134 -> 147: one slur cut where it crosses a staff line (print); no stem and no barline between -> not joined (NOT CONFIRMED, reported)
    assert len(_join(CASES[("brahms", 1, 134, 147)])) == 2


def test_never_a_piece_cut_at_a_meeting_note_or_a_piece_of_the_same_run():
    c = CASES[("brahms", 1, 101, 118)]
    its = _items(c)
    its[1] = (its[1][0], dict(its[1][1], met_at_head=True))
    assert len(PB.join_across_crossing_ink(its, c["strokes"], c["heads"])) == 2
    its = _items(c)
    its[1] = (its[0][0], its[1][1])          # two pieces of one traced run: `pieces_of` cut them on purpose
    assert len(PB.join_across_crossing_ink(its, c["strokes"], c["heads"])) == 2
