"""ROADMAP 2.141h fix 2 (STAGED ADJUDICATE `rhythm.adjudicate_duration` / `_own_stem_side`), flag
`OMR_OWN_STEM_UNISON_BOTH`, default ON.

Litolff p5 tile 6 g0: the CV `Q.HEAD_STEM` verdict reads a stem each way (`unison_two_voices`) but `Q.HEAD_STEM_REACH`
reads ONE direction (the up stem stands at the head's right edge: `up_ext` ~ 0), and `_own_stem_side` took the ruler's
single side, so the OTHER voice's beam was "far side" and one voice's count stood for the head. With the flag the head has
no single side and 2.75's per-voice count runs on both stems (a range where the voices differ, rule 8).
"""
from __future__ import annotations

import os
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators, consequences          # noqa: F401
from tools.omr.staged.adjudicators import rhythm
from tools.omr.staged.record import Log, Outcome, Q, READERS
from tools.omr.tests.test_staged_duration import _staff_space
from tools.omr.tests.test_staged_rhythm_leftovers import (_head, _ink_row, _real_stem, _stroke)
from tools.omr.tests.test_staged_stem_value import _ink_touches
from tools.omr.tests.stroke_map_fixture import file_strokes, strokes_from_boxes

FLAG = rhythm.UNISON_BOTH_STEMS_ENV


def _reach(log, g, direction, ext=4.1):
    return log.observe(g, Q.HEAD_STEM_REACH, direction, reader=READERS.CV_HEAD_STEM_REACH, frame="page",
                       head_box_page=[0.0, 0.0, 20.0, 16.0], sp=16.0,
                       up_ext=ext if direction == "up" else 0.0, down_ext=ext if direction == "down" else 0.0,
                       up_tip_y=None, down_tip_y=None, up_clipped=False, down_clipped=False)


def _unison(log, down_beams=2, up_beams=1, with_up_stem=True):
    """One head, a stem each way (right-up, left-down), the up voice with `up_beams` beams, the down voice with
    `down_beams`; the ruler says DOWN only."""
    _staff_space(log, 100)
    g = _head(log, 0, (143, 523, 139, 124))
    up = _real_stem(log, (261, 351, 19, 311)) if with_up_stem else None      # up, at the right edge
    down = _real_stem(log, (146, 560, 26, 413))          # down, at the left edge
    _ink_touches(log, g, *([(up, "up")] if with_up_stem else []), (down, "down"))          # 2.687: both stems' ink touches the head
    _real_stem(log, (400, 351, 26, 311))
    _real_stem(log, (565, 566, 25, 394))
    ups = [(255, 343, 622, 64), (255, 290, 622, 40)][:up_beams]
    downs = [(154, 895, 628, 70), (154, 840, 628, 40)][:down_beams]
    for b in ups + downs:
        _ink_row(log, _stroke(log, b), 2.3, 0.01, (True, True))
    # 2.319 r2: the same marks in the stroke map, which the one beam count reads (each beam 0.55 sp thick, joining its voice's two stems)
    stems = ([(261, 351, 19, 311)] if with_up_stem else []) + [(146, 560, 26, 413), (400, 351, 26, 311), (565, 566, 25, 394)]
    file_strokes(log, strokes_from_boxes(heads=[(143, 523, 139, 124)], stems=stems, lines=[tuple(b) + (0.55,) for b in ups + downs], sp=100),
                 sp=100)
    _reach(log, g, "down")
    return g


class TestAHeadWithAStemEachWayIsCountedOnBoth(unittest.TestCase):

    def setUp(self):
        # the unison ruling needs the staged stem-finder default (`one_stem_per_head`); another test may have left
        # `OMR_STEM_FINDER` set in the process, so this class runs with it unset
        p = mock.patch.dict(os.environ)
        p.start()
        self.addCleanup(p.stop)
        os.environ.pop("OMR_STEM_FINDER", None)

    def _dur(self, on, **kw):
        log = Log()
        g = _unison(log, **kw)
        with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
            adjudicate.run(log)
        return log, log.verdict(Q.DURATION, g)

    def test_CONTROL_the_head_really_has_a_unison_head_stem_verdict(self):
        log, v = self._dur(False)
        hs = log.verdict(Q.HEAD_STEM, v.subject)
        self.assertEqual(hs.reason, "unison_two_voices")

    def test_flag_OFF_the_ruler_side_counts_the_down_voice_only_as_on_main(self):
        _log, v = self._dur(False)
        self.assertEqual(v.outcome, Outcome.DECIDED)
        self.assertEqual(v.value["beam_levels"], 2)
        self.assertEqual(v.detail["beam_side"], "down")

    def test_flag_ON_the_voices_differ_so_the_head_is_a_RANGE_never_one_voices_value_RED(self):
        _log, v = self._dur(True)
        self.assertEqual(v.outcome, Outcome.NARROWED)
        self.assertEqual(sorted(c.value["beam_levels"] for c in v.candidates), [1, 2])
        self.assertIsNone(v.detail["beam_side"])
        self.assertEqual(v.detail["beam_voices"]["up"], [1, 1])

    def test_flag_ON_voices_that_AGREE_decide_that_value(self):
        _log, v = self._dur(True, down_beams=1)
        self.assertEqual(v.outcome, Outcome.DECIDED)
        self.assertEqual(v.value["beam_levels"], 1)

    def test_CONTROL_flag_ON_a_head_with_ONE_stem_keeps_the_rulers_side(self):
        _log, v = self._dur(True, with_up_stem=False)
        # no up stem was found: not a unison, the ruler's direction stands exactly as before
        self.assertEqual(v.detail["beam_side"], "down")

    def test_the_default_is_ON_and_only_an_off_word_disables(self):
        for word, on in (("", False), ("yess", True), ("0", False), ("off", False), ("1", True), ("true", True)):
            with mock.patch.dict(os.environ, {FLAG: word}):
                self.assertEqual(rhythm.unison_both_stems_enabled(), on, word)
        env = {k: v for k, v in os.environ.items() if k != FLAG}
        with mock.patch.dict(os.environ, env, clear=True):
            self.assertTrue(rhythm.unison_both_stems_enabled())


if __name__ == "__main__":
    unittest.main()
