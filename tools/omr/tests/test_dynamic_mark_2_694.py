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
ROUND2 = {("fs_sf_on_staff", 0): (DM.READ, "sf", None, ["sf"]),
          # ROUND 4 (2026-12-27): Litolff p8 Trumpet 249 (his: no dynamic) -- the tr told by its upright t and its r, refused as letters
          ("fs_tr_I", 0): (DM.REFUSED, None, "a_tr_its_t_upright_and_its_r", [])}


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
    assert m["level"] == DM.REFUSED and m["why"] in ("its_bowl_is_not_at_its_head", "a_tr_its_t_upright_and_its_r"), META[name]["his"]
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


# ── round 3: the wiring behind OMR_ONE_DYNAMIC_READ_WHOLE (ON since landing run 13) ────────────────────────────────────────────────────────────────
def test_switch_truth_table(monkeypatch):
    """ON since landing run 13: unset and empty are ON; only 0/false/no/off turn it off."""
    for v, on in ((None, True), ("", True), ("0", False), ("off", False), ("1", True), ("true", True), ("on", True)):
        if v is None:
            monkeypatch.delenv(DM.SWITCH, raising=False)
        else:
            monkeypatch.setenv(DM.SWITCH, v)
        assert DM.enabled() is on, v


def _fixture_marks(name):
    m = META2[name]
    staves = {tuple(int(v) for v in k.split("/")): v for k, v in m["staves"].items()}
    return DM.page_marks(_Z2[name] < DLI.INK_BELOW, m["letters"], m["texts"], staves, m["sizes"]), staves, m


def test_reads_of_marks_maps_each_level_and_names_the_gap():
    """Litolff p1 Clarinets bar 18 `p` (his p; its bowl run into the note above): GUESSED -> a dynamic carrying its candidates, owned by
    the bar of the staff it stands under, with the bar of the staff below as its gap. A refused word's letter is a word; an unread or
    otherwise refused mark is silent (connect, never guess); a mark no box pointed at is no read."""
    res, staves, m = _fixture_marks("fs_p_cut_bowl")
    cells = {(s, st, 0): [-10000.0, ys[0] - 200, 10000.0, ys[-1] + 200] for (s, st), ys in staves.items()}
    reads = DM.reads_of_marks(res["marks"], cells)
    focus_r = [r for r in reads if abs(r["bbox"][0] - m["focus"][0]) < 3 and abs(r["bbox"][1] - m["focus"][1]) < 3]
    assert len(focus_r) == 1
    r = focus_r[0]
    assert (r["kind"], r["level"], r["spelling"]) == ("dynamic", DM.GUESSED, "p") and "p" in r["candidates"]
    assert r["owner"] == tuple(r["staff"]) + (0,) and r["gap_below"] == tuple(r["staff_below"]) + (0,)
    fake = [dict(level=DM.REFUSED, why="a_letter_of_a_line_of_type", pointed_by=["glyph/1/0/0/0/1"], ink_bbox=[0, 0, 5, 5]),
            dict(level=DM.REFUSED, why="of_a_note", pointed_by=["glyph/1/0/0/0/2"], ink_bbox=[0, 0, 5, 5]),
            dict(level=DM.UNREAD, why="its_ink_runs_into_other_ink", pointed_by=["glyph/1/0/0/0/3"], ink_bbox=[0, 0, 5, 5]),
            dict(level=DM.READ, spelling="f", pointed_by=[], ink_bbox=[0, 0, 5, 5])]
    assert [x["kind"] for x in DM.reads_of_marks(fake, cells)] == ["word", "silent", "silent"]


