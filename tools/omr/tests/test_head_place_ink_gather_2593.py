"""ROADMAP 2.593 round 2 (flag `OMR_HEAD_PLACE_FROM_INK`, built OFF, now default ON), STAGED GATHER + EVALUATE + EXPORT: with the flag ON no notehead
position inside the staff comes from the box centre (Sean 2026-12-16: "Why do the 76 still use the box center?!"). Every in-staff head is
placed by its own ink, carries the ink's candidate steps (written GUESSED, blue), or its position is NOT READ (an abstention with its margin).

The pages are real crops of Sean's judged heads (Rule 7), the same crops as `test_head_place_ink_2593`, run whole through
`gather_notehead_positions`."""
from __future__ import annotations

import json
import os
import types
import unittest
from unittest import mock

import numpy as np

from tools.omr.staged import consequences, export, gather
from tools.omr.staged import head_place_ink as H
from tools.omr.staged import record as R
from tools.omr.staged.record import ABSTAIN, Log, Q
from tools.omr.types import MeasureCell

DATA = os.path.join(os.path.dirname(__file__), "data", "head_place_2593")
CASES = ("clarinets49", "in_space_stays", "brahms_flute8", "hollow_on_line_stem", "two_readings_bassoon8", "box_over_two_heads")
ON = {H.ENV: "1"}
OFF = {H.ENV: "0"}


def _page(name):
    meta = json.load(open(os.path.join(DATA, "cases.json")))[name]
    z = np.load(os.path.join(DATA, name + ".npz"))
    shape = tuple(int(v) for v in z["shape"])
    ink = np.unpackbits(z["ink"], axis=1)[:, :shape[1]].astype(bool)
    return np.where(ink, 0, 255).astype(np.uint8), meta


def _det(cls, box):
    x0, y0, x1, y1 = box
    return types.SimpleNamespace(smufl_name=cls, x_canonical=x0, y_canonical=y0, width_canonical=x1 - x0, height_canonical=y1 - y0,
                                 x_center=(x0 + x1) / 2.0, y_center=(y0 + y1) / 2.0)


def _gather(img, meta, dets, env, log=None):
    c = MeasureCell(page_index=0, system_index=0, staff_index=0, measure_index=0, image=img, image_no_staff=img,
                    bbox_page_px=(0, 0, img.shape[1], img.shape[0]), staff_line_ys_canonical=list(meta["staff_lines"]), upscale_factor=1.0)
    c.__dict__["binary"] = img
    pws = types.SimpleNamespace(page=types.SimpleNamespace(binary=img, page_index=0))
    log = Log() if log is None else log
    with mock.patch.dict(os.environ, env):
        gather.gather_notehead_positions(log, [c], {0: (0, 0)}, {R.cell(0, 0, 0, 0).to_key(): dets}, pws=pws)
    return log


def _box_step(meta, box):
    L = meta["staff_lines"]
    return ((box[1] + box[3]) / 2.0 - L[0]) / ((L[4] - L[0]) / 8.0)


