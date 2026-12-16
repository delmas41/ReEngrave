"""ROADMAP 2.555 round 4 (bug fix, no flag): Mahler 5 / Peters 1904 (imslp111956) pdf page 8 -- the page the 2.556 night run died on -- does not crash
the page stroke map on its "Becken." (cymbals) staff.

WHAT THE "STAFF WITH NO LINES" IS ON THE PRINT (out/print/2555-r4/): a REAL staff -- the cymbals' one-line staff under the Pauken, printed with its
one line, noteheads, stems, rests and barlines -- which the staff finder DID find, with ONE line (staff 11 of the page, line at row 4470). It is not a
staff the finder lost its lines on, and not a non-staff. The crash was `stroke_map.map_strokes` reading `ln[4]` of the one line it was given.

REAL PIXELS: `fixtures/one_line_staff_2555_mahler_p8.png` is that page at 600 dpi, rows 4050..4700, columns 600..2400 (the page's Sauvola binary,
0 = ink): the Pauken five-line staff (lines 4104..4218) and the Becken one-line staff (line 4470), geometry as the finder returned it.

CONTROL THAT CAN FAIL: run on the `stroke_map.py` of 87dd8dc23^ (before the round-3 guard) this raises IndexError at `half = (ln[4] - ln[0]) / 8.0`;
on main it passes (the round-3 guard already covers this page: the crash the 2.556 log shows is from a tree that did not have it).
"""
import os
import unittest
from types import SimpleNamespace

import numpy as np

from tools.omr.staged import page_strokes as PS
from tools.omr.staged import stroke_map as SM

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "one_line_staff_2555_mahler_p8.png")
Y0 = 4050
PAUKEN = [4104, 4133, 4161, 4189, 4218]
BECKEN = [4470]


class OneLineStaffP8(unittest.TestCase):
    def setUp(self):
        from PIL import Image
        img = np.where(np.array(Image.open(FIX).convert("L")) < 128, 0, 255).astype(np.uint8)
        self.staves = [SimpleNamespace(staff_index=0, system_index=0, line_ys=[y - Y0 for y in PAUKEN], top_y=PAUKEN[0] - Y0,
                                       bottom_y=PAUKEN[-1] - Y0, line_spacing_px=28.5),
                       SimpleNamespace(staff_index=1, system_index=0, line_ys=[y - Y0 for y in BECKEN], top_y=BECKEN[0] - Y0,
                                       bottom_y=BECKEN[0] - Y0, line_spacing_px=27.75)]
        sp = float(np.median([s.line_spacing_px for s in self.staves]))
        scale = min(1.0, SM.TARGET_SP_PX / sp)
        sp_small = SM.TARGET_SP_PX if scale < 1.0 else sp
        staff = PS.PageStaff(SM._reduce_float(img, scale), self.staves, scale, sp_small)
        self.res = SM.map_strokes(img, sp, [], img, staff_override=staff)

    def test_the_page_maps_and_the_cymbal_staff_has_strokes(self):
        self.assertIsNotNone(self.res)
        line = BECKEN[0] - Y0
        on_one = [s for s in self.res.strokes if abs(s.box[1] + s.box[3] / 2.0 - line) <= 27.75 and s.box[1] > PAUKEN[-1] - Y0 + 3 * 28.5]
        self.assertGreater(len(on_one), 3, "the fixture must put strokes on the one-line staff, or the one-line path was never asked")

    def test_a_stroke_on_the_one_line_staff_gets_no_step_and_no_space(self):
        line = BECKEN[0] - Y0
        on_one = [s for s in self.res.strokes if abs(s.box[1] + s.box[3] / 2.0 - line) <= 1.5 * 27.75 and s.box[1] > PAUKEN[-1] - Y0 + 3 * 28.5]
        self.assertTrue(on_one)
        for s in on_one:
            self.assertEqual(tuple(s.end_steps), (), (s.kind, s.box))
            self.assertIsNone(s.staff_space_local, (s.kind, s.box))

    def test_the_five_line_staff_beside_it_keeps_its_steps(self):
        on_five = [s for s in self.res.strokes if PAUKEN[0] - Y0 <= s.box[1] and s.box[1] + s.box[3] <= PAUKEN[-1] - Y0]
        self.assertTrue(on_five)
        for s in on_five:
            self.assertEqual(len(s.end_steps), 2, (s.kind, s.box))


class ZeroLineStaff(unittest.TestCase):
    """A staff whose lines were not found at all (`line_ys == []`) is handed to the stroke map like any other: no index into lines that are not there."""

    def test_no_lines_no_crash_no_step(self):
        from PIL import Image
        img = np.where(np.array(Image.open(FIX).convert("L")) < 128, 0, 255).astype(np.uint8)
        staves = [SimpleNamespace(staff_index=0, system_index=0, line_ys=[y - Y0 for y in PAUKEN], top_y=PAUKEN[0] - Y0,
                                  bottom_y=PAUKEN[-1] - Y0, line_spacing_px=28.5),
                  SimpleNamespace(staff_index=1, system_index=0, line_ys=[], top_y=BECKEN[0] - Y0,
                                  bottom_y=BECKEN[0] - Y0, line_spacing_px=27.75)]
        scale = min(1.0, SM.TARGET_SP_PX / 28.0)
        staff = PS.PageStaff(SM._reduce_float(img, scale), staves, scale, SM.TARGET_SP_PX if scale < 1.0 else 28.0)
        res = SM.map_strokes(img, 28.0, [], img, staff_override=staff)
        self.assertIsNotNone(res)
        line = BECKEN[0] - Y0
        for s in res.strokes:
            if s.box[1] > PAUKEN[-1] - Y0 + 3 * 28.5 and abs(s.box[1] + s.box[3] / 2.0 - line) <= 27.75:
                self.assertEqual(tuple(s.end_steps), ())


if __name__ == "__main__":
    unittest.main()
