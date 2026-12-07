"""ROADMAP 2.383 r3 -- the head asks the gate about a read dynamic's ink and a read rest's ink (flag `OMR_INK_GATE_MORE_DECIDERS`, default OFF), on the REAL rows of Sean's judged marks.

THE RULES, as a musician says them.
  * A piece of a dynamic letter that stands clear of any note is never a notehead; a real note a letter's tail touches stays a note.
  * A piece of a rest's stroke that stands clear of any stem is never a notehead (the rest is still written as a rest). NEVER a whole or half rest block (head against block is the whole-rest
    shape rule's: Sean 2026-11-30, tiles 21, 23, 24, the REST is right and a twin head's claim the false one), never a rest the page-wide pass did not read.

THE ROWS ARE REAL: `data_ink_gate_2_383_r3.json.gz` holds, for the cells of Sean's 24-tile sheet (2026-12-02) and of the stem lane's twelve "short upright piece" heads, the rows the pipeline
filed on the saved whole-movement records (`beethoven5-litolff-mvt1-whole-20261202-night`, `brahms1-breitkopf-mvt1-whole-20261130-night`): each box, the page map's ink under it (`page_ink`),
the page-wide pass's `page_mark`, the page claims. Cut by `benchmarks/claim-order-2026-12/r3_fixture_2383.py`. The ink gate is run on them as the decider runs it (`ink_owner.ask`).
Sean's judged marks here: tiles 2 (rest piece), 6, 11 (pieces of an F) and the keep-notes 7, 9, 12, 16, 17. NOT real pixels of a judged mark: tile 14 (no dynamic box was drawn on it).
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

FIX = pathlib.Path(__file__).resolve().parent / "data_ink_gate_2_383_r3.json.gz"
_D = {}


def _data():
    if not _D:
        with gzip.open(FIX, "rt") as fh:
            _D.update(json.load(fh))
    return _D


class RealEvidence:
    """`ev.rows` over the rows of one plate's fixture (the real rows; nothing is made up)."""

    def __init__(self, plate):
        self.rows_ = []
        for o in _data()["rows"][plate]["observations"]:
            self.rows_.append(NS(id=o["id"], subject=Subject.from_key(o["subject"]), quantity=o["quantity"], value=o["value"], detail=o.get("detail") or {}))
        self.verdicts_ = {v["subject"]: v for v in _data()["rows"][plate]["verdicts"]}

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


def asked(plate, glyph, more=True):
    ev = RealEvidence(plate)
    env = {IO.ENV_ASKED: "1", IO.ENV_MORE: "1" if more else ""}
    with mock.patch.dict(os.environ, env):
        return IO.ask(ev, ev.box(glyph), "head")


def refused(plate, glyph, more=True):
    got = asked(plate, glyph, more)
    return bool(got and got.get("refuse")), got


class TheHeadAsksTheLettersInk(unittest.TestCase):
    def test_tile_11_a_piece_of_an_f_is_refused_by_the_dynamic_and_OFF_it_was_not(self):
        off, _ = refused("litolff", "glyph/13/0/7/10/7", more=False)
        on, got = refused("litolff", "glyph/13/0/7/10/7")
        self.assertFalse(off, "SEEN FAILING: the gate as it was lets this piece of an F be a notehead")
        self.assertTrue(on)
        self.assertEqual(got["owner"], "dynamic")

    def test_tile_6_a_piece_of_an_ff_is_refused_by_the_dynamic_and_OFF_it_was_not(self):
        off, _ = refused("brahms", "glyph/2/0/0/2/20", more=False)
        on, got = refused("brahms", "glyph/2/0/0/2/20")
        self.assertFalse(off, "SEEN FAILING")
        self.assertTrue(on and got["owner"] == "dynamic")

    def test_the_keep_notes_stay_notes(self):
        for plate, g in (("litolff", "glyph/15/1/8/8/1"), ("litolff", "glyph/15/1/8/8/2"), ("brahms", "glyph/4/1/12/8/13"), ("brahms", "glyph/4/1/12/8/8"), ("brahms", "glyph/4/0/0/6/9")):
            on, got = refused(plate, g)
            self.assertFalse(on, (g, got))