def test_file_page_files_one_row_per_mark_and_the_gap_row(monkeypatch):
    """GATHER with the switch on: one `Q.DYNAMIC_PAGE_READ` row per mark (reader `dynamic_mark`, its level and candidates), and a
    `Q.DYNAMIC_IN_A_GAP` row on the bar below a gap dynamic. The marks are the real crop's (`page_marks` on Litolff p1 Clarinets 18)."""
    from tools.omr.staged import record as R
    from tools.omr.staged.record import Q, READERS
    res, staves, m = _fixture_marks("fs_p_cut_bowl")
    monkeypatch.setattr(DM, "page_marks", lambda *a, **k: res)
    log = R.Log()
    for L in m["letters"]:
        log.observe(R.Subject.from_key(L["key"]), Q.DYNAMIC_LETTER, [L["letter"], 0.9], reader=READERS.DETECTOR, frame="page",
                    bbox_page_px=L["bbox"], staff_spacing_px=L["sp"], letter=L["letter"])
    for (s, st), ys in staves.items():
        log.observe(R.staff(1, s, st), Q.STAFF_LINES, ys, reader=READERS.DETECTOR, frame="page")
        log.observe(R.cell(1, s, st, 0), Q.CELL_BOX, [-10000.0, ys[0] - 200, 10000.0, ys[-1] + 200], reader=READERS.DETECTOR, frame="page")
    reads = DM.file_page(log, 1, _Z2["fs_p_cut_bowl"])
    rows = log.rows(Q.DYNAMIC_PAGE_READ, R.page(1), scope=R.Scope.SELF_AND_DESCENDANTS)
    assert rows and all(r.reader == READERS.DYNAMIC_MARK for r in rows)
    p = [r for r in rows if r.value == "p" and (r.detail or {}).get("level") == DM.GUESSED]
    assert len(p) == 1 and "p" in p[0].detail["candidates"]
    gaps = log.rows(Q.DYNAMIC_IN_A_GAP, R.page(1), scope=R.Scope.SELF_AND_DESCENDANTS)
    assert any(g.detail["page_read_row"] == p[0].id for g in gaps)
    assert len(reads) >= len(rows)
    # no raster: one abstention per system, nothing read
    log2 = R.Log()
    L = m["letters"][0]
    log2.observe(R.Subject.from_key(L["key"]), Q.DYNAMIC_LETTER, [L["letter"], 0.9], reader=READERS.DETECTOR, frame="page",
                 bbox_page_px=L["bbox"], staff_spacing_px=L["sp"], letter=L["letter"])
    assert DM.file_page(log2, 1, None) == []
    assert log2.refusals(Q.DYNAMIC_PAGE_READ, R.page(1), scope=R.Scope.SELF_AND_DESCENDANTS)


def test_a_read_mark_is_plain_and_a_guessed_one_blue_with_its_candidates():
    """ADJUDICATE: the mark carries its own level -- READ plain (its own boxes already agreed letter by letter), GUESSED blue carrying
    every candidate; the bar's per-bar boxes are no second witness for it. The control: a 2.665 row (no level) keeps 2.665's rule."""
    from tools.omr.staged.adjudicate import Ruling
    from tools.omr.staged.adjudicators.text import _ruling_from_the_page_read
    from types import SimpleNamespace
    from tools.omr.staged.record import Subject
    rows = [SimpleNamespace(id="obs:1", subject=Subject.from_key("glyph/1/0/2/5/1"))]
    got = [dict(text="p", bbox=[5.0, 0, 9, 9], boxes_say="p", row="obs:9", letters=["glyph/1/0/2/5/1"], level=DM.GUESSED,
                candidates=["p", "pp"], why="no_bowl_at_its_head"),
           dict(text="f", bbox=[50.0, 0, 59, 9], boxes_say="f", row="obs:8", letters=[], level=DM.READ, candidates=["f"])]
    w = _ruling_from_the_page_read(got, rows, Ruling(value=["mf"], reason="assembled", detail={"words": [{"text": "mf"}]})).detail["words"]
    assert [c["value"] for c in w[0]["ink_guess"]["candidates"]] == ["p", "pp"] and "ink_guess" not in w[1]
    old = [dict(g) for g in got]
    for g in old:
        g.pop("level"), g.pop("candidates")
    w = _ruling_from_the_page_read(old, rows, Ruling(value=["mf"], reason="assembled", detail={"words": [{"text": "mf"}]})).detail["words"]
    assert all("ink_guess" in x for x in w)


