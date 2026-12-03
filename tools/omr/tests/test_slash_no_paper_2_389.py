"""ROADMAP 2.389 (b), STAGED GATHER `page_tremolo` (flag `OMR_SLASH_NO_PAPER`, default OFF).

Rule (as a musician says it): a tremolo slash is a short thick solid stroke across a stem. Never the rim of a hollow notehead, never a tie's end arriving at
one: paper enclosed beside the candidate says it is a head's ink.

Controls are REAL page ink:
  litolff_p4_head_and_tie  Sean 2026-12-02 (Litolff p4, horn staff, obs:108008): "that is a half note but the box is way too big". OFF claims it
                           (the control can fail); ON refuses it (`encloses_paper`).
  Sean's real slashes      (`data_tremolo_stem_core_2306b2.npz`, `data_tremolo_claim_once_2335.npz`: Litolff p16 / p6 and Sean's 2.276 r2 tiles) are all still
                           read ON, each with its enclosed paper well under the cut.
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.omr.staged import page_tremolo as PT

HERE = pathlib.Path(__file__).parent


def _case(npz, name):
    z = np.load(HERE / npz)
    return z[name], json.loads(str(z["meta"]))[name]


def _read(npz, name, flag):
    ink, m = _case(npz, name)
    stems = [(0, tuple(m["stem"]))] + [(i + 1, tuple(b)) for i, b in enumerate(m["near"])]
    with mock.patch.dict(os.environ, {PT.NO_PAPER_ENV: "1" if flag else "0"}):
        slashes, reasons = PT.read_page(ink, stems, [], m["sp"], m["line_px"])
    return [s for s in slashes if s["stem"] == 0], reasons, ink, m


class TestAHeadAndItsTieIsNotASlash(unittest.TestCase):
    P4 = ("data_slash_no_paper_2389.npz", "litolff_p4_head_and_tie")

    def test_off_the_head_is_claimed_as_a_slash(self):
        got, _r, _ink, _m = _read(*self.P4, False)
        self.assertEqual(len(got), 1, got)                     # the control can fail: this is Sean's false claim

    def test_on_it_is_refused_for_its_paper(self):
        got, reasons, _ink, _m = _read(*self.P4, True)
        self.assertEqual(got, [])
        self.assertEqual(reasons.get("encloses_paper"), 1, reasons)

    def test_the_paper_is_the_heads_hole_not_a_pinhole(self):
        got, _r, ink, m = _read(*self.P4, False)
        ink = PT.lines_aside(ink, m["line_px"], m["sp"])
        self.assertGreaterEqual(PT.encloses_paper(ink, got[0]["box"], m["sp"]), 2 * PT.PAPER_MIN_SP2)


class TestSeansRealSlashesStayRead(unittest.TestCase):
    CASES = [("data_tremolo_stem_core_2306b2.npz", n) for n in ("slash_16_0_1_6", "sean_2276r2_3", "sean_2276r2_8")] + \
            [("data_tremolo_claim_once_2335.npz", n) for n in ("ledger_6_1_8_11", "sean_16_0_0_5")]

    def test_each_is_read_with_the_flag_on(self):
        for npz, name in self.CASES:
            got, reasons, ink, m = _read(npz, name, True)
            self.assertTrue(got, (name, reasons))
            lines_off = PT.lines_aside(ink, m["line_px"], m["sp"])
            self.assertLess(PT.encloses_paper(lines_off, got[0]["box"], m["sp"]), PT.PAPER_MIN_SP2, name)


if __name__ == "__main__":
    unittest.main()
