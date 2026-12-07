"""ROADMAP 2.383 r7 -- a real head the ink gate turned into "a piece of an f", on the REAL rows of Sean's judged mark (`data_ink_gate_2_383_r7.json.gz`, cut by
`benchmarks/claim-order-2026-12/r7_fixture_2383.py` from the r6 frozen-sample read's ON record). Litolff p6 `glyph/6/1/9/10/4` (2.154-review tile 8, Sean: "an eighth"), a real black head right of a
printed f.

CAUSE (STAGED ADJUDICATE, `ink_owner._mark_claims`, flag `OMR_INK_GATE_MORE_DECIDERS`; `OMR_INK_GATE_NAMED_INK` is not involved): a second, wide dynamicF box (/11, score 0.36) laid over the f AND the
head was read by the page-wide pass as the dynamic; the head's one page stroke lies wholly inside it, so the dynamic held the head's whole ink. The guard "the head has a stem of its own" looked only at
line strokes inside the head's BOX; the head's stem (page stroke 3337) begins where that box ends, so the guard never fired.
RULE, as a musician says it: a stem standing on a head's ink is the note's, whether or not the head's box reaches it; a letter's own stem is the letter's. NEVER a head asked of a letter that a stem
stands on and the letter does not hold.
"""
import gzip
import json
import os
import pathlib
import unittest
from types import SimpleNamespace as NS
from unittest import mock

from tools.omr.staged import ink_owner as IO
from tools.omr.staged.record import Q, Scope, Subject
from tools.omr.tests import test_ink_gate_r4_2_383 as R4

FIX = pathlib.Path(__file__).resolve().parent / "data_ink_gate_2_383_r7.json.gz"
HEAD = "glyph/6/1/9/10/4"
_D = {}


def _rows():
    if not _D:
        with gzip.open(FIX, "rt") as fh:
            _D["rows"] = [NS(id=o["id"], subject=Subject.from_key(o["subject"]), quantity=o["quantity"], value=o["value"], detail=o.get("detail") or {}) for o in json.load(fh)["observations"]]
    return _D["rows"]


class Ev:
    def rows(self, q, scope=None, subject=None):
        out = [r for r in _rows() if r.quantity == q]
        if subject is None:
            return out
        if scope == Scope.SELF_AND_ANCESTORS:
            keep = {subject} | set(subject.ancestors())
            return [r for r in out if r.subject in keep]
        if scope == Scope.SELF_AND_DESCENDANTS:
            return [r for r in out if subject.contains(r.subject)]
        return [r for r in out if r.subject == subject]

    def box(self, glyph):
        k = Subject.from_key(glyph)
        return next(r for r in _rows() if r.quantity == Q.GLYPH_BOX and r.subject == k)


def ask(named=False):
    ev = Ev()
    env = {IO.ENV_ASKED: "1", IO.ENV_MORE: "1", IO.ENV_NAMED: "1" if named else ""}
    with mock.patch.dict(os.environ, env):
        return IO.ask(ev, ev.box(HEAD), "head")


class TheRealHeadStaysANote(unittest.TestCase):
    def test_not_refused_with_both_flags_ON(self):
        for named in (False, True):
            got = ask(named)
            self.assertFalse(got and got.get("refuse"), (named, got))

    def test_as_r6_left_it_it_was_refused_by_the_dynamic_SEEN_FAILING(self):
        with mock.patch.object(IO, "stems_standing_on_the_head", lambda *a, **k: set()):
            got = ask()
        self.assertTrue(got and got["refuse"])
        self.assertEqual(got["owner"], "dynamic")
        self.assertEqual(got["share"], 1.0)

    def test_the_stem_is_page_stroke_3337_and_the_wide_box_does_not_hold_it(self):
        ev = Ev()
        row = ev.box(HEAD)
        pi = next(r.detail["page_ink"] for r in ev.rows(Q.GLYPH_STROKES, subject=row.subject))
        self.assertFalse(any(e[2] for e in pi), "the head's own box holds no line stroke: that is the fault")
        self.assertEqual(IO.stems_standing_on_the_head(ev, row.subject.parent(), pi), {3337})
        held = IO.dynamic_ink_claims(ev, row, pi)
        self.assertEqual(held, [], "the dynamic's claim is withdrawn: a stem it does not hold stands on the head")


class TheStemRuleIsByInk(unittest.TestCase):
    def test_a_stem_that_stands_clear_is_not_on_the_head(self):
        head = [[1, 400, 0, 100.0, 100.0, 125.0, 128.0]]
        ev = NS(rows=lambda q, scope=None, subject=None: [NS(detail={"page_ink": [[2, 50, 1, 110.0, 40.0, 117.0, 90.0]]})])
        self.assertEqual(IO.stems_standing_on_the_head(ev, None, head), set())          # ends 10 px above the head
        ev2 = NS(rows=lambda q, scope=None, subject=None: [NS(detail={"page_ink": [[2, 50, 1, 110.0, 40.0, 117.0, 100.0]]})])
        self.assertEqual(IO.stems_standing_on_the_head(ev2, None, head), {2})            # ends on its top
        ev3 = NS(rows=lambda q, scope=None, subject=None: [NS(detail={"page_ink": [[2, 5, 1, 110.0, 96.0, 117.0, 110.0]]})])
        self.assertEqual(IO.stems_standing_on_the_head(ev3, None, head), set())          # shorter than the head: a nick, not a stem


class RoundSixResultsStand(unittest.TestCase):
    def test_every_real_note_stays_and_every_piece_stays_refused(self):
        for plate, g, why in R4.REAL_NOTES:
            on, got = R4.refused(plate, g)
            self.assertFalse(on, (g, why))
        for plate, g, owner, why in R4.PIECES:
            on, got = R4.refused(plate, g)
            self.assertTrue(on, (g, why))
            self.assertEqual(got["owner"], owner, (g, why))


if __name__ == "__main__":
    unittest.main()
