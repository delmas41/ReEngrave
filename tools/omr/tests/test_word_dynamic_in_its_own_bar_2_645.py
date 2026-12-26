"""ROADMAP 2.645 (flag `OMR_WORD_DYNAMIC_WRITTEN_IN_ITS_OWN_BAR`, LANDED ON 2026-12-24): a dynamic printed at the end of a word is written in the bar where its own letter is printed; the word stays where it begins.

The rows are REAL (`data_word_dynamic_own_bar_2645.json`, cut from the saved gathers of Litolff's full-size pages by `$S/l2645/mkfix.py`): the seven `sempre piu p` of page 7 (Flute, Oboe, Clarinet, Bassoon at the cell 11;
Violin, Viola, Cello at the cell 12) whose p stands two bars on and is already written there; Violin I 63 `Pp dolce` whose letter stands in the word's own bar; and `p cresc. f` of page 1 (Litolff p1, 2.550's case).
The rule's never: not moved when the letter is in the word's own bar, not found, or its mark is not written elsewhere; never the same dynamic written twice.
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from types import SimpleNamespace
from unittest import mock

from tools.omr.staged import export as E
from tools.omr.staged.record import Q

FLAG = E.WORD_DYNAMIC_IN_ITS_OWN_BAR_ENV
CASES = {c["name"]: c for c in json.load(open(pathlib.Path(__file__).parent / "data_word_dynamic_own_bar_2645.json"))}
SEMPRE = [n for n in CASES if n.startswith("f078:")]


class _Rec:
    def __init__(self, case):
        self.case = case
        self.observations = list(case["obs"].values())

    def value(self, q, sub):
        return self.case["marks"] if (q == Q.DYNAMIC_ANCHOR and sub == self.case["staff"]) else None

    def verdict(self, q, sub):
        c = self.case
        if q == Q.MARKING and sub == f"cell/{c['staff'][len('staff/'):]}/{c['cell']}":
            return {"detail": {"markings": c["markings"]}}
        return None


def _run(case, drop_written=()):
    page, system, staff = (int(t) for t in case["staff"].split("/")[1:])
    run = SimpleNamespace(page=page, system=system, staff=staff, n_measures=case["n_measures"], cells={})
    for m in case["marks"]:
        if m.get("spelled") and m.get("text") and m.get("anchor_cell") is not None and m["text"] not in drop_written:
            run.cells.setdefault(int(m["anchor_cell"]), E.Cell(page, system, staff, int(m["anchor_cell"]))).directions.append((float(m["x0"]), "dynamics", m["text"]))
    cell = run.cells.setdefault(case["cell"], E.Cell(page, system, staff, case["cell"]))
    for mk in case["markings"]:
        row = case["obs"][mk["word_row"]]
        cell.directions.append((float(row["detail"]["bbox_page_px"][0]), "words", mk["text"]))
    for c in run.cells.values():
        c.directions.sort()
    return run


def _go(name, flag, drop_written=()):
    case = CASES[name]
    run, rec = _run(case, drop_written), _Rec(case)
    with mock.patch.dict(os.environ, {FLAG: flag}):
        E._place_markings(rec, {"k": run})
    return run


def _written(run, text):
    """how many times the dynamic `text` is written in the whole staff: plain, or inside a marking"""
    n = 0
    for c in run.cells.values():
        for _x, k, t in c.directions:
            n += (k == "dynamics" and t == text) + (k == "marking" and text in json.loads(t)["dynamics"])
    return n


class TestTheSevenSempreFiuP(unittest.TestCase):

    def test_off_the_p_is_written_twice(self):
        """The control that can fail: with the switch off (0) the word's marking carries a p and the bar two on writes the same p."""
        for n in SEMPRE:
            run = _go(n, "0")
            kinds = [k for _x, k, _t in run.cells[CASES[n]["cell"]].directions]
            self.assertEqual(kinds, ["marking"], n)
            self.assertGreaterEqual(_written(run, "p"), 2, n)

    def test_on_the_word_stays_and_its_p_is_written_once_in_its_own_bar(self):
        for n in SEMPRE:
            off, on = _go(n, "0"), _go(n, "1")
            cell = CASES[n]["cell"]
            self.assertEqual([(k, t) for _x, k, t in on.cells[cell].directions], [("words", CASES[n]["markings"][0]["word"])], n)
            self.assertEqual(_written(on, "p"), _written(off, "p") - 1, n)          # exactly the extra goes
            for c, cellobj in off.cells.items():                                      # every other bar is untouched
                if c != cell:
                    self.assertEqual(cellobj.directions, on.cells[c].directions, n)

    def test_each_taken_dynamic_is_counted_and_filed_with_the_bar_that_holds_it(self):
        for n in SEMPRE:
            _go(n, "1")
            self.assertEqual(E.WORD_DYNAMIC_OWN_BAR_COUNTS, {"taken_off_the_word_written_in_its_own_bar": 1}, n)
            (entry,) = E.WORD_DYNAMIC_OWN_BAR_LOG
            self.assertEqual((entry["dynamic"], entry["written_in_cell"]), ("p", CASES[n]["cell"] + 2), n)

    def test_control_the_letters_mark_is_not_written_so_the_word_keeps_its_p(self):
        """Nothing is dropped: where the p of its own bar is not written, the word's marking is what writes it."""
        for n in SEMPRE:
            run = _go(n, "1", drop_written=("p", "mp"))
            self.assertEqual([k for _x, k, _t in run.cells[CASES[n]["cell"]].directions], ["marking"], n)
            self.assertEqual(E.WORD_DYNAMIC_OWN_BAR_COUNTS.get("taken_off_the_word_written_in_its_own_bar", 0), 0, n)

    def test_the_mp_that_the_u_of_piu_made_still_lets_the_extra_go(self):
        """Violin and Viola: the mark in the bar two on is spelled `mp` (the u boxed as an m, ROADMAP 2.644's loss, the same in both arms); the word's p is part of it and is not written again."""
        for n in ("f078:7/0/5/12", "f078:7/0/7/12"):
            on = _go(n, "1")
            self.assertEqual(_written(on, "p"), _written(_go(n, "0"), "p") - 1, n)
            self.assertEqual([k for _x, k, _t in on.cells[CASES[n]["cell"]].directions], ["words"], n)
            self.assertEqual(_written(on, "mp"), 1, n)


