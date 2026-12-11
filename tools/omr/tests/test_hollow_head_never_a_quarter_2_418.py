"""ROADMAP 2.418 -- a hollow head is never written as a plain quarter (STAGED ADJUDICATE, `rhythm`, `OMR_HOLLOW_HEAD_NEVER_A_QUARTER`, default ON since 2026-12-10).

THE RULE, as a musician says it: a head with white paper inside its oval, standing on a stem, is a half note. Two places the file wrote such
a head a plain quarter (census 2.403 bars 20 and 28 on the 20261208-night Litolff record):
(a) the detector box stood on the head's upper rim and read BLACK while the head's own ink holds a slit (Litolff p5 `glyph/5/0/5/14/3`; Sean
    judged two halves of this kind, `lit:4/0/1/5/5` and `lit:8/0/1/2/1`, in 2.400's fixture) -- now written blue, a half, the quarter beside it;
(b) the box and the own ink both read hollow but the stem is joined by ink only AFTER the duration (Litolff p8 `glyph/8/1/7/2/0`) -- the stem
    the ink joins is the head's stem here too.
NEVER: a head with a beam on its stem, a head with no stem, a thin slit or a narrow oval, Sean's black heads whose own ink reads hollow.
Every case is a real mark: readings frozen from the 20261208-night record (`fixtures/hollow_head_never_a_quarter_2_418.json`) and Sean's judged
heads in `fixtures/white_inside_head_2_400.json`. Each positive has a control that fails with the flag off.
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged.adjudicators import rhythm
from tools.omr.staged.record import READERS, Log, Outcome, Q
from tools.omr.tests.stroke_map_fixture import file_note_ink, file_strokes, strokes_from_boxes
from tools.omr.tests.test_staged_head_fill_first_2_148 import _head

HERE = pathlib.Path(__file__).parent / "fixtures"
CENSUS = json.loads((HERE / "hollow_head_never_a_quarter_2_418.json").read_text())["cases"]
JUDGED = json.loads((HERE / "white_inside_head_2_400.json").read_text())["cases"]
FLAG = rhythm.HOLLOW_HEAD_NEVER_A_QUARTER_ENV


def _own_ink(log, g, oi):
    log.observe(g, Q.HEAD_INK, oi["value"], reader=READERS.CV_HEAD_INK, frame="cell:0", margin=oi["margin"], slit=oi["slit"],
                extent_sp=oi["extent_sp"], foreign_share=oi.get("foreign_share") or 0.0)


def _replay(c, on, beam=False, stem=True, share=None, slit=None, width=None):
    """A head-sized head on its own stem carrying the record's two reads, through ADJUDICATE (2.400's replay)."""
    log = Log()
    br, oi = c["box_read"], dict(c["own_ink"])
    if slit is not None:
        oi["slit"] = slit
    if width is not None:
        oi["extent_sp"] = [width, oi["extent_sp"][1]]
    g = _head(log, share=br["rows_share"] if share is None else share, stem=stem)
    if stem:
        file_note_ink(log, (100, 90, 20, 16), sp=16, side="up", beams=1 if beam else 0)
    _own_ink(log, g, oi)
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
        adjudicate.run(log)
    return log.verdict(Q.DURATION, g)


def _written(v):
    return v.value["written"] if v.outcome is Outcome.DECIDED else {c.value["written"] for c in v.candidates}


def _guess(v):
    return (v.detail or {}).get(rhythm.HEAD_INK_GUESS_KEY)


class TheBoxOnTheRimReadBlack(unittest.TestCase):
    """(a)"""

    def test_the_controls_are_real_marks(self):
        self.assertIn("lit:5/0/5/14/3", CENSUS)
        self.assertEqual(CENSUS["lit:5/0/5/14/3"]["box_read"]["rows_share"], 0.0)
        self.assertEqual(sorted(k for k, c in JUDGED.items() if c["group"] == "half_box_read_black"), ["lit:4/0/1/5/5", "lit:8/0/1/2/1"])

    def test_RED_flag_off_the_census_head_is_a_plain_read_quarter(self):
        c = CENSUS["lit:5/0/5/14/3"]
        v = _replay(c, on=False)
        self.assertEqual((v.outcome, _written(v)), (Outcome.DECIDED, 1.0))
        self.assertIsNone(_guess(v))

    def test_GREEN_on_the_census_head_is_a_half_held_blue_with_the_quarter_beside_it(self):
        v = _replay(CENSUS["lit:5/0/5/14/3"], on=True)
        self.assertEqual((v.outcome, v.reason, v.value["written"]), (Outcome.DECIDED, "head_reads_disagree", 2.0))
        g = _guess(v)
        self.assertTrue(g["marks_blue"])
        self.assertEqual(g["rule"], rhythm.HOLLOW_HEAD_NEVER_A_QUARTER_RULE)
        self.assertEqual(sorted(x["written"] for x in g["candidates"]), [1.0, 2.0])

    def test_RED_and_GREEN_both_halves_Sean_judged_that_the_box_read_black(self):
        for k, c in JUDGED.items():
            if c["group"] != "half_box_read_black":
                continue
            off, on = _replay(c, on=False), _replay(c, on=True)
            self.assertEqual((off.outcome, _written(off)), (Outcome.DECIDED, 1.0), k)
            self.assertEqual((on.outcome, on.value["written"]), (Outcome.DECIDED, 2.0), k)
            self.assertTrue(_guess(on)["marks_blue"], k)

    def test_NEVER_a_black_head_Sean_judged_whose_own_ink_reads_hollow(self):
        """His eighths (slit 0.21-0.33) and the Brahms fused pairs stay as they are, beam or not."""
        for k, c in JUDGED.items():
            if c["group"] != "black_own_ink_hollow":
                continue
            for beam in (False, True):
                off, on = _replay(c, on=False, beam=beam), _replay(c, on=True, beam=beam)
                if k == "lit:2/1/10/0/14" and not beam:
                    continue                  # slit 0.62: a box around heads whose beam stands on the stem in the print; asked with the beam below
                self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value), (k, beam))

    def test_NEVER_a_head_with_a_beam_on_its_stem(self):
        for k in ("lit:5/0/3/15/5", "lit:4/0/1/5/5", "lit:8/0/1/2/1"):
            c = {**JUDGED, **CENSUS}[k]
            off, on = _replay(c, on=False, beam=True), _replay(c, on=True, beam=True)
            self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value), k)

    def test_NEVER_a_head_with_no_stem(self):
        c = CENSUS["lit:5/0/5/14/3"]
        off, on = _replay(c, on=False, stem=False), _replay(c, on=True, stem=False)
        self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value))

    def test_NEVER_a_thin_slit_or_a_narrow_oval(self):
        c = CENSUS["lit:5/0/5/14/3"]
        for kw in ({"slit": 0.33}, {"width": 1.3}):
            off, on = _replay(c, on=False, **kw), _replay(c, on=True, **kw)
            self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value), kw)


class TheStemJoinedByInk(unittest.TestCase):
    """(b)"""

    def _run(self, on, stem_ink=True, beam=False, case="lit:8/1/7/2/0"):
        c = CENSUS[case]
        log = Log()
        g = _head(log, share=c["box_read"]["rows_share"], stem=False)          # no stem BOX meets the head
        if stem_ink and beam:                                                 # the stem's ink carries a beam: black (2.43)
            file_note_ink(log, (100, 90, 20, 16), sp=16, side="up", beams=1)
        elif stem_ink:                                                        # the stem's ink runs into the head's ink
            file_strokes(log, strokes_from_boxes(heads=[(100, 90, 20, 16)], stems=[(116, 40, 4, 58)], sp=16), sp=16)
        _own_ink(log, g, c["own_ink"])
        with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
            adjudicate.run(log)
        return log.verdict(Q.DURATION, g)

    def test_the_control_is_a_real_mark(self):
        c = CENSUS["lit:8/1/7/2/0"]
        self.assertGreaterEqual(c["box_read"]["rows_share"], 0.18)
        self.assertEqual(c["own_ink"]["value"], "hollow")

    def test_RED_flag_off_the_hollow_head_is_not_a_half(self):
        v = self._run(on=False)
        self.assertNotEqual((v.outcome, _written(v)), (Outcome.DECIDED, 2.0))

    def test_GREEN_on_the_hollow_head_on_the_stem_its_ink_joins_is_a_half_held_blue(self):
        v = self._run(on=True)
        self.assertEqual((v.outcome, v.value["written"]), (Outcome.DECIDED, 2.0))
        g = _guess(v)
        self.assertTrue(g["marks_blue"])
        self.assertEqual(g["rule"], rhythm.HOLLOW_HEAD_NEVER_A_QUARTER_RULE)
        self.assertEqual(sorted(x["written"] for x in g["candidates"]), [1.0, 2.0])
        self.assertIn("stem_by_ink", v.detail["head_reads_disagree"])

    def test_NEVER_a_head_no_stem_ink_touches(self):
        off, on = self._run(on=False, stem_ink=False), self._run(on=True, stem_ink=False)
        self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value))

    def test_NEVER_a_thin_slit_in_a_flat_oval_round_1s_false_half(self):
        """Litolff p6 `glyph/6/0/7/9/3`: slit 0.33 in an oval 0.64 sp tall (not a head): round 1 made it a half, the bar's eighth was right."""
        off, on = self._run(on=False, case="lit:6/0/7/9/3"), self._run(on=True, case="lit:6/0/7/9/3")
        self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value))

    def test_NEVER_a_head_whose_stem_carries_a_beam(self):
        """Census 2.418 page read: Litolff p6 `glyph/6/0/7/9/3`, a flagged eighth in a crowded bar, was made a half by a first version that decided it."""
        off, on = self._run(on=False, beam=True), self._run(on=True, beam=True)
        self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value))

class DefaultOnDenyList(unittest.TestCase):

    def test_flag_default_on_deny_list(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertTrue(rhythm.hollow_head_never_a_quarter_enabled())
        for w in ("0", "false", "no", "off", ""):
            with mock.patch.dict(os.environ, {FLAG: w}):
                self.assertFalse(rhythm.hollow_head_never_a_quarter_enabled())

if __name__ == "__main__":
    unittest.main()
