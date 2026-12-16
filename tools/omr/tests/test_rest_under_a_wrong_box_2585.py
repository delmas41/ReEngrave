"""ROADMAP 2.585 -- a printed rest at the start of a bar is read: a rest-sized piece of ink is measured ALONE before the quarter-space
join pulls a neighbour into it (`OMR_REST_UNDER_A_WRONG_BOX`, default OFF; STAGED GATHER `gather.gather_unboxed_rest_ink`).

REAL PIXELS: `data_rest_under_a_wrong_box_2585.json.gz` holds Litolff cells rebuilt from the 600 dpi page raster exactly as
`measure_extractor._build_measure_cell` builds them (the staff-erased image, packed), the 20261216-night record's own detector boxes on
them and that record's verdicts on those boxes (cut by the lane's `cut_fixture.py`, after 2.561's `step0.build_cell`). The places are
2.561's judged places (`benchmarks/rest-in-the-empty-place-2561-2026-12`): its printed rests nos 3, 19 (Litolff p2 Sean's bar truth
confirms no.3) and the movement rests the alone-first probe found (5/1/0/0, 8/1/0/13, 8/1/1/13: eighth rests by our look at the print),
and its 17 no-rest places (blank paper, notes, accidentals).

Connects (a) a refused rest box releasing its ink and (b) a stemless flag / eighth-shaped arpeggio giving way were micro-tested and NOT
built (each under 3 rests); their places are kept here as sentinels: ON changes nothing there.
"""
import gzip
import json
import os
import pathlib
import types
import unittest
from unittest import mock

import numpy as np

from tools.omr.staged import gather as G
from tools.omr.staged.adjudicators import unboxed_rest as UR

FIX = pathlib.Path(__file__).resolve().parent / "data_rest_under_a_wrong_box_2585.json.gz"
FLAG = "OMR_REST_UNDER_A_WRONG_BOX"
RESTS_GAINED = ("cell/2/0/1/5", "cell/7/1/3/7", "cell/5/1/0/0", "cell/8/1/0/13", "cell/8/1/1/13")   # eighth rests, each joined to a neighbour
NO_REST = ("cell/6/1/6/2", "cell/6/1/6/4", "cell/7/0/10/7", "cell/10/1/7/11", "cell/10/1/10/8", "cell/11/1/7/7", "cell/12/1/7/4",
           "cell/12/1/8/4", "cell/12/1/9/1", "cell/12/1/9/2", "cell/12/1/9/6", "cell/14/0/3/12", "cell/14/0/9/2", "cell/14/0/9/9",
           "cell/14/0/9/11", "cell/14/0/9/13", "cell/14/1/10/6")
NOT_BUILT = ("cell/9/1/7/8", "cell/7/1/1/5")       # (a) a rest box refused `rest_stroke_into_a_head`; (b) a quarter rest boxed `flag8thUp`
_D = {}


def _data():
    if not _D:
        with gzip.open(FIX, "rt") as fh:
            _D.update(json.load(fh))
    return _D


def _cell(key):
    d = _data()[key]
    h, w = d["shape"]
    bits = np.unpackbits(np.frombuffer(bytes.fromhex(d["bits"]), dtype=np.uint8))[: h * w].reshape(h, w)
    img = np.where(bits == 1, 0, 255).astype(np.uint8)
    p = [int(v) for v in key.split("/")[1:]]
    c = types.SimpleNamespace(page_index=p[0], system_index=p[1], staff_index=0, measure_index=p[3], image=img, binary=img,
                              image_no_staff=img, bbox_page_px=tuple(d["bbox_page_px"]),
                              staff_line_ys_canonical=d["staff_line_ys_canonical"], upscale_factor=d["upscale_factor"])
    dets = [types.SimpleNamespace(smufl_name=b["value"][0], x_canonical=b["value"][1], y_canonical=b["value"][2], width_canonical=b["value"][3],
                                  height_canonical=b["value"][4], confidence=b["score"], category="") for b in d["boxes"]]
    return c, dets, p