def test_comes_in_at_the_mark_after_rests():
    """The gap decision's test of "a part comes in at the mark": the note nearest the mark within reach, the event before it a rest
    (in this bar, else the bar before's last; nothing before counts as coming in). The control: a note before it means already playing."""
    from tools.omr.staged.adjudicators.text import _comes_in_at
    rest = dict(kind="rest", cx=100.0, x0=95.0)
    note = dict(kind="notehead", cx=200.0, x0=195.0)
    assert _comes_in_at([rest, note], [], 205.0, 40.0) == (True, True)
    assert _comes_in_at([dict(note, cx=120.0, x0=115.0), note], [], 205.0, 40.0) == (True, False)
    assert _comes_in_at([note], [rest], 205.0, 40.0) == (True, True)
    assert _comes_in_at([note], [dict(note, cx=50.0)], 205.0, 40.0) == (True, False)
    assert _comes_in_at([rest], [], 205.0, 40.0) == (False, False)


def test_infer_gives_a_narrowed_gap_dynamic_to_the_top_voice_below():
    """INFER: a NARROWED gap owner {[], [row]} collapses to [row] (one of its own candidates); a DECIDED owner is left alone."""
    from types import SimpleNamespace
    from tools.omr.staged import inferences as I
    from tools.omr.staged.record import Outcome, Candidate
    narrowed = SimpleNamespace(outcome=Outcome.NARROWED, candidates=(Candidate(["obs:7"], 0.0), Candidate([], 0.0)), basis=("obs:7",), detail={})
    log = SimpleNamespace(verdict=lambda q, s: narrowed)
    got = I.gap_dynamic_to_the_part_coming_in(log, "cell/4/0/6/3")
    assert len(got) == 1 and got[0].value == ["obs:7"]
    decided = SimpleNamespace(outcome=Outcome.DECIDED, candidates=(), basis=(), detail={})
    assert I.gap_dynamic_to_the_part_coming_in(SimpleNamespace(verdict=lambda q, s: decided), "cell/4/0/6/3") == []


def test_export_moves_nothing_without_an_inferred_gap_owner():
    """EXPORT: with no INFER verdict on `Q.DYNAMIC_GAP_OWNER` (the switch off, or every gap mark kept above) nothing moves."""
    from tools.omr.staged import export as E
    rec = E.Record({"record": {"observations": [], "verdicts": [], "abstentions": []}})
    assert E._gap_dynamics_moved(rec) == {}
    v = {"id": "vrd:1", "quantity": "dynamic_gap_owner", "subject": "cell/4/0/6/3", "value": ["obs:7"], "decider": "infer:gap_dynamic_to_the_part_coming_in"}
    rec = E.Record({"record": {"observations": [], "verdicts": [v], "abstentions": []}})
    assert list(E._gap_dynamics_moved(rec)) == ["obs:7"]
    v2 = dict(v, decider="adjudicate_dynamic_gap_owner")
    rec = E.Record({"record": {"observations": [], "verdicts": [v2], "abstentions": []}})
    assert E._gap_dynamics_moved(rec) == {}


def _gap_log(spelling="f", below_voices=2, above_note_at_mark_after_rest=False, below_own_mark=False):
    """A system of two staves, bar 3 of each, laid out as Brahms p4 Horn bar 66 is (his BELOW, the dry run's one move): the staff
    above already playing and carrying `f` from earlier in the system; the bar below in two voices, its top voice resting then coming
    in at the mark, its bottom voice playing through. The `f` is printed in the gap at x=300 (page px, staff space 20)."""
    from tools.omr.staged import record as R
    from tools.omr.staged.record import Q, READERS, Verdict, Outcome
    log = R.Log()
    sysm = R.system(4, 0)
    above, below = R.cell(4, 0, 0, 3), R.cell(4, 0, 1, 3)
    n = [0]

    def glyph(st, cat, x, y):
        n[0] += 1
        g = R.glyph(4, 0, st, 3, n[0])
        log.observe(g, Q.GLYPH_BOX, cat, reader=READERS.DETECTOR, frame="page", category=cat, bbox_page_px=[x - 8, y - 6, x + 8, y + 6])
        return g.to_key()
    if above_note_at_mark_after_rest:
        glyph(0, "notehead", 150, 100), glyph(0, "rest", 225, 100), glyph(0, "notehead", 300, 100)
    else:
        glyph(0, "notehead", 150, 100), glyph(0, "notehead", 225, 100), glyph(0, "notehead", 300, 100)
    top = [glyph(1, "rest", 150, 200), glyph(1, "notehead", 300, 195)]
    bottom = [glyph(1, "notehead", 150, 230), glyph(1, "notehead", 225, 230), glyph(1, "notehead", 300, 232)]
    voices = [top, bottom] if below_voices == 2 else [top + bottom]
    log.record(Verdict(id="vrd:v", subject=below, quantity=Q.VOICES, outcome=Outcome.DECIDED, value={"n_voices": below_voices, "voices": voices},
                       decider="adjudicate_voices", reason="test"))
    log.observe(sysm, Q.DYNAMIC_PAGE_READ, "f", reader=READERS.DYNAMIC_MARK, frame="page", kind="dynamic", level=DM.READ,
                owner=above.to_key(), bbox_page_px=[90, 125, 110, 140])
    row = log.observe(sysm, Q.DYNAMIC_PAGE_READ, spelling, reader=READERS.DYNAMIC_MARK, frame="page", kind="dynamic", level=DM.READ,
                      owner=above.to_key(), gap_below=below.to_key(), bbox_page_px=[290, 140, 310, 158])
    if below_own_mark:
        log.observe(sysm, Q.DYNAMIC_PAGE_READ, spelling, reader=READERS.DYNAMIC_MARK, frame="page", kind="dynamic", level=DM.READ,
                    owner=below.to_key(), bbox_page_px=[292, 250, 312, 268])
    log.observe(below, Q.DYNAMIC_IN_A_GAP, spelling, reader=READERS.DYNAMIC_MARK, frame="page", page_read_row=row.id,
                owner=above.to_key(), bbox_page_px=[290, 140, 310, 158], level=DM.READ, space_page_px=20.0)
    return log, below, row.id


