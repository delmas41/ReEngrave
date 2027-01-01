"""ROADMAP 2.635 (A), flag `OMR_OFF_STAFF_BY_THE_NOTES_OWN_INK` (landed ON 2026-12-24; deny-list). STAGED GATHER + ADJUDICATE.

THE RULE (in a musician's words): a note at the staff's edge is on the first ledger line when a short line runs through its head and
shows past it, and in the first space when no such line is there -- read from the note's own ink, NEVER from the middle of its box;
NEVER a ledger line invented (a head touching the staff's outer line with no ledger line is an on-staff note, Sean 2026-10-01); where
the ink cannot say the reader is silent and today's answer stands as it is, counted.

Every control here is a REAL judged head (CLAUDE.md rule 7): its pixels cut from the page as the 2.631 finder read it (Otsu's threshold
of the page's grey raster), saved in `data_off_staff_own_ink_2_635.npz` with its box, its staff's lines and the page's own sizes
(the cut reads exactly as the whole page does: checked when the fixture was made). The places are his (ledger FINDINGS, 2.631 round 8 /
2.635 dry runs): Litolff full size p7 Viola 228 and p9 Trumpet 278 on ledger 1 with the box in the first space; p9 Oboe 289 in the first
space with the box on ledger 1 (refused today); p9 Viola 293 on ledger 1, the ink cannot say; Brahms p4 Horn 78 and Litolff p8 Oboe 248
in the first space, right today, two of the 20 heads the pipeline's own ledger reader would have moved.
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

import cv2
import numpy as np

from tools.omr.annotate import far_head_reader as FH
from tools.omr.annotate import first_ledger_ink as FL
from tools.omr.annotate import ledger_grid as LG
from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401 -- registers decisions
from tools.omr.staged import gather
from tools.omr.staged.record import Log, Outcome, Q, READERS, cell as R_cell, glyph as R_glyph, page as R_page

FIX = pathlib.Path(__file__).with_name("data_off_staff_own_ink_2_635.npz")
ENV = LG.OFF_STAFF_OWN_INK_ENV
_Z = np.load(FIX)


def head(name):
    shp = tuple(int(v) for v in _Z[name + "__shape"])
    ink = np.unpackbits(_Z[name + "__bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    meta = json.loads(str(_Z[name + "__meta"]))
    return ink, [float(v) for v in _Z[name + "__box"]], [float(v) for v in _Z[name + "__lines"]], meta


def read(name):
    ink, box, lines, m = head(name)
    return LG.first_ledger_or_first_space(ink, box, lines, m["pos"], m["kind"], m["sizes"])


# ── the reading itself (the port of the finder; pure) ──────────────────────────────────────────────────────────────────────────────

class TestTheReading(unittest.TestCase):
    def test_a_ledger_1_note_whose_box_sits_short_reads_on_the_line(self):
        for name in ("viola_228_lost", "trumpet_278_lost"):
            r = read(name)
            self.assertEqual(r["answer"], FL.LEDGER_1, (name, r.get("why")))
            self.assertEqual(r["position"], 10, name)              # below the staff: ledger 1 is half-step 10, never the box's 9

    def test_its_twin_on_the_line_stays_on_the_line(self):
        r = read("viola_228_twin")
        self.assertEqual((r["answer"], r["position"]), (FL.LEDGER_1, 10))

    def test_a_first_space_note_the_box_put_on_ledger_1_reads_the_first_space(self):
        r = read("oboe_289_lost")
        self.assertEqual((r["answer"], r["position"]), (FL.FIRST_SPACE, -1))

    def test_its_first_space_twin_stays_in_the_first_space(self):
        for name in ("oboe_290_twin", "oboe_248_litolff"):
            r = read(name)
            self.assertEqual((r["answer"], r["position"]), (FL.FIRST_SPACE, -1), name)

    @mock.patch.dict(os.environ, {"OMR_LEDGER_LINE_THROUGH_THE_HEADS_MIDDLE": "0"})   # 2.727 (ON since 2026-12-31) reads Viola 293 and Horn 78: its own tests
    def test_where_the_ink_cannot_say_the_reader_is_silent(self):
        for name in ("viola_293_silent", "horn_78_brahms"):
            r = read(name)
            self.assertIsNone(r["answer"], name)
            self.assertIsNone(r["position"], name)
            self.assertTrue(r["why"], name)

    def test_the_answer_is_not_the_box_middle(self):
        """The same ink with the box moved half a space toward the staff reads the same line: the box only says where to look."""
        ink, box, lines, m = head("viola_228_twin")
        sp = (lines[-1] - lines[0]) / 4.0
        moved = [box[0], box[1] - sp / 2.0, box[2], box[3] - sp / 2.0]
        r = LG.first_ledger_or_first_space(ink, moved, lines, m["pos"] - 1, m["kind"], m["sizes"])
        self.assertEqual(r["answer"], FL.LEDGER_1, r.get("why"))

    def test_no_ledger_line_is_invented(self):
        """Sean 2026-10-01: a head touching the staff's outer line with no ledger line is an on-staff note. The ledger-1 head with its
        short line ERASED (only the head's own ink and the staff kept) never reads ledger 1."""
        ink, box, lines, m = head("viola_228_lost")
        x0, y0, x1, y1 = [int(round(v)) for v in box]
        keep = np.zeros_like(ink)
        sp = (lines[-1] - lines[0]) / 4.0
        lt = int(round(m["sizes"]["lt"]))
        for y in lines:                                            # the five staff lines
            keep[int(y) - lt:int(y) + lt + 1, :] = True
        blank = ink & keep
        cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
        cv2.ellipse(blank.view(np.uint8), (cx, cy + int(sp * 0.25)), (int((x1 - x0) / 2), int((y1 - y0) / 2.4)), -20, 0, 360, 1, -1)
        r = LG.first_ledger_or_first_space(blank.astype(bool), box, lines, m["pos"], m["kind"], m["sizes"])
        self.assertNotEqual(r["answer"], FL.LEDGER_1, r)

    def test_a_missing_page_size_is_silence_never_a_borrowed_size(self):
        ink, box, lines, m = head("viola_228_lost")
        sz = dict(m["sizes"], Hb=None)
        r = LG.first_ledger_or_first_space(ink, box, lines, m["pos"], "black", sz)
        self.assertIsNone(r["answer"])
        self.assertEqual(r["why"], "no_page_size_for_this_kind")


# ── the switch ──────────────────────────────────────────────────────────────────────────────────────────────────────────────────────

class TestTheSwitch(unittest.TestCase):
    def test_the_switch_is_a_deny_list(self):
        """Landed ON 2026-12-24: unset (or empty, or any other value) is ON; 0/false/no/off is the old reader."""
        for v, on in (("1", True), ("true", True), ("YES", True), ("on", True), ("", True), ("banana", True),
                      ("0", False), ("false", False), ("FALSE", False), ("off", False), ("no", False)):
            with mock.patch.dict(os.environ, {ENV: v}):
                self.assertIs(LG.off_staff_by_own_ink_enabled(), on, v)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(ENV, None)
            self.assertTrue(LG.off_staff_by_own_ink_enabled())


# ── GATHER: the real chain on the real cut, files a fact and decides nothing ──────────────────────────────────────────────────────

class _Det:
    def __init__(self, box, name):
        self.smufl_name = name
        self.category = "notehead"
        self.confidence = 0.9
        self.x_canonical, self.y_canonical = box[0], box[1]
        self.width_canonical = box[2] - box[0]
        self.height_canonical = box[3] - box[1]


class _Cell:
    def __init__(self, shape):
        self.page_index, self.staff_index, self.measure_index = 0, 0, 0
        self.bbox_page_px = (0.0, 0.0, float(shape[1]), float(shape[0]))
        self.upscale_factor = 1.0


class _Staff:
    staff_index = 0

    def __init__(self, lines):
        self.line_ys = lines


class _PageImg:
    page_index = 0

    def __init__(self, ink):
        self.rgb = cv2.cvtColor(np.where(ink, 0, 255).astype(np.uint8), cv2.COLOR_GRAY2RGB)


class _Pws:
    def __init__(self, ink, lines):
        self.page = _PageImg(ink)
        self.staves = [_Staff(lines)]


class _PooledPage(FH.FarHeadPage):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.samples = [dict(long_sp=1.4, short_sp=1.05, tilt=28.0)] * 8


def gather_one(name, on):
    ink, box, lines, m = head(name)
    log = Log()
    g = R_glyph(0, 0, 0, 0, 0)
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION, float(m["pos"]), reader="geometry", frame="cell:0", residual=0.0, rounded=int(m["pos"]))
    sz = m["sizes"]
    pg = R_page(0)
    log.observe(pg, Q.PAGE_SIZE, "black", reader=READERS.PAGE_SIZES, frame="page", kind="black",
                width_sp=dict(median=sz["Wb"]), height_sp=dict(median=sz["Hb"]))
    if sz.get("Hh") is not None:
        log.observe(pg, Q.PAGE_SIZE, "half", reader=READERS.PAGE_SIZES, frame="page", kind="half",
                    width_sp=dict(median=sz["Wh"]), height_sp=dict(median=sz["Hh"]))
    log.observe(pg, Q.PAGE_SIZE, "staff_line", reader=READERS.PAGE_SIZES, frame="page", thickness_px=dict(median=sz["lt"]))
    env = {ENV: "1"} if on else {ENV: "0"}      # landed ON 2026-12-24: the old reader is the explicit 0
    with mock.patch.dict(os.environ, env):
        with mock.patch.object(FH, "FarHeadPage", _PooledPage):
            census = gather.gather_far_head_ledger_positions(log, _Pws(ink, lines), [_Cell(ink.shape)], {0: (0, 0)},
                                                             {R_cell(0, 0, 0, 0).to_key(): [_Det(box, m["cls"])]})
    return log, g, census


