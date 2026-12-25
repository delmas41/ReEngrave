"""ROADMAP 2.663 -- a note's length: a weaker reading never overrules a stronger one unweighed (STAGED ADJUDICATE / EVALUATE; five switches, all
default OFF). Every case below is a real row of a judged holdout of the 2.660 study (full-size Litolff, carried truth; Brahms p1/p4, his truth) --
the numbers are the gathered values, copied -- with a control that the rule's NEVER keeps.

A `OMR_END_NOTE_KEEPS_ITS_BEAM`     `beam_ink.join_count`: Litolff p1 Oboes bar 18 D5 (holdout 1, `glyph/1/0/1/1/6`), stem 39 on beam stroke 18.
B `OMR_HAIR_OF_WHITE_IS_NOT_A_HALF` `rhythm.white_is_a_hair`: holdouts 3, 9, 10, 22; the real half Litolff p5 `glyph/5/1/0/11/9` stays a half.
C `OMR_SPECK_IS_NOT_A_DOT`          `aug_dot_join.is_a_speck`: holdouts 5, 12, 19's dot boxes; the Brahms p1 Horn dot and p4 Violin dot stay dots.
S `OMR_TWO_STEM_MATES_DISAGREE_UNDECIDED` `stem_value.most_likely_reading`: holdout 23 (black Ab4 decided under a half F4) -> the black.
H `OMR_HOOK_COUNT_ALONE_IS_GUESSED` `rhythm.hook_count_alone_guess`: the value stays, written blue.
"""
from __future__ import annotations

import os
from types import SimpleNamespace
from unittest import mock

from tools.omr.staged import beam_ink as BI
from tools.omr.staged.adjudicators import aug_dot_join as ADJ
from tools.omr.staged.adjudicators import rhythm as R
from tools.omr.staged.adjudicators import stem_value as SV


def _read(c):
    return {"state": "read", "certain": c, "possible": c, "why": "" if c else "no_band_at_tip"}


# ── A: the end note keeps its beam ────────────────────────────────────────────────────────────────────────────────────────────────────────
# f013 (full-size Litolff) p1 sys0 staff1 cell1: the gathered `Q.STROKE` boxes / touches and `Q.BEAM_INK_AT_STEM` readings, as filed.
def _v(o, kind, box, touches, top=None, bottom=None):
    return SimpleNamespace(ordinal=o, kind=kind, box=tuple(box), touches=tuple(tuple(t) for t in touches),
                           page_beam=({"top": top, "bottom": bottom} if top is not None else None))


def _holdout_1_views(mates_read=True):
    return {
        16: _v(16, "vertical", [250, 338, 31, 525], [[2, 0.19], [18, 2.81], [19, 1.06], [20, 1.12], [22, 0.06]], _read(0), _read(1 if mates_read else 0)),
        18: _v(18, "horizontal", [262, 788, 488, 56], [[16, 2.81], [27, 3.06], [39, 3.25]]),
        27: _v(27, "vertical", [531, 331, 38, 519], [[18, 3.06], [31, 1.12], [33, 1.19]],
               {"state": "narrowed", "certain": 2, "possible": 4, "why": "open"}, _read(1 if mates_read else 0)),
        39: _v(39, "vertical", [712, 594, 31, 325], [[18, 3.25], [35, 0.31], [38, 0.62]], _read(0), _read(0)),
    }


def _holdout_1_stem():
    # the stroke reader's count before the band reading replaced it (`was` [1, 1, []] on the record)
    return {"stem": 39, "side": "down", "certain": 1, "possible": 1, "causes": [], "beams": [18], "stubs": [], "doubt": [], "hooks": []}


def test_a_clean_tip_is_the_situation():
    assert BI._clean_tip_takes_a_counted_beam(_holdout_1_stem(), {"state": "read", "certain": 0, "possible": 0, "why": "no_band_at_tip"})
    assert not BI._clean_tip_takes_a_counted_beam({**_holdout_1_stem(), "possible": 2}, {"state": "read", "certain": 0, "possible": 0,
                                                                                        "why": "no_band_at_tip"})


def test_a_the_beam_is_read_at_the_mates():
    assert BI.beam_read_at_a_mate(_holdout_1_stem(), _holdout_1_views()) == [16, 27]


