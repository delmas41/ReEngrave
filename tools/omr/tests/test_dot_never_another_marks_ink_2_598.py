"""ROADMAP 2.598 round 2 -- ink already read as another mark is never also a note's dot (flag `OMR_DOT_NEVER_ANOTHER_MARKS_INK`, ON since 2026-12-18).
STAGED ADJUDICATE (`rhythm._attached_dots`, `_dots_boxed_as_heads`, `aug_dot_join.reconcile_unjoined_dots`).

THE RULE (one sentence, as in the code and the flags row): Ink already read as another mark -- a rest, a tie or slur, a word or letter, a notehead --
is never also a note's dot. (Built for the rest, the arc and the word; the notehead case waits for a witness the head reader's own claim cannot be: see `OTHER_MARK_OWNERS`.) Never refuse a dot because a box lies over it: the ink itself must be the other mark's.

THE ROWS ARE REAL: every GATHER row of one cell (and its staff, system, page and document) of a saved record, cut by
`benchmarks/dot-belongs-to-its-note-2598-2026-12/measure/r2_cut_fixture.py`; the test re-decides them. Each must-refuse control is a mark Sean judged:
  * Brahms p5 Cello 45 (his six dot bars, 2026-12-17: "not a dot"): the knob of an eighth rest, decided `notehead_is_an_eighth_rest`; cut from the whole
    Brahms record of 20261216-night. On main the place test stays asleep for it (head step residual 0.5); 2.593's ink place woke it -- the test wakes it
    the same way (`mark_head_compatible` answering True) so the control fails WITHOUT the rule, as it did in the ON arm.
  * Brahms p1 tile 11 of the 2.151 tiles ("part of an 8 rest"): a dot boxed as a head, refused `claimed_by:rest`; the saved 2.594 gathered page.
  * Litolff p3 bar 50 (his bar truth: a plain half; main wrote a dotted half): a dot box on the tip of a tie, whose ink the page arc claim holds.
The must-keep control: Brahms p1 Clarinet bar 10 (his bar truth: right), a real dot standing under a tie's box -- the box lies over it, its ink is its own.
"""
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged.adjudicators import aug_dot_join as J
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR

D = pathlib.Path(__file__).resolve().parent
_ROWS, _RUNS = {}, {}


def _run(name, on, wake=False):
    k = (name, on, wake)
    if k not in _RUNS:
        if name not in _ROWS:
            with gzip.open(D / ("data_dot_other_marks_ink_2_598_%s.json.gz" % name), "rt") as fh:
                _ROWS[name] = json.load(fh)
        patches = [mock.patch.dict(os.environ, {J.DOT_NEVER_ANOTHER_MARKS_INK_ENV: "1" if on else "0", "OMR_SURYA_KEEP_ALIVE": "0"})]
        if wake:
            patches.append(mock.patch.object(J, "mark_head_compatible", lambda a, b: True))
        for p in patches:
            p.start()
        try:
            log, _ = RR.rebuild_gather(_ROWS[name])
            adjudicate.run(log)
        finally:
            for p in reversed(patches):
                p.stop()
        _RUNS[k] = log
    return _RUNS[k]


def _dur(name, on, glyph, wake=False):
    return _run(name, on, wake).verdict(Q.DURATION, Subject.from_key(glyph))


def _dots(name, on, glyph, wake=False):
    v = _dur(name, on, glyph, wake)
    return None if v is None or not isinstance(v.value, dict) else v.value.get("dots")


class TestTheSwitch(unittest.TestCase):
    def test_default_on_and_deny_list(self):
        for val, want in (("", False), ("0", False), ("off", False), ("no", False), ("false", False), ("OFF", False),
                          ("1", True), ("true", True), ("YES", True), ("on", True), ("2", True)):
            with mock.patch.dict(os.environ, {J.DOT_NEVER_ANOTHER_MARKS_INK_ENV: val}):
                self.assertEqual(J.dot_never_another_marks_ink_enabled(), want, val)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(J.DOT_NEVER_ANOTHER_MARKS_INK_ENV, None)
            self.assertTrue(J.dot_never_another_marks_ink_enabled())


