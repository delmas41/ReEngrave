"""ROADMAP 2.378 stage 5 -- a printed word holds the ink of its own letters, not the OCR rectangle (flag `OMR_WORD_OWN_INK`, default OFF).

THE RULE, as a musician says it: a printed word holds the ink of its own letters -- every letter, and nothing that is not a letter. NEVER a notehead, stem, beam, slur or
staff line because it lies inside the rectangle; never a note read as a letter; never a letter left out because the rectangle stopped short of it; never over blank paper;
where a slur passes through a letter the crossing is both marks' and the slur is not cut.

Every control is cut from the REAL pixels of a mark Sean has named (`benchmarks/claim-order-2026-12/stage5_fixtures.py` -> `data_word_ink_2_378_s5.json.gz`), and each is
SEEN FAILING first: the test states what the OLD rule (the rectangle) does on the same pixels, so a control that passes is a control that could have failed.
  legato     Brahms p21, Sean's arc tile 20: one slur read as two where it touches the letters of `legato` (the rectangle's components; the OCR box stops before the final `o`)
  fag_p4     Litolff p4, the `Fag.` instrument name whose OCR box runs over bars 1-2; Sean 2026-12-01 (gate_removes_r2_9): tiles 1, 2, 6 "a half note"
  sempre_p8  Litolff p8, `sempre A` (a note read as a letter); the same sheet's tiles 3, 7 "a half note"
  arco       Brahms p3, a real word elsewhere: names its letters and no music
"""
import base64
import gzip
import json
import os
import pathlib
import unittest
from types import SimpleNamespace as NS

import numpy as np

from tools.omr.staged import page_arcs as PA
from tools.omr.staged import word_ink as WI

FIX = pathlib.Path(__file__).resolve().parent / "data_word_ink_2_378_s5.json.gz"
_CASES = {}


def _case(name):
    if not _CASES:
        with gzip.open(FIX, "rt") as fh:
            _CASES.update(json.load(fh))
    return _CASES[name]


def _bits(s, shape):
    return np.unpackbits(np.frombuffer(base64.b64decode(s), np.uint8))[:int(shape[0]) * int(shape[1])].reshape(shape).astype(bool)


def _pm(case, shift=(0, 0)):
    """A stand-in page map for the window: every stroke id of the page is present (the window's real ones, the rest empty placeholders), so ids are the page's own."""
    n = int(case["n_strokes"])
    far = NS(kind="blob", box=(-1e6, -1e6, 0.0, 0.0), length_sp=0.0, thickness_sp=0.0, end_steps=(0.0, 0.0), touches=[])
    strokes = [far] * n
    masks = [(np.zeros((0, 0), bool), 0, 0)] * n
    s = float(case["scale"])
    sx, sy = shift
    for d in case["strokes"]:
        i = int(d["i"])
        bx, by, bw, bh = d["box"]
        strokes[i] = NS(kind=d["kind"], box=(bx - sx, by - sy, bw, bh), length_sp=d["length_sp"], thickness_sp=d["thickness_sp"], end_steps=tuple(d["end_steps"]),
                        touches=[tuple(t) for t in d["touches"]])
        mx, my = d["mx"] - sx * s, d["my"] - sy * s
        assert abs(mx - round(mx)) < 1e-6 and abs(my - round(my)) < 1e-6, "the window origin must be a whole number of reduced pixels"
        masks[i] = (_bits(d["mask"], d["shape"]), int(round(mx)), int(round(my)))
    return NS(strokes=strokes, masks=masks, scale=s, sp=case["sp"])


def _notes(case):
    return [(c, b) for c, b in case["boxes"] if c.startswith(WI.SPARES)]


def _held(case):
    return [r["value"] for r in case["rows"] if r["detail"].get("owner") in WI.HELD_OWNERS and r["detail"].get("unit") == "area" and r["detail"].get("standing", "READ") == "READ"]


def _old_rule(pm, rect):
    """`stroke_owner._areas`' page-wide predicate on the page strokes: a stroke WHOLLY inside the rectangle (+1 px) is the word's."""
    x0, y0, x1, y1 = rect
    out = set()
    for i, st in enumerate(pm.strokes):
        bx, by, bw, bh = st.box
        if x0 - 1 <= bx and bx + bw <= x1 + 1 and y0 - 1 <= by and by + bh <= y1 + 1:
            out.add(i)
    return out


def _on_box(pm, box, ids, share=0.5):
    return sorted(i for i in ids if WI.share_in(pm, i, box) >= share)


