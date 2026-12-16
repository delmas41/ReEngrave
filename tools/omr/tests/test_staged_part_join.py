"""The part join: a slot that is the ordinal may not be used as a slot, and
the reader that would supply a real one must actually be called.

⚠️ TWO DEFECTS, ONE SYMPTOM. On Litolff Beethoven 5 mvt 1 pdf p.1-4 the
exported file held parts of 111, 93 and 16 measures -- `<measure number="82">`
naming a different instant in different parts -- and 12 of 75 staff-systems
were joined to the wrong instrument. Both trace to the SAME chain:

    pipeline.run_staged drops `pdf_path`
      -> gather_margin_labels abstains `not_implemented` on 75 of 75
      -> adjudicate_instrument abstains `no_evidence` on 75 of 75
      -> adjudicate_slot_index falls back to the staff's own ordinal
      -> adjudicate_part_partition calls that table a "slot" join
      -> the exporter grafts across systems of 12, 11 and 8 staves.

These tests pin the two links this repo can fix without a new reader: the
forward, and the refusal.
"""

from __future__ import annotations

import unittest
import os
from unittest import mock

from tools.omr.staged import adjudicate, pipeline
from tools.omr.staged import record as R
from tools.omr.staged import adjudicators  # noqa: F401  -- registers them
from tools.omr.staged.adjudicators.identity import _slots_are_ordinals
from tools.omr.staged.record import Log, Outcome, Q, READERS


# ─────────────────────────────────────────────────────────────────────────────
# The forward: a reader that is never called reports "not implemented"
# ─────────────────────────────────────────────────────────────────────────────


class _SpyGather:
    """Stands in for `gather.gather`, recording what it was handed."""

    def __init__(self):
        self.kwargs = None

    def __call__(self, prepared, **kwargs):
        self.kwargs = kwargs
        log = Log()
        log.freeze()
        return log


class TestTheMarginLabelReaderIsReachable(unittest.TestCase):
    """⚠️ `gather` has taken a `pdf_path` since it was written and the ONLY
    call site that ever supplied it was its own internal forward to
    `gather_margin_labels`. `run_staged` took the path, rasterised with it and
    dropped it -- so every staged run this repo has ever made filed
    `not_implemented: "no pdf_path supplied to gather()"` on every staff.

    A parameter with no producer is indistinguishable from a page that prints
    no labels, which is why this is asserted rather than read off a run."""

    def _run(self, **kw):
        spy = _SpyGather()
        real_gather = pipeline.gather.gather
        real_prepare = pipeline.prepare_pages
        pipeline.gather.gather = spy
        pipeline.prepare_pages = lambda p, pages, dpi=600: []
        try:
            pipeline.run_staged("/some/score.pdf", [0], **kw)
        finally:
            pipeline.gather.gather = real_gather
            pipeline.prepare_pages = real_prepare
        return spy.kwargs

    def test_run_staged_forwards_the_pdf_path_to_gather(self):
        kwargs = self._run()
        self.assertEqual(kwargs["pdf_path"], "/some/score.pdf")

    def test_the_ocr_rungs_are_forwarded_and_default_ON(self):
        """⚠️⚠️ ON by default since 2026-09-16 (Sean's call), and THIS TEST
        WAS SHIPPED RED PINNING THE OLD DEFAULT. It asserted `False` for two
        days after PR #34 flipped `run_staged`'s defaults to `True`; PR #34's
        own description said these modules could not be run in its container
        and asked for them to be run locally, and they were not. Found at
        landing time by running them, with a control on pristine main to
        prove the failure was not the merge's.

        That is CLAUDE.md's *"A flag's OFF test must follow its DEFAULT"*
        arriving one layer up: not the flag's own off-word test this time,
        but the TEST THAT PINS THE DEFAULT. The failure direction is the
        dangerous one -- a red test that looks like somebody else's problem
        is a red test nobody attributes.

        The claim is now the current one: both rungs ON, both switchable OFF.
        The measured price is in
        `benchmarks/omr-surya-staged-cost-2026-09/FINDINGS.md` (17.8 s/page
        attributable, 20.5% of a real gather), not the "~75%" that never
        existed."""
        self.assertIs(self._run()["surya_fallback"], True)
        self.assertIs(self._run()["ocr_fallback"], True)
        off = self._run(surya_fallback=False, ocr_fallback=False)
        self.assertIs(off["surya_fallback"], False)
        self.assertIs(off["ocr_fallback"], False)

    def test_the_cli_exposes_the_rungs(self):
        """A forward nothing can switch on is still unreachable from the
        command line, which is where every artefact in this repo is made."""
        import contextlib
        import io

        from tools.omr.staged.__main__ import main

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            with self.assertRaises(SystemExit):
                main(["--help"])
        text = buf.getvalue()
        # ⚠️ ABSENCE IS ON: the flags are `--no-surya` / `--no-ocr` since
        # 2026-09-16. Asserting the bare `--surya` is what made this test red
        # on main -- and note a bare `assertIn("--surya", text)` would PASS
        # vacuously against the string `--no-surya`, so each is asserted with
        # its `--no-` prefix and the bare opt-in form is asserted ABSENT.
        self.assertIn("--no-surya", text)
        self.assertIn("--no-ocr", text)
        self.assertNotIn(" --surya", text)
        self.assertNotIn(" --ocr", text)


