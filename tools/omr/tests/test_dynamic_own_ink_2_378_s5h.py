"""ROADMAP 2.378 stage 5h -- a dynamic claims the paper its letters stand on, never the notes beside it (flag `OMR_DYNAMIC_OWN_INK`, default OFF).

THE RULE, as a musician says it: A dynamic claims the paper its letters stand on, never the notes beside it.
NEVER: a dynamic dropped or re-read because its claim got smaller; a letter's own ink given away (the shelved `OMR_WORD_YIELDS_TOUCH`'s fault: 16 of 17 give-ups were pieces
of the letter itself -- the crossbar and hook of an `f`, one `p` of `pp`).

Every control is cut from the REAL pixels of a dynamic on a page (`benchmarks/claim-order-2026-12/stage5h_fixtures.py` -> `data_dynamic_own_ink_2_378_s5h.json.gz`), and the
ones that matter are SEEN FAILING first -- each states what the OLD claim (the rectangle) or the word rule alone does on the same pixels:
  ff_p5            Brahms p5: the `ff` whose rectangle runs over a notehead and its stem -- the rectangle holds both, the letters' paper holds neither, both f's stay inside
  sf_p2, ff_p4, pp_p8   Litolff, dynamics standing clear: the paper still holds every letter piece the rectangle held
  ff_crossbar_p8, pp_crossbar_p8   Litolff p8: a crossbar touching a note's stem -- the word rule alone refuses it, the dynamic keeps it; the stem itself is never named
  line_p4          Litolff p4: a dynamic box whose only ink is a staff-line remnant names no letter -- it keeps its rectangle and says why
"""
import base64
import gzip
import json
import os
import pathlib
import unittest
from types import SimpleNamespace as NS
from unittest import mock

import numpy as np

from tools.omr.staged import word_ink as WI
from tools.omr.staged import word_ink_5c as WI5
from tools.omr.staged import word_ink_5h as W5

FIX = pathlib.Path(__file__).resolve().parent / "data_dynamic_own_ink_2_378_s5h.json.gz"
_CASES = {}


def _case(name):
    if not _CASES:
        with gzip.open(FIX, "rt") as fh:
            _CASES.update(json.load(fh))
    return _CASES[name]


def _bits(s, shape):
    return np.unpackbits(np.frombuffer(base64.b64decode(s), np.uint8))[:int(shape[0]) * int(shape[1])].reshape(shape).astype(bool)


def _pm(case):
    """A stand-in page map for the window: every stroke id of the page is present (the window's real ones, the rest empty placeholders), so ids are the page's own."""
    n = int(case["n_strokes"])
    far = NS(kind="blob", box=(-1e6, -1e6, 0.0, 0.0), length_sp=0.0, thickness_sp=0.0, end_steps=(0.0, 0.0), touches=[])
    strokes = [far] * n
    masks = [(np.zeros((0, 0), bool), 0, 0)] * n
    for d in case["strokes"]:
        i = int(d["i"])
        strokes[i] = NS(kind=d["kind"], box=tuple(d["box"]), length_sp=d["length_sp"], thickness_sp=d["thickness_sp"], end_steps=tuple(d["end_steps"]),
                        touches=[tuple(t) for t in d["touches"]])
        masks[i] = (_bits(d["mask"], d["shape"]), int(d["mx"]), int(d["my"]))
    return NS(strokes=strokes, masks=masks, scale=float(case["scale"]), sp=case["sp"])


def _notes(case):
    return [(c, b) for c, b in case["boxes"] if c.startswith(WI.SPARES)]


def _old_rule(pm, rect):
    """`stroke_owner._areas`' page-wide predicate: a page stroke WHOLLY inside the rectangle (+1 px) is the claim's. What a dynamic's rectangle held before."""
    x0, y0, x1, y1 = rect
    return {i for i, st in enumerate(pm.strokes) if x0 - 1 <= st.box[0] and st.box[0] + st.box[2] <= x1 + 1 and y0 - 1 <= st.box[1] and st.box[1] + st.box[3] <= y1 + 1}


