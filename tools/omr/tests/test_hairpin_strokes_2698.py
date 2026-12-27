"""ROADMAP 2.698 -- a hairpin read as two strokes meeting at a point, from its own ink (switch `OMR_HAIRPIN_READ_BY_TWO_STROKES`, OFF).

Fixtures are REAL page ink (CLAUDE.md [2.7]): the pipeline's own binary of Breitkopf Brahms 1 p1 (the 12-26 night gather's page, as the
claim_readout ink account rebuilds it), raw and with the detector's point boxes blanked as `gather_wedge_boxes` blanks them, cut to one
staff and its band around a mark his bar truth names (`data/hand-truth/bars/imslp317803/1.json`). Made by the lane's
`make_fixtures.py` (scratch hp2698/); `data_hairpin_strokes_2698.npz`.

The control that must fail: today's piece-of-ink reader (`hairpin_detection.detect_hairpins`, the flags gather passes) reads NONE of the
four hairpins his truth has that the night lost; the strokes reader reads all four with his kind. The never-cases: a slur over a
diminuendo is not a crescendo; a slur alone is not a hairpin.
"""
import json
import os
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.omr import hairpin_detection as HD
from tools.omr.staged import hairpin_strokes as HS

DATA = pathlib.Path(__file__).with_name("data_hairpin_strokes_2698.npz")


def _load():
    z = np.load(DATA)
    meta = {m["name"]: m for m in json.loads(str(z["meta"]))}
    out = {}
    for name, m in meta.items():
        n = int(np.prod(m["shape"]))
        raw = np.unpackbits(z[name])[:n].reshape(m["shape"]).astype(np.uint8) * 255
        bl = np.unpackbits(z[name + "__blanked"])[:n].reshape(m["shape"]).astype(np.uint8) * 255
        st = dict(m["staff"])
        staves = [st]
        if m["next_top"] is not None:
            # the staff below only BOUNDS this staff's band (`_band_bounds`); its own rows are blank paper, padded so no band is empty
            staves.append({"top": m["next_top"], "bottom": m["next_top"] + 4 * st["spacing"], "spacing": st["spacing"], "index": 1})
            rows = int(m["next_top"] + 10 * st["spacing"]) - raw.shape[0]
            if rows > 0:
                raw = np.pad(raw, ((0, rows), (0, 0)))
                bl = np.pad(bl, ((0, rows), (0, 0)))
        out[name] = (raw, bl, staves, m)
    return out


CASES = _load()


def strokes(name):
    raw, bl, staves, _m = CASES[name]
    return [h for h in HS.read_page(raw, bl, staves) if h.staff_index == 0]


def today(name):
    raw, bl, staves, _m = CASES[name]
    found = HD.detect_hairpins(raw, staves, bl, reach=True, no_beams=True, refused=[], two_arms=True, one_stroke=[], straight_arms=True,
                               reach_iso_without_points=True)
    return [h for h in found if h.staff_index == 0 and h.width / float(staves[0]["spacing"]) >= 1.6]


