"""ROADMAP 2.709 (STAGED, EXPORT): a curve the page reader traced, which the binder wrote as no slur (or only as a red arc of open kind), is
written as a slur from the note at its left tip's beat to the note at its right tip's beat (`OMR_TRACED_SLUR_WRITTEN_AT_ITS_BEATS`, built OFF).

Every case is a REAL traced line of Probe DX's pages (Litolff full size `imslp984072` pp. 1-3, Brahms `imslp317803` pp. 1, 4): the line's own
points and tips (`Q.PAGE_ARC`, the saved 2.708 slices), its binding run (`Q.PAGE_ARC_BINDING`, the probe's re-decided record), the written heads
of its staff as the exported file wrote them (part, bar, onset, pitch), each head's claimed page strokes and the page strokes inside its box
(`fixtures/traced_slur_at_beats_2_709.json`): never a drawing of the case. What Sean's bar truth says of each is quoted beside it (Probe DX,
benchmarks/loss-ledger-2601-2026-12/FINDINGS.md). Each never is run where it fails first (`test_each_never_can_fail`)."""
import collections
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import arc_seen_not_joined as S
from tools.omr.staged import traced_slur_at_beats as T

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "traced_slur_at_beats_2_709.json").read_text())


def _beats(c):
    """The staff's beats as the export builds them: each written head measured by its own ink (`own_ink_extents`), its box only where to look."""
    strokes = {int(k): v for k, v in c["strokes"].items()}
    heads = []
    for h in c["heads"]:
        x, y, w, hh = h["bbox_page"]
        heads.append(dict(id=h["glyph"], box=(x, y, x + w, y + hh), strokes=c["head_strokes"].get(h["glyph"], ())))
    own = T.own_ink_extents(heads, strokes)
    hs = []
    for h in c["heads"]:
        x, _y, w, _h = h["bbox_page"]
        hs.append(dict(glyph=h["glyph"], ev=tuple(h["ev"]), cx=x + w / 2.0, w=w, box=(x, x + w), ink=own.get(h["glyph"]), pitch=h["pitch"],
                       part=h["part"]))
    return T.beats_of(hs)


def _decide(name, run=None):
    c = FIX[name]
    index = dict(lines={"fx": c["line"]}, heads={}, strokes={c["page"]: {int(k): v for k, v in c["strokes"].items()}})
    r = dict(c["run"], **(run or {}))
    return T.decide(r, S.line_ink(index, r), _beats(c), sagitta_spaces=c["line"].get("sagitta_spaces"), on_written_ink=False)


def _ev(name, glyph):
    return next(tuple(h["ev"]) for h in FIX[name]["heads"] if h["glyph"] == glyph)


