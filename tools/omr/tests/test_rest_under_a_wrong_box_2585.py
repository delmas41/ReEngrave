"""ROADMAP 2.585 -- a printed rest at the start of a bar is read: three connects 2.561 found (`OMR_REST_UNDER_A_WRONG_BOX`, default OFF).

REAL PIXELS: `data_rest_under_a_wrong_box_2585.json.gz` holds Litolff cells rebuilt from the 600 dpi page raster exactly as
`measure_extractor._build_measure_cell` builds them (the staff-erased image, packed), the 20261216-night record's own detector boxes on
them and that record's verdicts on those boxes (cut by `scratchpad/l2585/cut_fixture.py`, after 2.561's `step0.build_cell`). The rests
named here were looked at on the print by lanes 2.561 and 2.585 (ours, not Sean's: these pages are outside his bar truth).

(a) NOT BUILT (2 rests on the movement): a rest box refused for what its BOX got wrong would leave its ink to the rest's own reader. Litolff p9 Violin `cell/9/1/7/8` (an eighth
    rest; its `rest8th` box refused `rest_stroke_into_a_head`). (p10 Oboe `cell/10/0/1/7`, a quarter rest under a `restWhole` box refused
    `rest_has_a_stem`, is in the fixture but the rebuilt cell does not reproduce the night record's cluster there, so it is not tested.) NEVER where the refusal names the ink as another mark's (a stem's flag, a page claim).
(b) A flag box that touches no stem gives way to the rest's shape under it (p7 Oboe `cell/7/1/1/5`, a quarter rest boxed `flag8thUp`);
    an arpeggio box on an eighth rest's shape gives way (p5 Violin `cell/5/0/3/8`). NEVER the quarter shape's head-beside guard
    (p15 Trumpet `cell/15/1/5/7` stays unread: a sharp beside its head passes the quarter windows).
(c) A rest-sized piece is measured alone where the quarter-space join pulled a neighbour into it (p7 Bassoon `cell/7/1/3/7`, p8
    `cell/8/1/1/13`: eighth rests). NEVER a new rest where no rest is printed (p14 `cell/14/0/9/9` a quarter note, p12 `cell/12/1/9/1`
    blank paper), and a piece a standing rest box already reads stays read by that box (p2 `cell/2/0/1/4`).
"""
import gzip
import json
import os
import pathlib
import types
import unittest
from types import SimpleNamespace as NS
from unittest import mock

import numpy as np

from tools.omr.staged import gather as G
from tools.omr.staged.adjudicators import unboxed_rest as UR
from tools.omr.staged.record import Kind, Outcome, Q, Scope, Subject

FIX = pathlib.Path(__file__).resolve().parent / "data_rest_under_a_wrong_box_2585.json.gz"
FLAG = "OMR_REST_UNDER_A_WRONG_BOX"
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


def clusters(key, on):
    c, dets, p = _cell(key)
    log = _Log()
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
        G.gather_unboxed_rest_ink(log, [c], {0: (p[1], p[2])}, {"cell/" + "/".join(map(str, p)): dets})
    return log.obs


def shaped(kw):
    return "eighth" if UR.eighth_rest_shaped(kw) else ("quarter" if UR.quarter_rest_shaped(kw) else None)


