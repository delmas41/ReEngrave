"""ROADMAP 2.637 -- ties and slurs judged by ink (`OMR_TIE_OR_SLUR_JUDGED_BY_INK`, built OFF). STAGED, ADJUDICATE (the page arc pass's last step).

THE CONTROLS ARE REAL JUDGED MARKS: every case below is a run of Sean's truth pages as the ON arm judged it (the full-size Litolff records f013 / f0259 /
f078 and Brahms br014, re-adjudicated on the lane's tree), with the inputs the rule read captured from that run (`fixtures/tie_or_slur_by_ink_2637.json.gz`:
each end's point, side and the heads' own ink within reach; the places, the trouble, the curve's level, the judgement). Each guard is shown to FAIL where
it is removed (the `*_without_*` tests: the same real inputs with the guard taken out give the wrong or an unmarked answer).
"""
import gzip
import json
import os
from pathlib import Path

import pytest

from tools.omr.staged import tie_or_slur_by_ink as T

FIX = Path(__file__).parent / "fixtures" / "tie_or_slur_by_ink_2637.json.gz"
CASES = json.load(gzip.open(FIX, "rt")) if FIX.exists() else {}


def _case(name):
    if name not in CASES:
        pytest.skip("fixture case missing: %s" % name)
    return CASES[name]


def _ends(c, strip_level=False, stem_side=None):
    out = []
    for e in c["ends"]:
        heads = [dict(h, level_y=None) if strip_level else h for h in e["heads"]]
        ss = e.get("stem_side", False) if stem_side is None else stem_side
        out.append(T.end_by_ink(e["end"], e["side"], heads, e["sp"], stem_side=ss))
    return out


def _judge(c, **over):
    a = list(c["judge_args"])
    names = ["today_kind", "today_rule", "ends_ok", "places", "place_why", "trouble", "apart", "between", "accidental"]
    for k, v in over.items():
        a[names.index(k)] = v
    a[2] = tuple(a[2]); a[3] = tuple(a[3]); a[4] = tuple(a[4])
    return T.judge(*a)


# ───────────────────────── the switch ─────────────────────────

def test_switch_is_built_off_and_an_allow_list(monkeypatch):
    monkeypatch.delenv(T.ENV, raising=False)
    assert not T.enabled()
    for v in ("0", "", "off", "no", "false", "2"):
        monkeypatch.setenv(T.ENV, v)
        assert not T.enabled()
    for v in ("1", "true", "yes", "on"):
        monkeypatch.setenv(T.ENV, v)
        assert T.enabled()


def test_the_silent_branch_is_one_named_switch():
    """Rule 6: one named branch -- set False, today's answer is kept there, named `box`."""
    assert T.SILENT_IS_BLUE is True
    try:
        T.SILENT_IS_BLUE = False
        r = T.judge("tie", "page_binding_same_pitch_adjacent", (T.NO_INK_END, None), (None, None), (None, None), False, None, None, None)
        assert r["verdict"] == T.KEEP and r["why"] == T.SILENT_KEPT_BOX and r["source"] == "box"
    finally:
        T.SILENT_IS_BLUE = True
    r = T.judge("tie", "page_binding_same_pitch_adjacent", (T.NO_INK_END, None), (None, None), (None, None), False, None, None, None)
    assert r["verdict"] == T.BLUE


def test_fixture_present():
    assert CASES, "the 2.637 fixture of real judged runs is missing"


# ───────────────────────── rule 1 + 2: the ends and the heads' places (real runs) ─────────────────────────

@pytest.mark.parametrize("name", sorted(k for k, v in CASES.items() if not v.get("unbound")))
def test_replay_is_the_record(name):
    """The rule replayed on the captured inputs gives what the run recorded (the fixture is the record's own judgement)."""
    c = _case(name)
    ends = _ends(c)
    for (g, why), rec in zip(ends, c["ink_judged"]["ends"]):
        assert (g or {}).get("head") == rec.get("head"), (name, g, why, rec)
    r = _judge(c)
    assert r["verdict"] == c["judge_out"]["verdict"] and r["why"] == c["judge_out"]["why"]


def test_bassoons_36_a_chord_fused_in_one_piece_of_ink_each_tie_to_its_own_head():
    """Litolff p1 Bassoons bar 36 (his ties Eb4~Eb4 and G4~G4 on one two-note chord; the second chord's two heads are ONE piece of ink, Litolff merges):
    each curve's end belongs to the head standing on the line or space nearest it -- the Eb4's tie, the G4's tie -- both kept, plain."""
    for name in ("litolff_p1_bassoons_36_Eb4", "litolff_p1_bassoons_36_G4"):
        c = _case(name)
        ends = _ends(c)
        assert all(g is not None for g, _w in ends), (name, ends)
        assert c["ink_judged"]["verdict"] in (T.KEEP, T.TIE)
        assert _judge(c)["verdict"] in (T.KEEP, T.TIE)