class TheStemLanesShortPieceBucket(unittest.TestCase):
    """Item 2: the twelve heads the stem lane found with only a short upright piece (`out/print/stem-2386`, cause E), on the real rows. By our look at the crops (not Sean's): 3 letters
    (the top of an f twice, the m of an mf), 1 rest piece (Sean's tile 2), 5 pieces of accidentals (sharps, flats), the rest blocks / heads unclear. The gate now refuses three of the twelve: two
    that stand on a read dynamic (tile 11, the m of the mf) and one on a rest's ink (tile 2); NEVER a head that carries a stem or stands clear."""

    def test_which_of_the_twelve_are_refused(self):
        got = {h: refused(*h.split(":"))[0] for h in _data()["e12"]}
        self.assertEqual(sorted(h for h, r in got.items() if r), sorted(["brahms:glyph/23/1/2/4/16", "brahms:glyph/5/0/5/0/15", "litolff:glyph/13/0/7/10/7"]))

    def test_tile_14_is_not_this_gates_the_letter_was_never_boxed(self):
        on, got = refused("litolff", "glyph/13/0/7/14/13")
        self.assertFalse(on)
        ev = RealEvidence("litolff")
        cell = Subject.from_key("glyph/13/0/7/14/13").parent()
        self.assertFalse([r for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell) if str(r.value[0]).startswith("dynamic")])

    def test_no_head_but_the_known_pieces_is_newly_refused_in_these_cells(self):
        newly = []
        for plate in ("litolff", "brahms"):
            ev = RealEvidence(plate)
            for r in ev.rows(Q.GLYPH_BOX):
                if str(r.value[0]).startswith("notehead"):
                    k = r.subject.to_key()
                    if refused(plate, k)[0] and not refused(plate, k, more=False)[0]:
                        newly.append(plate + ":" + k)
        self.assertEqual(sorted(newly), sorted(["litolff:glyph/13/0/7/10/7", "litolff:glyph/13/0/7/10/14", "brahms:glyph/2/0/0/2/20", "brahms:glyph/2/0/0/2/21", "brahms:glyph/5/0/5/0/15",
                                                "brahms:glyph/23/1/2/4/16"]))


class TheHeadAsksTheRestsInk(unittest.TestCase):
    def test_tile_2_a_piece_of_an_eighth_rest_is_refused_by_the_rest_and_OFF_it_was_not(self):
        off, _ = refused("brahms", "glyph/23/1/2/4/16", more=False)
        on, got = refused("brahms", "glyph/23/1/2/4/16")
        self.assertFalse(off, "SEEN FAILING: the gate as it was lets this piece of a rest be a notehead")
        self.assertTrue(on)
        self.assertEqual(got["owner"], "rest")

    def test_a_rest_block_is_never_asked(self):
        self.assertEqual(IO.REST_BLOCKS[:2], ("restWhole", "restHalf"))


class TheRestIsStillWritten(unittest.TestCase):
    """Tile 2 end to end on the real rows: once the notehead box gives way as a piece of the rest, the eighth rest's ink is no longer covered by a standing box, so the unboxed-rest
    reader (which abstained `claimed_by_another_class`) can read it. The double sharp's box giving way is the record's own (`boxed_as_other.gave_way` of the real verdict)."""

    def _cover(self, more):
        from tools.omr.staged.adjudicators import unboxed_rest as UR
        from tools.omr.staged.record import Kind, Outcome
        ev = RealEvidence("brahms")
        cluster = next(r for r in ev.rows(Q.UNBOXED_REST_SHAPE) if r.subject.to_key() == "glyph/23/1/2/4/350002")
        got = asked("brahms", "glyph/23/1/2/4/16", more)
        head_v = NS(outcome=Outcome.DECIDED, value=bool(got and got.get("refuse")), detail={"ink_owner": {"owner": (got or {}).get("owner")}})
        sharp_v = NS(outcome=Outcome.DECIDED, value=True, reason="eighth_rest_shaped_ink", detail={})
        ev.subject = cluster.subject
        ev.verdict = lambda q, subject=None: head_v if q == Q.NOTEHEAD_IS_NOT_A_NOTEHEAD else sharp_v if q == Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL else None      # r6: no other verdict is filed on this cell (the notehead box is not read as an eighth rest)
        with mock.patch.dict(os.environ, {IO.ENV_ASKED: "1", IO.ENV_MORE: "1" if more else ""}):
            return UR._cover_left(ev, cluster.detail)

    def test_the_rest_is_free_ON_and_covered_OFF(self):
        off, on = self._cover(False), self._cover(True)
        from tools.omr.staged.adjudicators import unboxed_rest as UR
        self.assertGreaterEqual(off[0], UR.TOUCHED_SHARE, "SEEN FAILING: the notehead box still stands on the rest's ink, the reader abstains `claimed_by_another_class` (the record's own 0.397)")
        self.assertLess(on[0], UR.TOUCHED_SHARE, "no standing box touches the ink: the shape is read")
        from tools.omr.staged.record import Q as _Q
        ev = RealEvidence("brahms")
        cluster = next(r for r in ev.rows(_Q.UNBOXED_REST_SHAPE) if r.subject.to_key() == "glyph/23/1/2/4/350002")
        self.assertTrue(UR.eighth_rest_shaped(cluster.detail), "and the ink is an eighth rest by its shape and place")


if __name__ == "__main__":
    unittest.main()
