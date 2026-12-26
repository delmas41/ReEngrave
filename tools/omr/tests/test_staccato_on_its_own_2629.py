"""ROADMAP 2.629 (`OMR_STACCATO_DOT_ON_ITS_OWN`, LANDED ON 2026-12-23, deny-list) -- a staccato is a small round dot standing on its own, and it belongs to the
note whose head stands nearest it, on either staff (`staccato_ink.py`; STAGED ADJUDICATE `rhythm.adjudicate_dot_role`, EXPORT
`export._place_dot_role_marks`).

Controls from REAL marks (CLAUDE §2 rule 7): every case is a dot on his truth pages (Litolff full-size p1/p3, Brahms 317803 p1/p4), with the record
rows the rules read (`staccato_on_its_own_2629.json`, cut from the saved gathers by the lane's dry run) and the page pixels around it
(`staccato_on_its_own_2629.npz`, packed bits, from the same rasters). `real_path` is what the real pipeline's dot role said for the dot with the
rules on (the dry run): each pure call below must say the same. Each guard is shown to fail without it.
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import staccato_ink as SI

FIX = pathlib.Path(__file__).parent / "fixtures"
CASES = json.loads((FIX / "staccato_on_its_own_2629.json").read_text())
_Z = np.load(FIX / "staccato_on_its_own_2629.npz")
#: the dry run named the dynamic refusal before it was given its final reason word
_DRY_RUN_NAMES = {"ink_of_a_dynamic": SI.DYNAMIC_REASON}


def _crop(name):
    c = CASES[name]
    h, w = c["crop_shape"]
    return np.unpackbits(_Z[name], axis=1)[:, :w].astype(bool)


def _space_page(c):
    bb, box = c["bbox_page_px"], c["box"]
    return float(c["cell_staff_space"]) * (float(bb[2]) - float(bb[0])) / float(box[3])      # box = [class, x, y, w, h] in cell px


def _decide(c, heads=None):
    """`rhythm._staccato_on_its_own`'s order on the case's rows: rule A (one piece / full stop / read dynamic), then rule B. -> (reason or None, owner)."""
    how, det = SI.dot_on_its_own(c["page_ink"], c["bbox_page_px"], c["note_strokes"])
    owner0 = c["real_path"]["before"][1]
    if how == "unseen":
        return None, owner0
    if how == "one_piece":
        return SI.ONE_PIECE_REASON, None
    if SI.words_full_stop(det["ink"], c["words"]) is not None:
        return SI.FULL_STOP_REASON, None
    if SI.dynamic_read(det["ink"], c["dynamics"]) is not None:
        return SI.DYNAMIC_REASON, None
    cands = SI.nearest_head(det["ink"], c["heads"] if heads is None else heads, _space_page(c))
    g0 = next((x[0] for x in cands if x[1] == owner0), None)
    if not cands or cands[0][1] == owner0 or (g0 is not None and cands[0][0] >= g0):
        return None, owner0
    return None, cands[0][1]


def test_switch_is_a_deny_list(monkeypatch):
    monkeypatch.delenv(SI.ENV, raising=False)
    assert SI.enabled()                                         # LANDED ON 2026-12-23: unset is ON
    for v in ("0", "no", "off", "false", " OFF ", "False"):
        monkeypatch.setenv(SI.ENV, v)
        assert not SI.enabled()
    for v in ("1", "true", "yes", "on", "ON", ""):
        monkeypatch.setenv(SI.ENV, v)
        assert SI.enabled()


@pytest.mark.parametrize("name", sorted(CASES))
def test_each_real_case_says_what_the_real_path_said(name):
    c = CASES[name]
    reason, owner = _decide(c)
    after = c["real_path"]["after"]
    if after[0] is None:
        assert reason == _DRY_RUN_NAMES.get(after[1], after[1])
    else:
        assert reason is None and owner == after[2]


# ---- rule A: is it a dot at all ------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name", ["sf_knob_runs_on", "sf_knob_runs_on_2"])
def test_the_knob_of_an_sf_is_refused_because_its_ink_runs_on(name):
    """Litolff p1, two sf under the staff: the detector's dot box sits on the f's top knob; the knob's ink runs on into the f."""
    c = CASES[name]
    how, det = SI.dot_on_its_own(c["page_ink"], c["bbox_page_px"], c["note_strokes"])
    assert how == "one_piece" and det["why"] == "its ink runs on past the dot" and det["past"]
    # without the run-on test (the stroke that runs on past the box not looked at), the knob would stand alone and stay a staccato
    past = {p[0] for p in det["past"]}
    how, _ = SI.dot_on_its_own([e for e in c["page_ink"] if int(e[0]) not in past], c["bbox_page_px"], c["note_strokes"])
    assert how == "alone"


