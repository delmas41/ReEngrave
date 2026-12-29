"""ROADMAP 2.698 -- a hairpin read as two strokes meeting at a point, from its own ink (switch `OMR_HAIRPIN_READ_BY_TWO_STROKES`, ON since landing run 16;
it replaces the one-piece reader).

Fixtures are REAL page ink (CLAUDE.md [2.7]): the pipeline's own binary of Breitkopf Brahms 1 p1 (the 12-26 night gather's page, as the
claim_readout ink account rebuilds it), raw and with the detector's point boxes blanked as `gather_wedge_boxes` blanks them, cut to one
staff and its band around a mark his bar truth names (`data/hand-truth/bars/imslp317803/1.json`). Made by the lane's
`make_fixtures.py` (scratch hp2698/); `data_hairpin_strokes_2698.npz`.

The control that must fail: today's piece-of-ink reader (`hairpin_detection.detect_hairpins`, the flags gather passes) reads NONE of the
four hairpins his truth has that the night lost; the strokes reader reads all four with his kind. The never-cases: a slur over a
diminuendo is not a crescendo; a slur alone is not a hairpin.

ROUND 2 (`data_hairpin_strokes_2698_r2.npz`, cut by the round's `make_fixtures_r2.py`, scratch hp2698r2/): hairpins today's reader reads
right that the round-1 strokes reader alone missed, each with the round-2 rule that reads it -- and its CONTROL: with that one rule taken
away the case is lost again (or a wrong read comes back), on the same pixels. Novello p4/p5 (the third publisher; no truth, looked at): a
long rising line touching a diminuendo is not a crescendo; a metronome mark is not a hairpin; a crescendo across a barline is read.
"""
import json
import os
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.omr import hairpin_detection as HD
from tools.omr.staged import hairpin_strokes as HS

DATA = pathlib.Path(__file__).with_name("data_hairpin_strokes_2698.npz")
DATA_R2 = pathlib.Path(__file__).with_name("data_hairpin_strokes_2698_r2.npz")


def _load(path=DATA):
    z = np.load(path)
    meta = {m["name"]: m for m in json.loads(str(z["meta"]))}
    out = {}
    for name, m in meta.items():
        n = int(np.prod(m["shape"]))
        raw = np.unpackbits(z[name])[:n].reshape(m["shape"]).astype(np.uint8) * 255
        bl = np.unpackbits(z[name + "__blanked"])[:n].reshape(m["shape"]).astype(np.uint8) * 255
        st = dict(m["staff"])
        staves = [st]
        if m["next_top"] is not None:
            # the staff below only BOUNDS this staff's band (`_band_bounds`); its own rows are blank paper, padded so no band is empty
            staves.append({"top": m["next_top"], "bottom": m["next_top"] + 4 * st["spacing"], "spacing": st["spacing"], "index": 1})
            rows = int(m["next_top"] + 10 * st["spacing"]) - raw.shape[0]
            if rows > 0:
                raw = np.pad(raw, ((0, rows), (0, 0)))
                bl = np.pad(bl, ((0, rows), (0, 0)))
        out[name] = (raw, bl, staves, m)
    return out


CASES = _load()
CASES.update(_load(DATA_R2))
CASES.update(_load(pathlib.Path(__file__).with_name("data_hairpin_strokes_2698_r5.npz")))


def strokes(name):
    raw, bl, staves, _m = CASES[name]
    return [h for h in HS.read_page(raw, bl, staves) if h.staff_index == 0]


def kinds(name):
    return [h.kind for h in sorted(strokes(name), key=lambda h: h.x)]


def today(name):
    raw, bl, staves, _m = CASES[name]
    found = HD.detect_hairpins(raw, staves, bl, reach=True, no_beams=True, refused=[], two_arms=True, one_stroke=[], straight_arms=True,
                               reach_iso_without_points=True)
    return [h for h in found if h.staff_index == 0 and h.width / float(staves[0]["spacing"]) >= 1.6]


