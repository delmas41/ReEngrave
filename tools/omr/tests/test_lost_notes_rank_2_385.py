"""ROADMAP 2.385 -- the lost-notes census counts a NOTE only on evidence that it is one.

The control is built from REAL judged marks (CLAUDE.md rule 7): the boxes and Sean's words of two tiles of `out/print/ledger-sheets` (Litolff, 2026-11-29),
never a drawing of what we think the case is. Each assertion fails if the counter goes back to "a detector head box with no twin is a note".
"""
import json
import pathlib

import pytest

from tools.omr.staged import lost_notes_rank as L

PRINT = pathlib.Path(__file__).resolve().parents[3] / "out" / "print"


def _tile(sheet: str, plate: str, want_words) -> dict:
    """The first tile of a ledger sheet whose answer Sean worded `want_words`: its words, page and the reader's own head box."""
    ans = json.loads((PRINT / "ledger-sheets" / ("answers_%s_%s.json" % (sheet, plate))).read_text())["answers"]
    man = json.loads((PRINT / "ledger-sheets" / ("%s_%s_24.manifest.json" % (sheet, plate))).read_text())["tiles"]
    for t in man:
        if want_words(ans[str(t["tile"])]):
            return {"words": ans[str(t["tile"])], "page": t["place"]["page"], "box": t["box_page_px"], "tile": t["tile"]}
    raise AssertionError("no such tile on the sheet")


def _plate(heads_and_causes):
    """A record's census as `extract` keeps it: `heads` and the census's `lost` clusters by cause."""
    heads, lost = {}, {}
    for i, (page, box, fate, cause) in enumerate(heads_and_causes):
        k = "glyph/%d/0/0/0/%d" % (page, i)
        heads[k] = {"page": page, "box": list(box), "fate": fate}
        lost.setdefault(cause, []).append([k])
    return {"record": "synthetic container for real boxes", "census": {"candidate_lost": len(heads)}, "heads": heads, "lost": lost}


@pytest.fixture(scope="module")
def real():
    not_a_note = _tile("too_narrow", "litolff", lambda w: w == "part of a C clef")
    a_note = _tile("chord_value_undecided", "litolff", lambda w: w == "half note")
    marks, _apart = L.sheet_marks(PRINT, "litolff")
    return not_a_note, a_note, marks


def test_sean_words_read_as_he_said_them(real):
    not_a_note, a_note, _ = real
    assert L.classify_words(not_a_note["words"]) == "not_note"
    assert L.classify_words(a_note["words"]) == "note"
    # a doubt is never an answer
    assert L.classify_words("a stem") == "unclear"
    assert L.classify_words("16th grace note") == "grace"
    assert L.classify_words("whole note rest") == "not_note"       # a rest is not a note
    assert L.classify_words("part of a half note, but the box is too small") == "note"


def test_a_judged_not_note_in_too_narrow_does_not_count(real):
    not_a_note, a_note, marks = real
    ext = _plate([(not_a_note["page"], not_a_note["box"], "not_a_notehead:too_narrow", "too_narrow")])
    r = L.rank(ext, marks, [])["reasons"]["too_narrow"]
    assert r["candidates"] == 1                    # the OLD counter's number
    assert r["evidenced_notes"] == 0               # never a lost NOTE: Sean named a clef
    assert r["evidence"] == {"not_note": 1}
    assert r["kind_unknown"] == 0


def test_a_judged_note_in_value_undecided_counts(real):
    not_a_note, a_note, marks = real
    ext = _plate([(a_note["page"], a_note["box"], "chord_value_undecided", "value_undecided")])
    r = L.rank(ext, marks, [])["reasons"]["value_undecided"]
    assert r["evidenced_notes"] == 1
    assert r["evidence"] == {"note": 1}
    assert r["sources"] == {"judged": 1}


def test_an_unjudged_candidate_is_kind_unknown_and_never_a_lost_note(real):
    _, _, marks = real
    ext = _plate([(1, [10, 10, 40, 40], "not_a_notehead:too_narrow", "too_narrow")])
    r = L.rank(ext, marks, [])["reasons"]["too_narrow"]
    assert r["evidenced_notes"] == 0 and r["kind_unknown"] == 1


def test_a_group_with_few_judged_marks_prints_no_rate(real):
    not_a_note, a_note, marks = real
    ext = _plate([(not_a_note["page"], not_a_note["box"], "not_a_notehead:too_narrow", "too_narrow")])
    rk = L.rank(ext, marks, [])
    r = rk["reasons"]["too_narrow"]
    assert r["judged"]["n"] < L.MIN_JUDGED
    assert r["rate"] is None and r["estimated_real"] is None
    text = "\n".join(L.format_table({"litolff": rk}))
    assert "too few judged to rate" in text and "unrated" in text


def test_a_rate_exists_only_from_ten_judged_marks():
    ok = L._tally({"note": 1, "not_note": 9})
    assert ok["rate"] == pytest.approx(0.1)
    assert L._tally({"note": 1, "not_note": 8})["rate"] is None


def test_the_old_rule_would_have_counted_it(real):
    """The control can fail: with the SAME real tile, the old counter's rule (a head box with no twin and no named refusal is a lost note) says 1."""
    not_a_note, _, _ = real
    from tools.omr.staged import counted_marks as CM
    heads = {"k": {"page": not_a_note["page"], "box": not_a_note["box"], "fate": "not_a_notehead:too_narrow"}}
    assert CM.note_census(heads, [], keep_lists=True)["notes"]["candidate_lost"] == 1