class _Log:
    def __init__(self):
        self.obs = []

    def observe(self, subject, q, value, **kw):
        self.obs.append((subject, value, kw))

    def abstain(self, subject, q, **kw):
        pass


def clusters(key, flag):
    c, dets, p = _cell(key)
    log = _Log()
    env = dict(os.environ)
    env.pop(FLAG, None)
    if flag is not None:
        env[FLAG] = flag
    with mock.patch.dict(os.environ, env, clear=True):
        G.gather_unboxed_rest_ink(log, [c], {0: (p[1], p[2])}, {"cell/" + "/".join(map(str, p)): dets})
    return log.obs


def shaped(kw):
    return "eighth" if UR.eighth_rest_shaped(kw) else ("quarter" if UR.quarter_rest_shaped(kw) else None)


def place(kw):
    return tuple(round(v) for v in kw["bbox_page_px"])


def new_on(key):
    off = {place(kw) for _s, _v, kw in clusters(key, "0")}
    return [kw for _s, _v, kw in clusters(key, "1") if place(kw) not in off]


class RestSizedPieceMeasuredAloneBeforeTheJoin(unittest.TestCase):
    def test_eighth_rests_joined_to_a_neighbour_are_measured_alone_ON(self):
        for key in RESTS_GAINED:
            got = [kw for kw in new_on(key) if shaped(kw) == "eighth"]
            self.assertEqual(len(got), 1, key)
            self.assertGreaterEqual(got[0]["alone_before_join"], 2, key)

    def test_four_stand_free_of_every_box_and_one_under_a_double_sharp_and_a_ledger(self):
        # p2 Flute 2/0/1/5 (2.561 no.3): the double sharp with no head beside it (2.389 c) and the refused ledger give way at ADJUDICATE
        free = [k for k in RESTS_GAINED if any(kw["coverage"] < UR.TOUCHED_SHARE for kw in new_on(k) if shaped(kw) == "eighth")]
        self.assertEqual(sorted(free), sorted(k for k in RESTS_GAINED if k != "cell/2/0/1/5"))
        (kw,) = new_on("cell/2/0/1/5")
        self.assertEqual(sorted(kw["covered_by"]), ["accidentalDoubleSharp", "ledgerLine"])

    def test_OFF_nothing_rest_shaped_is_filed_there_SEEN_FAILING(self):
        for key in RESTS_GAINED:
            self.assertFalse([kw for _s, _v, kw in clusters(key, "0") if shaped(kw) == "eighth"
                              and kw["coverage"] < UR.TOUCHED_SHARE], key)

    def test_NEVER_a_new_rest_where_none_is_printed(self):
        for key in NO_REST:
            bad = [(shaped(kw), kw["coverage"], kw["covered_by"]) for kw in new_on(key)
                   if shaped(kw) and kw["coverage"] < UR.COVERED_SHARE]
            self.assertFalse(bad, key)

    def test_a_piece_a_standing_rest_box_reads_stays_that_boxs(self):
        new = new_on("cell/2/0/1/4")
        self.assertTrue(new)
        for kw in new:
            self.assertGreaterEqual(kw["coverage"], UR.COVERED_SHARE)

    def test_OFF_and_unset_file_the_same_clusters(self):
        for key in _data():
            self.assertEqual([(s.to_key(), kw["bbox_page_px"]) for s, _v, kw in clusters(key, None)],
                             [(s.to_key(), kw["bbox_page_px"]) for s, _v, kw in clusters(key, "0")], key)


class ConnectsNotBuilt(unittest.TestCase):
    def test_ON_changes_nothing_at_the_a_and_b_places(self):
        for key in NOT_BUILT:
            self.assertFalse([kw for kw in new_on(key) if shaped(kw)], key)


if __name__ == "__main__":
    unittest.main()