class TestTheLostFourAreReadByTheirStrokes(unittest.TestCase):
    LOST = {"violin1_bar16_two_dims": ["diminuendo", "diminuendo"], "violin1_bar12_cresc": ["crescendo"],
            "viola_bar15_dim": ["diminuendo"], "flute_bar8_cresc": ["crescendo"]}

    def test_control_today_reader_reads_none_of_them(self):
        for name, kinds in self.LOST.items():
            got = [h.kind for h in today(name)]
            for k in kinds:
                self.assertLess(got.count(k), kinds.count(k), (name, got))

    # everything his truth prints in each window (the bar 12 window also holds the diminuendo the crescendo's mouth meets, which today's
    # reader does read -- the crescendo touching it is the one lost)
    # bar 16 also prints a short crescendo between the two diminuendos (his truth @1, read right by today's reader too)
    PRINTED = dict(LOST, violin1_bar12_cresc=["crescendo", "diminuendo"], violin1_bar16_two_dims=["diminuendo", "crescendo", "diminuendo"])

    def test_the_strokes_reader_reads_each_with_his_kind(self):
        for name, kinds in self.PRINTED.items():
            got = sorted(h.kind for h in strokes(name))
            self.assertEqual(got, sorted(kinds), name)

    def test_the_flute_crescendo_starts_where_its_point_is_printed(self):
        # Flute bar 8: the point is printed at page x 1004 (the study's crop; today's box for it was never drawn) -- read from the ink, not a
        # box edge, within half a space
        _raw, _bl, staves, m = CASES["flute_bar8_cresc"]
        (h,) = strokes("flute_bar8_cresc")
        self.assertLessEqual(abs(m["page_xy"][0] + h.x - 1004), 0.5 * staves[0]["spacing"])

    def test_ends_come_from_the_ink_point_and_mouth(self):
        # Violin I bar 16: diminuendo, crescendo, diminuendo one after the other, touching -- three reads in that order that do not
        # overlap, each at least the accent floor long (each ends where its own ink ends, not where the next mark's begins)
        hs = sorted(strokes("violin1_bar16_two_dims"), key=lambda h: h.x)
        self.assertEqual([h.kind for h in hs], ["diminuendo", "crescendo", "diminuendo"])
        for a, b in zip(hs, hs[1:]):
            self.assertLessEqual(a.x + a.width, b.x + 1)
        for h in hs:
            self.assertGreaterEqual(h.length_spaces, HS.WHOLE_MIN_SP)


class TestNever(unittest.TestCase):
    def test_a_slur_over_a_diminuendo_is_not_a_crescendo(self):
        self.assertNotIn("crescendo", [h.kind for h in strokes("slur_over_dim_bar16")])

    def test_a_slur_alone_is_not_a_hairpin(self):
        # round 2: cut wider than round 1's 3150-3340 window, whose right edge cut the slur into a straight stroke ending at the window's
        # edge -- an end the page does not have (on the whole page the strokes reader reads nothing here, Brahms p1 dry run)
        self.assertEqual(strokes("slur_under_arco_wide"), [])


