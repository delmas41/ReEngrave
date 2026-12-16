"""ROADMAP 2.555 -- THE LINEUP COMES FROM THE NAMES, NOT FROM THE WIDEST PAGE (`OMR_LINEUP_FROM_NAMES`), and a staff printed on ONE line
is a staff of its system (`OMR_ONE_LINE_STAFF_COUNTED`). `OMR_LINEUP_FROM_NAMES` defaults ON (2026-12-16), `OMR_ONE_LINE_STAFF_COUNTED` OFF.

REAL ROWS: the margin texts and the number of lines of every staff the staff finder found on Mahler 5 / Peters 1904 (imslp111956)
pdf pages 0, 1, 2 and 9 (one system each), copied from the 2.552 record
(`mahler5-peters-mvt1-whole-20261215-fifth.record.json`, `margin_label` and `staff_lines` rows). Page 0 is the first page: 17 five-line
staves, every name printed in full, one one-line staff found; pages 2 and 9 print 18 five-line staves (the cellos and basses divided,
"get.") and read different name rows; page 1 is a short system.

Controls that can fail: OFF reproduces 2.552's fault (every staff of pages 0 and 1 `no_reference`); ON decides page 0 by position, pairs
page 1 by name, matches a divided page's named staves to page 0's slots and NARROWS its unnamed divided staves (never decides them); a
tie between two systems naming equally many staves differently still abstains; and no instrument verdict changes between the arms.
"""
from __future__ import annotations

import os
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401  -- registers them
from tools.omr.staged import record as R
from tools.omr.staged.adjudicators import identity as I
from tools.omr.staged.record import Log, Outcome, Q, READERS

#: (margin text or None, lines found), by staff position -- real rows, 2.552 record
P0 = [("Vier Flöten.", 5), ("Drei Hoboen.", 5), ("Drei Klarinetten in A.", 5), ("Zwei Fagotte.", 5), ("Contrafagott.", 5),
      ("Sechs Hörner in F.", 5), ("|", 5), ("Vier Trompeten in B.", 5), ("B. in Trompeten", 5), ("Drei Posaunen.", 5), ("Tuba.", 5),
      ("Pauken. Becken.", 5), (None, 1), ("Erste Violinen.", 5), ("Zweite Violinen.", 5), ("Violen.", 5), ("Violoncelle.", 5),
      ("Bässe.", 5)]
P1 = [("Fag. 1 2", 5), ("Contraf.", 5), ("4 3 5 F-Horner.", 5), ("2 4 6 F-Hörner.", 5), ("1 2 B-Tromp.", 5), ("3 4", 5),
      ("Posaunen. 1 3", 5), ("Tuba.", 5), (None, 1), (None, 1), ("Erste Viol.", 5), ("Zweite Viol.", 5), ("Violen.", 5), ("Vcelle.", 5),
      ("Bässe.", 5)]
P2 = [("Hoboen.  1   2", 5), ("A-Klar.  1   2", 5), ("Fag.  1   2", 5), ("Contraf.", 5), ("1 3 5 F-Horner.", 5),
      ("1   2 F-Hörner.  1   2", 5), ("1   2", 5), ("B-Tromp.  1   2", 5), ("Posaunen.  1   2 1   2", 5), ("Tuba.", 5), ("Pauken.", 5),
      (None, 1), (None, 1), (None, 1), ("Erste Viol.", 5), ("Zweite Viol.", 5), ("Violen.", 5), ("Voelle. get.", 5), ("get.", 5),
      ("Bässe. get.", 5), ("get.", 5)]
P9 = [("1 Hoboen. 2 3", 5), ("A-Klar.  1   2", 5), ("Fag.  1   2", 5), ("Contraf.", 5), ("1 3 5 F- Horner.", 5),
      ("F-Hörner.  1   2   3   4", 5), ("1   2   3   4", 5), ("B-Tromp.  1   2   3   4", 5), ("Posaunen.  1   2", 5), ("Tuba.  1", 5),
      ("Pauken.", 5), (None, 1), ("Erste Viol.", 5), ("Zweite Viol.", 5), ("Violen.", 5), ("Voelle. get.", 5), ("get.", 5),
      ("Bässe. get.", 5), ("get.", 5)]
