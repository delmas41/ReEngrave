"""ROADMAP 2.378 stage 5d -- a word claims the paper its letters stand on (part of `OMR_WORD_OWN_INK`).

THE RULE, as a musician says it: a word claims the paper its letters stand on, never the notes beside it. NEVER the OCR rectangle: a word that names no letter claims no paper.

The control is cut from the REAL pixels of the case the landing run found: Litolff p8, system 0, staff 5, bar 119 (part P8), `sempre piu p`. The sharped half note at 1817-1842 x 1254-1271
(Sean's tile 3 of the stage-5 sheet, "a half note") stands above the words; the OCR rectangle [1613,1247,1871,1330] runs over it, and the ink-owner gate
(`ink_owner.area_claims_by_ink`, fenced) reads a word row's `value` as that rectangle: `claimed_by:page_claim`, the note lost from the file. Fixture: `data_word_ink_2_378_s5.json.gz`
(`sempre_p8`); the metronome and `Fag.` controls use stage 5c's.
"""
import unittest
from types import SimpleNamespace as NS

import numpy as np

from tools.omr.staged import word_ink as WI
from tools.omr.staged import word_ink_5c as W5
from tools.omr.tests import test_word_ink_2_378_s5 as S5
from tools.omr.tests import test_word_ink_2_378_s5c as S5C


