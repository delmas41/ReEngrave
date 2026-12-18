"""ROADMAP 2.593 r9 -- OPEN, NOT FIXED (the two ON tests are expected failures until a rule by ink tells this speck from a dot).
A first rule -- a dot reached by its PLACE alone narrows the note -- fixed this note and was WITHDRAWN: on Brahms p5/p8 it narrowed 25
real dotted quarters, and a narrowed note is not written (26 notes left the file). STAGED ADJUDICATE (`rhythm._attached_dots`, `rhythm._dots_boxed_as_heads`; the narrowing is `aug_dot_join.reconcile_unjoined_dots`).

CAUSE: reading a head's place from its own ink made Litolff p11 Oboes bar 212's lower half note B4 (`glyph/11/0/1/10/7`) stand cleanly on
the middle line (4.32 -> 4.0). The place-only admission of 2.128 (`right_of_a_head_at_its_dot_step`), silent while the place was unclear,
then took a speck (`glyph/11/0/1/10/1`, a quarter-space of ink touching the line below, at the lower slur's tip) as that half note's dot:
3 beats in 2/4. Sean (2.158-review tile 12): 2 beats.

THE ROWS ARE REAL: `data_dot_place_alone_2593.json.gz`, every GATHER row of cell 11/0/1/10 of the ON gather of Litolff p11 (2026-12-17,
cut with `benchmarks/value-marks-joined-2026-12/make_fixture.py`). The RED control: the same rows with the head flag OFF here (the rows
already carry the ink place 4.0) still decide the dot -- so the test fails where the rule is missing.
"""
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged.record import Outcome, Q, Subject
from tools.omr.staged.review import rerun as RR

FIX = pathlib.Path(__file__).resolve().parent / "data_dot_place_alone_2593.json.gz"
_RUNS = {}


def _log(on):
    if on not in _RUNS:
        with gzip.open(FIX, "rt") as fh:
            rows = json.load(fh)
        with mock.patch.dict(os.environ, {"OMR_HEAD_PLACE_FROM_INK": "1" if on else "0"}):
            log, _ = RR.rebuild_gather(rows)
            adjudicate.run(log)
        _RUNS[on] = log
    return _RUNS[on]


def _dur(on, glyph):
    return _log(on).verdict(Q.DURATION, Subject.from_key(glyph))


class TestJudgedHalfNote(unittest.TestCase):
    @unittest.expectedFailure
    def test_ON_the_judged_half_is_not_decided_dotted(self):
        v = _dur(True, "glyph/11/0/1/10/7")
        self.assertFalse(v.outcome is Outcome.DECIDED and isinstance(v.value, dict) and v.value.get("dots"))

    @unittest.expectedFailure
    def test_ON_it_is_narrowed_dotted_or_not(self):
        self.assertIs(_dur(True, "glyph/11/0/1/10/7").outcome, Outcome.NARROWED)

    def test_RED_without_the_rule_the_speck_dots_it(self):
        v = _dur(False, "glyph/11/0/1/10/7")
        self.assertEqual(v.value.get("dots"), 1)



if __name__ == "__main__":
    unittest.main()
