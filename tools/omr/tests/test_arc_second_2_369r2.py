"""ROADMAP 2.369 r2 (a) -- a head touching an end's head, one step off, is that chord's second, not a note between (flag `OMR_ARC_SECOND_IS_NOT_BETWEEN`, default OFF). STAGED ADJUDICATE.

Controls from REAL marks (CLAUDE rule 7): the heads of every binder call with a head "between" on Brahms p0 / p15 / p19 (`data/arc_second_2_369r2.json.gz`, 81 calls of a
re-adjudication of the 20261127-night slice on main 62e485b54), and Sean's new-arcs sheet tile 7 (Brahms p19 `19/0/1/5/10 -> 19/0/1/6/10`, both A-flat4, his answer "tie",
written a slur by `page_binding_same_pitch_notes_between` because the start's chord has a second):

  * OFF the tile's between-heads are `5/2` (the control fails OFF); ON none;
  * every call's other between-heads (the next notes of a run, repeated notes at one height) are untouched: ON removes ONLY the other half of an end's second;
  * the heads it removes are exactly the five seconds measured (box gap <= 0.2 head widths, 0.3-0.8 heights off), each beside an END's head.
"""
from __future__ import annotations

import functools
import gzip
import json
import os
import pathlib
from unittest import mock

from tools.omr.staged import arc_claim as AC

DATA = pathlib.Path(__file__).parent / "data" / "arc_second_2_369r2.json.gz"


@functools.lru_cache(maxsize=1)
def _calls():
    return json.loads(gzip.decompress(DATA.read_bytes()).decode())["calls"]


def _between(c, on):
    by = {h["key"]: h for h in c["heads"]}
    us = {h["key"]: h["usable"] for h in c["heads"]}
    with mock.patch.dict(os.environ, {AC.ENV_SECOND_NOT_BETWEEN: "1" if on else "0"}):
        return AC.heads_between(by[c["left"]], by[c["right"]], c["heads"], lambda k: us.get(k, True))


def test_on_by_default():
    with mock.patch.dict(os.environ):
        os.environ.pop(AC.ENV_SECOND_NOT_BETWEEN, None)
        assert AC.second_not_between_enabled()          # default ON since 2026-12-01
        os.environ[AC.ENV_SECOND_NOT_BETWEEN] = "0"
        assert not AC.second_not_between_enabled()


def test_tile_7_off_the_chords_second_is_between_and_on_it_is_not():
    t7 = [c for c in _calls() if c["tile7"]]
    assert len(t7) == 1
    assert _between(t7[0], on=False) == ["glyph/19/0/1/5/2"]          # the control fails OFF: the start chord's second counted as a note between
    assert _between(t7[0], on=True) == []


def test_only_the_other_half_of_a_second_is_removed_and_the_notes_of_a_run_stay():
    removed = 0
    kept_runs = 0
    for c in _calls():
        off, on = _between(c, False), _between(c, True)
        assert set(on) <= set(off) and c["between"] == off
        by = {h["key"]: h for h in c["heads"]}
        for k in set(off) - set(on):
            removed += 1
            e = by[c["left"]], by[c["right"]]
            assert any(AC.is_second_of(by[k], x) for x in e), (c["left"], k)
        kept_runs += len(on)
    assert removed == 5
    assert kept_runs >= 60                   # the run notes between the ends: not one of them moved


def test_a_repeated_note_at_one_height_is_never_a_second():
    for c in _calls():
        by = {h["key"]: h for h in c["heads"]}
        for k in _between(c, True):
            for e in (by[c["left"]], by[c["right"]]):
                if abs(by[k]["cy"] - e["cy"]) < 0.3 * min(by[k]["h"], e["h"]):
                    assert not AC.is_second_of(by[k], e)


def test_a_refusal_is_never_turned_into_a_tie_by_the_flag_litolff_tile_2():
    """Sean's Litolff tile 2 is LEDGER LINES, not an arc (`same_pitch_heads_between` OFF). The flag alone would empty its "between" (the head beside the stop is the right geometry for a
    second) and write a tie -- measured on the 20261127-night replay, 0 of 6 not-arcs written became 1. The head stands on the arc's FAR side, so the OFF refusal stands."""
    from tools.omr.staged.adjudicators import ownership as OW
    from tools.omr.tests.test_arc_unwitnessed_2_369 import _tiles
    t = [x for x in _tiles() if x["plate"] == "litolff" and x["tile"] == 2][0]
    c = t["calls"][0]
    by = {h["key"]: h for h in c["heads"] if not h.get("tip")}
    a, b = by[c["out"]["left"]["head"]], by[c["out"]["right"]["head"]]
    us = lambda k: c["usable"].get(k, True)          # noqa: E731
    full = AC.heads_between(a, b, list(by.values()), us, seconds=False)
    on = AC.heads_between(a, b, list(by.values()), us, seconds=True)
    assert full and not on                                                      # the control fails without the hold: the flag empties "between"
    assert OW.second_flag_holds_the_refusal(on, full, by, c["d"], c["out"]["side"])
    assert not OW.second_flag_holds_the_refusal(on, [], by, c["d"], c["out"]["side"])          # nothing to hold where no head was taken for a second
