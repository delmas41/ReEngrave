"""ROADMAP 2.378 stage 5b -- where a word's or dynamic's ink runs into a note, the touching ink is the note's (flag `OMR_WORD_YIELDS_TOUCH`, default OFF).

THE RULE (Sean 2026-12-02, DECISIONS "words touching notes"): "Where a word's or dynamic's ink runs into a notehead, stem, beam or flag, the touching ink is the note's; the word
gives it up. The word is still read and written, from its shape and the letters that stand clear." NEVER a reason to drop the word. NEVER a slur or tie crossing (that stays both
marks').

Every control is cut from the REAL pixels of marks Sean looked at on `out/print/word-touches-note/touching-1.png` / `touching-2.png`
(`benchmarks/claim-order-2026-12/stage5b_fixtures.py` -> `data_word_yields_touch_2_378_s5b.npz`; the case table is `benchmarks/claim-order-2026-12/stage5b/cases.json`, the tile
numbers are the sheets' own):
  gives up   a dynamic's `f` crossbar and hook run into a stem (Litolff p2 tiles 2 and 17, p13 tiles 8 and 21, p3 tile 10); the `l` of `molto` runs into a beam (Brahms p8); the edge
             of a notehead the OCR rectangle of `P Cres` runs over (Litolff p9) and the `o` of `poco a p` that touches a head (Brahms p15)
  stands clear   `arco` (Brahms p3), `legato` (Brahms p21), the `cr` of `cresc.` (Litolff p2, Sean's claim tile 2.288 r1 #10), `Cresc.` under a slur with a beam box over it (Brahms p2
             tile 18), `Cresc` over a head with a hairline seam through it (Brahms p5 tile 3)

Each is SEEN FAILING first: `S5B_RULE_DISABLED=1 python3 -m pytest tools/omr/tests/test_word_yields_touch_2_378_s5b.py` plants the fault (a stroke is never a note part's touch) and
the give-up controls fail; `TestEachControlCanFail` does the same inside the suite.
"""
import json
import os
import pathlib
import unittest
from contextlib import contextmanager
from types import SimpleNamespace as NS
from unittest import mock

import numpy as np

from tools.omr.staged import word_ink as WI

FIX = pathlib.Path(__file__).resolve().parent / "data_word_yields_touch_2_378_s5b.npz"
_STORE = {}
_DISABLED = os.environ.get("S5B_RULE_DISABLED") == "1"


def _meta():
    if not _STORE:
        z = np.load(FIX)
        _STORE["z"] = {k: z[k] for k in z.files}
        _STORE["meta"] = json.loads(bytes(_STORE["z"]["meta"]))
    return _STORE["meta"]


def _pm(name):
    """A stand-in page map for the window: every stroke id of the page is present (the window's real ones, the rest empty placeholders), so ids are the page's own."""
    c = _meta()[name]
    n = int(c["n_strokes"])
    far = NS(kind="blob", box=(-1e6, -1e6, 0.0, 0.0), length_sp=0.0, thickness_sp=0.0, sagitta_sp=None, end_steps=(0.0, 0.0), touches=[])
    strokes = [far] * n
    masks = [(np.zeros((0, 0), bool), 0, 0)] * n
    for d in c["strokes"]:
        i = int(d["i"])
        strokes[i] = NS(kind=d["kind"], box=tuple(d["box"]), length_sp=d["length_sp"], thickness_sp=d["thickness_sp"], sagitta_sp=d["sagitta_sp"], end_steps=tuple(d["end_steps"]),
                        touches=[tuple(t) for t in d["touches"]])
        shape = d["shape"]
        bits = np.unpackbits(_STORE["z"]["%s__m%d" % (name, i)])[:shape[0] * shape[1]].reshape(shape).astype(bool)
        masks[i] = (bits, d["mx"], d["my"])
    return NS(strokes=strokes, masks=masks, scale=c["scale"], sp=c["sp"])


def _parts(name):
    return [(n, b) for n, b in _meta()[name]["parts"]]


def _notes(name):
    return [(n, b) for n, b in _meta()[name]["notes"]]


@contextmanager
def _rule_disabled():
    """The planted fault: no stroke's ink is ever taken to touch a note part."""
    with mock.patch.object(WI, "_touches_a_note_part", lambda *a, **k: None):
        yield


def setUpModule():
    if _DISABLED:
        p = mock.patch.object(WI, "_touches_a_note_part", lambda *a, **k: None)
        p.start()
        unittest.addModuleCleanup(p.stop)


def _word(name, parts="on"):
    c = _meta()[name]
    pm = _pm(name)
    return WI.name_letters(pm, c["rect"], c["sp"], notes=_notes(name), held_rects=c["held"], held_strokes={}, clip_right=None,
                           note_parts=_parts(name) if parts == "on" else None)


