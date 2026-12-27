"""ROADMAP 2.378 stage 6c -- a bracket or brace holds its own ink, read right after the barlines and before the clefs (flag `OMR_BRACKET_OWN_INK`, default ON since 2026-12-06).

THE ORDER (fast, source only):
  * OFF is the default: no flag, no takeover, the settle's rank is the written list;
  * ON: the bracket claimant stands right after the barline in the rank, and `gather.gather()` calls `gather_bracket_claim` once, after the barline claim and before the slur
    trace and every header reader; `gather_page_claims`'s bracket branch is skipped only where the early step filed (never both, never neither).
THE CONTROLS (slow: the saved page `library/_shared-records/lane-2.378-slices-20261203/brahms/p8`, the master cell map; marks Sean has read as brackets / clefs):
  * a REAL bracket and brace of Brahms p8 name strokes, none of them a staff line, none of them a stroke of a real clef beside them (the clef rectangle the saved page holds);
  * the same check can FAIL: a bracket rectangle drawn wide over the clef (a planted fault) names a clef stroke.
Sean's Brahms too-narrow tile 12 (`glyph/22/1/3/0/18`, "part of a staff bracket") is the real-pixel case of the one-page replay in FINDINGS "Stage 6c"; Brahms p22 has no saved slice
in this set, so its control is in that section, not here.
"""
import os
import pathlib
import unittest

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[3]
STAGED = ROOT / "tools" / "omr" / "staged"
SLICES = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.378-slices-20261203")


class _Env:
    def __init__(self, **kv):
        self.kv, self.saved = kv, {}

    def __enter__(self):
        for k, v in self.kv.items():
            self.saved[k] = os.environ.get(k)
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        return self

    def __exit__(self, *a):
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


class TestOnIsTheDefault(unittest.TestCase):
    def test_flag_default_on_and_off_takes_nothing_over(self):
        from tools.omr.staged import bracket_ink as BI
        with _Env(OMR_BRACKET_OWN_INK=None):
            self.assertTrue(BI.enabled())
        with _Env(OMR_BRACKET_OWN_INK="0"):
            self.assertFalse(BI.enabled())
            self.assertFalse(BI.takes_over(object()))

    def test_the_settle_rank_is_the_written_list_off(self):
        from tools.omr.staged import claim_order as CO
        with _Env(OMR_BRACKET_OWN_INK="0", OMR_CLAIM_ORDER_FILE=None):
            r = CO.ranking()
            self.assertEqual(list(r.names), list(CO.NAMES))
            self.assertFalse(r.flagged)

    def test_explicit_off_words_disable(self):
        from tools.omr.staged import bracket_ink as BI
        for v in ("0", "false", "no", "off", ""):
            with _Env(OMR_BRACKET_OWN_INK=v):
                self.assertFalse(BI.enabled(), v)


class TestTheOrderOn(unittest.TestCase):
    def test_bracket_stands_right_after_the_barline_in_the_rank(self):
        from tools.omr.staged import claim_order as CO
        with _Env(OMR_BRACKET_OWN_INK="1", OMR_CLAIM_ORDER_FILE=None):
            r = CO.ranking()
            names = list(r.names)
            self.assertEqual(names[names.index("barline") + 1], "bracket")
            self.assertEqual(sorted(names), sorted(CO.NAMES))                 # nothing dropped or invented
            rest = [n for n in names if n != "bracket"]
            self.assertEqual(rest, [n for n in CO.NAMES if n != "bracket"])   # every other claimant keeps its place
            self.assertTrue(r.is_default)                                     # the settle's other readers still read it as the production order
            self.assertLess(r.rank["bracket"], r.rank["clef"])
            self.assertLess(r.rank["bracket"], r.rank["column"])
            self.assertLess(r.rank["bracket"], r.rank["word"])

    def test_the_driver_plan_has_the_bracket_step_right_after_the_barline_only_with_the_flag(self):
        """The replay runs the plan: with the flag ON the bracket is `gather_bracket_claim`, right after the barline claim and before the header; OFF the plan has no such step and the
        words' function files the bracket (a replay that ran both would file it twice: the first replay of this lane did)."""
        from tools.omr.staged import page_pass as PP
        with _Env(OMR_BRACKET_OWN_INK="1", OMR_CLAIM_ORDER_FILE=None):
            plan = PP.plan()
            self.assertEqual(plan[plan.index("gather_barline_claim") + 1], "gather_bracket_claim")
            self.assertLess(plan.index("gather_bracket_claim"), plan.index("gather_clef_pagewide"))
            self.assertIn("gather_page_claims", plan)                        # the words still stand where they did
            self.assertEqual(plan.count("gather_page_claims"), 1)
        with _Env(OMR_BRACKET_OWN_INK="0", OMR_CLAIM_ORDER_FILE=None):
            self.assertNotIn("gather_bracket_claim", PP.plan())

    def test_the_written_list_is_untouched(self):
        from tools.omr.staged import claim_order as CO
        names = list(CO.NAMES)
        self.assertGreater(names.index("bracket"), names.index("word"))          # the list still describes today's tree, flag OFF

    def test_gather_calls_the_bracket_once_after_the_barline_before_the_header(self):
        from tools.omr.staged import claim_order as CO
        want = {"gather_barline_claim", "gather_bracket_claim", "gather_system_arcs", "gather_clef_pagewide", "gather_claimed_register", "gather_page_claims"}
        seq = [n for n, _ln in CO.gather_call_sequence(want)]
        self.assertEqual(seq.count("gather_bracket_claim"), 1)
        self.assertLess(seq.index("gather_barline_claim"), seq.index("gather_bracket_claim"))
        for later in ("gather_system_arcs", "gather_clef_pagewide", "gather_claimed_register", "gather_page_claims"):
            self.assertLess(seq.index("gather_bracket_claim"), seq.index(later), later)

    def test_filed_early_is_per_log(self):
        from tools.omr.staged import bracket_ink as BI

        class P:
            pass
        p, a, b = P(), object(), object()
        self.assertFalse(BI.filed_early(p, a))
        setattr(p, BI.FILED_ATTR, a)
        self.assertTrue(BI.filed_early(p, a))
        self.assertFalse(BI.filed_early(p, b))          # a second arm's log never inherits a first arm's