# ─────────────────────────────────────────────────────────────────────────────
# The refusal: a contiguous slot table carries nothing the ordinal does not
# ─────────────────────────────────────────────────────────────────────────────


def _two_systems(sizes, page=0):
    """A document whose systems print `sizes` staves each.

    Nothing supplies a margin label, so `adjudicate_slot_index` falls to the
    staff's own ordinal -- which is exactly what it does on every real page
    today, and is the input under test.
    """
    log = Log()
    for s, n in enumerate(sizes):
        log.observe(R.system(page, s), Q.SYSTEM_STAFF_COUNT, n,
                    reader=READERS.GEOMETRY, frame="system")
        for i in range(n):
            log.observe(R.staff(page, s, i), Q.STAFF_ORDINAL, i,
                        reader=READERS.GEOMETRY, frame="system")
    return log


class _V:
    """The two fields `_slots_are_ordinals` reads, and nothing else."""

    def __init__(self, page, system, value):
        self.subject = R.staff(page, system, 0)
        self.value = value


class TestASlotTableThatIsTheOrdinal(unittest.TestCase):
    def test_contiguous_on_every_system_is_the_ordinal(self):
        v = [_V(0, 0, i) for i in range(11)] + [_V(0, 1, i) for i in range(8)]
        self.assertTrue(_slots_are_ordinals(v))

    def test_a_gap_anywhere_is_a_real_slot_table(self):
        """⚠️ THE GAP IS THE WHOLE POINT. `slots.align` matches a system
        against a reference lineup with deletions allowed, so a tacet staff
        leaves a MISSING slot and the staves below it keep their identity.
        That is the information a slot has and an ordinal does not."""
        # system 1 suppresses slots 1, 5 and 6 -- the Litolff p.3 shape
        v = ([_V(0, 0, i) for i in range(11)]
             + [_V(0, 1, i) for i in (0, 2, 3, 4, 7, 8, 9, 10)])
        self.assertFalse(_slots_are_ordinals(v))

    def test_a_repeated_slot_is_not_the_ordinal_either(self):
        v = [_V(0, 0, i) for i in range(3)] + [_V(0, 1, 0), _V(0, 1, 0)]
        self.assertFalse(_slots_are_ordinals(v))

    def test_an_empty_table_is_not_an_ordinal_table(self):
        """Nothing to join on is a different answer from "the join is the
        ordinal", and the caller's two branches must not collapse."""
        self.assertFalse(_slots_are_ordinals([]))