def test_a_never_a_stroke_read_as_a_beam_at_no_other_stem():
    assert BI.beam_read_at_a_mate(_holdout_1_stem(), _holdout_1_views(mates_read=False)) == []


def test_a_join_count_keeps_the_counted_beam_only_with_the_switch():
    got = {"state": "read", "certain": 1, "possible": 1, "why": "", "stems": [_holdout_1_stem()]}
    views = _holdout_1_views()
    # the stem's tip is its bottom end for a down stem: `page_beam` at the stem view's tip end
    with mock.patch.dict(os.environ, {BI.END_NOTE_KEEPS_ITS_BEAM_ENV: ""}):
        off = BI.join_count(got, views)
    with mock.patch.dict(os.environ, {BI.END_NOTE_KEEPS_ITS_BEAM_ENV: "1"}):
        on = BI.join_count(got, views)
        never = BI.join_count(got, _holdout_1_views(mates_read=False))
    assert off["certain"] == 0                       # the control: today the clean tip takes the beam (holdout 1 written a quarter)
    assert on["certain"] == 1 and on["stems"][0][BI.END_NOTE_KEEPS_ITS_BEAM_KEY]["read_at_mates"] == [16, 27]
    assert never["certain"] == 0                     # never: no mate reads the stroke -- the drop stands


# ── B: a hair of white is not a half ──────────────────────────────────────────────────────────────────────────────────────────────────────
# (head_fill_first, head_ink) as filed on each holdout's duration verdict (fs records f013 / f0259)
H3 = ({"fill": "hollow", "margin": 0.0553, "rows_share": 0.2353}, {"value": "hollow", "margin": 0.07, "slit": 0.25})
H9 = ({"fill": "hollow", "margin": 0.0006, "rows_share": 0.1806}, {"value": None, "margin": None, "slit": 0.1429})
H10 = ({"fill": "hollow", "head_ink_hollow": True, "margin": -0.0067}, {"value": "hollow", "margin": 0.0105, "slit": 0.1905})
H22 = ({"fill": "hollow", "margin": 0.0052, "rows_share": 0.1852}, {"value": "hollow", "margin": 0.0533, "slit": 0.2333})
REAL_HALF = ({"fill": "hollow", "margin": 0.4227}, {"value": "hollow", "margin": 0.3015, "slit": 0.4815})       # f0259 glyph/5/1/0/11/9, right
REAL_HALF_FIRST_BETWEEN = ({"fill": None, "margin": None}, {"value": "hollow", "margin": 0.2548, "slit": 0.4348})  # f0259 glyph/5/1/8/11/4 (17), right


def test_b_the_holdouts_are_a_hair():
    for hf, hi in (H3, H9, H22):
        assert R.white_is_a_hair(hf, hi)["reader"] == "first"
    assert R.white_is_a_hair(*H10)["reader"] == "second"


def test_b_never_a_real_half():
    assert R.white_is_a_hair(*REAL_HALF) is None
    assert R.white_is_a_hair(*REAL_HALF_FIRST_BETWEEN) is None


def test_b_never_a_plain_hole():
    # the first reader's hair, but the head's own trimmed ink holds an opening of a half's size: the white is a hole
    hf, _hi = H22
    assert R.white_is_a_hair(hf, {"value": "hollow", "margin": 0.12, "slit": 0.30}) is None


def test_b_switch_is_off_unset():
    with mock.patch.dict(os.environ, {R.HAIR_OF_WHITE_ENV: ""}):
        assert not R.hair_of_white_enabled()
    with mock.patch.dict(os.environ, {R.HAIR_OF_WHITE_ENV: "1"}):
        assert R.hair_of_white_enabled()


