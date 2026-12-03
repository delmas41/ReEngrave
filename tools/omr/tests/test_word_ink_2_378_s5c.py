"""ROADMAP 2.378 stage 5c -- the metronome note and the label's claim (part of `OMR_WORD_OWN_INK`).

THE RULES, as a musician says them.
  * A note symbol standing in a line of text, followed by "=" and a number, is part of the metronome mark: the tempo word's own ink, never a note of the staff. NEVER a note of the
    staff, never ink the symbol does not touch, never a beam.
  * An instrument name stands left of the staff; its claim never runs into the bars. NEVER a bar's music.

Every control is cut from the REAL pixels of the marks the first landing run found (Litolff p1 `Allegro con brio (half note) = 108`; Litolff p4 `Fag.` and the half-note chord head of
bar 49 that is Sean's gate_removes_r2_9 tile 2, "a half note"), and each is SEEN FAILING first: the test states what the rule as it was does on the same pixels.
Fixtures: `tools/omr/tests/data_word_ink_2_378_s5.json.gz` (`fag_p4`, stage 5) and `data_word_ink_2_378_s5c.json.gz` (`metronome_p1`, `benchmarks/claim-order-2026-12/stage5c_fixtures.py`).
"""
import gzip
import json
import pathlib
import unittest

import numpy as np

from tools.omr.staged import ink_owner as IO
from tools.omr.staged import word_ink as WI
from tools.omr.staged import word_ink_5c as W5
from tools.omr.tests import test_word_ink_2_378_s5 as S5

FIX5C = pathlib.Path(__file__).resolve().parent / "data_word_ink_2_378_s5c.json.gz"
_C = {}


def _case5c(name):
    if not _C:
        with gzip.open(FIX5C, "rt") as fh:
            _C.update(json.load(fh))
    return _C[name]


def _page_ink(pm):
    """`box_page_ink`'s entries `[id, ink px, flag, x0, y0, x1, y1]` of the window's strokes (the extents the ink-owner gate reads)."""
    out = []
    for i, st in enumerate(pm.strokes):
        bx, by, bw, bh = st.box
        if bx < -1e5:
            continue
        out.append([i, int(pm.masks[i][0].sum()), 0, bx, by, bx + bw, by + bh])
    return out


def _held_by_area(pm, rect):
    row = {"id": "claim", "value": [float(v) for v in rect], "detail": {"owner": "word", "unit": "area", "standing": "READ"}}
    got = IO.area_claims_by_ink(_page_ink(pm), [row])
    return set(got[0]["detail"]["page_strokes"]) if got else set()


class TheLabelsClaimNeverRunsIntoTheBars(unittest.TestCase):
    """Litolff p4, `Fag.`: the OCR rectangle (265, 808, 721, 962) is 456 px wide, the word 71. The claim row kept the rectangle as its value and the ink-owner gate read it: the real
    half-note chord head of bar 49 (tile 2, box 505-531 x 843-860, its stem and ink pieces lie wholly inside) was the label's -- `claimed_by:page_claim`, the head lost from the file."""

    @classmethod
    def setUpClass(cls):
        cls.case = S5._case("fag_p4")
        cls.pm = S5._pm(cls.case)
        cls.rect = cls.case["rect"]
        sp = 15.75
        cls.got = WI.name_letters(cls.pm, cls.rect, sp, notes=S5._notes(cls.case), held_rects=S5._held(cls.case), clip_right=cls.case["staff_start"] - 0.3 * sp)
        cls.own = dict(how="letters_by_ink", page_strokes=cls.got["named"], cut_rect=cls.got["rect"])

    def test_the_ocr_rectangle_holds_the_head_by_ink_and_the_cut_claim_does_not(self):
        heads = self.case["named"]
        ids = {t: S5._on_box(self.pm, b, range(len(self.pm.strokes)), 0.5) for t, b in heads.items()}
        old = _held_by_area(self.pm, self.rect)
        for tile, strokes in ids.items():
            self.assertTrue(strokes, tile)
            self.assertTrue(set(strokes) & old, "%s: SEEN FAILING -- the rectangle claim must hold this head's ink or the control cannot fail" % tile)
        rect, own = W5.filed_rect(self.rect, self.own)
        self.assertEqual(rect, [float(v) for v in self.got["rect"]])
        self.assertEqual(own["ocr_rect"], [float(v) for v in self.rect])          # where the OCR looked stays on the row
        new = _held_by_area(self.pm, rect)
        for tile, strokes in ids.items():
            self.assertFalse(set(strokes) & new, "%s: the label's claim must never run into the bars" % tile)

    def test_the_cut_claim_still_holds_the_letters(self):
        rect, _own = W5.filed_rect(self.rect, self.own)
        held = _held_by_area(self.pm, rect)
        self.assertTrue(held, "the label's own ink is still its claim")
        self.assertTrue(set(self.got["named"]) >= held, "everything the cut claim holds is a letter the row names")

    def test_a_row_that_is_not_a_cut_label_is_filed_as_it_was(self):
        area = [1.0, 2.0, 30.0, 40.0]
        self.assertEqual(W5.filed_rect(area, None), (area, None))
        self.assertEqual(W5.filed_rect(area, {"how": "letters_by_ink", "cut_rect": None})[0], area)
        self.assertEqual(W5.filed_rect(area, {"cut_rect": [1.0, 2.0, 1.2, 40.0]})[0], area)       # a cut that leaves nothing says nothing