class TestThePartJoinRefusesAGraft(unittest.TestCase):
    """⚠️ THE POSITIVE CONTROL IS IN THE SAME CLASS, deliberately: a battery
    of refusal tests can pass by refusing everything."""

    @mock.patch.dict(os.environ, {"OMR_LINEUP_FROM_NAMES": "0"})  # 2.555 landed ON: these pin the by-count reference path (flag 0); with it ON a movement naming nothing is `no_reference`
    def test_disagreeing_systems_with_ordinal_slots_refuse(self):
        log = _two_systems([11, 8])
        adjudicate.run(log)
        v = log.verdict(Q.PART_PARTITION, R.DOCUMENT)
        self.assertIs(v.outcome, Outcome.DECIDED)
        self.assertEqual(v.reason, "deduced_anchor")
        self.assertEqual(v.value["join"], "ordinal")
        self.assertEqual(v.value["reason"], "slots_are_ordinals")

    def test_agreeing_systems_still_join_by_ordinal(self):
        """The no-op branch, unchanged. Measured identical to truth and to the
        slot join on 3 documents, so it must not move."""
        log = _two_systems([11, 11])
        adjudicate.run(log)
        v = log.verdict(Q.PART_PARTITION, R.DOCUMENT)
        self.assertEqual(v.reason, "ordinal")
        self.assertEqual(v.value["join"], "ordinal")

    def test_a_GAPPED_slot_table_is_still_used_to_join(self):
        """⚠️⚠️ THE POSITIVE CONTROL THE OTHER TESTS COULD NOT SUPPLY, AND A
        MUTATION IS WHY IT EXISTS. Bypassing `_slots_are_ordinals` entirely
        (`if usable:`) refuses EVERY document and left the suite green: every
        refusal test was satisfied by a rule that refuses unconditionally.

        ⚠️ The population is UNREACHABLE END TO END TODAY, and that is a
        finding rather than a testing inconvenience: `adjudicate_slot_index`
        returns the staff's own ordinal on every page, so no real record has
        ever carried a gapped table. The verdicts are therefore injected, and
        `Q.SLOT_INDEX` is held out of the order so nothing overwrites them --
        which is the honest way to exercise a branch the pipeline cannot yet
        reach, as against pretending it can."""
        from tools.omr.staged.adjudicate import REGISTRY, _ensure_decisions
        from tools.omr.staged.record import Verdict

        _ensure_decisions()
        log = Log()
        for s, n in ((0, 11), (1, 8)):
            log.observe(R.system(0, s), Q.SYSTEM_STAFF_COUNT, n,
                        reader=READERS.GEOMETRY, frame="system")
            for i in range(n):
                log.observe(R.staff(0, s, i), Q.STAFF_ORDINAL, i,
                            reader=READERS.GEOMETRY, frame="system")
        log.freeze()

        # system 1 suppresses slots 1, 5 and 6 -- the Litolff p.3 shape, as a
        # reference alignment with deletions would report it
        gapped = {0: list(range(11)), 1: [0, 2, 3, 4, 7, 8, 9, 10]}
        for s, values in gapped.items():
            for i, slot in enumerate(values):
                log.record(Verdict(
                    id=log._next_id("vrd"), subject=R.staff(0, s, i),
                    quantity=Q.SLOT_INDEX, outcome=Outcome.DECIDED,
                    value=slot, decider="injected", reason="named"))

        adjudicate.run(log, order=(Q.SYSTEM_STAFF_COUNT,
                                   Q.PART_PARTITION))
        v = log.verdict(Q.PART_PARTITION, R.DOCUMENT)
        self.assertEqual(v.reason, "slot")
        self.assertEqual(v.value["join"], "slot")
        self.assertEqual(v.value["slots"], list(range(11)))

    def test_no_slots_at_all_is_a_DIFFERENT_refusal(self):
        """⚠️ TWO REFUSALS, TWO REASONS, AND THEY MUST NOT COLLAPSE. *"No slot
        was decided"* and *"every slot is the staff's position"* are different
        facts needing different repairs -- the first wants a reader, the second
        wants a reference lineup -- and a `deduced_anchor` that cannot say
        which sends the next person to the wrong module.

        ⚠️ THIS TEST EXISTS BECAUSE A MUTATION SURVIVED. Bypassing
        `_slots_are_ordinals` entirely (`if usable:`) refuses every document
        and left the suite GREEN: the refusal tests were all satisfied by a
        rule that refuses unconditionally, which is exactly what a battery of
        refusal tests does when nothing in it can distinguish them."""
        log = Log()
        for s, n in ((0, 3), (1, 2)):
            log.observe(R.system(0, s), Q.SYSTEM_STAFF_COUNT, n,
                        reader=READERS.GEOMETRY, frame="system")
            for i in range(n):
                # the staff subject exists, but nothing supplies an ORDINAL,
                # so `adjudicate_slot_index` abstains `no_ordinal`
                log.observe(R.staff(0, s, i), Q.STAFF_SPACING, 41.25,
                            reader=READERS.GEOMETRY, frame="page")
        adjudicate.run(log)
        self.assertIs(log.verdict(Q.SLOT_INDEX, R.staff(0, 0, 0)).outcome,
                      Outcome.ABSTAINED)
        v = log.verdict(Q.PART_PARTITION, R.DOCUMENT)
        self.assertEqual(v.reason, "deduced_anchor")
        self.assertEqual(v.value["reason"], "slots_unusable")

    @mock.patch.dict(os.environ, {"OMR_LINEUP_FROM_NAMES": "0"})  # 2.555 landed ON: these pin the by-count reference path (flag 0); with it ON a movement naming nothing is `no_reference`
    def test_the_slots_really_were_the_ordinals(self):
        """⚠️ The premise, asserted rather than assumed.

        ⚠️⚠️ AND IT WENT RED ON 2026-09-11, WHICH IS WHAT ITS OWN PREVIOUS
        DOCSTRING SAID IT WOULD DO: *"if `adjudicate_slot_index` ever starts
        producing a gapped table this test goes red ... which is the signal
        the next repair needs"*. The short system's staves no longer take the
        ordinal -- nothing supplies a margin label in this fixture, so every
        one of them ABSTAINS -- `reference_names_nothing`, because the
        reference lineup names nothing to pair against, which is a different
        fact from "this staff has no name" and is reported as one. The FULL system is unchanged, and that is the half the
        refusal below rests on: one contiguous system's table is still the
        ordinal, so `part_partition` still refuses."""
        log = _two_systems([11, 8])
        adjudicate.run(log)
        full = [log.verdict(Q.SLOT_INDEX, R.staff(0, 0, i)).value
                for i in range(11)]
        self.assertEqual(full, list(range(11)))
        for i in range(8):
            v = log.verdict(Q.SLOT_INDEX, R.staff(0, 1, i))
            self.assertIs(v.outcome, Outcome.ABSTAINED)
            self.assertEqual(v.reason, "reference_names_nothing")


