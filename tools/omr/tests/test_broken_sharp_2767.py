"""ROADMAP 2.767 -- a sharp with one upright broken is never called a flat (flag `OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT`, built OFF).

REAL PIXELS (`data_broken_sharp_2767.npz`: the cells' own rasters and detector boxes, Litolff full-size and Brahms), read by the pipeline's own
stroke map and family reader. The case is Litolff p1 Clarinets bar 18: a printed sharp whose right upright is missing between its bars. The
controls are flats and sharps read correctly today, and two real flats that show ONE of the sharp's two marks each."""
import json
import os
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.omr.staged import accidental_family as AF
from tools.omr.staged import gather as G
from tools.omr.staged import stroke_map as SM
from tools.omr.staged import record as R

FIXTURE = pathlib.Path(__file__).with_name("data_broken_sharp_2767.npz")


class _Det:
    def __init__(self, d):
        self.smufl_name, self.category, self.source = d["smufl_name"], d["category"], d["source"]
        self.x_canonical, self.y_canonical, self.width_canonical, self.height_canonical = d["box"]
        self.one_ink_rivals, self.one_ink_absorbed_by = d["rivals"], d["absorbed"]
        self.detail = {}


def _read(name, on):
    z = np.load(FIXTURE)
    m = json.loads(bytes(z["meta"]).decode())[name]
    h, w = m["shape"]
    raster = {k: np.where(np.unpackbits(z["%s_%s" % (name, k)])[: h * w].reshape(h, w), 0, 255).astype(np.uint8) for k in ("no_staff", "binary")}
    dets = [_Det(d) for d in m["dets"]]
    _, p, s, st, ci, _gi = m["subject"].split("/")
    sub = R.cell(int(p), int(s), int(st), int(ci))
    lists = {sub.to_key(): dets}
    sp = (m["lines"][-1] - m["lines"][0]) / (len(m["lines"]) - 1)
    res = SM.map_strokes(raster["no_staff"], sp, m["lines"], raster["binary"], keep_whole=G._split_keep_whole(lists, sub),
                         touch_boxes=G._split_touch_boxes(lists, sub))
    blocked = set()
    for hd in dets:
        if hd.category == "notehead" and not G._POH_found(hd):
            box = (hd.x_canonical, hd.y_canonical, hd.x_canonical + hd.width_canonical, hd.y_canonical + hd.height_canonical)
            blocked |= {i for i, sh in SM.strokes_in_box(res, box) if sh >= SM.COVER_SHARE_MIN}
    d = [x for x, y in zip(dets, m["dets"]) if y["gi"] == m["gi"]][0]
    box = (float(d.x_canonical), float(d.y_canonical), float(d.x_canonical + d.width_canonical), float(d.y_canonical + d.height_canonical))
    with mock.patch.dict(os.environ, {AF.BROKEN_SHARP_ENV: "1" if on else "0"}):
        return G._family_row_on(res, d.smufl_name, box, blocked, [r[0] for r in d.one_ink_rivals], sp, raster["no_staff"])


class BrokenSharp(unittest.TestCase):
    def test_on_by_default_since_2027_01_01(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(AF.BROKEN_SHARP_ENV, None)
            self.assertTrue(AF.broken_sharp_enabled())
        for v, on in (("1", True), ("on", True), ("0", False), ("off", False), ("", True)):
            with mock.patch.dict(os.environ, {AF.BROKEN_SHARP_ENV: v}):
                self.assertEqual(AF.broken_sharp_enabled(), on, v)

    def test_the_case_switched_off_reads_a_flat_over_the_detector(self):
        fam = _read("clarinets_18", on=False)
        self.assertEqual((fam["detector_type"], fam["type"], fam["why"]), ("sharp", "flat", "one_stem_with_a_bowl"))

    def test_the_case_on_is_not_named_and_carries_both_sharp_and_flat(self):
        fam = _read("clarinets_18", on=True)
        self.assertEqual((fam["type"], fam["why"]), ("unclear", AF.BROKEN_SHARP_WHY))
        self.assertEqual(fam["features"]["shape_candidates"], ["sharp", "flat"])
        self.assertEqual(fam["features"]["bars_out_left"], 2)
        self.assertTrue(fam["features"]["class_sign_stands"])
        guess = AF.guess_of(fam)                                                    # written blue, the detector's sign first
        self.assertEqual([c["value"] for c in guess["candidates"]], ["sharp", "flat"])

    def test_correct_flats_and_sharps_of_both_publishers_do_not_change(self):
        for name, want in (("flat_lit", "flat"), ("flat_bra", "flat"), ("sharp_lit", "sharp"), ("sharp_bra", "sharp"),
                           ("flat_two_bars_no_upright", "flat"), ("flat_uprights_no_bars", "flat")):
            off, on = _read(name, on=False), _read(name, on=True)
            self.assertEqual(off["type"], want, name)
            self.assertEqual(off, on, name)

    def test_CONTROL_each_mark_alone_would_take_a_real_flat(self):
        """The two-mark rule can fail: one mark alone is found on a real flat, so asking for only one would unname it."""
        seen = {}
        real = AF.a_sharps_marks

        def spy(ink, upright, sp):
            seen.update(real(ink, upright, sp))
            return dict(seen)

        with mock.patch.object(AF, "a_sharps_marks", spy):
            _read("flat_two_bars_no_upright", on=True)
            self.assertGreaterEqual(seen["bars_out_left"], 2)
            self.assertEqual(seen["upright_pieces"], [])
            _read("flat_uprights_no_bars", on=True)
            self.assertLess(seen["bars_out_left"], 2)
            self.assertTrue(seen["upright_pieces"])


if __name__ == "__main__":
    unittest.main()
