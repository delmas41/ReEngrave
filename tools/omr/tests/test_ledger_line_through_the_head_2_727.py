"""ROADMAP 2.727, switch `OMR_LEDGER_LINE_THROUGH_THE_HEADS_MIDDLE` (built OFF; allow-list). STAGED GATHER (`first_ledger_ink`) + ADJUDICATE.

THE RULE (wording ours, on Sean's 2026-10-04 "yes, a line through the head means it's on the line"): a note at the edge of the staff is on
the first ledger line when you can see that line come out of the middle of its head, even if the head also touches the staff or the note
next to it. NEVER where the line's ends are at the head's top or bottom; NEVER where they are hidden; NEVER on a line through only the head
next to it; NEVER where two lines give different counts.

Every head is a REAL one of Sean's twelve truth pages, its pixels cut from the page (Otsu's threshold of the page's grey raster), saved with
its box, its staff's lines and the page's own sizes; each cut reads exactly as the whole page does, unset and ON (checked by the maker).
`lost_*`: Brahms p4 Horn 78 (*"C octaves"*, 2026-12-28), Litolff p9 Trumpet 288 and Viola 293, all on ledger 1 with the box in the first
space. `right_*`: the 13 heads in the same situation we already write at his place. `open_*`: the 3 with no note of his matched.
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.omr.annotate import first_ledger_ink as FL
from tools.omr.annotate import ledger_grid as LG
from tools.omr.staged.record import Outcome
from tools.omr.tests import test_off_staff_own_ink_2_635 as T635

ENV = FL.LINE_THROUGH_HEAD_ENV
_Z = np.load(pathlib.Path(__file__).with_name("data_ledger_line_through_the_head_2_727.npz"))
NAMES = sorted(k[:-6] for k in _Z.files if k.endswith("__meta"))
LOST = [n for n in NAMES if n.startswith("lost_")]
RIGHT = [n for n in NAMES if n.startswith("right_")]


def head(name):
    shp = tuple(int(v) for v in _Z[name + "__shape"])
    ink = np.unpackbits(_Z[name + "__bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    return ink, [float(v) for v in _Z[name + "__box"]], [float(v) for v in _Z[name + "__lines"]], json.loads(str(_Z[name + "__meta"]))


def read(name, on):
    ink, box, lines, m = head(name)
    with mock.patch.dict(os.environ, {ENV: "1" if on else "0"}):
        return LG.first_ledger_or_first_space(ink, box, lines, m["pos"], m["kind"], m["sizes"])


class TestTheSwitch(unittest.TestCase):
    def test_it_is_on_unset_and_zero_turns_it_off(self):
        for v, on in (("1", True), ("true", True), ("on", True), ("", True), ("banana", True), ("0", False), ("off", False), ("no", False)):
            with mock.patch.dict(os.environ, {ENV: v}):
                self.assertIs(FL.line_through_the_head_enabled(), on, v)
        with mock.patch.dict(os.environ):
            os.environ.pop(ENV, None)
            self.assertIs(FL.line_through_the_head_enabled(), True)

    def test_switched_off_every_one_of_these_heads_is_silent(self):
        for n in NAMES:
            self.assertIsNone(read(n, on=False)["answer"], n)


class TestTheRule(unittest.TestCase):
    def test_the_three_lost_heads_are_read_at_his_place(self):
        self.assertEqual(len(LOST), 3)
        for n in LOST:
            m = head(n)[3]
            r = read(n, on=True)
            self.assertEqual((m["pos"], m["his"]), (9, 10), n)          # the box says the first space, he says the line
            self.assertEqual((r["answer"], r["position"]), (FL.LEDGER_1, 10), (n, r.get("why")))

    def test_the_thirteen_right_heads_are_named_at_his_place_or_not_at_all(self):
        self.assertEqual(len(RIGHT), 13)
        spoke = 0
        for n in RIGHT:
            r = read(n, on=True)
            self.assertIn(r["position"], (None, head(n)[3]["his"]), n)
            spoke += r["position"] is not None
        self.assertEqual(spoke, 7)                                       # the other 6: the line runs through the head NEXT to it

    def test_the_place_is_the_inks_not_the_boxs(self):
        """Horn 78 with its box slid a third of a space either way reads the same line."""
        ink, box, lines, m = head("lost_horn_78_bra")
        sp = (lines[-1] - lines[0]) / 4.0
        for d in (-sp / 3, sp / 3):
            with mock.patch.dict(os.environ, {ENV: "1"}):
                r = LG.first_ledger_or_first_space(ink, [box[0], box[1] + d, box[2], box[3] + d], lines, m["pos"], m["kind"], m["sizes"])
            self.assertEqual(r["answer"], FL.LEDGER_1, (d, r.get("why")))


class TestTheNevers(unittest.TestCase):
    def test_never_where_the_lines_ends_are_at_the_heads_top_or_bottom(self):
        """Litolff p2 Violin I 54: a first-space head, the staff's line at its top edge (0.12 of its height), no line through it."""
        r = read("never_edge_violin_54_lit", on=True)
        self.assertEqual([s[0] for s in r["stubs"]], ["top"])
        self.assertIsNone(r["answer"])

    def test_never_where_the_ends_are_hidden(self):
        r = read("never_hidden_flute_12_bra", on=True)                   # Brahms p1 Flute 12
        self.assertIsNone(r["answer"])
        self.assertEqual(r["why"], "line_hidden_at_the_head")

    def test_never_on_a_line_through_only_the_head_next_to_it(self):
        for n in ("right_viola_295_lit", "right_bassoon_297_lit", "right_flute_274_bra", "right_flute_355_bra"):
            r = read(n, on=True)
            self.assertIn("through", [s[0] for s in r["stubs"]], n)      # a line IS seen through a head of the stack
            self.assertIsNone(r["answer"], n)

    def test_never_where_two_lines_give_different_counts(self):
        """No such head stands on the twelve pages, so the page cannot supply one: Horn 78's own witnesses, then a second line added."""
        horn = [("space", 0, 1, "edge_inner"), ("on", 0, 2, "through")]
        self.assertEqual(FL.line_through_our_head(horn, 0), [("on", 0, 2, "through")])
        self.assertIsNone(FL.line_through_our_head(horn + [("on", 0, 4, "through")], 0))
        self.assertIsNone(FL.line_through_our_head(horn + [("on", 1, 2, "through")], 0))

    def test_never_a_ledger_invented(self):
        """Each lost head with the ledger line's two visible ends wiped off the paper beside the head: never ledger 1."""
        for n in LOST:
            ink, box, lines, m = head(n)
            with mock.patch.dict(os.environ, {ENV: "1"}):
                y = [int(round((box[1] + box[3]) / 2.0))]
                sp = (lines[-1] - lines[0]) / 4.0
                bare = ink.copy()
                a, b = int(lines[-1] + 0.25 * sp), int(y[0] + 0.75 * sp)
                bare[a:b, :int(box[0]) + 2] = False
                bare[a:b, int(box[2]) - 1:] = False
                r = LG.first_ledger_or_first_space(bare, box, lines, m["pos"], m["kind"], m["sizes"])
            self.assertNotEqual(r["answer"], FL.LEDGER_1, (n, r))


class TestTheStages(unittest.TestCase):
    """the real GATHER filer and the real ADJUDICATE decision, on the real cut (the 2.635 harness)"""

    def _run(self, name, on):
        with mock.patch.object(T635, "head", head), mock.patch.dict(os.environ, {ENV: "1" if on else "0"}):
            log, g, _c = T635.gather_one(name, on=True)
            return T635.fact(log, g), T635.decide(log, g, on=True)

    def test_on_a_lost_head_is_filed_and_placed_on_its_line(self):
        for n in LOST:
            fact, v = self._run(n, on=True)
            self.assertEqual(fact, ([("ledger_1", 10)], []), n)
            self.assertEqual((v.outcome, v.value, v.reason), (Outcome.DECIDED, 10, "off_staff_by_the_notes_own_ink"), n)

    def test_switched_off_a_lost_head_has_no_fact_and_no_place_ruling(self):
        for n in LOST:
            self.assertEqual(self._run(n, on=False), (([], []), None), n)


if __name__ == "__main__":
    unittest.main()
