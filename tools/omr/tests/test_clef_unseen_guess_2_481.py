"""ROADMAP 2.481 (flag `OMR_CLEF_UNSEEN_GUESS`, default ON since 2026-12-14). STAGED ADJUDICATE `adjudicate_clef` + EXPORT.

A clef nobody saw is a guess (Sean 2026-12-13: *"Clef blue from instrument name"*; page-facts s2): a clef is READ only where a
clef mark was read on the staff's line; the instrument's usual clef and a key-signature fit are priors -- alone they make a GUESS,
the same clef written blue. Never a change in which clef is chosen; never a clef a mark supports.

Controls are REAL rows (`data_clef_unseen_guess_2_481.json`, copied from the 20261213-night records and the held-out-2471 Novello
record): Novello p4 staff 4 (Bassoon; the print shows a C clef; no clef mark read, the name alone said bass), Novello p7 staff 3
(a key fit alone said tenor; the print shows treble), Novello p4 staff 0 (instrument + fit, no mark), Litolff p1 staff 0 and
Brahms p0 staff 0 (a clef mark read by the page-wide pass, with the instrument and a fit beside it -- never blue).
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged import export as SX
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import clef as C
from tools.omr.staged.record import Log, Outcome, Q, Verdict

DATA = pathlib.Path(__file__).with_name("data_clef_unseen_guess_2_481.json")


def _staff(plate: str, subject: str):
    return next(s for s in json.loads(DATA.read_text())["staves"] if s["plate"] == plate and s["subject"] == subject)


def _adjudicate(plate: str, subject: str, on: bool):
    s = _staff(plate, subject)
    log = Log()
    _, p, sy, st = subject.split("/")
    sub = R.staff(int(p), int(sy), int(st))
    for r in s["rows"]:
        detail = dict(r.get("detail") or {})
        log.observe(sub, r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], score=r.get("score"), **detail)
    if s["instrument"]:
        log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=Q.INSTRUMENT, outcome=Outcome.DECIDED,
                           value=s["instrument"], decider="adjudicate_instrument", reason="r", considered=(), basis=()))
    log.freeze()
    adjudicate._ensure_decisions()
    with mock.patch.dict(os.environ, {C.CLEF_UNSEEN_ENV: "1" if on else "0"}):
        return adjudicate.adjudicate_one(log, adjudicate.REGISTRY[Q.CLEF], sub), s


class TestAClefNobodySawIsAGuess(unittest.TestCase):

    def _both(self, plate, subject):
        off, s = _adjudicate(plate, subject, on=False)
        on, _ = _adjudicate(plate, subject, on=True)
        # never a change in WHICH clef, its margin or its candidates
        self.assertIs(off.outcome, Outcome.DECIDED)
        self.assertIs(on.outcome, Outcome.DECIDED)
        self.assertEqual(on.value, off.value)
        self.assertEqual(on.margin, off.margin)
        self.assertEqual(on.candidates, off.candidates)
        self.assertEqual(off.value, s["night_verdict"]["value"])          # the replay is the night's own verdict
        return off, on

    def test_novello_p4_bassoon_from_its_name_alone_fails_off_and_is_a_guess_on(self):
        off, on = self._both("novello", "staff/4/0/4")
        self.assertEqual(off.value, "bass")
        self.assertEqual(off.reason, "scored")                             # the fault: written plain, as if read
        self.assertEqual(on.reason, C.CLEF_UNSEEN_REASON)
        self.assertEqual(on.detail["clef_rests_on"], ["instrument"])

    def test_novello_p7_a_key_fit_alone_is_a_guess(self):
        off, on = self._both("novello", "staff/7/0/3")
        self.assertEqual(off.reason, "scored")
        self.assertEqual(on.reason, C.CLEF_UNSEEN_REASON)
        self.assertEqual(on.detail["clef_rests_on"], ["keysig_slot_fit"])

    def test_novello_p4_instrument_and_fit_together_with_no_mark_is_a_guess(self):
        _, on = self._both("novello", "staff/4/0/0")
        self.assertEqual(on.reason, C.CLEF_UNSEEN_REASON)
        self.assertEqual(on.detail["clef_rests_on"], ["instrument", "keysig_slot_fit"])

    def test_litolff_a_clef_mark_read_is_never_a_guess(self):
        off, on = self._both("litolff", "staff/1/0/0")
        self.assertEqual(on.reason, "scored")
        self.assertNotIn("clef_rests_on", on.detail or {})

    def test_brahms_a_clef_mark_read_beside_both_priors_is_never_a_guess(self):
        off, on = self._both("brahms", "staff/0/0/0")
        self.assertEqual(on.reason, "scored")

    def test_priors_only_is_the_rule_and_empty_is_not_priors(self):
        T = adjudicate.Term
        self.assertTrue(C.rests_on_priors_only([T("instrument", 1.0, ("v",))]))
        self.assertFalse(C.rests_on_priors_only([T("instrument", 1.0, ("v",)), T("clef_pagewide:C", 4.5, ("o",))]))
        self.assertFalse(C.rests_on_priors_only([T("detector_c_family", 1.5, ("o",)), T("instrument", 1.0, ("v",))]))
        self.assertFalse(C.rests_on_priors_only([T("carry", 1.5, ("o",))]))
        self.assertFalse(C.rests_on_priors_only([]))


class _Rec:
    def __init__(self, v):
        self._v = v

    def verdict(self, q, sub):
        return self._v


class TestExportReadsTheReason(unittest.TestCase):

    def test_only_the_reason_word_turns_a_clef_blue(self):
        guessed = {"outcome": "decided", "reason": C.CLEF_UNSEEN_REASON, "value": "bass"}
        self.assertTrue(SX.clef_unseen(_Rec(guessed), "staff/4/0/4"))
        self.assertFalse(SX.clef_unseen(_Rec({"outcome": "decided", "reason": "scored", "value": "bass"}), "s"))
        # an INFER fill (`fill_clef_gap`) keeps its own marking with 2.628's switch unset: its notes are blue through `guess_of`, the sign unchanged here
        filled = {"outcome": "decided", "reason": "clef_from_other_systems", "decider": "infer:fill_clef_gap", "value": "bass"}
        with mock.patch.dict(os.environ, {SX.FILLED_CLEF_ONLY_CLEF_BLUE_ENV: "0"}):
            self.assertFalse(SX.clef_unseen(_Rec(filled), "s"))
        # ROADMAP 2.628 (switch ON): the same filled clef carries the blue itself, the notes under it do not
        with mock.patch.dict(os.environ, {SX.FILLED_CLEF_ONLY_CLEF_BLUE_ENV: "1"}):
            self.assertTrue(SX.clef_unseen(_Rec(filled), "s"))
            self.assertFalse(SX.clef_unseen(_Rec({**filled, "decider": "adjudicate"}), "s"))
        self.assertFalse(SX.clef_unseen(_Rec(None), "s"))

    def test_a_read_change_ends_the_guess_at_its_bar(self):
        run = SX.StaffRun(key="staff/4/0/8", page=4, system=0, staff=8, clef="bass")
        run.clef_unseen = True
        run.clef_from_bar = {1: "alto"}
        self.assertTrue(SX.header_clef_guessed_at(run, 0))
        self.assertFalse(SX.header_clef_guessed_at(run, 1))
        run.clef_unseen = False
        self.assertFalse(SX.header_clef_guessed_at(run, 0))


if __name__ == "__main__":
    unittest.main()