class OffIsOff(unittest.TestCase):
    def test_the_flag_is_on_unless_switched_off_and_no_row_gains_a_field(self):
        old = os.environ.pop(WI.ENV, None)
        try:
            self.assertTrue(WI.enabled())                         # 2.378: default ON since 2026-12-03 (Sean: "Switch on")
            for v in ("", "0", "off", "false", "no"):
                os.environ[WI.ENV] = v
                self.assertFalse(WI.enabled(), v)
            os.environ[WI.ENV] = "1"
            self.assertTrue(WI.enabled())
        finally:
            os.environ.pop(WI.ENV, None)
            if old is not None:
                os.environ[WI.ENV] = old
        rows = [("claimed_area", "", [1.0, 2.0, 3.0, 4.0], {"owner": "word", "unit": "area", "source": "direction_word"})]
        self.assertEqual(PA.word_letters_of_rows(rows), ([], []))                     # a row with no `own_ink`: the rectangle's rule stands, as it was
        rows[0][3]["own_ink"] = {"how": "letters_by_ink", "page_strokes": [7, 3]}
        self.assertEqual(PA.word_letters_of_rows(rows), ([3, 7], [(1.0, 2.0, 3.0, 4.0)]))

    def test_the_settle_reads_the_letters_only_where_the_row_names_them(self):
        from tools.omr.staged.adjudicators import stroke_owner as SOA
        from tools.omr.staged.record import STROKE_GLYPH_BASE, Q
        rows = [NS(subject=NS(glyph=STROKE_GLYPH_BASE + o), value="blob", detail={"page_stroke": [pid, 1.0, 1.0], "cut": ""})
                for o, pid in ((3, 7), (4, 7), (5, 8))]
        ev = NS(rows=lambda q, **kw: rows if q == Q.STROKE else [])
        self.assertIsNone(SOA._word_ink_cell_strokes(ev, None, {}))                    # no `own_ink`: None -- the rectangle stands
        self.assertEqual(SOA._word_ink_cell_strokes(ev, None, {"own_ink": {"how": "letters_by_ink", "page_strokes": [7]}}), (3, 4))
        self.assertEqual(SOA._word_ink_cell_strokes(ev, None, {"own_ink": {"how": "letters_by_ink", "page_strokes": [99]}}), ())    # names a letter this cell does not hold: it owns nothing here


class LegatoIsOneSlur(unittest.TestCase):
    """Brahms p21, Sean's arc tile 20. The slur touches the g and the o of `legato`; the letters and the slur are ONE ink component, so the rectangle rule blanks nothing, and
    the OCR box ends at x 3642, before the final `o` (3645-3675). The page arc reader then reads the slur as two runs. The letters are the word's; the slur's own strokes are
    never named."""

    @classmethod
    def setUpClass(cls):
        cls.case = _case("legato")
        cls.rect = cls.case["rect"]

    def _named(self, pm):
        return WI.name_letters(pm, self.rect, 27.75, notes=_notes(self.case), held_rects=_held(self.case))

    def test_the_old_rectangle_rule_misses_the_final_o_and_the_new_rule_names_it(self):
        pm = _pm(self.case)
        old = _old_rule(pm, self.rect)
        got = self._named(pm)
        self.assertNotIn(3262, old)                                    # SEEN FAILING: the rectangle rule leaves the final `o` out (its stroke lies past x 3642)
        self.assertIn(3262, got["named"])
        self.assertEqual(got["grown"], [3262])
        for letter in (3101, 3112, 3132, 3187, 3245):                  # l, e, g, a, t
            self.assertIn(letter, got["named"])

    def test_the_slurs_own_strokes_are_never_named(self):
        got = self._named(_pm(self.case))
        for slur in (3103, 3246):                                      # the two long strokes the slur runs along
            self.assertNotIn(slur, got["named"])
            self.assertIn(slur, got["refused"]["bigger_than_a_letter"])

    def _runs(self, ink_blank_strokes):
        ox, oy = self.case["window"][0], self.case["window"][1]
        pm = _pm(self.case, (ox, oy))
        shape = self.case["shape"]
        ink = _bits(self.case["canvas"], shape)
        canvas = np.where(ink, 0, 255).astype(np.uint8)
        binary = np.where(_bits(self.case["binary"], shape), 0, 255).astype(np.uint8)
        rows = []
        for k, (c, b) in enumerate(self.case["boxes"]):
            rows.append(("glyph_box", "g%d" % k, [c, 0, 0, 0, 0], {"bbox_page_px": [b[0] - ox, b[1] - oy, b[2] - ox, b[3] - oy]}))
        for r in self.case["rows"]:
            v = r["value"]
            det = dict(r["detail"])
            if ink_blank_strokes is not None and det.get("owner") == "word" and tuple(v) == tuple(self.rect):
                det["own_ink"] = {"how": "letters_by_ink", "page_strokes": ink_blank_strokes}
            rows.append(("claimed_area", "", [v[0] - ox, v[1] - oy, v[2] - ox, v[3] - oy], det))
        boxes, areas, arc_boxes = PA.inputs_from_rows(rows)
        ink_blank = None
        letters, rects = PA.word_letters_of_rows(rows)
        if rects:
            areas = [(o, a) for o, a in areas if not (o == "word" and tuple(float(t) for t in a) in rects)]
            ink_blank = WI.ink_mask(pm, letters, shape, ink)
        line_ys = [float(y) - oy for ly in self.case["line_ys"] for y in ly]
        res = PA.read_runs(canvas, float(self.case["sp"]), line_ys, boxes, areas, raw=binary, arc_boxes=arc_boxes, ink_blank=ink_blank)
        return [[b + o for b, o in zip(r["box"], (ox, oy, ox, oy))] for r in res["runs"]]

    def test_tile_20_is_two_runs_with_the_rectangle_and_one_arc_with_the_letters(self):
        in_tile = lambda b: b[2] >= 3440 and b[0] <= 4100 and b[3] >= 5060 and b[1] <= 5180
        off = [b for b in self._runs(None) if in_tile(b)]
        # SEEN FAILING: the rule as it was reads the slur as two runs, the first stopping at the barline-side of the `o` (x ~3656), the second starting inside the letters
        self.assertEqual(len(off), 2, off)
        self.assertTrue(any(3640 <= b[2] <= 3670 for b in off), off)
        self.assertTrue(any(3520 <= b[0] <= 3550 and 4070 <= b[2] <= 4095 for b in off), off)
        pm = _pm(self.case)
        on = [b for b in self._runs(self._named(pm)["named"]) if in_tile(b)]
        self.assertEqual(len(on), 1, on)                                # the slur is ONE arc, from the dotted quarter to the note
        self.assertTrue(3450 <= on[0][0] <= 3470 and 4075 <= on[0][2] <= 4095 and 5095 <= on[0][1] <= 5110, on)


