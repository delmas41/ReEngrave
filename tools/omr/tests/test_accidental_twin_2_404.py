"""ROADMAP 2.404 -- A HEAD BOX ON AN ACCIDENTAL'S OWN INK IS THE ACCIDENTAL (STAGED ADJUDICATE, flag `OMR_HEAD_TWIN_OF_AN_ACCIDENTAL`, default ON).

Rule, as a musician says it: a sharp, flat or natural is not also a note. NEVER a real head (its own ink reads as one head, or no note stands beside the accidental
in its bar). Every control is REAL: the rows of the 20261208-night Brahms and Litolff records, by glyph id (`tests/data/accidental_twin_2_404.json`, the cells
that hold a head box on an accidental box's ink). RED before the flag: the sharp of Brahms p6 bar 108 (census 2.403 bar 35) is written as a note. CONTROL: Brahms p7 bar
182 (`glyph/10/0/6/2/6`), a real eighth under a flat box with no note to its right in its bar, is never refused (its crop is in `out/print/not-a-note-first-2404`)."""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate, adjudicators            # noqa: F401
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q, READERS
from tools.omr.staged.adjudicators import accidental_twin_ink as ATI

DATA = json.loads((pathlib.Path(__file__).parent / "data" / "accidental_twin_2_404.json").read_text())
CELLS = {c: v for plate in DATA.values() for c, v in plate.items()}

#: the accidentals read as notes that the print shows are accidentals (the agent's look at the crops, 2026-12-08; the first is census 2.403 bar 35)
ACCIDENTALS_WRITTEN_AS_NOTES = ["glyph/6/1/10/1/8", "glyph/14/0/11/1/10", "glyph/16/1/10/4/6", "glyph/18/0/3/1/34", "glyph/19/1/1/6/16", "glyph/19/1/8/1/13",
                                "glyph/7/0/0/7/21", "glyph/15/0/7/7/6"]
#: the real head (an eighth on a stem with a flag) under a flat box that has no note beside it in its bar
REAL_HEAD = "glyph/10/0/6/2/6"


def _log(cell_key):
    d = CELLS[cell_key]
    log = Log()
    p = [int(x) for x in cell_key.split("/")[1:]]
    cell = R.cell(*p)
    log.observe(cell, Q.CELL_STAFF_SPACE, d["space"], reader=READERS.GEOMETRY, frame="cell:0")
    for g, b in d["boxes"].items():
        sub = R.glyph(*[int(x) for x in g.split("/")[1:]])
        cls = b["value"][0]
        if str(cls).startswith("notehead"):
            log.observe(sub, Q.NOTEHEAD_CLASS, cls, reader=READERS.DETECTOR, frame=b["frame"], score=b["score"])
        log.observe(sub, Q.GLYPH_BOX, tuple(b["value"]), reader=b["reader"], frame=b["frame"], score=b["score"], **b["detail"])
        if d["strokes"].get(g) is not None:
            log.observe(sub, Q.GLYPH_STROKES, [], reader=READERS.CV_GLYPH_STROKES, frame=b["frame"], shares=[], cover_min=0.5, partial=[], page_ink=d["strokes"][g])
        if g in d["head_ink_abs"]:
            a = d["head_ink_abs"][g]
            log.abstain(sub, Q.HEAD_INK, reader=READERS.CV_HEAD_INK, frame=b["frame"], reason=a["reason"], **a["detail"])
    return log


def _ruling(g, flag):
    cell_key = "cell/" + "/".join(g.split("/")[1:5])
    log = _log(cell_key)
    with mock.patch.dict(os.environ, {ATI.ENV: "1" if flag else "0"}):
        adjudicate.run(log, order=(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,))
    return log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, R.glyph(*[int(x) for x in g.split("/")[1:]]))


class TestAHeadOnAnAccidentalsInk(unittest.TestCase):
    def test_RED_before_the_flag_every_one_is_written_as_a_note(self):
        for g in ACCIDENTALS_WRITTEN_AS_NOTES + [REAL_HEAD]:
            v = _ruling(g, False)
            self.assertFalse(v.value is True, (g, v.reason))

    def test_each_accidental_is_refused_by_the_accidental_with_the_flag_on(self):
        for g in ACCIDENTALS_WRITTEN_AS_NOTES:
            v = _ruling(g, True)
            self.assertTrue(v.value is True, (g, v.reason, v.value))
            self.assertEqual(v.reason, "claimed_by:accidental", g)
            self.assertIn("accidental_twin", v.detail)

    def test_the_real_head_is_never_refused(self):
        v = _ruling(REAL_HEAD, True)
        self.assertFalse(v.value is True, (v.reason, v.detail))

    def test_ink_twins_is_pure_and_by_ink(self):
        a = [[1, 100, 0], [2, 100, 0]]
        self.assertIsNotNone(ATI.ink_twins(a, a))
        self.assertIsNone(ATI.ink_twins([[1, 100, 0], [9, 100, 0]], a))       # half of the head's ink is another stroke: not a twin
        self.assertIsNone(ATI.ink_twins([[1, 100, 1]], a))                    # a line (a stem) is no box's own ink
        self.assertIsNone(ATI.ink_twins([], a))


class TestTheRefusalCanBeSavedToAFile(unittest.TestCase):
    """ROADMAP 2.751: Brahms p25 `glyph/25/0/3/4/26` (rows of the real gather) -- the refusal named the note beside it with the record's
    own address object, so saving that record as JSON failed. It names it in words."""

    def test_brahms_p25_the_note_beside_is_its_key(self):
        v = _ruling("glyph/25/0/3/4/26", True)
        self.assertEqual((v.value, v.reason), (True, "claimed_by:accidental"))
        self.assertIsInstance(v.detail["accidental_twin"]["note_beside"], str)
        json.dumps(v.to_json())


if __name__ == "__main__":
    unittest.main()
