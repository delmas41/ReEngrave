"""ROADMAP 2.63: the order EVALUATE runs its rules in is DECLARED, not typed.

`evaluate._pass` sorted `RULES` by the cause's DOWNHILL rank alone. The four
`meter`-caused rules share one rank, so they ran in the order they were
registered -- their line numbers in `consequences.py` -- and the comment on
`Q.REST_IS_NOT_A_REST` in `DOWNHILL` credited `reinstate_rest_between_staves`'s
place after `reconcile_duration` to the effect's position, which did not
enter the sort (`docs/evaluate-sequence-2026-10-07.md` §3).

`execution_order` now keys on (cause rank, effect rank). These tests read
that order directly and prove, with a reversed registration as the control,
which pairs the key governs and which pair file order still governs.

⚠️ RUN RED FIRST against the tree before `execution_order` existed: every
test here fails on `AttributeError`, and the control test's own assertion
would fail against the old cause-only key (reversed registration put the
reinstate rule FIRST among the meter rules).
"""
from __future__ import annotations

import unittest
from unittest import mock

from tools.omr.staged import consequences  # noqa: F401 -- registers rules
from tools.omr.staged import evaluate
from tools.omr.staged.record import Q


def _names(rules):
    return [r.fn.__name__ for r in rules]


def _meter_rules():
    return [r for r in evaluate.RULES if r.cause == Q.METER]


