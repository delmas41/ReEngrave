"""ROADMAP 2.610 (switch `OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, now default ON): a half note sits where it looks like this page's own half notes.

Every control is REAL page ink (CLAUDE.md rule 7): the full-size Litolff scan (imslp575951) and Breitkopf p1, cut by
`l2610/fixtures.py` in the lane's scratch from the saved page rasters of Probe AS; the page's own pictures were learned on the WHOLE page
(2.603's `learn_page`, as the gather learns them). Each control is also run with its guard removed and shown to fail.
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import head_place_second as HPS
from tools.omr.staged import page_own_hollow_heads as POH

FIX = pathlib.Path(__file__).parent / "fixtures" / "boxed_hollow_head_like_the_pages_own_2610.npz"
TH = 8          # the full-size Litolff page's own line thickness (px), as the second look's saved rows give it


def _case(name):
    z = np.load(FIX)
    meta = json.loads(str(z["meta"]))[name]
    shape = tuple(int(v) for v in z[name + "__shape"])
    ink = np.unpackbits(z[name + "__ink"])[: shape[0] * shape[1]].reshape(shape).astype(bool)
    pics = {k: z[name + "__T%d" % k] for k in (0, 1) if (name + "__T%d" % k) in z.files}
    taught = {"pictures": pics, "thick_cut": meta["thick_cut"]}
    return ink, taught, meta


def _facts(name, monkeypatch=None):
    ink, taught, meta = _case(name)
    heads = [(h["s"], h["box"], h["staff_y"], h["detail"]) for h in meta["heads"]]
    th = TH if meta["plate"] == "full" else max(1, int(round(meta["sp"] / 8)))
    return HPS.page_facts(ink, heads, th, meta["sp"], pages_own={"taught": taught, "sp": meta["sp"]}), meta


@pytest.fixture
def switch_on(monkeypatch):
    monkeypatch.setenv(HPS.PAGES_OWN_ENV, "1")


# -------------------------------------------------------------- Sean's Sheet A (DECISIONS 2026-12-21): "The boxes are all off."
@pytest.mark.parametrize("name,subject,his,today", [
    ("a11_horns_23_comes_right", "glyph/1/0/4/6/2", 2, 3),      # Sheet A tile 11, Horns bar 23: his D5 (step 2), written C5 (step 3)
    ("a9_horn_252_comes_right", "glyph/8/0/4/5/3", 8, 7),       # Sheet A tile 9, Horn bar 252: his E4 (step 8), written F4 (step 7)
])
def test_a_half_note_sits_where_it_looks_like_this_pages_own_half_notes(switch_on, monkeypatch, name, subject, his, today):
    facts, _meta = _facts(name)
    f = facts[subject]
    assert f["pictures"] == his and f["pictures_why"] is None
    assert HPS.chosen_by(f, f["candidates"]) == (his, "pictures")
    near = [today] + [c for c in f["candidates"] if c != today]
    assert HPS.order(near, f)[0][0] == his
    # guard removed (the switch, i.e. the pictures not asked): the box's step stays first -- the note stays wrong
    monkeypatch.setenv(HPS.PAGES_OWN_ENV, "0")
    assert HPS.chosen_by(f, f["candidates"]) == (None, None)
    assert HPS.order(near, f)[0][0] == today


# -------------------------------------------------------------- the p5 bass head the probe counted right -> wrong
def test_p5_bass_stays_read_against_its_own_lines_at_its_own_x(switch_on):
    """glyph/5/1/11/11/3, p5 bass staff: his step 5 is written today. Probe AU's pictures answered 7 -- measured against lines a whole
    space off (the saved staff lines, re-measured with a short shift); against the page's own lines at the head's own x (page-facts
    "Measure against the staff LOCALLY") the pictures name 5, so nothing moves. The black head of the other voice above it is not in
    the find."""
    facts, meta = _facts("p5_bass_stays")
    f = facts["glyph/5/1/11/11/3"]
    assert f["pictures"] == 5
    assert HPS.order([5, 3, 4], f)[0][0] == 5
    # guard removed: the staff's stored lines (here a little over half a space off the printed lines at this x) re-measured the way
    # Probe AU did (2.603's `local_lines`, a shift of at most 0.4 space) lock onto the lines a whole space away -> only two steps low fits
    ink, taught, _ = _case("p5_bass_stays")
    h = next(x for x in meta["heads"] if x["s"] == "glyph/5/1/11/11/3")
    cx = (h["box"][0] + h["box"][2]) / 2
    own_L = HPS.page_lines_at(ink, cx, h["staff_y"], meta["sp"])
    head = HPS.own_outline(ink, h["box"], [float(v) for v in own_L], TH, with_ink=True)
    probe_L = POH.local_lines(ink, h["stored_lines"], cx, meta["sp"])
    assert abs((own_L[0] - probe_L[0]) - meta["sp"]) < 0.2 * meta["sp"]
    stored = HPS.picture_finds(ink, taught, head, probe_L, [3, 4, 5, 6, 7], meta["sp"])
    assert [c for c, v in stored.items() if v[0] >= POH.ACCEPT] == [7]


# -------------------------------------------------------------- one head boxed as two stacked halves is ONE head
def test_two_stacked_half_boxes_over_one_head_one_find_answers_both(switch_on, monkeypatch):
    """p9 Oboe (glyph/9/1/1/4/4 lower half, glyph/9/1/1/4/6 upper half): the lower note of a second, on the top line (step 0), boxed
    twice; the other note of the second has its own box. One find answers both half-boxes: both name step 0, at one place."""
    facts, meta = _facts("p9_oboe_stacked_pair")
    lo, up = facts["glyph/9/1/1/4/4"], facts["glyph/9/1/1/4/6"]
    assert lo["pictures"] == 0 and up["pictures"] == 0
    ink, taught, _ = _case("p9_oboe_stacked_pair")
    where = []
    for s in ("glyph/9/1/1/4/4", "glyph/9/1/1/4/6"):
        h = next(x for x in meta["heads"] if x["s"] == s)
        L = HPS.page_lines_at(ink, (h["box"][0] + h["box"][2]) / 2, h["staff_y"], meta["sp"])
        head = HPS.own_outline(ink, h["box"], [float(v) for v in L], TH, with_ink=True)
        where.append(HPS.picture_finds(ink, taught, head, [float(v) for v in L], [0], meta["sp"])[0][1:])
    assert abs(where[0][0] - where[1][0]) <= POH.PEAK_SP * meta["sp"] and abs(where[0][1] - where[1][1]) <= POH.PEAK_SP * meta["sp"]
    # guard removed (every other head whose ink lies in the find counts as another head, the twin too): the lower half goes silent.
    # The head's own thickness is read first in `pictures_witness`; every later reading (the other heads') is made to read filled.
    real, calls = POH.thickest_ink, {"n": 0}
    real_witness = HPS.pictures_witness

    def witness(*a, **k):
        calls["n"] = 0
        return real_witness(*a, **k)

    def thick(ink_, x, y, sp):
        calls["n"] += 1
        return real(ink_, x, y, sp) if calls["n"] == 1 else 99.0
    monkeypatch.setattr(HPS, "pictures_witness", witness)
    monkeypatch.setattr(POH, "thickest_ink", thick)
    facts2, _ = _facts("p9_oboe_stacked_pair")
    assert facts2["glyph/9/1/1/4/4"]["pictures"] is None
    assert facts2["glyph/9/1/1/4/4"]["pictures_why"] == HPS.WHY_PICTURES_OTHER_HEAD


# -------------------------------------------------------------- where the pictures fit at two of its candidates it stays as today
def test_a7_clarinet_294_the_pictures_fit_at_two_candidates_it_stays(switch_on):
    """Sheet A tile 7, Clarinet bar 294 (glyph/9/1/2/6/7): his step 6, written 7, candidates 6-7-8, a column of heads. The pictures fit
    at 6 and at 8: it stays as today, blue with its candidates."""
    facts, meta = _facts("a7_clarinet_294_several_stays")
    f = facts["glyph/9/1/2/6/7"]
    assert f["pictures"] is None and f["pictures_why"] == HPS.WHY_PICTURES_SEVERAL and f["pictures_fit"] == [6, 8]
    assert HPS.order([7, 6, 8], f) == ([7, 6, 8], None)
    # guard removed (take the best-looking candidate): it would write 8 -- two steps from his 6
    best = max(f["pictures_likeness"].items(), key=lambda kv: kv[1])[0]
    assert int(best) == 8


# -------------------------------------------------------------- Breitkopf: a half note read right stays
def test_breitkopf_p1_half_note_stays(switch_on):
    facts, meta = _facts("breitkopf_p1_half_note_stays")
    s, his = meta["subject"], meta["his"]
    f = facts[s]
    assert f["pictures"] in (his, None)
    assert HPS.order([his, his - 1, his + 1], f)[0][0] == his
    # the control can fail: the same head against lines shifted half a space (a staff read a step off) is placed elsewhere
    ink, taught, _ = _case("breitkopf_p1_half_note_stays")
    h = next(x for x in meta["heads"] if x["s"] == s)
    L = [float(v) for v in HPS.page_lines_at(ink, (h["box"][0] + h["box"][2]) / 2, h["staff_y"], meta["sp"])]
    head = HPS.own_outline(ink, h["box"], L, max(1, int(round(meta["sp"] / 8))), with_ink=True)
    shifted = [y + meta["sp"] / 2 for y in L]
    got = HPS.pictures_witness(ink, taught, head, shifted, [his - 1, his, his + 1], [], meta["sp"])
    assert got["pictures"] != his


# -------------------------------------------------------------- the nevers, as the ADJUDICATE side reads them
def test_never_a_step_that_is_not_one_of_its_candidates(switch_on):
    assert HPS.chosen_by({"pictures": 6}, [4, 5]) == (None, None)


def test_never_beyond_the_staff(switch_on):
    assert HPS.chosen_by({"pictures": 10}, [9, 10]) == (None, None)
    assert HPS.chosen_by({"pictures": -2}, [-2, -1]) == (None, None)


def test_the_two_witnesses_still_choose_first(switch_on):
    assert HPS.chosen_by({"line_entry": 4, "page_heads": 4, "pictures": 5}, [4, 5]) == (4, "two_witnesses")


def test_switch_off_files_nothing_and_chooses_nothing(monkeypatch):
    monkeypatch.setenv(HPS.PAGES_OWN_ENV, "0")
    assert not HPS.pages_own_enabled()
    assert HPS.chosen_by({"pictures": 5}, [4, 5]) == (None, None)
    ink, taught, meta = _case("a11_horns_23_comes_right")
    heads = [(h["s"], h["box"], h["staff_y"], h["detail"]) for h in meta["heads"]]
    off = HPS.page_facts(ink, heads, TH, meta["sp"])
    assert all(set(v) <= {"candidates", "line_entry", "page_heads", "silent"} for v in off.values())


def test_switch_default_is_on_and_deny_list(monkeypatch):
    """landed 2026-12-22: unset = ON; 0/false/no/off and the empty string turn it off."""
    monkeypatch.delenv(HPS.PAGES_OWN_ENV, raising=False)
    assert HPS.pages_own_enabled()
    for v in ("0", "", "false", "no", "off", " OFF "):
        monkeypatch.setenv(HPS.PAGES_OWN_ENV, v)
        assert not HPS.pages_own_enabled(), v
    for v in ("1", "true", "yes", "on"):
        monkeypatch.setenv(HPS.PAGES_OWN_ENV, v)
        assert HPS.pages_own_enabled(), v