class Ev:
    """The evidence the decision reads, from the real rows: the cluster's own `Q.UNBOXED_REST_SHAPE` (the reader re-run on the real
    pixels), the cell's detector boxes and the night record's verdicts on them."""

    def __init__(self, key, cluster_kw, verdict_edit=None):
        d = _data()[key]
        p = [int(v) for v in key.split("/")[1:]]
        self.subject = Subject.from_key("glyph/%d/%d/%d/%d/350000" % tuple(p))
        self.obs = [NS(id="obs:shape", subject=self.subject, quantity=Q.UNBOXED_REST_SHAPE, value=cluster_kw["height_spaces"], detail=cluster_kw)]
        self.obs += [NS(id="obs:%s" % b["subject"], subject=Subject.from_key(b["subject"]), quantity=Q.GLYPH_BOX, value=b["value"],
                        detail={"bbox_page_px": b["bbox_page_px"]}) for b in d["boxes"]]
        self.vrds = []
        for v in d["verdicts"]:
            v = dict(v)
            if verdict_edit:
                v = verdict_edit(v)
            self.vrds.append(NS(subject=Subject.from_key(v["subject"]), quantity=v["quantity"], outcome=Outcome(v["outcome"]),
                                value=v["value"], reason=v["reason"], detail={}))

    def rows(self, q, scope=None, subject=None):
        out = [r for r in self.obs if r.quantity == q]
        if subject is None:
            return [r for r in out if r.subject == self.subject] if q != Q.GLYPH_BOX else out
        if scope == Scope.SELF_AND_DESCENDANTS:
            return [r for r in out if subject.contains(r.subject)]
        return [r for r in out if r.subject == subject]

    def verdict(self, q, subject=None):
        sub = subject or self.subject
        got = [v for v in self.vrds if v.quantity == q and v.subject == sub]
        return got[-1] if got else None


def the_cluster(key, kind):
    got = [kw for _s, _v, kw in clusters(key, False) if shaped(kw) == kind and kw["coverage"] >= UR.TOUCHED_SHARE]
    assert len(got) == 1, (key, [(shaped(kw), kw["coverage"], kw["covered_by"]) for _s, _v, kw in clusters(key, False)])
    return got[0]


def left(key, kind, on, edit=None):
    kw = the_cluster(key, kind)
    ev = Ev(key, kw, edit)
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
        gave = []
        return UR._cover_left(ev, kw, quarter=(kind == "quarter"), wrong_box_gave=gave), gave


# ── (a) ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
class RefusedRestBoxIsNotReleased_NotBuilt(unittest.TestCase):
    """(a) was micro-tested and not built: ON, the refused box still hides the ink (2 rests on the whole movement; bar 3)."""

    def test_ON_the_refused_box_still_hides_the_ink(self):
        self.assertIsNone(left("cell/9/1/7/8", "eighth", True)[0])
        self.assertIsNone(left("cell/9/1/7/8", "eighth", False)[0])


# ── (b) ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
class StemlessFlagAndEighthShapedArpeggioGiveWay(unittest.TestCase):
    def _flag_refused(self, v):
        return dict(v, outcome="decided", value=True, reason=UR.FLAG_ON_NO_STEM_REASON) if v["subject"] == "glyph/7/1/1/5/6" else v

    def _flag_row(self):
        return [b for b in _data()["cell/7/1/1/5"]["boxes"] if b["subject"] == "glyph/7/1/1/5/6"][0]

    def test_quarter_rest_under_a_flag_box_on_no_stem_ON(self):
        got, gave = left("cell/7/1/1/5", "quarter", True, self._flag_refused)
        self.assertIsNotNone(got)
        self.assertEqual(gave, ["glyph/7/1/1/5/6"])

    def test_a_flag_box_that_stands_keeps_the_ink_SEEN_FAILING(self):
        self.assertIsNone(left("cell/7/1/1/5", "quarter", True)[0])

    def test_the_flag_box_stands_on_rest_shaped_ink(self):
        kw = the_cluster("cell/7/1/1/5", "quarter")
        ev = Ev("cell/7/1/1/5", kw)
        self.assertIsNotNone(UR.eighth_rest_under_box(ev, self._flag_row()["bbox_page_px"], shaped=lambda d: UR.rest_shaped(d, quarter=True)))

    def test_the_flag_refusal_needs_the_ink_free_of_any_stem(self):
        from tools.omr.staged.adjudicators import family_precision as F
        kw = the_cluster("cell/7/1/1/5", "quarter")
        ev = Ev("cell/7/1/1/5", kw)
        ev.subject = Subject.from_key("glyph/7/1/1/5/6")
        ev.obs.append(NS(id="obs:gs", subject=ev.subject, quantity=Q.GLYPH_STROKES, value=[0], detail={"page_ink": [[11, 40]]}))
        for state, refused in (("free", True), ("flag", False), ("cannot_tell", False)):
            with mock.patch.dict(os.environ, {FLAG: "1"}), \
                    mock.patch.object(F, "_rest_flag_page_strokes", lambda e, p: {}), \
                    mock.patch("tools.omr.staged.rest_flag.measure", lambda own, s, h, st=state: {"state": st, "own": [11]}):
                got = F._flag_on_no_stem_over_a_rest(ev, {})
            self.assertEqual(got is not None, refused, state)
        with mock.patch.dict(os.environ, {FLAG: "0"}):
            self.assertIsNone(F._flag_on_no_stem_over_a_rest(ev, {}))

    def test_eighth_rest_under_an_arpeggio_box(self):
        kw = the_cluster("cell/5/0/3/8", "eighth")
        ev = Ev("cell/5/0/3/8", kw)
        arp = [b for b in _data()["cell/5/0/3/8"]["boxes"] if b["value"][0] == "arpeggiato"][0]
        self.assertIsNotNone(UR.eighth_rest_under_box(ev, arp["bbox_page_px"]))

    def test_NEVER_the_quarter_head_beside_guard_relaxed(self):
        rows = [kw for _s, _v, kw in clusters("cell/15/1/5/7", False) if "arpeggiato" in kw["covered_by"]]
        self.assertTrue(rows)
        for kw in rows:
            self.assertIsNone(shaped(kw))


