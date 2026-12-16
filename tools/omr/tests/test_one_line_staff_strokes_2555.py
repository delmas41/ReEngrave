"""ROADMAP 2.555 (bug fix, no flag): the page stroke map does not crash on a staff printed on ONE line.

REAL PIXELS: `fixtures/one_line_staff_2555_mahler_p0.png` is Mahler 5 / Peters 1904 (imslp111956) pdf page 0 at 600 dpi, rows 4150..4680,
columns 1300..2900 (the page's own Sauvola binary, 0 = ink): the Pauken five-line staff (lines 4247..4361) and the "Grosse Trommel."
one-line staff (line 4559) the staff finder found there, with their 2/2, rests and barlines; the staff geometry is the finder's own
(`staff_lines` of staff/0/0/11 and staff/0/0/12 in the 2.552 record). Until 2.555 `stroke_map.map_strokes` read `ln[4]` of the one line
`PageStaff.lines_at` returned and raised IndexError on the first page of any score that prints a percussion line (2.552: two whole
runs died on page 0).

The rule: a stroke on a one-line staff is measured (box, length, ink) like any other but gets NO step and no local space -- a one-line
staff has no pitch. A stroke on the five-line staff beside it still gets both. Controls that can fail: the fixture must put strokes on
BOTH staves (else the one-line path was never asked), and every five-line stroke keeps two steps.
"""
import os
import unittest
from types import SimpleNamespace

import numpy as np

from tools.omr.staged import page_strokes as PS
from tools.omr.staged import stroke_map as SM

FIX = os.path.join(os.path.dirname(__file__), "fixtures", "one_line_staff_2555_mahler_p0.png")
Y0, X0 = 4150, 1300
PAUKEN = [4247, 4277, 4305, 4332, 4361]
GR_TROMMEL = [4559]


def _page():
    from PIL import Image
    img = np.array(Image.open(FIX).convert("L"))
    img = np.where(img < 128, 0, 255).astype(np.uint8)
    staves = [SimpleNamespace(staff_index=0, system_index=0, line_ys=[y - Y0 for y in PAUKEN], top_y=PAUKEN[0] - Y0,
                              bottom_y=PAUKEN[-1] - Y0, line_spacing_px=28.5),
              SimpleNamespace(staff_index=1, system_index=0, line_ys=[y - Y0 for y in GR_TROMMEL], top_y=GR_TROMMEL[0] - Y0,
                              bottom_y=GR_TROMMEL[0] - Y0, line_spacing_px=27.875)]
    return img, staves


class OneLineStaffStrokes(unittest.TestCase):
    def setUp(self):
        img, self.staves = _page()
        sp = float(np.median([s.line_spacing_px for s in self.staves]))
        scale = min(1.0, SM.TARGET_SP_PX / sp)
        sp_small = SM.TARGET_SP_PX if scale < 1.0 else sp
        staff = PS.PageStaff(SM._reduce_float(img, scale), self.staves, scale, sp_small)
        # the call `page_strokes.map_page` makes (the canvas here is the raw page: nothing erased, which is the harder case)
        self.res = SM.map_strokes(img, sp, [], img, staff_override=staff)

    def _near(self, st, y, reach):
        cy = st.box[1] + st.box[3] / 2.0
        return abs(cy - y) <= reach

    def test_no_crash_and_strokes_on_both_staves(self):
        self.assertIsNotNone(self.res)
        on_one = [s for s in self.res.strokes if self._near(s, GR_TROMMEL[0] - Y0, 2 * 27.875)]
        on_five = [s for s in self.res.strokes if PAUKEN[0] - Y0 <= s.box[1] + s.box[3] / 2.0 <= PAUKEN[-1] - Y0]
        self.assertGreater(len(on_one), 3, "the fixture must put strokes on the one-line staff, or the one-line path was never asked")
        self.assertGreater(len(on_five), 3)

    def test_one_line_strokes_get_no_step_and_no_local_space(self):
        line = GR_TROMMEL[0] - Y0
        on_one = [s for s in self.res.strokes if self._near(s, line, 1.5 * 27.875)
                  and s.box[1] > PAUKEN[-1] - Y0 + 3 * 28.5]
        self.assertTrue(on_one)
        for s in on_one:
            self.assertEqual(tuple(s.end_steps), (), (s.kind, s.box))
            self.assertIsNone(s.staff_space_local, (s.kind, s.box))

    def test_five_line_strokes_keep_two_steps(self):
        on_five = [s for s in self.res.strokes if PAUKEN[0] - Y0 <= s.box[1] and s.box[1] + s.box[3] <= PAUKEN[-1] - Y0]
        self.assertTrue(on_five)
        for s in on_five:
            self.assertEqual(len(s.end_steps), 2, (s.kind, s.box))
            self.assertIsNotNone(s.staff_space_local)
            self.assertAlmostEqual(s.staff_space_local, 28.5, delta=3.0)


if __name__ == "__main__":
    unittest.main()