class TestRound2EachRuleReadsItsCase(unittest.TestCase):
    """Each hairpin his truth has that today's reader reads right and the round-1 strokes reader alone missed; with the rule that reads it
    taken away, the case fails again (the control)."""
    CASES = [
        # (fixture, what is printed in x order, the rule, its OFF value, what the reader gives without it). Round 5 replaced round 2's rules for
        # the point and the joined arms with one (`seen_whole`); the cases stand, and where no ONE rule carries a case its control is None
        ("bassoon_bar8_long_cresc", ["crescendo"], None, None, None),
        ("horn_bar8_cresc", ["crescendo"], None, None, None),
        ("cello_bar12_cresc", ["crescendo"], None, None, None),
        ("flute_bar11_cresc_dim", ["crescendo", "diminuendo"], "SHARED_END_MAX_SHARE", 0.0, []),
        ("bassoon_bar11_three", ["crescendo", "diminuendo", "crescendo"], "CORNER_BOTH_ARMS", False, ["crescendo"]),
        ("cello_bar17_cresc", ["crescendo"], None, None, None),
        ("bassoon_bar15_cresc", ["crescendo"], "TRIM_END_HOOKS", False, []),
        ("violin_bar11_cresc", ["crescendo"], None, None, None),
        ("novello_p4_long_line", ["diminuendo"], "SEEN_WINS", False, ["crescendo"]),
        ("novello_p5_across_barline", ["crescendo"], None, None, None),
    ]

    def test_each_case_is_read_with_its_kinds(self):
        for name, want, _k, _v, _without in self.CASES:
            self.assertEqual(kinds(name), want, name)

    def test_control_each_case_fails_without_its_rule(self):
        for name, _want, knob, off, without in self.CASES:
            if knob is None:
                continue
            with mock.patch.object(HS, knob, off):
                self.assertEqual(kinds(name), without, (name, knob))

    def test_the_long_crescendo_starts_at_its_printed_point(self):
        # Bassoon bar 8: today's box starts at page x 994 (its point, read right); the strokes read's point is the ink's end, within a space
        _raw, _bl, staves, m = CASES["bassoon_bar8_long_cresc"]
        (h,) = strokes("bassoon_bar8_long_cresc")
        self.assertLessEqual(abs(m["page_xy"][0] + h.x - 994), staves[0]["spacing"])

    def test_an_arm_ends_where_its_ink_ends_not_at_the_barline_edge(self):
        # Brahms p1 Viola bar 15: the arms stop at page x 1472-1473 (today's box ends 1473, bound right); the barline starts at 1478 with a
        # ragged pixel on the upper arm's line. Without VERTICAL_EDGE_PX the arm is chained to that pixel, ends 1478, and the front-end arm
        # wrote the hairpin unbound (tip_unbound, his "right" crescendo gone)
        def ends():
            m = CASES["viola_bar15_cresc_at_barline"][3]
            return [(h.kind, m["page_xy"][0] + h.x + h.width - 1) for h in strokes("viola_bar15_cresc_at_barline")]
        ((k, x1),) = ends()
        self.assertEqual(k, "crescendo")
        self.assertLessEqual(x1, 1473)
        with mock.patch.object(HS, "VERTICAL_EDGE_PX", 0):        # control
            ((_k, x1_off),) = ends()
        self.assertGreaterEqual(x1_off, 1477)

    def test_a_metronome_mark_is_not_a_hairpin_because_its_lines_are_not_seen_to_the_point(self):
        self.assertEqual(kinds("novello_p4_metronome"), [])
        with mock.patch.object(HS, "WHOLE_SHARE", 0.0):     # control: a notehead and a stem gap taken for the arms' ink
            self.assertEqual(kinds("novello_p4_metronome"), ["crescendo"])