class TheMetronomeNoteIsTheTempoMarks(unittest.TestCase):
    """Litolff p1, `Allegro con brio  (half note) = 108`. The letters rule refuses the symbol (a head a stem stands on is a note), so it was written as a blue half note in the bar
    below (a red bar). With the symbol named by the word, the detector's head box is the word's again (`claimed_by:word`), as with the flag OFF."""

    @classmethod
    def setUpClass(cls):
        cls.case = _case5c("metronome_p1")
        cls.pm = S5._pm(cls.case)
        cls.rect = cls.case["rect"]
        cls.note = cls.case["named"]["head"]
        cls.sp = 15.75
        cls.letters = WI.name_letters(cls.pm, cls.rect, cls.sp, notes=S5._notes(cls.case), held_rects=S5._held(cls.case))

    def test_the_letters_rule_alone_leaves_the_symbol_to_the_staff(self):
        symbol = set(self.case["symbol"])
        self.assertFalse(symbol & set(self.letters["named"]), "SEEN FAILING: the letters rule names none of the note symbol")
        refused = {i for v in self.letters["refused"].values() for i in v}
        self.assertTrue(symbol & refused, "the letters rule refused it (a stemmed head / a stem): that is why it was left")

    def test_the_symbol_is_named_with_its_head_and_its_stem(self):
        got = W5.with_metronome_note(self.letters, self.pm, self.note, self.rect, self.sp, held_rects=S5._held(self.case))
        self.assertEqual(set(self.case["symbol"]), set(got["metronome"]))
        for i in self.case["symbol"]:
            self.assertIn(i, got["named"])
            self.assertFalse(any(i in v for v in got["refused"].values()))
        self.assertTrue(set(self.letters["named"]) <= set(got["named"]))              # nothing the letters rule named is taken back

    def test_never_ink_the_symbol_does_not_touch(self):
        mm = W5.metronome_note_ink(self.pm, self.note, self.rect, self.sp)
        self.assertEqual(set(mm["named"]), set(self.case["symbol"]))
        for i in self.case["not_symbol"]:                                              # the staff's own ink near the symbol (the bar's notes, the staff lines)
            self.assertNotIn(i, mm["named"])

    def test_a_word_with_no_metronome_note_is_unchanged(self):
        self.assertIs(W5.with_metronome_note(self.letters, self.pm, None, self.rect, self.sp), self.letters)

    def test_never_a_stroke_another_word_already_holds(self):
        held = {self.case["symbol"][0]: "direction_word"}
        mm = W5.metronome_note_ink(self.pm, self.note, self.rect, self.sp, held_strokes=held)
        self.assertNotIn(self.case["symbol"][0], mm["named"])

    def test_never_a_beam(self):
        """A real beamed pair of eighths from the same page, handed as if it were a metronome note: the symbol is the head and its stem, never the beam."""
        b = _case5c("beamed_p1")
        pm = S5._pm(b)
        mm = W5.metronome_note_ink(pm, b["head_box"], b["rect"], 15.75)
        self.assertTrue(mm["named"], "the head and its stem")
        self.assertNotIn(b["beam"], mm["named"])
        self.assertIn(b["beam"], mm["refused"].get("bigger_than_a_letter_and_no_stem", []))


if __name__ == "__main__":
    unittest.main()
