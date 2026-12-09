"""ROADMAP 2.401 -- a dynamic never takes a notehead it touches (flag `OMR_STEM_PAST_THE_LETTER_IS_THE_NOTES`, default ON), on the REAL rows of the 20261208-night records
(`data_dynamic_head_2_401.json.gz`, cut by `benchmarks/dynamic-notehead-2026-12/fixture_2401.py`).

CAUSE (STAGED ADJUDICATE, `ink_owner._mark_claims`, 2.383 r4's "a line stroke is the letter's where MOST (0.5) of it stands inside the letter's box"): Litolff p5 `glyph/5/0/8/13/7`, a real black head
(the page head reader's oval, `clear`) with its own stem up its right side. A wide, low-score dynamicF box (/15, 0.28) laid over the big f of the staff above AND that stem holds 0.75 of the stem's extent,
so the stem counts as the letter's, the guard "the head has a stem the letter does not hold" never fires, and the box takes the head's ink (owner `dynamic`, share 1.0).
RULE, as a musician says it: a letter's own stem is wholly inside the letter's box; a stem that runs out of it is the note's, and a letter does not hold a head whose stem it does not hold.
NEVER the hook of an f with no head in it: its f stem stands wholly inside the f's box (p7 `7/0/7/9/2`, p13 `13/0/7/10/7`).
"""
import gzip
import json
import os
import pathlib
import unittest
from types import SimpleNamespace as NS
from unittest import mock

from tools.omr.staged import ink_owner as IO
from tools.omr.staged.record import Q, Scope, Subject

FIX = pathlib.Path(__file__).resolve().parent / "data_dynamic_head_2_401.json.gz"
_D = {}

REAL = [("litolff", "glyph/5/0/8/13/7", "a real black head with its own stem up its right side, right of a big f (the by-cause check; page head reader's oval clear)")]
HOOKS = [("litolff", "glyph/7/0/7/9/2", "the top of an f, its stem hanging from the hook (p7)"),
         ("litolff", "glyph/13/0/7/10/7", "the top of an f, its stem below the hook (p13)")]


def _data():
    if not _D:
        with gzip.open(FIX, "rt") as fh:
            _D.update(json.load(fh))
    return _D


class Ev:
    def __init__(self, plate):
        self.rows_ = [NS(id=o["id"], subject=Subject.from_key(o["subject"]), quantity=o["quantity"], value=o["value"], detail=o.get("detail") or {}) for o in _data()["rows"][plate]]

    def rows(self, q, scope=None, subject=None):
        out = [r for r in self.rows_ if r.quantity == q]
        if subject is None:
            return out
        if scope == Scope.SELF_AND_ANCESTORS:
            keep = {subject} | set(subject.ancestors())
            return [r for r in out if r.subject in keep]
        if scope == Scope.SELF_AND_DESCENDANTS:
            return [r for r in out if subject.contains(r.subject)]
        return [r for r in out if r.subject == subject]

    def box(self, glyph):
        k = Subject.from_key(glyph)
        return next(r for r in self.rows_ if r.quantity == Q.GLYPH_BOX and r.subject == k)


def ask(plate, glyph, on):
    ev = Ev(plate)
    env = {IO.ENV_ASKED: "1", IO.ENV_MORE: "1", IO.ENV_NAMED: "1", IO.ENV_STEM_PAST: "1" if on else ""}
    with mock.patch.dict(os.environ, env):
        return IO.ask(ev, ev.box(glyph), "head")


class TheRealHeadStaysANote(unittest.TestCase):
    def test_flag_off_the_dynamic_takes_it_SEEN_FAILING(self):
        for plate, g, why in REAL:
            got = ask(plate, g, False)
            self.assertTrue(got and got["refuse"], (g, why, got))
            self.assertEqual(got["owner"], "dynamic")
            self.assertEqual(got["share"], 1.0)

    def test_flag_on_it_stays_a_note(self):
        for plate, g, why in REAL:
            got = ask(plate, g, True)
            self.assertFalse(got and got.get("refuse"), (g, why, got))

    def test_the_cause_is_the_stem_not_the_head(self):
        ev = Ev("litolff")
        row = ev.box("glyph/5/0/8/13/7")
        pi = next(r.detail["page_ink"] for r in ev.rows(Q.GLYPH_STROKES, subject=row.subject))
        stem = next(e for e in pi if e[2])
        boxes = [r for r in ev.rows(Q.GLYPH_BOX) if str(r.value[0]).startswith("dynamic")]
        shares = [IO.stroke_share_in_box(stem, r.detail["bbox_page_px"]) for r in boxes]
        self.assertTrue(any(0.5 <= s < IO.LETTER_STEM_WHOLLY for s in shares), shares)        # held at 0.5, not at 0.8


class TheHookOfAnFStaysRefused(unittest.TestCase):
    def test_off_and_on(self):
        for plate, g, why in HOOKS:
            for on in (False, True):
                got = ask(plate, g, on)
                self.assertTrue(got and got["refuse"], (g, why, on, got))
                self.assertEqual(got["owner"], "dynamic", (g, on))


class FlagDefaultsOn(unittest.TestCase):
    def test_default(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(IO.ENV_STEM_PAST, None)
            self.assertTrue(IO.stem_past_the_letter_enabled())
        for off in ("0", "", "false", "no", "off"):
            with mock.patch.dict(os.environ, {IO.ENV_STEM_PAST: off}):
                self.assertFalse(IO.stem_past_the_letter_enabled(), off)
        with mock.patch.dict(os.environ, {IO.ENV_STEM_PAST: "1"}):
            self.assertTrue(IO.stem_past_the_letter_enabled())


class EveryOldRealNoteAndPieceStandsWithTheFlagOn(unittest.TestCase):
    """The 2.383 r4 / r7 controls (Sean's judged real notes and pieces of an F), with the new flag ON."""

    def test_r4_real_notes_and_pieces(self):
        from tools.omr.tests import test_ink_gate_r4_2_383 as R4
        with mock.patch.dict(os.environ, {IO.ENV_STEM_PAST: "1"}):
            for plate, g, why in R4.REAL_NOTES:
                on, got = R4.refused(plate, g)
                self.assertFalse(on, (g, why))
            for plate, g, owner, why in R4.PIECES:
                on, got = R4.refused(plate, g)
                self.assertTrue(on, (g, why))
                self.assertEqual(got["owner"], owner, (g, why))


if __name__ == "__main__":
    unittest.main()