class NoInStaffPositionFromTheBoxCentre(unittest.TestCase):
    def _check(self, name, extra_boxes=()):
        img, meta = _page(name)
        heads = [(h["cls"], h["box"]) for h in meta["heads"]] + list(extra_boxes)
        log = _gather(img, meta, [_det(c, b) for c, b in heads], ON)
        seen = {"ink": 0, "candidates": 0, "unread": 0}
        for gi, (_cls, box) in enumerate(heads):
            if not (-1.5 < _box_step(meta, box) < 9.5):
                continue
            g = R.glyph(0, 0, 0, 0, gi)
            rows = log.rows(Q.NOTEHEAD_STAFF_POSITION_INK, g)
            if not rows:
                ab = log.refusals(Q.NOTEHEAD_STAFF_POSITION_INK, g)
                self.assertTrue(ab, f"{name} head {gi}: neither a row nor an abstention")
                self.assertEqual(ab[-1].reason, ABSTAIN.HEAD_PLACE_NO_READING)
                self.assertIn("head_place_margin", ab[-1].detail)
                seen["unread"] += 1
                continue
            d = rows[-1].detail or {}
            # THE CHECK: the value is the ink's step, never the box centre's
            if "head_place_from_ink" in d:
                self.assertEqual(rows[-1].value, float(d["head_place_from_ink"]), f"{name} head {gi}")
                seen["ink"] += 1
            elif "head_place_refused" in d:
                # r12, the never: no reading of this head's ink fits -- the place every reader reads, exactly (main's today)
                main = log.rows(Q.NOTEHEAD_STAFF_POSITION, g)
                self.assertTrue(main, f"{name} head {gi}"); self.assertEqual(rows[-1].value, main[-1].value, f"{name} head {gi}")
                self.assertNotIn("head_place_candidates", d)
                seen["unread"] += 1
            elif "head_place_candidates" in d:
                self.assertEqual(rows[-1].value, float(d["head_place_candidates"][0]), f"{name} head {gi}")
                self.assertGreaterEqual(len(d["head_place_candidates"]), 1 if d.get("head_place_bound") else 2)
                seen["candidates"] += 1
            else:
                self.fail(f"{name} head {gi}: an in-staff position with no ink reading behind it (value {rows[-1].value}, detail {d})")
        return log, meta, seen

    def test_every_judged_crop(self):
        tot = {"ink": 0, "candidates": 0, "unread": 0}
        for name in CASES:
            _log, _meta, seen = self._check(name)
            for k in tot:
                tot[k] += seen[k]
        old = (H.GAP_BAND_CHECK, H.INNER_EDGES, H.CENTRE_ORDER)
        try:
            H.GAP_BAND_CHECK = False; H.INNER_EDGES = False; H.CENTRE_ORDER = False   # r5: the inner edge closes this case too                     # the candidate path: Brahms Bassoon bar 8 without the between-heads check
            _log, _meta, seen = self._check("two_readings_bassoon8")
            tot["candidates"] += seen["candidates"]
        finally:
            H.GAP_BAND_CHECK, H.INNER_EDGES, H.CENTRE_ORDER = old
        self.assertGreater(tot["ink"], 0)
        self.assertGreater(tot["candidates"], 0)          # Brahms Bassoon bar 8's upper head

    def test_the_ink_places_the_judged_heads_where_sean_read_them(self):
        for name in CASES:
            log, meta, _ = self._check(name)
            for gi, truth in enumerate(meta["truth"]):
                rows = log.rows(Q.NOTEHEAD_STAFF_POSITION_INK, R.glyph(0, 0, 0, 0, gi))
                if truth is None or not rows:
                    continue
                d = rows[-1].detail or {}
                steps = d.get("head_place_candidates") or [d.get("head_place_from_ink")]
                self.assertIn(truth, steps, f"{name} head {gi}")

    def test_a_box_over_blank_paper_inside_the_staff_is_unread(self):
        # a box on the crop's own blank staff (no head ink there): the ink reads nothing. r12, the never: its ink chooses no step, and the
        # head is written as today (the place every reader reads), the refusal riding on the row -- never a step from the ink
        img, meta = _page("in_space_stays")
        L = meta["staff_lines"]; sp = meta["sp"]
        y0, y1 = (L[1] + L[2]) / 2.0 - 0.5 * sp, (L[1] + L[2]) / 2.0 + 0.5 * sp
        w = int(1.4 * sp)
        # the emptiest head-sized stretch of the crop's own staff (its line crosses it; nothing else)
        x = min(range(0, img.shape[1] - w), key=lambda x: int((img[int(y0):int(y1), x:x + w] == 0).sum()))
        blank = [float(x), y0, float(x + w), y1]
        self.assertLess((img[int(y0):int(y1), x:x + w] == 0).mean(), 0.3)
        log, _m, seen = self._check("in_space_stays", extra_boxes=[("noteheadBlack", blank)])
        gi = len(meta["heads"])
        g = R.glyph(0, 0, 0, 0, gi)
        ink, main = log.rows(Q.NOTEHEAD_STAFF_POSITION_INK, g), log.rows(Q.NOTEHEAD_STAFF_POSITION, g)
        self.assertEqual([r.value for r in ink], [main[-1].value])
        self.assertEqual(ink[-1].detail["head_place_refused"], H.NO_READING_WORDS)
        self.assertNotIn("head_place_candidates", ink[-1].detail)

    def test_control_flag_off_is_todays_box_centre(self):
        img, meta = _page("clarinets49")
        log = _gather(img, meta, [_det(h["cls"], h["box"]) for h in meta["heads"]], OFF)
        for gi, h in enumerate(meta["heads"]):
            d = log.rows(Q.NOTEHEAD_STAFF_POSITION, R.glyph(0, 0, 0, 0, gi))[-1].detail or {}
            self.assertFalse(any(k.startswith("head_place") for k in d))