def decide(log, g, on):
    spec = adjudicate.REGISTRY[Q.NOTEHEAD_POSITION]
    log.freeze()
    with mock.patch.dict(os.environ, {ENV: "1"} if on else {ENV: "0"}):
        if g not in adjudicate.subjects_for(log, spec):
            return None
        return adjudicate.adjudicate_one(log, spec, g)


def fact(log, g):
    return [(r.value, (r.detail or {}).get("position")) for r in log.rows(Q.OFF_STAFF_BY_OWN_INK, g)], \
           [(r.reason, (r.detail or {}).get("why")) for r in log.refusals(Q.OFF_STAFF_BY_OWN_INK, g)]


class TestGatherFilesTheFact(unittest.TestCase):
    def test_switch_0_files_nothing_new(self):
        for name in ("viola_228_lost", "oboe_289_lost", "viola_293_silent", "oboe_290_twin"):
            log, g, _c = gather_one(name, on=False)
            self.assertEqual(fact(log, g), ([], []), name)
            self.assertEqual(log.rows(Q.OFF_STAFF_BY_OWN_INK, R_page(0)), (), name)

    def test_a_ledger_1_note_the_box_put_in_the_first_space_is_filed_on_its_line(self):
        log, g, census = gather_one("viola_228_lost", on=True)
        self.assertEqual(fact(log, g), ([("ledger_1", 10)], []))
        self.assertEqual(census["far"], 0)                          # who the ledger reader is asked about is still the box's

    def test_a_first_space_note_the_box_put_in_the_first_space_files_only_the_page_count(self):
        log, g, _c = gather_one("oboe_290_twin", on=True)
        self.assertEqual(fact(log, g), ([], []))
        census = log.rows(Q.OFF_STAFF_BY_OWN_INK, R_page(0))
        self.assertEqual(len(census), 1)
        self.assertEqual((census[0].detail["asked"], census[0].detail["first_space"]), (1, 1))

    def test_a_first_space_note_the_box_put_on_ledger_1_is_filed_in_the_first_space(self):
        log, g, census = gather_one("oboe_289_lost", on=True)
        self.assertEqual(fact(log, g), ([("first_space", -1)], []))
        self.assertEqual(census["far"], 1)                          # its far reading is filed as before

    @mock.patch.dict(os.environ, {"OMR_LEDGER_LINE_THROUGH_THE_HEADS_MIDDLE": "0"})   # 2.727 (ON since 2026-12-31) reads Viola 293 and Horn 78: its own tests
    def test_a_silent_head_in_the_first_space_files_nothing_on_the_head_and_is_counted(self):
        for name in ("viola_293_silent", "horn_78_brahms"):
            log, g, _c = gather_one(name, on=True)
            self.assertEqual(fact(log, g), ([], []), name)
            c = log.rows(Q.OFF_STAFF_BY_OWN_INK, R_page(0))[0].detail
            self.assertEqual((c["asked"], c["silent"]), (1, 1), name)