class TestTheSettleReadsASystemCompanion(unittest.TestCase):
    """Behaviour, not source: a companion row filed on the SYSTEM (`scope` "system", `cell` None) that replaces its rectangle row gives the bracket the cell strokes linked to the page
    strokes it names, in a cell the rectangle's own cell index does not match; a companion of cell None WITHOUT the system scope is not read."""
    def _claims(self, scope):
        import types
        from tools.omr.staged import page_ledger as PL
        from tools.omr.staged.adjudicators import stroke_owner as A
        row = types.SimpleNamespace(id="obs:2", reader="cv_page_claims", detail=dict(
            source="header_ink", unit="page_ink", cell=None, scope=scope, owner="bracket", replaces="obs:1", page_strokes=[10]))
        cell = types.SimpleNamespace(cell=3)
        real_links, real_view = A._links, PL.is_view
        A._links = lambda ev, c: {7: (10, 1.0, 1.0, 0.0), 8: (11, 1.0, 1.0, 0.0)}
        PL.is_view = lambda ln: True
        try:
            return A._header_ink_claims(None, cell, [row])
        finally:
            A._links, PL.is_view = real_links, real_view

    def test_a_system_companion_is_read_in_every_cell(self):
        superseded, claims = self._claims("system")
        self.assertEqual(superseded, {"obs:1"})
        self.assertEqual([(c.family, tuple(c.strokes) if hasattr(c, "strokes") else None) for c in claims][0][0], "bracket")

    def test_a_cell_less_companion_without_the_system_scope_is_not_read(self):
        superseded, claims = self._claims(None)
        self.assertEqual((superseded, claims), (set(), []))


# ───────────────────────────── the real-page controls (slow: library, master cell map) ─────────────────────────────

def _page(plate, page):
    from tools.omr.staged import barline_columns as BCOL
    from tools.omr.staged import cell_map as CM
    from tools.omr.staged import claim_order_replay as CR
    from tools.omr.staged import gather as G
    from tools.omr.staged import lane_report as LR
    from tools.omr.staged import page_strokes as PST
    from tools.omr.staged import plate_map as PM
    # ROADMAP 2.689: lane_report's `litolff` plate is now the full-size scan; these saved slices were cut from the POCKET scan, so the
    # page they are replayed on is pinned to it (a slow test of a pocket-only fact, listed for the manager; never re-pointed silently)
    pdf = (LR.LIB / PM.LITOLFF_DIR.split("/", 1)[1] / PM.PDFS[PM.POCKET]) if plate == "litolff" else LR.LIB / LR.PLATES[plate]["pdf"]
    [(pws, cells)] = CM.load_prepared(pdf, [page])
    local = G._system_local(pws.staves)
    rec = LR.load_slices(SLICES / plate / ("p%d" % page))
    dets = CR.detections_from_rows(rec, cells, local)
    pm = PST.map_page(pws, cells, local, dets, BCOL.fit_columns(pws) or None)
    return pws, cells, local, dets, pm, rec


