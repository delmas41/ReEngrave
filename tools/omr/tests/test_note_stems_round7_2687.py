"""ROADMAP 2.687 round 7 -- the three losses that stopped the landing of 2026-12-28 (STAGED; `staged/note_ink.py`, `staged/note_stems.py`).

Every case is REAL ink: a crop of the page at the bar that was lost (Brahms page 5 Horn 82 and Oboe 84, full-size Litolff page 0 Bassoon 7) with the
GATHER rows saved there, and beside each the real places its NEVER protects.  Each rule has a control that takes the rule away and brings the loss back;
each never has a control that takes the never away and loses the real reading.
"""
from __future__ import annotations

import collections
import gzip
import json
import os

import pytest

from tools.omr.staged import adjudicate as A
from tools.omr.staged import note_ink as NI
from tools.omr.staged import note_stems as NS
from tools.omr.staged.adjudicators import notehead_precision as NP
from tools.omr.staged.record import Outcome, Q, Subject
from tools.omr.tests.test_note_stems_2687 import _at, _filed, _log_of, _page_stem, _ruling

FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "note_stems_2687_round7.json.gz")
ON = (NS.ENV, NS.ENV_JOIN, NS.ENV_BOX)


@pytest.fixture(scope="module")
def cases():
    with gzip.open(FIXTURE, "rt") as f:
        return json.load(f)


def _read(case):
    """`note_ink.assemble`'s own answer at the place: (page, result, notes by the head they hold)"""
    log, ink, staves = _log_of(case)
    heads, boxes = NS.boxes_from_log(log, case["page"])
    page, res = NS.read_page(ink, staves, NS.barlines_from_log(log, case["page"]), heads, boxes)
    return page, res, {h["key"]: n for n in res["notes"] for h in n.heads}


# ------------------------------------------- 1. an upright out of the middle of a head

LOWER_HEAD = "glyph/5/0/5/3/2"


def test_a_letter_against_the_underside_of_a_head_is_not_its_second_stem(cases, monkeypatch):
    """Brahms page 5, Horn bar 82, C4 under C5: the c of "cresc." touches the C4, so head and letter are one upright down through its middle.  The C4 has
    ONE stem, the chord's.  CONTROL (the rule taken away): two voices on the C4 -- the extra eighth and rest that were written."""
    case = cases["brahms_p5_horn_82"]
    log, _s = _filed(case, monkeypatch, *ON)
    got = _ruling(log, LOWER_HEAD)
    assert got["outcome"] == "decided" and got["stems"][0]["free"] == "top"
    page, _res, _n = _read(case)
    assert "out_of_the_middle_of_the_head" in {w["why"] for w in page.not_stems.values()}
    monkeypatch.setattr(NI, "_uprights_out_of_the_middle_of_a_head", lambda *a: None)
    log, _s = _filed(case, monkeypatch, *ON)
    assert _ruling(log, LOWER_HEAD)["reason"] == "unison_two_voices"


@pytest.mark.parametrize("name,key,number,loose", [("litolff_p7_stem_497", "glyph/7/1/1/15/5", "MIDDLE_SHARE_MIN", 0.15),
                                                   ("litolff_p1_stem_154", "glyph/1/0/3/0/4", "ONE_HEAD_WIDE_SP", (0.5, 3.0))])
def test_a_real_stem_with_other_ink_against_it_stays_a_stem(cases, monkeypatch, name, key, number, loose):
    """THE NEVERS, two real down stems of a head with a stem each way: a flag's tail stands against the other side of the one (Litolff page 7), more ink than
    one head is wide stands about the other (page 1).  Both stems stay on their heads.  CONTROL (a thinner share taken for the middle; any width taken for
    one head): that real stem is taken off its head."""
    stems = lambda: [n.free for n in _read(cases[name])[1]["notes"] if any(h["key"] == key for h in n.heads)]
    assert sorted(stems()) == ["bottom", "top"]
    monkeypatch.setattr(NI, number, loose)
    assert stems() == ["top"]


# ------------------------------------------- 2. two beams run together at this stem

C5 = "glyph/5/0/1/5/19"


