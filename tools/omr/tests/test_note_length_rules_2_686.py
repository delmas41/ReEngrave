"""ROADMAP 2.686 -- three note-length rules, each behind its own switch, all built OFF (the guards' real questions, from REAL saved values).

(a) `OMR_BAR_FILLS_WITH_EITHER` (STAGED INFER): where every other note and rest of the bar is read, the bar is one line, the meter is printed, and
    one note's own marks leave it exactly two lengths, it takes whichever of the two fills the bar, in blue. Its three mended guards are tested
    here on the values the saved Brahms and Litolff reads hold (the voices reader's own detail, the meter verdict's own segments, the cell's own
    strokes), each NEVER on a real case that must still refuse.
(b) `OMR_ONE_FLAG_ONE_STROKE` and (c) `OMR_DOT_TAIL_IS_NOT_A_DOT` (STAGED ADJUDICATE) run through the whole stages on real cut rows in
    `test_note_length_rules_2_686_real.py`; their switches are tested here.

Every value below was read off the 12-25 fresh gathers (gather commit 9cf6723b0) or their re-decided verdicts by lane 2.686's trace; nothing is
drawn.
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import consequences, inferences as I
from tools.omr.staged.adjudicators import rhythm
from tools.omr.staged.record import Kind, Outcome, Q, Subject, Verdict
from tools.omr.staged.review.rerun import rebuild_gather

FIX = pathlib.Path(__file__).resolve().parent / "fixtures" / "note_length_2686_brahms_p1_ink_rows.json.gz"

#: Brahms p1 system 0's meter verdict, as re-decided (lane 2.686 trace): 9/8 at bar 8 (cell 0), the printed return to 6/8 at bar 9 (cell 1),
#: read on all 14 staves; and one of the changes the reader itself declined (a lone staff's "4/4", not system-wide).
BRAHMS_P1_S0_METER = {
    "numerator": 9, "denominator": 8, "raw": "9/8",
    "segments": [{"numerator": 9, "denominator": 8, "raw": "9/8", "from_cell": 0},
                 {"from_cell": 1, "numerator": 6, "denominator": 8, "raw": "6/8", "support": 43.5, "staves_reading_it": list(range(14)),
                  "staves_reading_a_meter": 0, "corroborated": True, "bars_fit": 1, "bars_contradict": 0, "staves_from_bar_head_template": 14}]}
DECLINED_LONE_STAFF_CHANGE = {"from_cell": 2, "numerator": 4, "denominator": 4, "raw": "4/4", "support": 3.0, "staves_reading_it": [7],
                              "staves_reading_a_meter": 1, "corroborated": False, "bars_fit": 0, "bars_contradict": 1, "loose_digits": 2}

#: The voices reader's own abstentions (`no_voice_convention_fits`), as re-decided: Litolff Violin I bar 168 (one up-stem note against three
#: down-stem eighths in 2/4), Brahms Cello bar 78 (6/8), and Brahms Oboe bar 9 (its known line already holds 5 quarters of a 3-quarter bar).
VN168 = {"rule_1_same_beat": {"source": "onset_column", "tolerance_spaces": 0.1, "up_columns": [4338.18], "down_columns": [4420.51, 4479.99, 4535.3]},
         "meter": {"numerator": 2, "denominator": 4, "raw": "2/4", "from_cell": 0}, "merged_quarters": None, "target_quarters": 2.0,
         "stream_quarters": [None, 1.5]}
CELLO78 = {"merged_quarters": None, "target_quarters": 3.0, "stream_quarters": [None, 1.0]}
OBOE9 = {"merged_quarters": None, "target_quarters": 3.0, "stream_quarters": [5.0, None]}


def _cell(p, s, st, c):
    return Subject(Kind.CELL, page=p, system=s, staff=st, cell=c)


def _glyph(p, s, st, c, g):
    return Subject(Kind.GLYPH, page=p, system=s, staff=st, cell=c, glyph=g)


def _meter(seg_value):
    return Verdict(id="vrd:1", subject=Subject(Kind.SYSTEM, page=1, system=0), quantity=Q.METER, outcome=Outcome.DECIDED, value=seg_value,
                   decider="adjudicate_meter", reason="voted")


class TestTheSwitches(unittest.TestCase):
    """Each switch is OFF unset, ON only on the allow-list -- built OFF."""

    def test_each_switch_is_on_unset_and_off_only_by_the_deny_list(self):
        """Landing run 11 (2026-12-27): all three ON by default; only 0/false/no/off turn one off; unset, empty and a typo are ON."""
        for env, fn in ((consequences.BAR_FILLS_WITH_EITHER_ENV, consequences.bar_fills_with_either_enabled),
                        (rhythm.ONE_FLAG_ONE_STROKE_ENV, rhythm.one_flag_one_stroke_enabled),
                        (rhythm.DOT_TAIL_ENV, rhythm.dot_tail_is_not_a_dot_enabled)):
            with mock.patch.dict(os.environ, {}, clear=False):
                os.environ.pop(env, None)
                self.assertTrue(fn(), env)
            for v in ("1", "true", "yes", "on", "", "2"):
                with mock.patch.dict(os.environ, {env: v}):
                    self.assertTrue(fn(), (env, v))
            for v in ("0", "off", "no", "false"):
                with mock.patch.dict(os.environ, {env: v}):
                    self.assertFalse(fn(), (env, v))


class TestMeterGuardAsksItsRealQuestion(unittest.TestCase):
    """`meter_not_from_the_print` for a bar AFTER a printed change: the change in force was read off the print (on every staff of the system)."""

    def test_violin_ii_12_after_the_printed_return_is_under_it(self):
        self.assertTrue(I._printed_segment_in_force(_meter(BRAHMS_P1_S0_METER), _cell(1, 0, 10, 4)))

    def test_never_the_bar_before_the_change(self):
        # Timpani 8 (cell 0) is served by 2.597's own path; the mend says nothing there
        self.assertFalse(I._printed_segment_in_force(_meter(BRAHMS_P1_S0_METER), _cell(1, 0, 8, 0)))

    def test_never_a_change_the_reader_did_not_corroborate(self):
        v = dict(BRAHMS_P1_S0_METER, segments=[BRAHMS_P1_S0_METER["segments"][0], DECLINED_LONE_STAFF_CHANGE])
        self.assertFalse(I._printed_segment_in_force(_meter(v), _cell(1, 0, 10, 4)))

    def test_never_a_change_the_bars_contradict(self):
        seg = dict(BRAHMS_P1_S0_METER["segments"][1], bars_contradict=1)
        v = dict(BRAHMS_P1_S0_METER, segments=[BRAHMS_P1_S0_METER["segments"][0], seg])
        self.assertFalse(I._printed_segment_in_force(_meter(v), _cell(1, 0, 10, 4)))


class TestVoicesGuardAsksItsRealQuestion(unittest.TestCase):
    """`not_one_voice` where the voices reader abstained only because this note's line cannot be summed."""

    def _log(self, detail, outcome=Outcome.ABSTAINED, reason="no_voice_convention_fits"):
        from tools.omr.staged.record import Log
        log = Log()
        cell = _cell(5, 1, 8, 10)
        log.record(Verdict(id="vrd:1", subject=cell, quantity=Q.VOICES, outcome=outcome, value=None if outcome is Outcome.ABSTAINED else {"n_voices": 2},
                           decider="adjudicate_voices", reason=reason, detail=dict(detail)))
        return log, cell

    def test_violin_i_168_and_cello_78_are_one_line(self):
        for d in (VN168, CELLO78):
            log, cell = self._log(d)
            self.assertTrue(I._one_voice_but_for_this_note(log, cell), d)

    def test_never_where_the_other_line_alone_fills_the_bar(self):
        log, cell = self._log(OBOE9)
        self.assertFalse(I._one_voice_but_for_this_note(log, cell))

    def test_never_where_the_reader_decided_two_voices(self):
        log, cell = self._log(VN168, outcome=Outcome.DECIDED, reason="two_voices_same_beat")
        self.assertFalse(I._one_voice_but_for_this_note(log, cell))

    def test_never_where_the_merged_sum_was_known(self):
        log, cell = self._log(dict(VN168, merged_quarters=2.5))
        self.assertFalse(I._one_voice_but_for_this_note(log, cell))


