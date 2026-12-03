"""ROADMAP 2.392 -- A PRINTED DYNAMIC HOLDS EVERY LETTER OF ITS OWN INK (flag `OMR_DYNAMIC_CLAIMS_EVERY_LETTER`, default OFF; STAGED GATHER).

THE RULE, as a musician says it: a dynamic is its letters; each letter's ink, as far as it stays a letter stroke, is the dynamic's. NEVER the ink of a notehead that has a stem of its
own, a stem, a flag, a beam, a staff line (Sean 2026-12-02: where a dynamic touches a note, the touching ink is the note's; the dynamic is still read).

CONTROLS FROM THE REAL MARKS (fixture `data_dynamic_ink_2_392.json.gz`, cut by `benchmarks/dynamic-claims-every-letter-2026-12/make_fixture.py` from the saved 20261202-night pages:
the page strokes the map recorded, the detector boxes, the detector's dynamic letters, the page's own binary raster). Each control is SEEN FAILING first: the test runs the OLD rule
(`hairpin_reach.word_area_sparing_heads` on the same real pixels and boxes -- what `gather._file_sparing` did) and requires it to claim nothing of the hook.
  l13_f_tile11   Litolff p13, Sean's sheet 2.384 tile 11 (glyph/13/0/7/10/7): "a part of an F". The detector's f box stops at the stem; the hook stands past it and a false
                 notehead box (conf 0.34, no stem) sits on it: the whole f was spared, nobody claimed it, the notehead reader wrote the hook as a note.
  b2_ff_tile6    Brahms p2, the same sheet's tile 6 (glyph/2/0/0/2/20): "part of an F" -- the hooks of an ff.
  l13_notes      real stemmed noteheads (half and quarter, conf 0.51 / 0.73, not refused) whose boxes lie on the foot of an f: they stay the note's.
  l13_tile3      Litolff p13, Sean's ink-gate tile 3 (glyph/13/1/4/8/6): "a unison eighth note" -- notes stand above an ff and f's, their stems reaching the letters.
"""
from __future__ import annotations

import base64
import gzip
import json
import os
import pathlib
import unittest
from types import SimpleNamespace as NS
from unittest import mock

import numpy as np

from tools.omr.staged import dynamic_ink as DI
from tools.omr.staged import gather as G
from tools.omr.staged import hairpin_reach as HR
from tools.omr.staged import record as R
from tools.omr.staged import word_ink as WI
from tools.omr.staged.record import Log, Q, READERS
from tools.omr.tests.test_dynamic_own_ink_2_301 import PAD, _Cell, _Det, _Staff
from tools.omr.tests.test_staged_duration import _staff_space

FIX = pathlib.Path(__file__).with_name("data_dynamic_ink_2_392.json.gz")
with gzip.open(FIX, "rt") as _fh:
    CASES = json.load(_fh)


def _bits(s, shape):
    return np.unpackbits(np.frombuffer(base64.b64decode(s), np.uint8))[:int(shape[0]) * int(shape[1])].reshape(shape).astype(bool)


def _pm(c, shift=(0, 0)):
    """A stand-in page map of the window: the recorded strokes (local ids; `c["ordinals"]` gives the page's own) with ink masks cut from the real raster."""
    sx, sy = shift
    strokes, masks = [], []
    for d in c["strokes"]:
        bx, by, bw, bh = d["box"]
        strokes.append(NS(kind=d["kind"], box=(bx + sx, by + sy, bw, bh), length_sp=d["length_sp"], thickness_sp=d["thickness_sp"], end_steps=tuple(d["end_steps"]),
                          touches=[tuple(t) for t in d["touches"]]))
        masks.append((_bits(d["mask"], d["shape"]), int(round(d["mx"] + sx * c["scale"])), int(round(d["my"] + sy * c["scale"]))))
    return NS(strokes=strokes, masks=masks, scale=c["scale"], sp=c["sp"])


def _ord(c, ids):
    return sorted(c["ordinals"][i] for i in ids)


def _notes(c):
    return [(b["cls"], b["box"]) for b in c["boxes"] if b["cls"].startswith(WI.SPARES)]


def _canvas(c):
    x0, y0, x1, y1 = c["window"]
    ink = _bits(c["ink"], c["ink_shape"])
    img = np.full((y1 - y0 + 2 * PAD, x1 - x0), 255, np.uint8)
    img[PAD:PAD + ink.shape[0]][ink] = 0
    return img


