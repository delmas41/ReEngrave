"""ROADMAP 2.593: a notehead's place from its own ink against its own lines (`head_place_ink`), on the pixels of heads Sean has judged
(Rule 7: crops of the page rasters, never drawings). Litolff p3 Clarinets bar 49 (printed E4+G4, written F4+A4 today: each line cuts its
hollow head in two and the halves were boxed as heads in spaces); a Litolff black head in a space that must stay; a Brahms p1 Flute bar 8
head (two voices, a beam crossing below it) that the manager's quick test moved the wrong way."""
import json
import os
import unittest

import numpy as np

from tools.omr.staged import head_place_ink as H

DATA = os.path.join(os.path.dirname(__file__), "data", "head_place_2593")


def _case(name):
    meta = json.load(open(os.path.join(DATA, "cases.json")))[name]
    z = np.load(os.path.join(DATA, name + ".npz"))
    shape = tuple(int(v) for v in z["shape"])
    ink = np.unpackbits(z["ink"], axis=1)[:, :shape[1]].astype(bool)
    return ink, meta


def _read(name, claimed=None):
    ink, m = _case(name)
    boxes = [h["box"] for h in m["heads"]]
    sp = m["sp"]
    xa = min(b[0] for b in boxes); xb = max(b[2] for b in boxes)
    lines = H.local_lines(ink, m["staff_lines"], sp, (xa + xb) / 2.0)
    r = H.head_place(ink, xa, xb, [(b[1], b[3]) for b in boxes], lines, sp, others=m["others"],
                     hollow=any(h["cls"].startswith(("noteheadHalf", "noteheadWhole")) for h in m["heads"]), claimed=claimed)
    return r, m, lines


def _box_centre_steps(m, lines):
    gap = (lines[4] - lines[0]) / 8.0
    return [int(round(((h["box"][1] + h["box"][3]) / 2.0 - lines[0]) / gap)) for h in m["heads"]]


