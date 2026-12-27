"""ROADMAP 2.597 -- the bar settles a note of two possible lengths where everything else in it is read (STAGED INFER, built OFF).

THE RULE, as a musician says it (the same sentence as `inferences.two_lengths_decline` and `docs/flags-2026-09.md`): where every other note and rest in the
bar is read, and one note could be one of two lengths, and the longer of the two fills the bar exactly, write the longer, in blue. Never where anything
else in the bar is unread, guessed or left out; never a length the note's own marks do not offer; never move a note that is read.

Two switches, both default OFF: `OMR_BAR_FILLS_WITH_THE_LONGER` (the rule) and `OMR_BAR_SETTLES_STEMLESS_BLACK_HEAD` (his 2026-12-09 widening, ours in
scope: a black head with no stem found, quarter or eighth, whichever fills). Each NEVER is a test that names its guard and FAILS on a build without it
(`TestEachNeverFailsWithoutItsGuard` removes the guard by patching and shows the move).

The real-case controls (his judged notes from the saved records) are `test_staged_bar_two_lengths_2_597_real.py`.
"""
from __future__ import annotations

import os
import unittest
from unittest import mock

from tools.omr.staged import consequences, evaluate, infer, inferences
from tools.omr.staged.record import Candidate, Outcome, Q, READERS, Verdict
from tools.omr.tests.test_staged_bare_stem_2_81 import _cell, _sub
from tools.omr.tests.test_staged_lone_event_fills_bar_2_158 import _LoneBar
from tools.omr.tests.test_staged_narrowed_bar_2_97 import _stem

ONE = consequences.BAR_FILLS_WITH_THE_LONGER_ENV
TWO = consequences.BAR_SETTLES_STEMLESS_BLACK_HEAD_ENV
QE = ((1.0, 1.0, {"beam_levels": 0}), (0.5, 1.0, {"beam_levels": 1}))      # quarter | eighth


class _Bar(_LoneBar):
    """`_LoneBar` plus one voice, a way to add a refusal, a stem verdict and a detail."""

    def __init__(self, *a, voices=1, **kw):
        super().__init__(*a, **kw)
        self.voices = voices

    def note(self, cands=QE, detail=None, stem="stem:1"):
        """A NARROWED head over `cands` ((beats, support, extra), ...); `stem=None` files no stem verdict (the caller may abstain it)."""
        g = self.g
        self.g += 1
        self.members.append(self.log.record(Verdict(
            id=self._id(), subject=_sub(0, g, self.cell_idx), quantity=Q.DURATION, outcome=Outcome.NARROWED, value=None,
            decider="adjudicate_duration", reason="beams_ambiguous", detail=dict(detail or {}),
            candidates=tuple(Candidate(dict({"beats": bt, "written": bt, "dots": 0, "beam_levels": 0}, **ex), support=sp)
                             for bt, sp, ex in cands))))
        if stem:
            _stem(self.log, _sub(0, g, self.cell_idx), stem)
        self.events.append([g])
        return g

    def refuse(self, reason, q=Q.NOTEHEAD_IS_NOT_A_NOTEHEAD):
        g = self.g
        self.g += 1
        self.log.record(Verdict(id=self._id(), subject=_sub(0, g, self.cell_idx), quantity=q, outcome=Outcome.DECIDED, value=True,
                                decider="adjudicate_notehead", reason=reason))
        return g

    def stem_abstained(self, g, reason="no_stem"):
        self.log.record(Verdict(id=self._id(), subject=_sub(0, g, self.cell_idx), quantity=Q.HEAD_STEM, outcome=Outcome.ABSTAINED, value=None,
                                decider="adjudicate_head_stem", reason=reason))

    def finish(self):
        if self.voices:
            self.log.record(Verdict(id=self._id(), subject=_cell(0, self.cell_idx), quantity=Q.VOICES, outcome=Outcome.DECIDED,
                                    value={"n_voices": self.voices}, decider="test:voices", reason="one"))
        return super().finish()


def _run(log, *, one=False, two=False):
    env = {infer.NARROWED_BAR_ENV: "1", consequences.BAR_SUM_CONFIRM_ONLY_ENV: "narrowed",
           ONE: "1" if one else "0", TWO: "1" if two else "0"}
    with mock.patch.dict(os.environ, env, clear=False):
        return infer.run(log, evaluate.Report([], [], []))