def _old_rule(c, rect):
    """What `gather._file_sparing` filed before: the rectangle's ink components, less every one that lies in or touches a note-family box (the real pixels, the real boxes)."""
    x0, y0, x1, y1 = c["window"]
    page = np.full((y1, x1), 255, np.uint8)
    page[y0:y1, x0:x1] = np.where(_bits(c["ink"], c["ink_shape"]), 0, 255)
    spares = [b["box"] for b in c["boxes"] if b["cls"].startswith(G.DYNAMIC_SPARES)]
    return HR.word_area_sparing_heads(page, rect, spares, c["sp"])[0]


def _name(name, rect, flag=True):
    c = CASES[name]
    fn = DI.name_letters if flag else WI.name_letters
    return c, fn(_pm(c), rect, c["sp"], notes=_notes(c))


L11 = [1923.4, 1523.6, 1958.2, 1566.5]          # the detector's f (glyph/13/0/7/10/1) of Sean's tile 11
B6 = [2694.0, 635.0, 2782.0, 698.0]             # the detector's two f of the Brahms ff (glyph/2/0/0/2/7 and /8)


class TestTheHookOfAnFIsTheLetters(unittest.TestCase):
    def test_litolff_p13_tile11_the_old_rule_claimed_nothing_of_the_f(self):
        c = CASES["l13_f_tile11"]
        self.assertEqual(_old_rule(c, L11), [], "CONTROL: every ink component of the f lies in or touches a note-family box, so main claimed no ink of it (census all_ink_on_a_mark)")

    def test_litolff_p13_tile11_the_hook_is_the_letters(self):
        c, got = _name("l13_f_tile11", L11)
        named = _ord(c, got["named"])
        for hook in (3379, 3395):           # the stroke the false head's box sits on, and the crest that touches it past the detector's box
            self.assertIn(hook, named)
        self.assertEqual(_ord(c, got["connected"]), [3395])
        self.assertEqual(got["refused"], {})
        self.assertNotIn(3395, _ord(c, _name("l13_f_tile11", L11, flag=False)[1]["named"]), "the letters-by-rectangle rule left the crest")

    def test_brahms_p2_tile6_the_hooks_of_the_ff_are_the_letters(self):
        c = CASES["b2_ff_tile6"]
        self.assertEqual(_old_rule(c, B6), [], "CONTROL")
        c, got = _name("b2_ff_tile6", B6)
        named = _ord(c, got["named"])
        for hook in (2325, 2399):           # the two pieces under Sean's tile-6 box (a false head at 0.31)
            self.assertIn(hook, named)
        self.assertNotIn(2423, named)       # the tie/beam below the letters is bigger than a letter
        self.assertIn(2423, [c["ordinals"][i] for i in got["refused"].get("bigger_than_a_letter", [])])


class TestARealNoteStaysTheNotes(unittest.TestCase):
    def test_stemmed_notes_on_the_foot_of_an_f_are_never_named(self):
        # the half note (glyph/13/0/9/14/4, conf 0.51) and the quarter beside it, each with its stem, stand on the foot of an `sf`: their heads (4270, 4363) and stems (4265, 4433) stay theirs
        for rect in ([2382.0, 1769.0, 2424.0, 1817.0], [2381.0, 1788.0, 2395.0, 1802.0]):
            c, got = _name("l13_notes", rect)
            named = set(_ord(c, got["named"]))
            self.assertFalse(named & {4270, 4363, 4265, 4433}, rect)
        c, got = _name("l13_notes", [2382.0, 1769.0, 2424.0, 1817.0])
        self.assertEqual(sorted(c["ordinals"][i] for i in got["refused"]["notehead_with_a_stem"]), [4270, 4363], "CONTROL: the two real stemmed heads are on the letter's ink")

    def test_tile3_the_unison_eighth_and_its_neighbours_stay_notes_under_the_ff_and_f(self):
        # Sean's ink-gate tile 3: notes stand above the f's; their stems run to the letters. Neither the stems nor the heads on them are named by any of the letters' runs.
        c = CASES["l13_tile3"]
        pm = _pm(c)
        stems = {i for i, s in enumerate(c["strokes"]) if s["kind"] == "vertical" and s["length_sp"] >= 2.4 and 2730 <= s["box"][1] <= 2745}
        self.assertTrue(stems, "CONTROL: the real note stems above the f's")
        for rect in ([1557.0, 2775.0, 1623.0, 2831.0], [1560.0, 2644.0, 1624.0, 2693.0], [1557.0, 2783.0, 1606.0, 2831.0]):
            got = DI.name_letters(pm, rect, c["sp"], notes=_notes(c))
            self.assertFalse(stems & set(got["named"]), rect)
            heads = {i for i, s in enumerate(c["strokes"]) if 2736 <= s["box"][1] <= 2740 and s["box"][3] >= 20 and s["kind"] == "blob"}
            self.assertTrue(heads, "CONTROL: the real heads")
            self.assertFalse(heads & set(got["named"]), rect)