class JudgedHalfNotesKeepTheirInk(unittest.TestCase):
    """Five real half notes Sean judged on 2026-12-01 (gate_removes_r2_9 tiles 1, 2, 3, 6, 7: "a half note"). An OCR box that runs over music claimed them: the `Fag.`
    margin label's box reaches into bars 1-2 (Litolff p4); `sempre A` is a note read as the letter A (Litolff p8)."""

    def _check(self, name, clip):
        case = _case(name)
        pm = _pm(case)
        rect = case["rect"]
        sp = 15.75
        heads = case["named"]
        got = WI.name_letters(pm, rect, sp, notes=_notes(case), held_rects=_held(case),
                              clip_right=(case["staff_start"] - 0.3 * sp) if clip else None)
        old = _old_rule(pm, rect)
        self.assertTrue(got["named"], "the word keeps its own letters")
        for tile, box in heads.items():
            ids = _on_box(pm, box, range(len(pm.strokes)), 0.5)
            self.assertTrue(ids, tile)
            # SEEN FAILING: the rectangle rule holds this half note's ink (that is how the gate removed it)
            self.assertTrue(set(ids) & old, "%s: the old rule does not hold the head, so this control cannot fail" % tile)
            # the word's own letters hold none of it
            for i in got["named"]:
                self.assertLess(WI.share_in(pm, i, box), 0.5, "%s: named stroke %d lies on the half note" % (tile, i))
            self.assertFalse(set(ids) & set(got["named"]), tile)

    def test_fag_p4_tiles_1_2_6(self):
        self._check("fag_p4", clip=True)                                 # the instrument name's rectangle is cut at the staff's start

    def test_sempre_p8_tiles_3_7(self):
        self._check("sempre_p8", clip=False)                            # no cut: the word is held off the notes by the notes' own marks (a head a stem touches is a note)

    def test_sempre_p8_the_stemmed_heads_are_why(self):
        case = _case("sempre_p8")
        got = WI.name_letters(_pm(case), case["rect"], 15.75, notes=_notes(case), held_rects=_held(case))
        refused = got["refused"]
        self.assertTrue(refused.get("notehead_with_a_stem") or refused.get("touches_a_stem"), refused)
        self.assertTrue(refused.get("stem"), refused)                    # and the two stems themselves


