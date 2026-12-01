"""ROADMAP 2.373 r2 -- a stemless black head that is nothing but the ball of a rest's own ink is that rest's ball, BY INK (never by box overlap).

Sean 2026-11-30, `out/print/claimed-ink/answers_gate_removes.json` tile 24: Litolff p13 glyph/13/0/0/5/9, "part of an eighth note rest" -- the RIGHT rest, which
the gate removed because a black-head box (glyph/13/0/0/5/6, conf 0.49, a quarter C5 in the file) stood on its ball and its head claim held the ball.
Rows copied from the one-page gather of Litolff p13 (lane-2.373-r2 tree, both flags on); the two boxes share 0.61 of the smaller by box, under the
0.8 floor of the box rule, so by box they were not twins.
"""
from __future__ import annotations

import unittest

from tools.omr.staged import ink_owner as IO

# page_ink [[page stroke, px, line, x0, y0, x1, y1]] as `page_ledger.box_page_ink` files it
HEAD6 = [[1815, 174, 0, 1240.0, 427.0, 1252.0, 448.0], [1830, 45, 1, 1253.0, 437.0, 1258.0, 465.0], [1845, 28, 0, 1259.0, 427.0, 1263.0, 450.0]]
REST9 = [[1830, 115, 1, 1253.0, 437.0, 1258.0, 465.0], [1815, 105, 0, 1240.0, 427.0, 1252.0, 448.0], [1845, 71, 0, 1259.0, 427.0, 1263.0, 450.0]]
# Sean's tile 22 of the same sheet's earlier round (Litolff p4 stem boxed as a quarter rest over a chord): the real heads' ink, the box's ink
T22_BOX = [[3608, 253, 1], [3603, 239, 0], [-1, 163, 1], [3607, 78, 0], [3598, 35, 0], [3642, 34, 0]]
T22_HEAD_A = [[3598, 293, 0], [3607, 93, 0], [3641, 20, 0]]


class TestRestTwinByInk(unittest.TestCase):
    def test_tile24_the_heads_ink_is_the_rests(self):
        self.assertTrue(IO.inside_ink_of(HEAD6, REST9))

    def test_control_it_can_fail_a_head_with_ink_the_rest_does_not_hold(self):
        self.assertFalse(IO.inside_ink_of(T22_HEAD_A, T22_BOX))          # stroke 3641 is the head's alone

    def test_control_the_rest_is_not_inside_the_head(self):
        """the rest holds a stroke (1845, 71 px) beyond the head's blob: the other direction is no twin"""
        head_blob_only = [[1815, 174, 0]]
        self.assertFalse(IO.inside_ink_of(REST9, head_blob_only))

    def test_a_box_with_no_ink_of_its_own_is_nothing(self):
        self.assertFalse(IO.inside_ink_of([[1830, 45, 1]], REST9))
        self.assertFalse(IO.inside_ink_of([], REST9))


if __name__ == "__main__":
    unittest.main()