class TestTheClaimIsFiledByInk(unittest.TestCase):
    """Through `gather_page_claims` on the real window: OFF the f is nobody's, ON it is the dynamic's and the claim names its hook."""
    BASE = {"OMR_CLAIMED_REGISTER": "1", "OMR_CLAIM_WORDS_FIRST": "1", "OMR_CLAIM_BRACKETS_FIRST": "0", "OMR_PAGE_LEDGER_OWNS": "1", "OMR_DYNAMIC_OWN_CLAIM": "1", "OMR_WORD_OWN_INK": "1"}

    def _claims(self, flag):
        c = CASES["l13_f_tile11"]
        x0, y0, x1, y1 = c["window"]
        sp = c["sp"]
        sh = (-x0, PAD - y0)
        shb = lambda b: [float(b[0]) + sh[0], float(b[1]) + sh[1], float(b[2]) + sh[0], float(b[3]) + sh[1]]
        img = _canvas(c)
        h, w = img.shape
        bottom = 1542.0 + sh[1]
        top = [bottom - sp * (4 - i) - 4 * sp - 40 for i in range(5)]
        pws = type("PWS", (), {})()
        pws.page = type("P", (), {"page_index": 0, "binary": img})()
        pws.staves = [_Staff(0, [bottom - sp * k for k in (4, 3, 2, 1, 0)], sp), _Staff(1, [bottom + 120.0 + sp * i for i in range(5)], sp)]
        del top
        cells = [_Cell(0, 0, (0, 0, w, PAD + 70)), _Cell(1, 0, (0, PAD + 70, w, h))]
        log = Log()
        _staff_space(log, sp)
        dets, gi_of = [], {}
        for b in c["boxes"]:
            bb = shb(b["box"])
            gi_of[b["key"]] = len(dets)
            dets.append(_Det(b["cls"], bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]))
        for lt in c["letters"]:
            if lt["key"] != "glyph/13/0/7/10/1":
                continue
            g = R.glyph(0, 0, 0, 0, gi_of[lt["key"]])
            log.observe(g, Q.DYNAMIC_LETTER, "dynamicF", reader=READERS.DETECTOR, frame="cell:0", letter=lt["letter"], bbox_page_px=shb(lt["box"]), staff_spacing_px=sp)
            log.observe(g, Q.DYNAMIC_LETTER_NEIGHBOURS, c["neighbours"].get(lt["key"], {"left": False, "right": False, "left_spaces": None, "right_spaces": None}),
                        reader=READERS.CV_LETTER_NEIGHBOURS, frame="page")
        env = dict(self.BASE)
        if flag:
            env[DI.ENV] = "1"
        with mock.patch.dict(os.environ, env):
            G.gather_page_claims(log, pws, cells, {0: (0, 0), 1: (0, 1)}, {R.cell(0, 0, 0, 0).to_key(): dets}, page_map=_pm(c, sh))
        return c, [r for r in log.rows(Q.CLAIMED_AREA, R.system(0, 0)) if r.detail.get("source") == "dynamic_letters"]

    def test_off_nobody_claims_the_f_and_on_the_dynamic_holds_its_hook(self):
        _c, off = self._claims(False)
        self.assertEqual(off, [], "CONTROL: with the flag OFF the f is claimed by nobody (all ink on a note box)")
        c, on = self._claims(True)
        self.assertEqual(len(on), 1)
        oi = on[0].detail["own_ink"]
        self.assertEqual(oi["how"], "letters_by_ink")
        local = {o: i for i, o in enumerate(c["ordinals"])}
        self.assertIn(local[3379], oi["page_strokes"])
        self.assertIn(local[3395], oi["connected"])
        # the claim's rectangle is the letters' own bounds: it reaches the hook past the detector's box (right edge 1958.2 -> 1968)
        x0 = c["window"][0]
        self.assertGreaterEqual(on[0].value[2] + x0, 1967.0)

    def test_the_flag_is_off_unless_set(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(DI.ENV, None)
            self.assertFalse(DI.enabled())
        for v in ("1", "true", "on", "yes"):
            with mock.patch.dict(os.environ, {DI.ENV: v}):
                self.assertTrue(DI.enabled())


if __name__ == "__main__":
    unittest.main()
