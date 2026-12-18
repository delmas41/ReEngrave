"""ROADMAP 2.593 r13 -- where a passed reading of a head's own ink and the place every other reader reads (main's, today) fall on different
steps, the head is a guess: written at the INK's step, blue, carrying both steps (the ink's first). STAGED, GATHER ink pass
(`gather._ink_box_disagree`) -> ADJUDICATE `consequences.restate_pitch` -> EXPORT `export.stacked_upper_guess_of`.

The case, real pixels: Litolff p4 Horn bar 94 (`glyph/4/0/4/11/7`), Sean's bar truth E5 (treble, step 1). The crop is the pipeline's own
page raster (`pipeline.prepare_pages(...).page.binary == 0`) and the lines are the cell's own lines at the head's column (1005, 1021, 1036.5,
1052.5, 1068 page px) -- not the staff-wide `staff_lines` row, which was fitted at the system's left end and sits one space lower here on a
tilted staff (the frame mismatch of round 13's first try). The head's box (`glyph_box`, page px) says where to look; its ink reads step 2
(D5), one reading fitting; main's place for the same head is 1.26 (step 1, E5, his note). Round 12 wrote D5 plain.
"""
import os
import unittest
from unittest import mock

import numpy as np

from tools.omr.staged import consequences, export
from tools.omr.staged import gather as G
from tools.omr.staged import head_place_ink as H
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q, READERS

HERE = os.path.dirname(os.path.abspath(__file__))
D = np.load(os.path.join(HERE, "data_ink_box_disagree_2593.npz"))
INK = D["ink"]
LINES = [float(v) for v in D["lines"]]
SP = (LINES[4] - LINES[0]) / 4.0
BOXES = [[float(v) for v in D[k]] for k in ("head_box", "twin_box", "low_box")]
MAIN_PLACE = 1.26     # `Q.NOTEHEAD_STAFF_POSITION` for glyph/4/0/4/11/7 on the saved round-11 record (step 1, E5: his note)
HIS_STEP = 1


def _ink_reading():
    """The head's step read from its own pixels, the way `gather._head_places_from_ink` reads it."""
    steps = [((b[1] + b[3]) / 2.0 - LINES[0]) / (SP / 2.0) for b in BOXES]
    groups = H.columns(BOXES, SP, inside=[-1.5 < v < 9.5 for v in steps])
    col, others = groups[0]
    key = tuple(sorted(col))
    xa = min(BOXES[j][0] for j in col); xb = max(BOXES[j][2] for j in col)
    L = H.local_lines(INK, LINES, SP, (xa + xb) / 2.0)
    r = H.head_place(INK, xa, xb, [(BOXES[j][1], BOXES[j][3]) for j in key], L, SP, others=[BOXES[j] for j in others], hollow=False)
    return r, key.index(0), steps[0]


def _pitch(ink_step, extra):
    log = Log()
    g = R.glyph(4, 0, 4, 11, 7)
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION, MAIN_PLACE, reader=READERS.GEOMETRY, frame="cell:11", residual=0.26, rounded=1)
    ink = {"head_place_from_ink": ink_step, "detector_position_float": MAIN_PLACE}
    ink.update(extra(log, g))
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION_INK, float(ink_step), reader=READERS.GEOMETRY, frame="cell:11", residual=0.0, rounded=ink_step, **ink)
    staff = R.staff(4, 0, 4)
    cv = consequences._verdict(log, staff, Q.CLEF, "treble", decider="t", reason="t", basis=())
    log.freeze()
    with mock.patch.dict("os.environ", {"OMR_HEAD_PLACE_FROM_INK": "1"}):
        out = consequences.restate_pitch(log, staff, cv)
    rec = export.Record({"record": {"observations": [], "abstentions": [], "verdicts": log.to_json()["verdicts"]}})
    return out[0], export.stacked_upper_guess_of(rec, g.to_key())


class InkAndBoxDisagree(unittest.TestCase):
    def test_the_pixels_pass_a_reading_a_step_from_the_box(self):
        r, at, box_step = _ink_reading()
        self.assertIsNotNone(r.get("place"))                # one reading fits: a passed reading, not a guess of its own
        self.assertEqual(r["place"][at], 2)                 # D5 from the ink
        self.assertEqual(int(round(box_step)), HIS_STEP)    # the box, in the same frame, says step 1 (main's 1.26)

    def test_written_blue_at_the_inks_step_carrying_both(self):
        r, at, _ = _ink_reading()
        step = int(r["place"][at])
        v, guess = _pitch(step, lambda log, g: G._ink_box_disagree(log, g, step))
        self.assertEqual(v.value, "D5")                                    # the ink's step is the answer...
        self.assertEqual([c.value for c in v.candidates], ["D5", "E5"])    # ...his E5 (the box's step) rides beside it
        self.assertEqual(v.reason, H.DISAGREE_PITCH_REASON)
        self.assertEqual(guess["rule"], H.DISAGREE_REASON)                 # written blue, saying why

    def test_RED_round_12_wrote_it_plain(self):
        # the control can fail: without the rule the passed reading is written plain, no candidates
        r, at, _ = _ink_reading()
        step = int(r["place"][at])
        with mock.patch.object(H, "INK_BOX_DISAGREE_GUESSED", False):
            v, guess = _pitch(step, lambda log, g: G._ink_box_disagree(log, g, step))
        self.assertEqual(v.value, "D5")
        self.assertIsNone(guess)

    def test_agreeing_steps_stay_plain(self):
        log = Log(); g = R.glyph(4, 0, 4, 11, 7)
        log.observe(g, Q.NOTEHEAD_STAFF_POSITION, 2.1, reader=READERS.GEOMETRY, frame="cell:11")
        self.assertEqual(G._ink_box_disagree(log, g, 2), {})


if __name__ == "__main__":
    unittest.main()
