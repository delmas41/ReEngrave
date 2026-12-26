"""ROADMAP 2.665 -- a dynamic is read once, whole, from the page (STAGED; switch OMR_DYNAMIC_READ_ONCE_FROM_THE_PAGE, built OFF).

Every reading control is cut from a REAL page (`data_dynamic_page_read_2_665.npz`, built by the lane's scratch `build_fixture.py` from the
2.661 study's saved rows and the page rasters): the grey crop round a real place, every crop's letter boxes on it (where to look), the
staff lines, the read words and the page's own clear-letter heights. Each case is a bar of Sean's truth (Litolff carried, Brahms his own).
Each never is run where it must fail: with the never removed, the control's answer changes."""
from __future__ import annotations

import json
import os
from types import SimpleNamespace

import numpy as np
import pytest

from tools.omr.staged import dynamic_letters_ink as DLI
from tools.omr.staged import dynamic_page_read as DPR

DATA = os.path.join(os.path.dirname(__file__), "data_dynamic_page_read_2_665.npz")


@pytest.fixture(scope="module")
def cases():
    z = np.load(DATA)
    meta = {m["name"]: m for m in json.loads(str(z["meta"]))}
    return {k: (z[k], meta[k]) for k in meta}


def _read(case, refs=None):
    gray, m = case
    return DPR.read_place(gray < DLI.INK_BELOW, m["place"], m["lines"], m["th"], refs or m["refs"], m["words"])


def _kinds(out):
    return [(r["kind"], r.get("spelling")) for r in out]


def test_switch_truth_table(monkeypatch):
    """Landed ON 2026-12-26 (landing run 10), deny-list: unset, empty, 1, true, yes, on are ON; 0, off, false, no are OFF."""
    monkeypatch.delenv(DPR.SWITCH, raising=False)
    assert DPR.enabled() is True
    for v in ("", "1", "true", "yes", "on", " ON ", "2"):
        monkeypatch.setenv(DPR.SWITCH, v)
        assert DPR.enabled() is True, v
    for v in ("0", "off", "false", "no", " OFF "):
        monkeypatch.setenv(DPR.SWITCH, v)
        assert DPR.enabled() is False, v


def test_pp_boxed_fp_is_read_pp_by_the_pages_own_letters(cases, monkeypatch):
    """Litolff p7 Violin bar 222, his pp: the left p was boxed as f AND p, and today's fixed bands left the bar open. The strokes reach as
    far as this page's own clear p, not its f: pp. The boxes alone say f and p."""
    out = _read(cases["pp_boxed_fp"])
    assert _kinds(out) == [("dynamic", "pp")]
    assert out[0]["boxes_say"] != "pp"            # so the bar is written GUESSED (blue), both candidates carried
    # never f-or-p by height on a page whose own f is not clearly taller than its own p
    m = cases["pp_boxed_fp"][1]
    same = {"f": dict(m["refs"]["p"]), "p": dict(m["refs"]["p"])}
    assert _kinds(_read(cases["pp_boxed_fp"], refs=same)) == [("silent", None)]
    # the cut between f and p is the page's own: moved to "every long stroke is an f", the same ink reads ff
    monkeypatch.setattr(DPR, "FP_CUT", -5.0)
    assert _kinds(_read(cases["pp_boxed_fp"])) == [("dynamic", "ff")]


def test_sf_whose_s_sits_at_the_fs_foot(cases, monkeypatch):
    """Litolff p1 Viola bar 43, his sf: the s tucked at the f's foot, boxed only by the crop of the staff below (today dropped as the
    same ink as the f). Read once from the page: sf."""
    assert _kinds(_read(cases["sf_s_at_the_foot"])) == [("dynamic", "sf")]


def test_the_d_of_dim_is_a_word_not_an_f(cases, monkeypatch):
    """Brahms p1 Flute bar 19: the d of `dim.` boxed as an f; he has no dynamic. Its ink is not the size of this page's f: no dynamic.
    Never a letter not its size spelled -- with the size check removed the same ink is written as a dynamic (ff: the d's two boxes)."""
    assert _kinds(_read(cases["dim_d_boxed_f"])) == [("word", None)]
    monkeypatch.setattr(DPR, "F_LO", 0.0)
    monkeypatch.setattr(DPR, "F_HI", 99.0)
    assert any(k == "dynamic" for k, _s in _kinds(_read(cases["dim_d_boxed_f"])))