def test_two_beams_run_together_are_counted_at_the_next_stem(cases, monkeypatch):
    """Brahms page 5, Oboe bar 84: at the sixteenth's stem the paper between its two beams is closed on one side; the next stem shows the two apart, both
    running to it.  CONTROL (the rule taken away): "a slab: cannot tell", and the older count between an eighth and a sixteenth stands."""
    _p, _r, notes = _read(cases["brahms_p5_oboe_84"])
    tip = notes[C5].tip
    assert (tip["kind"], tip["levels"], tip["full"]) == ("beam", 2, 2) and tip["run_together"][0]["beams"] == 2 and "why" not in tip
    monkeypatch.setattr(NI, "_beams_run_together_read_at_the_next_stem", lambda *a: None)
    _p, _r, notes = _read(cases["brahms_p5_oboe_84"])
    assert notes[C5].tip["why"] == "a_slab_at_the_tip"


def test_the_filed_count_is_what_the_value_reads(cases, monkeypatch):
    """the row GATHER files carries the count and where it was read, and the count the deciders take from it is two"""
    log, _s = _filed(cases["brahms_p5_oboe_84"], monkeypatch, *ON)
    got = _ruling(log, C5)
    _join, stem = _page_stem(log, cases["brahms_p5_oboe_84"], C5)
    assert stem.detail["tip"]["run_together"] and NS.tip_count(got, [(got["stems"][0], stem)])["levels"] == 2


@pytest.mark.parametrize("name,key", [("brahms_p5_oboe_85", "glyph/5/0/1/6/6"), ("brahms_p5_slab_240", "glyph/5/0/3/6/4")])
def test_a_slab_is_left_cannot_tell_where_the_next_stem_does_not_show_the_same_beams(cases, name, key):
    """THE NEVERS: the next stem shows a slab itself (Oboe bar 85); the next stem's beams do not reach this one (Brahms page 5, the staff below).  "Cannot
    tell" stays, never "one beam" and never "two" ([2.8])."""
    _p, _r, notes = _read(cases[name])
    assert notes[key].tip["kind"] == "cannot_tell" and notes[key].tip["why"] == "a_slab_at_the_tip"


def test_a_slab_thicker_than_the_next_stems_beams_is_not_those_beams(cases, monkeypatch):
    """THE NEVER of the thickness, on the same real ink with the next stem's lower beam read a beam deeper: the mass is then not those two beams.
    CONTROL: with the thickness not asked, the count is taken all the same."""
    def deeper(page, notes):
        for n_ in notes:
            for b in n_.tip.get("left") or []:
                if n_.tip.get("kind") == "beam" and len(n_.tip["left"]) == 2 and b is n_.tip["left"][-1]:
                    b["rows"] = [b["rows"][0], b["rows"][1] + 25]
        return real(page, notes)
    real = NI._beams_run_together_read_at_the_next_stem
    monkeypatch.setattr(NI, "_beams_run_together_read_at_the_next_stem", deeper)
    _p, _r, notes = _read(cases["brahms_p5_oboe_84"])
    assert notes[C5].tip["kind"] == "cannot_tell"
    monkeypatch.setattr(NI, "SAME_BEAMS_WITHIN", 9.0)
    _p, _r, notes = _read(cases["brahms_p5_oboe_84"])
    assert notes[C5].tip["kind"] == "beam"


# ------------------------------------------- 3. a box on a blot at a stem's end

HALF, BLOT = "glyph/0/0/3/6/4", "glyph/0/0/3/6/7"


def _judge(log, key):
    A._ensure_decisions()
    return A.adjudicate_one(log, A.REGISTRY[Q.NOTEHEAD_IS_NOT_A_NOTEHEAD], Subject.from_key(key))