def _vrd(i, subject, quantity, value, outcome="decided", reason="x"):
    return {"id": f"vrd:{i:06d}", "subject": subject, "quantity": quantity,
            "outcome": outcome, "value": value, "decider": "t",
            "reason": reason, "considered": [], "used": [], "missing": [],
            "declined": [], "excluded": [], "correlated": [],
            "candidates": [], "basis": [], "margin": None,
            "supersedes": None, "detail": {}}


def _record_with_join(join_value, join_reason, slots):
    """Two systems printing 3 and 2 staves -- the shape that refuses.

    `slots` maps a staff subject to its `Q.SLOT_INDEX`, so one fixture can
    express both a contiguous (ordinal) table and a gapped (real) one.
    """
    verdicts = [_vrd(1, "document", Q.PART_PARTITION, join_value,
                     reason=join_reason)]
    n = 10
    for s, count in enumerate((3, 2)):
        for i in range(count):
            key = f"staff/0/{s}/{i}"
            verdicts.append(_vrd(n, key, Q.MEASURE_PARTITION, 1))
            n += 1
            if key in slots:
                verdicts.append(_vrd(n, key, Q.SLOT_INDEX, slots[key]))
                n += 1
    return {"record": {"observations": [], "verdicts": verdicts,
                       "abstentions": [], "counts": {}}, "summary": {}}


class TestTheExporterTakesTheFragmentPath(unittest.TestCase):
    """⚠️ The refusal is only worth having if the exporter honours it. The
    fragment fallback is the LEGACY behaviour and is kept: it pairs with
    nothing in a reference and scores badly, and it is still right, because
    the alternative is grafting one instrument's music onto another."""

    def test_a_refused_join_exports_one_part_per_system_staff(self):
        from tools.omr.staged import export as SX

        ordinal_slots = {f"staff/0/0/{i}": i for i in range(3)}
        ordinal_slots.update({f"staff/0/1/{i}": i for i in range(2)})
        _xml, rep = SX.to_musicxml(_record_with_join(
            {"join": "ordinal", "reason": "slots_are_ordinals"},
            "deduced_anchor", ordinal_slots))
        self.assertEqual(rep["part_join"]["join_used"], "fragments")
        self.assertTrue(rep["part_join"]["fragmented"])
        self.assertEqual(rep["part_join"]["parts"], 5)

    def test_a_real_slot_table_still_joins(self):
        """THE POSITIVE CONTROL, at the exporter. A fixture that fragments
        under every input would pass the test above for free."""
        from tools.omr.staged import export as SX

        gapped = {f"staff/0/0/{i}": i for i in range(3)}
        gapped.update({"staff/0/1/0": 0, "staff/0/1/1": 2})   # slot 1 tacet
        _xml, rep = SX.to_musicxml(_record_with_join(
            {"join": "slot", "slots": [0, 1, 2]}, "slot", gapped))
        self.assertEqual(rep["part_join"]["join_used"], "slot")
        self.assertFalse(rep["part_join"]["fragmented"])
        self.assertEqual(rep["part_join"]["parts"], 3)


if __name__ == "__main__":
    unittest.main()