class HeadPlaceFromInk(unittest.TestCase):
    def test_clarinets_49_is_on_the_lines(self):
        r, m, lines = _read("clarinets49")
        self.assertNotEqual(_box_centre_steps(m, lines), m["truth"])   # today's reader (the box centre) is a step high
        got = r["place"] or r.get("agree")
        self.assertEqual(got[1], m["truth"][1])                        # E4: its lower half hangs under the bottom line -> on that line
        # G4: round 1 could not tell (5, 8) from (6, 8); round 2 reads each hole where it sits against the lines: on line 6
        self.assertEqual(got[0], m["truth"][0])

    def test_a_head_in_a_space_stays(self):
        r, m, _ = _read("in_space_stays")
        self.assertEqual(r["place"], m["truth"])

    def test_brahms_flute_bar_8_stays(self):
        r, m, _ = _read("brahms_flute8")
        self.assertIn((r["place"] or r.get("agree") or [None])[0], (m["truth"][0], None))
        self.assertEqual(r["place"], m["truth"])

    def test_r2_a_hollow_head_on_a_line_with_its_stem_on_one_side(self):
        # Litolff p3 Viola bar 71 (round 1: "no hole on side +1" -- the stem's columns were taken out, and with them the hole's wall)
        r, m, _ = _read("hollow_on_line_stem")
        self.assertEqual(r["place"], m["truth"])

    def test_r2_two_readings_fit_carry_both_as_candidates(self):
        # Brahms p1 Bassoon bar 8: without the between-heads check the upper head's ink fits on line 0 and in the space above it (the lower
        # head is on line 2 in both) -> both carried as candidates; round 3: the paper between the heads is solid ink under the "space above"
        # reading -> one reading, Sean's
        old = (H.GAP_BAND_CHECK, H.INNER_EDGES, H.CENTRE_ORDER)
        try:
            H.GAP_BAND_CHECK = False; H.INNER_EDGES = False; H.CENTRE_ORDER = False   # r5: the inner edge closes this case too
            r, m, _ = _read("two_readings_bassoon8")
            self.assertIsNone(r["place"])
            self.assertEqual(r["agree"][1], m["truth"][1])
            self.assertIn(m["truth"][0], r["candidates"][0])
            self.assertEqual(len(r["candidates"][0]), 2)
            H.GAP_BAND_CHECK = True
            r, m, _ = _read("two_readings_bassoon8")
            self.assertEqual(r["place"], m["truth"])
        finally:
            H.GAP_BAND_CHECK, H.INNER_EDGES, H.CENTRE_ORDER = old

    def test_r2_a_box_over_two_heads_identifies_neither(self):
        # Litolff p2 Violin I bar 20: a detector box 3.4 spaces tall over this head and the next; round 1 took it as a second head of the
        # column and no reading fitted. It joins no column and is not masked; the head is read on its own ink.
        ink, m = _case("box_over_two_heads")
        boxes = [m["heads"][0]["box"], m["detector_box_over_two_heads"]]
        col, others = H.columns(boxes, m["sp"])[0]
        self.assertEqual(col, [0])
        self.assertEqual(others, [])
        r, _, _ = _read("box_over_two_heads")
        self.assertEqual(r["place"], m["truth"])

    def test_r2_clarinets_50_g4_stays_on_its_line(self):
        # read 1 of 0a6c21839: Litolff p3 Clarinets bar 50, the held E4+G4 of bar 49, the G4 written A4 (OFF wrote G4). Its hole shows
        # only above line 6 (the lower half of the ring is crushed against the E4), at 5.53: round 1 let both (5, 8) and (6, 8) fit and
        # wrote the step they "agreed" on. A head in a space has its hole in the MIDDLE of the space (judged: q95 0.27 of a step).
        # This head is not in the judged ledger, which is why the round-1 table never counted it. Crop of the pipeline's own raster.
        r, m, _ = _read("clarinets50_g4")
        self.assertEqual(r["place"], m["truth"])

    # ── round 3: other marks' ink set aside, by ink ──
    def test_r3_a_far_heads_box_never_hides_the_head_under_it(self):
        # Litolff p2 Oboes bar 38: a head on ledger line -2 (a far head, kept out of the column) touches the head on line 0; its box reached
        # into that head's upper half and hid it ("line 0: nothing on side -1"). Sean's bar: the head is on line 0.
        old = H.OWN_ROWS_KEPT
        try:
            H.OWN_ROWS_KEPT = False
            r0, m, _ = _read("oboes38_far_head_box")
            self.assertIsNone(r0["place"])                        # the control fails where it should: the box hid the head
            H.OWN_ROWS_KEPT = True
            r1, m, _ = _read("oboes38_far_head_box")
            self.assertEqual(r1["place"], m["truth"])
        finally:
            H.OWN_ROWS_KEPT = old

    def test_r3_ink_past_a_ledger_step_counts_only_joined_to_the_head(self):
        # Litolff p2 Horns bar 32: a head on the bottom line, a dynamic under it with white paper between. Sean's bar: line 8.
        old = H.EDGE_JOINED
        try:
            H.EDGE_JOINED = False
            r0, m, _ = _read("horns32_dynamic_below")
            self.assertIsNone(r0["place"])                        # the control fails where it should: the dynamic read as the head's ink
            H.EDGE_JOINED = True
            r1, m, _ = _read("horns32_dynamic_below")
            self.assertEqual(r1["place"], m["truth"])
        finally:
            H.EDGE_JOINED = old

    def test_r5_a_guessed_heads_candidates_are_ordered_by_its_own_ink_centre(self):
        # Litolff p2 Viola bar 48 (Sean: F3, line 8; a hollow head over another): no reading passes; by how close each reading came the
        # step above (7) is first; the head's own hole is centred at line 8 -> the right step first. A guess still: never placed plain.
        old = H.CENTRE_ORDER
        try:
            H.CENTRE_ORDER = False
            r0, m, _ = _read("viola48_hollow_guess")
            self.assertNotEqual(r0["candidates"][0][0], m["truth"][0])          # the control fails where it should
            H.CENTRE_ORDER = True
            r1, m, _ = _read("viola48_hollow_guess")
            self.assertIsNone(r1["place"]); self.assertEqual(r1["candidates"][0][0], m["truth"][0])
        finally:
            H.CENTRE_ORDER = old

    def test_r5_a_head_ends_at_its_line_beside_a_far_chord_note(self):
        # Mozart 40 (Baerenreiter, the third publisher, untuned) Violins p0: a head on the top line (the line through its middle, by the
        # print; the same place as the Oboes heads the owner ruled F, DECISIONS 2026-12-15) over a chord note in space 3. Its lower half,
        # below the top line, fell in the gap between the two heads, so "the space above" fitted too and came first. The inner side of a
        # head whose neighbour is a whole space away is an edge like the outer one -> one reading, on the line.
        old = H.INNER_EDGES
        try:
            H.INNER_EDGES = False
            r0, m, _ = _read("mozart_top_line_chord")
            self.assertIsNone(r0["place"]); self.assertIn(-1, r0["candidates"][0])     # the control fails where it should
            H.INNER_EDGES = True
            r1, m, _ = _read("mozart_top_line_chord")
            self.assertEqual(r1["place"], m["truth"])
        finally:
            H.INNER_EDGES = old

    def test_r4_no_reading_passes_the_ink_still_bounds_the_head(self):
        # Litolff p2 Horns bar 32 (Sean: line 8) read with the dynamic under it counted as the head's ink: no reading passes. The steps the
        # head's own ink covers are filed as candidates (blue), the right one among them; with the rule off, nothing (unread); and over
        # blank paper -- no own ink at all -- never a candidate.
        old = (H.EDGE_JOINED, H.BOUND_CANDIDATES)
        try:
            H.EDGE_JOINED = False
            H.BOUND_CANDIDATES = False
            r0, m, _ = _read("horns32_dynamic_below")
            self.assertIsNone(r0["place"]); self.assertFalse(r0.get("candidates"))
            H.BOUND_CANDIDATES = True
            r1, m, _ = _read("horns32_dynamic_below")
            self.assertIsNone(r1["place"]); self.assertTrue(r1.get("bound"))
            self.assertIn(m["truth"][0], r1["candidates"][0]); self.assertLessEqual(len(r1["candidates"][0]), H.BOUND_MAX)
            ink, m = _case("horns32_dynamic_below"); hb = m["heads"][0]["box"]; blank = ink.copy()
            blank[int(hb[1] - m["sp"]):int(hb[3] + m["sp"]), int(hb[0]):int(hb[2]) + 1] = False
            lines = H.local_lines(ink, m["staff_lines"], m["sp"], (hb[0] + hb[2]) / 2.0)
            r3 = H.head_place(blank, hb[0], hb[2], [(hb[1], hb[3])], lines, m["sp"], others=m["others"])
            self.assertFalse(r3.get("candidates"))
        finally:
            H.EDGE_JOINED, H.BOUND_CANDIDATES = old

    def test_r4_a_barline_under_a_box_is_never_a_head(self):
        # Mozart 40 (Baerenreiter, the third publisher, untuned): the detector drew a notehead box over a barline. No reading passes, and the
        # ink under the box is a barline's width, not a head's -> no candidate, unread. With the head-width check off it became a blue note.
        old = H.BOUND_MIN_WIDTH
        try:
            H.BOUND_MIN_WIDTH = 0.0
            r0, _, _ = _read("mozart_barline_box")
            self.assertIsNone(r0["place"]); self.assertTrue(r0.get("candidates"))     # the control fails where it should
            H.BOUND_MIN_WIDTH = old
            r1, _, _ = _read("mozart_barline_box")
            self.assertIsNone(r1["place"]); self.assertFalse(r1.get("candidates"))
        finally:
            H.BOUND_MIN_WIDTH = old

    def test_r3_claimed_ink_set_aside_and_a_claim_never_eats_a_head(self):
        ink, m = _case("horns32_dynamic_below")
        sp = m["sp"]; hb = m["heads"][0]["box"]
        old = H.EDGE_JOINED
        try:
            H.EDGE_JOINED = False
            # the dynamic's own ink (its real pixels: everything below the head's white gap) claimed by another reader -> set aside -> line 8
            below = np.zeros_like(ink); y_gap = int(hb[3] + 0.15 * sp)
            below[y_gap:, int(hb[0] - sp):int(hb[2] + sp)] = True
            r1, _, _ = _read("horns32_dynamic_below", claimed=below & ink)
            self.assertEqual(r1["place"], m["truth"])
            # a claim over the head's own rows too: the runs it shares with unclaimed ink (the head's, the line's) stay -> never read elsewhere
            r2, _, _ = _read("horns32_dynamic_below", claimed=ink.copy())
            self.assertIn(r2["place"], (m["truth"], None))
        finally:
            H.EDGE_JOINED = old
        # Clarinets bar 49 (Sean: G4 + E4, hollow, on lines 6 and 8): a claim along the upper head's top outline (as an arc's trace that ran onto
        # it) walls the hole -> kept -> the reading is unchanged
        ink, m = _case("clarinets49")
        b = m["heads"][0]["box"]; cl = np.zeros_like(ink); mid = (b[1] + b[3]) / 2.0; n = 0
        for x in range(int(b[0]), int(b[2]) + 1):          # each column's top ink run of the head, where it ends above the head's middle (its top wall)
            y = int(b[1] - 0.3 * m["sp"])
            while y < mid and not ink[y, x]: y += 1
            y1 = y
            while y1 + 1 < ink.shape[0] and ink[y1 + 1, x]: y1 += 1
            if y < mid and y1 < mid: cl[y:y1 + 1, x] = True; n += 1
        self.assertGreater(n, 3)
        r0, _, _ = _read("clarinets49"); r1, _, _ = _read("clarinets49", claimed=cl)
        self.assertEqual((r1["place"] or r1.get("agree")), (r0["place"] or r0.get("agree")))

    def test_r3_two_readings_ordered_by_the_inks_margin_never_the_box(self):
        old = (H.GAP_BAND_CHECK, H.INNER_EDGES, H.CENTRE_ORDER)
        try:
            H.GAP_BAND_CHECK = False; H.INNER_EDGES = False; H.CENTRE_ORDER = False   # r5: the inner edge closes this case too
            r, m, _ = _read("two_readings_bassoon8")
            self.assertEqual(len(r["candidate_margins"][0]), len(r["candidates"][0]))
            self.assertEqual(r["candidate_margins"][0], sorted(r["candidate_margins"][0], reverse=True))
        finally:
            H.GAP_BAND_CHECK, H.INNER_EDGES, H.CENTRE_ORDER = old

    def test_flag_on_by_default_off_at_0(self):
        # landed ON 2026-12-19 (Sean: "Land it"): ON when unset, OFF at `0`
        old = os.environ.pop(H.ENV, None)
        try:
            self.assertTrue(H.enabled())
            os.environ[H.ENV] = "0"
            self.assertFalse(H.enabled())
            os.environ[H.ENV] = "on"
            self.assertTrue(H.enabled())
        finally:
            os.environ.pop(H.ENV, None)
            if old is not None:
                os.environ[H.ENV] = old