def test_a_box_on_the_blot_a_stem_runs_into_is_not_its_head(cases, monkeypatch):
    """Full-size Litolff page 0, Bassoon bar 7: one half note, a stem up and a stem down, the down stem running into a blot boxed as a black head.  The box is
    refused under its own name and the half note is two voices.  CONTROL (the rule taken away): the down stem carries both and has no free end."""
    case = cases["litolff_p0_bassoon_7"]
    log, summary = _filed(case, monkeypatch, *ON)
    row, refused = _at(log, BLOT)
    assert row is None and refused[-1].detail["on_a_blot"]["deep_sp"] >= NI.DEEPER_THAN_A_HEAD_SP and summary["boxes_on_a_blot"] == 1
    v = _judge(log, BLOT)
    assert (v.outcome, v.value, v.reason) == (Outcome.DECIDED, True, NP.ON_A_BLOT_AT_A_STEMS_END_REASON)
    assert _ruling(log, HALF)["reason"] == "unison_two_voices" and _judge(log, HALF).reason != NP.ON_A_BLOT_AT_A_STEMS_END_REASON
    monkeypatch.setattr(NI, "_boxes_on_a_blot_at_a_stems_end", lambda *a: {})
    log, _summary = _filed(case, monkeypatch, *ON)
    assert _at(log, BLOT)[0] is not None and _judge(log, BLOT).reason != NP.ON_A_BLOT_AT_A_STEMS_END_REASON


def test_what_hangs_under_the_blot_is_not_said_to_be_nothing(cases):
    """the down stem's end is under the blot: "cannot tell", never "bare" ([2.8])"""
    _p, _r, notes = _read(cases["litolff_p0_bassoon_7"])
    down = next(n for n in _r["notes"] if any(h["key"] == HALF for h in n.heads) and n.free == "bottom")
    assert (down.tip["kind"], down.tip["why"]) == ("cannot_tell", "a_blot_at_the_tip")


def test_the_blot_box_is_not_refused_unless_the_switch_is_on(cases, monkeypatch):
    log, _s = _filed(cases["litolff_p0_bassoon_7"], monkeypatch, NS.ENV, NS.ENV_JOIN)
    assert _judge(log, BLOT).reason != NP.ON_A_BLOT_AT_A_STEMS_END_REASON


def test_a_real_octave_keeps_both_its_heads(cases, monkeypatch):
    """THE NEVER: Litolff page 8, Oboe bar 249, two half notes an octave apart on one stem: "heads at both ends" too, but the stem shows past the upper head.
    CONTROL (that not asked, and any depth taken for a blot): the printed upper note goes."""
    case = cases["litolff_p8_oboe_249"]
    _p, res, notes = _read(case)
    assert not res["on_a_blot"] and {"glyph/8/0/2/4/1", "glyph/8/0/2/4/3"} <= set(notes)
    monkeypatch.setattr(NI, "_stops_before_the_middle", lambda *a: True)
    monkeypatch.setattr(NI, "DEEPER_THAN_A_HEAD_SP", 0.0)
    _p, res, _n = _read(case)
    assert "glyph/8/0/2/4/3" in res["on_a_blot"] or "glyph/8/0/2/4/4" in res["on_a_blot"]


# ------------------------------------------- the pins of the landing of 2026-12-28

@pytest.mark.parametrize("name,beats", [("brahms_bar_with_one_open_value", [0.5] * 6), ("litolff_three_scraps_and_open_value", [0.5] * 4)])
def test_a_bar_2_633_refused_is_placed_where_both_players_notes_fill_it(monkeypatch, name, beats):
    """Two real bars `test_cut_off_piece_is_another_bars_2_633` keeps refused (a value left open on a box): Brahms page 1 Flute bar 12 and full-size Litolff
    page 8 Flute bar 250.  His bar truth gives six eighths in each of two voices, and a rest and three eighths for both: with 2.687 on they are placed so,
    which is why that file is pinned to its own rule alone.  CONTROL: at 0 they stay refused.  NEVER Brahms Oboe 9 or a Litolff bar with one player's notes:
    those do not fill, and stay refused with the switch on."""
    from tools.omr.staged import export as EX
    from tools.omr.tests import test_cut_off_piece_is_another_bars_2_633 as T
    fx = T._fixtures()

    def place(n, on):
        monkeypatch.setenv(NS.ENV_JOIN, "1" if on else "0")
        f = fx[n]
        return EX._place_items_in_time([(e, v) for e, v in f["items"]], f["judged"], f["divisions"], f["unplaced"], collections.Counter(), family=f["family"])
    upper, lower = place(name, True)
    assert [e["duration_beats"] for e in upper] == beats and len(lower) == len(beats)
    assert place(name, False) is None
    assert place("brahms_oboe_9_scrap_and_open_value", True) is None and place("litolff_scrap_and_open_rest_value", True) is None