# ── C: a speck is not a dot ───────────────────────────────────────────────────────────────────────────────────────────────────────────────
# (page ink px, page px per space, cell ink px, cell px per space, page black head height sp) -- `Q.PAGE_MARK` / `Q.DOT_STROKE_INK` / `Q.PAGE_SIZE`
LITOLFF_HEAD = 1.3233           # f013 p3 black head height median (`Q.PAGE_SIZE`)
SPECK_5 = (0, 30.75, 352, 100.0, LITOLFF_HEAD)        # holdout 5, f013 glyph/3/0/4/5/6 (no page ink at all)
SPECK_12 = (0, 30.75, 210, 100.0, 1.236)              # holdout 12, f0259 glyph/2/0/7/1/7
SPECK_19 = (0, 30.5, 132, 100.0, 1.236)               # holdout 19, f0259 glyph/5/1/9/9/6
BRAHMS_HORN_DOT = (77, 27.5, 352, 100.0, 1.138)       # br014 glyph/1/1/6/7/5: a clear round dot (the cell raster reads it small; the page does not)
BRAHMS_VIOLIN_DOT = (67, 27.5, 804, 100.0, 1.153)     # br014 glyph/4/0/9/1/6: the smallest real joined dot on his truth pages


def test_c_the_specks():
    for case in (SPECK_5, SPECK_12, SPECK_19):
        assert ADJ.is_a_speck(*case) is not None


def test_c_never_a_real_dot_and_never_on_one_reading():
    assert ADJ.is_a_speck(*BRAHMS_VIOLIN_DOT) is None
    assert ADJ.is_a_speck(*BRAHMS_HORN_DOT) is None       # the cell reading alone would call it a speck (0.19 of a head)


def test_c_silent_without_a_head_size_or_a_reading():
    assert ADJ.is_a_speck(0, 30.75, 352, 100.0, None) is None
    assert ADJ.is_a_speck(None, 30.75, 352, 100.0, LITOLFF_HEAD) is None
    assert ADJ.is_a_speck(0, 30.75, None, 100.0, LITOLFF_HEAD) is None


def test_c_switch_is_off_unset():
    with mock.patch.dict(os.environ, {ADJ.SPECK_IS_NOT_A_DOT_ENV: ""}):
        assert not ADJ.speck_is_not_a_dot_enabled()
        assert ADJ.dot_is_a_speck(None, SimpleNamespace(subject=None, value=None, detail={})) is None


# ── S: two stem-mates that disagree ───────────────────────────────────────────────────────────────────────────────────────────────────────
def test_s_most_likely_reading_is_the_one_on_no_lone_mark():
    half, black = (2.0, 0, 0), (1.0, 0, 0)
    # holdout 22/23 (Litolff p9 Bassoon bar 279): the stem's evidence said half (22's hair of white), 23 read black -- tie, the black is likelier
    assert SV.most_likely_reading([half, black], {half: 1, black: 1}) == black
    dotted, plain = (2.0, 0, 1), (2.0, 0, 0)
    # holdout 11 (p2 Bassoons bar 52): the stem-mate's speck made it dotted, Eb3 read plain -- the undotted is likelier
    assert SV.most_likely_reading([dotted, plain], {dotted: 1, plain: 1}) == plain
    # holdout 21 (p9 Bassoon bar 278): Ab4 counted its beam (eighth), a box on the same stem counted none -- the beam seen is likelier
    eighth, quarter = (1.0, 1, 0), (1.0, 0, 0)
    assert SV.most_likely_reading([quarter, eighth], {quarter: 1, eighth: 1}) == eighth
    # more heads read one way: theirs
    assert SV.most_likely_reading([half, black], {half: 2, black: 1}) == half


def test_s_switch_is_off_unset():
    with mock.patch.dict(os.environ, {SV.STEM_MATES_WEIGHED_ENV: ""}):
        assert not SV.stem_mates_weighed_enabled()


# ── H: a counted hook with no flag box is a guess ─────────────────────────────────────────────────────────────────────────────────────────
def test_h_value_unchanged_written_blue():
    v = {"beats": 0.5, "written": 0.5, "dots": 0, "beam_levels": 1}
    g = R.hook_count_alone_guess(v, 1.0, 1.0)
    assert g["chosen"] == v and g["marks_blue"] and g["rule"] == R.HOOK_COUNT_ALONE_RULE
    assert [c["written"] for c in g["candidates"]] == [0.5, 1.0]
    with mock.patch.dict(os.environ, {R.HOOK_COUNT_ALONE_ENV: ""}):
        assert not R.hook_count_alone_enabled()
