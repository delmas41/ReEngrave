"""ROADMAP 2.694 round 1 -- one dynamic, read once, whole, from the page's ink (`tools/omr/staged/dynamic_mark.py`; STAGED; front
end only: the module has no call site).

Every test reads a REAL crop of a judged place: the grey pixels of Sean's truth pages (Litolff full size pages 1, 2, 5, 7, 8;
Brahms / Breitkopf pages 1, 4), with the detector's dynamic-letter boxes and the word reader's text boxes that stood there in the
saved gathers, the staff lines, and the page's own sizes (its staff space, line thickness, clear f and clear p). Nothing is drawn.
One crop is a third publisher's page (Novello) that Sean has NOT judged: it is named so, and what is printed there is our look.
The fixture is the `.npz` beside this file; `meta[name]["his"]` says what Sean's truth has at the place and `"today"` what the
written file had there on the tree this lane branched from.
"""
import json
import os

import numpy as np
import pytest

from tools.omr.staged import dynamic_letters_ink as DLI
from tools.omr.staged import dynamic_mark as DM

_Z = np.load(os.path.join(os.path.dirname(__file__), "data_dynamic_mark_2_694.npz"), allow_pickle=False)
META = json.loads(str(_Z["meta"]))


def marks(name):
    m = META[name]
    staves = {tuple(int(v) for v in k.split("/")): v for k, v in m["staves"].items()}
    return DM.page_marks(_Z[name] < DLI.INK_BELOW, m["letters"], m["texts"], staves, m["sizes"])["marks"]


def at(name, want):
    """The mark whose ink starts where the fixture's expected mark `want` starts."""
    got = [q for q in marks(name) if abs(q["ink_bbox"][0] - want["ink_bbox"][0]) < 2 and abs(q["ink_bbox"][1] - want["ink_bbox"][1]) < 2]
    assert len(got) == 1, (name, want, [(q["level"], q["ink_bbox"]) for q in marks(name)])
    return got[0]


def focus(name):
    return at(name, next(e for e in META[name]["marks"] if e["focus"]))


def live(name):
    return [q for q in marks(name) if q["level"] in (DM.READ, DM.GUESSED)]


#: ROUND 2 (2026-12-27): readings that moved, each toward his truth, by one change counted alone both ways in the dry run
#: (`fs_sf_on_staff`: his sf; the s named by its ink, the mark on the lines read whole -> plain)
ROUND2 = {("fs_sf_on_staff", 0): (DM.READ, "sf", None, ["sf"])}


@pytest.mark.parametrize("name", sorted(META))
def test_every_crop_reads_as_its_page_did(name):
    """The dry run's reading of each place, pinned: level, spelling, candidates, why."""
    for i, want in enumerate(META[name]["marks"]):
        got = at(name, want)
        expect = ROUND2.get((name, i), (want["level"], want["spelling"], want["why"], want["candidates"]))
        assert (got["level"], got["spelling"], got["why"], got["candidates"]) == expect, (name, META[name]["his"])


# ── group I: ink that is not a dynamic, boxed as one ───────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("name", ["fs_tr_I", "bra_tr_I"])
def test_a_tr_is_not_a_dynamic(name):
    """Sean has no dynamic here; the written file had `f` (Litolff) and `ff` (Brahms), plain. A tr's long stroke carries no bowl at
    its head, and ink stands low and right of it (its r)."""
    m = focus(name)
    assert m["level"] == DM.REFUSED and m["why"] == "its_bowl_is_not_at_its_head", META[name]["his"]
    assert not live(name)


def test_the_p_of_pizz_is_the_words_letter():
    """Litolff p8 Viola bar 254: `pizz.`, written `fz` plain. Letters running on at letter spacing inside the word reader's text box."""
    m = focus("fs_pizz_I")
    assert m["level"] == DM.REFUSED and m["why"] == "a_letter_of_a_line_of_type"
    # the neighbour that must not change: the real p standing by itself in the same crop
    assert [(q["level"], q["spelling"]) for q in live("fs_pizz_I")] == [(DM.READ, "p")]


