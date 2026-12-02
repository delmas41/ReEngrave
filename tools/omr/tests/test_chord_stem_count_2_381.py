"""ROADMAP 2.381 -- a chord's one long stem is every one of its heads' stem, for its length too (flag `OMR_CHORD_STEM_COUNT`, default OFF).
STAGED ADJUDICATE `beam_strokes.beam_count` (`chord_stem_with_tip`), called from `rhythm._one_beam_count`.

Controls from REAL rows (CLAUDE rule 7): the 2.375 fixture `data/chord_by_stem_ink_2_375.json.gz` (the 20261127-night `Q.STROKE` rows and stroke
owner of the cells of heads Sean judged on his chord-value sheets of 2026-11-30). Brahms p2 1/10/0 tiles 1, 3 and 14 are eighth notes on one
10-space chord stem with a flag at its top (Sean: "eighth note"); main reads them STEMLESS (zero beams, a quarter decided from a head whose stem it
never saw). The heads 2.375 refused (two voices' stems in one line, a stroke only near the head, a head with no stem ink) must stay as they are.
"""
from __future__ import annotations

import sys
import pathlib

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import test_chord_by_stem_ink_2_375 as F  # noqa: E402  (the 2.375 fixture readers)

FLAG = "OMR_CHORD_STEM_COUNT"
TALL_CHORD = ["glyph/2/1/10/0/7", "glyph/2/1/10/0/8", "glyph/2/1/10/0/9"]        # Sean: eighth notes, one stem, flag at the top
UNCHANGED = ["glyph/13/1/6/9/6", "glyph/15/0/1/9/1", "glyph/16/1/10/1/1", "glyph/3/0/2/4/4", "glyph/5/1/9/6/8", "glyph/8/0/2/5/2"]


def _count(glyph, others=True):
    from tools.omr.staged import beam_strokes as BS
    h = F._fx()["heads"][glyph]
    v = F._views(h["cell"])
    role = BS.roles(v, face_join=True, trough=True, one_count=True)
    oh = [tuple(b) for b in h["others"]] if others else []
    return BS.beam_count(v, role, h["box"], h["side"], finder_stem=False, other_heads=oh)


def test_flag_default_off(monkeypatch):
    from tools.omr.staged import beam_strokes as BS
    monkeypatch.delenv(FLAG, raising=False)
    assert not BS.chord_stem_count_enabled()
    for on in ("1", "true", "yes", "on"):
        monkeypatch.setenv(FLAG, on)
        assert BS.chord_stem_count_enabled()


@pytest.mark.parametrize("glyph", TALL_CHORD)
def test_off_the_judged_eighth_reads_stemless(glyph, monkeypatch):
    """The control fails first: on main the head of the tall chord has no stem for its length (a quarter decided from nothing)."""
    monkeypatch.delenv(FLAG, raising=False)
    got = _count(glyph)
    assert got.get("stemless") and not got["stems"]


@pytest.mark.parametrize("glyph", TALL_CHORD)
def test_on_the_judged_eighth_stands_on_the_chord_stem_tip_up(glyph, monkeypatch):
    monkeypatch.setenv(FLAG, "1")
    got = _count(glyph)
    assert not got.get("stemless")
    assert [(s["stem"], s["side"]) for s in got["stems"]] == [(44, "up")]
    assert got["certain"] == got["possible"] == 0          # no beam on it: its length is the flag reader's (a flag box at the tip)


@pytest.mark.parametrize("glyph", TALL_CHORD)
def test_never_without_another_kept_head_on_the_stroke(glyph, monkeypatch):
    """A long stroke touching ONE head is not told from a barline fused to it: never taken."""
    monkeypatch.setenv(FLAG, "1")
    got = _count(glyph, others=False)
    assert got.get("stemless") and not got["stems"]


@pytest.mark.parametrize("glyph", UNCHANGED)
def test_heads_with_their_own_stem_or_refused_by_2_375_are_unchanged(glyph, monkeypatch):
    monkeypatch.delenv(FLAG, raising=False)
    off = _count(glyph)
    monkeypatch.setenv(FLAG, "1")
    on = _count(glyph)
    strip = lambda r: (r["state"], r.get("certain"), r.get("possible"), bool(r.get("stemless")), [s["stem"] for s in r["stems"]])  # noqa: E731
    assert strip(off) == strip(on)


def test_never_a_stroke_with_both_ends_in_heads():
    """No free end (both ends stand in heads): no tip, so no stem for the length (`facing_heads` ends)."""
    from tools.omr.staged import beam_strokes as BS
    h = F._fx()["heads"][TALL_CHORD[1]]
    v = F._views(h["cell"])
    stem = [s for s in v if s.ordinal == 44][0]
    x, y, w, hh = stem.box
    others = [tuple(b) for b in h["others"]] + [(x - 10.0, y - 20.0, 90.0, 80.0), (x - 10.0, y + hh - 60.0, 90.0, 80.0)]
    assert BS.chord_stem_with_tip(v, h["box"], None, others) is None


def test_never_against_the_decided_direction():
    from tools.omr.staged import beam_strokes as BS
    h = F._fx()["heads"][TALL_CHORD[1]]
    v = F._views(h["cell"])
    others = [tuple(b) for b in h["others"]]
    assert BS.chord_stem_with_tip(v, h["box"], "up", others) is not None
    assert BS.chord_stem_with_tip(v, h["box"], "down", others) is None