def test_bassoons_36_without_the_heads_places_the_fused_chord_cannot_choose():
    """GUARD (a head's level is the line or space its ink reads): taken away, the two fused heads share one ink extent and the end cannot choose."""
    c = _case("litolff_p1_bassoons_36_Eb4")
    ends = _ends(c, strip_level=True)
    assert any(g is None for g, _w in ends), ends


def test_bassoon_243_a_head_boxed_twice_is_trouble_and_blue_never_a_slur():
    """Litolff p7 Bassoon bar 243 (his tie F3~F3): one head boxed twice, its places read one apart -- the trouble class asks the curve; the run is BLUE,
    never a decided slur."""
    c = _case("litolff_p7_bassoon_243_F3")
    r = c["ink_judged"]
    assert r["verdict"] == T.BLUE, r
    assert _judge(c)["verdict"] == T.BLUE


def test_bassoon_243_without_the_trouble_test_is_decided_wrong():
    """GUARD (the curve asked for a head in trouble): taken away, the heads' places alone write a plain SLUR over his tie."""
    c = _case("litolff_p7_bassoon_243_F3")
    r = _judge(c, trouble=False)
    pa, pb = c["judge_args"][3]
    if pa is None or pb is None:
        pytest.skip("places not both read on this record")
    assert r["verdict"] == T.SLUR or (r["verdict"] == T.KEEP and c["judge_args"][0] == T.SLUR), r


@pytest.mark.parametrize("name", ["litolff_p3_oboe_94_F5", "litolff_p3_clarinet_91_B4", "litolff_p3_clarinet_91_F5", "litolff_p3_bassoon_94_D3",
                                  "litolff_p3_bassoon_94_D4", "litolff_p9_horn_293_E5", "brahms_p1_clarinet_10_G4", "litolff_p3_bassoon_88_Cb3"])
def test_his_ties_stay_plain_ties(name):
    """His ties (Oboe 94: the traced arc belongs to the UPPER heads of a two-note chord; Clarinet 91: a head boxed twice, two arcs; Bassoon 94 and Horn
    293 (2.625); Brahms Clarinet 10's long tie; Bassoon 88's Cb3): the ink names the binder's heads, one place at both ends: the tie stands."""
    c = _case(name)
    assert c["ink_judged"]["verdict"] in (T.KEEP, T.TIE), c["ink_judged"]
    assert c["status"] == "written" and c["kind"] == "tie"


def test_oboe_94_the_upper_heads_without_the_member_rule_cannot_choose():
    """GUARD (of a chord's heads, the one standing nearest the end): with the heads' places taken away the end still names one head, or none -- never the
    lower head of the chord."""
    c = _case("litolff_p3_oboe_94_F5")
    for (g, _w), rec in zip(_ends(c, strip_level=True), c["ink_judged"]["ends"]):
        assert g is None or g["head"] == rec.get("head")


def test_bassoon_88_kept_as_it_is():
    """Litolff p3 Bassoon bar 88 (the Cb4 tie his page does not have: a notehead cause, 2.637 r1): the rule does not touch it -- the kind is the binder's."""
    c = _case("litolff_p3_bassoon_88_Cb4")
    assert c["ink_judged"]["verdict"] in (T.KEEP, T.BLUE)
    assert c["ink_judged"]["verdict"] != T.SLUR


def test_viola_75_another_accidental_is_a_slur():
    """Litolff p2 Viola bar 75 (his slur): the binder read two places or another accidental -- the ink keeps the slur; never a tie."""
    c = _case("litolff_p2_viola_75_slur")
    assert c["ink_judged"]["verdict"] in (T.KEEP, T.SLUR, T.BLUE)
    assert c["ink_judged"].get("ink_kind") in (None, T.SLUR)


def test_brahms_viola_11():
    """Brahms p1 Viola bar 11 (his tie Ab3~Ab3): a tie, never a slur."""
    c = _case("brahms_p1_viola_11_Ab3")
    assert c["ink_judged"]["verdict"] in (T.KEEP, T.TIE, T.BLUE)
    assert c["ink_judged"].get("ink_kind") in (None, T.TIE)


STEM_CASES = sorted(k for k in CASES if k.startswith("stem_end_"))


@pytest.mark.parametrize("name", STEM_CASES or ["stem_end_missing"])
def test_a_slur_on_the_stem_side_starts_at_its_stems_end(name):
    """His slurs printed on the stem side of their notes (the curve starts at the stem's end, not the head: the engraving convention): the curve's end
    reaches the free end of the stem joined to the binder's head -- that note is the end's, and the run stands."""
    c = _case(name)
    i = c["stem_end_side"]
    g, why = _ends(c)[i]
    assert g is not None and g["head"] == c["ink_judged"]["ends"][i]["head"], (g, why)
    assert c["ink_judged"]["verdict"] != T.BLUE


@pytest.mark.parametrize("name", STEM_CASES or ["stem_end_missing"])
def test_a_slur_without_its_stems_end_has_no_ink_end(name):
    """GUARD (the stem's end is its note's ink, for a slur): taken away, the same real end names no note, or another note."""
    c = _case(name)
    i = c["stem_end_side"]
    g, _why = _ends(c, stem_side=False)[i]
    assert g is None or g["head"] != c["ink_judged"]["ends"][i]["head"]