def test_the_gap_decision_on_a_log_narrows_only_where_every_test_holds():
    """ADJUDICATE on a real `Log` through `adjudicate_one`: the laid-out Horn 66 case NARROWS {[row], []} for INFER (both owners fit).
    Its controls, each one test failing: one voice below; the staff above comes in at the mark after a rest; the staff below has its own
    `f` printed there; an accent (`sf`) where the staff above strikes a note at the mark -- each keeps the mark above, DECIDED []."""
    from tools.omr.staged import adjudicate as A
    from tools.omr.staged.record import Q, Outcome
    A._ensure_decisions()
    spec = A.REGISTRY[Q.DYNAMIC_GAP_OWNER]
    assert Q.DYNAMIC_GAP_OWNER in A.ORDER
    log, below, rid = _gap_log()
    v = A.adjudicate_one(log, spec, below)
    assert v.outcome is Outcome.NARROWED and sorted(tuple(c.value) for c in v.candidates) == [(), (rid,)], v
    for kw in (dict(below_voices=1), dict(above_note_at_mark_after_rest=True), dict(below_own_mark=True), dict(spelling="sf")):
        log, below, rid = _gap_log(**kw)
        v = A.adjudicate_one(log, spec, below)
        assert v.outcome is Outcome.DECIDED and v.value == [], (kw, v)


# ── round 4: the three causes of round 3's failed dry run, each rule alone on a real judged crop, each control able to fail ─────────
_Z4 = np.load(os.path.join(os.path.dirname(__file__), "data_dynamic_mark_2_694_r4.npz"), allow_pickle=False)
META4 = json.loads(str(_Z4["meta"]))


def focus4(name):
    m = META4[name]
    staves = {tuple(int(v) for v in k.split("/")): v for k, v in m["staves"].items()}
    got = [q for q in DM.page_marks(_Z4[name] < DLI.INK_BELOW, m["letters"], m["texts"], staves, m["sizes"])["marks"]
           if abs(q["ink_bbox"][0] - m["focus"][0]) < 3 and abs(q["ink_bbox"][1] - m["focus"][1]) < 3]
    assert len(got) == 1, name
    return got[0]


def kind4(name):
    """What the ADJUDICATE connection sees: the mark as a page read (`reads_of_marks`) -- dynamic, word or silent."""
    m = focus4(name)
    return DM.reads_of_marks([m], {})[0]["kind"]


@pytest.mark.parametrize("name", sorted(META4))
def test_round4_every_crop_reads_as_its_page_did(name):
    m, want = focus4(name), META4[name]
    assert (m["level"], m["spelling"], m["why"]) == (want["level"], want["spelling"], want["why"]), want["his"]