class TestMustRefuse(unittest.TestCase):
    """Each control FAILS with the rule off (the dot is taken) and holds with it on, with the reason word and the other mark named."""

    def _refused(self, name, glyph, dot, other, by, wake=False):
        self.assertEqual(_dots(name, False, glyph, wake), 1, "without the rule the dot is taken: the control can fail")
        self.assertEqual(_dots(name, True, glyph, wake), 0)
        r = (_dur(name, True, glyph, wake).detail or {}).get("dots_refused_another_marks_ink")
        self.assertTrue(r and r[0]["dot"] == dot and r[0]["other"] == other and r[0]["by"] == by, r)
        self.assertEqual(r[0]["reason_word"], J.DOT_OTHER_MARKS_INK_REASON)
        self.assertIsNone((_dur(name, False, glyph, wake).detail or {}).get("dots_refused_another_marks_ink"))

    def test_brahms_p5_cello_45_the_knob_of_an_eighth_rest(self):
        self._refused("cello45", "glyph/5/1/12/9/12", "glyph/5/1/12/9/1", "rest", "decided_eighth_rest", wake=True)

    def test_brahms_p1_2151_tile_11_part_of_an_eighth_rest(self):
        self._refused("tile11", "glyph/1/0/13/5/11", "glyph/1/0/13/5/8", "rest", "refusal_names_the_owner")

    def test_litolff_p3_bar_50_the_tip_of_a_tie(self):
        self._refused("bar50", "glyph/3/0/3/1/11", "glyph/3/0/3/1/8", "arc", "claim")

    def test_litolff_bar_50_is_a_plain_half_not_a_narrowing(self):
        """His bar truth: a plain half. The refused dot is no dot SEEN either (`reconcile_unjoined_dots`), so the note is not narrowed to 'plain or dotted'."""
        v = _dur("bar50", True, "glyph/3/0/3/1/11")
        self.assertEqual(v.outcome.value, "decided")
        self.assertEqual(v.value.get("dots"), 0)


class TestMustKeep(unittest.TestCase):
    def test_a_real_dot_under_a_ties_box_stays_a_dot(self):
        for g in ("glyph/1/0/2/2/10", "glyph/1/0/2/2/3"):
            self.assertEqual(_dots("keep_tie", False, g), 1)
            self.assertEqual(_dots("keep_tie", True, g), 1)
            self.assertIsNone((_dur("keep_tie", True, g).detail or {}).get("dots_refused_another_marks_ink"))


class TestMustKeepMozart(unittest.TestCase):
    """Third publisher (Baerenreiter), Mozart p4: a plain dot after a stem-up note, boxed as a dot AND read as a head by the page head reader (a `head` claim
    holds its whole blob). Our crop look, not his. The rule keeps it: the head claim is not another mark's ink (`OTHER_MARK_OWNERS`)."""

    def test_the_dot_the_head_reader_also_read_as_a_head_stays_a_dot(self):
        self.assertEqual(_dots("keep_mozart", False, "glyph/4/1/3/3/0"), 1)
        self.assertEqual(_dots("keep_mozart", True, "glyph/4/1/3/3/0"), 1)
        self.assertIsNone((_dur("keep_mozart", True, "glyph/4/1/3/3/0").detail or {}).get("dots_refused_another_marks_ink"))


class TestMustKeepUnderAMultiBarRestBox(unittest.TestCase):
    """Brahms p5 staff 13 `5/1/13/2/8` (our crop look on the print, not his): a real dot after a quarter note, under the box of a `restHBar` that spans the
    bar. The page rest claim (`page_boxes`, `ink_share`) holds the dot's blob only because it lies inside that box -- a box over it, not the rest's ink."""

    def test_a_dot_under_a_multi_bar_rests_box_stays_a_dot(self):
        self.assertEqual(_dots("keep_hbar", False, "glyph/5/1/13/2/3"), 1)
        self.assertEqual(_dots("keep_hbar", True, "glyph/5/1/13/2/3"), 1)
        self.assertIsNone((_dur("keep_hbar", True, "glyph/5/1/13/2/3").detail or {}).get("dots_refused_another_marks_ink"))

    def test_the_claim_is_there_and_is_not_obeyed_because_of_its_class(self):
        """Control that can fail: the same claim named a single-bar rest (`rest8th`) WOULD hold the blob."""
        log = _run("keep_hbar", True)
        from tools.omr.staged.record import Scope
        sub = Subject.from_key("glyph/5/1/13/2/8")
        box = log.rows(Q.GLYPH_BOX, sub)[-1]
        pi = next((g.detail or {}).get("page_ink") for g in log.rows(Q.GLYPH_STROKES, sub))
        claims = [r for r in log.rows(Q.CLAIMED_AREA, sub, scope=Scope.SELF_AND_ANCESTORS) if (r.detail or {}).get("owner") == "rest"]
        self.assertTrue(claims and any((c.detail or {}).get("cls") == "restHBar" for c in claims))
        self.assertIsNone(J.dot_is_another_marks_ink_by_ink(box.detail["bbox_page_px"], pi, claims))
        eighth = [{"id": c.id, "detail": {**c.detail, "cls": "rest8th"}} for c in claims]
        self.assertEqual(J.dot_is_another_marks_ink_by_ink(box.detail["bbox_page_px"], pi, eighth)["other"], "rest")


