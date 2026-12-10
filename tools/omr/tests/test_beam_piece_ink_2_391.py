"""ROADMAP 2.391 -- A PIECE OF A BEAM IS NEVER WRITTEN AS A NOTE (STAGED ADJUDICATE, flag `OMR_BEAM_PIECE_IS_NOT_A_HEAD`, default OFF).

Rule, as a musician says it: a notehead hangs from its stem and stands apart from the beam; ink that is the beam's own thickness and runs along the beam
is the beam. NEVER: a real head that touches a beam, or sits just under one on a short stem, is not removed.

Every control is REAL (`tests/data/beam_piece_ink_2_391.json`, copied from the 12-02 night Litolff record by glyph id): the rows of the five marks Sean named
"a part of a beam" (`out/print/stem-2386-r2/answers_ovh_changes_24.json` tiles 6, 11, 16, 19, 21) and of his real notes on the same sheet, on
`out/print/ink-gate-2383-r2/answers_changes_12.json` and on `out/print/not-notes-2384/answers_tiles_24.json` (the eighth on a beam, tile 6 of the ink-gate sheet
among them). RED before the change (flag-off run below: the five are written as notes); CONTROLS green before and after."""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate, adjudicators            # noqa: F401
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q, READERS
from tools.omr.staged.adjudicators import beam_piece_ink as BPI


DATA = json.loads((pathlib.Path(__file__).parent / "data" / "beam_piece_ink_2_391.json").read_text())
BY = {d["glyph"]: d for d in DATA}

#: Sean 2026-12-03, ovh_changes_24: "a part of a beam"
BEAM_PIECES = {
    "glyph/12/1/9/7/10": "tile 6 (sloped beam, 1.85 x 1.06 spaces, detector)",
    "glyph/6/1/7/4/7": "tile 11 (1.4 x 1.2, detector)",
    "glyph/12/0/8/12/16": "tile 16 (a rescue box, 0.68 inside the beam)",
    "glyph/6/0/6/11/13": "tile 19 (0.61 inside the beam)",
    "glyph/6/1/7/6/15": "tile 21 (0.95 inside the beam)",
}
#: his real notes: an eighth that merges into its beam (ink-gate tile 6, 5.8 spaces of ink, 32% in the beam stroke), the other eighths of the sheet
REAL_NOTES = [g for g, d in BY.items() if g not in BEAM_PIECES and any(
    w in d["sean"] for w in ("eighth note", "quarter note", "a quarter", "unison eighth", "dotted quarter", "a 16th", "can't tell"))]


def _log_for(g, with_beams=True):
    d = BY[g]
    log = Log()
    cell = R.cell(*[int(x) for x in g.split("/")[1:5]])
    log.observe(cell, Q.CELL_STAFF_SPACE, 100.0, reader=READERS.GEOMETRY, frame="cell:0")
    sub = R.glyph(*[int(x) for x in g.split("/")[1:]])
    b = d["box"]
    log.observe(sub, Q.NOTEHEAD_CLASS, b["value"][0], reader=READERS.DETECTOR, frame=b["frame"], score=b["score"])
    log.observe(sub, Q.GLYPH_BOX, tuple(b["value"]), reader=b["reader"], frame=b["frame"], score=b["score"], **b["detail"])
    log.observe(sub, Q.GLYPH_STROKES, [], reader=READERS.CV_GLYPH_STROKES, frame=b["frame"], shares=[], cover_min=0.5, partial=[],
                page_ink=d["page_ink"])
    ids = {}
    for r in sorted(d["cell_rows"] if with_beams else [], key=lambda r: r["quantity"] != "beam_stroke"):
        det = dict(r["detail"])
        if r["quantity"] == "beam_stroke_ink":
            det["beam_row_id"] = ids.get(det.get("beam_row_id"), det.get("beam_row_id"))
        row = log.observe(cell, r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], score=r["score"], **det)
        ids[r["id"]] = row.id
    return log, sub


def _ruling(g, flag):
    log, sub = _log_for(g)
    with mock.patch.dict(os.environ, {BPI.ENV: "1" if flag else "0"}):
        adjudicate.run(log, order=(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,))
    return log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)


class TestABeamPieceIsNotANote(unittest.TestCase):
    def test_RED_before_the_flag_all_five_are_written_as_notes(self):
        for g in BEAM_PIECES:
            v = _ruling(g, False)
            self.assertFalse(v.value is True, (g, v.reason))          # not refused: the fault Sean saw

    def test_each_of_the_five_is_refused_as_a_beam_piece_with_the_flag_on(self):
        for g, why in BEAM_PIECES.items():
            v = _ruling(g, True)
            self.assertTrue(v.value is True, (g, why, v.reason, v.value))
            self.assertEqual(v.reason, "is_a_beam_piece", (g, why))
            self.assertEqual(v.detail["beam_piece"]["by"], "ink_bar")

    def test_CONTROL_every_real_note_of_his_stays_with_the_flag_on(self):
        self.assertGreaterEqual(len(REAL_NOTES), 20)
        for g in REAL_NOTES:
            v = _ruling(g, True)
            self.assertFalse(v.value is True, (g, BY[g]["sean"], v.reason))

    def test_CONTROL_the_eighth_merged_into_its_beam_stays(self):
        """ink-gate tile 6, `glyph/13/1/5/8/2`: its ink is one 5.8-space bar (head + beam), and it is a note -- the beam covers a third of its box."""
        g = "glyph/13/1/5/8/2"
        self.assertIn(g, BY)
        self.assertFalse(_ruling(g, True).value is True)

    def test_CONTROL_a_long_bar_of_ink_without_the_beam_under_it_refuses_nothing(self):
        """the ink test alone refuses nothing: strip the beam strokes from tile 11's cell and the same box stays."""
        g = "glyph/6/1/7/4/7"
        log, sub = _log_for(g, with_beams=False)
        with mock.patch.dict(os.environ, {BPI.ENV: "1"}):
            adjudicate.run(log, order=(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,))
        self.assertFalse(log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub).value is True)

    def test_own_bar_is_a_pure_measure(self):
        bar = BPI.own_bar([[1, 340, 0, 0.0, 0.0, 85.0, 22.0], [2, 80, 1, 0.0, 0.0, 4.0, 78.0]], 16.0)
        self.assertAlmostEqual(bar["length_spaces"], 85 / 16.0, places=3)
        self.assertGreater(bar["share"], 0.99)
        self.assertIsNone(BPI.own_bar([[2, 80, 1, 0.0, 0.0, 4.0, 78.0]], 16.0))

    def test_flag_default_is_on(self):
        """Landed ON 2026-12-08 (Sean: "Land both on"): unset = ON; 0/false/no/off/empty disables."""
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(BPI.ENV, None)
            self.assertTrue(BPI.enabled())
        for v in ("0", "", "false", "no", "off"):
            with mock.patch.dict(os.environ, {BPI.ENV: v}):
                self.assertFalse(BPI.enabled())


if __name__ == "__main__":
    unittest.main()
