"""ROADMAP 2.593 r13 -- where a passed reading of a head's own ink and the place every other reader reads (main's, today) fall on different
steps, the head is a guess: written at the INK's step, blue, carrying both steps (the ink's first). STAGED, GATHER ink pass
(`gather._ink_box_disagree`) -> ADJUDICATE `consequences.restate_pitch` -> EXPORT `export.stacked_upper_guess_of`.

The case: Litolff p4 Horn bar 94 (`glyph/4/0/4/11/7`), Sean's bar truth E5 (treble, step 1). The pipeline's own rows on the saved round-11
record: main's place 1.26 (step 1, E5, right) and a passed ink reading at step 2 (D5): round 12 wrote D5 plain -- his right note made wrong
and unmarked. The values are the record's own, not a drawing; the head's pixels could not be cut in the pipeline's frame this round.
"""
import unittest
from unittest import mock

from tools.omr.staged import consequences, export
from tools.omr.staged import gather as G
from tools.omr.staged import head_place_ink as H
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q, READERS

MAIN_PLACE = 1.26     # `Q.NOTEHEAD_STAFF_POSITION` for glyph/4/0/4/11/7 on the saved r11 record
INK_STEP = 2          # its passed ink reading (`head_place_from_ink`)


def _pitch(extra):
    log = Log()
    g = R.glyph(4, 0, 4, 11, 7)
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION, MAIN_PLACE, reader=READERS.GEOMETRY, frame="cell:11", residual=0.26, rounded=1)
    ink = {"head_place_from_ink": INK_STEP, "detector_position_float": MAIN_PLACE}
    ink.update(extra(log, g))
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION_INK, float(INK_STEP), reader=READERS.GEOMETRY, frame="cell:11", residual=0.0, rounded=INK_STEP, **ink)
    staff = R.staff(4, 0, 4)
    cv = consequences._verdict(log, staff, Q.CLEF, "treble", decider="t", reason="t", basis=())
    log.freeze()
    with mock.patch.dict("os.environ", {"OMR_HEAD_PLACE_FROM_INK": "1"}):
        out = consequences.restate_pitch(log, staff, cv)
    rec = export.Record({"record": {"observations": [], "abstentions": [], "verdicts": log.to_json()["verdicts"]}})
    return out[0], export.stacked_upper_guess_of(rec, g.to_key())


class InkAndBoxDisagree(unittest.TestCase):
    def test_written_blue_at_the_inks_step_carrying_both(self):
        v, guess = _pitch(lambda log, g: G._ink_box_disagree(log, g, INK_STEP))
        self.assertEqual(v.value, "D5")                                    # the ink's step is the answer...
        self.assertEqual([c.value for c in v.candidates], ["D5", "E5"])    # ...his E5 (the box's step) rides beside it
        self.assertEqual(v.reason, H.DISAGREE_PITCH_REASON)
        self.assertEqual(guess["rule"], H.DISAGREE_REASON)                 # written blue, saying why

    def test_RED_round_12_wrote_it_plain(self):
        # the control can fail: without the rule the passed reading is written plain, no candidates
        with mock.patch.object(H, "INK_BOX_DISAGREE_GUESSED", False):
            v, guess = _pitch(lambda log, g: G._ink_box_disagree(log, g, INK_STEP))
        self.assertEqual(v.value, "D5")
        self.assertIsNone(guess)

    def test_agreeing_steps_stay_plain(self):
        log = Log(); g = R.glyph(4, 0, 4, 11, 7)
        log.observe(g, Q.NOTEHEAD_STAFF_POSITION, 2.1, reader=READERS.GEOMETRY, frame="cell:11")
        self.assertEqual(G._ink_box_disagree(log, g, 2), {})


if __name__ == "__main__":
    unittest.main()