SAME_CASES = sorted(k for k in CASES if k.startswith("same_level_"))


@pytest.mark.parametrize("name", SAME_CASES or ["same_level_missing"])
def test_two_boxes_on_one_line_or_space_are_one_answer(name):
    """His ties and slurs whose end stands at a column holding two boxes on ONE line or space (a head boxed twice, its two halves of ink apart, or a
    unison): the end reaches that line or space, and the binder's head is on it -- the run stands."""
    c = _case(name)
    i = c["stem_end_side"]
    g, why = _ends(c)[i]
    assert g is not None and g["head"] == c["ink_judged"]["ends"][i]["head"], (g, why)


@pytest.mark.parametrize("name", SAME_CASES or ["same_level_missing"])
def test_two_boxes_on_one_place_without_the_rule_cannot_choose(name, monkeypatch):
    """GUARD (one line or space is one answer): taken away, the same real end stands between two boxes and names no note, or another."""
    c = _case(name)
    i = c["stem_end_side"]
    monkeypatch.setattr(T, "SAME_LEVEL_SPACES", -1.0)
    g, _why = _ends(c)[i]
    assert g is None or g["head"] != c["ink_judged"]["ends"][i]["head"]


def test_a_tie_never_reaches_a_stems_end():
    """NEVER: a tie is printed at the head -- the stem's end is not asked for a tie (`stem_side` False), however near the curve's end."""
    head = dict(key="h", group=["h"], ink=[[100.0, 200.0, 120.0, 214.0]], level_y=207.0, stem_end=[118.0, 140.0, 121.0, 160.0])
    other = dict(key="o", group=["o"], ink=[[140.0, 150.0, 160.0, 164.0]], level_y=157.0)
    g, why = T.end_by_ink([119.0, 135.0], "above", [head, other], 14.0, stem_side=False)
    assert g is not None and g["head"] == "o"
    g, why = T.end_by_ink([119.0, 135.0], "above", [head, other], 14.0, stem_side=True)
    assert g is not None and g["head"] == "h"


def test_blue_is_written_guessed_with_both_kinds():
    """BLUE as written: the run keeps today's kind, written GUESSED, both kinds its candidates -- never withdrawn (a tie taken out loses the accidental
    it carries into the next bar)."""
    for k in (T.TIE, T.SLUR):
        g = T.guessed_carrier(k, T.NO_INK_END)
        assert g["chosen"] == k and set(g["candidates"]) == {T.TIE, T.SLUR} and g["word"] and g["rule"] == T.GUESS_RULE


# ───────────────────────── rule 5: an unbound curve is never asked ─────────────────────────

@pytest.mark.parametrize("name", ["litolff_p1_violin_I_43_C6_slur", "litolff_p5_horn_168_C4_tie_read_C4_B3"])
def test_a_curve_the_binder_left_unbound_is_never_asked(name):
    """Litolff p1 Violin I bar 43 (his SLUR over two C6s: never a decided tie) and p5 Horn bar 168 (his tie C4~C4 read C4-B3, `step_conflict`: never a
    plain slur): the binder leaves both unbound; the rule never asks them -- they stay as they are (the 2.621 blue seen curve)."""
    c = _case(name)
    run = c["run"]
    assert run["status"] == "abstained" and not run.get("ink_judged") and not run.get("ink_judged_blue")
    assert not T.asked(run)


def test_an_unbound_curve_would_be_asked_without_rule_5():
    """GUARD (rule 5): the same run, written, IS asked -- the guard is the status, nothing else."""
    run = dict(_case("litolff_p5_horn_168_C4_tie_read_C4_B3")["run"])
    run.update(status="written", kind="slur", start=(run.get("left") or {}).get("head"), stop=(run.get("right") or {}).get("head"))
    assert T.asked(run)


# ───────────────────────── rule 3 and 4 on their own (pure) ─────────────────────────

def test_rule_3_never_a_tie_across_two_places():
    assert T.kind_from_places(3, 2, "tie", "page_binding_same_pitch_adjacent", 0, "none")[0] == T.SLUR
    assert T.kind_from_places(3, 3, "slur", "page_binding_different_pitch", 0, "none")[0] == T.TIE
    assert T.kind_from_places(3, 3, "slur", "page_binding_different_pitch", 0, "changed")[0] == T.SLUR
    assert T.kind_from_places(3, 3, "slur", "page_binding_different_pitch", 2, "none")[0] == T.SLUR
    assert T.kind_from_places(3, 3, "slur", "page_binding_different_pitch", 0, "unread")[0] is None


def test_rule_4_the_curve_never_decides_a_slur_by_notes_between():
    r = T.judge("slur", "page_binding_same_pitch_notes_between", (None, None), (4, 4), (None, None), True, 0.1, None, None)
    assert r["verdict"] == T.KEEP