@pytest.mark.slow
class TestRealBracketBesideARealClef(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not (SLICES / "brahms" / "p8").is_dir():
            raise unittest.SkipTest("the re-saved Brahms p8 slice is not on this machine")
        cls.pws, cls.cells, cls.local, cls.dets, cls.pm, cls.rec = _page("brahms", 8)

    def _bracket_rects(self):
        from tools.omr.staged import claims as CL
        from tools.omr.staged import gather as G
        out = []
        for s in sorted({v[0] for v in self.local.values()}):
            for a in CL.left_edge_claims(G._left_edge_marks(self.pws, s), ()):
                if a["standing"] == "READ" and a["kind"] in ("bracket", "brace"):
                    out.append((s, a["area"]))
        return out

    def _clef_rects(self):
        """The clef rectangles the SAVED page holds (the page-wide clef read, READ), page px."""
        return [list(o["value"]) for o in self.rec["observations"]
                if o.get("quantity") == "claimed_area" and (o.get("detail") or {}).get("owner") == "clef" and (o.get("detail") or {}).get("standing") == "READ"
                and isinstance(o.get("value"), list) and len(o["value"]) == 4 and (o.get("detail") or {}).get("unit") == "area"]

    def test_real_brackets_name_strokes_and_never_a_staff_line_or_a_clef(self):
        from tools.omr.staged import bracket_ink as BI
        from tools.omr.staged import header_ink as HI
        rects = self._bracket_rects()
        self.assertTrue(rects, "no READ bracket or brace on Brahms p8")
        clefs = self._clef_rects()
        self.assertTrue(clefs, "no READ clef rectangle on the saved Brahms p8")
        clef_strokes = set()
        for c in clefs:
            clef_strokes |= set(HI.own_strokes(self.pm, c, "clef")["named"])
        held, named_all = {}, set()
        for _s, area in rects:
            got = BI.name_ink(self.pm, area, held)
            for i in got["named"]:
                held[i] = "bracket"
            named_all |= set(got["named"])
            for i in got["named"]:
                self.assertFalse(HI.is_line_remnant(self.pm.strokes[i]), "a staff line's remnant was named as bracket ink")
                self.assertNotEqual(getattr(self.pm.strokes[i], "kind", ""), "barline")
        self.assertTrue(named_all, "the real brackets named no stroke")
        self.assertFalse(named_all & clef_strokes, "a clef's stroke was named as bracket ink: %s" % sorted(named_all & clef_strokes))

    def test_the_check_can_fail_a_bracket_rectangle_drawn_over_the_clef_names_a_clef_stroke(self):
        from tools.omr.staged import bracket_ink as BI
        from tools.omr.staged import header_ink as HI
        clefs = self._clef_rects()
        clef_strokes = set()
        for c in clefs:
            clef_strokes |= set(HI.own_strokes(self.pm, c, "clef")["named"])
        s0, area = self._bracket_rects()[0]
        wide = [area[0], area[1], max(c[2] for c in clefs), area[3]]         # PLANTED: the rectangle stretched right over every clef of the page
        got = BI.name_ink(self.pm, wide, {})
        self.assertTrue(set(got["named"]) & clef_strokes, "the planted wide rectangle named no clef stroke: the control above could not fail")


@pytest.mark.slow
class TestTheClefTipTheFirstReplayTook(unittest.TestCase):
    """Litolff p2, system 1 (a real bass clef, `Fag.`): the bracket's rectangle runs 10 px over the clef's left edge, and the 2 x 12 px sliver that is the clef's left TIP (page stroke 154,
    box 363, 2566) lay in it. The first replay of the switch named it as bracket ink (`clef -> bracket: 1`). The rule: never ink right of the long line that joins the staves."""
    @classmethod
    def setUpClass(cls):
        if not (SLICES / "litolff" / "p2").is_dir():
            raise unittest.SkipTest("the re-saved Litolff p2 slice is not on this machine")
        cls.pws, cls.cells, cls.local, cls.dets, cls.pm, cls.rec = _page("litolff", 2)

    def _rect(self):
        from tools.omr.staged import claims as CL
        from tools.omr.staged import gather as G
        for s in sorted({v[0] for v in self.local.values()}):
            for a in CL.left_edge_claims(G._left_edge_marks(self.pws, s), ()):
                x0, y0, x1, y1 = a["area"]
                if a["standing"] == "READ" and x0 < 363 < x1 and y0 < 2566 < y1:
                    return a["area"]
        self.fail("the bracket rectangle over the Fag. clef was not found")

    def test_the_tip_is_a_clef_stroke_in_both_rectangles_and_is_not_named(self):
        from tools.omr.staged import bracket_ink as BI
        from tools.omr.staged import header_ink as HI
        tip = next(i for i, s in enumerate(self.pm.strokes) if [round(float(v)) for v in s.box] == [363, 2566, 2, 12])
        area = self._rect()
        self.assertGreaterEqual(HI.ink_shares(self.pm, area).get(tip, 0.0), 0.5)         # the rectangle DOES hold it by the half-share rule
        got = BI.name_ink(self.pm, area, {})
        self.assertNotIn(tip, got["named"])
        self.assertIn(tip, got["right_of_line"])
        self.assertTrue(got["named"], "the real bracket line named nothing")

    def test_the_check_can_fail_without_the_line_cut_the_tip_is_named(self):
        from tools.omr.staged import bracket_ink as BI
        tip = next(i for i, s in enumerate(self.pm.strokes) if [round(float(v)) for v in s.box] == [363, 2566, 2, 12])
        real = BI.line_right_edge
        BI.line_right_edge = lambda *a, **k: None                          # PLANTED: the cut taken away
        try:
            got = BI.name_ink(self.pm, self._rect(), {})
        finally:
            BI.line_right_edge = real
        self.assertIn(tip, got["named"], "without the cut the tip was not named: the control above could not fail")


P22 = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-2.369-r3-slices/brahms/p22")
TILE12 = [662.413, 4925.563, 680.566, 4939.334]          # `glyph/22/1/3/0/18`, page px: Sean 2026-11-29 "part of a staff bracket" (out/print/ledger-sheets/answers_too_narrow_brahms.json, tile 12)


@pytest.mark.slow
class TestSeansTile12TheLongLeftLine(unittest.TestCase):
    """Brahms p22, Sean's too-narrow tile 12: a box on the thin line at the left of the system, one page stroke 3,032 px tall. A half-share rule cannot name it (every group's bracket
    rectangle holds less than half of it): nobody did, and the header column held it. The line is the bracket's own."""
    @classmethod
    def setUpClass(cls):
        if not P22.is_dir():
            raise unittest.SkipTest("the Brahms p22 slice (cut from the 20261202-night record) is not on this machine")
        from tools.omr.staged import barline_columns as BCOL
        from tools.omr.staged import cell_map as CM
        from tools.omr.staged import claim_order_replay as CR
        from tools.omr.staged import gather as G
        from tools.omr.staged import lane_report as LR
        from tools.omr.staged import page_strokes as PST
        pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
        [(cls.pws, cells)] = CM.load_prepared(pdf, [22])
        cls.local = G._system_local(cls.pws.staves)
        rec = LR.load_slices(P22)
        dets = CR.detections_from_rows(rec, cells, cls.local)
        cls.pm = PST.map_page(cls.pws, cells, cls.local, dets, BCOL.fit_columns(cls.pws) or None)

    def _marks(self):
        from tools.omr.staged import bracket_ink as BI
        from tools.omr.staged import claims as CL
        from tools.omr.staged import gather as G
        return [a for s in sorted({v[0] for v in self.local.values()}) for a in CL.left_edge_claims(G._left_edge_marks(self.pws, s), ())
                if a["standing"] == "READ" and a["kind"] in BI.NAMED_KINDS]

    def test_the_box_stands_on_a_stroke_the_bracket_names(self):
        from tools.omr.staged import bracket_ink as BI
        from tools.omr.staged import header_ink as HI
        under = HI.ink_shares(self.pm, TILE12)
        self.assertTrue(under, "no page stroke under tile 12's box")
        held, named = {}, set()
        for a in self._marks():
            got = BI.name_ink(self.pm, a["area"], held)
            for i in got["named"]:
                held[i] = "bracket"
            named |= set(got["named"])
        self.assertTrue(set(under) <= named, "tile 12's box stands on page strokes %s no bracket names (named: %d strokes)" % (sorted(set(under) - named), len(named)))

    def test_the_check_can_fail_the_half_share_rule_alone_names_nothing_under_the_box(self):
        from tools.omr.staged import bracket_ink as BI
        from tools.omr.staged import header_ink as HI
        under = HI.ink_shares(self.pm, TILE12)
        real = BI.through_lines
        BI.through_lines = lambda *a, **k: []                         # PLANTED: the long-line rule taken away
        try:
            named = set()
            held = {}
            for a in self._marks():
                got = BI.name_ink(self.pm, a["area"], held)
                for i in got["named"]:
                    held[i] = "bracket"
                named |= set(got["named"])
        finally:
            BI.through_lines = real
        self.assertFalse(set(under) <= named, "without the long-line rule the box was still on named ink: the control above could not fail")


if __name__ == "__main__":
    unittest.main()
