"""ROADMAP 2.383 r5 -- Sean 2026-12-04, ink-gate sheet tile 6: Litolff p4 `glyph/4/1/1/8/1` "Is a quarter note" was removed with `OMR_INK_GATE_MORE_DECIDERS` ON (reason `claimed_by:rest`).

CAUSE (STAGED ADJUDICATE, `ink_owner._mark_claims` on a rest box, not `rest_cluster_claims`): glyph/4/1/1/8/3 is a detector `restQuarter` box (score 0.37, 12 px x 74 px) laid over the chord's stem
and half of its heads; the page-wide pass read it as a rest, and the head's one page stroke (two touching heads, 23 px wide) had 0.503 of its extent inside that box -- a coin flip at the 0.5 bar.
RULE, as a musician says it: a piece of a rest's stroke is the rest's only where the stroke stands wholly inside the rest's box; a head the box only clips is a note. NEVER a stroke that runs well past the box.

THE ROWS ARE REAL: the saved glyph_box / glyph_strokes / page_mark rows of cell 4/1/1/8 in `data_ink_gate_2_383_r4.json.gz` (cut from the 2026-12-02 night record). The pieces of rests Sean named stay refused.
"""
import unittest
from unittest import mock

from tools.omr.staged import ink_owner as IO
from tools.omr.tests import test_ink_gate_r4_2_383 as R4

TILE6 = ("litolff", "glyph/4/1/1/8/1")


class TileSixStaysANote(unittest.TestCase):
    def test_the_head_a_rest_box_only_clips_is_a_note_ON(self):
        on, got = R4.refused(*TILE6)
        self.assertFalse(on, got)

    def test_the_gate_as_r4_left_it_refused_it_SEEN_FAILING(self):
        with mock.patch.object(IO, "REST_WHOLLY", IO.LETTER_MOSTLY):
            on, got = R4.refused(*TILE6)
        self.assertTrue(on)
        self.assertEqual(got["owner"], "rest")

    def test_the_clipped_share_is_a_coin_flip(self):
        ev = R4.Ev("litolff")
        row = ev.box("glyph/4/1/1/8/3")
        gs = next(x for x in ev.rows(R4.Q.GLYPH_STROKES, subject=row.subject))
        e = next(x for x in gs.detail["page_ink"] if x[0] == 2666)
        self.assertLess(IO.stroke_share_in_box(e, row.detail["bbox_page_px"]), IO.REST_WHOLLY)

    def test_flag_off_asks_nothing(self):
        on, got = R4.refused(*TILE6, more=False)
        self.assertFalse(on)


class NothingElseMoved(unittest.TestCase):
    def test_real_notes_stay_notes(self):
        for plate, g, why in R4.REAL_NOTES:
            on, got = R4.refused(plate, g)
            self.assertFalse(on, (g, why))

    def test_pieces_stay_refused(self):
        for plate, g, owner, why in R4.PIECES:
            on, got = R4.refused(plate, g)
            self.assertTrue(on, (g, why))
            self.assertEqual(got["owner"], owner, (g, why))


if __name__ == "__main__":
    unittest.main()
