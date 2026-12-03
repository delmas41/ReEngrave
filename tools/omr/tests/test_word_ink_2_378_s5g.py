"""ROADMAP 2.378 stage 5g -- an instrument name stands left of where MOST of the system's staves start, not of the one that starts leftmost (part of `OMR_WORD_OWN_INK`, no flag).

THE RULE, as a musician says it: an instrument name stands left of the staves; its letters are every letter of the name up to where the system's staves start -- the `g` and the full
stop of `Fag.` included -- and one staff whose lines were found a little early or late decides nothing. NEVER a bar's music. (The cut used to be the LEFTMOST staff start of the
system, less a third of a space; one staff of Brahms p5 system 1 starts at 537, 100 px left of the other thirteen, so the cut fell through the `g` of `Fag.`, its ink was no letter's,
and the word's tight claim left it unread paper that the page arc binder took for a note standing left of an arc's end -- a slur across the line break lost its start.)

The control is cut from the REAL ink of the case (`benchmarks/claim-order-2026-12/stage5g_fixtures.py` -> `data_word_ink_2_378_s5g.json.gz`), and is SEEN FAILING first: the first
test states what the cut as it was does on the same strokes. The second real case is the opposite one the cut must not break: Litolff p4 system 0, where two staves start LATE.
"""
import gzip
import json
import pathlib
import unittest

from tools.omr.staged import word_ink as WI
from tools.omr.staged import word_ink_5c as W5
from tools.omr.tests import test_word_ink_2_378_s5 as S5

FIX = pathlib.Path(__file__).resolve().parent / "data_word_ink_2_378_s5g.json.gz"
_C = {}

#: the x each staff of Litolff p4 system 0 starts at, as the landing run's record holds them (`staff_extent`): staves 0 and 3 (Fl., Fag.) start late
LITOLFF_P4_SYS0_STARTS = (1133, 341, 342, 1103, 344, 346, 347, 348, 349, 350, 351)


def _case():
    if not _C:
        with gzip.open(FIX, "rt") as fh:
            _C.update(json.load(fh))
    return _C["fag_p5"]


#: the strokes of `g` and the full stop of `Fag.` (Brahms p5 page-stroke ordinals; 387 is the blob inside the `g`'s bowl, the one the page arc binder met as unread ink)
THE_G = (361, 366, 377, 387)


class TheCutIsWhereMostStavesStart(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = _case()
        cls.pm = S5._pm(cls.case)
        cls.rect = cls.case["rect"]
        cls.sp = float(cls.case["sp"])
        cls.notes = S5._notes(cls.case)
        cls.held = S5._held(cls.case)
        cls.starts = [x for x, _l in cls.case["staves"]]

    def _named(self, clip):
        return WI.name_letters(self.pm, self.rect, self.sp, notes=self.notes, held_rects=self.held, clip_right=clip)

    def test_the_old_cut_the_leftmost_start_falls_through_the_g(self):
        old = min(self.starts) - 0.3 * self.sp
        self.assertAlmostEqual(old, 528.75, places=2)
        got = self._named(old)
        self.assertTrue(set(THE_G).isdisjoint(got["named"]), "the old cut names none of the g's strokes: %s" % got["named"])
        self.assertTrue(set(THE_G).isdisjoint(sum(got["refused"].values(), [])), "and does not even look at them (they start right of the cut)")

    def test_the_cut_where_most_staves_start_names_every_letter(self):
        clip = W5.label_clip(self.starts, self.sp)
        self.assertGreater(clip, 590.0)
        got = self._named(clip)
        self.assertTrue(set(THE_G) <= set(got["named"]), "named %s refused %s" % (got["named"], got["refused"]))
        area, _own = W5.letters_area(self.pm, got["named"])
        for i in THE_G:                                   # the filed claim holds the g's own ink
            x, y, w, h = self.pm.strokes[i].box
            self.assertTrue(area[0] <= x and x + w <= area[2] and area[1] <= y and y + h <= area[3], (i, area))

    def test_the_next_label_of_the_system_K_Fag_names_its_last_blob_too(self):
        """`K-Fag.` (same system, rectangle 404-607): stroke 442 (x 569-591) stood right of the old cut and was freed the same way (the second unread blob of the page)."""
        r2 = self.case["rect2"]
        old = WI.name_letters(self.pm, r2, self.sp, notes=self.notes, held_rects=self.held, clip_right=min(self.starts) - 0.3 * self.sp)
        new = WI.name_letters(self.pm, r2, self.sp, notes=self.notes, held_rects=self.held, clip_right=W5.label_clip(self.starts, self.sp))
        self.assertNotIn(442, old["named"])
        self.assertIn(442, new["named"], "named %s refused %s" % (new["named"], new["refused"]))

    def test_never_a_bars_music_the_letters_all_stand_left_of_the_cut(self):
        clip = W5.label_clip(self.starts, self.sp)
        for i in self._named(clip)["named"]:
            x, y, w, h = self.pm.strokes[i].box
            self.assertLessEqual(x + w, clip + 1.0, i)

    def test_two_staves_that_start_late_decide_nothing_the_fag_rectangle_is_still_cut_at_bar_one(self):
        """Litolff p4 system 0, `Fag.` (OCR rectangle 265-721, the stage-5c case: the real chord head of bar 49 lies inside it): the cut stays where the page's staves start."""
        clip = W5.label_clip(LITOLFF_P4_SYS0_STARTS, 27.5)
        self.assertAlmostEqual(clip, 348 - 0.3 * 27.5, places=2)
        self.assertLess(clip, 721.0)
        self.assertLess(clip, 400.0)

    def test_few_staves_and_no_staves(self):
        self.assertAlmostEqual(W5.label_clip([700.0, 650.0], 27.5), 650.0 - 8.25, places=6)           # fewer than three: the leftmost, as it was
        self.assertAlmostEqual(W5.label_clip([650.0], 27.5), 650.0 - 8.25, places=6)
        self.assertIsNone(W5.label_clip([], 27.5))


if __name__ == "__main__":
    unittest.main()
