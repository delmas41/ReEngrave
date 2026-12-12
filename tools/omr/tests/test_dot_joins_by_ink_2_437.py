"""ROADMAP 2.437 -- a printed dot joins the note it stands beside by ink, whatever boxes the detector drew on that note
(flag `OMR_DOT_JOINS_BY_INK`, default ON). STAGED ADJUDICATE (`rhythm._attached_dots`).

CAUSE: the dot is read and its role decided, but `_attached_dots` gave each dot to ONE box by a nearest-box contest; where the detector
drew a second box on the same printed head (a whole-rest box over a filled head, a second head box), the box that won may be the one the
file does not write, and the written note stays plain.

THE ROWS ARE REAL: `data_dot_joins_by_ink_2_437.json.gz`, every GATHER row of three Brahms cells of the 2026-12-10 night record (cut by
`benchmarks/value-marks-joined-2026-12/make_fixture.py` from the saved slice `brahms-keyed/86dbd069641d`). OURS (our crop look on the
print, not Sean's): 16/1/12/1 glyph 5 is a dotted quarter C# with a whole-rest box (glyph 8) drawn over its head; 16/0/4/11 glyph 8 is a
dotted quarter with a second box (glyph 5) on its head. NEVER controls on the same pixels: the dotted heads already dotted stay dotted
once (no double dot), the other staff's ghost head stays another staff's, and a note with no dot beside it stays plain.
"""
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged.adjudicators import aug_dot_join as J
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR

FIX = pathlib.Path(__file__).resolve().parent / "data_dot_joins_by_ink_2_437.json.gz"
_ROWS = {}


def _decide(on):
    if not _ROWS:
        with gzip.open(FIX, "rt") as fh:
            _ROWS.update(json.load(fh))
    if on not in _ROWS.setdefault("_runs", {}):
        with mock.patch.dict(os.environ, {J.DOT_JOINS_BY_INK_ENV: "1" if on else "0"}):
            log, _ = RR.rebuild_gather({k: v for k, v in _ROWS.items() if k != "_runs"})
            adjudicate.run(log)
        _ROWS["_runs"][on] = log
    return _ROWS["_runs"][on]


def _dots(on, glyph):
    v = _decide(on).verdict(Q.DURATION, Subject.from_key(glyph))
    return None if v is None or not isinstance(v.value, dict) else v.value.get("dots")


class TestTheRule(unittest.TestCase):
    def test_a_twin_box_stands_in_the_middle_of_the_head(self):
        self.assertTrue(J.stands_on_the_head((143, 601, 139, 96), (140, 581, 143, 122)))

    def test_NEVER_a_second_half_a_space_off_is_not_a_twin(self):
        self.assertFalse(J.stands_on_the_head((143, 601, 139, 96), (143, 601 + 48, 139, 96)))

    def test_NEVER_a_neighbour_a_head_width_aside_is_not_a_twin(self):
        self.assertFalse(J.stands_on_the_head((143, 601, 139, 96), (143 + 130, 601, 139, 96)))

    def test_the_flag_is_on_unless_disabled(self):
        env = {k: v for k, v in os.environ.items() if k != J.DOT_JOINS_BY_INK_ENV}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertTrue(J.dot_joins_by_ink_enabled())
        for v in ("0", "", "false", "no", "off"):
            with mock.patch.dict(os.environ, {J.DOT_JOINS_BY_INK_ENV: v}):
                self.assertFalse(J.dot_joins_by_ink_enabled())

    def test_a_slur_box_is_an_outline_and_a_head_box_is_not(self):
        self.assertTrue(J.is_spanning_class("slur"))
        self.assertTrue(J.is_spanning_class("beam"))
        self.assertFalse(J.is_spanning_class("noteheadBlackOnLine"))
        self.assertFalse(J.is_spanning_class("ledgerLine"))


class TestOnRealPixels(unittest.TestCase):
    def test_RED_OFF_the_rest_twin_takes_the_dot_and_the_quarter_is_plain(self):
        self.assertEqual(_dots(False, "glyph/16/1/12/1/5"), 0)

    def test_ON_the_quarter_under_a_rest_box_is_dotted(self):
        self.assertEqual(_dots(True, "glyph/16/1/12/1/5"), 1)

    def test_RED_OFF_the_head_twin_takes_the_dot(self):
        self.assertEqual(_dots(False, "glyph/16/0/4/11/8"), 0)

    def test_ON_the_written_head_is_dotted(self):
        self.assertEqual(_dots(True, "glyph/16/0/4/11/8"), 1)

    def test_NEVER_an_already_dotted_note_takes_a_second_dot(self):
        for g in ("glyph/16/1/12/1/0", "glyph/16/0/4/11/0", "glyph/16/1/10/4/16"):
            self.assertEqual(_dots(True, g), _dots(False, g), g)
            self.assertLessEqual(_dots(True, g) or 0, 1, g)

    def test_NEVER_another_staffs_ghost_head_is_dotted(self):
        for g in ("glyph/16/0/4/11/9", "glyph/16/1/10/4/13"):
            self.assertIsNone(_dots(True, g), g)

    def test_NEVER_a_note_with_no_dot_beside_it_changes(self):
        self.assertEqual(_dots(True, "glyph/16/1/10/4/4"), 0)
        self.assertEqual(_dots(False, "glyph/16/1/10/4/4"), 0)


if __name__ == "__main__":
    unittest.main()
