"""ROADMAP 2.745 -- a bar one dot short takes the dot the other parts print, in blue (STAGED INFER,
`OMR_DOT_ONE_PART_LACKS_AND_OTHERS_PRINT_IS_BLUE`, default OFF).

THE REAL CASE: Brahms p19 bar 352, Clarinet. The scan prints no dot after its quarter; Flute, Oboe, Bassoon and strings print theirs. Sean
2026-12-30: "Write it blue", "Yes, as a rule".

THE FIXTURE is that bar, and two Violin bars of the same page the first replay got WRONG, each on every staff of its system, cut from a
re-decide of the saved 2.737 gather of Brahms p0/p14/p19 (commit 1625f520e383, every switch unset at deciding): the meter verdicts and their
printed readings, the boxes, and each mark's standing verdicts (their `considered`/`correlated` lists dropped). Nothing is drawn. Each NEVER
changes ONE saved value of the Clarinet bar and must then refuse.

THE TWO WRONG BARS (system 0 and system 1, bar index 5): the print is quarter, EIGHTH, dotted quarter. The eighth was boxed as rests (refused)
or as a bare flag, so the quarter alone looked one dot short of the parts that play two dotted quarters. They must refuse.
"""
from __future__ import annotations

import copy
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export, infer, inferences as I
from tools.omr.staged.record import Candidate, Kind, Log, Outcome, Q, Subject, Verdict

FIX = pathlib.Path(__file__).resolve().parent / "fixtures" / "dot_the_other_parts_print_2_745_brahms_p19.json.gz"
ENV = "OMR_DOT_ONE_PART_LACKS_AND_OTHERS_PRINT_IS_BLUE"
CLARINET = Subject(Kind.CELL, page=19, system=0, staff=2, cell=1)
NOTE = Subject(Kind.GLYPH, page=19, system=0, staff=2, cell=1, glyph=3)      # the quarter, no dot on the scan
REST = "glyph/19/0/2/1/1"                                                    # the Clarinet's first eighth rest


def _saved():
    with gzip.open(FIX, "rt") as h:
        return json.load(h)


def _log(mutate=None) -> Log:
    data = copy.deepcopy(_saved())
    if mutate:
        mutate(data["verdicts"])
    log, ids = Log(), {}
    number = lambda r: int(r["id"].split(":")[1])
    for r in sorted(data["observations"], key=number):
        ids[r["id"]] = log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"], frame=r["frame"],
                                   score=r.get("score"), **(r.get("detail") or {})).id
    for r in sorted(data["verdicts"], key=number):
        new = log._next_id("vrd")          # noqa: SLF001 -- a test rebuilding saved verdicts
        log.record(Verdict(
            id=new, subject=Subject.from_key(r["subject"]), quantity=r["quantity"], outcome=Outcome(r["outcome"]), value=r["value"],
            decider=r["decider"], reason=r["reason"], used=tuple(ids[u] for u in r.get("used") or () if u in ids),
            basis=tuple(ids[u] for u in r.get("basis") or () if u in ids),
            candidates=tuple(Candidate(value=c["value"], support=c.get("support", 0.0)) for c in r.get("candidates") or ()),
            detail=r.get("detail") or {}))
        ids[r["id"]] = new
    log.freeze()
    return log


def _duration(verdicts, key):
    return [v for v in verdicts if v["quantity"] == Q.DURATION and v["subject"] == key][-1]


def _dotted_elsewhere(verdicts):
    return [v for v in verdicts if v["quantity"] == Q.DURATION and v["subject"].split("/")[3] != "2"
            and (v["value"] or {}).get("dots") == 1]


def _rule() -> infer.Rule:
    infer._ensure_rules()                  # noqa: SLF001
    (r,) = [r for r in infer.RULES if r.inference is infer.Inference.DOT_THE_OTHER_PARTS_PRINT]
    return r


class TestTheCase(unittest.TestCase):
    def test_the_clarinet_quarter_is_written_dotted_and_blue_with_both_lengths(self):
        log = _log()
        was = log.verdict(Q.DURATION, NOTE)
        self.assertEqual((was.outcome, was.value["beats"], was.value["dots"]), (Outcome.DECIDED, 1.0, 0))
        (p,) = I.dot_the_other_parts_print(log, CLARINET)
        self.assertEqual(p.subject, NOTE)
        v = infer._admit(log, _rule(), p, infer.Report())          # noqa: SLF001
        self.assertIs(v, log.verdict(Q.DURATION, NOTE))
        self.assertEqual((v.value["beats"], v.value["written"], v.value["dots"]), (1.5, 1.5, 1))
        self.assertTrue(infer.is_inferred(v))
        self.assertEqual([c.value["dots"] for c in v.candidates], [0, 1])
        self.assertEqual(v.supersedes, was.id)
        self.assertIn(1, v.detail["dot_printed_by_staves"])        # the Oboe
        self.assertIn(3, v.detail["dot_printed_by_staves"])        # the Bassoon
        g = export.guess_of(export.Record({"record": log.to_json()}), NOTE.to_key())
        self.assertEqual((g["stage"], g["rule"], g["chosen"]["dots"], len(g["candidates"])),
                         ("INFER", "dot_the_other_parts_print", 1, 2))

    def test_it_fires_nowhere_else_in_the_bar(self):
        log = _log()
        fired = [(c.system, c.staff, c.cell) for c in log.subjects(Kind.CELL) if I.dot_other_parts_print(log, c)[0] is None]
        self.assertEqual(fired, [(0, 2, 1)])


