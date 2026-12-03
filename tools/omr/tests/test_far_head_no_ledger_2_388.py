"""ROADMAP 2.388 -- a far head with no ledger line seen is REFUSED and COUNTED, never written blue (STAGED EXPORT, flag
`OMR_FARHEAD_NO_LEDGER_REFUSED`, default OFF).

Controls are REAL rows (rule 7), saved from the 2.378 landing run's records into `out/print/far-head-2388/real_rows.json`:
* REFUSE: Litolff p1 `glyph/1/0/0/3/1`, the 2.378 stage-5c case: a head 4 ledger lines above the staff, the boxed ladder found 0 of 4, the
  CV ink reader saw no run at any of 4 steps; EVALUATE wrote it G6 blue (`position_and_clef_ledger_unread`).
* KEEP: four far heads Sean judged REAL NOTES (2.248 r4 tiles 1, 4, 6, 11): three have a ledger rung seen (ladder or CV), and tile 1 is a C4 on
  its ONE ledger line, which no witness saw because the line runs behind the head -- "cannot tell" is never "none" (rule 8).
Each control fails without the change: the refusal does not exist (a head with no ledger is written blue, `dropped` has no such reason).
"""
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as SX
from tools.omr.staged import head_extent as HE

FIX = pathlib.Path(__file__).resolve().parents[3] / "out" / "print" / "far-head-2388" / "real_rows.json"
ON = {HE.NO_LEDGER_REFUSED_ENV: "1"}
OFF = {HE.NO_LEDGER_REFUSED_ENV: "0"}
CASE_D = "glyph/1/0/0/3/1"
KEEP = ("glyph/10/0/3/6/2", "glyph/10/1/0/7/3", "glyph/10/1/0/0/10", "glyph/10/1/8/7/4")


def _rec(sub):
    rows = json.loads(FIX.read_text())[sub]
    return SX.Record({"record": {"observations": rows["observations"], "abstentions": rows["abstentions"],
                                 "verdicts": rows["verdicts"]}})


def _place(sub, env):
    with mock.patch.dict(os.environ, env):
        return SX._place_notes(_rec(sub), {})


class TestTheWitness(unittest.TestCase):
    def test_the_real_head_with_no_ledger_is_seen_as_none(self):
        ev = HE.no_ledger_line_seen(_rec(CASE_D), CASE_D)
        self.assertIsNotNone(ev)
        self.assertEqual((ev["ladder_expected"], ev["ladder_found"], ev["cv_runs_found"]), (4, 0, 0))

    def test_every_judged_real_note_is_kept(self):
        for sub in KEEP:
            self.assertIsNone(HE.no_ledger_line_seen(_rec(sub), sub), sub)

    def test_one_line_out_is_cannot_tell_never_none(self):
        # tile 1: expected 1, found 0, CV False -- the same readings as "no ledger", yet a real note on its line
        rec = _rec("glyph/10/1/8/7/4")
        self.assertEqual(rec.obs("glyph_ladder", "glyph/10/1/8/7/4")[0]["detail"]["found"], 0)
        self.assertIsNone(HE.no_ledger_line_seen(rec, "glyph/10/1/8/7/4"))

    def test_a_reader_that_did_not_look_is_not_none(self):
        rec = _rec(CASE_D)
        rec.observations[:] = [o for o in rec.observations if o["quantity"] != "ledger_rung_ink"]
        rec._o = {}
        for o in rec.observations:
            rec._o.setdefault((o["quantity"], o["subject"]), []).append(o)
        self.assertIsNone(HE.no_ledger_line_seen(rec, CASE_D))


class TestTheExportRefusal(unittest.TestCase):
    def test_the_head_is_written_blue_today(self):
        rec = _rec(CASE_D)
        self.assertIsNotNone(SX.far_unread_guess_of(rec, CASE_D))                      # the guess the file carries blue
        self.assertNotIn(HE.NO_LEDGER_REFUSED_REASON, _place(CASE_D, OFF))              # OFF: nothing refuses it

    def test_ON_the_head_is_refused_counted_and_filed_unread(self):
        dropped = _place(CASE_D, ON)
        self.assertEqual(dropped.get(HE.NO_LEDGER_REFUSED_REASON), 1, dict(dropped))
        self.assertNotIn(HE.NO_LEDGER_REFUSED_REASON, SX._NOT_A_GAP_REASONS)            # so `_attach_unplaced` marks it, never a silent gap
        self.assertTrue(SX._dropped_head_may_be_a_note(HE.NO_LEDGER_REFUSED_REASON))
        self.assertIn(HE.NO_LEDGER_REFUSED_REASON, SX._DROPPED_HEAD_REASON_WORDS)

    def test_ON_a_head_with_its_ledger_lines_is_never_refused(self):
        for sub in KEEP:
            self.assertNotIn(HE.NO_LEDGER_REFUSED_REASON, _place(sub, ON), sub)

    def test_the_flag_is_off_by_default(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(HE.NO_LEDGER_REFUSED_ENV, None)
            self.assertFalse(HE.no_ledger_refused_enabled())


if __name__ == "__main__":
    unittest.main()