@pytest.mark.parametrize("name, switch, why", [
    # (a) a refusal that says what the ink IS: never silent, so the per-bar box rules never write the box's f plain there
    ("fs_cresc_word_a", "NO_STROKE_IN_A_TEXT_BOX_IS_A_WORD", "letters_of_a_word_of_type"),     # the c of cresc. boxed as an f
    ("fs_tr_on_staff_a", "UPRIGHT_STROKE_WITH_ITS_R_IS_A_TR", "a_tr_its_t_upright_and_its_r"),  # a tr on the staff lines
])
def test_round4_a_refusal_that_names_the_ink_is_a_word_and_its_control_fails(name, switch, why, monkeypatch):
    m = focus4(name)
    assert (m["level"], m["why"]) == (DM.REFUSED, why) and kind4(name) == "word", META4[name]["his"]
    monkeypatch.setattr(DM, switch, False)
    assert kind4(name) == "silent"                 # round 3: silent, so the bar went to the box rules, which wrote `f` plain


def test_round4_pieces_a_lifted_line_leaves_stay_silent_never_a_word():
    """Litolff p3 Violin bar 102, his ff: the staff line lifted through the ff leaves pieces with no stroke and no text box. Those are
    not a word: silent, and the bar is decided as today (the box rules read his ff)."""
    m = focus4("fs_ff_cut_by_line_CONTROL")
    assert m["why"] == "no_f_or_p_stroke_in_it" and kind4("fs_ff_cut_by_line_CONTROL") == "silent"


def test_round4_the_first_choice_is_the_inks_f_count(monkeypatch):
    """Litolff p9 Trumpet bar 296, his ff: two f strokes and a short stroke beside them (a stem); the boxes letter by letter say ff."""
    m = focus4("fs_ff_short_stroke_b")
    assert (m["level"], m["spelling"], m["candidates"]) == (DM.GUESSED, "ff", ["ff", "fff"])
    monkeypatch.setattr(DM, "FIRST_CHOICE_FROM_THE_INKS_F_COUNT", False)
    assert focus4("fs_ff_short_stroke_b")["spelling"] == "fff"


def test_round4_a_letter_cut_by_a_stem_is_counted(monkeypatch):
    """Litolff p7 Clarinet bar 233, his pp: a stem through the first p; the p beside the stroke is still a letter of the mark."""
    m = focus4("fs_pp_stem_through_b")
    assert (m["level"], m["spelling"], m["candidates"]) == (DM.GUESSED, "pp", ["pp", "p"])
    monkeypatch.setattr(DM, "A_LETTER_CUT_BESIDE_IS_COUNTED", False)
    assert focus4("fs_pp_stem_through_b")["candidates"] == ["p"]


def test_round4_a_counter_is_a_letter_of_type_not_the_m_of_mp(monkeypatch):
    """Litolff p1 `Bassop cresc.`, his p: the o of Basso touches the p. An o closes round a counter; an m, s or r never does."""
    m = focus4("fs_basso_p_b")
    assert (m["level"], m["spelling"], m["candidates"]) == (DM.GUESSED, "p", ["p"])
    monkeypatch.setattr(DM, "A_SMALL_PIECE_WITH_A_COUNTER_IS_TYPE", False)
    assert focus4("fs_basso_p_b")["spelling"] == "mp"
    monkeypatch.setattr(DM, "UNNAMED_SMALL_LETTER_IS_SMALL", False)
    assert focus4("fs_basso_p_b")["spelling"] == "fp"      # round 3: an f or a p admitted as "a small letter"


def test_round4_a_dynamic_before_a_word_the_word_reader_read(monkeypatch):
    """Litolff p8 Flute bar 268, his f: `f Adagio.` -- the f outside the read word's text box is its own mark, blue; the arc run into
    its foot is no z (no box names one): f first."""
    m = focus4("fs_f_adagio_c")
    assert (m["level"], m["spelling"], m["candidates"]) == (DM.GUESSED, "f", ["f", "fz"])
    monkeypatch.setattr(DM, "AFTER_F_UNNAMED_KEEPS_THE_F_FIRST", False)
    assert focus4("fs_f_adagio_c")["spelling"] == "fz"
    monkeypatch.setattr(DM, "A_DYNAMIC_OUTSIDE_THE_READ_WORD_IS_ITS_OWN", False)
    assert focus4("fs_f_adagio_c")["level"] == DM.REFUSED      # round 3: refused as a letter of the word -> nothing written