class TestWhatStays(unittest.TestCase):

    def test_pp_dolce_whose_letter_is_in_the_words_own_bar_is_not_touched(self):
        n = "f0259:2/0/7/14"
        self.assertEqual(_go(n, "1").cells[14].directions, _go(n, "0").cells[14].directions)
        self.assertEqual(E.WORD_DYNAMIC_OWN_BAR_COUNTS.get("taken_off_the_word_written_in_its_own_bar", 0), 0)

    def test_p_cresc_f_is_handled_as_before(self):
        """2.550's real case (Litolff p1, two staves): the f stands at the next bar's note and is dropped from the marking by the twin check; the p of the word's own bar stays. Mine adds nothing."""
        for n in ("f013:1/0/2/1", "f013:1/0/6/1"):
            off, on = _go(n, "0"), _go(n, "1")
            self.assertEqual(on.cells[1].directions, off.cells[1].directions, n)
            self.assertEqual(E.WORD_DYNAMIC_OWN_BAR_COUNTS.get("taken_off_the_word_written_in_its_own_bar", 0), 0, n)

    def test_a_dynamic_in_the_middle_of_a_word_is_never_moved(self):
        case = json.loads(json.dumps(CASES["f078:7/0/0/11"]))
        mk = case["markings"][0]
        mk["text"] = "sempre p piu"
        run, rec = _run(case), _Rec(case)
        with mock.patch.dict(os.environ, {FLAG: "1"}):
            E._place_markings(rec, {"k": run})
        self.assertEqual([k for _x, k, _t in run.cells[11].directions], ["marking"])

    def test_on_is_the_default_deny_list(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertTrue(E.word_dynamic_in_its_own_bar_on())
        for v in ("", "1", "true", "yes", "on", " ON "):
            with mock.patch.dict(os.environ, {FLAG: v}):
                self.assertTrue(E.word_dynamic_in_its_own_bar_on(), v)
        for v in ("0", "false", "no", "off", " OFF "):
            with mock.patch.dict(os.environ, {FLAG: v}):
                self.assertFalse(E.word_dynamic_in_its_own_bar_on(), v)


if __name__ == "__main__":
    unittest.main()
