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


def _erased(raw, m):
    """The crop as the finder really reads it: the page canvas has its staff lines erased by `staff_line_removal` (a column's run through a line's row, no taller
    than twice the line, is the line), with the very function the gather uses. The line rows are read off the crop (long full-width ink rows)."""
    from types import SimpleNamespace
    from tools.omr import staff_line_removal as SLR
    full = raw.sum(axis=1) >= 0.8 * raw.shape[1]
    ys, y = [], 0
    while y < len(full):
        if full[y]:
            y0 = y
            while y < len(full) and full[y]:
                y += 1
            ys.append((y0 + y - 1) / 2.0)
        else:
            y += 1
    bw = np.where(raw, 0, 255).astype(np.uint8)
    cell = SimpleNamespace(image=bw, binary=bw, staff_line_ys_canonical=ys, staff_line_spacing_canonical=m["sp"], image_no_staff=None)
    return SLR.remove_staff_lines_from_cell(cell, in_place=False) == 0


class TestTheRealPageHasItsStaffLinesErased(unittest.TestCase):
    """ROUND 3 (the round-2 page read changed nothing on Litolff p4): the round-2 control was the page as PRINTED, but the finder reads the page with the staff
    lines erased, and Sean's half note sits on two lines: its rim's top and bottom are erased with them, its hole is open, and no paper is enclosed. The paper is
    now measured on the page as printed (`printed`); the finder still finds the slash on the erased page."""
    P4 = "litolff_p4_head_and_tie"

    def _read(self, flag, printed):
        raw, m = _case("data_slash_no_paper_2389.npz", self.P4)
        erased = _erased(raw, m)
        with mock.patch.dict(os.environ, {PT.NO_PAPER_ENV: "1" if flag else "0"}):
            slashes, reasons = PT.read_page(erased, [(0, tuple(m["stem"]))], [], m["sp"], m["line_px"], (), raw if printed else None)
        return slashes, reasons, erased, raw, m

    def test_off_the_erased_page_claims_the_slash_where_sean_saw_it(self):
        got, _r, _e, _raw, m = self._read(False, False)
        self.assertEqual(len(got), 1, got)
        x0, y0, x1, y1 = got[0]["box"]
        sx0, sy0, sx1, sy1 = (m["sean_box_page"][0] - 1530, m["sean_box_page"][1] - 940, m["sean_box_page"][2] - 1530, m["sean_box_page"][3] - 940)
        self.assertLess(abs(x1 - sx1) + abs(y0 - sy0) + abs(y1 - sy1), 6)               # his orange box, right edge and both ends

    def test_the_erased_page_alone_shows_no_paper_the_round_2_flaw(self):
        got, reasons, erased, _raw, m = self._read(True, False)
        self.assertEqual(len(got), 1, (got, reasons))                                      # round 2: the flag ON left the claim standing on the real page
        self.assertEqual(PT.encloses_paper(erased, got[0]["box"], m["sp"]), 0.0)

    def test_on_with_the_printed_page_the_head_is_refused(self):
        got, reasons, _e, raw, m = self._read(True, True)
        self.assertEqual(got, [])
        self.assertEqual(reasons.get("encloses_paper"), 1, reasons)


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