class TheSeamR10(unittest.TestCase):
    """2.593 r10: with the flag ON the head's place every reader outside `head_place_ink.INK_READERS` reads is filed EXACTLY as with it
    OFF (real pixels, the judged crops); the ink's place is filed beside it."""

    def test_the_unchanged_place_is_byte_for_byte_the_off_place(self):
        for name in CASES:
            img, meta = _page(name)
            dets = [_det(h["cls"], h["box"]) for h in meta["heads"]]
            off, on = _gather(img, meta, dets, OFF), _gather(img, meta, dets, ON)
            for gi in range(len(dets)):
                g = R.glyph(0, 0, 0, 0, gi)
                a = [(r.value, r.detail) for r in off.rows(Q.NOTEHEAD_STAFF_POSITION, g)]
                b = [(r.value, r.detail) for r in on.rows(Q.NOTEHEAD_STAFF_POSITION, g)]
                self.assertEqual(a, b, f"{name} head {gi}")
                self.assertEqual([x.reason for x in off.refusals(Q.NOTEHEAD_STAFF_POSITION, g)],
                                 [x.reason for x in on.refusals(Q.NOTEHEAD_STAFF_POSITION, g)])
                self.assertFalse(off.rows(Q.NOTEHEAD_STAFF_POSITION_INK, g))

    def test_RED_the_ink_place_differs_from_the_off_place_somewhere(self):
        # the control can fail: were the two the same everywhere, the comparison above would prove nothing
        moved = 0
        for name in CASES:
            img, meta = _page(name)
            on = _gather(img, meta, [_det(h["cls"], h["box"]) for h in meta["heads"]], ON)
            for gi in range(len(meta["heads"])):
                g = R.glyph(0, 0, 0, 0, gi)
                a = [r.value for r in on.rows(Q.NOTEHEAD_STAFF_POSITION, g)]
                b = [r.value for r in on.rows(Q.NOTEHEAD_STAFF_POSITION_INK, g)]
                moved += a != b
        self.assertGreater(moved, 0)


class NoFallbackAnywhere(unittest.TestCase):
    def test_no_page_raster_means_unread_not_the_box_centre(self):
        # r12, the never: a head whose ink cannot be measured is written as today (the place every reader reads), saying why
        img, meta = _page("in_space_stays")
        c = MeasureCell(page_index=0, system_index=0, staff_index=0, measure_index=0, image=img, image_no_staff=img,
                        bbox_page_px=(0, 0, img.shape[1], img.shape[0]), staff_line_ys_canonical=list(meta["staff_lines"]), upscale_factor=1.0)
        log = Log()
        with mock.patch.dict(os.environ, ON):
            gather.gather_notehead_positions(log, [c], {0: (0, 0)}, {R.cell(0, 0, 0, 0).to_key(): [_det(h["cls"], h["box"]) for h in meta["heads"]]}, pws=None)
        g = R.glyph(0, 0, 0, 0, 0)
        ink, main = log.rows(Q.NOTEHEAD_STAFF_POSITION_INK, g), log.rows(Q.NOTEHEAD_STAFF_POSITION, g)
        self.assertEqual([r.value for r in ink], [main[-1].value])
        self.assertEqual(ink[-1].detail["head_place_refused"], H.NOT_MEASURABLE_WORDS)
        self.assertIsNone(ink[-1].detail["head_place_ink_margin"])   # not measurable: no margin

    def test_the_stacked_pair_rule_never_moves_a_head_the_ink_placed(self):
        # read 1 route: an ink-placed LOWER head of a stacked pair could be moved a step by 2.516's pair rule afterwards
        held = {0: ("up", 5.0, {"stacked_move_step": 5, "stacked_pair": {"lower_gi": 1, "lower_step": 6, "says": True, "head_below": False,
                                                                           "box_step": 4, "lower_c": 6.6, "fallback": (4.2, {})}}),
                1: ("low", 6.0, {"head_place_from_ink": 6, "head_place_why": "one reading fits"})}
        out = gather._stacked_pair_resolve(held)
        self.assertEqual(out[1][1], 6.0)
        self.assertNotIn("stacked_move_step", out[1][2])


