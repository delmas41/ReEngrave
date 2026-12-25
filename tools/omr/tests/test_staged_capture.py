"""`staged.capture` — SHAPE, POSITION, IMAGE and RESOLUTION, per family.

⚠️ THREE KINDS OF TEST LIVE HERE AND THEY ARE NOT INTERCHANGEABLE.

**Instrument tests** drive the walkers over synthetic code whose fault is known
by construction, so a question that stops working goes red rather than
reporting a clean tree.

**Anti-drift tests** re-read the REAL `gather.py` and fail when a fact this
module declares stops being true of the tree — `_RESOLVED`'s one entry and
`UNIVERSAL_DETECTOR_ROWS` are both declarations, and a declaration nobody
checks is how `ARITY_FIELDS` shipped incomplete on its first day.

**Regression tests** pin the two modelling bugs this module's own first run
had. Both produced a plausible table:

* two EVALUATE rules share `effect=Q.PITCH` (`restate_pitch` and
  `move_glyph`), so a dict keyed on the effect kept the second — and the
  `note` family, the exemplar, reported NO shape fact and NO position fact.
* keying position on *"does this decision read a position quantity"* gave
  `slur` and `tie` a **MEASURED** position off the NOTEHEADS' positions, which
  `adjudicate_arc_kind` legitimately reads for the tie/slur grammar. The
  module's own KNOWN_GAPS text said *"the NOTES' positions, not the arc's"* and
  contradicted its own table.

Neither would have been caught by a test that only asserted the tool runs.

⚠️ ROADMAP 2.654 SPLIT THIS FILE: the registry questions (SHAPE, POSITION,
IMAGE, LOCATION, RESOLUTION, the synthetic walker) -- both regressions above
among them -- are in `test_staged_capture_registry.py`, in the fast tier. What
is left here runs the CLI and the sibling checks in a subprocess, plus the one
test left failing on a real fault of the grader.
"""

from __future__ import annotations

import ast
import unittest

from tools.omr.staged import capture
from tools.omr.staged import gather  # noqa: F401  -- the subject of the walk
from tools.omr.staged.capture import (COMPOSES, DIRECT_PIXELS, ERASED,
                                      ERASED_ELSE_INTACT,
                                      INTACT, LETTERBOXED,
                                      NO_RASTER, OWN_ERASURE, PAGE_RASTER,
                                      STAFF_GRID_POSITION, UNSCORED)


# ─────────────────────────────────────────────────────────────────────────────
# The instrument is alive
# ─────────────────────────────────────────────────────────────────────────────