# ── ADJUDICATE: the place follows the fact where it speaks; today's path where it does not ────────────────────────────────────────

class TestThePlace(unittest.TestCase):
    def test_a_ledger_1_note_whose_box_sits_short_is_placed_on_the_line(self):
        for name in ("viola_228_lost", "trumpet_278_lost"):
            log, g, _c = gather_one(name, on=True)
            v = decide(log, g, on=True)
            self.assertEqual((v.outcome, v.value, v.reason), (Outcome.DECIDED, 10, "off_staff_by_the_notes_own_ink"), name)
            self.assertEqual(v.detail["geometry_position"], 9)

    def test_switch_0_a_ledger_1_note_whose_box_sits_short_has_no_place_ruling_as_today(self):
        log, g, _c = gather_one("viola_228_lost", on=False)
        self.assertIsNone(decide(log, g, on=False))

    def test_oboe_289_reads_the_first_space_and_is_no_longer_refused(self):
        log, g, _c = gather_one("oboe_289_lost", on=True)
        v = decide(log, g, on=True)
        self.assertEqual((v.outcome, v.value, v.reason), (Outcome.DECIDED, -1, "off_staff_by_the_notes_own_ink"))

    def test_its_twin_on_the_line_keeps_its_line(self):
        log, g, _c = gather_one("viola_228_twin", on=True)
        v = decide(log, g, on=True)
        self.assertEqual((v.outcome, v.value), (Outcome.DECIDED, 10))

    @mock.patch.dict(os.environ, {"OMR_LEDGER_LINE_THROUGH_THE_HEADS_MIDDLE": "0"})   # 2.727 (ON since 2026-12-31) reads Viola 293 and Horn 78: its own tests
    def test_a_silent_head_keeps_todays_answer_exactly(self):
        """Viola 293 and Brahms Horn 78 (one of the 20 the pipeline's own reader would have moved): ON gives the very verdict unset
        gives -- here none at all, as today."""
        for name in ("viola_293_silent", "horn_78_brahms", "oboe_290_twin", "oboe_248_litolff"):
            log_on, g, _c = gather_one(name, on=True)
            log_off, g2, _c = gather_one(name, on=False)
            von, voff = decide(log_on, g, on=True), decide(log_off, g2, on=False)
            self.assertEqual(None if von is None else (von.outcome, von.value, von.reason),
                             None if voff is None else (voff.outcome, voff.value, voff.reason), name)
            self.assertIsNone(von, name)

    def test_a_silent_fact_on_a_ledger_1_box_leaves_todays_ruling(self):
        log = Log()
        g = R_glyph(0, 0, 0, 0, 0)
        log.observe(g, Q.FAR_HEAD_LEDGER_POSITION, -2, reader="ledger_farhead", frame="cell:0", ledger_reason="x", geometry_position=-2)
        log.abstain(g, Q.OFF_STAFF_BY_OWN_INK, reader=READERS.FIRST_LEDGER_INK, frame="page", reason="no_reading", why="head_meets_no_line",
                    box_position=-2, position=None)
        v = decide(log, g, on=True)
        self.assertEqual((v.outcome, v.value, v.reason), (Outcome.DECIDED, -2, "ledger_position"))

    def test_switch_off_at_adjudicate_ignores_a_filed_fact(self):
        log, g, _c = gather_one("oboe_289_lost", on=True)
        v = decide(log, g, on=False)
        self.assertNotEqual(v.reason, "off_staff_by_the_notes_own_ink")


if __name__ == "__main__":
    unittest.main()
