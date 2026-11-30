"""ROADMAP 2.373 -- EVERY READER IS TOLD WHAT INK IS ALREADY CLAIMED (STAGED, ADJUDICATE `ink_owner.ask` / `box_on_claimed_ink`, flag `OMR_INK_OWNER_ASKED`;
GATHER `page_ledger.box_page_ink`, decides nothing; GATHER `page_tremolo.own_strokes_by_ink`, flag `OMR_SLASH_OWNS_ITS_INK`).

Rules, as a musician says them:
  * a mark is not made from ink another mark already holds: a box whose own ink (its stem left out) is mostly an earlier claim's ink is that mark's;
  * a spanner (an arc, a hairpin) marks ink, never takes it -- a head under a slur stays;
  * a claim never erases a mark that merely touches it -- a box whose own ink is mostly its own stays;
  * a line the claimant does not own (the head's stem) is neither the box's ink nor the claim's.

Every control is REAL: the box's ink by page stroke and the slash claims' page strokes as Litolff p13 files them (one-page gather on lane-2.373, both
flags on), on Sean's slash sheet (`out/print/small-marks-claim/answers_tremolo_or_note_12.json`, 2026-11-30):
  tile 5 glyph/13/1/6/9/11 "tremolo slash"   tile 6 glyph/13/1/10/11/5 "tremolo slash"   tile 4 glyph/13/1/2/11/7 "half note" (must stay)
"""
from __future__ import annotations

import os
import unittest
from unittest import mock

from tools.omr.staged import ink_owner as IO
from tools.omr.staged import page_ledger as PL

# (page_ink [[page stroke, px, line]], the slash claim's id, its page strokes) -- copied from the record, never drawn
TILE5 = ([[2909, 132, 1], [2878, 125, 0], [2917, 25, 0]], "obs:052092", [2878, 2917])
TILE6 = ([[3491, 160, 1], [3523, 131, 0]], "obs:052106", [3447, 3523])
TILE4 = ([[3459, 96, 0], [3457, 83, 1], [3433, 55, 0], [3502, 55, 0], [3511, 22, 1], [3458, 14, 0], [3524, 14, 0], [3486, 13, 0]],
         "obs:052102", [3407, 3417, 3433, 3502])


def _claim(cid, strokes, owner="tremolo", standing="READ"):
    return {"id": cid, "detail": {"owner": owner, "unit": "page_ink", "standing": standing, "page_strokes": strokes}}


def _ask(tile, owner="tremolo"):
    pi, cid, strokes = tile
    return IO.box_on_claimed_ink(pi, IO.claims_by_page_stroke([_claim(cid, strokes, owner)], own=IO.OWN_KINDS["head"]))


class TestSlashSheet(unittest.TestCase):
    def test_slashes_sean_named_are_the_slashs_ink(self):
        for t in (TILE5, TILE6):
            got = _ask(t)
            self.assertTrue(got["refuse"], got)
            self.assertEqual(got["owner"], "tremolo")
            self.assertEqual(got["claims"], [t[1]])

    def test_the_half_note_stays(self):
        got = _ask(TILE4)
        self.assertFalse(got["refuse"], got)
        self.assertLess(got["share"], IO.MOSTLY)

    def test_the_stem_is_left_out_on_both_sides(self):
        """tile 5's stem (2909, a line no claim holds) is not counted: the box's own ink is the slash's 150 px, all of it held"""
        got = _ask(TILE5)
        self.assertEqual((got["held_px"], got["own_px"]), (150, 150))

    def test_control_can_fail_a_trace_never_takes(self):
        """the same ink under an ARC's claim: the arc marks it, the head stays (a head under a slur)"""
        self.assertIsNone(_ask(TILE5, owner="arc"))
        self.assertIsNone(_ask(TILE5, owner="hairpin"))

    def test_a_heads_own_claim_is_not_another_marks(self):
        self.assertIsNone(_ask(TILE5, owner="head"))

    def test_an_unread_claim_takes_nothing(self):
        pi, cid, strokes = TILE5
        self.assertIsNone(IO.box_on_claimed_ink(pi, IO.claims_by_page_stroke([_claim(cid, strokes, standing="NARROWED")])))

    def test_flag_off_asks_nothing(self):
        with mock.patch.dict(os.environ, {IO.ENV_ASKED: "0"}):
            self.assertIsNone(IO.ask(object(), object()))


class TestBoxPageInk(unittest.TestCase):
    def test_counts_ink_only_by_page_stroke(self):
        import numpy as np

        class _L:
            scale = 1.0
            n_strokes = 2
            raw = np.zeros((10, 10), np.int32)
        L = _L()
        L.raw[2:4, 2:6] = 1          # stroke 0: 8 px
        L.raw[5:9, 4] = 2            # stroke 1: 4 px, a line
        L.raw[0:10, 8] = 3           # a carved barline rule (n + 0 + 1)
        got = PL.box_page_ink((0, 0, 7, 10), L, lines={1})
        self.assertEqual(got, [[0, 8, 0], [1, 4, 1]])
        got = PL.box_page_ink((0, 0, 10, 10), L, lines={1})
        self.assertIn([PL.BARLINE_INK, 10, 1], got)


if __name__ == "__main__":
    unittest.main()