class CandidatesAreWrittenGuessed(unittest.TestCase):
    def _evaluate(self, detail):
        log = Log()
        g = R.glyph(0, 0, 0, 0, 0)
        log.observe(g, Q.NOTEHEAD_STAFF_POSITION, float(detail["head_place_candidates"][0]) if detail else 3.0,
                    reader="geometry", frame="cell:0", **detail)
        staff = R.staff(0, 0, 0)
        cv = consequences._verdict(log, staff, Q.CLEF, "treble", decider="t", reason="t", basis=())
        log.freeze()
        out = consequences.restate_pitch(log, staff, cv)
        rec = export.Record({"record": {"observations": [], "abstentions": [], "verdicts": log.to_json()["verdicts"]}})
        return out, export.stacked_upper_guess_of(rec, g.to_key())

    def test_two_ink_steps_are_blue_carrying_both(self):
        out, gs = self._evaluate({"head_place_candidates": [0, -1]})
        self.assertEqual(out[0].reason, H.GUESS_PITCH_REASON)
        self.assertEqual(out[0].value, "F5")                       # treble, top line
        self.assertEqual(sorted(c.value for c in out[0].candidates), ["F5", "G5"])
        self.assertEqual(gs["rule"], H.GUESS_REASON)
        self.assertEqual(len(gs["candidates"]), 2)

    def test_a_placed_head_stays_plain(self):
        out, gs = self._evaluate({})
        self.assertEqual(out[0].reason, "position_and_clef")
        self.assertIsNone(gs)


class ArcClaimSetAside(unittest.TestCase):
    """2.593 r3: the arcs' traced runs (`Q.SYSTEM_ARC` detail `trace`, filed by `gather_system_arcs` BEFORE the head positions) are read as
    pixels and set aside before the head is measured. Real pixels: Litolff p2 Horns bar 32 (Sean: line 8), the mark under it given as the trace."""

    def test_a_traced_run_filed_before_is_set_aside(self):
        img, meta = _page("horns32_dynamic_below")
        hb = meta["heads"][0]["box"]; sp = meta["sp"]
        dets = [_det(h["cls"], h["box"]) for h in meta["heads"]]
        ink = img == 0
        trace = []
        for x in range(int(hb[0] - sp), int(hb[2] + sp)):
            ys = np.flatnonzero(ink[int(hb[3] + 0.15 * sp):, x])
            if len(ys):
                y0 = int(hb[3] + 0.15 * sp) + int(ys[0]); y1 = y0
                while y1 + 1 < ink.shape[0] and ink[y1 + 1, x]: y1 += 1
                trace.append([x, y0, y1])
        old = H.EDGE_JOINED
        try:
            H.EDGE_JOINED = False                               # the measure alone would read the mark under the head as its ink
            g = R.glyph(0, 0, 0, 0, 0)
            bare = _gather(img, meta, dets, ON)
            # the control fails where it should: no reading passes -- r12, the never: the head is written as today, the steps its own
            # ink covers riding on the row (never chosen by the ink)
            br = bare.rows(Q.NOTEHEAD_STAFF_POSITION_INK, g)
            self.assertTrue(br); bd = br[-1].detail or {}
            self.assertNotIn("head_place_from_ink", bd); self.assertEqual(bd.get("head_place_refused"), H.NO_READING_WORDS)
            self.assertIn(meta["truth"][0], bd["head_place_ink_steps"])
            log = Log()
            log.observe(R.glyph(0, 0, 0, 0, 99), Q.SYSTEM_ARC, "slur", reader=R.READERS.CV_SYSTEM_ARC, frame="page", score=None, trace=trace)
            got = _gather(img, meta, dets, ON, log=log)
            rows = got.rows(Q.NOTEHEAD_STAFF_POSITION_INK, g)
            self.assertTrue(rows)
            self.assertEqual(rows[-1].value, float(meta["truth"][0]))
            self.assertEqual((rows[-1].detail or {}).get("head_place_from_ink"), meta["truth"][0])
        finally:
            H.EDGE_JOINED = old


if __name__ == "__main__":
    unittest.main()
