"""ROADMAP 2.374 (b), STAGED (EVALUATE `restate_pitch`, INFER `carry_clef_past_unread_mark`, EXPORT `unread_carry_guess_of`), flag
`OMR_CLEF_UNREAD_CARRY`, default OFF.

THE RULE, as a musician says it: "a clef holds until a clef that was READ replaces it; a clef-shaped mark we could not read is a place to look,
not a new clef and not silence." A head after such a mark is written GUESSED (blue) with the other clefs' pitches as candidates.

Controls are the REAL rows of Sean's no-pitch sheet (Brahms p2 staff 12: tenor header, a strong F candidate `f_read_near_its_cut`, tiles 1, 2,
5, 11, 12, 22, 23, 24), saved from the record, never a drawing.
"""
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import consequences  # noqa: F401 -- registers EVALUATE
from tools.omr.staged import evaluate, export, infer
from tools.omr.staged.record import Kind, Log, Outcome, Q, Subject, Verdict

DATA = pathlib.Path(__file__).parent / "data"
ON = {"OMR_CLEF_UNREAD_CARRY": "1"}
OFF = {"OMR_CLEF_UNREAD_CARRY": "0"}


def _fixture(page):
    return json.load(gzip.open(DATA / ("clef_unread_2_374_brahms_p%d.json.gz" % page), "rt"))


def _log(page, staff_key, extra_change=None):
    d = _fixture(page)
    s = d["staves"][staff_key]
    log = Log()
    st = Subject.from_key(staff_key)
    log.record(Verdict(id=log._next_id("vrd"), subject=st, quantity=Q.CLEF, outcome=Outcome.DECIDED, value=s["clef"]["value"],
                       decider="adjudicate_clef", reason="scored", candidates=(), basis=(), detail={}))
    for o in s["observations"]:
        log.observe(Subject.from_key(o["subject"]), o["quantity"], o["value"], reader=o["reader"], frame=o["frame"], **o["detail"])
    for r in s["clef_rows"]:
        if (r["detail"] or {}).get("change"):
            log.observe(st, r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], **r["detail"])
    for r in s["candidates"]:
        if (r["detail"] or {}).get("candidate"):
            log.abstain(Subject.from_key(r["subject"]), r["quantity"], reader=r["reader"], frame=r["frame"], reason=r["reason"], **r["detail"])
    if extra_change:
        x, kind = extra_change
        log.observe(st, Q.CLAIMED_AREA, [x, 0, x + 20, 50], reader="cv_claimed_register", frame="cell:0",
                    source="clef_pagewide", change=True, kind=kind, owner="clef", unit="area", standing="READ")
    log.freeze()
    return log, d, st


def _run(log):
    evaluate.run(log)
    infer.run(log, evaluate.Report([], [], []))
    evaluate.run_over(log, infer.inferred_verdicts(log))