class TestRound5EachCause(unittest.TestCase):
    """The hairpins the pre-landing check found lost, invented or turned round, each from its own page ink. `ROUND4` is what the code before
    this round gave on the same pixels (19da0654b), so every case is one that failed."""
    CASES = [
        # (fixture, what is printed, what round 4 gave, the rule that carries it alone or None, its OFF value, what comes without it)
        ("bassoon_bar82_cresc", ["crescendo"], [], "WHOLE_SHARE", 0.95, []),            # his truth; the arms run together near the point
        ("clarinet_bar82_cresc", ["crescendo"], ["diminuendo"], None, None, None),      # his truth
        ("oboe_bar90_facing_slurs", [], ["diminuendo"], None, None, None),              # his truth: no hairpin
        ("horns_bar62_dim", ["diminuendo"], [], "GIVE_BACK", False, []),                # Sean: "the hairpin is a decrescendo"
        ("oboe_bar359_dim", ["diminuendo"], [], "SEE_THROUGH_ERASED", False, []),       # his truth
        ("p2_facing_slurs", [], ["crescendo"], "BOW_SHARE_OF_PEN", 99, ["crescendo"]),  # the rest: our look, not Sean's
        ("litolff_p14_crossing_slurs", [], ["diminuendo", "crescendo"], "CURVES_ON", False, ["diminuendo"]),
        ("p26_tilted_cresc", ["crescendo"], [], "AXIS_MAX_DEG", 6, []),
        ("p6_tilted_dim", ["diminuendo"], [], None, None, None),
        ("p21_cresc_under_a_slur", ["crescendo"], ["diminuendo"], None, None, None),
        ("p1_staff11_bar11", ["diminuendo", "crescendo", "diminuendo"], ["diminuendo", "crescendo", "diminuendo"], None, None, None),
        ("litolff_p3_staff_line", [], [], "ARM_PAST_POINT_SHARE", 99, ["crescendo"]),   # opened by GIVE_BACK, closed by its own rule
        ("half_note_and_ledger", [], [], None, None, None),
    ]

    def test_each_case_is_read_as_printed(self):
        for name, want, *_ in self.CASES:
            self.assertEqual(kinds(name), want, name)

    def test_control_each_case_fails_without_its_rule(self):
        for name, _want, _r4, knob, off, without in self.CASES:
            if knob is None:
                continue
            with mock.patch.object(HS, knob, off):
                self.assertEqual(kinds(name), without, (name, knob))

    def test_horns_62_ends_are_its_own_ink_not_the_letters_boxes(self):
        m = CASES["horns_bar62_dim"][3]
        (h,) = strokes("horns_bar62_dim")
        self.assertLessEqual(abs(m["page_xy"][0] + h.x - 4490), 3)
        self.assertGreaterEqual(h.length_spaces, HS.WHOLE_MIN_SP)

    def _short(self, name):
        raw, bl, staves, _m = CASES[name]
        out = []
        HS.read_page(raw, bl, staves, short=out)
        return [h for h in out if h.staff_index == 0]

    def test_an_unboxed_accent_is_never_read_and_never_dropped(self):
        # Brahms p5: two spaces long, its point on a slur; measured by the walked ink it would be over the floor
        self.assertEqual(kinds("p5_accent_unboxed"), [])
        (h,) = self._short("p5_accent_unboxed")
        self.assertLess(h.length_spaces, 2.2)
        self.assertGreater(h.width / float(CASES["p5_accent_unboxed"][2][0]["spacing"]), HS.WHOLE_MIN_SP)

    def test_a_half_notes_rim_is_not_handed_on_as_a_wedge(self):
        self.assertEqual(self._short("half_note_and_ledger"), [])
        with mock.patch.object(HS, "SHORT_TAKEN_MAX_SHARE", 9):        # control
            self.assertEqual(len(self._short("half_note_and_ledger")), 1)


class TestTheRetiredPassesCasesStillHold(unittest.TestCase):
    """The one-piece reader's passes are retired when the switch is ON; the real-pixel cases that taught them (2.366's capture,
    `data/hairpin_two_arms_2_366.npz`) are replayed on the strokes reader."""

    def _read(self, name):
        from tools.omr.tests import test_beam_held_2_366 as T
        ink, blanked, m = T._reader()[name]
        x0 = m["crop"][0]
        return sorted((h.staff_index, h.kind, h.x + x0, h.x + h.width + x0) for h in HS.read_page(ink, blanked, m["staves"]))

    def test_seans_beam_on_the_staff_line_is_not_a_hairpin(self):
        # Litolff p13 sys1 staff10 bars 1-2, his tiles 19/24 "a beam": the one-piece reader without OMR_HAIRPIN_TWO_ARMS filed a diminuendo
        self.assertEqual(self._read("litolff_p13"), [])

    def test_the_p19_hairpins_he_judged_are_read_at_the_same_places(self):
        from tools.omr.tests import test_beam_held_2_366 as T
        for name in ("brahms_p19_staves_11_12", "brahms_p19_staves_2_3"):
            old = sorted((st, k, x0, x1) for st, k, x0, _y0, x1, _y1 in T._read(name, True)[0])
            new = self._read(name)
            # the one place the old reader reads and this one does not: Brahms p19 staff 3 at x 5337, a short wedge glued to a slur whose
            # own arms are under three spaces (the ACCENT floor, Sean 2026-12-26; 2.589's FINDINGS call it "an accent glued to a slur")
            old = [o for o in old if not (o[0] == 3 and abs(o[2] - 5337) < 30)]
            # and the one place this reader reads and the old one does not: staff 3 at x 4625, a diminuendo whose point a barline and a
            # stem cross (the lane's look at the pixels; the same hairpin is read on staff 2 and on staves 11 and 12 at that x)
            new = [n for n in new if not (n[0] == 3 and abs(n[2] - 4625) < 30)]
            self.assertEqual(len(new), len(old), name)
            for (s0, k0, a0, b0), (s1, k1, a1, b1) in zip(sorted(old, key=lambda t: (t[0], t[2])), sorted(new, key=lambda t: (t[0], t[2]))):
                self.assertEqual((s0, k0), (s1, k1), name)
                self.assertLessEqual(abs(a0 - a1), 10, name)
                self.assertLessEqual(abs(b0 - b1), 10, name)


