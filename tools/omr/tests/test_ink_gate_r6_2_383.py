"""ROADMAP 2.383 r6 -- two rest faults the ink gate left with `OMR_INK_GATE_MORE_DECIDERS` ON, on the REAL rows (`data_ink_gate_2_383_r6.json.gz`, cut by `benchmarks/claim-order-2026-12/r6_fixture_2383.py`
from the r5b re-read's ON record).

1. Litolff p4 `glyph/4/1/2/8/350000`, a printed quarter rest. An `arpeggiato` box (glyph/4/1/2/8/2) sits on it; the page's accidental reader had claimed the same ink as a sharp stack, so the gate refused the
   arpeggiato as `claimed_by:page_claim` -- and the unboxed-rest reader knew an arpeggiato to have given way only when refused as `quarter_rest_shaped_ink`, so the box "stood", the rest read `already_read_as_a_glyph`,
   and nothing was written. RULE, as a musician says it: a box the gate refused because another mark's ink holds it has given way; it never keeps a printed rest from being read. NEVER a box that is not refused.
2. Litolff p2 `glyph/2/0/10/15`, a printed eighth rest written TWICE. The gate refused both head boxes as a piece of the rest's cluster; the narrow-box reader read box /9 as that eighth rest, AND the unboxed cluster
   (/350000) was read as an eighth rest too. RULE: one printed mark, one rest -- where a box of the ink is itself read as the rest, the unboxed cluster writes none. NEVER a second rest on ink a boxed rest reads.
"""
import gzip
import json
import os
import pathlib
import unittest
from types import SimpleNamespace as NS
from unittest import mock

from tools.omr.staged import ink_owner as IO
from tools.omr.staged.adjudicators import unboxed_rest as UR
from tools.omr.staged.record import Outcome, Q, Scope, Subject

FIX = pathlib.Path(__file__).resolve().parent / "data_ink_gate_2_383_r6.json.gz"
_D = {}


def _data():
    if not _D:
        with gzip.open(FIX, "rt") as fh:
            _D.update(json.load(fh))
    return _D


class Ev:
    def __init__(self, glyph):
        D = _data()
        self.subject = Subject.from_key(glyph)
        self.obs = [NS(id=o["id"], subject=Subject.from_key(o["subject"]), quantity=o["quantity"], value=o["value"], detail=o.get("detail") or {}) for o in D["observations"]]
        self.vrds = [NS(id=v["id"], subject=Subject.from_key(v["subject"]), quantity=v["quantity"], outcome=Outcome(v["outcome"]), value=v["value"], reason=v["reason"], detail=v.get("detail") or {}) for v in D["verdicts"]]

    def rows(self, q, scope=None, subject=None):
        out = [r for r in self.obs if r.quantity == q]
        if subject is None:
            return out
        if scope == Scope.SELF_AND_DESCENDANTS:
            return [r for r in out if subject.contains(r.subject)]
        return [r for r in out if r.subject == subject]

    def verdict(self, q, subject=None):
        sub = subject or self.subject
        got = [v for v in self.vrds if v.quantity == q and v.subject == sub]
        return got[-1] if got else None

    def shape(self):
        return next(r for r in self.obs if r.quantity == Q.UNBOXED_REST_SHAPE and r.subject == self.subject).detail


def left(glyph, quarter, on=True):
    ev = Ev(glyph)
    env = {IO.ENV_ASKED: "1", IO.ENV_MORE: "1" if on else ""}
    with mock.patch.dict(os.environ, env):
        return UR._cover_left(ev, ev.shape(), quarter=quarter)


class QuarterRestKeepsItsBoxGivenWay(unittest.TestCase):
    G = "glyph/4/1/2/8/350000"

    def test_the_arpeggiato_the_gate_refused_has_given_way_ON(self):
        got = left(self.G, True)
        self.assertIsNotNone(got)
        self.assertEqual(got[1], ["glyph/4/1/2/8/2"])
        self.assertEqual(got[0], 0.0)

    def test_as_r5_left_it_the_box_stood_SEEN_FAILING(self):
        with mock.patch.object(UR, "_gate_refused", lambda v: False):
            self.assertIsNone(left(self.G, True))

    def test_the_refusal_is_the_gates_claimed_by_page_claim(self):
        v = Ev(self.G).verdict(Q.ARPEGGIATO_IS_NOT_AN_ARPEGGIATO, Subject.from_key("glyph/4/1/2/8/2"))
        self.assertEqual(v.reason, "claimed_by:page_claim")

    def test_flag_off_reads_nothing_new(self):
        self.assertIsNone(left(self.G, True, on=False))


class OneMarkOneRest(unittest.TestCase):
    G = "glyph/2/0/10/15/350000"

    def test_no_second_rest_where_a_box_is_the_rest_ON(self):
        self.assertIsNone(left(self.G, False))

    def test_as_r5_left_it_a_second_rest_was_written_SEEN_FAILING(self):
        with mock.patch.object(UR, "_head_box_is_the_rest", lambda ev, sub: False):
            got = left(self.G, False)
        self.assertIsNotNone(got)
        self.assertEqual(sorted(got[1]), ["glyph/2/0/10/15/6", "glyph/2/0/10/15/9"])

    def test_the_box_is_read_as_an_eighth_rest(self):
        v = Ev(self.G).verdict(Q.NOTEHEAD_IS_AN_EIGHTH_REST, Subject.from_key("glyph/2/0/10/15/9"))
        self.assertTrue(v.value)


if __name__ == "__main__":
    unittest.main()