def _v(log, g):
    return log.verdict(Q.DURATION, _sub(0, g))


# ROADMAP 2.686 (a), the manager's ruling 2026-12-26: the six tests below that `OMR_BAR_FILLS_WITH_EITHER` would answer keep 2.597's never for
# the UNSET arm whatever the environment (the switch explicitly unset), and each has an ON-arm twin asserting what Sean's 2026-12-26 ruling
# ("Whichever fills only Blue") allows: the length that fills, GUESSED (written by INFER, blue), carrying both lengths and never a third.
EITHER = consequences.BAR_FILLS_WITH_EITHER_ENV


def _either_unset(fn):
    """The OFF arm. Since landing run 11 (2026-12-27) `OMR_BAR_FILLS_WITH_EITHER` is ON by default, so 2.597's never is held with the
    switch set explicitly OFF (before, with it unset)."""
    def run(*a, **kw):
        with mock.patch.dict(os.environ, {EITHER: "0"}, clear=False):
            return fn(*a, **kw)
    run.__name__, run.__doc__ = fn.__name__, fn.__doc__
    return run


def _run_either(log, **kw):
    with mock.patch.dict(os.environ, {EITHER: "1"}, clear=False):
        return _run(log, **kw)


def _assert_either(case, log, g, beats):
    """The ON arm: the length that fills, GUESSED by INFER under 2.686 (a)'s reason, carrying exactly the note's own two lengths."""
    v = _v(log, g)
    case.assertEqual((v.outcome, v.value["beats"], v.reason), (Outcome.DECIDED, beats, inferences.TWO_LENGTHS_EITHER_REASON))
    case.assertTrue(v.decider.startswith("infer:"))                                    # GUESSED (blue), never a reading
    case.assertEqual(sorted(c.value["beats"] for c in v.candidates), [0.5, 1.0])       # both lengths travel on; never a third


def _longer_bar(**kw):
    """4/4: three read quarters and a note of {quarter, eighth}: the QUARTER (the longer) fills the bar."""
    b = _Bar(4, 4, **kw)
    for _ in range(3):
        b.decided(1.0)
    return b, b.note()


def _shorter_bar():
    """4/4: three read quarters, a read eighth rest and a note of {quarter, eighth}: only the EIGHTH (the shorter) fills."""
    b = _Bar(4, 4)
    for _ in range(3):
        b.decided(1.0)
    b.rest(0.5)
    return b, b.note()


class TestTheRule(unittest.TestCase):

    @_either_unset
    def test_CONTROL_both_switches_off_the_note_stays_narrowed(self):
        b, g = _longer_bar()
        log = b.finish()
        _run(log)
        self.assertEqual(_v(log, g).outcome, Outcome.NARROWED)

    def test_CONTROL_ON_twin_whichever_fills_is_written_blue(self):
        b, g = _longer_bar()
        log = b.finish()
        _run_either(log)
        _assert_either(self, log, g, 1.0)

    def test_the_longer_that_fills_is_written_GUESSED(self):
        b, g = _longer_bar()
        log = b.finish()
        self.assertEqual(inferences.two_lengths_decline(log, _cell(0, 0))[0], None)
        _run(log, one=True)
        v = _v(log, g)
        self.assertEqual((v.outcome, v.value["beats"], v.reason), (Outcome.DECIDED, 1.0, inferences.TWO_LENGTHS_LONGER_REASON))
        self.assertTrue(v.decider.startswith("infer:"))
        self.assertEqual(sorted(c.value["beats"] for c in v.candidates), [0.5, 1.0])      # GUESSED: both candidates travel on

    def test_a_rest_beside_it_is_read_and_allowed(self):
        b = _Bar(4, 4)
        b.decided(1.0)
        b.decided(1.0)
        b.rest(1.0)
        g = b.note()
        log = b.finish()
        _run(log, one=True)
        self.assertEqual(_v(log, g).value["beats"], 1.0)

    @_either_unset
    def test_switch_two_alone_does_not_take_a_stemmed_note(self):
        b, g = _longer_bar()
        log = b.finish()
        _run(log, two=True)
        self.assertEqual(_v(log, g).outcome, Outcome.NARROWED)

    def test_switch_two_ON_twin_whichever_fills_takes_the_stemmed_note_blue(self):
        b, g = _longer_bar()
        log = b.finish()
        _run_either(log, two=True)
        _assert_either(self, log, g, 1.0)


