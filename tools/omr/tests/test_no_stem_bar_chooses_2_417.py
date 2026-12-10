"""ROADMAP 2.417 -- the bar chooses between a quarter and an eighth for a black head whose stem was not found, only when everything else in
the bar is sure (flag `OMR_NO_STEM_BAR_CHOOSES`, default OFF). STAGED EVALUATE: the 2.165 one-note correction (`consequences.reconcile_duration`,
gates in `one_note`), whose gate 5 ("an eighth needs a flag or a beam seen") is widened for the 2.399 note only.

Sean 2026-12-09: *"with no stem it could be either. Probably best to determine with measure math if everything else is sure."*

Controls are REAL rows (CLAUDE rule 7): the standing duration + head_stem verdicts of the 2.399 fixture (`fixtures/no_stem_seen_2_399.json.gz`,
Litolff 20261202-night record): Sean's tile glyph/8/1/1/0/5 and other black quarters whose stem was not found, in a 2/4 bar whose other
notes are built round them.
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
from unittest import mock

from tools.omr.staged import consequences, one_note
from tools.omr.staged import record as R
from tools.omr.staged.record import Outcome, Q
from tools.omr.tests.test_staged_missed_rest_2_80 import ink
from tools.omr.tests.test_staged_narrowed_bar_2_97 import CELL, _dv, _v

FX = pathlib.Path(__file__).parent / "fixtures" / "no_stem_seen_2_399.json.gz"
TARGET = "glyph/8/1/1/0/5"
BASE = {consequences.NARROWED_BAR_LENGTH_UNKNOWN_ENV: "1", consequences.BAR_SUM_CONFIRM_ONLY_ENV: "narrowed",
        consequences.BAR_DISAGREES_BLUE_ENV: "1", one_note.ONE_NOTE_ENV: ""}


def _rows():
    with gzip.open(FX, "rt") as f:
        return json.load(f)


def _other_no_stem():
    rows = _rows()
    return sorted(k for k, v in rows.items() if v["group"] == "no_stem_black_quarter")


class _Bar:
    """A 2/4 bar: real no-stem quarter(s) from the fixture + companions (decided, `hooks_counted`), a printed (voted) meter."""

    def __init__(self, real=(TARGET,), companions=((0.5, 1), (0.5, 1), (0.5, 1)), companion_detail=None):
        self.log = R.Log()
        self.events, self.sub, self.real = [], [], []
        rows = _rows()
        for key in real:
            row = rows[key]
            s = self._add(row["value"], "head_and_marks", json.loads(json.dumps(row["detail"])))
            _v(self.log, s, Q.HEAD_STEM, Outcome.ABSTAINED, None, reason=row["head_stem"]["reason"])
            self.real.append(s)
        for beats, levels in companions:
            self._add(_dv(beats, levels), "hooks_counted", dict(companion_detail or {}))
        _v(self.log, CELL, Q.EVENT, Outcome.DECIDED, {"events": [{"glyphs": e} for e in self.events]})
        _v(self.log, CELL, Q.VOICES, Outcome.DECIDED, {"n_voices": 1}, reason="one_voice")
        ink(self.log, cell=CELL)
        self.meter = _v(self.log, R.system(0, 0), Q.METER, Outcome.DECIDED,
                        {"numerator": 2, "denominator": 4, "raw": "2/4"}, reason="voted")

    def _add(self, value, reason, detail):
        s = R.glyph(0, 0, 1, 3, len(self.sub))
        self.sub.append(s)
        _v(self.log, s, Q.DURATION, Outcome.DECIDED, dict(value), reason=reason, detail=detail)
        self.events.append([s.glyph])
        return s

    def fire(self, flag):
        env = dict(BASE, **{one_note.NO_STEM_BAR_ENV: flag})
        with mock.patch.dict(os.environ, env, clear=False):
            return consequences.reconcile_duration(self.log, CELL, self.meter)

    def beats(self, i=0):
        return self.log.verdict(Q.DURATION, self.real[i]).value["beats"]

    def reason(self, i=0):
        return self.log.verdict(Q.DURATION, self.real[i]).reason


def test_the_fixture_note_is_the_2_399_note():
    b = _Bar()
    assert one_note.no_stem_found_note(b.log, b.log.verdict(Q.DURATION, b.real[0]))


def test_CONTROL_off_a_bar_that_fills_only_as_an_eighth_is_only_marked():
    """Fails where it must: flag OFF, the quarter 1.0 + 1.5 = 2.5 beats in 2/4 is refused (no beam seen) and only marked."""
    b = _Bar()
    b.fire("")
    assert b.beats() == 1.0
    assert b.reason() == consequences.BAR_DISAGREES_REASON
    assert "shortening_without_a_beam_seen_in_the_cell" in json.dumps(b.log.verdict(Q.DURATION, b.real[0]).detail)


def test_on_a_bar_that_fills_only_as_an_eighth_chooses_the_eighth_blue_with_both():
    b = _Bar()
    b.fire("1")
    v = b.log.verdict(Q.DURATION, b.real[0])
    assert v.reason == one_note.CORRECTS_REASON
    assert v.value["beats"] == 0.5 and v.value["beam_levels"] == 1
    assert sorted(c.value["beats"] for c in v.candidates) == [0.5, 1.0]


def test_on_a_bar_that_fills_as_a_quarter_is_untouched():
    b = _Bar(companions=((1.0, 0),))
    assert b.fire("1") == []
    assert b.beats() == 1.0 and b.reason() != one_note.CORRECTS_REASON


def test_on_another_open_note_in_the_bar_leaves_it_untouched():
    other = [k for k in _other_no_stem() if k != TARGET][0]
    b = _Bar(real=(TARGET, other), companions=((0.5, 1), (0.5, 1)))
    b.fire("1")
    assert b.beats(0) == 1.0 and b.beats(1) == 1.0           # (the two eighth landings are not unique either: refused twice over)
    notes = [b.log.verdict(Q.DURATION, s) for s in b.sub]
    assert one_note._another_open_note(b.log, notes, notes[0])        # the gate itself, named


def test_on_a_companion_carrying_a_blue_head_ink_guess_is_another_open_note():
    from tools.omr.staged.adjudicators.rhythm import HEAD_INK_GUESS_KEY
    b = _Bar(companion_detail=None)
    notes = [b.log.verdict(Q.DURATION, s) for s in b.sub]
    assert not one_note._another_open_note(b.log, notes, notes[0])
    b2 = _Bar(companion_detail={HEAD_INK_GUESS_KEY: {"rule": "x", "marks_blue": True}})
    notes2 = [b2.log.verdict(Q.DURATION, s) for s in b2.sub]
    assert one_note._another_open_note(b2.log, notes2, notes2[0])
    b2.fire("1")
    assert b2.beats() == 1.0 and b2.reason() != one_note.CORRECTS_REASON       # refused: a companion is itself a guess


def test_on_a_bar_the_eighth_does_not_fill_is_untouched():
    """1.0 + 0.5 + 0.5 + 1.0 = 3.0: the eighth gives 2.5, neither fills 2/4 -- nothing is chosen."""
    b = _Bar(companions=((0.5, 1), (0.5, 1), (1.0, 0)))
    b.fire("1")
    assert b.beats() == 1.0 and b.reason() != one_note.CORRECTS_REASON


def test_on_a_note_the_stem_reader_found_a_stem_for_is_never_shortened():
    """The stem reader's verdict is the witness: a found stem (not an abstention) is not the 2.399 note."""
    b = _Bar()
    # replace the abstention with a found stem
    stem = b.log.verdict(Q.HEAD_STEM, b.real[0])
    b.log.record(R.Verdict(id=b.log._next_id("vrd"), subject=b.real[0], quantity=Q.HEAD_STEM, outcome=Outcome.DECIDED,
                           value="stem:1", decider="test", reason="found", supersedes=stem.id))
    b.fire("1")
    assert b.beats() == 1.0 and b.reason() != one_note.CORRECTS_REASON
