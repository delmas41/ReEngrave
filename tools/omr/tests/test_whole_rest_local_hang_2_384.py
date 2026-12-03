"""ROADMAP 2.384: a whole rest hangs from one of the bar's own lines, wherever on the staff (flag `OMR_WHOLE_REST_HANGS_FROM_LOCAL_LINE`, default ON since 2026-12-02).

Sean 2026-12-02, `out/print/not-notes-2384` tiles 1, 3, 19: three whole rests the decision refused. The numbers below are the three marks' own (page
box, local position, the page-wide lines the old decision measured against), read off the 20261127-night record. Each refusal test carries the
mark it must leave alone, and the flag-off case pins the old reading exactly.
"""

from __future__ import annotations

import os
import unittest

from tools.omr.staged.adjudicators import rhythm
from tools.omr.staged.record import Log, Q, READERS
from tools.omr.tests.test_staged_whole_rest_ink import STAFF, _run, _verdict
from tools.omr.staged import record as R

SP = 15.8


def _mark(log, *, box, pos, bottom_line, head_ink_h=None, plain_position=True, strokes=((9,), (0.9,), ())):
    """One detector notehead box with its local position, on a staff whose PAGE-WIDE lines end at `bottom_line`."""
    log.observe(STAFF, Q.STAFF_LINES, [bottom_line - 4 * SP + i * SP for i in range(5)], reader=READERS.GEOMETRY, frame="page")
    log.observe(STAFF, Q.STAFF_SPACING, SP, reader=READERS.GEOMETRY, frame="page")
    g = R.glyph(0, 0, 0, 0, 1)
    log.observe(g, Q.GLYPH_BOX, ("noteheadBlackInSpace", 7, 7, 999, 999), reader=READERS.DETECTOR, frame="cell:0", score=0.4,
                category="notehead", bbox_page_px=list(box))
    log.observe(g, Q.NOTEHEAD_CLASS, "noteheadBlackInSpace", reader=READERS.DETECTOR, frame="cell:0", score=0.4)
    det = {"residual": 0.4, "rounded": round(pos)} if plain_position else {"residual": 0.4, "rounded": round(pos), "from_head_hole": [1]}
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION, pos, reader=READERS.GEOMETRY, frame="cell:0", **det)
    ids, shares, partial = strokes
    log.observe(g, Q.GLYPH_STROKES, list(ids), reader=READERS.CV_GLYPH_STROKES, frame="page", shares=list(shares), cover_min=0.5,
                **({"partial": [list(x) for x in partial]} if partial else {}))
    if head_ink_h is not None:
        log.observe(g, Q.HEAD_INK, "filled", reader=READERS.CV_HEAD_INK, frame="page", margin=0.06, extent_sp=[1.42, head_ink_h])
    return g


# Sean's three whole rests: page box, position (half-steps from the top line, bar's own grid), page-wide bottom line the old decision used
TILE_19 = dict(box=(1996.42, 441.98, 2019.52, 453.45), pos=8.6, bottom_line=455.1)    # under the bottom line; old step 0.94
TILE_3 = dict(box=(2132.64, 2179.02, 2156.51, 2191.42), pos=6.48, bottom_line=2197.2)   # under the 2nd line from the bottom; old step 1.52
TILE_1 = dict(box=(1123.19, 1627.91, 1146.5, 1641.93), pos=2.4, bottom_line=1678.1)    # box 0.89 sp tall (takes in the line); ink 0.44


class _Flag(unittest.TestCase):
    def setUp(self):
        self._old = {k: os.environ.get(k) for k in (rhythm.WHOLE_REST_LOCAL_HANG_ENV, rhythm.WHOLE_REST_FROM_INK_ENV)}
        os.environ[rhythm.WHOLE_REST_FROM_INK_ENV] = "1"
        os.environ[rhythm.WHOLE_REST_LOCAL_HANG_ENV] = "1"

    def tearDown(self):
        for k, v in self._old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v

    def v(self, ink_h=0.84, **kw):
        log = Log()
        g = _mark(log, head_ink_h=ink_h, **kw)
        return _verdict(_run(log), g)


class TestSeansThreeWholeRests(_Flag):

    def test_tile_19_hangs_under_the_bottom_line(self):
        v = self.v(**TILE_19)
        self.assertIs(v.value, True)
        self.assertEqual(v.detail["witness"], "hangs_from_local_line")

    def test_tile_3_hangs_under_the_second_line_from_the_bottom(self):
        v = self.v(**TILE_3)
        self.assertIs(v.value, True)

    def test_tile_1_a_box_that_takes_in_the_line_is_still_the_rest(self):
        v = self.v(ink_h=0.44, **TILE_1)
        self.assertIs(v.value, True)

    def test_flag_off_is_the_old_reading_exactly(self):
        os.environ[rhythm.WHOLE_REST_LOCAL_HANG_ENV] = "0"
        self.assertEqual(self.v(**TILE_19).reason, "not_where_a_whole_rest_can_hang")
        self.assertEqual(self.v(**TILE_3).reason, "not_where_a_whole_rest_can_hang")
        self.assertEqual(self.v(ink_h=0.44, **TILE_1).reason, "not_rest_shaped")