class TestTheExecutionOrderIsDeclared(unittest.TestCase):
    def test_the_real_order_runs_the_documented_sequence(self):
        """What `_pass` runs, read off the function rather than inferred
        from a report. The meter-caused rules come last, with the
        reinstatement after every `duration` writer."""
        order = _names(evaluate.execution_order())
        self.assertEqual(order, [
            "name_part", "join_parts", "restate_pitch", "respell_accidental",
            # ROADMAP 2.671: a staff's transposition, once its part's name and the decided keys stand; no rule below reads it
            "carry_part_transposition",
            "move_glyph", "apply_printed_accidental",
            # ROADMAP 2.690 rule 2 (OMR_FLAT_BOWL_TOO_TALL, built OFF): same cause as the boxed sign's own rule, registered after it
            "narrow_flat_bowl_too_tall",
            "narrow_sharp_uprights_too_short",        # ROADMAP 2.690 rule 3 (OMR_SHARP_UPRIGHTS_TOO_SHORT, built OFF)
            # ROADMAP 2.653: a sign read plain from the page's ink (add-only) is applied AFTER every boxed sign's rule, before an arc asks what its notes sound
            "apply_sign_read_before_its_note",
            # ROADMAP 2.690 rule 1 (OMR_SIGN_TWO_READINGS, built OFF): a boxed sign two readings name differently reopens its notes only after
            # every boxed sign with its carry and every sign read from the ink are applied
            "narrow_sign_two_readings",
            # ROADMAP 2.751 (OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT, default ON 2027-01-01): the sign level with a chord's note opens the spelling every sign before it left standing
            "narrow_sign_at_notes_height",
            # ROADMAP 2.669 rule 2 (OMR_OTHER_STAFF_SIGN, built OFF): another staff's sign narrows a note only after every sign of its own is applied
            "narrow_by_another_staffs_sign",
            # ROADMAP 2.762 (OMR_SIGN_FROM_ANOTHER_PART, default ON 2027-01-01): the sign another part prints is judged once every note's own sign is applied
            "confirm_sign_by_another_part",
            # ROADMAP 2.344 r2: an arc waiting for what its two notes sound is settled once every note's pitch and alteration are filed
            "settle_page_arc_by_sounding", "settle_arc_by_sounding",
            # ROADMAP 2.78: a stem's value reaches its heads' durations BEFORE
            # any meter rule reads them (the bar sums read heads that agree)
            "share_stem_value",
            # ROADMAP 2.80b: a narrow box read as an eighth rest takes its
            # length (cause: an ADJUDICATE verdict about one mark, never the
            # bar) BEFORE any meter rule sums a bar missing it
            "size_reinstated_rest",
            # ROADMAP 2.99: rest-sized ink nobody boxed, read as an eighth or
            # quarter rest on its own shape, takes its length -- the same
            # cause class and place as its sibling
            "size_unboxed_rest",
            # ROADMAP 2.145: the ink a refused stemless head box stood on, read
            # as a rest, takes its length -- beside its sibling
            "size_head_ink_rest",
            # ROADMAP 2.713 (OMR_NOTE_THAT_FILLS_THE_BAR_TAKES_NO_DOT, built OFF): the first meter rule, so no rule after it sums or re-reads a dot the bar forbids
            "no_dot_on_a_note_that_fills_the_bar",
            "size_measure_rest",
            "reconcile_chord_duration", "reconcile_duration",
            "reinstate_rest_between_staves",
            # ROADMAP 2.68: text pairs last -- it changes no note
            "pair_word_and_dynamic"])

    def test_reinstate_runs_after_reconcile_even_if_registered_first(self):
        """⚠️ THE CONTROL. Reverse the registration order of the meter rules
        and the effect key must STILL put `reinstate_rest_between_staves`
        (effect `rest_is_not_a_rest`) after every `meter -> duration` rule.
        Against the old cause-only key the reinstatement came FIRST here."""
        reversed_meter = list(reversed(_meter_rules()))
        others = [r for r in evaluate.RULES if r.cause != Q.METER]
        with mock.patch.object(evaluate, "RULES", others + reversed_meter):
            order = _names(evaluate.execution_order())
        meter_part = [n for n in order
                      if n in _names(reversed_meter)]
        self.assertEqual(meter_part[-1], "reinstate_rest_between_staves")
        self.assertEqual(set(meter_part[:-1]),
                         {"no_dot_on_a_note_that_fills_the_bar", "size_measure_rest", "reconcile_chord_duration",
                          "reconcile_duration"})

    def test_a_pair_sharing_cause_and_effect_still_follows_registration(self):
        """`reconcile_chord_duration` before `reconcile_duration` is a real
        dependency (both `meter -> duration`), and it is FILE ORDER that
        carries it -- `test_staged_chord_duration` pins that on purpose.
        Reversing the registration must therefore reverse this pair: the
        key does not pretend to order what it cannot see."""
        reversed_meter = list(reversed(_meter_rules()))
        others = [r for r in evaluate.RULES if r.cause != Q.METER]
        with mock.patch.object(evaluate, "RULES", others + reversed_meter):
            order = _names(evaluate.execution_order())
        self.assertLess(order.index("reconcile_duration"),
                        order.index("reconcile_chord_duration"))
        # ... and on the real registration the pair is the right way round.
        real = _names(evaluate.execution_order())
        self.assertLess(real.index("reconcile_chord_duration"),
                        real.index("reconcile_duration"))

    def test_the_pass_runs_the_rules_in_that_order(self):
        """`_pass` must consume `execution_order`, not keep a second sort.
        Proved by behaviour, not by reading the source (CLAUDE.md §6c): with
        every rule replaced by a recorder, the order `_pass` calls them in
        is the order `execution_order` returns."""
        import dataclasses
        from tools.omr.staged.record import Kind, Log

        called = []

        def recorder(name):
            def fn(log, subject, cause):
                called.append(name)
                return []
            fn.__name__ = name          # `_names` reads it
            return fn

        stand_ins = [dataclasses.replace(r, fn=recorder(r.fn.__name__),
                                         stub=False)
                     for r in reversed(evaluate.RULES)]
        log = Log()
        log.freeze()
        # One subject per scope so every rule is visited once; a cause that
        # is absent is reported `cause_absent` BEFORE `fn` is called, so the
        # recorder must be reached another way: patch `_cause_for` to hand
        # back a DECIDED-looking cause.
        fake_cause = mock.Mock(outcome=evaluate.Outcome.DECIDED, id="v")
        with mock.patch.object(evaluate, "RULES", stand_ins), \
                mock.patch.object(evaluate, "_cause_for",
                                  return_value=fake_cause), \
                mock.patch.object(Log, "subjects",
                                  return_value=(mock.Mock(
                                      to_key=lambda: "s"),)):
            evaluate._pass(log, evaluate.Report([], [], []), progress=False)
        self.assertEqual(called, _names(evaluate.execution_order(stand_ins)))
        # the reinstatement is still the last MUSIC rule; ROADMAP 2.68's text
        # pairing (`Q.DIRECTION -> Q.MARKING`) runs after every one of them
        self.assertEqual(called[-2:], ["reinstate_rest_between_staves",
                                       "pair_word_and_dynamic"])


if __name__ == "__main__":
    unittest.main()