class TestMustKeepWhereAWordTookItForALetter(unittest.TestCase):
    """Brahms p0 staff 9 `0/0/9/0/12` (our crop look on the print, not his): a real dot after a note on a ledger line. The word reader's text there is "FF -F"
    and its own letters (`own_ink`, `letters_by_ink`) name this dot's page stroke 833. With the word's claim obeyed the note went out plain and its bar RED
    (round 2 measure). The claim row below is the real one (obs:025569, copied from the page's saved record, trimmed to the keys read)."""

    WORD = {"id": "obs:025569", "detail": {"owner": "word", "standing": "READ", "unit": "area", "source": "direction_word", "text": "FF -F",
                                          "own_ink": {"how": "letters_by_ink", "page_strokes": [814, 833, 1043]}}}

    def test_the_dot_stays_a_dot(self):
        self.assertEqual(_dots("keep_word", False, "glyph/0/0/9/0/7"), 1)
        self.assertEqual(_dots("keep_word", True, "glyph/0/0/9/0/7"), 1)

    def test_a_word_claim_that_names_the_dots_stroke_refuses_nothing(self):
        log = _run("keep_word", True)
        sub = Subject.from_key("glyph/0/0/9/0/12")
        box = log.rows(Q.GLYPH_BOX, sub)[-1]
        pi = next((g.detail or {}).get("page_ink") for g in log.rows(Q.GLYPH_STROKES, sub))
        self.assertIn(833, [int(e[0]) for e in pi])
        self.assertIsNone(J.dot_is_another_marks_ink_by_ink(box.detail["bbox_page_px"], pi, [self.WORD]))

    def test_the_same_claim_of_a_rest_WOULD_hold_it(self):
        """Control that can fail: the rule does fire on a claim of a kind it is built for, on this very ink."""
        sub = Subject.from_key("glyph/0/0/9/0/12")
        log = _run("keep_word", True)
        box = log.rows(Q.GLYPH_BOX, sub)[-1]
        pi = next((g.detail or {}).get("page_ink") for g in log.rows(Q.GLYPH_STROKES, sub))
        rest = {"id": "r1", "detail": {"owner": "rest", "cls": "rest8th", "standing": "READ", "page_strokes": [833]}}
        self.assertEqual(J.dot_is_another_marks_ink_by_ink(box.detail["bbox_page_px"], pi, [rest])["other"], "rest")


class TestTheBoundaryByInk(unittest.TestCase):
    """The pure core, on the REAL ink rows of the Litolff bar 50 tip (page stroke 624, claimed by the page arc claim)."""

    def setUp(self):
        _run("bar50", True)
        log = _RUNS[("bar50", True, False)]
        sub = Subject.from_key("glyph/3/0/3/1/8")
        self.box_row = log.rows(Q.GLYPH_BOX, sub)[-1]
        self.page_ink = next((g.detail or {}).get("page_ink") for g in log.rows(Q.GLYPH_STROKES, sub))
        from tools.omr.staged.record import Scope
        self.claims = log.rows(Q.CLAIMED_AREA, sub, scope=Scope.SELF_AND_ANCESTORS)
        self.bb = self.box_row.detail["bbox_page_px"]

    def test_the_dots_own_blob_claimed_by_an_arc_is_the_arcs(self):
        got = J.dot_is_another_marks_ink_by_ink(self.bb, self.page_ink, self.claims)
        self.assertIsNotNone(got)
        self.assertEqual(got["other"], "arc")

    def test_a_stroke_that_runs_on_past_the_box_is_not_wholly_the_dots_to_refuse(self):
        """The same ink with the box shrunk to a corner of it: the stroke is then a LARGER mark's and the dot cannot be told from it -- never a refusal."""
        x0, y0, x1, y1 = self.bb
        small = [x0, y0, x0 + (x1 - x0) * 0.2, y0 + (y1 - y0) * 0.2]
        self.assertIsNone(J.dot_is_another_marks_ink_by_ink(small, self.page_ink, self.claims))

    def test_a_notehead_claim_refuses_nothing_here(self):
        """The page head reader reads a real dot as a head (Mozart p4, `keep_mozart`): a head claim on the dot's own blob is the dot read twice, never a second mark."""
        claims = [{"id": "c1", "detail": {"owner": "head", "standing": "READ", "page_strokes": [int(e[0]) for e in self.page_ink], "members": ["glyph/9/9/9/9/9"]}}]
        self.assertIsNone(J.dot_is_another_marks_ink_by_ink(self.bb, self.page_ink, claims))

    def test_no_claim_no_refusal(self):
        self.assertIsNone(J.dot_is_another_marks_ink_by_ink(self.bb, self.page_ink, []))

    def test_a_flag_beam_or_stem_claim_is_never_another_mark_here(self):
        claims = [{"id": "c1", "detail": {"owner": o, "standing": "READ", "page_strokes": [int(e[0]) for e in self.page_ink]}} for o in ("flag", "beam", "stem")]
        self.assertIsNone(J.dot_is_another_marks_ink_by_ink(self.bb, self.page_ink, claims))


if __name__ == "__main__":
    unittest.main()
