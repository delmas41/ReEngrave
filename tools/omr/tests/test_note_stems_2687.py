"""ROADMAP 2.687 round 2 -- the stem of a note, filed once from its ink (STAGED; `staged/note_stems.py`): GATHER's rows (move 1), the head-stem
decision that reads them (move 2), the one refusal of a box whose ink is a note's stem (move 4).  Three switches, each built OFF.

Every case is REAL: a crop of the page's own ink at a place Sean has judged (full-size Litolff pages 1, 7, 8, 9; Brahms page 1), with the saved
GATHER rows the step and the deciders read there (the detector's boxes, the cell stem rows, the barline and page-stroke claims) and the pitch and
written value his bar truth gives each note.  Nothing is a drawing.  The fixture holds the crops and rows themselves, so the tests read no page
and no record.  Each test says what it can fail on (CLAUDE.md rule 7), and each switch is tried ON and unset.
"""
from __future__ import annotations

import base64
import gzip
import json
import os

import numpy as np
import pytest

from tools.omr.staged import adjudicate as A
from tools.omr.staged import note_stems as NS
from tools.omr.staged.adjudicators.family_precision import BOX_IS_A_NOTE_STEM
from tools.omr.staged.record import Log, Outcome, Q, Subject

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "note_stems_2687.json.gz")
SWITCHES = (NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
MINE = ("stem_ink_touches_the_head", "stem_meets_the_head_by_a_weaker_sign", "stem_beside_a_sign_leg_set_aside", "two_stems_touch_the_head", "no_stem_ink_touches_the_head",
        "no_note_stem_row", "note_stem_has_no_cell_row")


@pytest.fixture(scope="module")
def cases():
    with gzip.open(FIXTURE, "rt") as f:
        return json.load(f)


def _log_of(case):
    """the saved GATHER rows of the place, in their order, on a fresh log; and the page's ink (the crop set in an empty page)"""
    log = Log()
    for r in sorted(case["rows"], key=lambda r: int(r["id"].split(":")[-1])):
        log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], **r["detail"])
    h, w = case["shape"]
    crop = np.unpackbits(np.frombuffer(base64.b64decode(case["ink"]), np.uint8))[:h * w].reshape(h, w).astype(bool)
    ink = np.zeros(tuple(case["page_shape"]), bool)
    x0, y0 = case["origin"]
    ink[y0:y0 + h, x0:x0 + w] = crop
    staves = {}
    for r in case["rows"]:
        if r["quantity"] == "staff_lines":
            _k, _p, s, i = r["subject"].split("/")
            staves[(int(s), int(i))] = [float(v) for v in r["value"]]
    return log, ink, staves


def _filed(case, monkeypatch, *on):
    """the place with the GATHER step run on it under the switches `on`"""
    for k in SWITCHES:
        monkeypatch.setenv(k, "0")
    for k in on:
        monkeypatch.setenv(k, "1")
    log, ink, staves = _log_of(case)
    summary = NS.file_page(log, case["page"], None, staves, ink=ink)
    return log, summary


def _at(log, key):
    sub = Subject.from_key(key)
    rows = log.rows(Q.NOTE_STEM_AT, sub)
    return (rows[-1] if rows else None), log.refusals(Q.NOTE_STEM_AT, sub)


def _head_stem(log, key):
    A._ensure_decisions()
    return A.adjudicate_one(log, A.REGISTRY[Q.HEAD_STEM], Subject.from_key(key))


def _ruling(log, key):
    row, refused = _at(log, key)
    return NS.head_stem_ruling(None if row is None else row.detail, abstained=bool(refused) and row is None)


# ---------------------------------------------------------------- the switches

def test_the_three_switches_are_on_unless_turned_off(monkeypatch):
    """Landed ON 2026-12-29: fails when any of the three is off by default, or reads anything but `0/false/no/off` as off."""
    for env, fn in ((NS.ENV, NS.enabled), (NS.ENV_JOIN, NS.join_enabled), (NS.ENV_BOX, NS.box_enabled)):
        monkeypatch.delenv(env, raising=False)
        assert fn() is True
        for v in ("", "1", "true", "yes", "on"):
            monkeypatch.setenv(env, v)
            assert fn() is True, (env, v)
        for v in ("0", "false", "no", "off"):
            monkeypatch.setenv(env, v)
            assert fn() is False, (env, v)


def test_unset_the_gather_step_files_nothing(cases, monkeypatch):
    """Fails when the GATHER hook files a row, or touches its page, with the switch unset (the unset arm must be the file as it was)."""
    for k in SWITCHES:
        monkeypatch.setenv(k, "0")
    log, _ink, _staves = _log_of(cases["litolff_p9_bassoon_279"])
    before = len(log.all_rows())
    assert NS.gather_note_stems(log, None, (), {}) is None          # returns before it looks at the page
    assert len(log.all_rows()) == before


# ---------------------------------------------------------------- move 1: what GATHER files

@pytest.mark.parametrize("name", ["litolff_p9_bassoon_279", "litolff_p1_violin_20", "brahms_p1_timpani_8"])
def test_every_stem_is_filed_once_with_its_heads_and_its_ink_claimed(cases, monkeypatch, name):
    """Fails when a stem is filed twice, has no claim of its own, claims a page stroke an earlier mark already claimed (a later reader marks
    claimed ink, never takes it), or a head of Sean's that carries a stem is left without one."""
    case = cases[name]
    log, summary = _filed(case, monkeypatch, NS.ENV)
    page = Subject.from_key("page/%d" % case["page"])
    stems = log.rows(Q.NOTE_STEM, page)
    assert stems and len({r.value for r in stems}) == len(stems) == summary["stems"]
    earlier = NS.claimed_page_strokes(log, case["page"])
    claims = [r for r in log.rows(Q.CLAIMED_AREA, page) if (r.detail or {}).get("source") == NS.SOURCE]
    assert sorted(r.value for r in claims) == sorted(r.value for r in stems)
    for r in claims:
        assert r.detail["owner"] == "stem" and r.detail["unit"] == "page_ink" and r.detail["standing"] == "READ"
        assert not set(r.detail["page_strokes"]) & set(earlier), r.value
    for r in stems:
        assert r.detail["heads"] and r.detail["tip"]["kind"] in ("beam", "flag", "bare", "cannot_tell", "not_read")
        for h in r.detail["heads"]:
            assert h["by"] in ("touch", "hair", "rim", "end", "break")
    joined = 0
    for key, his in case["his"].items():
        if his["type"] in ("whole", "breve"):
            continue
        row, _refused = _at(log, key)
        joined += int(row is not None and bool(row.value))
    assert joined >= len([h for h in case["his"].values() if h["type"] not in ("whole", "breve")]) - 1, name


@pytest.mark.parametrize("name,box", [
    ("litolff_p9_bassoon_279", "glyph/9/0/2/5/3"),      # full-size Litolff page 9, Bassoon bar 279: his F4 + A-flat 4
    ("litolff_p7_horn_236", "glyph/7/1/4/8/1"),         # page 7, Horn bar 236: a third box between two half heads
])
def test_three_boxes_on_the_ink_of_two_touching_heads_are_filed_as_two_heads(cases, monkeypatch, name, box):
    """PROBE DL.  Two black heads touch on one stem and the detector draws a third box across the place they meet.  The stem's row must say the
    ink holds TWO heads there and name the boxes that stand on it -- and it must take nothing away: the box stays on its stem (which box is the
    one too many is the head counter's to say).  Fails when the place is not marked, or when a box is dropped."""
    log, _summary = _filed(cases[name], monkeypatch, NS.ENV)
    row, _refused = _at(log, box)
    assert row is not None and row.value, "the middle box is still on its stem"
    c = row.detail["crowded"]
    assert c["why"] == "three_boxes_on_the_ink_of_two_heads" and c["heads_by_ink"] == 2
    assert box in c["boxes"] and len(c["heads"]) == 2
    assert c["ink_rows_sp"] < 2.9
    for k in c["heads"]:                                 # the two outer heads stand on the same stem
        r2, _ = _at(log, k)
        assert r2 is not None and set(r2.value) & set(row.value)


def test_a_real_three_note_chord_on_one_stem_stays_three(cases, monkeypatch):
    """THE OTHER WAY.  Litolff page 1, Violin I bar 20: his A-flat 3, F-sharp 4 and C5 on one stem.  Fails when any of the three is marked
    as standing on the ink of two heads, or the three do not share one stem."""
    case = cases["litolff_p1_violin_20"]
    log, _summary = _filed(case, monkeypatch, NS.ENV)
    three = [k for k, h in case["his"].items() if h["who"] == "Violin I" and h["bar"] == "20"]
    assert len({case["his"][k]["pitch"] for k in three}) == 3
    stems = []
    for k in three:
        row, _refused = _at(log, k)
        assert row is not None and "crowded" not in row.detail, k
        stems.append(set(row.value))
    assert set.intersection(*stems)


def test_the_next_notes_stem_brushing_a_head_is_not_that_heads_stem(cases, monkeypatch):
    """LITOLFF MERGES.  Page 1, Violin II bar 17, four beamed eighths set close: each head's edge reaches the stem of the note before it.
    A head stands LEFT of a stem that goes up; the upright it stands RIGHT of is the neighbour's.  Fails when a head of the bar is left with
    two stems (it was, before the stem convention was asked head by head) or with none."""
    case = cases["litolff_p1_violin2_17"]
    log, _summary = _filed(case, monkeypatch, NS.ENV)
    seen = 0
    for key, his in case["his"].items():
        if his["who"] != "Violin II" or his["bar"] != "17":
            continue
        got = _ruling(log, key)
        assert got["outcome"] == "decided" and got["reason"] == "stem_ink_touches_the_head", (key, got["reason"])
        assert len(got["stems"]) == 1 and got["stems"][0]["side"] == "left"
        seen += 1
    assert seen >= 4