class TestRefusedBoxGuardReadsTheInk(unittest.TestCase):
    """`a_box_of_the_bar_was_refused` where the refused box's own INK is a note's stem (Brahms Timpani 8: a quarter-rest box on the stem of the
    eighth before; Violin II 12: rest boxes on the narrowed note's own stem and flag), or the neighbour staff's ink the crop cut."""

    @classmethod
    def setUpClass(cls):
        with gzip.open(FIX, "rt") as fh:
            rec = json.load(fh)
        cls.log, _ = rebuild_gather(rec)

    def _heads(self, cell, glyphs):
        hs = set()
        for g in glyphs:
            hs.update(I._box_strokes(self.log, _glyph(*cell, g)))
        return hs

    def test_timpani_8_rest_box_is_the_stem_of_the_eighth_before(self):
        cell = (1, 0, 8, 0)
        heads = self._heads(cell, (3, 6, 9, 11, 13, 14, 15, 17, 32))
        strokes = I._cell_strokes(self.log, _cell(*cell))
        self.assertTrue(I._refused_box_is_a_stem(self.log, _cell(*cell), _glyph(*cell, 22), heads, strokes))

    def test_violin_ii_12_rest_boxes_on_its_own_stem_and_flag(self):
        cell = (1, 0, 10, 4)
        heads = self._heads(cell, (6, 8, 10, 11, 12, 18))
        strokes = I._cell_strokes(self.log, _cell(*cell))
        for g in (34, 35):
            self.assertTrue(I._refused_box_is_a_stem(self.log, _cell(*cell), _glyph(*cell, g), heads, strokes), g)

    def test_never_a_short_stroke(self):
        # Violin II 12 box 21: a vertical of 1.1 spaces and a blob at the top of the crop -- not a stem
        cell = (1, 0, 10, 4)
        heads = self._heads(cell, (6, 8, 10, 11, 12, 18))
        strokes = I._cell_strokes(self.log, _cell(*cell))
        self.assertFalse(I._refused_box_is_a_stem(self.log, _cell(*cell), _glyph(*cell, 21), heads, strokes))

    def test_never_without_a_head_the_stem_touches(self):
        cell = (1, 0, 8, 0)
        strokes = I._cell_strokes(self.log, _cell(*cell))
        self.assertFalse(I._refused_box_is_a_stem(self.log, _cell(*cell), _glyph(*cell, 22), set(), strokes))

    def test_the_crop_cut_box_runs_out_of_the_bar_and_the_stem_box_does_not(self):
        cell = _cell(1, 0, 10, 4)
        self.assertTrue(I._ink_runs_past_the_crop(self.log, cell, _glyph(1, 0, 10, 4, 21)))
        self.assertFalse(I._ink_runs_past_the_crop(self.log, cell, _glyph(1, 0, 10, 4, 34)))


class TestUnsetIsUnchanged(unittest.TestCase):
    """With the switch OFF (unset before landing run 11), `two_lengths_decline` is 2.597's (`either=False`), and `_two_length_guesses` never reaches the new rule."""

    def test_either_rule_not_called_switched_off(self):
        """Landing run 11: `OMR_BAR_FILLS_WITH_EITHER` is ON by default, so the old unset arm is the switch set OFF (2.597's two stay unset)."""
        with mock.patch.dict(os.environ, {consequences.BAR_FILLS_WITH_EITHER_ENV: "0"}, clear=False):
            for e in (consequences.BAR_FILLS_WITH_THE_LONGER_ENV, consequences.BAR_SETTLES_STEMLESS_BLACK_HEAD_ENV):
                os.environ.pop(e, None)
            with mock.patch.object(I, "_either_length_guesses", side_effect=AssertionError("reached")):
                self.assertEqual(I._two_length_guesses(None, _cell(1, 0, 0, 0), []), [])


if __name__ == "__main__":
    unittest.main()