class ARealWordElsewhere(unittest.TestCase):
    """Brahms p3 `arco`: the rule is not a way of naming nothing. Every stroke of the word is named, and no stem, head, rest or accidental is."""

    def test_arco_names_all_its_letters_and_no_music(self):
        case = _case("arco")
        pm = _pm(case)
        sp = case["sp"]
        got = WI.name_letters(pm, case["rect"], 27.75, notes=_notes(case), held_rects=_held(case))
        old = _old_rule(pm, case["rect"])
        self.assertGreaterEqual(len(got["named"]), 8)
        self.assertEqual(set(got["named"]), old, "the old rule and the new one agree on a word standing alone")
        for i in got["named"]:
            st = pm.strokes[i]
            self.assertFalse(st.kind == "vertical" and st.length_sp >= WI.STEM_MIN_SPACES)
            for c, b in _notes(case):
                self.assertLess(WI.share_in(pm, i, b), 0.5, "named stroke %d lies in a %s box" % (i, c))
        self.assertEqual(got["refused"], {})


#: Litolff p2, the `cr` of `cresc.` (Sean's claim tile 2.288 r1 #10, "the CR from crescendo", agreed on the old rule). The REAL links of the cell (`stroke_owner._links`, read off the
#: re-read record of `claim_order replay litolff 2 --env OMR_WORD_OWN_INK=1`): {cell stroke: (page stroke, share of the piece's ink on it, cover, cut by the cell edge)}.
#: Cell 2/0/2/1 -- the `cr` is page strokes 677 and 678, and the cell cut each into a piece (47 -> 678 holds 75% of its ink there, 50 -> 677 sees 73% of the stroke).
_CR_LINKS = {39: (627, 1.0, 1.0, 0.0), 40: (632, 1.0, 1.0, 0.0), 41: (633, 0.763, 0.798, 0.0), 42: (633, 0.68, 0.264, 0.0), 45: (633, 1.0, 0.194, 0.0), 46: (669, 1.0, 0.811, 0.0),
             47: (678, 0.754, 1.0, 0.0), 48: (676, 1.0, 0.889, 0.0), 50: (677, 1.0, 0.727, 0.0), 51: (685, 0.75, 1.0, 0.0), 52: (684, 1.0, 0.515, 0.0), 57: (731, 1.0, 1.0, 0.0),
             62: (775, 1.0, 1.0, 0.0), 63: (776, 1.0, 1.0, 0.0), 66: (820, 0.746, 1.0, 0.0), 73: (834, 1.0, 0.348, 1.0), 72: (4282, 1.0, 0.0, 0.0)}
#: the page strokes the `cresc.` word row names there (`own_ink.page_strokes` of the two direction-word rows over this cell: 627 633 669 677 678 731 776 834 and 632 676 684 685 775 820 837)
_CR_NAMED = (627, 633, 669, 677, 678, 731, 776, 834, 632, 676, 684, 685, 775, 820, 837)
#: Litolff p2 cell 2/0/6/1 and 2/0/7/1: pieces the cell edge cut off a named stroke, most of whose ink lies on a NEIGHBOUR (the boundary's other side)
_EDGE_LINKS = {8: (522, 0.393, 1.0, 1.0), 11: (487, 0.287, 0.238, 1.0), 13: (563, 0.422, 0.814, 1.0)}


class TheLettersOfTheCellAreTheWords(unittest.TestCase):
    """Tile 2.288 r1 #10 (Litolff p2 `cr` of `cresc.`): the word names the page strokes 677 and 678, and its cell pieces must be the word's too. With the flag ON the cell pieces
    47 and 50 were left to the rest box beside them (the ledger's link rule drops a piece holding 75% of its ink on the stroke, and one the cell cut inside the crop), and
    the claim tile went agrees -> contradicts. A piece of a letter is the letter's: where most of ITS ink lies on a named letter. NEVER a piece most of whose ink lies elsewhere."""

    def test_the_pieces_of_the_cr_are_the_words(self):
        got = WI.cell_pieces_of_letters(_CR_LINKS, _CR_NAMED)
        for piece in (47, 50):
            self.assertIn(piece, got, "cell piece %d of the `cr` is not the word's" % piece)
        for piece in (41, 42, 45, 51, 52, 66):                       # the other cut pieces of named letters on this cell
            self.assertIn(piece, got)

    def test_the_old_link_rule_drops_them(self):                     # the control that can fail: the ledger's own rule on the same real links
        from tools.omr.staged import page_ledger as PL
        old = {o for o, ln in _CR_LINKS.items() if int(ln[0]) in _CR_NAMED and ln[1] >= PL.LINK_SHARE_MIN and PL.is_view(ln)}
        self.assertNotIn(47, old)
        self.assertNotIn(50, old)

    def test_never_ink_that_is_not_a_named_letter(self):
        got = WI.cell_pieces_of_letters(_CR_LINKS, _CR_NAMED)
        self.assertNotIn(72, got)                                    # linked to a stroke no word named
        got = WI.cell_pieces_of_letters(_EDGE_LINKS, (522, 487, 563))
        self.assertEqual(got, [], "a piece with most of its ink on a neighbour is not the word's")


if __name__ == "__main__":
    unittest.main()
