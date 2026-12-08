"""ROADMAP 2.406 -- a double dot is two dots side by side; dots one above the other are two notes' dots (flag `OMR_DOT_SIDE_BY_SIDE`, default ON).

The real case (rule 7): Brahms 317803 p14 m283 (`glyph/14/1/1/8/*`, 20261208-night): a chord of two heads with ONE dot printed beside each,
the two dots stacked. Both dots named the upper head, which went out double-dotted (1.75) and shared that to the lower head. The numbers are
the record's own cell-frame boxes (x, y, w, h; staff space 100): heads `/2` and `/4`, dot-shaped boxes `/6` and `/7`.
"""
import os
import unittest
from unittest import mock

from tools.omr.staged.adjudicators import rhythm

SPACE = 100.0
HEAD_2 = (1040, 430, 133, 112)
DOT_6 = (1223, 400, 53, 53)         # the upper of the two stacked dots
DOT_7 = (1217, 497, 51, 53)         # the lower one


class SideBySide(unittest.TestCase):
    def test_flag_default_on_and_off(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(rhythm.DOT_SIDE_BY_SIDE_ENV, None)
            self.assertTrue(rhythm.dot_side_by_side_enabled())
        for off in ("0", "false", "no", "off", ""):
            with mock.patch.dict(os.environ, {rhythm.DOT_SIDE_BY_SIDE_ENV: off}):
                self.assertFalse(rhythm.dot_side_by_side_enabled())

    def test_stacked_dots_of_a_chord_are_not_a_double_dot(self):
        """The real pair fails the OFF reading (both kept = double dot) and passes ON (one dot: the one at the head's own place)."""
        both = [("d6", DOT_6), ("d7", DOT_7)]
        kept = rhythm.dots_side_by_side(both, HEAD_2, SPACE)
        self.assertEqual(kept, ["d7"])

    def test_two_dots_in_a_row_are_a_double_dot(self):
        """Unit control (a drawing, not a judged mark): the second dot level with the first and just after it stays."""
        first = (1223, 400, 53, 53)
        second = (1223 + 53 + 40, 400, 53, 53)
        kept = rhythm.dots_side_by_side([("a", first), ("b", second)], HEAD_2, SPACE)
        self.assertEqual(kept, ["a", "b"])

    def test_a_far_dot_in_the_row_is_not_part_of_it(self):
        first = (1223, 400, 53, 53)
        far = (1223 + 53 + 300, 400, 53, 53)            # three spaces on: the next note's dot
        self.assertEqual(rhythm.dots_side_by_side([("a", first), ("b", far)], HEAD_2, SPACE), ["a"])

    def test_a_lone_dot_is_never_dropped(self):
        self.assertEqual(rhythm.dots_side_by_side([("a", DOT_7)], HEAD_2, SPACE), ["a"])


if __name__ == "__main__":
    unittest.main()