def test_a_dynamic_stands_at_the_end_of_sempre_piu():
    """Litolff p7 Violin bar 220: `sempre piu p`; his truth `p`, written `mp` plain. The p of `piu` is the word's; the dynamic is
    the letter standing apart at its end."""
    m = focus("fs_piu_p")
    assert (m["level"], m["spelling"]) == (DM.READ, "p")
    assert all(q["ink_bbox"][0] >= m["ink_bbox"][0] for q in live("fs_piu_p")), "a letter of sempre / piu was read as a dynamic"


def test_piu_f_is_an_f_at_the_end_of_a_word():
    """Brahms p4 Cello bar 63: his truth `piu-f`; written `f` and an extra `p` (the p of piu). One mark: the f."""
    assert [(q["level"], q["spelling"], q.get("of_a_word")) for q in live("bra_piu_f")] == [(DM.READ, "f", "it_stands_at_the_end_of_a_word_of_type")]


# ── group II: one letter seen through several crops ────────────────────────────────────────────────────────────────────────────────
def test_three_boxes_on_one_f_are_one_mark():
    """Litolff p7 Violin bar 240: his truth `f`; the written file left it unread (blue). Three boxes point at the same ink."""
    m = focus("fs_f_II")
    assert (m["level"], m["spelling"]) == (DM.READ, "f") and len(m["pointed_by"]) == 3
    assert len(live("fs_f_II")) == 1


# ── group IV: the count, and f or p, read from boxes ───────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("name, his", [("fs_f_IV", "f"), ("fs_p_IV", "p"), ("fs_p_VI", "p"), ("bra_pp_IV", "pp")])
def test_strokes_are_counted_and_sized_from_the_ink(name, his):
    """Written p / unread / pp / ppp where Sean has f / p / p / pp: the strokes are counted in the ink, each as tall as the page's
    own f or p. (fs_p_VI is group VI: the word reader had doubled the letter.)"""
    m = focus(name)
    assert (m["level"], m["spelling"]) == (DM.READ, his), (META[name]["his"], META[name]["today"])
    assert all(w == "ink" for _x, _t, w in m["letters"])


def test_an_s_a_box_calls_m_is_carried_blue_with_both():
    """Brahms p4 Bassoon bar 74: his truth `sf`, written `mf` plain. The ink before the f is too narrow for an m: never plain, the
    ink's spelling first, the box's carried."""
    m = focus("bra_sf_IV")
    assert m["level"] == DM.GUESSED and m["candidates"][:2] == ["sf", "mf"]


# ── group V: two dynamics in one bar ───────────────────────────────────────────────────────────────────────────────────────────────
def test_f_then_p_in_one_bar_are_two_marks():
    """Brahms p1 Bassoon bar 9: his truth `f` then `p`. Two marks on one staff, each read once."""
    got = sorted((q["ink_bbox"][0], q["spelling"]) for q in live("bra_f_p_V") if q["staff"] == focus("bra_f_p_V")["staff"])
    assert [s for _x, s in got] == ["f", "p"]


# ── the neighbours that must not change ────────────────────────────────────────────────────────────────────────────────────────────
def test_a_real_sf_stays_sf():
    m = focus("fs_sf_same")
    assert (m["level"], m["spelling"]) == (DM.READ, "sf") and ("s", "box") in [(t, w) for _x, t, w in m["letters"]]


def test_a_real_mf_stays_mf():
    assert (focus("bra_mf_same")["level"], focus("bra_mf_same")["spelling"]) == (DM.READ, "mf")


def test_a_p_before_cresc_stays_a_p():
    """Litolff p1 Trumpets bar 18: `p cresc.`. The p stands a word space from the word: the dynamic; the word is the word reader's."""
    m = focus("fs_p_cresc_same")
    assert (m["level"], m["spelling"]) == (DM.READ, "p") and m["beside"]["right"]["in_text"]


