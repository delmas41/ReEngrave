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


# ── ROADMAP 2.381 rule 2 (flag `OMR_UNSEEN_STEM_IS_A_GUESS`, default OFF): a length read with no stem seen is written GUESSED, never plain ──────────
GUESS_FLAG = "OMR_UNSEEN_STEM_IS_A_GUESS"
QUARTER = {"beats": 1.0, "written": 1.0, "dots": 0, "beam_levels": 0}


def _ruling_on(glyph, value, **extra):
    """The duration ruling `adjudicate_duration` files for this head (decided `value`, `head_and_marks`), carrying the one beam count read on its REAL
    stroke rows (the 2.375 fixture) -- the facts `_with_unseen_stem_guess` reads."""
    from tools.omr.staged.adjudicate import Ruling
    ob = _count(glyph)
    d = {"one_beam_count": {k: ob.get(k) for k in ("state", "certain", "possible", "stemless")}, "flags_attached": 0, "flag_levels": 0,
         "stems_attached": 0, **extra}
    return Ruling(value=dict(value), reason="head_and_marks", detail=d)


def test_guess_flag_default_off(monkeypatch):
    from tools.omr.staged.adjudicators import rhythm as R
    monkeypatch.delenv(GUESS_FLAG, raising=False)
    assert not R.unseen_stem_guess_enabled()
    monkeypatch.setenv(GUESS_FLAG, "1")
    assert R.unseen_stem_guess_enabled()


@pytest.mark.parametrize("glyph", TALL_CHORD)
def test_off_sean_s_eighth_read_stemless_is_a_plain_quarter(glyph, monkeypatch):
    """Fails first: on main the stemless reading decides a quarter, and nothing marks it (Sean: an eighth)."""
    from tools.omr.staged.adjudicators import rhythm as R
    monkeypatch.delenv(FLAG, raising=False)
    monkeypatch.delenv(GUESS_FLAG, raising=False)
    r = R._with_unseen_stem_guess(_ruling_on(glyph, QUARTER))
    assert R.HEAD_INK_GUESS_KEY not in r.detail


@pytest.mark.parametrize("glyph", TALL_CHORD)
def test_on_a_quarter_read_with_no_stem_seen_is_a_guess_with_the_eighth_beside_it(glyph, monkeypatch):
    from tools.omr.staged.adjudicators import rhythm as R
    monkeypatch.delenv(FLAG, raising=False)
    monkeypatch.setenv(GUESS_FLAG, "1")
    r = R._with_unseen_stem_guess(_ruling_on(glyph, QUARTER))
    g = r.detail[R.HEAD_INK_GUESS_KEY]
    assert r.value == QUARTER                                         # the value never moves
    assert g["marks_blue"] and g["rule"] == R.UNSEEN_STEM_RULE
    assert sorted(c["written"] for c in g["candidates"]) == [0.5, 1.0]


@pytest.mark.parametrize("glyph", TALL_CHORD)
def test_never_where_the_stem_was_seen(glyph, monkeypatch):
    """With the chord stem counted (rule 1) the head is not stemless: nothing is marked."""
    from tools.omr.staged.adjudicators import rhythm as R
    monkeypatch.setenv(FLAG, "1")
    monkeypatch.setenv(GUESS_FLAG, "1")
    r = R._with_unseen_stem_guess(_ruling_on(glyph, QUARTER))
    assert R.HEAD_INK_GUESS_KEY not in r.detail


def test_never_with_a_flag_read_or_another_value(monkeypatch):
    from tools.omr.staged.adjudicators import rhythm as R
    monkeypatch.delenv(FLAG, raising=False)
    monkeypatch.setenv(GUESS_FLAG, "1")
    g = TALL_CHORD[0]
    assert R.HEAD_INK_GUESS_KEY not in R._with_unseen_stem_guess(_ruling_on(g, QUARTER, flags_attached=1, flag_levels=1)).detail
    half = {"beats": 2.0, "written": 2.0, "dots": 0, "beam_levels": 0}
    assert R.HEAD_INK_GUESS_KEY not in R._with_unseen_stem_guess(_ruling_on(g, half)).detail
    dotted = {"beats": 1.5, "written": 1.5, "dots": 1, "beam_levels": 0}
    assert R.HEAD_INK_GUESS_KEY in R._with_unseen_stem_guess(_ruling_on(g, dotted)).detail


def test_a_guess_that_marks_nothing_is_kept_beside_and_a_blue_one_is_never_replaced(monkeypatch):
    """Size-rules tile 9 (Brahms p10 glyph/10/0/6/2/5, Sean: an eighth) carries 2.220's `head_ink_not_one_head` (marks nothing): the unseen-stem
    guess is written and the old one kept; a guess that already marks blue (hollow over black) is left as it is."""
    from tools.omr.staged.adjudicators import rhythm as R
    monkeypatch.delenv(FLAG, raising=False)
    monkeypatch.setenv(GUESS_FLAG, "1")
    g = TALL_CHORD[0]
    unmarked = {"rule": R.HEAD_INK_RULE_NOT_ONE_HEAD, "marks_blue": False, "chosen": dict(QUARTER), "candidates": []}
    r = R._with_unseen_stem_guess(_ruling_on(g, QUARTER, **{R.HEAD_INK_GUESS_KEY: unmarked}))
    assert r.detail[R.HEAD_INK_GUESS_KEY]["rule"] == R.UNSEEN_STEM_RULE and r.detail["head_ink_guess_unmarked"] == unmarked
    blue = {"rule": R.HEAD_INK_RULE_HOLLOW, "marks_blue": True, "chosen": dict(QUARTER), "candidates": []}
    r = R._with_unseen_stem_guess(_ruling_on(g, QUARTER, **{R.HEAD_INK_GUESS_KEY: blue}))
    assert r.detail[R.HEAD_INK_GUESS_KEY] == blue
