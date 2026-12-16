"""ROADMAP 2.555 (`OMR_ONE_LINE_STAFF_COUNTED`, default OFF): a staff printed on one line is FOUND.

REAL PIXELS: `fixtures/one_line_staves_2555_mahler_p0_block.png` is Mahler 5 / Peters 1904 (imslp111956) pdf page 0 at 600 dpi, rows
3700..5560, the full width (the page's own Sauvola binary): Posaunen, Tuba and Pauken five-line staves, then FIVE percussion lines
(Becken., Grosse Trommel., Becken./Gr. Trommel, Kleine Trommel., Tamtam.), then Erste and Zweite Violinen. On main the staff finder
admits one of the five (the 2.552 record: page 0 found 1 of 5). Causes (`staff_detector.ONE_LINE_STAFF_COUNTED_*`): a tilted 1-2 px
line measured on three pixel rows looks short; the Becken line is 3 spaces below the Pauken staff; Kl. Trommel and Tamtam are 3.98
spaces apart. Control that can fail: OFF must still find exactly the one (else this fixture is not the fault), ON all five and no
other staff added or lost.
"""
import os
import unittest
from types import SimpleNamespace
from unittest import mock

import numpy as np

from tools.omr import staff_detector as SD

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "one_line_staves_2555_mahler_p0_block.png")
Y0 = 3700
FIVE = [3778, 4016, 4247, 5139, 5379]
PERCUSSION = [4445, 4559, 4673, 4784, 4901]


def _staves():
    from PIL import Image
    b = np.where(np.array(Image.open(FIX).convert("L")) < 128, 0, 255).astype(np.uint8)
    page = SimpleNamespace(binary=b, rgb=np.stack([b] * 3, -1), page_index=0, width=b.shape[1], height=b.shape[0], dpi=600,
                           skew_correction_deg=0.0)
    return [(len(s.line_ys), s.line_ys[0] + Y0) for s in SD.detect_staves(page).staves]


class OneLineStavesFound(unittest.TestCase):
    def test_off_finds_one_of_five(self):
        with mock.patch.dict(os.environ, {SD.ONE_LINE_STAFF_COUNTED_ENV: ""}):
            got = _staves()
        self.assertEqual([y for n, y in got if n == 5], FIVE)
        self.assertEqual([y for n, y in got if n == 1], [4559])

    def test_on_finds_all_five_and_moves_no_five_line_staff(self):
        with mock.patch.dict(os.environ, {SD.ONE_LINE_STAFF_COUNTED_ENV: "1"}):
            got = _staves()
        self.assertEqual([y for n, y in got if n == 5], FIVE)
        self.assertEqual([y for n, y in got if n == 1], PERCUSSION)


if __name__ == "__main__":
    unittest.main()
