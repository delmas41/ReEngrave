"""ROADMAP 2.686 -- the three note-length rules through ALL FIVE STAGES on REAL cut rows (case-book fixtures, `case_book fixture`), switch ON
against switched off (all three are ON by default, so off is set to 0). Each fixture is the union of its cases' book slices (real saved GATHER rows of the 12-25 fresh gathers); with the three off, each
bar's note lengths must be the whole read's (else the fixture is stale: re-cut it), and each switch alone moves only its own bars.

(a) `OMR_BAR_FILLS_WITH_EITHER`: Brahms Timpani 8 (a rest box that is the stem of the eighth before), Cello 78 (the voices reader open only for
    this note's line); Litolff Violin I 156 / 168 / 152. Never: Litolff Viola 168 (a read chord-mate on the stem); Brahms Violin II 12, whose
    guards all open but whose grouping, voices and meter verdicts each rest on the note's own length (the cycle check) -- (b) reads it instead.
    Violin I 152: since 2.713 `OMR_SPECK_IS_NOT_A_DOT` reads that note a plain quarter before the bar is asked, so (a) has nothing to do there
    unless that rule is off too; the case is run with it off.
(b) `OMR_ONE_FLAG_ONE_STROKE`: Brahms Oboe 9 G5 and B4 (the tip filled by the f below), Violin II 12 F4 (no stem joined) -- one hook, blue.
(c) `OMR_DOT_TAIL_IS_NOT_A_DOT`: Brahms Viola 63 (his dotted quarter, written double-dotted); the twin-dot notes of the same page stay as they are.
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
from unittest import mock

import pytest

from tools.omr.staged import case_book as CB

# about a quarter of an hour (three real fixtures, each decided under up to six switch settings): slow tier, never the fast one
pytestmark = pytest.mark.slow

FIX = pathlib.Path(__file__).resolve().parent / "fixtures"
EITHER = "OMR_BAR_FILLS_WITH_EITHER"
FLAG = "OMR_ONE_FLAG_ONE_STROKE"
TAIL = "OMR_DOT_TAIL_IS_NOT_A_DOT"
MINE = (EITHER, FLAG, TAIL)
SPECK = "OMR_SPECK_IS_NOT_A_DOT"        # 2.713, a later rule that now reads Violin I 152 on its own

_CACHE: dict = {}


def _load(name):
    with gzip.open(FIX / name, "rt") as fh:
        return json.load(fh)


def _decide(fx, on=(), also_off=()):
    """Every case of the fixture, re-decided by the real stages with these switches ON and the other two OFF (`also_off`: later rules too)."""
    k = (fx["read"], tuple(sorted(fx["cases"])), tuple(sorted(on)), tuple(also_off))
    if k not in _CACHE:
        # all three are ON by default since landing run 11 (2026-12-27), so "off" is said with 0, never by unsetting
        env = {e: "1" if e in on else "0" for e in MINE}
        env.update({e: "0" for e in also_off})
        with mock.patch.dict(os.environ, env, clear=False):
            j, xml, _ = CB.decide(fx["record"])
        _CACHE[k] = {cid: CB.bar_outcome(j, xml, tuple(c["key"])) for cid, c in fx["cases"].items()}
    return _CACHE[k]


def _dur(oc, glyph):
    return next(v for k, v in oc["verdicts"].items() if k == glyph + "|duration")


def _value(v):
    return json.loads(v[1]) if v[1] not in (None, "null") else None


@pytest.fixture(scope="module")
def p1():
    return _load("note_length_2686_brahms_p1.json.gz")


@pytest.fixture(scope="module")
def p4():
    return _load("note_length_2686_brahms_p4.json.gz")


@pytest.fixture(scope="module")
def l5():
    return _load("note_length_2686_litolff_p5.json.gz")


TIMP8, VN12, OBOE9 = "br014.p1.s0.st8.c0", "br014.p1.s0.st10.c4", "br014.p1.s0.st1.c1"
CELLO78, VIOLA63 = "br014.p4.s1.st12.c8", "br014.p4.s0.st11.c4"
VN156, VN168, VN152, VIOLA168 = "f0259.p5.s0.st6.c11", "f0259.p5.s1.st8.c10", "f0259.p5.s0.st5.c7", "f0259.p5.s1.st9.c10"


def _lengths(written):
    """What was written less the pitch: these rules decide lengths (a later landing reads Violin I 168's A natural where the whole read had A flat)."""
    return {g: [kind, value, blue, onset] for g, (kind, _pitch, value, blue, onset) in written.items()}


@pytest.mark.parametrize("name,also_off", [("p1", ()), ("p4", ()), ("l5", (SPECK,))])
def test_off_reproduces_the_whole_read(request, name, also_off):
    fx = request.getfixturevalue(name)
    got = _decide(fx, also_off=also_off)
    for cid, c in fx["cases"].items():
        assert _lengths(got[cid]["written"]) == _lengths(c["page_decided"]["written"]), (
            "%s: with the three off the bar is no longer the whole read's (fixture cut on tree %s): re-cut it" % (cid, fx["expectation_tree"][:10]))


@pytest.mark.parametrize("switch,name,mine", [
    (EITHER, "p1", {TIMP8}), (EITHER, "p4", {CELLO78}), (EITHER, "l5", {VN156, VN168, VN152}),
    (FLAG, "p1", {OBOE9, VN12}), (FLAG, "p4", set()), (FLAG, "l5", set()),
    (TAIL, "p1", set()), (TAIL, "p4", {VIOLA63}), (TAIL, "l5", set())])
def test_each_switch_alone_moves_only_its_own_bars(request, switch, name, mine):
    fx = request.getfixturevalue(name)
    off, on = _decide(fx), _decide(fx, (switch,))
    for cid in fx["cases"]:
        if cid not in mine:
            assert on[cid]["written"] == off[cid]["written"], cid


# ───────────────────────────── (a) whichever fills, only blue ─────────────────────────────

@pytest.mark.parametrize("cid,glyph,beats", [(TIMP8, "glyph/1/0/8/0/13", 0.5)])
def test_a_brahms_p1(p1, cid, glyph, beats):
    off, on = _decide(p1)[cid], _decide(p1, (EITHER,))[cid]
    assert _dur(off, glyph)[0] == "narrowed"
    v = _dur(on, glyph)
    assert v[0] == "decided" and v[3] == "bar_fills_with_either" and v[2].startswith("infer:"), v
    assert _value(v)["beats"] == beats


def test_a_brahms_cello_78(p4):
    g = "glyph/4/1/12/8/1"
    assert _dur(_decide(p4)[CELLO78], g)[0] == "narrowed"
    v = _dur(_decide(p4, (EITHER,))[CELLO78], g)
    assert v[3] == "bar_fills_with_either" and _value(v)["beats"] == 0.5


@pytest.mark.parametrize("cid,glyph,beats,also_off", [(VN156, "glyph/5/0/6/11/2", 0.5, ()), (VN168, "glyph/5/1/8/10/3", 0.5, ()),
                                                       (VN152, "glyph/5/0/5/7/1", 1.0, (SPECK,))])
def test_a_litolff_p5(l5, cid, glyph, beats, also_off):
    assert _dur(_decide(l5, also_off=also_off)[cid], glyph)[0] == "narrowed"
    v = _dur(_decide(l5, (EITHER,), also_off)[cid], glyph)
    assert v[3] == "bar_fills_with_either" and _value(v)["beats"] == beats and _value(v)["dots"] == 0


def test_a_never_beside_a_read_chord_mate(l5):
    assert _decide(l5, (EITHER,))[VIOLA168] == _decide(l5)[VIOLA168]


# ───────────────────────────── (b) one stroke, one flag ─────────────────────────────

@pytest.mark.parametrize("cid,glyphs", [(OBOE9, ("glyph/1/0/1/1/6", "glyph/1/0/1/1/12")), (VN12, ("glyph/1/0/10/4/11",))])
def test_b_one_hook_in_blue(p1, cid, glyphs):
    for g in glyphs:
        assert _dur(_decide(p1)[cid], g)[3] == "flags_disagree"
        v = _dur(_decide(p1, (FLAG,))[cid], g)
        assert v[0] == "decided" and v[3] == "one_flag_one_stroke" and _value(v)["beam_levels"] == 1, v


def test_a_never_where_a_witness_rests_on_the_note(p1):
    assert _dur(_decide(p1, (EITHER,))[VN12], "glyph/1/0/10/4/11")[0] == "narrowed"


def test_b_reaches_violin_ii_12_first_and_a_would_fill_the_same(p1):
    both = _dur(_decide(p1, (EITHER, FLAG))[VN12], "glyph/1/0/10/4/11")
    assert both[3] == "one_flag_one_stroke"                      # ADJUDICATE settles it before INFER is asked
    assert _value(both)["beats"] == 0.5                          # the length (a)'s plan says fills the bar (trace: fills 'longer', 0.5)


# ───────────────────────────── (c) a dot's tail is not a dot ─────────────────────────────

def test_c_viola_63_one_dot(p4):
    off, on = _decide(p4)[VIOLA63], _decide(p4, (TAIL,))[VIOLA63]
    g = "glyph/4/0/11/4/0"
    assert _value(_dur(off, g))["dots"] == 2
    assert _value(_dur(on, g))["dots"] == 1


def test_all_three_together_move_only_their_own_bars(p1, p4, l5):
    for fx, mine in ((p1, {TIMP8, VN12, OBOE9}), (p4, {CELLO78, VIOLA63}), (l5, {VN156, VN168, VN152})):
        off, on = _decide(fx), _decide(fx, MINE)
        for cid in fx["cases"]:
            if cid not in mine:
                assert on[cid]["written"] == off[cid]["written"], cid
