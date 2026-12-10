"""ROADMAP 2.392 ROUND 2 -- a dynamic's letters are named by ink, and nothing that is a note or a sign beside it is taken (flag `OMR_DYNAMIC_CLAIMS_EVERY_LETTER`, default OFF; STAGED GATHER).

THE RULE, as a musician says it: a dynamic is its letters. A sign that stands beside the f -- a natural whose foot the f's hook touches -- is the sign's, not the letter's.
NEVER: ink that lies in an accidental's box; a notehead whose stem meets its ink (by pixels, not only by a `touches` row: 2.401 r2).

CAUSE of the round-1 natural (page read 2026-12-10, `out/lane-report/2392r2`, Litolff p13 `13/1/9/8`): the dynamic's rectangle covers the lower half of a real natural sign
(detector `accidentalNatural` 0.49, ink stroke 2271) welded to the foot of the f's hook; round 1 named every stroke the rectangle holds and grew from them, so the natural became the
letters' and the notehead/accidental readers lost it (the accidental -1, three notes' pitches turned plain). The old claim spared it (the accidental's box is a DYNAMIC_SPARES family).
CONTROLS FROM THE REAL MARKS (`data_dynamic_ink_2_392_r2.json.gz`, cut by `benchmarks/dynamic-claims-every-letter-2026-12/make_fixture_r2.py` from the 2026-12-10 gathered record):
  l13_natural  the natural of Litolff p13 system 1: SEEN FAILING (named with no keep box), then kept.
  b2_hook_tip  Brahms p2: the hook of the ff under a down stem. NOT a fix: it records that the hook is refused to the note (`notehead_with_a_stem`), as the page rule says; whether the box on
               it is a head is the notehead reader's (FINDINGS 2.392 r2).
  piu_p7       2.401 r2's real pixels: round 1 left `head_by_ink` out of the dynamic's path, so a head whose stem meets it by pixels only was named; now passed through.
"""
import gzip
import json
import pathlib
import unittest
from types import SimpleNamespace as NS

import numpy as np

from tools.omr.staged import dynamic_ink as DI
from tools.omr.staged import word_ink as WI
from tools.omr.tests import test_dynamic_ink_2_392 as T1
from tools.omr.tests import test_word_ink_2_378_s5 as S5

FIX = pathlib.Path(__file__).with_name("data_dynamic_ink_2_392_r2.json.gz")
with gzip.open(FIX, "rt") as _fh:
    CASES = json.load(_fh)

NATURAL = (2270, 2271, 2297)                         # the natural's bar below the dynamic's rectangle top (the splitter cut one bar in three: 2270 lies above the rectangle, 2271, 2297 inside it)
F_PIECES = (2435, 2537)                          # the f's own pieces the rectangle names (they stay the letters')
DYN_RECT = [1557.0, 3436.0, 1621.0, 3521.0]      # the dynamic claim's rectangle of the 2026-12-10 read
HOOK = (2183, 2195, 2205)                        # Brahms p2: the three pieces under the notehead box `glyph/2/0/2/2/9`
B2_RECT = [2625.0, 1095.0, 2716.0, 1164.0]


def _run(name, rect, **kw):
    c = CASES[name]
    pm = T1._pm(c)
    return c, DI.name_letters(pm, rect, c["sp"], notes=T1._notes(c), **kw)


def _keep(c):
    return [(b["cls"], b["box"]) for b in c["boxes"] if b["cls"].startswith(DI.KEEP_SPARES)]


class TheNaturalBesideTheFIsTheSigns(unittest.TestCase):
    def test_control_a_real_accidental_box_lies_on_the_natural(self):
        c = CASES["l13_natural"]
        self.assertTrue(_keep(c), "CONTROL: the detector's accidentalNatural box is in the window")
        sx0, sy0, sx1, sy1 = [b["box"] for b in c["boxes"] if b["cls"] == "accidentalNatural"][0]
        self.assertLessEqual(sx0, 1557.0)
        self.assertGreaterEqual(sy1, 3473.0)

    def test_seen_failing_round_one_names_the_natural_as_a_letter(self):
        c, got = _run("l13_natural", DYN_RECT)
        for o in NATURAL:
            self.assertIn(o, T1._ord(c, got["named"]), "SEEN FAILING: with no keep box the natural's bar is named (the round-1 claim)")

    def test_the_natural_is_the_signs_and_the_f_is_still_the_letters(self):
        c0, off = _run("l13_natural", DYN_RECT)
        c, on = _run("l13_natural", DYN_RECT, keep_boxes=_keep(c0))
        named = T1._ord(c, on["named"])
        refused = [c["ordinals"][i] for i in on["refused"].get("inside_a_accidental_box", [])]
        for o in NATURAL:
            self.assertNotIn(o, named)
        self.assertEqual(sorted(refused), [2271, 2297])        # the two the rectangle holds; the third (2270) lay above it and was only ever reached by growth
        for piece in F_PIECES:
            self.assertIn(piece, named, "NEVER lose the f: its own pieces stay named")
        self.assertEqual(sorted(set(T1._ord(c, off["named"])) - set(named)), sorted(NATURAL), "nothing else changes")
        for o in NATURAL:
            self.assertNotIn(o, T1._ord(c, on["connected"]), "nor is it grown into from the f's foot")


class TheHookUnderADownStemIsRefusedToTheNote(unittest.TestCase):
    def test_brahms_p2_the_three_pieces_are_the_notes_by_the_page_rule(self):
        c, got = _run("b2_hook_tip", B2_RECT, keep_boxes=_keep(CASES["b2_hook_tip"]))
        named = T1._ord(c, got["named"])
        for o in HOOK:
            self.assertNotIn(o, named)
        refused = {c["ordinals"][i] for i in got["refused"].get("notehead_with_a_stem", [])}
        self.assertTrue(set(HOOK) <= refused)


class TheDynamicsPathCarriesTheHeadByInkRule(unittest.TestCase):
    """2.401 r2's real pixels (`piu`, Litolff p7): the dynamic's path now passes `head_by_ink` through, so the head whose stem meets it by pixels is the note's."""
    @classmethod
    def setUpClass(cls):
        with gzip.open(pathlib.Path(__file__).with_name("data_word_head_2_401_r2.json.gz"), "rt") as fh:
            cls.case = json.load(fh)["piu_p7"]
        cls.pm = S5._pm(cls.case)
        cls.notes = [(c, b) for c, b, _s in cls.case["boxes"] if c.startswith(WI.SPARES)]
        cls.held = S5._held(cls.case)

    def _named(self, by_ink):
        return DI.name_letters(self.pm, self.case["rect"], float(self.case["sp"]), notes=self.notes, held_rects=self.held, head_by_ink=by_ink)

    def test_seen_failing_without_it_the_head_body_is_named(self):
        self.assertIn(1564, self._named(False)["named"])

    def test_with_it_the_head_is_the_notes(self):
        got = self._named(True)
        self.assertNotIn(1564, got["named"])
        self.assertIn(1564, got["refused"].get("notehead_with_a_stem", []))


if __name__ == "__main__":
    unittest.main()