def _dynamic(name):
    c = _meta()[name]
    return WI.yield_touch(_pm(name), c["rect"], c["sp"], _parts(name))


GIVES_UP_DYNAMICS = [k for k, v in (json.loads(bytes(np.load(FIX)["meta"])) if FIX.exists() else {}).items() if v["kind"] == "dynamic"]


class TheSwitch(unittest.TestCase):
    def test_the_flag_is_off_unless_asked_and_off_adds_no_field(self):
        old = os.environ.pop(WI.ENV_YIELD, None)
        try:
            self.assertFalse(WI.yields_enabled())
            for v in ("", "0", "off", "false", "no"):
                os.environ[WI.ENV_YIELD] = v
                self.assertFalse(WI.yields_enabled(), v)
            for v in ("1", "true", "yes", "on"):
                os.environ[WI.ENV_YIELD] = v
                self.assertTrue(WI.yields_enabled(), v)
        finally:
            os.environ.pop(WI.ENV_YIELD, None)
            if old is not None:
                os.environ[WI.ENV_YIELD] = old
        off = _word("word_beam_brahms8", parts="off")
        self.assertNotIn("yielded", off)                                      # no note parts handed in: no key, no refusal word
        self.assertFalse([k for k in off["refused"] if k.startswith("yields_to")])

    def test_the_settle_leaves_out_only_what_a_row_says_the_word_gave_up(self):
        from tools.omr.staged.adjudicators import stroke_owner as SOA
        from tools.omr.staged.record import STROKE_GLYPH_BASE, Q
        rows = [NS(subject=NS(glyph=STROKE_GLYPH_BASE + o), value="blob", detail={"page_stroke": [pid, 1.0, 1.0], "cut": ""}) for o, pid in ((3, 7), (4, 7), (5, 8))]
        ev = NS(rows=lambda q, **kw: rows if q == Q.STROKE else [])
        self.assertEqual(SOA._word_yield_cell_strokes(ev, None, {}), ())                                # no `yield_touch`: nothing given up (flag OFF)
        self.assertEqual(SOA._word_yield_cell_strokes(ev, None, {"yield_touch": {"page_strokes": []}}), ())
        self.assertEqual(SOA._word_yield_cell_strokes(ev, None, {"yield_touch": {"page_strokes": [7]}}), (3, 4))


class WhereAWordsInkRunsIntoANoteTheTouchingInkIsTheNotes(unittest.TestCase):
    """The give-up controls: real marks Sean looked at, a dynamic's tail running into a stem and a `C` running into a head."""

    def test_a_dynamics_f_that_runs_into_a_stem_gives_the_touching_strokes_to_the_stem(self):
        for name in GIVES_UP_DYNAMICS:
            c = _meta()[name]
            if not c["gave"]:
                continue
            with self.subTest(name, tile=c["tile"]):
                got = _dynamic(name)
                self.assertEqual(sorted(got["page_strokes"]), sorted(c["gave"]))
                self.assertEqual({y[1] for y in got["yielded"]}, {c["to"]})                 # to a stem, said in the row
                self.assertTrue(all(y[3] >= WI.YIELD_MIN_CONTACT_SPACES for y in got["yielded"]))      # with the contact it came by

    def test_a_word_whose_letter_runs_into_a_beam_or_a_head_gives_that_stroke_and_keeps_the_rest(self):
        for name in ("word_beam_brahms8", "word_head_litolff9", "word_head_brahms15"):
            c = _meta()[name]
            with self.subTest(name):
                off, on = _word(name, parts="off"), _word(name)
                gave = sorted(set(off["named"]) - set(on["named"]))
                self.assertEqual(gave, sorted(c["gave"]))
                self.assertIn("yields_to_a_%s" % c["to"], on["refused"])
                self.assertTrue(all(y[1] in (c["to"], "chain") for y in on["yielded"]))
                # the word is still read: the letters that stand clear are named as before, and what it gave up is a subset of what it held
                self.assertTrue(set(on["named"]) <= set(off["named"]))
                self.assertTrue(on["named"])
                self.assertEqual(sorted(y[0] for y in on["yielded"]), sorted(c["gave"]))              # the row says exactly what it gave up

    def test_the_given_up_strokes_are_the_notes_by_ink_not_by_box(self):
        # a given-up stroke touches the note part's own ink (a contact in spaces) -- never merely lies inside a box
        for name in ("f_stem_lit2_a", "f_stem_lit13"):
            pm = _pm(name)
            self.assertTrue(_dynamic(name)["yielded"], name)
            for i, kind, j, contact in _dynamic(name)["yielded"]:
                self.assertTrue(any(int(k) == j and cc >= WI.YIELD_MIN_CONTACT_SPACES for k, cc in pm.strokes[i].touches)
                                or any(int(k) == i and cc >= WI.YIELD_MIN_CONTACT_SPACES for k, cc in pm.strokes[j].touches), (name, i, j))
                self.assertEqual(WI.note_part_kind(pm, j, _parts(name), _meta()[name]["sp"]), kind)


