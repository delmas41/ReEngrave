"""ROADMAP 2.593 r12 -- the never: where no reading of a head's own ink fits, that ink does not choose the step. STAGED, GATHER ink pass
(`gather._ink_place_as_today`, `head_place_ink.NO_READING_WRITES_AS_TODAY`).

Real pixels: Litolff p8, Clarinets bar 235 in Sean's bar truth (`glyph/8/1/2/7/6`, with the head above it `glyph/8/1/2/7/1` in the same
column), the pipeline's own page raster. His truth: Bb4 (step 4, the middle line). No reading of the column's ink fits; in round 11 the ink only
bounded the head (steps 3, 4, 5, ordered by the centre of the ink in the window) and the first, step 3 (C5), was written -- his right note made
wrong. With the never, the ink place is the place every reader reads today (main's row: 3.56 -> step 4), the refusal riding on it.
"""
import os
import unittest
from unittest import mock

import numpy as np

from tools.omr.staged import gather as G
from tools.omr.staged import head_place_ink as H
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q, READERS

HERE = os.path.dirname(os.path.abspath(__file__))
D = np.load(os.path.join(HERE, "data_no_reading_as_today_2593.npz"))
INK = D["ink"]
LINES = [float(v) for v in D["lines"]]
SP = 16.0
UP = [float(v) for v in D["upper_box"]]
HEAD = [float(v) for v in D["head_box"]]
MAIN_PLACE = 3.56     # main's row for this head on the saved r11 record (`Q.NOTEHEAD_STAFF_POSITION`)
HIS_STEP = 4          # Bb4


def _read():
    xa, xb = min(UP[0], HEAD[0]), max(UP[2], HEAD[2])
    L = H.local_lines(INK, LINES, SP, (xa + xb) / 2.0)
    return H.head_place(INK, xa, xb, [(UP[1], UP[3]), (HEAD[1], HEAD[3])], L, SP, hollow=True)


def _got(r):
    return {"step": None, "why": r["why"], "candidates": r["candidates"][1], "margin": r.get("margin"), "bound": bool(r.get("bound"))}


def _log_with_main_place():
    log = Log()
    g = R.glyph(8, 1, 2, 7, 6)
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION, MAIN_PLACE, reader=READERS.GEOMETRY, frame="cell:7", residual=0.44, rounded=4)
    return log, g


class NoReadingWritesAsToday(unittest.TestCase):
    def test_no_reading_of_this_heads_ink_fits(self):
        r = _read()
        self.assertIsNone(r.get("place"))
        self.assertTrue(r.get("bound"))

    def test_RED_the_ink_bound_would_write_his_right_note_wrong(self):
        # round 11 wrote the bound's first step: C5, not his Bb4 -- the control can fail
        r = _read()
        self.assertNotEqual(r["candidates"][1][0], HIS_STEP)
        log, g = _log_with_main_place()
        with mock.patch.object(H, "NO_READING_WRITES_AS_TODAY", False):
            self.assertFalse(G._ink_place_as_today(log, g, _got(r), MAIN_PLACE))
        self.assertEqual(log.rows(Q.NOTEHEAD_STAFF_POSITION_INK, g), ())

    def test_the_head_stays_on_his_step_written_as_today(self):
        r = _read()
        log, g = _log_with_main_place()
        self.assertTrue(G._ink_place_as_today(log, g, _got(r), MAIN_PLACE))
        row = log.rows(Q.NOTEHEAD_STAFF_POSITION_INK, g)[-1]
        self.assertEqual(int(round(row.value)), HIS_STEP)
        self.assertEqual(row.value, MAIN_PLACE)
        d = row.detail or {}
        self.assertEqual(d.get("head_place_refused"), H.NO_READING_WORDS)
        self.assertEqual(d.get("head_place_ink_steps"), [int(v) for v in r["candidates"][1]])
        # never written as a guess from the ink: no candidates the pitch reader would turn blue
        self.assertNotIn("head_place_candidates", d)

    def test_a_passed_reading_is_not_touched(self):
        log, g = _log_with_main_place()
        self.assertFalse(G._ink_place_as_today(log, g, {"step": 4, "candidates": None, "bound": False}, MAIN_PLACE))
        self.assertFalse(G._ink_place_as_today(log, g, {"step": None, "candidates": [4, 3], "bound": False}, MAIN_PLACE))


if __name__ == "__main__":
    unittest.main()
