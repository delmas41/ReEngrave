"""ROADMAP 2.456 r2 -- A ROUND DOT RIGHT OF A HEAD, LEVEL WITH IT, IN ITS OWN DOT SPACE IS THAT HEAD'S AUGMENTATION DOT (flag
`OMR_DOT_OWN_SPACE_BEATS_STACK`, default OFF). STAGED ADJUDICATE `rhythm.adjudicate_dot_role`.

CAUSE: a dot with another note above or below it in its column ("stacked", `ownership.dot_stacked_under_a_note`) skipped the augmentation
window altogether and was read as that note's staccato, though it stands right of its own head, level with it, at its dot step.
THE ROWS ARE REAL: `data_dot_own_space_2_456.json.gz`, every GATHER row of the named Brahms cells of the 2026-12-10 night record (cut by
`benchmarks/note-keeps-its-dot-2026-12/make_fixture_dot_role.py`). OURS (our look at the print, not Sean's): Brahms 16/0/10/5 glyph 1 is a dotted
quarter whose dot was decided a staccato; 26/0/0/2 glyph 8 and 26/0/2/2 glyph 11 (dotted halves) have an unclear dot place and stay. NEVER controls on the same fixture: the real
staccatos of 16/1/0/6 and 16/1/12/6 stay staccatos."""
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged.adjudicators import rhythm as RH
from tools.omr.staged.record import Q, Subject
from tools.omr.staged.review import rerun as RR

FIX = pathlib.Path(__file__).resolve().parent / "data_dot_own_space_2_456.json.gz"
_ROWS, _RUNS = {}, {}

REAL = [("glyph/16/0/10/5/5", "glyph/16/0/10/5/1")]
# the two Brahms p26 dotted halves: the dot's place (0.38 sp off the line) and the head's both read "unclear", so the position gate says
# nothing and the dot stays as it was (rule 8: "cannot tell" is never turned into an answer)
UNCLEAR = ["glyph/26/0/0/2/5", "glyph/26/0/2/2/5"]


def _log(on):
    if not _ROWS:
        with gzip.open(FIX, "rt") as fh:
            _ROWS.update(json.load(fh))
    if on not in _RUNS:
        with mock.patch.dict(os.environ, {RH.OWN_SPACE_BEATS_STACK_ENV: "1" if on else "0"}):
            log, _ = RR.rebuild_gather(_ROWS)
            adjudicate.run(log)
        _RUNS[on] = log
    return _RUNS[on]


def _role(on, dot):
    v = _log(on).verdict(Q.DOT_ROLE, Subject.from_key(dot))
    return None if v is None else (v.value, (v.detail or {}).get("head"))


class TestOnRealPixels(unittest.TestCase):
    def test_RED_OFF_the_dot_under_a_neighbour_is_read_as_a_staccato(self):
        for dot, head in REAL:
            self.assertEqual(_role(False, dot)[0], "staccato", dot)

    def test_ON_the_dot_in_its_heads_own_space_is_that_heads_augmentation_dot(self):
        for dot, head in REAL:
            self.assertEqual(_role(True, dot), ("augmentation", head), dot)

    def test_NEVER_a_dot_whose_place_is_unclear_is_not_moved(self):
        for dot in UNCLEAR:
            self.assertEqual(_role(True, dot)[0], _role(False, dot)[0], dot)

    def test_NEVER_the_real_staccatos_of_two_systems_stay_staccatos(self):
        off, on = _log(False), _log(True)
        n = 0
        for sub in off.subjects(Subject.from_key("glyph/16/1/0/6/11").kind):
            k = sub.to_key()
            if not (k.startswith("glyph/16/1/0/6/") or k.startswith("glyph/16/1/12/6/")):
                continue
            a, b = off.verdict(Q.DOT_ROLE, sub), on.verdict(Q.DOT_ROLE, sub)
            if a is not None and a.value == "staccato":
                n += 1
                self.assertEqual(b.value, "staccato", k)
        self.assertGreaterEqual(n, 5)

    def test_NEVER_a_flag_off_reading_is_unchanged(self):
        self.assertFalse(RH.own_space_beats_the_stack_enabled.__defaults__ or False)