@pytest.mark.parametrize("name, before", [("bra_pesante_word", "pp"), ("bra_espr_word", "mp")])
def test_round4_a_letter_of_a_read_word_is_the_words_and_its_control_fails(name, before, monkeypatch):
    """Brahms p4 Timpani bar 60 `pesante` and p1 Violin bar 11 `espr.`, his truth no dynamic on either: every piece lies in one word
    the word reader READ, so the p is that word's letter -- refused as a word, never silent (a silent refusal hands the bar to the
    box rules)."""
    m = focus4(name)
    assert (m["level"], m["why"]) == (DM.REFUSED, "a_letter_of_a_word_the_word_reader_read") and kind4(name) == "word"
    monkeypatch.setattr(DM, "A_LETTER_OF_A_READ_WORD_IS_THE_WORDS", False)
    assert focus4(name)["spelling"] == before          # round 3 code: the p of the word read as a dynamic


def test_round4_a_read_word_never_takes_a_dynamic_or_a_spaced_text():
    """The rule's never: the word reader's text must be ONE word of type, not a dynamic, for its letters to be the word's."""
    assert DM._a_word_not_a_dynamic("pesante") and DM._a_word_not_a_dynamic("espr.")
    for t in ("pp", "sfz", "mf.", "p cresc.", "più f", "", None, "3"):
        assert not DM._a_word_not_a_dynamic(t), t


def test_round5_a_z_is_read_from_its_ink_and_its_control_fails(monkeypatch):
    """Brahms p4 Violin bar 78, his f: the detector's z box lies inside the f's own ink; no piece of its own and no ink low and right
    of the f's stem -- no z. The f is read alone."""
    m = focus4("bra_z_box_inside_f")
    assert (m["level"], m["spelling"]) == (DM.READ, "f") and m.get("z_box_without_ink") == "z"
    monkeypatch.setattr(DM, "A_Z_IS_READ_FROM_ITS_INK", False)
    m = focus4("bra_z_box_inside_f")
    assert (m["spelling"], m["candidates"]) == ("fz", ["fz", "f"])     # round 4: the box's z first


@pytest.mark.parametrize("name, page_xy, here, nxt, moves", [
    # Brahms p1 1st Violins: his pp is bar 21 (Sean 2026-12-27 "Bar 21"); 43% of its ink stands past the barline
    ("bra_pp_across_barline", (4477, 6151), ((1, 8, 5), (3993, 5883, 4534, 6204)), ((1, 8, 6), (4534, 5883, 4975, 6204)), True),
    # Litolff p3 Cello bar 94: his ff is bar 94; its ink only touches the barline (3%)
    ("fs_ff_touching_barline_CONTROL", (3926, 3160), ((0, 9, 11), (3838, 2965, 4045, 3334)), ((0, 9, 12), (4045, 2965, 4382, 3334)), False),
])
def test_round5_a_dynamic_across_a_barline_is_the_next_bars_and_its_control_fails(name, page_xy, here, nxt, moves, monkeypatch):
    """The page fact of 2026-12-27: a dynamic printed across a barline belongs to the bar after it -- read from the barline's own ink on
    the staff against the mark's ink, the bar boxes only saying which upright is the barline. Never by the middle of its ink alone."""
    fx, fy = META4[name]["focus"]
    ox, oy = page_xy[0] - fx, page_xy[1] - fy
    sh = lambda b: [b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy]
    cells = {here[0]: sh(here[1]), nxt[0]: sh(nxt[1])}
    m = focus4(name)
    r = [x for x in DM.reads_of_marks([m], cells)][0]
    assert r["owner"] == (nxt[0] if moves else here[0]), (m.get("uprights_through_it"), m.get("past_the_barline_share"))
    monkeypatch.setattr(DM, "A_DYNAMIC_ACROSS_A_BARLINE_IS_THE_NEXT_BARS", False)
    r = [x for x in DM.reads_of_marks([focus4(name)], cells)][0]
    assert r["owner"] == here[0]                        # round 4: the middle of its ink