class TheWordClaimsItsLettersNotTheNotesBeside(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = S5._case("sempre_p8")
        cls.pm = S5._pm(cls.case)
        cls.rect = cls.case["rect"]
        cls.got = WI.name_letters(cls.pm, cls.rect, 15.75, notes=S5._notes(cls.case), held_rects=S5._held(cls.case))
        cls.own = dict(how="letters_by_ink", page_strokes=cls.got["named"], cut_rect=None)

    def test_the_ocr_rectangle_holds_the_half_note_by_ink_and_the_filed_area_does_not(self):
        heads = self.case["named"]                                   # tile3 is the lost head of bar 119; tile7 is the same word's other note
        ids = {t: S5._on_box(self.pm, b, range(len(self.pm.strokes)), 0.5) for t, b in heads.items()}
        old = S5C._held_by_area(self.pm, self.rect)
        for tile, strokes in ids.items():
            self.assertTrue(strokes, tile)
            self.assertTrue(set(strokes) & old, "%s: SEEN FAILING -- the OCR rectangle must hold this head's ink or the control cannot fail" % tile)
        area, own = W5.filed_area(self.rect, self.own, self.pm)
        new = S5C._held_by_area(self.pm, area)
        for tile, strokes in ids.items():
            self.assertFalse(set(strokes) & new, "%s: the word's claim must never hold the notes beside it" % tile)

    def test_the_filed_area_holds_every_letter_and_only_letters(self):
        area, own = W5.filed_area(self.rect, self.own, self.pm)
        self.assertEqual(S5C._held_by_area(self.pm, area), set(self.got["named"]))
        self.assertEqual(own["ocr_rect"], [float(v) for v in self.rect])           # where the OCR looked stays on the row
        self.assertEqual(len(own["line_rects"]), 1)                                # `sempre piu p` is one printed line
        self.assertEqual(own["line_rects"][0], area)
        self.assertLess((area[2] - area[0]) * (area[3] - area[1]), (self.rect[2] - self.rect[0]) * (self.rect[3] - self.rect[1]))

    def test_the_filed_area_is_the_tight_bounds_of_the_named_ink(self):
        area, _own = W5.filed_area(self.rect, self.own, self.pm)
        b = WI._boxes(self.pm)[self.got["named"]]
        self.assertEqual(area, [float(b[:, 0].min()), float(b[:, 1].min()), float(b[:, 2].max()), float(b[:, 3].max())])
        self.assertTrue(self.rect[1] < area[1], "the rectangle's top (the note's ledger and stem) is not the word's paper")


class ALineIsARunOfLettersWhoseHeightsOverlap(unittest.TestCase):
    """Mechanism: two copies of the real `sempre piu p` letters, one 60 px below the other, are two printed lines; the claim's value is both, `line_rects` each."""

    def test_two_lines(self):
        case = S5._case("sempre_p8")
        pm = S5._pm(case)
        got = WI.name_letters(pm, case["rect"], 15.75, notes=S5._notes(case), held_rects=S5._held(case))
        n = len(pm.strokes)
        strokes = list(pm.strokes) + [NS(box=(pm.strokes[i].box[0], pm.strokes[i].box[1] + 60.0, pm.strokes[i].box[2], pm.strokes[i].box[3])) for i in got["named"]]
        pm2 = NS(strokes=strokes, masks=pm.masks, scale=pm.scale, sp=pm.sp)
        area, own = W5.filed_area(case["rect"], dict(how="letters_by_ink", page_strokes=got["named"] + list(range(n, n + len(got["named"])))), pm2)
        self.assertEqual(len(own["line_rects"]), 2)
        top, bottom = own["line_rects"]
        self.assertAlmostEqual(bottom[1] - top[1], 60.0, delta=1e-6)
        self.assertEqual(area, [top[0], top[1], top[2], bottom[3]])


class AWordWithNoLettersClaimsNoPaper(unittest.TestCase):
    """Real pixels again: the OCR rectangle of `sempre piu p` with NO letter named (what a second detection of the same ink gets, the first having held it) must not fall back to the rectangle."""

    def test_no_letters_files_a_box_that_holds_nothing_and_never_the_ocr_rectangle(self):
        case = S5._case("sempre_p8")
        pm = S5._pm(case)
        area, own = W5.filed_area(case["rect"], dict(how="letters_by_ink", page_strokes=[], refused={"held_by_word": [2371]}), pm)
        self.assertNotEqual(area, [float(v) for v in case["rect"]])
        self.assertLessEqual(area[2] - area[0], W5.NO_LETTERS_BOX_PX + 1e-9)
        self.assertEqual(S5C._held_by_area(pm, area), set())
        self.assertTrue(own["no_letters"])
        self.assertEqual(own["ocr_rect"], [float(v) for v in case["rect"]])
        self.assertEqual(own["refused"], {"held_by_word": [2371]})                 # what the row said stays
        cx, cy = (case["rect"][0] + case["rect"][2]) / 2.0, (case["rect"][1] + case["rect"][3]) / 2.0
        self.assertEqual((area[0] + area[2]) / 2.0, cx)
        self.assertEqual((area[1] + area[3]) / 2.0, cy)

    def test_a_row_that_does_not_name_by_ink_is_filed_as_it_was(self):
        area = [1.0, 2.0, 30.0, 40.0]
        self.assertEqual(W5.filed_area(area, None, None), (area, None))
        own = {"how": "something_else", "page_strokes": [1]}
        self.assertEqual(W5.filed_area(area, own, None), (area, own))


class TheOtherWordsStillWork(unittest.TestCase):
    def test_the_instrument_name_is_still_never_a_bars_music(self):
        case = S5._case("fag_p4")
        pm = S5._pm(case)
        sp = 15.75
        got = WI.name_letters(pm, case["rect"], sp, notes=S5._notes(case), held_rects=S5._held(case), clip_right=case["staff_start"] - 0.3 * sp)
        area, own = W5.filed_area(case["rect"], dict(how="letters_by_ink", page_strokes=got["named"], cut_rect=got["rect"]), pm)
        held = S5C._held_by_area(pm, area)
        self.assertEqual(held, set(got["named"]))
        for tile, box in case["named"].items():
            ids = S5._on_box(pm, box, range(len(pm.strokes)), 0.5)
            self.assertFalse(set(ids) & held, tile)

    def test_the_metronome_symbol_is_part_of_its_words_area(self):
        case = S5C._case5c("metronome_p1")
        pm = S5._pm(case)
        letters = WI.name_letters(pm, case["rect"], 15.75, notes=S5._notes(case), held_rects=S5._held(case))
        got = W5.with_metronome_note(letters, pm, case["named"]["head"], case["rect"], 15.75, held_rects=S5._held(case))
        area, own = W5.filed_area(case["rect"], dict(how="letters_by_ink", page_strokes=got["named"], cut_rect=None, metronome_note_ink=got["metronome"]), pm)
        held = S5C._held_by_area(pm, area)
        for i in case["symbol"]:
            self.assertIn(i, held, "the metronome symbol's stroke %d stands inside the word's area" % i)
        self.assertEqual(held, set(got["named"]))
        for i in case["not_symbol"]:
            self.assertNotIn(i, held)


if __name__ == "__main__":
    unittest.main()
