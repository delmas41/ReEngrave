"""ROADMAP 2.676 -- the case book, version 1 (`tools/omr/staged/case_book.py`). CLAUDE.md rule 2.7: a control counts only after it has been
seen to FAIL, and it is built from REAL judged cases -- the rows here are cut from the 2026-12-25 saved gathers (`fresh-1225`, tree 9cf6723b0):

  * `fixtures/case_book_2676_litolff_p1.json.gz`: full-size Litolff (imslp575951) page 1, the union of two cases' slices --
      Clarinets bar 18 (page 1, system 0, staff 2, cell 1): the sharp lost on the page to the barline's claim. ALONE the bar "reads" it
      (the admission control must FAIL on the bar alone) and with its proper slice it reproduces the page (it must PASS).
      Oboes bar 47 (page 1, system 1, staff 1, cell 13), his G5, a right hollow head: moving the field the decider reads (the half-note
      reader's own row) must change the written pitch and the comparison must catch it; moving a field nothing reads must come out as
      "no effect", never as a pass.
  * `fixtures/case_book_2676_brahms_p1.json.gz`: Brahms (imslp317803) page 1, Oboe bar 8 (system 0, staff 1, cell 0): without the page's
      other headers it writes D as D-flat -- admission must refuse that short slice and admit the proper one.

Each fixture keeps the whole-read expectation it was cut with (`expectation_tree`). If the tree has moved what the whole read writes for one
of these bars, the expectation is stale, not the tool wrong: re-cut it with
`python3 -m tools.omr.staged.case_book build` then `... fixture --case ID --out FILE` (the failure message says so).
"""
from __future__ import annotations

import gzip
import json
import pathlib

import pytest

from tools.omr.staged import case_book as CB

FIX = pathlib.Path(__file__).resolve().parent / "fixtures"
LIT = FIX / "case_book_2676_litolff_p1.json.gz"
BRA = FIX / "case_book_2676_brahms_p1.json.gz"
CLARINETS_18 = "f013.p1.s0.st2.c1"
OBOES_47 = "f013.p1.s1.st1.c13"
OBOE_8 = "br014.p1.s0.st1.c0"


def _load(p: pathlib.Path) -> dict:
    with gzip.open(p, "rt") as fh:
        return json.load(fh)


_CACHE: dict = {}


def _outcome(fx: dict, cid: str, level: str = "book", plant=None) -> dict:
    """The bar's outcome when its slice at `level` (cut from the fixture's real rows) is re-decided by the real stages."""
    k = (fx["read"], cid, level, json.dumps(plant))
    if k not in _CACHE:
        key = tuple(fx["cases"][cid]["key"])
        sl, _info = CB.slice_rows(fx["record"], key, level)
        moved = None
        if plant:
            sl, moved = CB.plant(sl, *plant)
        j, xml, _ = CB.decide(sl)
        _CACHE[k] = (CB.bar_outcome(j, xml, key), moved)
    return _CACHE[k]


def _stale(fx: dict, cid: str, d) -> str:
    return ("the proper slice of %s no longer reproduces the expectation cut on tree %s (%d differences, first: %s). If the whole read's own "
            "bar moved on this tree, re-cut the fixture (`case_book build` + `case_book fixture`)." % (cid, fx["expectation_tree"][:10], len(d), d[:3]))


@pytest.fixture(scope="module")
def lit():
    return _load(LIT)


@pytest.fixture(scope="module")
def bra():
    return _load(BRA)


# ───────────── the admission control: FAILS on a bar alone, PASSES on the proper slice ─────────────

def test_clarinets_18_alone_tells_a_false_story(lit):
    exp = lit["cases"][CLARINETS_18]
    alone, _ = _outcome(lit, CLARINETS_18, "bar")
    d = CB.compare(exp["page_decided"], alone)
    assert d, "the bar alone must NOT reproduce the page (the sharp lost to the barline's claim is 'read' alone)"
    assert any("accidental" in x for x in d), d


def test_clarinets_18_proper_slice_reproduces_the_page(lit):
    exp = lit["cases"][CLARINETS_18]
    got, _ = _outcome(lit, CLARINETS_18, "book")
    d = CB.compare(exp["page_decided"], got)
    assert not d, _stale(lit, CLARINETS_18, d)
    assert got["header"] == exp["expected_header"]