P7 = [("Hoboen. 3", 5), ("A-Klar. 3", 5), ("Fag. 1 2", 5), ("Contraf.", 5), ("1 3 5 F- Horner. |", 5), ("1 3 5 F-Hörner. 2 4 6", 5),
      ("4 2 B-Tromp.", 5), ("1 2 B-Tromp. 3 4", 5), ("Posaunen. 2 3", 5), ("Tuba.", 5), ("Pauken.", 5), (None, 1), ("Erste Viol.", 5),
      ("Zweite Viol.", 5), ("Violen.", 5), ("Vcelle.", 5), ("Bässe.", 5)]
P8 = [("4 Hoboen. 2 3", 5), ("1 A-Klar. 2 3", 5), ("Fag.  2   2   2", 5), ("Contraf.", 5), ("F-Hörner.  2   2   2", 5),
      ("B-Tromp.  2   2   2", 5), ("B-Tromp.  2   2   2", 5), ("Posaunen.  2   2   2", 5), ("Posaunen.  2   2   2", 5),
      ("Tuba.  2   2   2", 5), ("Pauken.", 5), (None, 1), ("Erste Viol.", 5), ("Zweite Viol.", 5), ("Violen.", 5), ("Voelle.", 5),
      ("Basse.", 5)]
#: pages 7 and 8 name EVERY five-line staff (16 each, the flutes tacet) -- more staves named than the first page's 15 -- and read
#: different rows: by staves named alone the rule abstained on the whole movement (measured on the record, 2.555); the first page
#: names the most INSTRUMENTS (14 to their 13)
PAGES = {0: P0, 1: P1, 2: P2, 7: P7, 8: P8, 9: P9}


def _document(pages):
    log = Log()
    for p, staves in pages.items():
        five = [i for i, (_t, n) in enumerate(staves) if n == 5]
        log.observe(R.system(p, 0), Q.SYSTEM_STAFF_COUNT, len(five), reader=READERS.GEOMETRY, frame="system")
        for i, (text, n) in enumerate(staves):
            sub = R.staff(p, 0, i)
            top = 1000 + 300 * i
            log.observe(sub, Q.STAFF_LINES, [top + 28 * k for k in range(n)], reader=READERS.GEOMETRY, frame="page")
            if n == 5:
                log.observe(sub, Q.STAFF_ORDINAL, i, reader=READERS.GEOMETRY, frame="system")
            if text is not None:
                log.observe(sub, Q.MARGIN_LABEL, text, reader=READERS.SURYA, frame="page")
    adjudicate.run(log)
    return log


def _slot(log, p, i):
    v = log.verdict(Q.SLOT_INDEX, R.staff(p, 0, i))
    if v.outcome is Outcome.DECIDED:
        return v.value
    if v.candidates:
        return ("narrowed", v.reason, tuple(sorted(c.value for c in v.candidates)))
    return v.reason


def _instruments(log):
    out = {}
    for p, staves in PAGES.items():
        for i in range(len(staves)):
            v = log.verdict(Q.INSTRUMENT, R.staff(p, 0, i))
            out[(p, i)] = (v.outcome, v.value.get("name") if isinstance(v.value, dict) else v.value, v.reason)
    return out


class Off(unittest.TestCase):
    """2.552's fault, reproduced from its rows: the control the ON arm is measured against."""

    def test_pages_0_and_1_have_no_reference_off(self):
        with mock.patch.dict(os.environ, {I.LINEUP_FROM_NAMES_ENV: "0", I.ONE_LINE_STAFF_COUNTED_ENV: ""}):
            log = _document(PAGES)
        self.assertEqual({_slot(log, 0, i) for i in range(18) if i != 12}, {"no_reference"})
        self.assertEqual({_slot(log, 1, i) for i in range(15) if i not in (8, 9)}, {"no_reference"})
        self.assertEqual(_slot(log, 0, 12), "no_ordinal")