class TestUnreadClefCarry(unittest.TestCase):
    def _go(self, env, **kw):
        with mock.patch.dict(os.environ, env):
            log, d, st = _log(2, "staff/2/1/12", **kw)
            _run(log)
        return log, d

    def test_control_flag_off_the_heads_stay_unpitched(self):
        """The control must be able to fail: with the flag off these 8 judged notes have no pitch (today's file)."""
        log, d = self._go(OFF)
        for g in d["tiles"]:
            self.assertIsNone(log.verdict(Q.PITCH, Subject.from_key(g)), g)

    def test_flag_on_every_judged_head_gets_a_labelled_pitch_with_candidates(self):
        log, d = self._go(ON)
        for g in d["tiles"]:
            v = log.verdict(Q.PITCH, Subject.from_key(g))
            self.assertIsNotNone(v, g)
            self.assertEqual(v.outcome, Outcome.DECIDED)
            self.assertTrue(infer.is_inferred(v), g)                       # INFER chose, labelled
            self.assertEqual(v.decider, "infer:carry_clef_past_unread_mark")
            vals = {str(c.value) for c in v.candidates}
            self.assertIn(str(v.value), vals)
            self.assertGreaterEqual(len(vals), 2)                          # the other clefs' pitches are recorded, never hidden
            self.assertEqual(v.detail["pick"], "mark_read_below_the_bar")  # a strong F candidate: the reader's own below-the-bar kind
            self.assertEqual(v.detail["mark_kind"], "bass")
            self.assertEqual(v.detail["carried_clef"], "tenor")

    def test_the_export_writes_it_blue_never_plain(self):
        log, d = self._go(ON)
        rec = export.Record({"record": log.to_json(), "summary": log.summary()})
        for g in d["tiles"]:
            guess = export.unread_carry_guess_of(rec, g)
            self.assertIsNotNone(guess, g)
            self.assertEqual(guess["stage"], "INFER")
            self.assertEqual(guess["chosen"]["clef"], "bass")
            self.assertGreaterEqual(len(guess["candidates"]), 2)

    def test_evaluate_alone_never_picks(self):
        with mock.patch.dict(os.environ, ON):
            log, d, st = _log(2, "staff/2/1/12")
            evaluate.run(log)
        v = log.verdict(Q.PITCH, Subject.from_key("glyph/2/1/12/8/0"))
        self.assertEqual(v.outcome, Outcome.NARROWED)
        self.assertIsNone(v.value)

    def test_a_clef_that_was_read_still_replaces_the_carried_one(self):
        """A staff whose clef really changes still changes: a READ treble before the heads pitches them plain, no guess."""
        log, d = self._go(ON, extra_change=(3250.0, "treble"))
        for g in d["tiles"]:
            v = log.verdict(Q.PITCH, Subject.from_key(g))
            if v is not None:
                self.assertNotEqual(v.decider, "infer:carry_clef_past_unread_mark", g)
                self.assertEqual(v.reason, "position_and_clef_change", g)

    def test_no_clef_read_before_the_mark_nothing_is_carried(self):
        """Header clef unsettled and no read change: there is nothing to carry, the head stays unread (rule 8)."""
        with mock.patch.dict(os.environ, ON):
            d = _fixture(2)
            log = Log()
            st = Subject.from_key("staff/2/1/12")
            log.record(Verdict(id=log._next_id("vrd"), subject=st, quantity=Q.CLEF, outcome=Outcome.ABSTAINED, value=None,
                               decider="adjudicate_clef", reason="no_candidates", candidates=(), basis=(), detail={}))
            s = d["staves"]["staff/2/1/12"]
            for o in s["observations"]:
                log.observe(Subject.from_key(o["subject"]), o["quantity"], o["value"], reader=o["reader"], frame=o["frame"], **o["detail"])
            log.freeze()
            _run(log)
        self.assertIsNone(log.verdict(Q.PITCH, Subject.from_key("glyph/2/1/12/8/0")))


class TestWeakMarkKeepsTheClefThatHolds(unittest.TestCase):
    """Brahms p10 staff 3 (bass header; a weak F candidate `f_no_dot_ink_in_both_spaces`; Sean's tiles 3, 4, 6, 9, 10, 13, 17, 18, 20): the reader
    has NO reading of the mark, so the guess is the clef that holds (bass), the family's other clefs recorded."""

    def test_the_pick_is_the_carried_clef(self):
        with mock.patch.dict(os.environ, ON):
            log, d, st = _log(10, "staff/10/1/3")
            _run(log)
        seen = 0
        for g in d["tiles"]:
            v = log.verdict(Q.PITCH, Subject.from_key(g))
            if v is None:
                continue
            seen += 1
            self.assertEqual(v.detail["pick"], "carried_clef")
            self.assertIsNone(v.detail["mark_kind"])
            self.assertGreaterEqual(len({str(c.value) for c in v.candidates}), 2)
        self.assertGreaterEqual(seen, 1)


if __name__ == "__main__":
    unittest.main()
