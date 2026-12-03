"""ROADMAP 2.389 (c), STAGED ADJUDICATE (flag `OMR_DOUBLE_SHARP_NEEDS_A_HEAD`, default OFF).

Rule (as a musician says it): a double sharp is a small x standing just left of a notehead, at that head's height. Never a mark alone with no head to its
right, never part of a rest's stroke.

Control: the REAL detector boxes of Brahms p23 staff 2 cell 4 (record `lane-report-slices-20261127-night/brahms`, page px): box 19 `accidentalDoubleSharp`
(0.30) over the ink Sean called "part of an eighth note rest" (24-tile sheet 2.384, tile 2, whose own box is the `noteheadBlackInSpace` box 16 on the same
rest). Its nearest head is box 7, 54 px (2.0 sp) to its right with a flat between. The positive control is the same cell's real flat 2 and its head 7
(7 px apart): a printed accidental still has its head beside it.

NOT CONFIRMED beyond this page: no real double sharp page was read (none was to hand); the cut is ours (`DOUBLE_SHARP_HEAD_GAP_SP`).
"""
import os
import unittest
from unittest import mock

from tools.omr.staged.adjudicators import unboxed_rest as U

SP = 27.7                                  # Brahms p23, page px per staff space (cell: 96.89 canonical / 3.5)
HEADS = {                                  # real `noteheadBlack*` boxes of the cell, page px (x0, y0, x1, y1)
    0: (2754, 4485, 2795, 4521), 7: (2939, 4457, 2976, 4492), 11: (2754, 4419, 2792, 4448),
    12: (2936, 4357, 2976, 4392), 16: (2850, 4448, 2881, 4475),
}
DOUBLE_SHARP_19 = (2849, 4450, 2885, 4508)
FLAT_2 = (2903, 4419, 2932, 4497)


class TestADoubleSharpWithNoHeadBesideIsNotOne(unittest.TestCase):
    def test_the_real_box_19_has_no_head_beside_it(self):
        self.assertTrue(U.accidental_has_no_head_beside(DOUBLE_SHARP_19, list(HEADS.values()), SP))

    def test_the_control_can_fail_a_real_accidental_has_its_head_beside_it(self):
        self.assertFalse(U.accidental_has_no_head_beside(FLAT_2, list(HEADS.values()), SP))

    def test_the_notehead_box_on_its_own_ink_is_not_its_head(self):
        self.assertTrue(U.accidental_has_no_head_beside(DOUBLE_SHARP_19, [HEADS[16]], SP))

    def test_a_head_just_right_at_its_height_is_its_head(self):
        self.assertFalse(U.accidental_has_no_head_beside(DOUBLE_SHARP_19, [(2900, 4455, 2940, 4490)], SP))

    def test_off_by_default(self):
        with mock.patch.dict(os.environ, {U.DOUBLE_SHARP_ENV: ""}):
            self.assertFalse(U.double_sharp_needs_a_head_enabled())
        with mock.patch.dict(os.environ, {U.DOUBLE_SHARP_ENV: "1"}):
            self.assertTrue(U.double_sharp_needs_a_head_enabled())

    def test_the_reason_is_declared_on_the_decision(self):
        from tools.omr.staged.adjudicators import family_precision as FP
        d = getattr(FP.adjudicate_accidental_is_not_an_accidental, "__decision__", None) or getattr(
            FP.adjudicate_accidental_is_not_an_accidental, "decision", None)
        text = open(FP.__file__).read()
        self.assertIn('"double_sharp_has_no_head_beside"', text)
        self.assertEqual(U.DOUBLE_SHARP_REASON, "double_sharp_has_no_head_beside")


if __name__ == "__main__":
    unittest.main()