class On(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with mock.patch.dict(os.environ, {I.LINEUP_FROM_NAMES_ENV: "1", I.ONE_LINE_STAFF_COUNTED_ENV: "1"}):
            cls.log = _document(PAGES)
        with mock.patch.dict(os.environ, {I.LINEUP_FROM_NAMES_ENV: "0", I.ONE_LINE_STAFF_COUNTED_ENV: ""}):
            cls.off = _document(PAGES)

    def test_the_first_page_is_the_lineup_by_position(self):
        self.assertEqual([_slot(self.log, 0, i) for i in range(18) if i != 12], [i for i in range(18) if i != 12])

    def test_a_one_line_staff_is_held_out_as_what_it_is(self):
        self.assertEqual(_slot(self.log, 0, 12), "one_line_staff")
        self.assertEqual(_slot(self.log, 2, 11), "one_line_staff")

    def test_a_short_page_pairs_by_name(self):
        # Fag. -> the first page's Bassoon (3), Contraf. -> Contrabassoon (4), the violins, viola and bass by name
        self.assertEqual(_slot(self.log, 1, 0), 3)
        self.assertEqual(_slot(self.log, 1, 1), 4)
        self.assertEqual([_slot(self.log, 1, i) for i in (10, 11, 12)], [13, 14, 15])
        self.assertEqual(_slot(self.log, 1, 14), 17)

    def test_a_divided_page_matches_its_named_staves_and_narrows_the_rest(self):
        self.assertEqual([_slot(self.log, 2, i) for i in (14, 15, 16)], [13, 14, 15])     # Erste/Zweite Viol., Violen.
        self.assertEqual(_slot(self.log, 2, 19), 17)                                       # "Bässe. get." -> the Bässe slot
        for i in (17, 18):    # "Voelle. get." (OCR) and "get.": between the Violen and the Bässe -- the cello slot alone -- and NOT decided
            # (the harness files a narrowing to one survivor as an abstention with its reason: still never a decision)
            v = self.log.verdict(Q.SLOT_INDEX, R.staff(2, 0, i))
            self.assertIsNot(v.outcome, Outcome.DECIDED, i)
            self.assertEqual((v.reason, v.detail.get("between")), ("beyond_the_lineup", [15, 17]), i)
        self.assertNotIsInstance(_slot(self.log, 2, 20), int)                              # the second bass staff: below the lineup's last slot
        self.assertEqual(_slot(self.log, 9, 17), 17)                                       # page 9's "Bässe. get." -> the same slot

    def test_no_instrument_verdict_changes(self):
        self.assertEqual(_instruments(self.log), _instruments(self.off))


class TheReferenceChooser(unittest.TestCase):
    def _names(self, log, pages):
        return {R.system(p, 0): [(lambda v: v.value.get("name") if v is not None and isinstance(v.value, dict) else None)(
            log.verdict(Q.INSTRUMENT, R.staff(p, 0, i))) for i in range(len(PAGES[p]))] for p in pages}

    def test_two_systems_naming_equally_many_differently_abstain(self):
        log = _document(PAGES)
        names = self._names(log, (2, 9))
        self.assertIsNone(I._pick_named_reference(names))
        self.assertEqual(I._pick_named_reference(self._names(log, (0, 1, 2, 9)))[0], R.system(0, 0))

    def test_the_same_names_twice_take_the_first(self):
        a = ["Flute", "Oboe", None]
        self.assertEqual(I._pick_named_reference({R.system(3, 0): a, R.system(1, 0): list(a), R.system(2, 0): ["Flute"]})[0],
                         R.system(1, 0))


if __name__ == "__main__":
    unittest.main()