# ───────────── the planted fault: the field the decider reads changes the written pitch; a field nothing reads is "no effect" ─────────────

def _head_of(fx: dict, cid: str) -> str:
    w = fx["cases"][cid]["page_decided"]["written"]
    heads = sorted(rg for rg, v in w.items() if v[0] == "note")
    assert heads, "no written note in %s" % cid
    return heads[0]


def test_oboes_47_plant_on_the_half_note_reader_row_is_caught(lit):
    head = _head_of(lit, OBOES_47)
    base, _ = _outcome(lit, OBOES_47, "book")
    # one step UP (G5 -> A5): one step down would put the head a second from the E5 on its stem, which the reader leaves as it is
    # (`half_note_second_left_as_it_is`) -- the plant then changes nothing, rightly, and proves nothing
    moved, n = _outcome(lit, OBOES_47, "book", plant=(head, CB.HALF_NOTE_READER_ROW, -1))
    assert n == 1, "the plant must move exactly the half-note reader's row of %s" % head
    d = CB.compare(base, moved)
    assert any(x.startswith("written %s" % head) for x in d), "moving the field the decider reads must change the written note: %s" % d


def test_oboes_47_plant_on_a_field_nothing_reads_is_no_effect(lit):
    head = _head_of(lit, OBOES_47)
    base, _ = _outcome(lit, OBOES_47, "book")
    moved, n = _outcome(lit, OBOES_47, "book", plant=(head, "notehead_staff_position", 1))
    assert n == 1
    assert not [x for x in CB.compare(base, moved) if x.startswith("written")], \
        "the detector-box place of this head is read by nothing that writes it: the plant must change nothing written (NO EFFECT, not a pass)"


def test_oboes_47_proper_slice_reproduces_the_page(lit):
    exp = lit["cases"][OBOES_47]
    got, _ = _outcome(lit, OBOES_47, "book")
    d = CB.compare(exp["page_decided"], got)
    assert not d, _stale(lit, OBOES_47, d)


# ───────────── the Brahms key: a short slice writes D as D-flat; admission refuses it ─────────────

def test_brahms_oboe_8_short_slice_is_refused(bra):
    exp = bra["cases"][OBOE_8]
    short, _ = _outcome(bra, OBOE_8, "cross")
    d = CB.compare(exp["page_decided"], short)
    assert d, "without the page's other headers the bar must differ from the page"
    assert any(x.startswith("written") for x in d), d


def test_brahms_oboe_8_proper_slice_is_admitted(bra):
    exp = bra["cases"][OBOE_8]
    got, _ = _outcome(bra, OBOE_8, "book")
    d = CB.compare(exp["page_decided"], got)
    assert not d, _stale(bra, OBOE_8, d)
    assert got["header"] == exp["expected_header"]


# ───────────── an empty comparison must FAIL ─────────────

def test_empty_on_both_sides_fails():
    with pytest.raises(CB.EmptyComparison):
        CB.compare(dict(written={}, verdicts={}, header=[]), dict(written={}, verdicts={}, header=[]))
    with pytest.raises(CB.EmptyComparison):
        CB.three_numbers([dict(case="x", where="w", a=[], b=[], targets=[])])
    with pytest.raises(CB.EmptyComparison):
        CB.three_numbers([])


def test_one_side_empty_is_a_difference_not_a_failure():
    a = dict(written={"glyph/1/0/0/0/1": ["note", "G5", "half", False, "0"]}, verdicts={}, header=[])
    assert CB.compare(a, dict(written={}, verdicts={}, header=[]))


# ───────────── the three numbers ─────────────