class AWordStandingClearKeepsAllItsInk(unittest.TestCase):
    def test_a_word_with_no_ink_on_a_note_gives_up_nothing(self):
        for name in ("clear_arco_brahms3", "clear_legato_brahms21", "clear_cr_cresc_lit2", "clear_cresc_seam_brahms5"):
            with self.subTest(name):
                off, on = _word(name, parts="off"), _word(name)
                self.assertEqual(on["named"], off["named"])
                self.assertEqual(on["yielded"], [])
                self.assertTrue(on["named"])

    @unittest.skipIf(_DISABLED, "the whole module is already running with the rule disabled")
    def test_a_hairline_seam_through_a_head_is_not_a_head(self):
        # Brahms p5 tile 3: the page map cut a 0.06 sp seam through a head and the `C` of `Cresc`; the seam stood in a head box with most of its ink and the `C` gave way to it
        name = "clear_cresc_seam_brahms5"
        pm = _pm(name)
        seam = pm.strokes[3022]
        self.assertLess(seam.thickness_sp, WI.HEAD_MIN_THICK_SPACES)
        self.assertIsNone(WI.note_part_kind(pm, 3022, _parts(name), _meta()[name]["sp"]))
        with mock.patch.object(WI, "HEAD_MIN_THICK_SPACES", 0.0):                      # the fault: any stroke in a head box is a head
            self.assertTrue(_word(name)["yielded"])

    def test_the_cr_of_cresc_that_sean_judged_still_holds_all_its_letters(self):
        # claim tile 2.288 r1 #10 (Litolff p2): the `cr` strokes the word's claim names stay named with the rule on
        on = _word("clear_cr_cresc_lit2")
        self.assertTrue(set(_meta()["clear_cr_cresc_lit2"]["keeps"]) <= set(on["named"]))

    def test_a_slur_under_a_word_is_never_a_note_part_even_with_a_beam_box_over_it(self):
        # Brahms p2 tile 18: the detector's beam box runs over the slur AND the letters of `Cresc.`; the slur bows 0.8 sp, the letters are no beam. Both stay out of the note's hands.
        name = "clear_cresc_under_slur_brahms2"
        pm = _pm(name)
        sp = _meta()[name]["sp"]
        self.assertTrue(any(n == "beam" for n, _b in _parts(name)))                       # the real control: the false beam box is there
        slur = [i for i, st in enumerate(pm.strokes) if st.kind == "horizontal" and st.length_sp > 10.0 and (st.sagitta_sp or 0.0) > WI.BEAM_MAX_BOW_SPACES]
        self.assertTrue(slur)
        for i in slur:
            self.assertIsNone(WI.note_part_kind(pm, i, _parts(name), sp))
        off, on = _word(name, parts="off"), _word(name)
        self.assertEqual(on["named"], off["named"])
        self.assertEqual(on["yielded"], [])


class TestEachControlCanFail(unittest.TestCase):
    """With the rule planted off, every give-up control above would fail: this shows the same outcome flipping, inside the suite."""

    @unittest.skipIf(_DISABLED, "the whole module is already running with the rule disabled")
    def test_with_the_rule_disabled_nothing_is_given_up(self):
        with _rule_disabled():
            for name in GIVES_UP_DYNAMICS:
                if _meta()[name]["gave"]:
                    self.assertEqual(_dynamic(name)["page_strokes"], [], name)
            on = _word("word_beam_brahms8")
            off = _word("word_beam_brahms8", parts="off")
            self.assertEqual(on["named"], off["named"])

    @unittest.skipIf(_DISABLED, "the whole module is already running with the rule disabled")
    def test_with_a_box_alone_calling_a_stroke_a_note_the_word_under_a_slur_loses_its_letters(self):
        # the OTHER fault: a detector box said to be enough (the first version). Brahms p2 `Cresc.`: the beam box over the slur and the letters turns the letters into "beams"
        # and the word gives up six strokes -- so the control above (`...never_a_note_part_even_with_a_beam_box_over_it`) can fail too
        name = "clear_cresc_under_slur_brahms2"
        with mock.patch.object(WI, "note_part_kind", lambda pm, j, parts, sp, memo=None: WI._box_kind(pm, j, parts, sp)):
            on, off = _word(name), _word(name, parts="off")
        self.assertTrue(on["yielded"])
        self.assertLess(len(on["named"]), len(off["named"]))


if __name__ == "__main__":
    unittest.main()
