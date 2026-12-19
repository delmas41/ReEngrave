"""ROADMAP 2.593 r11 -- a box taller than one head says only that the head is somewhere inside it. STAGED, `head_place_ink.head_place`.

Real pixels: Litolff p8, Clarinets bar 24 (`glyph/8/1/2/1/1` and `glyph/8/1/2/1/2`), the pipeline's own page raster. One hollow half note
in the space between the 2nd and 3rd lines (C5), shared by two voices (stem up on its right, stem down on its left), with its sharp in the
same space. The detector boxed it twice: once round the head (1.8 sp tall) and once round the head AND its down-stem (3.95 sp tall).
Before r11 the tall box's place was looked for only within 1.5 steps of the BOX'S MIDDLE (step 5.24 -> steps 4..6): the head's one hole,
at step 2.69, lay outside that window, no reading fitted, and the ink bound gave B4 -- one step under the head and under its own sharp.
"""
import os
import unittest
from unittest import mock

import numpy as np

from tools.omr.staged import head_place_ink as H

HERE = os.path.dirname(os.path.abspath(__file__))
D = np.load(os.path.join(HERE, "data_tall_box_window_2593.npz"))
INK = D["ink"]
LINES = [float(v) for v in D["lines"]]
SP = 16.0
HEAD = [float(v) for v in D["head_box"]]
TALL = [float(v) for v in D["tall_box"]]


def _read(box):
    L = H.local_lines(INK, LINES, SP, (box[0] + box[2]) / 2.0)
    return H.head_place(INK, box[0], box[2], [(box[1], box[3])], L, SP, hollow=True)


class TallBoxLooksAcrossTheWholeBox(unittest.TestCase):
    def test_the_head_box_reads_C5(self):
        self.assertEqual(_read(HEAD).get("place"), [3])

    def test_the_tall_box_reads_the_same_head(self):
        r = _read(TALL)
        self.assertEqual(r.get("place"), [3], r.get("why"))

    def test_RED_the_box_middle_window_reads_a_step_low(self):
        # the old window (box middle +/- 1.5 steps) never sees the head's own hole: the control can fail
        with mock.patch.object(H, "TALL_BOX_WHOLE_WINDOW", False):
            r = _read(TALL)
        self.assertIsNone(r.get("place"))
        self.assertEqual(r.get("candidates"), [[4]])

    def test_never_a_step_outside_the_box(self):
        r = _read(TALL)
        lo, hi = min(p[0][0] for p in r["hyp"]), max(p[0][0] for p in r["hyp"])
        L = LINES; gap = (L[4] - L[0]) / 4.0
        self.assertGreaterEqual(lo, int(np.ceil((TALL[1] - L[0]) / (gap / 2) + 1)) - 1)
        self.assertLessEqual(hi, int(np.floor((TALL[3] - L[0]) / (gap / 2) - 1)) + 1)


if __name__ == "__main__":
    unittest.main()