# ── (c) ───────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
class RestSizedPieceMeasuredAloneBeforeTheJoin(unittest.TestCase):
    def _new(self, key):
        off = {tuple(round(v) for v in kw["bbox_page_px"]) for _s, _v, kw in clusters(key, False)}
        return [kw for _s, _v, kw in clusters(key, True) if tuple(round(v) for v in kw["bbox_page_px"]) not in off]

    def test_eighth_rests_joined_to_a_neighbour_are_read_alone_ON(self):
        for key in ("cell/7/1/3/7", "cell/8/1/1/13"):
            new = [kw for kw in self._new(key) if shaped(kw) == "eighth" and kw["coverage"] < UR.TOUCHED_SHARE]
            self.assertEqual(len(new), 1, key)
            self.assertGreaterEqual(new[0]["alone_before_join"], 2)

    def test_OFF_nothing_is_filed_there_SEEN_FAILING(self):
        for key in ("cell/7/1/3/7", "cell/8/1/1/13"):
            self.assertFalse([kw for _s, _v, kw in clusters(key, False) if shaped(kw) == "eighth" and kw["coverage"] < UR.TOUCHED_SHARE], key)

    def test_NEVER_a_new_rest_where_none_is_printed(self):
        for key in ("cell/14/0/9/9", "cell/12/1/9/1"):
            self.assertFalse([kw for kw in self._new(key) if shaped(kw) and kw["coverage"] < UR.TOUCHED_SHARE], key)

    def test_a_piece_a_standing_rest_box_reads_stays_that_boxs(self):
        new = self._new("cell/2/0/1/4")
        self.assertTrue(new)
        for kw in new:
            self.assertGreaterEqual(kw["coverage"], UR.COVERED_SHARE)

    def test_OFF_files_exactly_what_the_flag_unset_files(self):
        for key in _data():
            c, dets, p = _cell(key)
            log = _Log()
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop(FLAG, None)
                G.gather_unboxed_rest_ink(log, [c], {0: (p[1], p[2])}, {"cell/" + "/".join(map(str, p)): dets})
            self.assertEqual([(s.to_key(), kw["bbox_page_px"]) for s, _v, kw in log.obs],
                             [(s.to_key(), kw["bbox_page_px"]) for s, _v, kw in clusters(key, False)], key)


if __name__ == "__main__":
    unittest.main()