def test_the_knob_of_a_read_ff_is_refused_and_only_because_the_dynamic_was_read():
    """Litolff p1, the lower knob of an ff: its ink is a separate blob, so it stands alone by ink; the letters reader READ "ff" over it."""
    c = CASES["ff_knob_in_read_dynamic"]
    how, det = SI.dot_on_its_own(c["page_ink"], c["bbox_page_px"], c["note_strokes"])
    assert how == "alone" and SI.dynamic_read(det["ink"], c["dynamics"])["text"] == "ff"
    unread = [dict(d, text=None) for d in c["dynamics"]]
    assert SI.dynamic_read(det["ink"], unread) is None            # without the reading it is not refused


def test_the_full_stop_of_cresc_is_refused_and_only_because_the_word_ends_in_one():
    """Litolff p3, Bassoon bar 84 "p cresc.": the dry run's first draft gave the full stop to the note above (an invented staccato)."""
    c = CASES["cresc_full_stop"]
    how, det = SI.dot_on_its_own(c["page_ink"], c["bbox_page_px"], c["note_strokes"])
    assert how == "alone"
    stop = SI.words_full_stop(det["ink"], c["words"])
    assert stop is not None and stop["text"].rstrip().endswith(".")
    bare = [dict(w, text=str(w["text"]).rstrip(". ")) for w in c["words"]]
    assert SI.words_full_stop(det["ink"], bare) is None


@pytest.mark.parametrize("name", ["touches_another_stroke_kept", "touches_another_stroke_kept_brahms"])
def test_a_staccato_touching_another_stroke_at_a_point_is_kept(name):
    """Sean 2026-10-09: "a dot can not fully or mostly overlap a flag but it can touch it". The page stroke map records the dot's stroke touching
    another stroke (`stroke_touches`); that stroke is not under the dot's box as its own ink, so the dot stands alone and keeps its note. A rule that
    refused a dot for touching another mark would refuse it (the touch is real). On both truth pages no real staccato touches a slur or beam in its
    pixels (the lane's scan); these two touches are the stroke map's, against what is left of a staff line beside the dot."""
    c = CASES[name]
    how, det = SI.dot_on_its_own(c["page_ink"], c["bbox_page_px"], c["note_strokes"])
    assert how == "alone"
    touched = {t[0] for _, ts in c["stroke_touches"] for t in (ts or ())}
    assert touched                                              # it does touch another stroke
    assert not touched & {o[0] for o in det["own"]}              # and that stroke is not read as the dot's own ink
    assert _decide(c) == (None, c["real_path"]["before"][1])


@pytest.mark.parametrize("name", ["touches_a_staff_line_kept", "touches_a_staff_line_kept_brahms"])
def test_a_staccato_touching_a_staff_line_is_kept(name):
    """Sean 2026-11-26: a staccato can be printed touching a staff line (*"IT is actually a Stacatto mark"*); touching a line is never a test. The
    pixels show a staff line's long run against the dot's ink; the rule reads the dot alone and keeps its note."""
    c = CASES[name]
    px = _crop(name)
    ox, oy = c["crop_origin"]
    how, det = SI.dot_on_its_own(c["page_ink"], c["bbox_page_px"], c["note_strokes"])
    assert how == "alone"
    x0, y0, x1, y1 = (int(round(v)) for v in det["ink"])
    sp = _space_page(c)
    rows = px[y0 - oy - 2:y1 - oy + 3]
    runs = [max((len(r) for r in "".join("1" if v else "0" for v in row).split("0")), default=0) for row in rows]
    assert max(runs) > 4 * sp
    assert _decide(c) == (None, c["real_path"]["before"][1])


def test_never_a_word_by_its_letters_or_its_rectangle():
    """NEVER: Brahms p4 Oboe 76 -- the word reader filed "a 2" naming the staccato under it among its letters, and the dot lies in the word's
    rectangle; Brahms p1 Violin 9 -- a dynamic area the reader could not read (no text) holds the dot. Both are real staccatos and are kept.
    The first dry run refused them on the register's word claim and lost both."""
    a2 = CASES["under_a_2_letters_kept"]
    how, det = SI.dot_on_its_own(a2["page_ink"], a2["bbox_page_px"], a2["note_strokes"])
    ink = det["ink"]
    w = next(w for w in a2["words"] if w["text"] == "a 2")
    wb = w["word_box"] or w["rect"]
    assert wb[0] <= ink[0] and ink[2] <= wb[2] and wb[1] <= ink[1] and ink[3] <= wb[3]       # a rectangle rule would take it
    assert _decide(a2) == (None, a2["real_path"]["after"][2])
    un = CASES["in_an_unread_dynamic_area_kept"]
    how, det = SI.dot_on_its_own(un["page_ink"], un["bbox_page_px"], un["note_strokes"])
    assert SI.dynamic_read(det["ink"], un["dynamics"]) is None
    assert SI.dynamic_read(det["ink"], [dict(d, text="f") for d in un["dynamics"]]) is not None   # read, it would be taken: the reading guards it


