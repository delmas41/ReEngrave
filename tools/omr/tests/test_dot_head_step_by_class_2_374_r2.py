"""ROADMAP 2.374 r2 (b), STAGED ADJUDICATE (`aug_dot_join.dot_head_compatible`), flag `OMR_DOT_HEAD_STEP_BY_CLASS`, default OFF.

THE RULE, as a musician says it: "a dot belongs to the notehead it stands just right of, in that head's own space (or the space next to a head
on a line)". The head's place is known from two sources (the detector's on-a-line / in-a-space class, the measure on the staff); where they agree
the head is where they say, even if the measure sits a hair from the cut that the measure alone needs.

Controls are the REAL rows of Brahms p10 s1 staff 3 cell 7 (20261127-night record): head `glyph/10/1/3/7/9` (Sean 2026-11-30: a dotted half),
`noteheadHalfOnLine`, `notehead_staff_position` 5.74 (residual 0.26; the measure's own cut is 0.25); dot `glyph/10/1/3/7/10`,
`dot_staff_position` 6.586 (step 7, a space, below the line head). The record's verdict for that dot: `dot_role` abstained
`wedge_without_a_head` (`_wedge_beside_a_head` found the position "cannot tell").
"""
import os
import unittest
from types import SimpleNamespace as NS
from unittest import mock

from tools.omr.staged.adjudicators import aug_dot_join as J

STAFF = "staff/10/1/3"
DOT = NS(value=6.586082949308723, detail={"step": 7, "on": "space", "residual": 0.4139, "margin": 0.086, "staff": STAFF})
HEAD = NS(value=5.74, detail={"residual": 0.2599999999999998, "rounded": 6})


def _compat(dot=DOT, head=HEAD, cls="noteheadHalfOnLine", on=True):
    with mock.patch.dict(os.environ, {"OMR_DOT_HEAD_STEP_BY_CLASS": "1" if on else "0"}):
        return J.dot_head_compatible(dot, head, STAFF, cls)


class TestHeadStepByClass(unittest.TestCase):
    def test_control_without_the_flag_the_real_tile_cannot_tell(self):
        self.assertIsNone(_compat(on=False))

    def test_the_real_tile_dot_is_the_line_heads_space_below(self):
        self.assertTrue(_compat())

    def test_a_head_the_detector_calls_in_a_space_is_not_taken_for_a_line_head(self):
        """Same measure, the other kind: the two witnesses disagree, so nothing is claimed."""
        self.assertIsNone(_compat(cls="noteheadHalfInSpace"))

    def test_no_class_no_help(self):
        self.assertIsNone(_compat(cls=None))

    def test_a_dot_on_the_wrong_step_is_still_refused(self):
        dot = NS(value=8.6, detail={"staff": STAFF})          # two spaces below the line head: another note's
        self.assertFalse(_compat(dot=dot))

    def test_a_measure_far_from_the_line_is_not_vouched_for(self):
        self.assertIsNone(_compat(head=NS(value=5.55, detail={"residual": 0.45})))

    def test_a_dot_on_a_line_is_never_an_augmentation_dot(self):
        dot = NS(value=6.0, detail={"staff": STAFF})
        self.assertFalse(_compat(dot=dot))

    def test_a_cleanly_measured_head_is_unchanged_by_the_flag(self):
        head = NS(value=6.05, detail={"residual": 0.05})
        self.assertEqual(_compat(head=head), _compat(head=head, on=False))


class TestEndToEnd(unittest.TestCase):
    """The role decision on the real tile's numbers (positions 5.74 / 6.586, the real mark shape: h/w 1.53, thirds 22/47, 0.72 sp tall, in the
    synthetic cell's frame of 16 px to the space)."""

    ENV = {"OMR_DOT_POSITION_OVER_WEDGE": "1", "OMR_STACCATISSIMO_SHAPE": "1", "OMR_DOT_POSITION_JOIN": "1"}

    def _case(self, on, head_pos=5.74, cls="noteheadHalfOnLine", y=7.5):
        from tools.omr.staged import adjudicate
        from tools.omr.staged import adjudicators  # noqa: F401
        from tools.omr.staged.record import Q, READERS
        from tools.omr.tests.test_staged_dot_position_2_128 import _dot, _head, _jlog, _role
        log = _jlog()
        head = _head(log, 0, head_pos, cls=cls)
        d = _dot(log, 1, x=118, y=y, pos=6.586, w=8, h=11.5)
        log.observe(d, Q.MARK_SHAPE, 1.5319, reader=READERS.CV_MARK_SHAPE, frame="cell:0", top=22, bot=47, h_spaces=0.72)
        with mock.patch.dict(os.environ, {**self.ENV, "OMR_DOT_HEAD_STEP_BY_CLASS": "1" if on else "0"}):
            adjudicate.run(log)
        return _role(log, 1), head

    def test_control_flag_off_the_real_tile_abstains_as_in_the_record(self):
        role, _h = self._case(False)
        self.assertEqual(role.reason, "wedge_without_a_head")

    def test_flag_on_the_dot_is_the_line_heads_dot(self):
        role, head = self._case(True)
        self.assertEqual((role.value, role.reason), ("augmentation", "beside_a_head_in_its_dot_space"))
        self.assertEqual(role.detail["head"], head.to_key())

    def test_control_flag_on_a_head_the_detector_calls_in_a_space_stays_refused(self):
        role, _h = self._case(True, cls="noteheadHalfInSpace")
        self.assertEqual(role.reason, "wedge_without_a_head")


if __name__ == "__main__":
    unittest.main()