if __name__ == "__main__":
    unittest.main()


class DotBoxedAsAHead(unittest.TestCase):
    """r5, real pixels (Brahms p1 Clarinet bar 9; Sean: B-flat dotted quarter). The detector boxed the augmentation dot as a head on a line;
    no head reading fits it (it is a dot), and with no position the dot lost its height and the B-flat its dot. Its place is read from its
    own ink, as a dot's: space 3, the space above its head on line 4 -- never the box centre."""

    def test_r5_a_dot_boxed_as_a_head_is_placed_by_its_own_ink(self):
        ink, m = _case("brahms_clarinet9_dot")
        b = m["dot_box"]
        lines = H.local_lines(ink, m["staff_lines"], m["sp"], (b[0] + b[2]) / 2.0)
        p = H.dot_place(ink, b, lines, m["sp"])
        self.assertIsNotNone(p)
        self.assertEqual(int(round(p)), m["truth"][0])                       # space 3
        from tools.omr.staged.adjudicators import aug_dot_join as A
        self.assertIs(A.mark_head_compatible(p, float(m["truth"][1])), True)  # the dot of the head on line 4

    def test_r5_blank_paper_has_no_dot_place(self):
        ink, m = _case("brahms_clarinet9_dot")
        b = m["dot_box"]
        blank = np.zeros_like(ink)
        self.assertIsNone(H.dot_place(blank, b, m["staff_lines"], m["sp"]))