def test_three_numbers_count_reads_changes_and_invents():
    it = lambda k, s, v, g: dict(kind=k, sub=s, verdict=v, got=g)
    rows = [dict(case="c1", where="Oboe bar 1", targets=["beat 0 C#5"],
                 a=[it("pitch", "beat 0 C#5", "wrong", "C5"), it("pitch", "beat 1 D5", "right", "D5"), it("pitch", "beat 2 E5", "unread", "")],
                 b=[it("pitch", "beat 0 C#5", "right", "C#5"), it("pitch", "beat 1 D5", "wrong", "D#5"), it("pitch", "beat 2 E5", "wrong", "F5"),
                    it("extra", "beat 3 G5", "wrong", "G5")])]
    n = CB.three_numbers(rows)
    assert (n["reads"], n["changes_right"], n["invents"]) == (1, 1, 2)
    assert n["lists"]["changes_right"] == ["c1 Oboe bar 1 beat 1 D5: right -> wrong (D#5)"]
    same = CB.three_numbers([dict(rows[0], b=rows[0]["a"])])
    assert (same["reads"], same["changes_right"], same["invents"], same["other_moved"]) == (0, 0, 0, 0)


# ───────────── the cause of the two drawers ─────────────

def test_cause_of_the_two_drawers():
    row = lambda **k: dict(dict(first_loss=True, kind="note", loss=None, stage="", reader=""), **k)
    assert CB.cause_of(row(loss="note one step off")) == "C01"
    assert CB.cause_of(row(loss="note two or more steps off")) == "C01"
    assert CB.cause_of(row(loss="note: accidental only", stage="EXPORT: decided, not written")) == "C02d"
    assert CB.cause_of(row(loss="note: accidental only", stage="ADJUDICATE: decided to another value", reader="apply_printed_accidental")) == "C02b"
    assert CB.cause_of(row(loss="note: accidental only", stage="ADJUDICATE: refused", reader="adjudicate_accidental_is_not_an_accidental")) == "C02c"
    assert CB.cause_of(row(loss="note: accidental only", stage="GATHER: never boxed", reader="detector + page_accidental_ink")) == "C02a"
    assert CB.cause_of(row(loss="rest or value")) is None
    assert CB.cause_of(row(loss="note one step off", first_loss=False)) is None
    assert CB.cause_of(row(loss="note one step off", kind="clef")) is None
    assert {CB.drawer_of(c) for c in CB.CAUSES} == set(CB.DRAWERS)


# ───────────── the slice levels and the plant are honest about what they hold ─────────────

def test_slice_levels_nest_and_close(lit):
    key = tuple(lit["cases"][CLARINETS_18]["key"])
    sizes = {}
    for lv in CB.LEVELS:
        sl, info = CB.slice_rows(lit["record"], key, lv)
        ids = {r["id"] for r in sl["observations"]} | {r["id"] for r in sl["abstentions"]}
        sizes[lv] = ids
        assert info["rows"] == len(ids)
    assert sizes["bar"] <= sizes["cross"] <= sizes["book"]
    from tools.omr.staged.review import rerun as RR
    with pytest.raises(RR.DanglingRowId):     # without the closure the rebuild cannot re-point every row a kept row names
        keep = CB.keeps(key, "bar")
        RR.rebuild_gather(CB.as_record([r for r in lit["record"]["observations"] + lit["record"]["abstentions"] if keep(r["subject"])]))


def test_a_plant_that_moves_no_row_says_so(lit):
    _rec, n = CB.plant(lit["record"], "glyph/9/9/9/9/9", CB.HALF_NOTE_READER_ROW, 1)
    assert n == 0


# ───────────── stale: a gather older than a landed GATHER reader is reported, and a fresh one is not ─────────────

def test_stale_fails_on_a_gather_older_than_a_landed_gather_reader(lit):
    """The fixture's gather commit (the 12-25 fresh gathers, 9cf6723b0) is older than landing run 10 (d3f5ec0df, which flipped
    GATHER readers ON): `stale_lines` must name it. HEAD itself has no GATHER commit after it: nothing is named."""
    import subprocess
    if subprocess.run(["git", "cat-file", "-t", lit["gather_commit"]], cwd=str(CB.ROOT), capture_output=True).returncode != 0:
        pytest.skip("the fixture's gather commit is not in this clone")
    st = CB.stale_lines(lit["gather_commit"])
    assert st, "a gather older than landed GATHER readers must be reported stale"
    assert any(l.startswith("d3f5ec0df") for l in st), st[:5]
    assert CB.stale_lines("HEAD") == []
    assert CB.stale_lines(None) and CB.stale_lines("0" * 40)[0].endswith("is not in this repository")
