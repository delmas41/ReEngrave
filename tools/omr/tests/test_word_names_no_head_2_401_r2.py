"""ROADMAP 2.401 round 2 -- a printed word never takes a notehead whose stem touches it, by INK (flag `OMR_WORD_GIVES_UP_A_HEAD_BY_INK`, default ON since 2026-12-08).

THE RULE, as a musician says it (page-facts, Sean 2026-12-02: where a word's ink runs into a notehead, stem, beam or flag, the touching ink is the NOTE's; the word gives it up):
a head with its stem is a note, whether or not the page-stroke splitter wrote a contact between the two. NEVER a letter: a stroke that is no head's (a letter's own stroke, with no
stem that meets it by ink) is still the word's.

CAUSE (STAGED GATHER, `word_ink.name_letters`): Litolff p7 system 0, the word `piu` (rectangle [1046, 767, 1181, 838]) named stroke 1564 -- the BODY of the black head `glyph/7/0/3/5/0`
(detector box score 0.87) -- as a letter. The head's stem is stroke 1546 (7 sp long, 0.32 sp thick); the splitter cut the head's body from its stem one pixel apart and wrote no `touches`
row between them, so the rule "a notehead a stem touches is a note" (register 2.221), which reads `touches`, found no stem and "the word takes a head no stem touches". The page head
reader found no head there (`no_head_ink_twin`), so nothing contested the claim, and the ink gate refused the head as `claimed_by:page_claim` (20261208-night).

The control is cut from the REAL pixels of that mark (`benchmarks/dynamic-notehead-2026-12/fixture_2401_r2.py` -> `data_word_head_2_401_r2.json.gz`) and is SEEN FAILING first.
"""
import gzip
import json
import os
import pathlib
import unittest

from tools.omr.staged import word_ink as WI
from tools.omr.tests import test_word_ink_2_378_s5 as S5

FIX = pathlib.Path(__file__).resolve().parent / "data_word_head_2_401_r2.json.gz"
_C = {}

HEAD_BODY, HEAD_SLIVER, HEAD_STEM = 1564, 1578, 1546


def _case():
    if not _C:
        with gzip.open(FIX, "rt") as fh:
            _C.update(json.load(fh))
    return _C["piu_p7"]


class TheWordGivesUpTheHead(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = _case()
        cls.pm = S5._pm(cls.case)
        cls.notes = [(c, b) for c, b, _s in cls.case["boxes"] if c.startswith(WI.SPARES)]
        cls.held = S5._held(cls.case)

    def _named(self, by_ink):
        return WI.name_letters(self.pm, self.case["rect"], float(self.case["sp"]), notes=self.notes, held_rects=self.held, head_by_ink=by_ink)

    def test_seen_failing_the_word_takes_the_head_body_as_a_letter(self):
        got = self._named(False)
        self.assertIn(HEAD_BODY, got["named"])                        # SEEN FAILING: the head's own ink is a letter of `piu`
        self.assertNotIn(HEAD_STEM, got["named"])                     # its stem is never one (a stem is refused as it was)

    def test_the_head_and_its_edge_are_the_notes_and_the_letters_are_still_the_words(self):
        off, on = self._named(False), self._named(True)
        self.assertNotIn(HEAD_BODY, on["named"])
        self.assertIn(HEAD_BODY, on["refused"].get("notehead_with_a_stem", []))
        self.assertNotIn(HEAD_SLIVER, on["named"])                    # the sliver of the head's right edge goes with it
        self.assertEqual(sorted(set(off["named"]) - set(on["named"])), [HEAD_BODY, HEAD_SLIVER])      # NEVER a letter: nothing else changes
        self.assertTrue(set(on["named"]) < set(off["named"]) and len(on["named"]) >= 15)

    def test_the_real_cut_leaves_two_empty_columns_so_one_is_not_enough(self):
        """SEEN FAILING (the first build asked one pixel and read nothing on the page): the real page map's masks of the stem (1546) and the head's body (1564) have two empty columns
        between them (x 1163-1164), so a contact of one pixel does not join them and two does."""
        old = WI.HEAD_STEM_CONTACT_PX
        try:
            WI.HEAD_STEM_CONTACT_PX = 1
            self.assertIn(HEAD_BODY, self._named(True)["named"])
            WI.HEAD_STEM_CONTACT_PX = 2
            self.assertNotIn(HEAD_BODY, self._named(True)["named"])
        finally:
            WI.HEAD_STEM_CONTACT_PX = old

    def test_other_words_are_unchanged(self):
        """Every other real word the stage-5 tests hold (`legato`, `Fag.`, `sempre A`, `arco`) names the same strokes with the flag on."""
        for name in ("legato", "fag_p4", "sempre_p8", "arco"):
            case = S5._case(name)
            pm = S5._pm(case)
            args = dict(notes=S5._notes(case), held_rects=S5._held(case))
            self.assertEqual(WI.name_letters(pm, case["rect"], float(case.get("sp", 27.5)), **args)["named"],
                             WI.name_letters(pm, case["rect"], float(case.get("sp", 27.5)), head_by_ink=True, **args)["named"], name)


class TheSwitch(unittest.TestCase):
    def test_on_unless_denied(self):
        old = os.environ.pop(WI.ENV_HEAD_BY_INK, None)
        try:
            self.assertTrue(WI.head_by_ink_enabled())
            for v in ("", "0", "off", "false", "no"):
                os.environ[WI.ENV_HEAD_BY_INK] = v
                self.assertFalse(WI.head_by_ink_enabled(), v)
            os.environ[WI.ENV_HEAD_BY_INK] = "1"
            self.assertTrue(WI.head_by_ink_enabled())
        finally:
            os.environ.pop(WI.ENV_HEAD_BY_INK, None)
            if old is not None:
                os.environ[WI.ENV_HEAD_BY_INK] = old


if __name__ == "__main__":
    unittest.main()