class TheRule(unittest.TestCase):
    """The curve is written at its two tips' beats."""

    def test_viola_67_is_written_from_its_left_tip_to_its_right_tip(self):
        # Litolff p2 Viola bar 67 b0 -> bar 68 b0 (his bar truth: a slur there). The binder abstained (step_conflict); the tips' beats name both notes
        d = _decide("writes_lit_p2_viola_67")
        self.assertTrue(d["decided"], d)
        self.assertEqual((_ev("writes_lit_p2_viola_67", d["starts"][0]), _ev("writes_lit_p2_viola_67", d["stops"][0])),
                         (("P10", 66, 0.0), ("P10", 67, 0.0)))

    def test_a_short_slur_over_two_eighths_is_measured_to_each_heads_own_ink(self):
        # Litolff p3 Violin bar 99 b0 -> b0.5 (his: a slur). The F4 after it shares a merged stroke 7 spaces wide with its neighbours; measured by
        # that stroke's extent the right tip had two beats equally near and the rule refused. Each head's OWN ink (page_stems.head_ink) names one beat
        d = _decide("writes_lit_p3_violin_99_short")
        self.assertTrue(d["decided"], d)
        self.assertEqual((_ev("writes_lit_p3_violin_99_short", d["starts"][0]), _ev("writes_lit_p3_violin_99_short", d["stops"][0])),
                         (("P9", 98, 0.0), ("P9", 98, 0.5)))

    def test_a_head_is_measured_by_its_own_ink_not_a_stroke_that_crosses_it(self):
        c = FIX["writes_lit_p3_violin_99_short"]
        b = {beat["heads"][0]["glyph"]: beat for beat in _beats(c)}
        for g in ("glyph/3/1/8/1/1", "glyph/3/1/8/1/4", "glyph/3/1/8/1/6"):
            box = next(h["bbox_page"] for h in c["heads"] if h["glyph"] == g)
            self.assertLessEqual(b[g]["x1"] - b[g]["x0"], box[2] + 4, g)      # within its own place, never the merged stroke's 7 spaces

    def test_the_switch_is_off_unless_set(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(T.ENV, None)
            self.assertFalse(T.enabled())
            for v in ("1", "true", "yes", "on"):
                os.environ[T.ENV] = v
                self.assertTrue(T.enabled())
            os.environ[T.ENV] = "0"
            self.assertFalse(T.enabled())
            os.environ.pop(T.ENV, None)


class TheNevers(unittest.TestCase):

    def test_never_a_tie(self):
        # Brahms p1 Violin bar 16 b2.5 -> bar 17 b0: two neighbouring notes of one pitch -- a tie's place, left alone
        d = _decide("tie_bra_p1_violin_16_17")
        self.assertFalse(d["decided"])
        self.assertEqual(d["why"], T.TWO_NEIGHBOURING_NOTES_OF_ONE_PITCH)

    def test_never_a_straight_stroke(self):
        # Litolff p3 Violin bar 103: ledger lines joined into one stroke through the heads (bend 0.12 spaces); Brahms p1 Violin bar 16: a
        # diminuendo's arms (0.19, 0.24). His truth has no slur on any: Probe DX wrote two of them. No reader claims those strokes; they do not bend
        for name in ("straight_lit_p3_violin_103_ledgers", "straight_bra_p1_violin_16_hairpin", "straight_bra_p1_violin_16_hairpin_b"):
            d = _decide(name)
            self.assertFalse(d["decided"], name)
            self.assertEqual(d["why"], T.NOT_BENT, name)

    def test_never_a_piece_of_a_longer_curve(self):
        # Brahms p1 Oboe bar 8: the right end continues in another traced curve; written at this piece's beats it ends a slur early (Probe DX's
        # invention). The cost on the other side: Brahms p4 Clarinet bar 71 (his: a slur, b2.5 -> bar 72 b1.5) is a piece too, and is left
        for name in ("piece_bra_p1_oboe_8", "writes_bra_p4_clarinet_71"):
            d = _decide(name)
            self.assertEqual(d["why"], T.A_PIECE_OF_A_LONGER_CURVE, name)

    def test_never_move_a_slur_the_binder_wrote(self):
        d = _decide("written_bra_p1_slur")
        self.assertEqual(d["why"], T.WRITTEN_BY_THE_BINDER)

    def test_never_a_second_slur_on_two_beats_that_have_one(self):
        # the binder's own slur on Brahms p1 (forced eligible): the rule finds the same two beats, where the file already holds that slur
        name = "written_bra_p1_slur"
        d = _decide(name, run=dict(status="abstained", why="end_unbound", kind=None))
        self.assertTrue(d["decided"], d)
        file_pairs = {(a, b) for a, b, colour in FIX[name]["file_slurs"] if colour is None}
        self.assertEqual(T.refused_at_write(set(d["start_beat"]), set(d["stop_beat"]), file_pairs, set(), False), T.ALREADY_ON_THESE_BEATS)

    def test_never_the_curve_twice_where_the_old_path_wrote_it_from_its_box(self):
        # Litolff p2 Violin I bar 81: the run abstained, but its box still witnesses the arc the old box path wrote (81 b0 -> 82 b0, plain).
        # Writing the beats' slur (81 b0 -> 82 b1, his) beside it made the old one an extra slur -- Probe DX's other invention. Left as it is
        name = "boxarc_lit_p2_violin1_81"
        d = _decide(name)
        self.assertTrue(d["decided"], d)
        box_pairs = {(a, b) for a, b, colour in FIX[name]["file_slurs"] if colour is None}
        self.assertIn(("glyph/2/1/4/16/2", "glyph/2/1/4/17/1"), box_pairs)
        self.assertEqual(T.refused_at_write(set(d["start_beat"]), set(d["stop_beat"]), set(), box_pairs, True), T.ITS_BOX_ARC_IS_WRITTEN)

    def test_the_export_never_writes_the_curve_beside_the_slur_the_binder_wrote_from_its_box(self):
        # Round 2, the real export path (`export._page_bound_slur_spans`). Litolff p2 Violin I bar 81: the old slur (81 b0 -> 82 b0) is written by
        # the BINDER from the run's own witness box `glyph/2/1/3/16/3` (a bound arc box: its ARC_KIND page binding, start 16/2, stop 17/1), not by
        # the box merge -- round 1 checked only the box merge's spans, and the page read wrote the curve twice (his: one slur, 81 b0 -> 82 b1)
        from tools.omr.staged import export as E
        name = "boxarc_lit_p2_violin1_81"
        c = FIX[name]
        d = dict(_decide(name), kept_witness=True)          # its witness boxes were not replaced by a settled run: the box kept its arc
        self.assertTrue(d["decided"], d)
        self.assertIn("glyph/2/1/3/16/3", c["run"]["witnesses"])

        def spans(bound):
            bars = {}
            for h in c["heads"]:
                bars.setdefault(h["ev"][1], []).append(dict(glyph=h["glyph"], category="notehead", bbox_page=list(h["bbox_page"])))
            measures = [dict(detections=bars[k]) for k in sorted(bars)]
            dropped, counters = collections.Counter(), collections.Counter()
            beat = {"page_arc/" + str(c["run"]["row"]): dict(start=d["starts"][0], stop=d["stops"][0], pieces=1, part=0, beat=d, was=None)}
            out = E._page_bound_slur_spans(measures, dict(bound), {}, set(), set(), counters, beat=beat, part_i=0, dropped=dropped)
            return [(s[2]["glyph"], s[3]["glyph"]) for s in out], dropped

        box = {"glyph/2/1/3/16/3": dict(start="glyph/2/1/4/16/2", stop="glyph/2/1/4/17/1", pieces=2)}
        got, dropped = spans(box)
        self.assertEqual(got, [("glyph/2/1/4/16/2", "glyph/2/1/4/17/1")])          # the old slur alone: the curve once
        self.assertEqual(dropped[T.COUNT_PREFIX + T.ITS_BOX_ARC_IS_WRITTEN], 1)
        # it can fail: with no slur from its box in the file, the curve IS written at its beats (81 b0 -> 82 b1)
        got, _ = spans({})
        self.assertEqual(got, [("glyph/2/1/4/16/2", "glyph/2/1/4/17/2")])

    def test_a_tip_with_no_note_within_reach_is_refused(self):
        # Litolff p1 Horn bar 48: the right tip lands 6 spaces from any written note's ink
        d = _decide("reach_lit_p1")
        self.assertEqual(d["why"], T.NOTHING_WITHIN_REACH)

    def test_a_tip_between_two_beats_is_refused(self):
        # Litolff p3 Violin bar 101-102: a tip as near one beat's ink as the next's
        d = _decide("near_lit_p3")
        self.assertEqual(d["why"], T.TWO_BEATS_EQUALLY_NEAR)

    def test_each_never_can_fail(self):
        """Each never taken away: the case comes out decided (or refused for another reason)."""
        with mock.patch.object(T, "_pitches", lambda beat: set()):
            self.assertNotEqual(_decide("tie_bra_p1_violin_16_17")["why"], T.TWO_NEIGHBOURING_NOTES_OF_ONE_PITCH)
        with mock.patch.object(T, "BEND_MIN_SPACES", 0.0):
            for name in ("straight_lit_p3_violin_103_ledgers", "straight_bra_p1_violin_16_hairpin", "straight_bra_p1_violin_16_hairpin_b"):
                self.assertNotEqual(_decide(name)["why"], T.NOT_BENT, name)
            self.assertTrue(_decide("straight_bra_p1_violin_16_hairpin")["decided"])        # the invention, without the never
        right = dict(FIX["piece_bra_p1_oboe_8"]["run"]["right"], unbound="two_columns_at_end")
        self.assertNotEqual(_decide("piece_bra_p1_oboe_8", run=dict(right=right, unbound={}))["why"], T.A_PIECE_OF_A_LONGER_CURVE)
        name = "boxarc_lit_p2_violin1_81"
        d = _decide(name)
        box_pairs = {(a, b) for a, b, colour in FIX[name]["file_slurs"] if colour is None}
        self.assertIsNone(T.refused_at_write(set(d["start_beat"]), set(d["stop_beat"]), set(), box_pairs, False))
        with mock.patch.object(T, "REACH_SPACES", 1e9):
            self.assertNotEqual(_decide("reach_lit_p1")["why"], T.NOTHING_WITHIN_REACH)
        with mock.patch.object(T, "BEAT_MARGIN_SPACES", 0.0):
            self.assertNotEqual(_decide("near_lit_p3")["why"], T.TWO_BEATS_EQUALLY_NEAR)


if __name__ == "__main__":
    unittest.main()