@pytest.mark.parametrize("name, his", [("bra_mf_CONTROL", "mf"), ("fs_sf_cut_s_CONTROL", "sf")])
def test_round4_controls_real_mf_and_sf_stay_plain(name, his):
    """Brahms p4 mf (an m whose leg a neck cut closes: no counter of type) and Litolff p1 Flutes 42 sf (the s cut by a line is the
    small letter already read, never a p): both stay plain and right."""
    m = focus4(name)
    assert (m["level"], m["spelling"]) == (DM.READ, his)


# ── round 6: the two Brahms p4 right->wrong of round 5's read; each rule abstains (UNREAD: silent, the bar decided as today) ──────────
_Z6 = np.load(os.path.join(os.path.dirname(__file__), "data_dynamic_mark_2_694_r6.npz"), allow_pickle=False)
META6 = json.loads(str(_Z6["meta"]))


def focus6(name):
    m = META6[name]
    staves = {tuple(int(v) for v in k.split("/")): v for k, v in m["staves"].items()}
    got = [q for q in DM.page_marks(_Z6[name] < DLI.INK_BELOW, m["letters"], m["texts"], staves, m["sizes"])["marks"]
           if abs(q["ink_bbox"][0] - m["focus"][0]) < 3 and abs(q["ink_bbox"][1] - m["focus"][1]) < 3]
    assert len(got) == 1, name
    return got[0]


@pytest.mark.parametrize("name, before", [
    ("bra_f_then_head", "fp"),        # Trumpet 68, his f: the head of the note after the f, its stem and ledger lines lifted
    ("bra_flat_then_head", "p"),      # Timpani 60, his none: a flat and the head after it
])
def test_round6_a_notehead_no_box_names_is_no_letter_and_its_control_fails(name, before, monkeypatch):
    """A notehead is a solid oval; a letter is drawn in strokes. Ink no box names, that touched the stem or ledger lines taken out and
    is solid, is the note's head: never a letter added to the mark. The mark is silent, so the bar is decided as today."""
    m = focus6(name)
    assert (m["level"], m["why"]) == (DM.UNREAD, "a_notehead_no_box_names_carries_a_stroke"), META6[name]["his"]
    assert DM.reads_of_marks([m], {})[0]["kind"] == "silent"
    monkeypatch.setattr(DM, "A_SOLID_HEAD_NO_BOX_NAMES_IS_NO_LETTER", False)
    assert focus6(name)["spelling"] == before            # round 5: the head's ink read as a p


def test_round6_an_m_cut_by_a_line_and_run_into_the_f_is_never_an_s_and_its_control_fails(monkeypatch):
    """Timpani 78, his mf: a staff line cuts the m into legs and its last leg runs into the f -- the m has no width of its own to measure,
    so the ink cannot overrule the box's m: silent, the bar decided as today (mf)."""
    m = focus6("bra_mf_m_cut_into_f")
    assert (m["level"], m["why"]) == (DM.UNREAD, "a_small_letter_cut_by_a_line_and_run_into_the_f") and m["small_before_cut_into_the_f"] == 2
    monkeypatch.setattr(DM, "A_CUT_SMALL_LETTER_RUN_INTO_THE_F_HAS_NO_WIDTH", False)
    m = focus6("bra_mf_m_cut_into_f")
    assert (m["spelling"], m["candidates"]) == ("sf", ["sf", "mf", "f"])     # round 5: the narrow pieces read as an s


def test_round6_a_bold_f_is_not_solid_like_a_head():
    """The rule's other side, on the crop's own ink: the f itself (raw ink, nothing lifted) is drawn in strokes -- it neither fills its
    outline nor keeps a core -- so the rule never takes a letter's own ink for a head (the head's side is the test above)."""
    m = META6["bra_f_then_head"]
    ink = _Z6["bra_f_then_head"] < DLI.INK_BELOW
    sp = m["sizes"]["space_px"]
    fx, fy = (int(v) for v in m["focus"])
    import cv2
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink[fy - 2:fy + 70, fx - 2:fx + 120].astype(np.uint8), connectivity=8)
    shapes = sorted(((int(st[k][0]), DM.solid_like_a_head(lab == k, sp)) for k in range(1, n) if st[k][4] > 400), key=lambda t: t[0])
    f_solid, f_core = shapes[0][1]
    assert f_solid < DM.HEAD_SOLID_SHARE and f_core < DM.HEAD_CORE_SHARE      # the f: strokes