def test_a_dynamic_on_the_staff_lines_read_whole_is_plain(monkeypatch):
    """Litolff p1 Flutes bar 41, his sf, printed on the staff lines. ROUND 2: a mark on the lines whose letters are read whole is
    plain like any other (11 of his right dynamics went blue for it alone and none wrong); its s is named by its own ink (narrow,
    no upright stem). The control fails: with either change off the mark is not plain."""
    m = focus("fs_sf_on_staff")
    assert m["on_staff"] and (m["level"], m["spelling"]) == (DM.READ, "sf")
    monkeypatch.setattr(DM, "ON_STAFF_PLAIN_WHEN_WHOLE", False)
    assert focus("fs_sf_on_staff")["level"] == DM.GUESSED
    monkeypatch.setattr(DM, "ON_STAFF_PLAIN_WHEN_WHOLE", True)
    monkeypatch.setattr(DM, "SMALL_LETTER_FROM_INK", False)
    assert focus("fs_sf_on_staff")["level"] == DM.GUESSED


def test_third_publisher_an_m_no_reader_takes_keeps_the_f_from_plain():
    """Novello p8 (a third publisher; the print shows mf by OUR look -- NOT a mark Sean has judged). Its m is not shaped like the
    other two plates' letters and no reader takes it; a box names it m. The f beside it is never written plain: mf is carried
    first, f second."""
    m = focus("nov_mf_OUR_LOOK")
    assert m["level"] == DM.GUESSED and m["candidates"] == ["mf", "f"]


# ── each control can fail: the rule removed, its real case goes wrong ──────────────────────────────────────────────────────────────
def test_without_the_bowl_rule_a_tr_is_taken_for_a_dynamic(monkeypatch):
    monkeypatch.setattr(DM, "P_HEAD_HEAVY", 0.0)
    assert focus("bra_tr_I")["level"] != DM.REFUSED


def test_without_the_line_of_type_rule_pizz_gives_a_dynamic(monkeypatch):
    monkeypatch.setattr(DM, "WORD_SPACE_SPACES", 0.0)
    assert len(live("fs_pizz_I")) > 1


def test_without_the_m_width_rule_the_sf_is_written_mf_plain(monkeypatch):
    monkeypatch.setattr(DM, "M_REACH_JOINED", 0.0)
    m = focus("bra_sf_IV")
    assert (m["level"], m["spelling"]) == (DM.READ, "mf")


def test_without_the_stroke_count_two_p_are_not_told_from_one(monkeypatch):
    """The count is the ink's: with no long stroke found there is no dynamic at all (nothing falls back to the boxes)."""
    monkeypatch.setattr(DM, "STROKE_LONG", 9.0)
    assert not live("bra_pp_IV")


def test_without_the_ink_beside_rule_the_third_publishers_mf_is_a_plain_f(monkeypatch):
    monkeypatch.setattr(DM, "SMALL_BEFORE", ())
    m = focus("nov_mf_OUR_LOOK")
    assert (m["level"], m["spelling"]) == (DM.READ, "f")


# ── round 2: whose is a dynamic in the gap between two staves (the pure rule; facts as the 12-26 night's written file read them) ──
def test_gap_dynamic_goes_to_the_part_coming_in_below_where_the_part_above_already_has_it():
    """Brahms p4 Horn bar 66 `f` between the two horn staves; Sean gave it to the lower staff (DECISIONS 2026-12-26). Our file: the
    lower horns' bar holds two voices of different rhythm, its top voice comes in after rests at the f; the upper horns play on and
    carry f already. Narrowed for INFER, never decided."""
    r = DM.gap_owner("f", True, True, False, "f")
    assert r["narrowed"] and r["candidates"] == ["below_top_voice", "above"]


def test_gap_dynamic_stays_above_where_it_is_a_change_for_the_part_above():
    """Litolff p8 Bassoon / Trumpet bar 268 `f` (his: the Bassoons'): the four other conditions hold, but the Bassoons carry p, so
    the f is a change for them. The control fails: had they carried f, it would move."""
    assert DM.gap_owner("f", True, True, False, "p")["owner"] == "above"
    assert DM.gap_owner("f", True, True, False, "f")["narrowed"]


def test_an_accent_in_the_gap_stays_with_the_staff_whose_note_it_strikes():
    """Litolff p1 Clarinets / Bassoons bar 41 `sf` (his: the Clarinets'). Sean 2026-12-27 withdrew the accent never ("any marking
    relating to a voice can be put above or below ... all of the other factors do apply"). Round 3, the 13 Litolff gap sf the never
    held: the Clarinets strike a note at the sf, and the Bassoons have their own sf under them there -- each test alone keeps it.
    Our file: two voices below, the Bassoons' top voice comes in after a rest, the Clarinets were already playing, their last mark sf."""
    assert DM.gap_owner("sf", True, True, False, "sf", above_strikes_here=True, below_has_its_own_here=True)["owner"] == "above"
    assert DM.gap_owner("sf", True, True, False, "sf", above_strikes_here=True, below_has_its_own_here=False)["owner"] == "above"
    assert DM.gap_owner("sf", True, True, False, "sf", above_strikes_here=False, below_has_its_own_here=True)["owner"] == "above"


