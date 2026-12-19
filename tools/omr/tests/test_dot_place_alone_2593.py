"""ROADMAP 2.593 r9/r10 -- Litolff p11 Oboes bar 212 (`glyph/11/0/1/10/7` B4, `10/8` F5): a half note, NO dot (Sean, 2.158-review tile 12:
2 beats; and 2026-12-17 tile 1: "it might think that it gains a dot because there's a tie that crosses over a staff line, leaving a little
piece of it"). STAGED ADJUDICATE.

CAUSE (r9): with `OMR_HEAD_PLACE_FROM_INK` the head's place from its ink (4.0, clean) let the place-only dot rule (2.128) take that piece of
the curve as the half note's dot. r10: the dot readers read the place they read with the flag OFF (`head_place_ink.INK_READERS` excludes
them), so the note is written as OFF writes it.

THE ROWS ARE REAL, two cuts of cell 11/0/1/10 of Litolff p11 (`benchmarks/value-marks-joined-2026-12/make_fixture.py`):
`data_dot_place_alone_2593.json.gz` from the r10 ON gather (the seam: the ink place filed beside the OFF place) and
`data_dot_place_alone_2593_r9rows.json.gz` from the r9 ON gather (the ink place filed AS the place every reader read) -- the RED control.
"""
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR

HERE = pathlib.Path(__file__).resolve().parent
_RUNS = {}


def _dur(fix, on, glyph):
    if (fix, on) not in _RUNS:
        with gzip.open(HERE / fix, "rt") as fh:
            rows = json.load(fh)
        with mock.patch.dict(os.environ, {"OMR_HEAD_PLACE_FROM_INK": "1" if on else "0"}):
            log, _ = RR.rebuild_gather(rows)
            adjudicate.run(log)
        _RUNS[(fix, on)] = log
    return _RUNS[(fix, on)].verdict(Q.DURATION, Subject.from_key(glyph))


def _dots(v):
    return v.value.get("dots") if v is not None and isinstance(v.value, dict) else None


R10, R9 = "data_dot_place_alone_2593.json.gz", "data_dot_place_alone_2593_r9rows.json.gz"


class TestJudgedHalfNote(unittest.TestCase):
    def test_ON_the_judged_half_has_no_dot(self):
        for g in ("glyph/11/0/1/10/7", "glyph/11/0/1/10/8"):
            self.assertNotEqual(_dots(_dur(R10, True, g)), 1, g)          # never decided dotted (the file writes a plain half)

    def test_ON_is_what_OFF_writes(self):
        for g in ("glyph/11/0/1/10/7", "glyph/11/0/1/10/8"):
            a, b = _dur(R10, True, g), _dur(R10, False, g)
            self.assertEqual((a.outcome, a.value), (b.outcome, b.value), g)

    def test_RED_the_r9_rows_give_it_the_curves_piece_as_a_dot(self):
        self.assertEqual(_dots(_dur(R9, True, "glyph/11/0/1/10/7")), 1)


if __name__ == "__main__":
    unittest.main()
