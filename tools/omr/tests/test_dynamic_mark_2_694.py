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