def test_an_accent_is_never_carried_and_moves_only_where_the_staff_above_strikes_nothing():
    """The control fails: with no note struck above and no sf of its own below, the same accent is narrowed; "the part above
    already carries it" is no test for an accent (it is printed at every note it strikes); an unknown strike keeps it above."""
    r = DM.gap_owner("sf", True, True, False, None, above_strikes_here=False)
    assert r["narrowed"] and r["candidates"] == ["below_top_voice", "above"]
    assert DM.gap_owner("sf", True, True, False, "sf", above_strikes_here=None)["owner"] == "above"


def test_a_level_the_staff_below_already_has_there_stays_above():
    """Sean 2026-12-26 "there's no reason to restate the same dynamic marking": where the staff below has its own f under it at the
    same place, the gap f is not its second copy."""
    assert DM.gap_owner("f", True, True, False, "f", below_has_its_own_here=True)["owner"] == "above"


def test_an_unknown_never_moves_it():
    assert DM.gap_owner("p", True, True, False, None)["owner"] == "above"


# ── round 2: each change on its real crop, and each control failing with the change off ───────────────────────────────────────────
_Z2 = np.load(os.path.join(os.path.dirname(__file__), "data_dynamic_mark_2_694_r2.npz"), allow_pickle=False)
META2 = json.loads(str(_Z2["meta"]))


def focus2(name):
    m = META2[name]
    staves = {tuple(int(v) for v in k.split("/")): v for k, v in m["staves"].items()}
    got = [q for q in DM.page_marks(_Z2[name] < DLI.INK_BELOW, m["letters"], m["texts"], staves, m["sizes"])["marks"]
           if abs(q["ink_bbox"][0] - m["focus"][0]) < 3 and abs(q["ink_bbox"][1] - m["focus"][1]) < 3]
    assert len(got) == 1, name
    return got[0]


@pytest.mark.parametrize("name, switch, plain", [
    ("fs_f_foot_blob", "SMALL_LETTER_FROM_INK", "f"),            # the f's foot printed apart is the f's, not the s of sf
    ("fs_pp_free_box_fp", "INK_P_WITH_ITS_BOWL_OVER_A_BOX", "pp"),  # a free p with its bowl is a p, whatever a box said
    ("bra_f_cut_by_line", "CUT_BY_A_LIFTED_LINE_IS_ITS_OWN", "f"),  # its hook cut off by a staff line is still the f's
])
def test_round2_change_reads_his_dynamic_plain_and_its_control_fails(name, switch, plain, monkeypatch):
    m = focus2(name)
    assert (m["level"], m["spelling"]) == (DM.READ, plain), META2[name]["his"]
    monkeypatch.setattr(DM, switch, False)
    assert focus2(name)["level"] != DM.READ


def test_round2_a_p_whose_bowl_a_note_cuts_is_blue_not_red(monkeypatch):
    """Litolff p1 Clarinets bar 18, his p: the bowl runs into the note above; the boxes say p. Blue p, never plain."""
    m = focus2("fs_p_cut_bowl")
    assert (m["level"], m["spelling"]) == (DM.GUESSED, "p")
    monkeypatch.setattr(DM, "SPOILED_SHAPE_CARRIES_ITS_BOXES", False)
    assert focus2("fs_p_cut_bowl")["level"] == DM.UNREAD


def test_round2_third_publisher_the_z_keeps_sfz_from_plain():
    """Novello p8 (third publisher; sfz by OUR look, NOT judged by Sean). The z stands where the f's crossbar reaches over it; a
    round-2 try that took ink inside the f's reach as the f's own wrote it `sf` plain and was removed. Never plain."""
    assert focus2("nov_sfz_OUR_LOOK")["level"] != DM.READ
