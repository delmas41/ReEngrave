"""ROADMAP 2.373 r2 -- A CLAIM MUST BE RIGHT BEFORE IT IS OBEYED, by ink: a head claim whose member head owns nothing but the asking rest's own ink is not obeyed.

Sean 2026-11-30, `out/print/claimed-ink/answers_gate_removes.json` tile 24: Litolff p13 glyph/13/0/0/5/9, "part of an eighth note rest" -- the RIGHT rest, which
the gate removed because a black-head box (glyph/13/0/0/5/6, conf 0.49) stood on its ball and its head claim held the ball. Rows copied from the one-page gather
of Litolff p13 (lane-2.373-r2 tree, both flags on). The two boxes share 0.61 of the smaller by box, so the box rule of 2.142 (0.8) never saw a twin; the ink
rule: every page stroke of the rest's own ink is a page stroke of the head's own ink.

NEVER (the control that can fail, first form of this work): a head REFUSED as a rest's twin removed REAL notes (Brahms p19: a black head, its 7-space stem and
dot, under a false restQuarter box). The rule therefore only sets a CLAIM aside (the rest stays, as it does with the gate off); it refuses no head.
"""
from __future__ import annotations

import unittest

from tools.omr.staged import ink_owner as IO

# page_ink [[page stroke, px, line, x0, y0, x1, y1]] as `page_ledger.box_page_ink` files it
HEAD6 = [[1815, 174, 0, 1240.0, 427.0, 1252.0, 448.0], [1830, 45, 1, 1253.0, 437.0, 1258.0, 465.0], [1845, 28, 0, 1259.0, 427.0, 1263.0, 450.0]]
REST9 = [[1830, 115, 1, 1253.0, 437.0, 1258.0, 465.0], [1815, 105, 0, 1240.0, 427.0, 1252.0, 448.0], [1845, 71, 0, 1259.0, 427.0, 1263.0, 450.0]]
HEAD_CLAIM = {"id": "obs:066367", "detail": {"owner": "head", "unit": "page_ink", "standing": "READ", "page_strokes": [1815], "members": ["glyph/13/0/0/5/6"]}}
# tile 22 of Sean's whole-rest-or-note sheet (Litolff p4 stem boxed as a quarter rest over a chord): the box's ink, its real heads' ink
T22_BOX = [[3608, 253, 1], [3603, 239, 0], [-1, 163, 1], [3607, 78, 0], [3598, 35, 0], [3642, 34, 0]]
T22_HEAD_A = [[3598, 293, 0], [3607, 93, 0], [3641, 20, 0]]
T22_HEAD_B = [[3603, 317, 0], [3607, 18, 0]]


class TestAClaimByInk(unittest.TestCase):
    def test_tile24_the_heads_ink_is_the_rests(self):
        self.assertTrue(IO.inside_ink_of(REST9, HEAD6))

    def test_tile24_the_head_claim_is_not_obeyed_against_the_rest(self):
        why = IO.claim_not_obeyed(["glyph/13/0/0/5/6"], REST9, {"glyph/13/0/0/5/6": HEAD6}, set(), [1815])
        self.assertEqual(why, "twin_reading_by_ink")

    def test_control_it_can_fail_tile22_stays_held(self):
        """the stem boxed as a rest has ink (3603, a second head's) that neither real head's ink contains: both claims obeyed"""
        for m, pi, cs in (("glyph/4/1/0/12/0", T22_HEAD_A, [3598, 3607]), ("glyph/4/1/0/12/13", T22_HEAD_B, [3603])):
            self.assertIsNone(IO.claim_not_obeyed([m], T22_BOX, {m: pi}, set(), cs), m)

    def test_a_box_with_no_ink_of_its_own_is_nothing(self):
        self.assertFalse(IO.inside_ink_of([[1830, 45, 1]], HEAD6))
        self.assertFalse(IO.inside_ink_of([], HEAD6))


if __name__ == "__main__":
    unittest.main()
