"""ROADMAP 2.446 (flag `OMR_ONE_SIGN_ONE_BARLINE`, default ON; STAGED GATHER via the shared barline pass).

A double barline or a repeat sign is two strokes side by side with no room for a note between them, and it is ONE barline. Brahms
(Breitkopf 317803) p3 system 0, bar 38: the start-repeat sign's thick and thin strokes stand 17 px (0.61 sp) apart; the per-staff pass
keeps one stroke per staff (thick on some staves, thin on others) and the cross-staff clustering joins within 12 px, so the system got two
barline columns and a 0.6 sp sliver "bar" -- every later bar number on the movement off by one. Litolff's strokes stand ~10 px apart and
were always joined.

Controls from real pixels (`fixtures/one_sign_one_barline_2_446.json.gz`, cut from the 600 dpi render and the master cell map):
the repeat sign is two columns without the join and one with it; the movement's final barline (thin + thick) and a thin + thin double
barline whose strokes almost touch are one sign; NEVER joined: a barline and the stem of the note after it (1.24 sp), the narrowest real
bar on each plate (Litolff 4.13 sp, Brahms 6.87 sp); a double barline read as one column is unchanged.
"""
from __future__ import annotations

import base64
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.omr import measure_extractor as M
from tools.omr.types import Staff

FIX = pathlib.Path(__file__).parent / "fixtures" / "one_sign_one_barline_2_446.json.gz"


def _cases():
    d = json.loads(gzip.decompress(FIX.read_bytes()))
    out = {}
    for c in d["cases"]:
        bits = np.unpackbits(np.frombuffer(base64.b64decode(c["bits"]), dtype=np.uint8))
        n = c["shape"][0] * c["shape"][1]
        ink = bits[:n].reshape(c["shape"]).astype(bool)
        img = np.where(ink, 0, 255).astype(np.uint8)            # the page raster: ink dark
        staves = [Staff(**s) for s in c["staves"]]
        out[(c["plate"], c["page"], c["system"])] = (c, img, staves)
    return out


CASES = _cases()


class TestOneSignOneBarline(unittest.TestCase):

    def test_the_start_repeat_sign_is_one_barline(self):
        """Brahms p3 s0: the thick and thin strokes of the bar-38 start repeat are one sign (real pixels)."""
        c, img, staves = CASES[("brahms", 3, 0)]
        self.assertTrue(M.strokes_are_one_sign(img, staves, float(c["xa"]), float(c["xb"])))
        ev = {c["xa"]: {"n_votes": 7}, c["xb"]: {"n_votes": 7}}
        out = M._join_one_sign(img, staves, [c["xa"], c["xb"]], ev, {})
        self.assertEqual(len(out), 1)
        self.assertTrue(c["xa"] <= out[0] <= c["xb"])

    def test_without_the_join_the_sign_is_two_barlines(self):
        """The control fails OFF: the flag disabled leaves the two columns (the sliver bar) as they were."""
        with mock.patch.dict(os.environ, {M.ONE_SIGN_ENV: ""}):
            pws = mock.Mock(staged_page_wide=True)
            self.assertFalse(M._one_sign_enabled(pws))
        with mock.patch.dict(os.environ, {M.ONE_SIGN_ENV: "1"}):
            self.assertTrue(M._one_sign_enabled(mock.Mock(staged_page_wide=True)))
            # LEGACY never sees it: a page not read by the STAGED page-wide pass
            self.assertFalse(M._one_sign_enabled(mock.Mock(staged_page_wide=False)))

    def test_a_barline_and_the_stem_after_it_are_two(self):
        """NEVER: Brahms p5 s1, a barline and the stem of the (stem-down) note right after it, 1.24 sp apart, full height on three
        staves with paper between: as far apart as a barline and the note after it, so not one sign."""
        c, img, staves = CASES[("brahms", 5, 1)]
        self.assertFalse(M.strokes_are_one_sign(img, staves, float(c["xa"]), float(c["xb"])))

    def test_other_real_double_barlines_are_one_sign(self):
        """Brahms p26 s1, the movement's final barline (thin + thick, 0.73 sp, no staff right of it); Brahms p1 s0, a thin + thin double
        barline before the 6/8 whose strokes almost touch (scan grain between, up to a third of the clearest column ink)."""
        for key in (("brahms", 26, 1), ("brahms", 1, 0)):
            c, img, staves = CASES[key]
            self.assertTrue(M.strokes_are_one_sign(img, staves, float(c["xa"]), float(c["xb"])), key)

    def test_the_narrowest_real_bars_are_never_joined(self):
        """NEVER: the narrowest real bar on each acceptance movement stays a bar."""
        for key in (("litolff", 1, 0), ("brahms", 22, 1)):
            c, img, staves = CASES[key]
            ev = {c["xa"]: {"n_votes": 9}, c["xb"]: {"n_votes": 9}}
            self.assertFalse(M.strokes_are_one_sign(img, staves, float(c["xa"]), float(c["xb"])), key)
            self.assertEqual(M._join_one_sign(img, staves, [c["xa"], c["xb"]], ev, {}), [c["xa"], c["xb"]], key)

    def test_a_double_barline_already_one_column_is_unchanged(self):
        """Brahms p11 s1: the thin-thin double barline before the key change is one column today and stays one."""
        c, img, staves = CASES[("brahms", 11, 1)]
        self.assertEqual(M._join_one_sign(img, staves, [c["xa"]], {c["xa"]: {"n_votes": 9}}, {}), [c["xa"]])


if __name__ == "__main__":
    unittest.main()