class TestNevers(unittest.TestCase):
    """Each: the refusal word, the note left narrowed, and (in the control) the same bar without the fault settles."""

    def _declines(self, log, word):
        self.assertEqual(inferences.two_lengths_decline(log, _cell(0, 0))[0], word)

    def _stays(self, log, g):
        _run(log, one=True, two=True)
        self.assertEqual(_v(log, g).outcome, Outcome.NARROWED)

    def test_1a_another_note_is_guessed(self):
        b, g = _longer_bar()
        b.durations[0] = b.log.record(Verdict(id=b._id(), subject=b.durations[0].subject, quantity=Q.DURATION, outcome=Outcome.DECIDED,
                                              value=dict(b.durations[0].value), decider="infer:something", reason="x",
                                              supersedes=b.durations[0].id))
        log = b.finish()
        self._declines(log, "something_else_in_the_bar_guessed")
        self._stays(log, g)

    def test_1b_another_note_is_narrowed(self):
        b, g = _longer_bar()
        b.note()
        log = b.finish()
        self._declines(log, "more_than_one_note_unread")
        self._stays(log, g)

    def test_1c_another_element_is_abstained(self):
        b, g = _longer_bar()
        s = b.g
        b.g += 1
        b.log.record(Verdict(id=b._id(), subject=_sub(0, s, 0), quantity=Q.DURATION, outcome=Outcome.ABSTAINED, value=None,
                             decider="adjudicate_duration", reason="no_stem_joined"))
        b.events.append([s])
        log = b.finish()
        self._declines(log, "something_else_in_the_bar_unread")
        self._stays(log, g)

    def test_1d_a_box_of_the_bar_was_refused_but_a_piece_of_another_mark_is_not_a_loss(self):
        b, g = _longer_bar()
        b.refuse("too_narrow")
        log = b.finish()
        self._declines(log, "a_box_of_the_bar_was_refused")
        self._stays(log, g)
        b, g = _longer_bar()
        b.refuse("clipped_fragment")                 # CONTROL: a piece of the next staff's ink loses nothing
        log = b.finish()
        self._declines(log, None)

    def test_1e_a_rest_box_was_refused(self):
        b, g = _longer_bar()
        b.refuse("rest_clipped_by_crop", q=Q.REST_IS_NOT_A_REST)
        log = b.finish()
        self._declines(log, "a_box_of_the_bar_was_refused")

    def test_2_one_candidate_or_three_is_not_two_lengths(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(1.0)
        g = b.note(cands=((1.0, 1.0, {}), (1.0, 0.5, {"head": "x"})))      # two candidates, ONE length
        log = b.finish()
        self._declines(log, "not_exactly_two_lengths")
        self._stays(log, g)
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(1.0)
        g = b.note(cands=((1.0, 1.0, {}), (0.5, 1.0, {"beam_levels": 1}), (0.25, 1.0, {"beam_levels": 2})))
        log = b.finish()
        self._declines(log, "not_exactly_two_lengths")
        self._stays(log, g)

    @_either_unset
    def test_3_neither_fills_and_only_the_shorter_fills_do_not_move_it(self):
        b = _Bar(4, 4)
        for _ in range(2):
            b.decided(1.0)
        g = b.note()
        log = b.finish()
        self._declines(log, "neither_length_fills_the_bar")
        self._stays(log, g)
        b, g = _shorter_bar()                          # the shorter fills: switch one never takes it (CLAUDE.md s4: never shortens)
        log = b.finish()
        _run(log, one=True)
        self.assertEqual(_v(log, g).outcome, Outcome.NARROWED)

    def test_3_ON_twin_neither_fills_still_stays_and_the_shorter_that_fills_is_written_blue(self):
        b = _Bar(4, 4)
        for _ in range(2):
            b.decided(1.0)
        g = b.note()
        log = b.finish()
        self.assertEqual(inferences.two_lengths_decline(log, _cell(0, 0), either=True)[0], "neither_length_fills_the_bar")
        _run_either(log, one=True, two=True)
        self.assertEqual(_v(log, g).outcome, Outcome.NARROWED)                       # never where neither fills
        b, g = _shorter_bar()
        log = b.finish()
        _run_either(log, one=True)
        _assert_either(self, log, g, 0.5)

    def test_4_a_meter_the_bars_chose_is_no_meter(self):
        b, g = _longer_bar(meter_reason="from_the_bars")
        log = b.finish()
        self._declines(log, "meter_not_from_the_print")
        self._stays(log, g)

    def test_5_a_tuplet_seen_refuses(self):
        b, g = _longer_bar()
        b.log.observe(_sub(0, 9, 0), Q.TUPLET_MARKER, "tuplet3", reader=READERS.DETECTOR, frame="cell", x0=0, x1=10, x_center=5)
        log = b.finish()
        self._declines(log, "tuplet_in_bar")
        self._stays(log, g)

    def test_6_two_voices_refuse(self):
        b, g = _longer_bar(voices=2)
        log = b.finish()
        self._declines(log, "not_one_voice")
        self._stays(log, g)
        b, g = _longer_bar(voices=0)                    # no voice verdict is "cannot tell", never "one"
        self._declines(b.finish(), "not_one_voice")

    def test_7_a_longer_that_exists_only_by_a_dot_nobody_placed(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(0.75)
        b.decided(1.0)
        g = b.note(cands=((0.75, 1.0, {"dots": 1, "beam_levels": 0}), (0.5, 1.0, {"dots": 0, "beam_levels": 1})))
        log = b.finish()
        self._declines(log, "the_two_lengths_differ_by_a_dot")
        self._stays(log, g)

    def test_8_a_decided_note_is_never_changed(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(1.0)
        g = b.decided(0.5)                              # the bar is short by half a beat: a read note stays as read
        log = b.finish()
        _run(log, one=True, two=True)
        self.assertEqual((_v(log, g).outcome, _v(log, g).value["beats"]), (Outcome.DECIDED, 0.5))
        self.assertTrue(_v(log, g).decider.startswith("adjudicate"))


class TestTheWidening(unittest.TestCase):

    def _stemless(self, shorter=True, stem=True):
        b, g = _shorter_bar() if shorter else _longer_bar()
        if stem:
            b.stem_abstained(g)
        log = b.finish()
        return log, g

    def _detail(self):
        return {"head": "noteheadBlack"}

    @_either_unset
    def test_a_stemless_black_head_takes_the_shorter_that_fills_under_switch_two_only(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(1.0)
        b.rest(0.5)
        g = b.note(detail=self._detail(), stem=None)
        b.stem_abstained(g)
        log = b.finish()
        self.assertEqual(inferences.two_lengths_decline(log, _cell(0, 0))[1]["fills"], "shorter")
        _run(log, one=True)
        self.assertEqual(_v(log, g).outcome, Outcome.NARROWED)                       # switch one never shortens
        _run(log, two=True)
        v = _v(log, g)
        self.assertEqual((v.outcome, v.value["beats"], v.reason), (Outcome.DECIDED, 0.5, inferences.TWO_LENGTHS_STEMLESS_REASON))

    def test_ON_twin_a_stemless_black_head_under_switch_one_takes_the_shorter_blue(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(1.0)
        b.rest(0.5)
        g = b.note(detail=self._detail(), stem=None)
        b.stem_abstained(g)
        log = b.finish()
        _run_either(log, one=True)
        _assert_either(self, log, g, 0.5)

    @_either_unset
    def test_a_stemmed_note_with_the_same_bar_is_not_taken(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(1.0)
        b.rest(0.5)
        g = b.note(detail=self._detail())                # a stem was found (no abstention): the bar may not shorten it
        log = b.finish()
        _run(log, one=True, two=True)
        self.assertEqual(_v(log, g).outcome, Outcome.NARROWED)

    def test_ON_twin_a_stemmed_note_takes_the_shorter_that_fills_blue(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(1.0)
        b.rest(0.5)
        g = b.note(detail=self._detail())
        log = b.finish()
        _run_either(log, one=True, two=True)
        _assert_either(self, log, g, 0.5)

    @_either_unset
    def test_a_flag_on_the_head_is_not_stemless(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(1.0)
        b.rest(0.5)
        g = b.note(detail={"head": "noteheadBlack", "flag_levels": 1}, stem=None)
        b.stem_abstained(g)
        log = b.finish()
        _run(log, two=True)
        self.assertEqual(_v(log, g).outcome, Outcome.NARROWED)

    def test_ON_twin_a_flagged_head_takes_the_eighth_that_fills_blue(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(1.0)
        b.rest(0.5)
        g = b.note(detail={"head": "noteheadBlack", "flag_levels": 1}, stem=None)
        b.stem_abstained(g)
        log = b.finish()
        _run_either(log, two=True)
        _assert_either(self, log, g, 0.5)


class TestEachNeverFailsWithoutItsGuard(unittest.TestCase):
    """The control that can fail: patch one guard out and the bad move appears."""

    def test_without_the_refused_box_guard_the_bar_moves(self):
        b, g = _longer_bar()
        b.refuse("too_narrow")
        log = b.finish()
        with mock.patch.object(inferences, "_real_refusal_in_bar", lambda *a: None):
            _run(log, one=True)
        self.assertEqual(_v(log, g).outcome, Outcome.DECIDED)

    def test_without_the_guessed_neighbour_guard_the_bar_moves(self):
        b, g = _longer_bar()
        b.durations[0] = b.log.record(Verdict(id=b._id(), subject=b.durations[0].subject, quantity=Q.DURATION, outcome=Outcome.DECIDED,
                                              value=dict(b.durations[0].value), decider="infer:x", reason="x", supersedes=b.durations[0].id))
        log = b.finish()
        with mock.patch.object(inferences, "_is_guessed_length", lambda *a: False):
            _run(log, one=True)
        self.assertEqual(_v(log, g).outcome, Outcome.DECIDED)

    def test_without_the_one_voice_guard_the_bar_moves(self):
        from tools.omr.staged import one_note
        b, g = _longer_bar(voices=2)
        log = b.finish()
        with mock.patch.object(one_note, "one_voice", lambda *a: True):
            _run(log, one=True)
        self.assertEqual(_v(log, g).outcome, Outcome.DECIDED)

    def test_without_the_dot_guard_the_dotted_longer_is_written(self):
        b = _Bar(4, 4)
        for _ in range(3):
            b.decided(0.75)
        b.decided(1.0)
        g = b.note(cands=((0.75, 1.0, {"dots": 1}), (0.5, 1.0, {"dots": 0, "beam_levels": 1})))
        log = b.finish()
        with mock.patch.object(inferences, "_lengths_differ_by_a_dot", lambda *a: False):
            _run(log, one=True)
        self.assertEqual(_v(log, g).value["beats"], 0.75)

    def test_without_the_tuplet_guard_the_bar_moves(self):
        b, g = _longer_bar()
        b.log.observe(_sub(0, 9, 0), Q.TUPLET_MARKER, "tuplet3", reader=READERS.DETECTOR, frame="cell", x0=0, x1=10, x_center=5)
        log = b.finish()
        with mock.patch.object(inferences, "bar_has_tuplet", lambda *a: ()), \
                mock.patch("tools.omr.staged.consequences._bar_has_tuplet", lambda *a, **k: False):
            _run(log, one=True)
        self.assertEqual(_v(log, g).outcome, Outcome.DECIDED)


class TestTheFlags(unittest.TestCase):

    def test_default_off_and_only_an_on_word_enables(self):
        for fn, env in ((consequences.bar_fills_with_the_longer_enabled, ONE),
                        (consequences.bar_settles_stemless_black_head_enabled, TWO)):
            for word, on in ((None, False), ("", False), ("0", False), ("nope", False), ("1", True), ("on", True), ("yes", True), ("true", True)):
                with mock.patch.dict(os.environ, {}, clear=False):
                    os.environ.pop(env, None)
                    if word is not None:
                        os.environ[env] = word
                    self.assertEqual(fn(), on, (env, word))


if __name__ == "__main__":
    unittest.main()
