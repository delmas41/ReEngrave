"""ROADMAP 2.383 r4 -- why the ink gate removed REAL notes, and the fix, on the REAL rows of Sean's judged marks (flag `OMR_INK_GATE_MORE_DECIDERS`, default OFF).

CAUSE (STAGED ADJUDICATE, `ink_owner._mark_claims`): a read dynamic's or rest's claim was every page stroke its detector BOX touched, and "the head has a stem of its own" was asked of that same
set -- so a note's stem welded to an f's top hook (one page stroke running far past the letter), or a thin / bar-long rest box laid over a note's strokes, "held" the stem and the note became
"a piece of the letter / the rest". Of the 20 Litolff and 7 Brahms notes the first measure lost (by glyph id, the saved 2383-r2 run): 15 were real notes.

THE RULES, as a musician says them.
  * A line stroke is a letter's (or a rest's) own only where most of it stands inside that mark's box; a stem that runs far past the box is the NOTE's.
  * A stem or beam that a read flag or beam also holds, by ink, is the note's whatever stands beside it.
  * A stroke most of which stands outside a letter's box is not the letter's, so a note an f's hook merely clips is never "a piece of the f".
  * A bar-long (multi-bar) rest is a block like a whole rest: head against block is the whole-rest rule's, never this gate's.
  NEVER: a piece of an f or an ff that stands clear of any stem (Sean's 24-tile sheet 2026-12-02, tiles 6, 11); a notehead box on a printed rest's own ink (tile 2; the REST is right).

THE ROWS ARE REAL: `data_ink_gate_2_383_r4.json.gz` (cut by `benchmarks/claim-order-2026-12/r4_fixture_2383.py` from the saved whole-movement records of 2026-12-02 night) and, for the pieces of
an F, `data_ink_gate_2_383_r3.json.gz`. Sean's judged marks here: changes-sheet tile 6 (the head welded to an "ff": `an eighth note`), tile 4 (two half-note heads a third apart), tile 11 (a
quarter rest), 24-tile tiles 6 and 11 (pieces of an F). Marked OURS below (our crop look, not his): the other real notes and the rest twins. Tile 3 and tile 10's own boxes were never lost by the head
gate (the lane report keyed "lost" notes by place; the file kept both, their onsets moved when a note over a printed rest went): they are kept here as notes and pass before and after.
Tile 14 of the 24-tile sheet (the f in "sf", Litolff p13) is not this gate's: no mark read that letter, no claim stands on its ink (asserted below).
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
from tools.omr.tests import test_ink_gate_head_asks_2_383_r3 as R3

FIX = pathlib.Path(__file__).resolve().parent / "data_ink_gate_2_383_r4.json.gz"
_D = {}


def _data():
    if not _D:
        with gzip.open(FIX, "rt") as fh:
            _D.update(json.load(fh))
    return _D


class Ev:
    def __init__(self, plate):
        self.rows_ = [NS(id=o["id"], subject=Subject.from_key(o["subject"]), quantity=o["quantity"], value=o["value"], detail=o.get("detail") or {}) for o in _data()["rows"][plate]["observations"]]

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


def refused(plate, glyph, more=True):
    ev = Ev(plate)
    with mock.patch.dict(os.environ, {IO.ENV_ASKED: "1", IO.ENV_MORE: "1" if more else ""}):
        got = IO.ask(ev, ev.box(glyph), "head")
    return bool(got and got.get("refuse")), got


# (plate, head, how we know it is a real note)
REAL_NOTES = [
    ("litolff", "glyph/13/1/5/8/2", "SEAN, changes tile 6: 'an eighth note' (the head an ff's tail touches; its own stem runs 117 px up to a beam)"),
    ("litolff", "glyph/13/1/5/8/9", "OURS: its neighbour in the same bar, the same ff"),
    ("litolff", "glyph/2/1/9/10/1", "OURS: a real eighth under an f whose box takes in its stem; a flag box holds the stem"),
    ("litolff", "glyph/2/1/2/9/3", "OURS: a quarter whose bottom rows an f's box clips"),
    ("litolff", "glyph/2/1/9/11/3", "SEAN, changes tile 4: 'two half note heads a third apart' (a rest8th box is drawn over them)"),
    ("litolff", "glyph/4/1/1/8/0", "OURS: a quarter beside a thin 'restQuarter' box on its stem"),
    ("litolff", "glyph/13/1/4/8/6", "SEAN, changes tile 3: 'a unison eighth note' (never lost by the head gate)"),
    ("litolff", "glyph/13/0/0/5/2", "SEAN, changes tile 2: the eighth with its flag (never lost by the head gate)"),
    ("litolff", "glyph/2/1/9/10/9", "SEAN, changes tile 10: 'an eighth note' (never lost by the head gate)"),
    ("brahms", "glyph/5/0/13/2/3", "OURS: a quarter by an f's hook"),
    ("brahms", "glyph/2/1/11/5/8", "OURS: a quarter under a 'pp'"),
    ("brahms", "glyph/5/1/13/2/3", "OURS: an eighth"),
    ("brahms", "glyph/5/0/12/7/1", "OURS: a dotted quarter under a thin 'restQuarter' box (an arpeggiato line)"),
    ("brahms", "glyph/5/1/13/2/4", "OURS: an eighth inside a 'restHBar' box"),
]
# a piece of a letter or of a rest that must stay refused
PIECES = [
    ("brahms", "glyph/2/0/0/2/20", "dynamic", "SEAN, 24-tile 6: 'part of an F'"),
    ("brahms", "glyph/5/0/5/0/15", "dynamic", "OURS: the m of an mf"),
    ("litolff", "glyph/13/0/0/5/6", "rest", "OURS: a piece of an eighth rest (twin box); the REST is right (Sean 2026-11-30, tiles 21, 23, 24)"),
    ("litolff", "glyph/13/1/4/8/12", "rest", "OURS: a twin box on a quarter rest"),
    ("litolff", "glyph/13/0/8/6/4", "rest", "SEAN, changes tile 11: 'a quarter note rest'"),
]


class RealNotesStayNotes(unittest.TestCase):
    def test_every_real_note_stays_a_note_ON(self):
        for plate, g, why in REAL_NOTES:
            on, got = refused(plate, g)
            self.assertFalse(on, (g, why, got and {k: got[k] for k in ("owner", "share")}))

    def test_the_gate_as_it_was_refused_them_SEEN_FAILING(self):
        """The same rows through `ink_owner` as r3 left it (the stem asked of the box's whole stroke set, the bar-long rest a rest): the real notes above ARE refused. Reproduced by
        asking with the r4 guards off (`_mark_claims` called as r3 called it)."""
        old = {}
        for plate, g, _w in REAL_NOTES:
            ev = Ev(plate)
            row = ev.box(g)
            gs = next(x for x in ev.rows(Q.GLYPH_STROKES, subject=row.subject))
            pi = gs.detail["page_ink"]
            r3 = (IO._mark_claims(ev, row, pi, "dynamic", "dynamic") + IO._mark_claims(ev, row, pi, "rest", "rest", skip=IO.REST_BLOCKS[:-1], whole_only=True))
            old[g] = bool(r3)
        # r3 claimed ink on every real note that was lost (the 12 of the saved run named in the module doc); the ones never lost (tiles 2, 3, 10) are not claimed by either
        for g in ("glyph/13/1/5/8/2", "glyph/13/1/5/8/9", "glyph/2/1/9/10/1", "glyph/2/1/2/9/3", "glyph/2/1/9/11/3", "glyph/4/1/1/8/0", "glyph/5/0/13/2/3", "glyph/2/1/11/5/8", "glyph/5/0/12/7/1", "glyph/5/1/13/2/4"):
            self.assertTrue(old[g], "SEEN FAILING: r3's claim still held the ink of " + g)
        for g in ("glyph/13/1/4/8/6", "glyph/13/0/0/5/2", "glyph/2/1/9/10/9"):
            self.assertFalse(old[g], g)


class PiecesStayRefused(unittest.TestCase):
    def test_pieces_of_letters_and_rests_stay_refused(self):
        for plate, g, owner, why in PIECES:
            on, got = refused(plate, g)
            self.assertTrue(on, (g, why))
            self.assertEqual(got["owner"], owner, (g, why))

    def test_the_24_tile_pieces_of_an_F_of_r3_still_refused(self):
        self.assertTrue(R3.refused("litolff", "glyph/13/0/7/10/7")[0])
        self.assertTrue(R3.refused("brahms", "glyph/2/0/0/2/20")[0])

    def test_tile_14_is_the_letters_never_read_no_claim_stands_on_its_ink(self):
        """Litolff p13 glyph/13/0/7/14/13 (the f of 'sf'): not refused, and no dynamic / word / rest claim row stands on its ink -- the gate has nothing to ask (a reader gap, not this gate's)."""
        on, got = R3.refused("litolff", "glyph/13/0/7/14/13")
        self.assertFalse(on)
        self.assertFalse(got)


class TheStrokeShare(unittest.TestCase):
    def test_share(self):
        e = [1, 10, 0, 0.0, 0.0, 10.0, 20.0]
        self.assertEqual(IO.stroke_share_in_box(e, [0, 0, 10, 20], 0), 1.0)
        self.assertAlmostEqual(IO.stroke_share_in_box(e, [0, 16, 10, 40], 0), 0.2)
        self.assertEqual(IO.stroke_share_in_box(e, [50, 50, 60, 60], 0), 0.0)


if __name__ == "__main__":
    unittest.main()