def _inside(box, area, tol=1.0):
    return area[0] - tol <= box[0] and box[0] + box[2] <= area[2] + tol and area[1] - tol <= box[1] and box[1] + box[3] <= area[3] + tol


def _run(name):
    c = _case(name)
    pm = _pm(c)
    sp = float(c["sp"])
    got = W5.name_dynamic_letters(pm, c["rect"], sp, notes=_notes(c), marks=[(b, cl) for cl, b in c["boxes"] if W5.is_mark_class(cl)])
    area, row = WI5.filed_area(c["rect"], dict(how="letters_by_ink", page_strokes=got["named"]), pm)
    return c, pm, sp, got, area


class FlagTest(unittest.TestCase):
    def test_default_off_and_allow_list(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(W5.ENV, None)
            self.assertFalse(W5.enabled())
        for v, want in (("1", True), ("true", True), ("on", True), ("0", False), ("", False), ("off", False), ("banana", False)):
            with mock.patch.dict(os.environ, {W5.ENV: v}):
                self.assertEqual(W5.enabled(), want, v)


class Brahms_p5_ff(unittest.TestCase):
    """The rectangle of the `ff` runs over a notehead and its stem (Sean's crop, 2026-12-03). SEEN FAILING: the old rectangle holds the head's ink and the stem's."""

    def test_old_rectangle_holds_a_head_and_a_stem(self):
        c = _case("ff_p5")
        pm = _pm(c)
        held = _old_rule(pm, c["rect"])
        heads = [b for cl, b in _notes(c) if _inside([b[0], b[1], b[2] - b[0], b[3] - b[1]], c["rect"], 2.0)]
        self.assertTrue(heads, "the notehead's box lies inside the old rectangle")
        on_head = [i for i in held if any(WI.share_in(pm, i, hb) >= WI.INSIDE_SHARE_MIN for hb in heads)]
        self.assertGreaterEqual(len(on_head), 2, "the old rectangle holds the pieces of the head (and the stem stub on it)")

    def test_without_the_dot_and_slur_refusal_the_paper_reaches_over_the_head(self):
        """SEEN FAILING: the word rule alone names a dot and a small piece of a slur's tail as letters, and the paper then covers the head's centre."""
        c = _case("ff_p5")
        pm = _pm(c)
        sp = float(c["sp"])
        alone = WI.name_letters(pm, c["rect"], sp, notes=_notes(c))
        area, _ = WI5.filed_area(c["rect"], dict(how="letters_by_ink", page_strokes=alone["named"]), pm)
        head = [b for cl, b in _notes(c) if c["rect"][0] <= (b[0] + b[2]) / 2 <= c["rect"][2] and c["rect"][1] <= (b[1] + b[3]) / 2 <= c["rect"][3]]
        self.assertTrue(head)
        hx, hy = (head[0][0] + head[0][2]) / 2, (head[0][1] + head[0][3]) / 2
        self.assertTrue(area[0] <= hx <= area[2] and area[1] <= hy <= area[3], "the word rule alone leaves the head under the paper")

    def test_the_letters_paper_holds_neither_and_both_f_stay(self):
        c, pm, sp, got, area = _run("ff_p5")
        self.assertTrue(got["named"])
        for cl, b in _notes(c):               # the notehead: its box's centre is off the claimed paper
            cx, cy = (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0
            if c["rect"][0] <= cx <= c["rect"][2] and c["rect"][1] <= cy <= c["rect"][3]:
                self.assertFalse(area[0] <= cx <= area[2] and area[1] <= cy <= area[3], "the head is not the dynamic's paper")
        for i in got["named"]:
            self.assertFalse(WI._is_head_stem(pm.strokes[i], sp), "a stem is never a letter")
            self.assertTrue(_inside(pm.strokes[i].box, area), "every letter piece is inside the paper")
        # both f's: named strokes stand on two separate stretches of the line (left f, right f), each with ink
        xs = sorted((pm.strokes[i].box[0], pm.strokes[i].box[0] + pm.strokes[i].box[2]) for i in got["named"])
        self.assertGreaterEqual(len(got["named"]), 6)
        self.assertLess(area[3] - area[1], (c["rect"][3] - c["rect"][1]) * 0.8, "the paper is smaller than the rectangle that ran over the note")


class StandingClear(unittest.TestCase):
    def test_area_still_holds_every_letter_piece(self):
        for name in ("sf_p2", "ff_p4", "pp_p8"):
            with self.subTest(name):
                c, pm, sp, got, area = _run(name)
                old = _old_rule(pm, c["rect"])
                self.assertTrue(old)
                self.assertEqual(old - set(got["named"]), set(), "every stroke the rectangle held is a letter piece, and named")
                for i in old:
                    self.assertTrue(_inside(pm.strokes[i].box, area), "and inside the filed paper")
                self.assertEqual(got["taken_back"], [])


class Crossbars(unittest.TestCase):
    """A crossbar touching a note's stem. SEEN FAILING: the word rule alone (`name_letters`) refuses it ('touches_a_stem') -- the shelved rule's fault."""

    def _check(self, name, back):
        c, pm, sp, got, area = _run(name)
        alone = WI.name_letters(pm, c["rect"], sp, notes=_notes(c))
        for i in back:
            self.assertIn(i, alone["refused"].get("touches_a_stem", []), "the word rule alone gives the crossbar away")
            self.assertNotIn(i, alone["named"])
            self.assertIn(i, got["named"], "the dynamic keeps it")
            self.assertTrue(_inside(pm.strokes[i].box, area), "and its paper holds it")
            self.assertTrue(any(j in got["named"] for j in WI._touching(pm, i) if j not in back), "it touches a letter of the dynamic")
        self.assertEqual(sorted(got["taken_back"]), sorted(back))
        for i in got["named"]:
            self.assertFalse(WI._is_head_stem(pm.strokes[i], sp), "a stem is never named")
        for i in alone["refused"].get("stem", []):
            self.assertNotIn(i, got["named"])
        return got

    def test_ff_crossbar(self):
        self._check("ff_crossbar_p8", [2308])

    def test_pp_crossbars(self):
        got = self._check("pp_crossbar_p8", [3059, 3064])
        self.assertIn(3072, got["refused"]["stem"], "the note's own stem stays the note's")


class RectangleKept(unittest.TestCase):
    def test_no_letter_keeps_the_rectangle_and_says_why(self):
        c, pm, sp, got, area = _run("line_p4")
        self.assertEqual(got["named"], [])
        oi = dict(how="letters_by_ink", page_strokes=got["named"], refused=got["refused"], near=got["near"])
        before, after = {"glyph/x": {"a": 1}}, {}
        new, row, bi = W5.filed_dynamic_area(c["rect"], oi, pm, before, after)
        self.assertEqual(new, [float(v) for v in c["rect"]], "the old rectangle stands")
        self.assertEqual(bi, before, "and so do its boxes: nothing was named, nothing is freed")
        self.assertEqual(row["how"], W5.HOW_KEPT)
        self.assertEqual(row["kept_why"], "staff_line")
        self.assertEqual(row["ocr_rect"], [float(v) for v in c["rect"]])
        self.assertEqual(W5.census_key(row), "word:dynamic_letters:own_ink_rectangle_kept:staff_line")

    def test_letters_named_file_the_tight_bounds_and_keep_the_old_rectangle(self):
        c, pm, sp, got, area = _run("sf_p2")
        oi = dict(how="letters_by_ink", page_strokes=got["named"], refused=got["refused"], near=got["near"], taken_back=got["taken_back"])
        new, row, bi = W5.filed_dynamic_area(c["rect"], oi, pm, {"b": 1}, {"a": 2})
        self.assertEqual(new, area)
        self.assertEqual(row["ocr_rect"], [float(v) for v in c["rect"]])
        self.assertEqual(row["how"], "letters_by_ink")
        self.assertEqual(bi, {"a": 2})
        self.assertEqual(W5.census_key(row), "word:dynamic_letters:own_ink_letters")


if __name__ == "__main__":
    unittest.main()