class TestStemAtBothEndsIsRefusedAndFiled(unittest.TestCase):
    def test_refused_reads_are_handed_back_not_dropped(self):
        raw, bl, staves, _m = CASES["bassoon_bar8_long_cresc"]
        with mock.patch.object(HS.HD if hasattr(HS, "HD") else __import__("tools.omr.hairpin_detection", fromlist=["x"]), "stem_joins",
                               lambda *a, **k: (9.0, 9.0)):
            refused = []
            got = HS.read_page(raw, bl, staves, refused=refused)
        self.assertEqual(got, [])
        self.assertTrue(refused and all(len(r) == 3 and isinstance(r[0], HS.StrokeHairpin) for r in refused))


class TestSwitch(unittest.TestCase):
    def test_on_unless_denied_and_on_means_replace(self):
        for v, want in (("", "replace"), ("0", ""), ("off", ""), ("false", ""), ("no", ""), ("1", "replace"), ("on", "replace"),
                        ("true", "replace"), ("yes", "replace"), ("replace", "replace")):
            with mock.patch.dict(os.environ, {HS.ENV: v}):
                self.assertEqual(HS.mode(), want, v)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(HS.ENV, None)
            self.assertEqual(HS.mode(), "replace")
            self.assertTrue(HS.enabled())

    def test_a_piece_of_ink_read_adds_nothing_to_its_row(self):
        h = HD.Hairpin(staff_index=0, kind="crescendo", x=0, y=0, width=100, height=20, open_spaces=1.0, outline_rms_spaces=0.01)
        self.assertEqual(HS.row_detail(h), {})

    def test_a_strokes_read_carries_its_arms_and_the_claim_takes_them(self):
        from tools.omr.staged import hairpin_reach as HR
        s = HS.StrokeHairpin(0, "crescendo", 10, 2, 80, 16, 1.0, 0.01, ((-0.1, 10.0), (0.1, 10.0)), 10.0, 3.0)
        d = HS.row_detail(s)
        self.assertEqual(d["read_by"], HS.READER)
        segs = HR.arms("crescendo", [10, 2, 90, 18], d)
        self.assertEqual(segs, [[10.0, 9.0, 90.0, 1.0], [10.0, 11.0, 90.0, 19.0]])
        self.assertEqual(HR.arms("crescendo", [10, 2, 90, 18], {}), HR.arms("crescendo", [10, 2, 90, 18]))   # a piece read: the box, as before


if __name__ == "__main__":
    unittest.main()


# ── ROUND 4: the hairpin's claim never takes another mark's ink (`HS.other_mark_piece`, `arc_claim.claim_pixels_on(refuse=...)`) ─────────
# REAL pixels (CLAUDE.md [2.7]): stroke masks of the round-3 ON records (Brahms p1, p4; Litolff p8) as the re-cut cell stroke maps hold them,
# verified box for box against the records, with the frame to page pixels and the hairpin's own arms; cut by the round's
# `make_fixtures_r4.py` (scratch hp2698r4/). The case that taught it: Brahms p1 Flute bar 8, where the crescendo, the beam of the third eighth
# group and the slur below are ONE stroke and the hairpin took it (six beamed eighths written as quarters on round 3's real read).