# ---- rule B: which note ---------------------------------------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name,home_gap_min", [("between_staves_oboe_103", 2.0), ("between_staves_cello_71", 2.0),
                                                ("between_staves_cello_71_b", 2.0)])
def test_a_dot_between_two_staves_goes_to_the_nearer_head(name, home_gap_min):
    """Litolff p3 Oboe 103, Brahms p4 Cello 71 (the viola strip's copies of the cello's dots): today's reader gave each to a home head several
    spaces off; a head of the other staff stands under a space away. Without the other staff's heads, the owner stays the far home head."""
    c = CASES[name]
    reason, owner = _decide(c)
    assert reason is None and owner != c["real_path"]["before"][1]
    assert owner.split("/")[3] != c["subject"].split("/")[3]
    cands = SI.nearest_head(SI.dot_on_its_own(c["page_ink"], c["bbox_page_px"], c["note_strokes"])[1]["ink"], c["heads"], _space_page(c))
    g0 = next((x[0] for x in cands if x[1] == c["real_path"]["before"][1]), None)
    assert cands[0][0] < 1.0 and (g0 is None or g0 > home_gap_min)       # None: today's home head is not even in the dot's column
    home_only = [h for h in c["heads"] if h[3] == 0]
    assert _decide(c, heads=home_only) == (None, c["real_path"]["before"][1])


def test_a_staccato_whose_note_is_on_its_own_staff_is_unchanged():
    c = CASES["own_staff_unchanged"]
    assert _decide(c) == (None, c["real_path"]["before"][1])


def test_the_other_strips_copy_of_one_dot_goes_to_the_same_note():
    """Brahms p1: one printed dot boxed in two strips. Both copies go to the head nearest the ink -- rule C writes it once."""
    a, b = CASES["own_staff_unchanged"], CASES["twin_of_own_staff_unchanged"]
    assert _decide(a)[1] == _decide(b)[1] == a["real_path"]["before"][1]
    assert b["real_path"]["before"][1] != a["real_path"]["before"][1]          # today the copy went to its own strip's head


# ---- the wiring: only a decided staccato is asked; augmentation untouched; rule C --------------------------------------------------------------

def test_an_augmentation_dot_and_an_abstention_are_never_asked():
    from tools.omr.staged.adjudicate import Ruling
    from tools.omr.staged.adjudicators import rhythm as R
    for r in (Ruling(value="augmentation", reason="right_of_and_level_with_a_head", used=[], detail={"head": "glyph/0/0/0/0/1"}),
              Ruling(value=None, reason="dot_role_ambiguous", used=[], detail={})):
        assert R._staccato_on_its_own(None, r) is r          # returns before it reads anything


def test_the_new_reasons_are_declared():
    from tools.omr.staged import adjudicate as A
    from tools.omr.staged import adjudicators  # noqa: F401
    from tools.omr.staged.record import Q
    assert set(SI.REASONS) <= set(A.REGISTRY[Q.DOT_ROLE].reasons)


def _place(monkeypatch, on):
    from types import SimpleNamespace
    from tools.omr.staged import export as E
    if on:
        monkeypatch.setenv(SI.ENV, "1")
    else:
        monkeypatch.setenv(SI.ENV, "0")
    a, b = CASES["own_staff_unchanged"], CASES["twin_of_own_staff_unchanged"]
    head = a["real_path"]["before"][1]
    obs = [{"id": "obs:1", "subject": a["subject"], "quantity": "aug_dot", "value": [0, 0], "detail": {}},
           {"id": "obs:2", "subject": b["subject"], "quantity": "aug_dot", "value": [0, 0], "detail": {}}]
    verdicts = [dict(id="vrd:%d" % n, quantity="dot_role", subject=s, outcome="decided", value="staccato", reason="centred_and_offset_from_a_head",
                     detail={"owner": head, "articulation": "staccato"}, used=[o]) for n, (s, o) in enumerate(((a["subject"], "obs:1"), (b["subject"], "obs:2")))]
    rec = E.Record({"record": {"observations": obs, "verdicts": verdicts, "abstentions": []}})
    det = dict(category="notehead", glyph=head)
    rep = E._place_dot_role_marks(rec, {"s": SimpleNamespace(cells={"c": SimpleNamespace(detections=[det])})})
    return rep, det


def test_rule_c_one_printed_dot_is_written_once(monkeypatch):
    rep, det = _place(monkeypatch, on=True)
    assert det["dot_role_articulations"] == ["staccato"]
    assert rep["written_staccato"] == 1 and rep["dropped"] == {"one_printed_dot_written_once": 1}
    rep, det = _place(monkeypatch, on=False)                    # switch 0: today's file, the note carries both copies
    assert det["dot_role_articulations"] == ["staccato", "staccato"] and rep["written_staccato"] == 2