def test_ff_a_note_runs_into_is_silent(cases, monkeypatch):
    """Litolff p8 Violin bar 268, his ff under the staff: a note on a ledger line runs into its top and the crop above saw only the cut
    tops. Taking the note's ink out leaves a letter that is not its size: SILENT (the bar then stands as today). Never a letter cut by
    another mark spelled -- with the size checks removed the reader would answer."""
    out = _read(cases["ff_cut_by_a_note"])
    assert [r["kind"] for r in out] == ["silent"]
    monkeypatch.setattr(DPR, "F_LO", 0.0)
    monkeypatch.setattr(DPR, "F_HI", 99.0)
    monkeypatch.setattr(DPR, "CUT_MIN", 99.0)
    assert any(r["kind"] == "dynamic" for r in _read(cases["ff_cut_by_a_note"]))


def test_right_mf_and_fz_stay(cases):
    """Brahms p4 Flute bar 75 (his mf, right today) and Trumpet bar 69 (his fz, the Timpani's tr touching it): mf and fz."""
    assert _kinds(_read(cases["mf_right"])) == [("dynamic", "mf")]
    assert _kinds(_read(cases["fz_tr_touching"])) == [("dynamic", "fz")]


def test_a_dynamics_own_ink_stops_at_its_last_letter(cases):
    """Pocket Litolff p8 Bassoon bar 240: his ff under the staff, a beam's end on its line just right of it. The read's box -- what GATHER
    claims -- runs from the first read letter to the last. NEVER the beam beside it: the claim once took that beam and six eighths were
    written as quarters (2.665 judged replay, bar truth right->wrong 6). The beam's ink is really there, inside the old box (the control can fail)."""
    gray, m = cases["ff_beside_a_beam"]
    out = _read(cases["ff_beside_a_beam"])
    assert _kinds(out) == [("dynamic", "ff")]
    sp = max(x["sp"] for x in m["place"])
    beam_x0 = 1638 - m["origin"][0]                     # the beam's end, page px 1638..1661 x 2472..2480 (the claim piece it took)
    assert out[0]["bbox"][2] < beam_x0 - 0.5 * sp
    beam = gray[2472 - m["origin"][1]:2481 - m["origin"][1], beam_x0:1661 - m["origin"][0]] < DLI.INK_BELOW
    assert beam.mean() > 0.5                            # the beam's ink is there to be taken


def test_staff_below_is_the_last_staff_whose_top_line_is_above():
    """Sean 2026-10-09 'It sits below the staff it belongs to': between staves 0 and 1 -> 0; inside staff 1 -> 1; above the first -> 0."""
    st = {(0, 0): [100, 110, 120, 130, 140], (0, 1): [200, 210, 220, 230, 240]}
    assert DPR.staff_below([0, 160, 10, 180], st) == (0, 0)
    assert DPR.staff_below([0, 205, 10, 225], st) == (0, 1)
    assert DPR.staff_below([0, 70, 10, 90], st) == (0, 0)
    assert DPR.staff_below([0, 2000, 10, 2010], st) is None


def _row(kind, letters, owner=None, value=None, rid="r", silent=False):
    d = {"kind": kind, "letters": letters, "bbox_page_px": [10.0, 0, 20, 5]}
    if owner:
        d["owner"] = owner
    return SimpleNamespace(id=rid, value=value, detail=d, reason="no_reading" if silent else None)


def _letter(key):
    from tools.omr.staged.record import Subject
    return SimpleNamespace(subject=Subject.from_key(key))


A, B = "glyph/1/0/2/5/1", "glyph/1/0/3/5/2"
BAR2, BAR3 = "cell/1/0/2/5", "cell/1/0/3/5"


def test_bar_reading_speaks_only_where_every_letter_was_read():
    """Connect, never guess: a silent read holding a letter of this bar, or a letter of this bar no read holds, leaves the bar to the
    per-bar rules (None). Every letter read: the bar's dynamics are those owned by it; another bar's dynamic leaves it empty."""
    letters = [_letter(A), _letter(B)]
    dyn = _row("dynamic", [A, B], owner=BAR2, value="pp", rid="d")
    assert DPR.bar_reading([], letters, BAR2) is None                    # the reader did not run: today's answer
    got = DPR.bar_reading([dyn], letters, BAR2)
    assert [w["text"] for w in got] == ["pp"]
    assert DPR.bar_reading([dyn], letters, BAR3) == []                     # the staff below's crop copy: not its dynamic
    sil = _row("silent", [A, B], owner=BAR2, silent=True)
    assert DPR.bar_reading([sil], letters, BAR2) is None and DPR.bar_reading([sil], letters, BAR3) is None
    part = _row("dynamic", [A], owner=BAR2, value="p")
    assert DPR.bar_reading([part], letters, BAR3) is None                  # B was read by nobody
    word = _row("word", [A, B], value="")
    assert DPR.bar_reading([word], letters, BAR2) == []                    # letters of a word: no dynamic