DATA_R4 = pathlib.Path(__file__).with_name("data_hairpin_strokes_2698_r4.npz")


def _load_r4():
    z = np.load(DATA_R4)
    out = {}
    for m in json.loads(str(z["meta"])):
        n = int(np.prod(m["shape"]))
        out[m["name"]] = (np.unpackbits(z[m["name"]])[:n].reshape(m["shape"]).astype(bool), m)
    return out


R4 = _load_r4()


def _piece(name):
    mask, m = R4[name]
    return HS.other_mark_piece(mask, m["x0"], m["y0"], m["scale"], m["cell_box"], m["up"], m["segs"], m["spacing"])


def _claim(name, refuse_on):
    """`arc_claim.claim_pixels_on` on the one stroke, as `gather.gather_hairpin_claim` calls it (no other mark's box near), with or without the
    round-4 refusal."""
    from types import SimpleNamespace
    from tools.omr.staged import arc_claim as AC
    from tools.omr.staged import hairpin_reach as HR
    mask, m = R4[name]
    res = SimpleNamespace(masks=[(mask, m["x0"], m["y0"])], scale=m["scale"])
    refuse = None
    if refuse_on:
        def refuse(i):
            got = HS.other_mark_piece(mask, m["x0"], m["y0"], m["scale"], m["cell_box"], m["up"], m["segs"], m["spacing"])
            return dict(got, why="ink_off_the_arms") if got else None
    return AC.claim_pixels_on(res, m["cell_box"], m["up"], HR.on_arms_fn(m["segs"], m["bbox"], m["band"]), [], HR.ON_ARMS_SHARE_MIN, refuse=refuse)


class TestRound4ClaimNotOtherMarks(unittest.TestCase):
    def test_flute8_beam_and_slur_are_not_the_hairpins(self):
        # the stroke lies more than half along the arms, so the claim took it whole; the ink off the arms is the slur (21.6 sp) and the beam
        got = _piece("flute8_beam_slur")
        self.assertIsNotNone(got)
        self.assertGreater(got["long_sp"], 20.0)

    def test_flute8_claim_fails_without_the_rule(self):
        # CONTROL: without the refusal the hairpin claims the beam's stroke (round 3's loss); with it the stroke is a crossing, never taken
        self.assertEqual([i for i, _s in _claim("flute8_beam_slur", False)["claimed"]], [0])
        on = _claim("flute8_beam_slur", True)
        self.assertEqual(on["claimed"], [])
        self.assertEqual([(c["stroke"], c["box"]) for c in on["crossings"]], [(0, "ink_off_the_arms")])
        self.assertGreater(on["crossing_own_px"], 0)        # the arm's own pixels are counted on the crossing, not dropped

    def test_a_slur_joined_to_an_arm_is_not_taken(self):
        for name in ("viola15_slur", "clar73_slur"):
            with self.subTest(name):
                self.assertEqual([i for i, _s in _claim(name, False)["claimed"]], [0])
                self.assertEqual(_claim(name, True)["claimed"], [])

    def test_never_the_arms_own_ink(self):
        # NEVER: a hairpin's arms alone (a 28-space crescendo) or its rounded ends (Litolff: a quarter space off the arm's line) stay claimed
        for name in ("flute8_neighbour_clean", "litolff_dim_ends"):
            with self.subTest(name):
                self.assertIsNone(_piece(name))
                self.assertEqual([i for i, _s in _claim(name, True)["claimed"]], [0])

    def test_switch_off_leaves_the_claim_as_today(self):
        with mock.patch.dict(os.environ, {HS.ENV: "0"}):
            self.assertFalse(HS.claim_refuses_other_marks())
        with mock.patch.dict(os.environ, {HS.ENV: "1"}):
            self.assertTrue(HS.claim_refuses_other_marks())