class TestTheTwoViolinBarsTheFirstReplayGotWrong(unittest.TestCase):
    BARS = (Subject(Kind.CELL, page=19, system=0, staff=10, cell=5), Subject(Kind.CELL, page=19, system=1, staff=10, cell=5))

    def test_a_bar_with_a_mark_still_unexplained_is_never_dotted(self):
        log = _log()
        for cell in self.BARS:
            self.assertEqual(I.dot_other_parts_print(log, cell)[0], "a_mark_in_the_bar_is_still_unexplained", cell.to_key())

    def test_the_control_without_that_refusal_both_bars_take_a_wrong_dot(self):
        log = _log()
        with mock.patch.object(I, "_a_mark_still_unexplained", return_value=None):
            for cell in self.BARS:
                self.assertIsNone(I.dot_other_parts_print(log, cell)[0], cell.to_key())


class TestNever(unittest.TestCase):
    """One saved value changed; each then refuses, by name."""

    def _why(self, mutate):
        return I.dot_other_parts_print(_log(mutate), CLARINET)[0]

    def test_never_where_no_other_part_prints_the_dot(self):
        def no_dot_marks(vs):
            for v in _dotted_elsewhere(vs):
                v["detail"]["dots_attached"] = 0               # a dotted length with no dot mark of its own is not printed
        self.assertEqual(self._why(no_dot_marks), "no_other_part_prints_the_dot")

    def test_never_from_a_dot_that_is_itself_a_guess(self):
        def guessed(vs):
            for v in _dotted_elsewhere(vs):
                v["decider"] = "infer:collapse_narrowed_by_bar"
        self.assertEqual(self._why(guessed), "no_other_part_prints_the_dot")

    def test_never_where_the_bar_is_short_by_anything_but_one_dot(self):
        def shorter_rest(vs):
            _duration(vs, REST)["value"].update(beats=0.25, written=0.25)
        self.assertEqual(self._why(shorter_rest), "bar_not_short_by_one_dot")

    def test_never_where_the_bar_adds_up(self):
        def longer_rest(vs):
            _duration(vs, REST)["value"].update(beats=1.0, written=1.0)
        self.assertEqual(self._why(longer_rest), "bar_not_short")

    def test_never_with_something_in_the_bar_unread(self):
        def unread(vs):
            _duration(vs, REST).update(outcome="abstained", value=None)
        self.assertEqual(self._why(unread), "something_in_the_bar_unread")

    def test_never_where_the_rhythm_differs(self):
        def rest_for_note(vs):                                 # the others have a rest where this part has a note
            _duration(vs, REST)["value"].update(is_rest=False)
        self.assertEqual(self._why(rest_for_note), "no_other_part_prints_the_dot")

    def test_never_a_note_decided_by_anything_but_the_plain_reading(self):
        def decided_by_the_bar(vs):
            _duration(vs, NOTE.to_key())["decider"] = "reconcile_duration"
        self.assertEqual(self._why(decided_by_the_bar), "bar_not_short_by_one_dot")

    def test_the_stage_still_refuses_every_other_change_to_a_decided_note(self):
        """The exception is one dot on a plain reading. Run where it must fail: the same proposal from a rule without the declaration, and
        any other value from this rule, are refused and the saved quarter stands."""
        import dataclasses
        log = _log()
        was = log.verdict(Q.DURATION, NOTE)
        (p,) = I.dot_the_other_parts_print(log, CLARINET)
        for r, q in ((dataclasses.replace(_rule(), dots_a_plain_reading=False), p),
                     (_rule(), dataclasses.replace(p, value={**was.value, "beats": 2.0, "written": 2.0})),
                     (_rule(), dataclasses.replace(p, value={**p.value, "beam_levels": 1}))):
            rep = infer.Report()
            self.assertIsNone(infer._admit(log, r, q, rep))    # noqa: SLF001
            self.assertEqual(rep.skipped[0][2], "prior_is_decided")
        self.assertIs(log.verdict(Q.DURATION, NOTE), was)

    def test_no_other_rule_may_dot_a_decided_note(self):
        infer._ensure_rules()              # noqa: SLF001
        self.assertEqual([r.inference.value for r in infer.RULES if r.dots_a_plain_reading], ["dot_the_other_parts_print"])


class TestTheSwitch(unittest.TestCase):
    def test_off_unset_and_on_only_by_an_on_word(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(ENV, None)
            self.assertFalse(infer.others_print_dot_enabled())
            self.assertNotIn(_rule(), infer.enabled_rules())
        for word, on in (("1", True), ("true", True), ("on", True), ("yes", True), ("0", False), ("", False), ("2", False)):
            with mock.patch.dict(os.environ, {ENV: word}):
                self.assertEqual(infer.others_print_dot_enabled(), on, word)
                self.assertEqual(_rule() in infer.enabled_rules(), on, word)


if __name__ == "__main__":
    unittest.main()