class TestTheToolIsAliveAtAll(unittest.TestCase):
    """⚠️ THE POSITIVE CONTROLS, ASSERTED RATHER THAN PRINTED.

    A derived check that matches nothing reports a clean tree. `--check` exits
    2 on any control at zero; these assert the controls are non-zero in the
    first place, so a walker that silently stops matching cannot pass by
    finding nothing.
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.rep = capture.report()

    def test_every_control_is_non_zero(self) -> None:
        zero = [k for k, v in self.rep["controls"].items() if not v]
        self.assertEqual(zero, [], "a control at zero means the question "
                                   "never reached its subject")

    def test_it_walks_every_observe_site_gather_actually_has(self) -> None:
        # Derived on both sides: count `log.observe` in the real source and
        # require the walker to have reached at least that many quantities.
        src = (capture._HERE / "gather.py").read_text()
        calls = sum(1 for n in ast.walk(ast.parse(src))
                    if isinstance(n, ast.Call)
                    and isinstance(n.func, ast.Attribute)
                    and n.func.attr == "observe")
        self.assertGreaterEqual(self.rep["observe"]["n_sites"], calls)

    def test_check_exits_TWO_on_a_dead_control(self) -> None:
        """⚠️⚠️ THE CONTROLS ARE CHECKED BEFORE THE FINDINGS, and a test that
        only asserts they are non-zero TODAY does not test that.

        Found by a mutation arm: deleting the dead-control guard from `main`
        left every test green, because the controls are non-zero on this tree
        — so the guard could stop existing and nothing would notice. This
        forces one to zero and requires exit 2, which must beat the ordinary
        findings path (exit 0/1).
        """
        import contextlib
        import io
        real = capture.report

        def dead_report():
            rep = real()
            rep["controls"]["observe_sites_walked"] = 0
            return rep

        capture.report = dead_report
        try:
            with contextlib.redirect_stdout(io.StringIO()), \
                    contextlib.redirect_stderr(io.StringIO()) as err:
                rc = capture.main(["--check"])
        finally:
            capture.report = real
        self.assertEqual(rc, 2)
        self.assertIn("DEAD QUESTION", err.getvalue())

    def test_nothing_is_unresolved(self) -> None:
        """⚠️ EVERY UNRESOLVED SITE IS ACCOUNTED FOR, which is a weaker claim
        than *there are none* and became the true one on 2026-09-17.

        `positions.py` emits its ten quantities through two helpers that take
        the quantity as a PARAMETER, so the walker reads a name where it needs
        a literal. Both sites are in `KNOWN_GAPS` with the argument for why
        inlining six copies to satisfy this walker would be building to the
        instrument. ⚠️ The assertion is that each unresolved site is ON that
        list — so a NEW one still fails, which is what this test is for."""
        for u in self.rep["observe"]["unresolved"]:
            with self.subTest(where=u["where"]):
                self.assertIsNotNone(
                    capture._gap_key(f"UNRESOLVED observe site {u['where']}"),
                    "an unresolved site with no KNOWN_GAPS entry")
        self.assertEqual(self.rep["rasters"]["undeclared_readers"], [])

    def test_an_unaccounted_unresolved_site_still_FAILS(self) -> None:
        """The positive control the test above needs: relaxing *there are
        none* to *they are accounted for* is only safe if an unaccounted one
        is still caught."""
        self.assertIsNone(capture._gap_key(
            "UNRESOLVED observe site _some_new_helper:1 — its quantity "
            "could not be derived"))

    def test_render_produces_the_table(self) -> None:
        out = capture.render(self.rep)
        self.assertIn("family", out)
        self.assertIn("POSITIVE CONTROLS", out)


# ─────────────────────────────────────────────────────────────────────────────
# LOCATION -- the one test left failing (ROADMAP 2.654); the rest of the class
# is in `test_staged_capture_registry.py`
# ─────────────────────────────────────────────────────────────────────────────

class TestLocationIsNotPosition(unittest.TestCase):
    """⚠️ A GRADING OF WHAT IS THERE, NEVER AN EXEMPTION.

    ⚠️⚠️ LEFT FAILING ON A REAL FAULT OF THE GRADER (ROADMAP 2.654), not a stale
    expectation: `rest`, `time` and `slur` have no staff-relative location of
    their OWN ink, and `families()` grades `location_frames` from every row the
    family's decision reads, unioned over every site that files it -- without the
    own-ink guard the `position` column has. Three causes, by first commit:
    `slur` from 0e9311136 (2.166: `arc_kind` reads `Q.SYSTEM_ARC`, whose
    `width_spaces` is a size; and `Q.WEDGE_BOX`, a hairpin's row); `rest` and
    `time` from f6a76623b (2.273: `gather_arc_strip` files `width_spaces` on
    `Q.GLYPH_BOX`, a universal detector row, so EVERY detector family is graded
    staff-relative off arc boxes); `time` again from 0727516bb (2.356: the meter
    reads `Q.GLYPH_BAND_DISTANCE`, a contested REST's owner candidates).
    """

    @classmethod
    def setUpClass(cls) -> None:
        cls.rows = {r["family"]: r for r in capture.report()["rows"]}

    def test_a_family_with_only_page_and_cell_frames_does_not_compose(self):
        for family in ("rest", "time", "slur"):
            with self.subTest(family=family):
                self.assertNotIn(COMPOSES, self.rows[family]["location_frames"])



# ─────────────────────────────────────────────────────────────────────────────
# The gap inventory
# ─────────────────────────────────────────────────────────────────────────────

class TestItDoesNotSILENCEItsSiblings(unittest.TestCase):
    """⚠️⚠️ AN AUDITOR THAT NAMES A KEY IS NOT A CONSUMER OF IT.

    This module asks whether a row records which raster it came from, so
    `"staff_lines_erased"` appears in its own source. `wiring`'s DETAIL
    question reports a key written and read by nobody — and it counted that
    mention as a read, turning its own two entries STALE and taking
    `wiring --check` from 0 to 1 on a key still consumed by nothing.

    The control was run BEFORE the conclusion: `wiring --check` exits 0 on the
    base commit and 1 with this module added, so the break is this module's
    and not pre-existing. (`gather_coverage --check` exits 2 on BOTH, which is
    what a pre-existing failure looks like.)
    """

    def test_this_module_declares_itself_a_derived_check(self) -> None:
        self.assertIs(capture.DERIVED_CHECK, True)

    def test_wiring_skips_it_and_NOT_a_real_consumer(self) -> None:
        from tools.omr.staged import wiring
        self.assertTrue(wiring._declares_derived_check(
            capture._HERE / "capture.py"))
        # ⚠️ THE POSITIVE CONTROL. A predicate that answered True for
        # everything would pass the assertion above and silence the question
        # for every module in the tree.
        for other in ("gather.py", "export.py", "record.py"):
            with self.subTest(other=other):
                self.assertFalse(wiring._declares_derived_check(
                    capture._HERE / other))

    def test_the_marker_is_read_from_the_AST_not_by_substring(self) -> None:
        """A mention in a comment must not opt a real consumer out."""
        import pathlib
        import tempfile
        from tools.omr.staged import wiring
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "pretend.py"
            p.write_text("# DERIVED_CHECK = True\n"
                         "x = 'DERIVED_CHECK = True'\n")
            self.assertFalse(wiring._declares_derived_check(p))
            p.write_text("DERIVED_CHECK = True\n")
            self.assertTrue(wiring._declares_derived_check(p))

    def test_wiring_still_reports_the_key_this_module_names(self) -> None:
        """The repair must not close the finding — only stop this module from
        closing it. Every `staff_lines_erased` entry must still be LIVE.

        ⚠️ 2 -> 3 ON 2026-09-18: `Q.VERTICAL_RUN` carries the same key for the
        same reason and it is unread there too. The number is the TREE's, not
        this line's -- what the test pins is that none of them is closed by a
        module MENTIONING the key, which is the hazard it was written for.
        """
        from tools.omr.staged import wiring
        rep = wiring.report()
        live = [p for p in rep["problems"] if "staff_lines_erased" in p]
        self.assertEqual(len(live), 3, rep["problems"])
        self.assertEqual(rep["unaccounted"], [])
        self.assertEqual(rep["stale_gaps"], [])


class TestTheGapInventory(unittest.TestCase):

    @classmethod
    def setUpClass(cls) -> None:
        cls.rep = capture.report()

    def test_check_is_clean_on_this_tree(self) -> None:
        self.assertEqual(self.rep["unaccounted"], [],
                         "a NEW finding must be added to KNOWN_GAPS with its "
                         "reason, or fixed")

    def test_no_entry_is_stale(self) -> None:
        """⚠️ A CLOSED GAP MUST LEAVE THE LIST, or it stops describing the
        pipeline and starts describing its history.
        """
        self.assertEqual(self.rep["stale_gaps"], [])

    def test_the_gap_list_is_not_a_suppression_list(self) -> None:
        # Every entry carries a reason with substance, not a placeholder.
        for key, reason in capture.KNOWN_GAPS.items():
            with self.subTest(key=key):
                self.assertGreater(len(reason), 60, f"{key} has no reason")

    def test_main_exits_zero_and_check_exits_zero(self) -> None:
        import io
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(capture.main([]), 0)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(capture.main(["--check"]), 0)
        self.assertIn("family", buf.getvalue())

    def test_unaccounted_and_stale_are_inverse(self) -> None:
        # The instrument's own control: a problem matching no key is
        # unaccounted, and a key matching no problem is stale.
        self.assertEqual(capture.unaccounted(["ZZZ nothing matches this"]),
                         ["ZZZ nothing matches this"])
        # ⚠️ RED ON SUCCESS: the sample key was `"POSITION time"`, which LEFT
        # `KNOWN_GAPS` on 2026-09-17 when the `time` family got a position
        # fact — a closed gap must LEAVE the list or the list stops describing
        # the pipeline and starts describing its history. Keyed on a LIVE
        # entry instead, and asserted derivedly so the next closure renames
        # nothing: EVERY key is stale when nothing is reported.
        self.assertEqual(sorted(capture.stale_gaps([])),
                         sorted(capture.KNOWN_GAPS))


if __name__ == "__main__":
    unittest.main()