def test_a_read_dynamic_holds_only_the_letter_boxes_on_its_own_ink():
    """r2, Litolff p7 Violin/Viola bar 218 and pocket Litolff p8 Viola bar 218 (`sempre piu p`, his p in bar 220, none in 218): the p's mark
    holds the boxes whose centre stands on the p's read ink, NEVER every box of its place -- the boxes on `sempre piu` stretched the p's
    mark over the word, its note was lost (`equally_plausible`) and 2.645 could not find the word's p, so a second p was written in 218."""
    from tools.omr.staged.record import Subject
    W1, W2, P = "glyph/7/0/5/12/1", "glyph/7/0/5/13/2", "glyph/7/0/5/14/3"
    lr = [SimpleNamespace(subject=Subject.from_key(k), detail={"bbox_page_px": b})
          for k, b in ((W1, [3047, 2168, 3102, 2197]), (W2, [3244, 2167, 3284, 2197]), (P, [3438, 2162, 3507, 2224]))]
    rd = SimpleNamespace(id="d", value="p", reason=None,
                         detail={"kind": "dynamic", "letters": [W1, W2, P], "owner": "cell/7/0/5/14", "bbox_page_px": [3436.0, 2160, 3508, 2226]})
    words = [SimpleNamespace(id="w", value="", reason=None, detail={"kind": "word", "letters": [], "bbox_page_px": [3000.0, 2150, 3400, 2230]})]
    got = DPR.bar_reading([rd] + words, lr, "cell/7/0/5/14")
    assert [w["text"] for w in got] == ["p"] and got[0]["letters"] == [P]


def test_ruling_from_the_page_read_is_blue_where_the_boxes_spelled_otherwise():
    """r2: the second witness is the bar's own per-bar box ruling. A spelling the ink read and the boxes' ruling did not write is GUESSED
    (2.644's `ink_guess` shape, blue, both candidates); one the boxes' ruling also writes, without an ink guess of its own, is READ.
    NEVER plain on the ink alone: with no box ruling, or one that itself guessed from ink, the page read's word stays blue."""
    from tools.omr.staged.adjudicate import Ruling
    from tools.omr.staged.adjudicators.text import _ruling_from_the_page_read
    rows = [SimpleNamespace(id="obs:1", subject=_letter(A).subject), SimpleNamespace(id="obs:2", subject=_letter(B).subject)]
    got = [dict(text="pp", bbox=[5.0, 0, 9, 9], boxes_say="fp", row="obs:9", letters=[A, B]),
           dict(text="f", bbox=[50.0, 0, 59, 9], boxes_say="f", row="obs:8", letters=[])]
    boxes = Ruling(value=["fp", "f"], reason="assembled", detail={"words": [{"text": "fp"}, {"text": "f"}]})
    r = _ruling_from_the_page_read(got, rows, boxes)
    assert r.value == ["pp", "f"]
    w = r.detail["words"]
    assert w[0]["ink_guess"]["candidates"][1]["value"] == "fp f" and w[0]["letters"] == ["obs:1", "obs:2"]
    assert "ink_guess" not in w[1]
    # the nevers: no box ruling -> both blue; a box ruling that guessed its f from ink -> the f stays blue
    assert all("ink_guess" in x for x in _ruling_from_the_page_read(got, rows).detail["words"])
    guessed = Ruling(value=["f"], reason="assembled", detail={"words": [{"text": "f", "ink_guess": {"rule": "2.644"}}]})
    assert all("ink_guess" in x for x in _ruling_from_the_page_read(got, rows, guessed).detail["words"])


def test_a_dynamic_inside_a_longer_read_word_is_held_for_sean():
    """r2: `sempre piu p` (Litolff p7 Violin bar 220, his p) -- a page-read dynamic standing inside a read word of two or more tokens, one
    of them itself, is held (today's answer stands) until Sean rules on Q3. NEVER a one-token word, never a word that does not hold it."""
    from tools.omr.staged.adjudicators.text import _a_word_holds_it

    class Ev:
        def __init__(self, words):
            self.words = words

        def rows(self, q, scope=None, subject=None):
            return self.words
    got = [dict(text="p", bbox=[3436.0, 2160, 3508, 2226])]
    w = lambda text, b: SimpleNamespace(value=text, detail={"bbox_page_px": b})
    assert _a_word_holds_it(got, Ev([w("sempre più p", [3030, 2140, 3510, 2230])]), None) is True
    assert _a_word_holds_it(got, Ev([w("p", [3430, 2150, 3510, 2230])]), None) is False            # the dynamic itself, read as text
    assert _a_word_holds_it(got, Ev([w("sempre più", [3030, 2140, 3420, 2230])]), None) is False   # the word stops before it
    assert _a_word_holds_it(got, Ev([w("dolce espress.", [3030, 2140, 3510, 2230])]), None) is False  # no token is the dynamic