class TestWhatMustStayANote(_Flag):
    """Each is the near neighbour of a real mark, built from the same box with the one thing a rest lacks."""

    def test_a_stem_on_the_block_is_not_a_rest(self):
        log = Log()
        g = _mark(log, head_ink_h=0.84, **TILE_3)
        log.observe(g, Q.NOTEHEAD_STEM_CROSS_INK, [0.0, 0.9], reader=READERS.CV_NOTEHEAD_STEM_CROSS_INK, frame="page")
        v = _verdict(_run(log), g)
        self.assertIsNot(v.value, True)

    def test_the_beamed_eighth_the_first_replay_lost_stays_a_note(self):
        """Litolff p10 0/7/9/9 (our look: a beamed eighth; the beam counter saw its stem, no `head_stem_reach` row names it): the box is 1.34 x 0.83 sp, its
        top edge on a line, its bottom edge off every line -- the geometry of a hanging block. One page stroke covers 0.65 of it and its stem stroke (22)
        enters it: not alone, so not a rest."""
        box = (1937.3075, 1411.48, 1958.4125, 1424.5525)
        v = self.v(box=box, pos=0.62, bottom_line=1411.48 + 8 * SP / 2 + 2, strokes=((23,), (0.65,), ((22, 0.14),)), ink_h=0.698)
        self.assertIsNot(v.value, True)
        self.assertEqual(v.detail.get("local_hang"), "not_alone")

    def test_the_brahms_fragment_beside_two_other_strokes_stays_a_note(self):
        """Brahms p12 0/10/2/3 (a flat box over the top of a stemmed head): one stroke 0.95 inside it, two others enter it (0.43, 0.195)."""
        box = (1592.71, 2801.28, 1630.7275, 2823.48)
        v = self.v(box=box, pos=4.36, bottom_line=2801.28 + 5 * SP, strokes=((11,), (0.948,), ((15, 0.43), (16, 0.195))), ink_h=0.7)
        self.assertIsNot(v.value, True)

    def test_a_head_standing_in_a_space_is_not_a_rest(self):
        """A black head one space tall in a space: its top and bottom edges both stand on lines (position 5.0, box 1.0 sp tall, 1.3 wide)."""
        box = (1000.0, 2000.0, 1000.0 + 1.3 * SP, 2000.0 + 1.0 * SP)
        v = self.v(box=box, pos=5.0, bottom_line=2000.0 + 4 * SP + 0.5 * SP + 8)
        self.assertIsNot(v.value, True)

    def test_a_head_in_the_space_under_the_staff_is_not_a_rest(self):
        """Brahms p19 style: a head one space tall in the space below the bottom line (position 9.0): its top edge is on the bottom line, its bottom edge
        on the first ledger POSITION -- the five-line staff alone would call that bottom edge 'in the space below' (db 1.0)."""
        box = (1000.0, 2000.0, 1000.0 + 1.2 * SP, 2000.0 + 1.0 * SP)
        v = self.v(box=box, pos=9.0, bottom_line=2000.0 - 0.1 * SP)
        self.assertIsNot(v.value, True)

    def test_the_real_eighth_head_on_a_line_of_2_288_r3_tile_4_stays_a_note(self):
        """Sean 2026-11-10: Brahms p14 [2520,6851,2549,6884], "eighth note", once claimed as a whole rest. Box 1.05 x 1.19 sp, position 7.92 (the
        bottom line): taller than any hanging block, and its top edge is half a space above the line."""
        sp = 27.8
        box = (2520.0, 6851.0, 2549.0, 6884.0)
        log = Log()
        log.observe(STAFF, Q.STAFF_LINES, [6851 + 20 - 3 * sp + i * sp for i in range(5)], reader=READERS.GEOMETRY, frame="page")
        log.observe(STAFF, Q.STAFF_SPACING, sp, reader=READERS.GEOMETRY, frame="page")
        g = R.glyph(0, 0, 0, 0, 1)
        log.observe(g, Q.GLYPH_BOX, ("noteheadBlackOnLine", 7, 7, 999, 999), reader=READERS.DETECTOR, frame="cell:0", score=0.4,
                    category="notehead", bbox_page_px=list(box))
        log.observe(g, Q.NOTEHEAD_CLASS, "noteheadBlackOnLine", reader=READERS.DETECTOR, frame="cell:0", score=0.4)
        log.observe(g, Q.NOTEHEAD_STAFF_POSITION, 7.92, reader=READERS.GEOMETRY, frame="cell:0", residual=0.08, rounded=8)
        log.observe(g, Q.HEAD_INK, "filled", reader=READERS.CV_HEAD_INK, frame="page", margin=0.06, extent_sp=[1.2, 0.9])
        v = _verdict(_run(log), g)
        self.assertIsNot(v.value, True)

    def test_a_flat_box_on_a_line_is_not_a_rest(self):
        """A head ON a line (position 4.0), box 0.7 sp tall: its edges stand mid-space, neither on a line."""
        box = (1000.0, 2000.0, 1000.0 + 1.3 * SP, 2000.0 + 0.7 * SP)
        v = self.v(box=box, pos=4.0, bottom_line=2000.0 + 4.0 * SP)
        self.assertIsNot(v.value, True)

    def test_a_position_the_reader_moved_is_not_asked(self):
        v = self.v(plain_position=False, **TILE_19)
        self.assertEqual(v.reason, "not_where_a_whole_rest_can_hang")

    def test_the_hang_needs_the_ink_read_flag_beside_it(self):
        os.environ[rhythm.WHOLE_REST_FROM_INK_ENV] = "0"
        self.assertEqual(self.v(**TILE_19).reason, "not_where_a_whole_rest_can_hang")

    def test_the_flag_is_on_by_default_and_a_deny_word_turns_it_off(self):
        os.environ.pop(rhythm.WHOLE_REST_LOCAL_HANG_ENV, None)
        self.assertTrue(rhythm.whole_rest_local_hang_enabled())
        os.environ[rhythm.WHOLE_REST_LOCAL_HANG_ENV] = "0"
        self.assertFalse(rhythm.whole_rest_local_hang_enabled())


if __name__ == "__main__":
    unittest.main()