class OwnHoleR8(unittest.TestCase):
    """r8, real pixels (Litolff pp2-3, heads Sean judged): a hollow head's hole is the white ITS OWN ring encloses, grown from its ink -- never a
    window's mean. A line through the hole leaves two halves of ONE hole of a head on that line; a head in a space whose hole touches a line is
    never read on the line. Where the hole is whole and names one step the ink allows, it DECIDES (`OWN_HOLE_DECIDES`)."""

    def _own(self, name):
        ink, m = _case(name)
        boxes = [h["box"] for h in m["heads"]]
        sp = m["sp"]
        xa = min(b[0] for b in boxes); xb = max(b[2] for b in boxes)
        L = H.local_lines(ink, m["staff_lines"], sp, (xa + xb) / 2.0)
        gap = (L[4] - L[0]) / 8.0
        return [H.own_holes(ink, xa, xb, b[1], b[3], L, sp, lambda y: (y - L[0]) / gap) for b in boxes], m

    def test_a_line_through_the_hole_joins_its_halves_on_that_line(self):
        for name in ("r8_bassoons48", "r8_violin1_36", "r8_viola36"):
            (oh,), m = self._own(name)
            whole = [h for h in oh if not h["half"]]
            self.assertEqual(len(whole), 1, name)
            self.assertTrue(whole[0]["across_line"], name)
            self.assertEqual(int(round(whole[0]["pos"])), m["truth"][0], name)

    def test_a_space_head_whose_hole_touches_a_line_stays_in_its_space(self):
        for name in ("r8_space_hole_touches_line", "r8_two_heads_either_side", "r8_clarinets46", "r8_horns54"):
            holes, m = self._own(name)
            for oh, t in zip(holes, m["truth"]):
                whole = [h for h in oh if not h["half"]]
                self.assertEqual(len(whole), 1, name)
                self.assertFalse(whole[0]["across_line"], name)
                self.assertTrue(whole[0]["touches_line"], name)
                self.assertEqual(int(round(whole[0]["pos"])), t, name)

    def test_the_own_hole_decides_the_judged_heads(self):
        for name in ("r8_clarinets46", "r8_bassoons48", "r8_horns54", "r8_violin1_36", "r8_viola36", "r8_two_heads_either_side"):
            r, m, _ = _read(name)
            self.assertEqual(r["place"], m["truth"], name)
            self.assertEqual(r["why"], "own hole", name)

    def test_a_hole_naming_no_step_the_ink_allows_orders_nothing(self):
        # Bassoons bar 67: the box holds the Bb3; the hole below it is an unboxed G3's -- it is never this head's place
        r, _m, _ = _read("r8_bassoons67")
        self.assertIsNone(r["place"])
        self.assertNotIn("own hole", [c[1] for c in (r.get("centres") or ())])

    def test_blank_paper_has_no_hole(self):
        ink, m = _case("r8_bassoons48")
        b = m["heads"][0]["box"]
        self.assertEqual(H.own_holes(np.zeros_like(ink), b[0], b[2], b[1], b[3], m["staff_lines"], m["sp"], lambda y: y), [])

    def test_off_the_hole_does_not_decide(self):
        old = H.OWN_HOLE_DECIDES
        H.OWN_HOLE_DECIDES = False
        try:
            r, _m, _ = _read("r8_bassoons48")
            self.assertNotEqual(r.get("why"), "own hole")
        finally:
            H.OWN_HOLE_DECIDES = old

    def test_an_arc_claim_on_the_ring_still_leaves_the_head_its_hole(self):
        # Litolff p3 Bassoons bar 53, as the gather reads it: the column holds the head and the box above it, and the tie arriving at the head
        # has CLAIMED the ink where it meets the ring (the pipeline's own trace, saved with the crop). The claim is set aside for whose ring it
        # is, never for the white it closes; the head's ring is two pieces (its top and bottom are the two lines) -- both close its hole.
        ink, m = _case("r8_two_heads_either_side")
        z = np.load(os.path.join(DATA, "r8_two_heads_either_side_claim.npz"))
        sh = tuple(int(v) for v in z["shape"])
        claimed = np.unpackbits(z["claimed"], axis=1)[:, :sh[1]].astype(bool)
        b = m["heads"][0]["box"]; o = m["others"][0]; sp = m["sp"]
        xa = min(b[0], o[0]); xb = max(b[2], o[2])
        L = H.local_lines(ink, m["staff_lines"], sp, (xa + xb) / 2.0)
        r = H.head_place(ink, xa, xb, [(o[1], o[3]), (b[1], b[3])], L, sp, others=[], hollow=True, claimed=claimed)
        self.assertEqual(r["candidates"][1][0], m["truth"][0])
        self.assertEqual(r["centres"][1][1], "own hole")