class TestTheLostFourAreReadByTheirStrokes(unittest.TestCase):
    LOST = {"violin1_bar16_two_dims": ["diminuendo", "diminuendo"], "violin1_bar12_cresc": ["crescendo"],
            "viola_bar15_dim": ["diminuendo"], "flute_bar8_cresc": ["crescendo"]}

    def test_control_today_reader_reads_none_of_them(self):
        for name, kinds in self.LOST.items():
            got = [h.kind for h in today(name)]
            for k in kinds:
                self.assertLess(got.count(k), kinds.count(k), (name, got))

    # everything his truth prints in each window (the bar 12 window also holds the diminuendo the crescendo's mouth meets, which today's
    # reader does read -- the crescendo touching it is the one lost)
    # bar 16 also prints a short crescendo between the two diminuendos (his truth @1, read right by today's reader too)
    PRINTED = dict(LOST, violin1_bar12_cresc=["crescendo", "diminuendo"], violin1_bar16_two_dims=["diminuendo", "crescendo", "diminuendo"])

    def test_the_strokes_reader_reads_each_with_his_kind(self):
        for name, kinds in self.PRINTED.items():
            got = sorted(h.kind for h in strokes(name))
            self.assertEqual(got, sorted(kinds), name)

    def test_the_flute_crescendo_starts_where_its_point_is_printed(self):
        # Flute bar 8: the point is printed at page x 1004 (the study's crop; today's box for it was never drawn) -- read from the ink, not a
        # box edge, within half a space
        _raw, _bl, staves, m = CASES["flute_bar8_cresc"]
        (h,) = strokes("flute_bar8_cresc")
        self.assertLessEqual(abs(m["page_xy"][0] + h.x - 1004), 0.5 * staves[0]["spacing"])

    def test_ends_come_from_the_ink_point_and_mouth(self):
        # Violin I bar 16: diminuendo, crescendo, diminuendo one after the other, touching -- three reads in that order that do not
        # overlap, each at least the accent floor long (each ends where its own ink ends, not where the next mark's begins)
        hs = sorted(strokes("violin1_bar16_two_dims"), key=lambda h: h.x)
        self.assertEqual([h.kind for h in hs], ["diminuendo", "crescendo", "diminuendo"])
        for a, b in zip(hs, hs[1:]):
            self.assertLessEqual(a.x + a.width, b.x + 1)
        for h in hs:
            self.assertGreaterEqual(h.length_spaces, HS.WHOLE_MIN_SP)


class TestNever(unittest.TestCase):
    def test_a_slur_over_a_diminuendo_is_not_a_crescendo(self):
        self.assertNotIn("crescendo", [h.kind for h in strokes("slur_over_dim_bar16")])

    def test_a_slur_alone_is_not_a_hairpin(self):
        self.assertEqual(strokes("slur_under_arco"), [])


class TestSwitch(unittest.TestCase):
    def test_off_unless_allowed(self):
        for v, want in (("", ""), ("0", ""), ("off", ""), ("typo", ""), ("1", "add"), ("on", "add"), ("add", "add"), ("alone", "alone")):
            with mock.patch.dict(os.environ, {HS.ENV: v}):
                self.assertEqual(HS.mode(), want, v)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(HS.ENV, None)
            self.assertEqual(HS.mode(), "")
            self.assertFalse(HS.enabled())

    def test_a_piece_of_ink_read_adds_nothing_to_its_row(self):
        h = HD.Hairpin(staff_index=0, kind="crescendo", x=0, y=0, width=100, height=20, open_spaces=1.0, outline_rms_spaces=0.01)
        self.assertEqual(HS.row_detail(h), {})

    def test_add_keeps_every_piece_read_and_adds_only_where_none_stands(self):
        a = HD.Hairpin(staff_index=0, kind="crescendo", x=0, y=0, width=100, height=20, open_spaces=1.0, outline_rms_spaces=0.01)
        same = HS.StrokeHairpin(0, "crescendo", 10, 2, 80, 16, 1.0, 0.01, ((0.0, 0.0), (0.1, 10.0)), 10.0, 3.0)
        other_staff = HS.StrokeHairpin(1, "crescendo", 10, 2, 80, 16, 1.0, 0.01, ((0.0, 0.0), (0.1, 10.0)), 10.0, 3.0)
        elsewhere = HS.StrokeHairpin(0, "diminuendo", 300, 2, 80, 16, 1.0, 0.01, ((0.0, 0.0), (-0.1, 10.0)), 380.0, 3.0)
        got = HS.merge([a], [same, other_staff, elsewhere], "add")
        self.assertEqual(got, [a, other_staff, elsewhere])
        self.assertEqual(HS.merge([a], [same], "alone"), [same])
        self.assertEqual(HS.row_detail(elsewhere)["read_by"], HS.READER)


if __name__ == "__main__":
    unittest.main()
