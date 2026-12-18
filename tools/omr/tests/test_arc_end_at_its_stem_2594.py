"""ROADMAP 2.594 round 3 -- on the stem side an arc ends at its note's stem, whoever witnessed it (`OMR_ARC_END_AT_ITS_STEM`, default ON since 2026-12-17). STAGED ADJUDICATE.

Real cases: the binder's own inputs captured from the round-3 re-adjudication of the saved Litolff pp 2-3 and Brahms p1 records
(`data_arc_end_at_its_stem_2594.json.gz`: heads with ADJUDICATE's `usable`, stem tips, unread ink, the facing ends, the run's curve).

  * Sean's bar truth moved two Brahms slurs to right with the switch on: Flute bar 12 (run obs:098178, ordinal 179) and Violin bar 18 (obs:098184,
    ordinal 185). OFF their end stops at `end_far_beyond_head`; ON it binds the note whose stem its ink reaches.
  * Crop-checked stem-side ends (ours, from the print): Brahms obs:098067 (0.07 sp from the stem), Litolff p3 obs:099010 (0.19), obs:098917 left
    (0.23), Litolff p2 obs:064923 right (0.92: the Flutes bar 46 tie).
  * The never: Litolff p3 obs:098950's right end reaches only a barline the reach measure takes for an unread chord member (0.03 sp) -- the
    fault 2.338's flag makes there (Violin II bar 67 slur right -> unread); it stays refused. A hairpin traced as an arc (Brahms obs:098058,
    3.7-4.0 sp from any stem) and its partner (obs:098079, 1.45 sp from a head) bind nothing. A head-side end 1.49 sp from its own head
    (Brahms obs:098207, the right note on the print) stays refused: this switch reads a stem, never a head.
"""
from __future__ import annotations

import functools
import gzip
import json
import os
import pathlib
from unittest import mock

import pytest

from tools.omr.staged import page_arc_bind as PB

DATA = pathlib.Path(__file__).parent / "data_arc_end_at_its_stem_2594.json.gz"

#: the sibling flags pinned: 2.338 off; 2.369 r2 (b)/(d) at their defaults act only on unwitnessed runs (`ink_ends`), as on main
OFF = {PB.ENV_END_AT_ITS_STEM: "0", PB.ENV_END_BY_INK: "0"}
ON = {PB.ENV_END_AT_ITS_STEM: "1", PB.ENV_END_BY_INK: "0"}


@functools.lru_cache(maxsize=1)
def _calls():
    return {(c["plate"], c["page"], c["ordinal"]): c for c in json.loads(gzip.decompress(DATA.read_bytes()).decode())}


def _bind(key, env):
    c = _calls()[key]
    us = c["usable"] or {}
    with mock.patch.dict(os.environ, env):
        return PB.closest_binder({k: [tuple(p) for p in v] for k, v in c["others"].items()}, None, c["ink_ends"])(
            [dict(h) for h in c["heads"]], c["sp"], lambda k: us.get(k, True), c["end_pitch"], None, c["d"], c["unread"])


def _end(b, s):
    e = b[s]
    return e.get("head") or e.get("unbound") or ("edge" if e.get("edge") else None)


def test_switch_defaults_on(monkeypatch):
    monkeypatch.delenv(PB.ENV_END_AT_ITS_STEM, raising=False)
    assert PB.end_at_its_stem_enabled()
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(PB.ENV_END_AT_ITS_STEM, off)
        assert not PB.end_at_its_stem_enabled()


@pytest.mark.parametrize("key,side,note", [
    (("brahms", 1, 179), "right", "glyph/1/0/0/4/11"),          # Sean's bar truth: Flute bar 12 slur, unread -> right
    (("brahms", 1, 185), "right", "glyph/1/1/8/5/0"),           # Sean's bar truth: Violin bar 18 slur, wrong -> right
    (("brahms", 1, 68), "right", "glyph/1/0/9/0/28"),
    (("litolff", 3, 108), "right", "glyph/3/1/2/13/0"),
    (("litolff", 3, 15), "left", "glyph/3/0/0/0/15"),
    (("litolff", 2, 10), "right", "glyph/2/1/0/13/3"),
])
def test_a_stem_side_end_refused_far_beyond_its_head_binds_the_note_whose_stem_it_reaches(key, side, note):
    assert _end(_bind(key, OFF), side) == "end_far_beyond_head"          # the control fails OFF
    on = _bind(key, ON)[side]
    assert on.get("head") == note and on.get("at_its_stem") and on.get("reached") == "stem" and on["reach_spaces"] <= PB.INK_REACH_SPACES


def test_the_far_end_of_the_same_run_stays_refused():
    """Litolff p3 obs:098917: its right end stops 2.7 sp from any stem (a barline cut, 2.586) -- refused, with how near the ink came."""
    b = _bind(("litolff", 3, 15), ON)
    assert _end(b, "right") == "end_far_beyond_head" and b["right"]["reach_spaces"] > PB.INK_REACH_SPACES


def test_a_barline_read_as_an_unread_chord_member_binds_nothing():
    """Litolff p3 obs:098950 (Violin II bar 67-68): the end touches the barline, which the reach measure reads as an unread member of the next
    chord (0.03 sp). 2.338's flag binds it and the slur another path wrote right goes unread; this switch reads only a stem."""
    b = _bind(("litolff", 3, 48), ON)
    assert _end(b, "right") == "end_far_beyond_head" and b["right"]["reach_spaces"] < 0.1
    assert _bind(("litolff", 3, 48), {PB.ENV_END_AT_ITS_STEM: "0", PB.ENV_END_BY_INK: "1"})["right"].get("reached") == "unread_member"


@pytest.mark.parametrize("key,side", [
    (("brahms", 1, 59), "left"), (("brahms", 1, 59), "right"),          # a hairpin traced as an arc: 3.7-4.0 sp from any stem
    (("brahms", 1, 80), "left"),                                       # its partner line: 1.45 sp from a head, no stem
    (("brahms", 1, 208), "left"),                                      # a head-side end 1.49 sp from its head: a stem rule never reads a head
])
def test_never_over_blank_paper_and_never_by_a_head(key, side):
    assert _end(_bind(key, ON), side) == "end_far_beyond_head"