def test_one_head_with_a_stem_up_and_a_stem_down_is_two_voices(cases, monkeypatch):
    """Page fact (Sean 2026-10-10): "When one note has stems going up and down it is always 2 voices".  Litolff page 1, Flutes: the head
    touches a stem that goes up on its right and one that goes down on its left.  Fails when the two are collapsed to one, or the voices are
    not named."""
    case = cases["litolff_p1_flutes_two_voices"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    got = _ruling(log, case["focus"])
    assert got["outcome"] == "narrowed" and got["reason"] == "unison_two_voices"
    assert sorted(got["voices"].values()) == ["down", "up"]


@pytest.mark.parametrize("name,who", [("brahms_p1_clarinet_8", "a sharp's leg, Breitkopf"), ("brahms_p1_bassoon_8", "a flat's back, Breitkopf"),
                                      ("litolff_p9_clarinet_283", "a sign's leg, Litolff")])
def test_the_leg_of_a_sign_before_the_head_is_not_a_stem(cases, monkeypatch, name, who):
    """A sign stands before its note on legs of its own, and the nearer one meets the head.  Brahms page 1, Clarinet bar 8 (his A4 eighth,
    the upper head of a chord on one stem up): the sharp's leg stands at the head's left running down, exactly where a second voice's stem
    would -- the first read with the switch ON called the head "two voices" and the bar was written nine notes too many.  GATHER files that
    the upright stands inside the sign's box as the lesser part of its ink; the rule gives the head its other upright.  Fails when the head
    is left with two stems, when the stem kept is the leg, or when the leg is dropped without being filed ([4.2])."""
    case = cases[name]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    row, _refused = _at(log, case["focus"])
    legs = [j for j in row.detail["joins"] if j.get("in_sign_box")]
    assert len(row.detail["joins"]) == 2 and len(legs) == 1
    assert legs[0]["in_sign_box"]["inside"] >= NS.SIGN_LEG_INSIDE_MIN and legs[0]["in_sign_box"]["share"] < NS.SIGN_LEG_SHARE_MAX
    got = _ruling(log, case["focus"])
    # ROUND 3 (the manager's ruling on the cut-offs, [4.7]): the leg is set aside, and the head's other upright is its ONE candidate --
    # NARROWED, never decided by the setting-aside, until a third publisher confirms the cut
    assert got["outcome"] == "narrowed" and got["reason"] == "stem_beside_a_sign_leg_set_aside"
    assert [j["stem"] for j in got["stems"]] == [j["stem"] for j in row.detail["joins"] if not j.get("in_sign_box")]
    assert got["set_aside"] == [dict(note_stem=legs[0]["stem"], why="a_leg_of_the_sign_before_the_head", sign=legs[0]["in_sign_box"]["key"], free=legs[0].get("free"))]
    v = _head_stem(log, case["focus"])
    assert v.outcome is not Outcome.DECIDED and v.reason == "stem_beside_a_sign_leg_set_aside" and v.detail["set_aside"] == got["set_aside"]


def test_a_stem_standing_in_a_signs_box_stays_the_stem_of_a_head_with_no_other(cases, monkeypatch):
    """THE NEVER of the rule above.  Litolff page 8, Violin bar 248 (his F5 eighth, written right today): the head's ONE upright stands
    inside a flat's box as the lesser part of that box's ink -- and it is the note's real stem.  A box only says where to look: with no
    other upright at the head nothing is set aside.  Fails when the stem is taken from the head."""
    case = cases["litolff_p8_violin_248"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    row, _refused = _at(log, case["focus"])
    assert len(row.detail["joins"]) == 1 and row.detail["joins"][0].get("in_sign_box")
    got = _ruling(log, case["focus"])
    assert got["outcome"] == "decided" and "set_aside" not in got and got["stems"][0]["stem"] == row.detail["joins"][0]["stem"]


def test_two_voices_a_third_apart_are_never_read_as_one_head_in_two_voices(cases, monkeypatch):
    """Two voices on one staff a third apart, the heads' ink run together (BREITKOPF: Brahms page 1, Bassoon bar 12 -- his E-flat 3 with the
    stem up, his C3 with the stem down).  Each head meets BOTH stems through the other head's ink; each stem's own line ends AT one head and
    a whole head short of the other.  Page fact (2026-10-10): one head with a stem up and a stem down is two voices -- both stems LEAVE that
    head.  Here neither head has both stems leaving it, so neither is a unison.  Round 3 left both NARROWED (its rule rested on a Brahms cut-off, [4.7]); round 5
    decides them by Sean's convention (2026-11-14, "Always when it is 2 voices"): E-flat 3 the up stem, C3 the down stem, as he named them.
    Fails when either head is read "one head, two voices" (the bar was written two notes too many), or takes the other's stem.
    BOTH WAYS: in Clarinet bar 8 the lower head of a chord on ONE stem keeps that stem though it ends a head short of it."""
    case = cases["brahms_p1_bassoon_12"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    upper, lower = "glyph/1/0/3/4/11", "glyph/1/0/3/4/12"
    assert (case["his"][upper]["pitch"], case["his"][lower]["pitch"]) == ("Eb3", "C3")
    for k in (upper, lower):
        row, _refused = _at(log, k)
        assert len(row.detail["joins"]) == 2 and min(j["reach"] for j in row.detail["joins"]) <= NS.A_HEAD_SHORT
        got = _ruling(log, k)
        assert got["outcome"] == "decided" and got["reason"] == (NS.UPPER_VOICE if k == upper else NS.LOWER_VOICE) and "set_aside" not in got, (k, got["reason"])
        assert _head_stem(log, k).reason != "unison_two_voices"
    chord = cases["brahms_p1_clarinet_8"]
    log, _summary = _filed(chord, monkeypatch, NS.ENV, NS.ENV_JOIN)
    low, up = "glyph/1/0/2/0/15", "glyph/1/0/2/0/22"                                        # his F-sharp 4 under his A4, one stem
    assert (chord["his"][low]["pitch"], chord["his"][up]["pitch"]) == ("F#4", "A4")
    row, _refused = _at(log, low)
    assert len(row.detail["joins"]) == 1 and row.detail["joins"][0]["reach"] <= NS.A_HEAD_SHORT
    g_low = _ruling(log, low)
    assert g_low["outcome"] == "decided" and "set_aside" not in g_low


# ---------------------------------------------------------------- round 3: the right notes that lost a decided stem, by cause

def test_a_line_through_two_whole_staves_is_no_heads_stem(cases, monkeypatch):
    """Page fact (Sean 2026-11-13): a stem belongs to its note's own staff.  Full-size Litolff page 1, Viola bar 18 (his eighth, right
    today): a barline the page-wide pass did not claim runs through the Viola staff and the next and meets the head's rim beside the head's
    own stem -- round 2 read "two stems" and lost the decided stem.  Fails when the line is joined to the head, or the head loses its stem.
    NEVER: a far chord's long stem that fills one staff only stays a stem (the three-note chord test above)."""
    case = cases["litolff_p1_viola_18_barline"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    row, _refused = _at(log, case["focus"])
    assert row is not None and len(row.detail["joins"]) == 1 and row.detail["joins"][0]["by"] == "touch"
    got = _ruling(log, case["focus"])
    assert got["outcome"] == "decided" and got["reason"] == "stem_ink_touches_the_head"


@pytest.mark.parametrize("name,who", [("litolff_p8_flute_248", "the next chord's stem, Litolff"),
                                      ("litolff_p3_clarinet_110", "a flag's tail curling back up, Litolff (the stem also meets a head of the staff below)"),
                                      ("brahms_p4_bassoon_71", "a flag's tail curling back up, Breitkopf")])
def test_an_upright_running_past_the_head_both_ways_is_judged_by_its_own_way(cases, monkeypatch, name, who):
    """Page fact: stem up -> the head stands left of it; stem down -> right of it.  An upright that runs on past a head BOTH ways is judged by
    its own way -- its free end, read over its OTHER heads of the same staff: the next chord's stem brushing this head in a tight bar, and the
    flag of a down-stem chord curling back up to its lower head, run past the head both ways and stand on the wrong side of it for THEIR way.
    Round 2 read "two stems" at each of these heads (all his notes, right today) and lost the decided stem.  Fails when the head keeps two
    stems or loses its own."""
    case = cases[name]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    row, _refused = _at(log, case["focus"])
    assert row is not None and len(row.detail["joins"]) == 1, [(j["stem"], j["side"]) for j in row.detail["joins"]]
    got = _ruling(log, case["focus"])
    assert got["outcome"] == "decided" and got["stems"][0]["side"] == "right" and got["stems"][0]["free"] == "bottom"      # its own down stem


def test_a_stem_that_ends_in_a_hollow_head_decides_and_in_a_black_box_only_narrows(cases, monkeypatch):
    """A half note hangs on its stem by its tip: the stem ENDS in the hollow head (full-size Litolff page 2, Oboes bar 49, his half, right
    today).  Looked at on all three publishers: every such join on a hollow head is the head's own stem -- it decides.  NEVER a black box:
    Brahms page 1, a box called a black head drawn on a flag's ink (no note of his) -- a stem ends in its ink, and that only narrows."""
    case = cases["litolff_p2_oboes_49"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    row, _refused = _at(log, case["focus"])
    assert len(row.detail["joins"]) == 1 and row.detail["joins"][0]["by"] == "end" and row.detail["joins"][0]["head_cls"].startswith("noteheadHalf")
    assert _ruling(log, case["focus"])["outcome"] == "decided"
    case = cases["brahms_p1_black_box_on_a_flag"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    row, _refused = _at(log, case["focus"])
    assert len(row.detail["joins"]) == 1 and row.detail["joins"][0]["by"] == "end" and row.detail["joins"][0]["head_cls"].startswith("noteheadBlack")
    got = _ruling(log, case["focus"])
    assert got["outcome"] == "narrowed" and got["reason"] == "stem_meets_the_head_by_a_weaker_sign"


def test_a_unison_head_in_a_two_voice_bar_is_two_voices(cases, monkeypatch):
    """Full-size Litolff page 3, Flute bar 110: his bar is two voices ("Bb5+Eb6/8 G6/8*3 || s/8 G6/8*3"), the G6 eighths printed once with a
    stem up and a stem down.  Today the head is decided to ONE stem (the second voice's copy is lost); read from the ink it is narrowed to
    the two voices -- the unison rule then writes both.  Fails when the head is collapsed to one stem."""
    case = cases["litolff_p3_flute_110_unison"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    got = _ruling(log, case["focus"])
    assert got["outcome"] == "narrowed" and got["reason"] == "unison_two_voices" and sorted(got["voices"].values()) == ["down", "up"]


def test_the_second_stem_of_one_head_is_never_taken_for_the_other_stems_flag(cases, monkeypatch):
    """Round 4.  Full-size Litolff page 7, Oboe bar 242 (his 243, "F5/8 Ab5/8*3 || F5/8 Ab5/8*3"): the F5 eighth of both oboes is one head
    with a stem up and a stem down, each with its own flag.  The down stem's flag curls back up to the head and meets the up stem; round 3
    filed the up stem as that flag's tail, the head kept the down stem alone, the upper voice lost its F5 and the tie from bar 241.  A flag
    hangs from its stem's free end and curls back toward the head; an upright that leaves the head the OTHER way, as far as a stem's free end
    runs, is the other voice's stem.  Fails when the up stem is held as a flag, or the head is not two voices.  (The flag tails that ARE
    tails -- Litolff page 3 Clarinet bar 110, Brahms page 4 Bassoon bar 71 -- stay set aside: the test above.)"""
    case = cases["litolff_p7_oboes_242_unison_flags"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    row, _refused = _at(log, case["focus"])
    assert row is not None and len(row.detail["joins"]) == 2, None if row is None else [(j["stem"], j["side"], j["free"]) for j in row.detail["joins"]]
    got = _ruling(log, case["focus"])
    assert got["outcome"] == "narrowed" and got["reason"] == "unison_two_voices" and sorted(got["voices"].values()) == ["down", "up"]
    flagged = [r for r in log.rows(Q.NOTE_STEM, Subject.from_key("page/7")) if (r.detail or {}).get("tip", {}).get("kind") == "flag"
               and case["focus"] in [h["key"] for h in r.detail["heads"]]]
    assert flagged, "the down stem keeps its own flag"


def test_no_stem_ink_at_a_head_is_an_abstention_never_a_value(cases, monkeypatch):
    """CLAUDE [2.8].  Fails when a head no stem's ink touches gets anything but an abstention from GATHER and from the rule -- and when the
    rule answers for a box the reader filed no row for."""
    silent = 0
    for name, case in cases.items():
        log, _summary = _filed(case, monkeypatch, NS.ENV)
        for r in case["rows"]:
            if r["quantity"] != "glyph_box" or r["detail"].get("category") != "notehead":
                continue
            row, refused = _at(log, r["subject"])
            assert (row is None) != (not refused), r["subject"]          # one or the other, never both, never neither
            if row is None:
                silent += 1
                got = _ruling(log, r["subject"])
                assert got["outcome"] == "abstained" and got["reason"] == "no_stem_ink_touches_the_head" and got["stems"] == []
    assert silent >= 3
    assert NS.head_stem_ruling(None, abstained=False) == dict(outcome="abstained", reason="no_note_stem_row", stems=[])


# ---------------------------------------------------------------- move 2: the head-stem decision

@pytest.mark.parametrize("name", ["litolff_p9_bassoon_279", "litolff_p1_violin_20", "litolff_p1_violin2_17"])
def test_with_the_switch_on_the_head_stem_is_the_stem_whose_ink_touches_the_head(cases, monkeypatch, name):
    """ON.  Fails when a head of Sean's that the ink joins to one stem by a plain touch is not DECIDED on that stem, when the value is not a
    `Q.STEM` row of the head's own cell, or when two heads of one chord carry different strings."""
    case = cases[name]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    decided, by_stem = 0, {}
    for key in case["his"]:
        got = _ruling(log, key)
        v = _head_stem(log, key)
        assert v.reason in MINE + ("unison_two_voices",), (key, v.reason)
        if got["outcome"] != "decided":
            assert v.outcome is not Outcome.DECIDED
            continue
        assert v.outcome is Outcome.DECIDED and v.reason == "stem_ink_touches_the_head"
        parts = key.split("/")
        cell_rows = {r.id for r in log.rows(Q.STEM, Subject.from_key("cell/" + "/".join(parts[1:5])))}
        assert v.value in cell_rows
        assert v.detail["note_stem"] == got["stems"][0]["stem"] and v.detail["by"] == "touch"
        by_stem.setdefault((tuple(parts[1:5]), v.detail["note_stem"]), set()).add(v.value)
        decided += 1
    assert decided >= 3
    assert all(len(ids) == 1 for ids in by_stem.values())


def test_unset_the_head_stem_decision_does_not_read_the_stem_rows(cases, monkeypatch):
    """UNSET.  The GATHER rows are on the record (move 1 ON) and move 2's switch is unset: the decision must answer exactly as it does on a
    record without them.  Fails when any verdict differs, or carries one of move 2's reasons."""
    case = cases["litolff_p9_bassoon_279"]
    with_rows, _summary = _filed(case, monkeypatch, NS.ENV)
    without, _ink, _staves = _log_of(case)
    n = 0
    for key in case["his"]:
        a, b = _head_stem(with_rows, key), _head_stem(without, key)
        assert (a.outcome, a.reason) == (b.outcome, b.reason), key
        assert a.reason not in MINE
        n += 1
    assert n >= 4


def test_two_heads_a_second_apart_on_one_stem_are_both_decided_on_that_stem(cases, monkeypatch):
    """2.300 tile 7 (two half notes a second apart, one chord).  The old box join inferred the far head's stem from the geometry of
    a second; its INK touches the one stem.  Fails when either head is not DECIDED on the same stem row, which the chord grouper
    needs to write one chord."""
    case = cases["litolff_p1_second_on_one_stem"]
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    got = [_head_stem(log, key) for key in case["his"]]
    assert [(v.outcome, v.reason) for v in got] == [(Outcome.DECIDED, "stem_ink_touches_the_head")] * 2
    assert got[0].value == got[1].value


# ---------------------------------------------------------------- move 4: a box whose ink is a note's stem

#: REAL marks of the crops, each looked at on the page: quarter rests and a whole rest standing in their bars, signs standing before their notes
REAL_RESTS = {"litolff_p1_flutes_two_voices": ("glyph/1/0/0/2/4", "glyph/1/0/0/3/1", "glyph/1/0/0/4/3"),      # three quarter rests, Flutes bars 20-22
              "brahms_p1_timpani_8": ("glyph/1/0/7/0/4",),                                                   # a whole rest, the staff above the Timpani
              "litolff_p8_flat_box_on_a_stem": ("glyph/8/0/5/0/2",)}                                         # a whole rest, Trumpet bar 247
REAL_SIGNS = {"litolff_p1_flutes_two_voices": ("glyph/1/0/0/4/4",),                                          # a natural before its note
              "brahms_p1_timpani_8": ("glyph/1/0/9/0/22", "glyph/1/0/9/0/19"),                               # a sharp and a natural, Violin bar 8
              "litolff_p1_violin2_17": ("glyph/1/0/8/0/9", "glyph/1/0/9/0/9")}                               # two flats, Violin II and Viola bar 17


def _box_cases(cases, monkeypatch, quantity, on_stems, real, *switches):
    """(refused under the one reason, real marks left alone) over the fixture, the GATHER rows filed under `switches`"""
    A._ensure_decisions()
    spec = A.REGISTRY[quantity]
    refused, kept = {}, []
    for name, case in cases.items():
        if name not in on_stems and name not in real:
            continue
        log, _summary = _filed(case, monkeypatch, *switches)
        for key in on_stems.get(name, ()):
            row, _refused = _at(log, key)
            refused[key] = (row, NS.box_on_stem(None if row is None else row.detail), A.adjudicate_one(log, spec, Subject.from_key(key)))
        for key in real.get(name, ()):
            row, _refused = _at(log, key)
            kept.append((key, NS.box_on_stem(None if row is None else row.detail), A.adjudicate_one(log, spec, Subject.from_key(key))))
    return refused, kept


def test_a_rest_box_drawn_on_a_stem_is_refused_as_that_stem_and_real_rests_stay(cases, monkeypatch):
    """Brahms page 1, Timpani bar 8: three quarter-rest boxes drawn on the stems of beamed eighths.  ON: each is refused under the ONE reason,
    and the verdict names the stem, its heads and what the box was called ([4.2]).  THE OTHER WAY: the real rests of the crops (three quarter
    rests, two whole rests) are not called a stem's.  UNSET: the reason is never given.  Fails on any of the three."""
    on_stems = {"brahms_p1_timpani_8": ("glyph/1/0/7/0/10", "glyph/1/0/7/0/11", "glyph/1/0/7/0/15")}
    refused, kept = _box_cases(cases, monkeypatch, Q.REST_IS_NOT_A_REST, on_stems, REAL_RESTS, NS.ENV, NS.ENV_BOX)
    assert len(refused) == 3 and len(kept) == 5
    for key, (row, got, v) in refused.items():
        assert got is not None and got["was"] == "restQuarter" and got["heads"], key
        assert v.outcome is Outcome.DECIDED and v.value is True and v.reason == BOX_IS_A_NOTE_STEM
        assert v.detail["was"] == "restQuarter" and v.detail["stem_heads"] and v.detail["note_stem"] == row.value[0]
    for key, got, v in kept:
        assert got is None and v.reason != BOX_IS_A_NOTE_STEM, key
    refused, _kept = _box_cases(cases, monkeypatch, Q.REST_IS_NOT_A_REST, on_stems, {}, NS.ENV)          # move 4 unset, the marks on the record
    assert all(v.reason != BOX_IS_A_NOTE_STEM for _row, _got, v in refused.values())


def test_a_sign_box_drawn_on_a_stems_tip_is_refused_as_that_stem_and_real_signs_stay(cases, monkeypatch):
    """Litolff page 8, bar 247 (the Bassoon and Horn staves): a flat box drawn on the top of a stem.  ON: refused under the ONE reason, the
    stem named.  THE OTHER WAY: the real signs of the crops -- a natural, a sharp and two flats standing before their notes, one of them
    touching the stem beside it -- are NOT called a stem's.  UNSET: the reason is never given."""
    on_stems = {"litolff_p8_flat_box_on_a_stem": ("glyph/8/0/3/0/17",)}
    refused, kept = _box_cases(cases, monkeypatch, Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL, on_stems, REAL_SIGNS, NS.ENV, NS.ENV_BOX)
    assert len(refused) == 1 and len(kept) == 5
    for key, (row, got, v) in refused.items():
        assert got is not None and got["share"] >= NS.BOX_SHARE_MIN and got["left_over_share"] <= NS.BOX_LEFT_OVER_MAX
        assert v.outcome is Outcome.DECIDED and v.value is True and v.reason == BOX_IS_A_NOTE_STEM
        assert v.detail["note_stem"] == row.value[0] and v.detail["was"].startswith("accidental")
    for key, got, v in kept:
        assert got is None and v.reason != BOX_IS_A_NOTE_STEM, key
    refused, _kept = _box_cases(cases, monkeypatch, Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL, on_stems, {}, NS.ENV)
    assert all(v.reason != BOX_IS_A_NOTE_STEM for _row, _got, v in refused.values())


def test_the_box_rule_needs_both_the_share_and_little_left_over():
    """The rule itself, on its two cuts: most of the box's ink is the stem's AND too little is left beside the stem to be a mark of its own.
    Fails when either cut alone refuses (a flat's bowl beside a stem its upright touches is left-over ink: the flat stays)."""
    row = dict(role="ink_of_a_stem", cls="accidentalFlat", share=0.8, left_over_share=0.1, heads=["glyph/1/0/0/0/1"])
    assert NS.box_on_stem(row) == dict(was="accidentalFlat", share=0.8, left_over_share=0.1, heads=["glyph/1/0/0/0/1"])
    assert NS.box_on_stem(dict(row, share=NS.BOX_SHARE_MIN - 0.01)) is None
    assert NS.box_on_stem(dict(row, left_over_share=NS.BOX_LEFT_OVER_MAX + 0.01)) is None
    assert NS.box_on_stem(dict(row, role="head")) is None
    assert NS.box_on_stem(None) is None


# ---------------------------------------------------------------- round 4: one reader per stem (the page stem's free end)

class _Row:
    def __init__(self, rid, tip, free="top"):
        self.id, self.detail = rid, {"tip": tip, "free": free}


def _join(stem, by="touch"):
    return {"stem": stem, "by": by, "cell_stem": "obs:%d" % stem, "side": "right"}


@pytest.mark.parametrize("tip, want", [
    ({"kind": "beam", "levels": 2}, (2, 0)),
    ({"kind": "flag", "hooks": 1}, (0, 1)),
    ({"kind": "bare"}, (0, 0)),
])
def test_the_count_is_what_hangs_at_the_decided_stems_free_end(tip, want):
    got = {"outcome": "decided", "reason": "stem_ink_touches_the_head"}
    tc = NS.tip_count(got, [(_join(7), _Row("obs:1", tip))])
    assert (tc["levels"], tc["hooks"]) == want


@pytest.mark.parametrize("tip", [{"kind": "cannot_tell", "why": "a_slab_at_the_tip"}, {"kind": "not_read", "why": "no_free_end"}])
def test_an_end_the_page_cannot_tell_is_never_no_beam(tip):
    got = {"outcome": "decided", "reason": "stem_ink_touches_the_head"}
    assert NS.tip_count(got, [(_join(7), _Row("obs:1", tip))]) is None


def test_a_narrowed_stem_gives_no_count():
    got = {"outcome": "narrowed", "reason": "stem_meets_the_head_by_a_weaker_sign"}
    assert NS.tip_count(got, [(_join(7, "hair"), _Row("obs:1", {"kind": "beam", "levels": 1}))]) is None


def test_one_head_of_two_voices_takes_the_one_read_end_and_never_two_disagreeing():
    got = {"outcome": "narrowed", "reason": "unison_two_voices"}
    # Litolff page 7 Oboe bar 241: the up stem's end is a slab the page cannot tell, the down stem carries one beam
    tc = NS.tip_count(got, [(_join(462), _Row("obs:1", {"kind": "cannot_tell"})), (_join(495), _Row("obs:2", {"kind": "beam", "levels": 1}, "bottom"))])
    assert tc["levels"] == 1 and tc["cannot_tell"] == 1
    assert NS.tip_count(got, [(_join(1), _Row("obs:1", {"kind": "beam", "levels": 1})), (_join(2), _Row("obs:2", {"kind": "bare"}, "bottom"))]) is None


def test_each_voice_of_a_two_voice_head_takes_its_own_stems_count():
    # Litolff page 1 Oboes bar 22 (his "r/8 Ab5/8*3 || r/8 Ab5/8*3"): the head's two stems each carry one beam; each voice is counted from its own
    got = {"outcome": "narrowed", "reason": "unison_two_voices"}
    tc = NS.tip_count(got, [(_join(54), _Row("obs:1", {"kind": "beam", "levels": 1}, "top")), (_join(69), _Row("obs:2", {"kind": "beam", "levels": 1}, "bottom"))])
    assert tc["voices"] == {"up": [1, 1], "down": [1, 1]}


class _Rec:
    def __init__(self, v):
        self.v = v

    def verdict(self, q, sub):
        return self.v.get((q, sub))

    def verdicts_of(self, q):
        return [dict(v, subject=s) for (qq, s), v in self.v.items() if qq == q]


@pytest.mark.parametrize("outcome, cands", [("abstained", []), ("narrowed", [{"value": "obs:9", "support": 1.0}])])
def test_a_head_met_by_a_weaker_sign_carries_its_one_stem_only_with_the_switch(monkeypatch, outcome, cands):
    # Litolff page 2 Flutes bar 51 (his "D6+F6/4"): D6 meets its chord's stem by a hairline; the record keeps the single survivor as an abstention
    from tools.omr.staged import export as E
    from tools.omr.staged.record import Q
    for name in ("_page_own_heads", "_kept_by_ledger_ink_heads", "_found_head_stem_mates"):
        monkeypatch.setattr(E, name, lambda rec: {})
    sub = "glyph/2/0/0/2/5"
    rec = _Rec({(Q.HEAD_STEM, sub): {"outcome": outcome, "value": None, "reason": "stem_meets_the_head_by_a_weaker_sign", "candidates": cands,
                                      "detail": {"stem": "obs:9"}}})
    monkeypatch.setenv(NS.ENV_JOIN, "0")
    assert E.NARROWED_STEM_KEY not in E._stem_facts_of(rec, sub)
    monkeypatch.setenv(NS.ENV_JOIN, "1")
    assert E._stem_facts_of(rec, sub)[E.NARROWED_STEM_KEY]["stem"] == "obs:9"
    rec.v[(Q.HEAD_STEM, sub)]["reason"] = "no_stem_ink_touches_the_head"
    assert E.NARROWED_STEM_KEY not in E._stem_facts_of(rec, sub)


# ---------------------------------------------------------------- round 5: the two losses landing run 13's judged replay found (Brahms page 0)

def test_two_voices_a_third_apart_the_upper_head_takes_the_up_stem(cases, monkeypatch):
    """Brahms page 0, Viola bar 3 (his stem-finder tile 10, 2026-10-11: *"2 notes a 3rd apart - 2 voices. The top one has a stem going up and
    the bottom has a stem going down"*; page fact 2026-11-14, general).  The down stem's ink reaches the UPPER head through the lower head's ink,
    so the upper head meets both stems; round 4 left it NARROWED (right -> marked).  ON: the upper head is DECIDED on the up stem (the up stem
    touches no head below it, the down stem stands on a head below it and runs no way past the upper head), the lower head on its own down
    stem.  CONTROL (rows as round 4 filed them, without the other heads of each stem): narrowed again.  Fails on any of the three."""
    case = cases["brahms_p0_viola_3_two_voices"]
    upper, lower = "glyph/0/0/11/2/7", "glyph/0/0/11/2/4"
    assert (case["his"][upper]["stem"], case["his"][lower]["stem"]) == ("up", "down")
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    up_row, _r = _at(log, upper)
    assert len(up_row.detail["joins"]) == 2
    got = _ruling(log, upper)
    assert got["outcome"] == "decided" and got["reason"] == NS.UPPER_VOICE
    way = {j["stem"]: ("up" if j["past_up"] > j["past_down"] else "down") for j in up_row.detail["joins"]}
    assert way[got["stems"][0]["stem"]] == "up" and got["other_voice"][0]["stem"] != got["stems"][0]["stem"]
    v = _head_stem(log, upper)
    assert v.outcome is Outcome.DECIDED and v.reason == NS.UPPER_VOICE
    low = _ruling(log, lower)
    assert low["outcome"] == "decided" and low["stems"][0]["stem"] != got["stems"][0]["stem"]
    old = dict(up_row.detail, joins=[{k: x for k, x in j.items() if k not in ("stem_heads", "head_rows")} for j in up_row.detail["joins"]])
    assert NS.head_stem_ruling(old, abstained=False)["outcome"] == "narrowed"        # CONTROL: the round-4 rows cannot tell


def test_two_heads_whose_ink_runs_together_take_the_stem_whose_line_stops_at_them(cases, monkeypatch):
    """Brahms page 1, Bassoon bar 12 (his E-flat 3 over C3) and Horn bar 8 (B4 over G4): the two heads' ink runs together, so each stem reaches BOTH
    heads; but there are two uprights, the up stem's line stops at the upper head and the down stem's starts at the lower.  Upper head up, lower
    head down (page fact 2026-11-14).  CONTROL (no line rows, as filed before): both stay narrowed.  THE NEVER, on real ink: Litolff page 1, one
    head boxed twice with a stem each way (the lines pass each other) is not two heads; and no other place of this file is decided by the rule."""
    pairs = {"brahms_p1_bassoon_12": ("glyph/1/0/3/4/11", "glyph/1/0/3/4/12"), "brahms_p1_horn_8_two_voices": ("glyph/1/0/6/0/11", "glyph/1/0/6/0/8")}
    for name, c in cases.items():
        log, _summary = _filed(c, monkeypatch, NS.ENV, NS.ENV_JOIN)
        if name in pairs:
            for k, why, way in zip(pairs[name], (NS.UPPER_VOICE, NS.LOWER_VOICE), ("up", "down")):
                got = _ruling(log, k)
                assert (got["outcome"], got["reason"]) == ("decided", why)
                d = A.adjudicate_one(log, A.REGISTRY[Q.STEM_DIRECTION], Subject.from_key(k))
                assert (d.outcome, d.value) == (Outcome.DECIDED, way)
                row, _r = _at(log, k)
                old = dict(row.detail, joins=[{a: b for a, b in j.items() if a != "line_rows"} for j in row.detail["joins"]])
                assert NS.head_stem_ruling(old, abstained=False)["reason"] == "two_stems_touch_the_head"
        elif name != "brahms_p0_viola_3_two_voices":
            for key in {r["subject"] for r in c["rows"] if r["quantity"] == "glyph_box"}:
                assert (_ruling(log, key) or {}).get("reason") not in (NS.UPPER_VOICE, NS.LOWER_VOICE), (name, key)


def test_a_box_on_the_beam_at_a_stems_end_is_the_beams_ink(cases, monkeypatch):
    """Brahms page 0, Cello bar 2 (his 2.78 tile 5: E, F, G sixteenths; the F *"16th"*).  A head box drawn on the two beams where they leave the
    F's stem foot made the stem one with heads at both ends: no free end, the beams never read, the F lost (right -> gone) and the box written a
    quarter.  ON: GATHER takes the box off the stem (the beams the next stem's tip reads running to this stem cover every row of it, at the end
    away from the F), marks it on the box's abstention, and the F's stem has its free end at the foot; move 4 refuses the box as the beam's ink.
    CONTROL (the step taken away): the box stays on the stem and the stem has no free end.  Fails on any of these."""
    from tools.omr.staged import note_ink as NI
    from tools.omr.staged.adjudicators import notehead_precision as NP
    case = cases["brahms_p0_cello_2_box_on_the_beam"]
    f, box = "glyph/0/0/12/1/1", "glyph/0/0/12/1/15"
    assert case["his"][f]["type"] == "16th"
    log, summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
    row, refused = _at(log, box)
    assert row is None and refused and refused[-1].detail["on_a_beam"]["why"] == "a_box_on_the_beam_at_the_stems_end"
    assert summary["boxes_on_a_beam"] == 1
    f_row, _r = _at(log, f)
    stem = f_row.detail["joins"][0]["stem"]
    page = Subject.from_key("page/%d" % case["page"])
    nst = [r for r in log.rows(Q.NOTE_STEM, page) if r.value == stem]
    assert nst and nst[-1].detail["free"] == "bottom"
    A._ensure_decisions()
    v = A.adjudicate_one(log, A.REGISTRY[Q.NOTEHEAD_IS_NOT_A_NOTEHEAD], Subject.from_key(box))
    assert v.outcome is Outcome.DECIDED and v.value is True and v.reason == NP.ON_A_BEAM_AT_A_STEMS_END_REASON
    for k in ("glyph/0/0/12/1/1", "glyph/0/0/12/1/2"):          # the real heads of the crop are not refused by it
        assert A.adjudicate_one(log, A.REGISTRY[Q.NOTEHEAD_IS_NOT_A_NOTEHEAD], Subject.from_key(k)).reason != NP.ON_A_BEAM_AT_A_STEMS_END_REASON
    monkeypatch.setattr(NI, "_boxes_on_the_beam_at_a_stems_end", lambda *a, **k: {})
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
    row, _r = _at(log, box)
    assert row is not None                                                           # CONTROL: the box rides the F's stem
    nst = [r for r in log.rows(Q.NOTE_STEM, page) if r.value == row.detail["joins"][0]["stem"]]
    assert nst[-1].detail["free"] is None


def test_a_box_on_a_beam_is_never_taken_from_a_real_head(cases, monkeypatch):
    """THE NEVER, on every real place of this file: no head of Sean's is taken off its stem as a beam's ink (the two Breitkopf boxes it does
    take on page 1, Bassoon bars 8 and 12, are not his heads: boxes 0.6 spaces tall on a beam)."""
    for name, c in cases.items():
        log, _summary = _filed(c, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
        for key in c["his"]:
            _row, refused = _at(log, key)
            assert not (refused and (refused[-1].detail or {}).get("on_a_beam")), (name, key)


def test_unset_the_box_on_a_beam_is_not_refused(cases, monkeypatch):
    """Move 4 unset: the mark stays on the record, and the head refusal never gives the reason."""
    from tools.omr.staged.adjudicators import notehead_precision as NP
    log, _summary = _filed(cases["brahms_p0_cello_2_box_on_the_beam"], monkeypatch, NS.ENV, NS.ENV_JOIN)
    A._ensure_decisions()
    v = A.adjudicate_one(log, A.REGISTRY[Q.NOTEHEAD_IS_NOT_A_NOTEHEAD], Subject.from_key("glyph/0/0/12/1/15"))
    assert v.reason != NP.ON_A_BEAM_AT_A_STEMS_END_REASON


# ---------------------------------------------------------------- round 5: what Sean's bars on Brahms pages 1 and 5 and Litolff page 14 lost, by cause

def _page_stem(log, case, key):
    """(the head's join, the page's own row of that stem)"""
    row, _refused = _at(log, key)
    j = row.detail["joins"][0]
    return j, [r for r in log.rows(Q.NOTE_STEM, Subject.from_key("page/%d" % case["page"])) if r.value == j["stem"]][-1]


def test_a_ragged_stem_end_is_not_a_line_that_runs_on(cases, monkeypatch):
    """Brahms page 5, Viola bar 88 (his G3 eighth): the stem's ink runs one pixel past its end, the plainly printed flag was called "not sure" and
    the note written a quarter.  Less than the staff line's own thickness is the edge of the stem.  CONTROL: the raw look still sees that ink."""
    case = cases["brahms_p5_viola_88_ragged_end"]
    log, _s = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    _j, r = _page_stem(log, case, "glyph/5/1/11/1/0")
    tip = r.detail["tip"]
    assert (tip["kind"], tip["hooks"], tip["line_runs_on"]) == ("flag", 1, 0)
    assert 0 < tip["ragged_px"] <= r.detail["line_thick"]
    from tools.omr.staged import note_ink as NI
    seen = [n.detail["tip"]["line_runs_on"] for c in cases.values() for n in
            _filed(c, monkeypatch, NS.ENV)[0].rows(Q.NOTE_STEM, Subject.from_key("page/%d" % c["page"])) if n.detail["tip"].get("line_runs_on")]
    assert all(v > 4 for v in seen) and NI.PAST_THE_BEAM_SP == 1.0


def test_a_broken_second_beam_is_never_read_as_one_beam(cases, monkeypatch):
    """Brahms page 5, Clarinet bar 85 (his E5 F5 G5 sixteenths): two beams a hair apart whose ink breaks before the next stem.  No stem of the three
    may say ONE beam: two, or no count (the outer band is the broken one: the page cannot tell, [2.8])."""
    case = cases["brahms_p5_clarinet_85_broken_beam"]
    log, _s = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    said = {}
    for k in case["his"]:
        _j, r = _page_stem(log, case, k)
        said[k[-1]] = (r.detail["tip"]["kind"], r.detail["tip"].get("levels"))
    assert said == {"8": ("beam", 2), "1": ("beam", 2), "4": ("cannot_tell", None)}


def test_a_stem_cut_by_a_hair_of_paper_keeps_its_last_head(cases, monkeypatch):
    """Brahms page 5, Violin bar 94 (his Bb5 over D5 and D4): two rows of white cut the stem under the Bb; the Bb is on it by the stem's own line.
    CONTROL (the step taken away): the Bb has no stem -- the loss.  THE NEVER: a head already on a stem is never joined to another by it."""
    from tools.omr.staged import note_ink as NI
    case = cases["brahms_p5_violin_94_cut_stem"]
    top, low = "glyph/5/1/9/7/2", "glyph/5/1/9/7/7"
    log, _s = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    j, r = _page_stem(log, case, top)
    assert j["by"] == "line" and r.detail["free"] == "bottom" and j["stem"] == _page_stem(log, case, low)[0]["stem"]
    assert _ruling(log, top)["outcome"] == "decided"
    for name, c in cases.items():
        log, _s = _filed(c, monkeypatch, NS.ENV)
        for q in (r for g in {r["subject"] for r in c["rows"] if r["quantity"] == "glyph_box"} for r in log.rows(Q.NOTE_STEM_AT, Subject.from_key(g))):
            js = (q.detail or {}).get("joins") or ()
            assert not (len(js) > 1 and any(x["by"] == "line" for x in js)), (name, q.subject.to_key())
    monkeypatch.setattr(NI, "_join_across_a_hair", lambda *a, **k: None)
    log, _s = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    assert _at(log, top)[0] is None


def test_two_stems_in_one_line_go_two_ways_and_a_box_over_a_sloping_beam_is_the_beam(cases, monkeypatch):
    """Brahms page 1, Flute bar 12: Bb5 (stem up, left of it) and Ab5 (stem down, right of it) stand on ONE upright free at both ends; and a box is
    drawn over the whole sloping beam of the lower voice before them (written an extra Ab4)."""
    case = cases["brahms_p1_flute_12_line_of_two"]
    log, _s = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
    A._ensure_decisions()
    up, down, box = "glyph/1/0/0/4/21", "glyph/1/0/0/4/20", "glyph/1/0/0/4/35"
    for k, way in ((up, "up"), (down, "down")):
        v = A.adjudicate_one(log, A.REGISTRY[Q.STEM_DIRECTION], Subject.from_key(k))
        assert (v.outcome, v.value, v.reason) == (Outcome.DECIDED, way, "two_stems_in_one_line")
    row, refused = _at(log, box)
    assert row is None and refused[-1].detail["on_a_beam"]["why"] == "a_box_on_the_beam_at_the_stems_end"


def test_two_stems_in_line_needs_a_head_on_each_side_the_left_one_above():
    """THE NEVER of the rule, on rows: heads on one side only, or the left head not above the right one, give no way."""
    h = lambda k, s, a, b: dict(key=k, side=s, rows_px=[a, b])
    way = NS.way_of_two_stems_in_line
    assert way([h("a", "left", 10, 40), h("b", "right", 25, 55)], "a") == "up" and way([h("a", "left", 10, 40), h("b", "right", 25, 55)], "b") == "down"
    assert way([h("a", "left", 10, 40), h("b", "left", 60, 90)], "a") is None
    assert way([h("a", "left", 25, 55), h("b", "right", 10, 40)], "a") is None
    assert way([dict(key="a", side="left"), h("b", "right", 25, 55)], "a") is None


def test_a_tie_between_two_stems_is_no_beam(cases, monkeypatch):
    """Litolff page 14, his tile 2.317 L07 "quarter": a tie thickened by a staff line runs from stem to stem a space and more short of both stems'
    ends.  A stem ends at its outermost beam: no beam is counted, and nothing says "bare" either."""
    case = cases["litolff_p14_tie_under_two_quarters"]
    log, _s = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN)
    for k in ("glyph/14/1/1/6/0", "glyph/14/1/1/6/1"):
        _j, r = _page_stem(log, case, k)
        assert (r.detail["tip"]["kind"], r.detail["tip"].get("why")) == ("cannot_tell", "the_stem_runs_on_past_the_band")


def test_a_bar_written_as_one_voice_is_numbered_as_one_voice(monkeypatch):
    """Brahms page 1, Bassoon bar 15 (his F-flat 3 tied into bar 16): the record reads two voices (E4 up; D-flat 3, F, F, E, F down), the writer cannot
    part the bar and writes one, and the tie was refused as crossing two voices the file does not have.  THE NEVER: where the writer parts the
    bar its notes keep their two numbers.  Unset: the numbering stays the record's."""
    from types import SimpleNamespace as N
    from tools.omr.staged import export as EX
    dets = [{"glyph": "glyph/1/1/3/0/%d" % i, "class": "noteheadBlack"} for i in (14, 17, 7, 3, 13, 10)]
    verdict = {"outcome": "decided", "reason": "two_voices_same_beat",
               "value": {"n_voices": 2, "voices": [[14, 32, 37], [3, 7, 10, 13, 17]], "rests_in_every_voice": []}}
    rec = N(verdict=lambda q, k: verdict if q == Q.VOICES else None)
    part = [N(page=1, system=1, staff=3, cells={0: N(detections=dets)}, meter={})]
    monkeypatch.setattr(EX.one_chord, "stems_apart_enabled", lambda: False)
    monkeypatch.setattr(EX, "_events", lambda cell: [])
    for on, split, last in (("1", None, 0), ("1", [[1], [2]], 2), (None, None, 2)):
        monkeypatch.setattr(EX, "_voice_split", lambda *a, _s=split: _s)
        monkeypatch.setenv(NS.ENV_JOIN, "0")
        if on:
            monkeypatch.setenv(NS.ENV_JOIN, on)
        for d in dets:
            d.pop("written_one_voice", None)
        assert EX._voice_of_notehead(rec, part).get(id(dets[-1]), 0) == last, (on, split)
        assert bool(dets[-1].get("written_one_voice")) == (last == 0)


def test_a_curve_from_either_voice_may_end_in_a_bar_written_as_one_voice(monkeypatch):
    """Brahms page 1: his tie on the D-flat 3 of Bassoon 14 (lower voice) into bar 15, written as one voice, and his slur from Flute 11 (one voice) into
    the upper voice of bar 12 were both refused as crossing voices.  THE NEVER: two bars that are both parted keep the refusal; so does one bar."""
    from tools.omr.staged import export as EX
    monkeypatch.setattr(EX, "wind_notes_together_are_voices_enabled", lambda: False)
    one, other, up, down = {"written_one_voice": True}, {"written_one_voice": True}, {}, {}
    voice_of = {id(up): 1, id(down): 2}
    for a, b in ((down, one), (one, up), (up, one), (one, down)):
        assert EX._slur_in_one_voice(voice_of, a, b)
    assert not EX._slur_in_one_voice(voice_of, down, up)
    assert not EX._slur_in_one_voice(voice_of, down, {})            # CONTROL: an unmarked bar, as before round 5
    assert EX._slur_in_one_voice(voice_of, one, other)


def test_two_stems_in_one_line_are_two_events(cases, monkeypatch):
    """Brahms page 1, Flute bar 12, beat 1: Bb5 (up) and Ab5 (down) a step apart on one upright were one chord (2.300's second on one stem), so the
    Ab5's tie crossed voices and was lost.  They are two events, in ADJUDICATE and in the export's own grouping.  CONTROL: with the stem named once,
    as for any chord's second, they join."""
    from tools.omr import voicing
    log, _s = _filed(cases["brahms_p1_flute_12_line_of_two"], monkeypatch, NS.ENV, NS.ENV_JOIN)
    A._ensure_decisions()
    up, down = "glyph/1/0/0/4/21", "glyph/1/0/0/4/20"
    for k in (up, down):
        for q in (Q.HEAD_STEM, Q.STEM_DIRECTION):
            A.adjudicate_one(log, A.REGISTRY[q], Subject.from_key(k))
    vs = {k: (log.verdict(Q.HEAD_STEM, Subject.from_key(k)), log.verdict(Q.STEM_DIRECTION, Subject.from_key(k))) for k in (up, down)}
    names = {k: NS.stem_name_of(h.value, d.reason, d.value) for k, (h, d) in vs.items()}
    assert vs[up][0].value == vs[down][0].value and names[up] != names[down]
    assert NS.stem_name_of("obs:1", "note_stem_free_end", "up") == "obs:1"
    boxes = {k: log.rows(Q.GLYPH_BOX, Subject.from_key(k))[-1].value for k in (up, down)}

    def grouped(name):
        dets = [dict({"class": boxes[k][0], "category": "notehead", "bbox": [int(v) for v in boxes[k][1:5]], "pitch": "B5", "duration_beats": 0.5,
                      "duration_type": "eighth", "dots": 0, "stem_id": name[k]}) for k in (up, down)]
        return len(voicing.group_chords_in_measure(dets, chord_x_tolerance=1.0, merge_seconds_on_one_stem=True))
    assert grouped(names) == 2
    assert grouped({k: "obs:1" for k in names}) == 1


def test_a_box_with_less_than_half_a_heads_ink_beside_another_head_is_no_head(cases, monkeypatch):
    """Brahms page 5, Violin bar 94: a "head" box at the foot of the Bb4, on the stem, a staff line and a tie's start (0.22 of a filled head's ink),
    was written an extra G4.  Taken off the stem and refused under its own name.  CONTROL (the step taken away): it rides the chord's stem.
    (The page's usual head needs 20 lone heads; a crop has few, so the floor is lowered here.)"""
    from tools.omr.staged import note_ink as NI
    from tools.omr.staged.adjudicators import notehead_precision as NP
    monkeypatch.setattr(NI, "USUAL_HEAD_MIN", 1)
    case, box = cases["brahms_p5_violin_94_box_with_no_head"], "glyph/5/1/10/7/18"
    log, summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
    row, refused = _at(log, box)
    assert row is None and refused[-1].detail["no_head"]["heads_ink"] < NI.HALF_A_HEAD and summary["boxes_with_no_head"] == 1
    A._ensure_decisions()
    judge = lambda k: A.adjudicate_one(log, A.REGISTRY[Q.NOTEHEAD_IS_NOT_A_NOTEHEAD], Subject.from_key(k))
    v = judge(box)
    assert (v.outcome, v.value, v.reason) == (Outcome.DECIDED, True, NP.HALF_A_HEAD_REASON)
    for k in ("glyph/5/1/10/7/2", "glyph/5/1/10/7/8", "glyph/5/1/10/7/10"):          # the chord's printed heads
        assert _at(log, k)[0] is not None and judge(k).reason != NP.HALF_A_HEAD_REASON
    monkeypatch.setattr(NI, "_boxes_with_less_than_half_a_head", lambda *a, **k: {})
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
    assert _at(log, box)[0] is not None


def test_a_hollow_head_the_detector_called_black_is_never_refused_for_its_ink(cases, monkeypatch):
    """THE NEVER: Litolff page 9, the third half note of a chord, its box called black, holds half a filled head's ink; a stem with a hollow head is
    outside the rule.  CONTROL: with its mates called black too, the rule would take this printed note."""
    from tools.omr.staged import note_ink as NI
    monkeypatch.setattr(NI, "USUAL_HEAD_MIN", 1)
    case, key = cases["litolff_p9_hollow_head_called_black"], "glyph/9/1/2/10/14"
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
    assert _at(log, key)[0] is not None
    real = NI._boxes_with_less_than_half_a_head
    monkeypatch.setattr(NI, "_boxes_with_less_than_half_a_head",
                        lambda page, notes, by_head, spans, heads: real(page, notes, by_head, spans, [dict(h, cls="noteheadBlackOnLine") for h in heads]))
    log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
    assert _at(log, key)[0] is None


def test_an_accent_at_a_chord_stems_tip_is_not_silenced_by_a_far_head_with_no_stem(cases, monkeypatch):
    """Brahms page 5, Violin II bar 89: his accent stands at the tip of the chord's stem and is boxed in both staves.  A "head" box on an
    augmentation dot, four heads away, has no stem read; it silenced the chord's copy and the accent went to Violin I.  CONTROL: with the lane's
    clause off the chord's copy abstains `stem_direction_unread`."""
    from tools.omr.staged.adjudicators import ownership as OW
    case, mark = cases["brahms_p5_violin_89_accent"], Subject.from_key("glyph/5/1/10/2/13")
    for clause, want in ((True, ("decided", "stem_tip_of_long_chord", "glyph/5/1/10/2/4")), (False, ("abstained", "stem_direction_unread", None))):
        log, _summary = _filed(case, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
        if not clause:
            monkeypatch.setattr(OW, "_note_stems_join", lambda: False)
        A.run(log)
        v = log.verdict(Q.ARTICULATION_OWNER, mark)
        assert (v.outcome.value, v.reason, v.value) == want


def test_a_box_on_the_flag_at_a_stems_end_is_the_flags_ink(cases, monkeypatch):
    """Brahms page 5, Viola bar 88 (G3, D4, B4, one stem down with a flag): the staff below boxed the flag as a black head, so the stem had heads at
    both ends, no free end and no direction, and the wedge over the B lost its owner.  ON: the box is taken off and refused by its name, the
    three heads keep the stem, its free end is the foot.  CONTROL (the step taken away): the box rides the stem and there is no free end.
    THE NEVER: no other place of this file holds such a box."""
    from tools.omr.staged import note_ink as NI
    from tools.omr.staged.adjudicators import notehead_precision as NP
    name, box, b4 = "brahms_p5_viola_88_box_on_the_flag", "glyph/5/1/12/1/7", "glyph/5/1/11/1/2"
    page = Subject.from_key("page/5")

    def free(log):
        stem = _at(log, b4)[0].detail["joins"][0]["stem"]
        return [r for r in log.rows(Q.NOTE_STEM, page) if r.value == stem][-1].detail["free"]
    for n, c in cases.items():
        log, summary = _filed(c, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
        assert summary.get("boxes_on_a_flag", 0) == (1 if n == name else 0), n
    log, _s = _filed(cases[name], monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
    row, refused = _at(log, box)
    assert row is None and refused[-1].detail["on_a_flag"]["why"] == "a_box_on_the_flag_at_the_stems_end" and free(log) == "bottom"
    for k in (b4, "glyph/5/1/11/1/12", "glyph/5/1/11/1/14"):
        assert _at(log, k)[0] is not None
    A._ensure_decisions()
    v = A.adjudicate_one(log, A.REGISTRY[Q.NOTEHEAD_IS_NOT_A_NOTEHEAD], Subject.from_key(box))
    assert (v.outcome, v.value, v.reason) == (Outcome.DECIDED, True, NP.ON_A_FLAG_AT_A_STEMS_END_REASON)
    monkeypatch.setattr(NI, "_boxes_on_the_flag_at_a_stems_end", lambda *a, **k: {})
    log, _s = _filed(cases[name], monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
    assert _at(log, box)[0] is not None and free(log) is None


def _way(log, key):
    A._ensure_decisions()
    return A.adjudicate_one(log, A.REGISTRY[Q.STEM_DIRECTION], Subject.from_key(key))


def test_a_box_over_a_head_and_its_flag_does_not_hide_the_stems_free_end(cases, monkeypatch):
    """Brahms page 25, Bassoon bar 472 (his "G3+G4/8", staccatissimo at 2.5): of three boxes on the G3 one is three spaces tall, over the head and its
    flag.  ON: the stem's free end is the foot and the G4 stands on a stem down.  CONTROL (the step taken away): no free end, no direction -- his
    staccato was lost.  THE NEVERS: with no other box on the head, nobody says where it ends; what is as solid as a head is a head; and no other
    place of this file moves."""
    from tools.omr.staged import note_ink as NI
    name, g4, tall = "brahms_p25_bassoon_472_box_on_head_and_flag", "glyph/25/0/3/0/6", "glyph/25/0/3/0/24"
    step, moved = NI._free_end_past_a_box_on_a_head_and_its_flag, {}
    for n, c in cases.items():
        def logged(page, notes, spans, heads, _n=n):
            before = {x.stroke: x.free for x in notes}
            step(page, notes, spans, heads)
            moved[_n] = [x.stroke for x in notes if x.free != before[x.stroke]]
        monkeypatch.setattr(NI, "_free_end_past_a_box_on_a_head_and_its_flag", logged)
        log, _s = _filed(c, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
        if n == name:
            v = _way(log, g4)
            assert (v.outcome, v.value, v.reason) == (Outcome.DECIDED, "down", "note_stem_free_end")
            assert _at(log, tall)[0] is not None                # the tall box does hold a head: it stays on the stem
    assert {n for n, m in moved.items() if m} == {name}
    monkeypatch.setattr(NI, "_free_end_past_a_box_on_a_head_and_its_flag", lambda *a, **k: None)
    v = _way(_filed(cases[name], monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)[0], g4)
    assert (v.outcome, v.reason) == (Outcome.ABSTAINED, "note_stem_has_no_free_end")
    monkeypatch.setattr(NI, "_free_end_past_a_box_on_a_head_and_its_flag", step)
    alone = dict(cases[name], rows=[r for r in cases[name]["rows"] if r["subject"] not in ("glyph/25/0/3/0/29", "glyph/25/0/3/0/31")])
    assert _way(_filed(alone, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)[0], g4).reason == "note_stem_has_no_free_end"
    solid = NI._largest_solid
    monkeypatch.setattr(NI, "_largest_solid", lambda page, s, box, sp: max(solid(page, s, box, sp), NI.A_SOLID_HEAD_SP))
    assert _way(_filed(cases[name], monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)[0], g4).reason == "note_stem_has_no_free_end"


def test_a_signs_leg_and_the_stem_that_leave_the_head_one_way_give_its_way(monkeypatch):
    """Brahms page 25, Clarinet bar 473 (his "C#5+C#6/8", staccatissimo at 1.5), the page's own filed rows: the sharp's leg and the note's stem both
    touch the C#6 and both run down.  Which of them is the stem stays only narrowed (the manager's ruling on the leg), but the way is down whichever
    it is.  CONTROL: with the clause off the way is not said, and his staccato was lost.  THE NEVER: where the leg leaves the head another way, or has
    no one free end."""
    with gzip.open(FIXTURE.replace(".json.gz", "_brahms_p25_clarinet_473.json.gz"), "rt") as f:
        rows = json.load(f)["rows"]
    for k in SWITCHES:
        monkeypatch.setenv(k, "1")
    c6 = "glyph/25/0/2/1/11"

    def filed():
        log = Log()
        for r in rows:
            log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], **r["detail"])
        return log
    log = filed()
    got = _ruling(log, c6)
    assert (got["outcome"], got["reason"], len(got["set_aside"])) == ("narrowed", "stem_beside_a_sign_leg_set_aside", 1)
    v = _way(log, c6)
    assert (v.outcome, v.value, v.reason) == (Outcome.DECIDED, "down", "every_upright_at_the_head_runs_one_way")
    for free in ("top", "both", None):
        assert NS.way_beside_a_sign_leg(dict(got, set_aside=[dict(got["set_aside"][0], free=free)])) is None, free
    monkeypatch.setattr(NS, "way_beside_a_sign_leg", lambda got: None)
    v = _way(filed(), c6)
    assert (v.outcome, v.reason) == (Outcome.ABSTAINED, "no_one_note_stem")


def test_a_slur_that_starts_at_a_stem_is_not_its_flag(cases, monkeypatch):
    """Brahms page 15, Cello bar 286 (Sean: "dotted quarter"): the slur starts against the stem just under its tip, a staff line cuts it, and the stub was
    read as a flag -- the note was written a dotted eighth.  ON: the tip cannot be told, so the page gives no count ([2.8]: never "no flag").
    CONTROL (the step taken away): the flag is back.  THE NEVERS, on a real flag with a slur starting at its root (Brahms page 1): it stays a flag, and it is
    the stub's width that keeps it (with that bar lifted it would be taken); and no other place of this file moves."""
    name, real = "brahms_p15_cello_286_slur_at_the_stem", "brahms_p1_flag_with_a_curve_at_its_root"
    page_of = lambda c: Subject.from_key("page/%d" % c["page"])

    def tip(n, key):
        log, summary = _filed(cases[n], monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
        sid = _at(log, key)[0].detail["joins"][0]["stem"]
        return [r for r in log.rows(Q.NOTE_STEM, page_of(cases[n])) if r.value == sid][-1].detail["tip"], _ruling(log, key), log, summary
    for n, c in cases.items():
        _log, summary = _filed(c, monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
        assert summary.get("flags_on_a_curve", 0) == (1 if n == name else 0), n
    t, got, log, _s = tip(name, "glyph/15/0/9/3/0")
    assert (t["kind"], t["why"]) == ("cannot_tell", "a_curve_starts_at_the_stem")
    row = [r for r in log.rows(Q.NOTE_STEM, page_of(cases[name])) if r.value == got["stems"][0]["stem"]][-1]
    assert got["outcome"] == "decided" and NS.tip_count(got, [(got["stems"][0], row)]) is None
    assert tip(real, "glyph/1/0/3/4/15")[0]["kind"] == "flag"
    monkeypatch.setattr(NS, "CURVE_STUB_SP", 99.0)
    assert tip(real, "glyph/1/0/3/4/15")[0].get("why") == "a_curve_starts_at_the_stem"
    monkeypatch.setattr(NS, "curve_at_the_flag", lambda *a: None)
    assert tip(name, "glyph/15/0/9/3/0")[0]["kind"] == "flag"


def test_a_claimed_tremolo_slash_across_the_stem_is_not_its_flag(cases, monkeypatch):
    """Brahms page 15, Violin bar 303, by the print a dotted quarter with two slashes (our look, not Sean's): the upper slash stands just under the stem's
    tip and its right half was read as a flag.  The page-wide pass had claimed that slash before the stems ([3.4]).  ON: the tip cannot be told.
    CONTROL (the claims taken off the record): the flag is back.  THE NEVER: a slash that crosses the stem below the flag's rows leaves the flag."""
    name = "brahms_p15_violin_303_tremolo_slash_at_the_tip"
    page_of = Subject.from_key("page/%d" % cases[name]["page"])

    def tip():
        log, summary = _filed(cases[name], monkeypatch, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
        sid = _at(log, "glyph/15/1/9/8/1")[0].detail["joins"][0]["stem"]
        return [r for r in log.rows(Q.NOTE_STEM, page_of) if r.value == sid][-1].detail["tip"]
    got = tip()
    assert (got["kind"], got["why"]) == ("cannot_tell", "a_slash_crosses_the_stem")
    real = NS.slashes_from_log
    monkeypatch.setattr(NS, "slashes_from_log", lambda log, page: [c for c in real(log, page) if c["id"] != got["slash"]])
    assert tip()["kind"] == "flag"                                  # the lower slash of the same stem is still claimed: it takes no flag
    monkeypatch.setattr(NS, "slashes_from_log", lambda log, page: [])
    assert tip()["kind"] == "flag"


def test_an_accent_over_one_head_with_a_stem_each_way_is_that_heads(cases, monkeypatch):
    """Brahms page 14, Horns bar 263 (his "Bb4/4.~ || Bb4/4.~", accent at 1.5): one head, a stem up and a stem down (Sean 2026-10-10: "When one note has
    stems going up and down it is always 2 voices"), the accent over it.  With the join ON the two stems are said as `unison_two_voices`, which the
    owner did not read, and the accent was lost.  CONTROL: with that clause off it abstains `stem_direction_unread`.  THE NEVER: two stems at a head for
    any other reason give no owner."""
    from tools.omr.staged.adjudicators import ownership as OW
    case, head = cases["brahms_p14_horn263"], "glyph/14/0/6/0/12"
    marks = [Subject.from_key(r["subject"]) for r in case["rows"] if r["quantity"] == "articulation_mark"]
    assert marks
    for clause, said in ((True, None), (False, None), (True, "two_stems_touch_the_head")):
        with monkeypatch.context() as m:
            log, _summary = _filed(case, m, NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)
            if not clause:
                m.setattr(OW, "_note_stems_join", lambda: False)
            if said:
                real = NS.head_stem_ruling
                m.setattr(NS, "head_stem_ruling", lambda *a, **k: dict(real(*a, **k), reason=said) if real(*a, **k)["reason"] == "unison_two_voices" else real(*a, **k))
            A.run(log)
            got = [log.verdict(Q.ARTICULATION_OWNER, s) for s in marks]
            owned = [v for v in got if v is not None and v.outcome.value == "decided" and v.value == head]
            assert bool(owned) == (clause and said is None), [(v.outcome.value, v.reason) for v in got if v is not None]


def _viola_277():
    """Brahms page 14, Violas bar 277 (his "F#4/4 r/8 G4/4." over "D4/4 s/8 Eb4/4."), the boxes of the real bar in the cell's frame"""
    def note(x, y, w, h, beats):
        return {"kind": "chord", "x_position": x + w / 2.0, "duration_beats": beats, "noteheads": [{"bbox": [x, y, w, h], "duration_beats": beats}]}
    rest = {"kind": "rest", "x_position": 711 + 59.0, "duration_beats": 0.5, "rest": {"bbox": [711, 517, 118, 175], "class": "rest8th", "duration_beats": 0.5}}
    items = [(note(208, 695, 134, 112, 1.0), 0), (note(208, 800, 135, 110, 1.0), 1), (rest, None), (note(1028, 636, 140, 116, 1.5), 0), (note(1032, 748, 139, 111, 1.5), 1)]
    return items, {"sub": "glyph/14/1/9/4/15", "reason": "not_a_notehead", "x": 29 + 112.0, "w": 224.0, "y": 481.0, "h": 139.0}


def test_a_refused_box_does_not_unplace_two_players_whose_own_notes_fill_the_bar(monkeypatch):
    """The rule: where each player's own notes, with the ONE rest printed for both, fill the bar exactly, no note is missing from it.  CONTROL: unset,
    the refused box stops the placement, as before."""
    import collections
    from tools.omr.staged import export as EX
    judged = {"numerator": 6, "denominator": 8}
    for on in (True, False):
        monkeypatch.setenv(NS.ENV_JOIN, "0")
        if on:
            monkeypatch.setenv(NS.ENV_JOIN, "1")
        items, box = _viola_277()
        c = collections.Counter()
        got = EX._place_items_in_time(items, judged, 4, [box], c, family=EX.FAMILY_STRING)
        assert (got is not None) == on, dict(c)
        if on:
            assert [[e["kind"] for e in st] for st in got] == [["chord", "rest", "chord"], ["chord", EX.UNISON_COPY_KIND, "chord"]]
            assert not c["two_voice_forwards_written"]


@pytest.mark.parametrize("never", ["a_box_at_the_rest", "a_note_carried_for_both", "a_stretch_not_explained", "a_value_not_read", "notes_that_do_not_fill_the_bar"])
def test_a_refused_box_still_stops_the_placement_where_a_note_may_be_missing(monkeypatch, never):
    """THE NEVERS, each the real bar with one thing changed."""
    import collections
    from tools.omr.staged import export as EX
    monkeypatch.setenv(NS.ENV_JOIN, "1")
    items, box = _viola_277()
    judged = {"numerator": 6, "denominator": 8}
    if never == "a_box_at_the_rest":
        box = dict(box, x=770.0)
    elif never == "a_note_carried_for_both":
        del items[1]                                 # the lower player's first note not read: F-sharp would speak for both
    elif never == "a_stretch_not_explained":
        items[1][0]["duration_beats"] = items[1][0]["noteheads"][0]["duration_beats"] = 0.5
    elif never == "a_value_not_read":
        items[1][0]["noteheads"][0]["guess"] = {"quantity": Q.DURATION}
    else:
        judged = {"numerator": 4, "denominator": 4}
    assert EX._place_items_in_time(items, judged, 4, [box], collections.Counter(), family=EX.FAMILY_STRING) is None
