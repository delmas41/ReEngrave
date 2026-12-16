"""ROADMAP 2.541 -- A SYSTEM WITH NO NAMED STAFF IS NOT THE STRINGS BY ITS STAFF COUNT ALONE (flag `OMR_FAMILY_BLOCK_NEEDS_CLEFS`,
default OFF). STAGED ADJUDICATE `identity._place_in_family_block` / `_family_block_clef_gate`.

The rule, in a musician's words: a block of unnamed staves is the family it counts as only where the clefs at the start of its
staves are the ones that family prints there. Sean, 2026-12-15, asked *"At the start of a line, does a five-staff string system
always read treble, treble, alto, bass, bass (allowing the cello an occasional tenor or treble clef)?"*: *"Yes, at a line's
start"*. Never a decided string slot on a staff whose read clef that instrument never prints at a system start.

The fixtures are REAL rows, not drawings of the case: the reference lineup is the 17 margin labels the record reads on
Tchaikovsky 4's first scherzo page (pdf 136/0), and each five-staff system carries the header clef kinds the saved record
`tchaikovsky4-jurgenson-mvt1-whole-20261215-fourth` reads on that system, with the print's answer (the 2537 left-edge sheet):
  141/1  treble treble treble treble bass   -- Fl. I, Fl. II, Ob., Cl., Fag. on the print (Sean 12-15: "Those are all the same")
  137/0  treble treble bass   bass   bass   -- the strings; the viola's ALTO read as bass (2.539's misread)
  138/0  treble treble (none) bass   bass   -- the strings; the viola's clef unread
Litolff's foot block (a real plate, 4/0: alto viola, tenor cello, named staves above) is the control that must stay decided.
"""

from __future__ import annotations

import os
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators          # noqa: F401 -- registers
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Outcome, Q, READERS

TCH_FIRST_PAGE = ['Piccelo.', 'Flauto I.', 'Flauto II.', 'Oboi.', 'Clarinetti in A.', 'Fagotti.', 'Corni in F. 1. 2.',
                  'Corni in F. 3. 4.', 'Trombe in F.', '2 Tromboni ten.', 'Trombone basso e Tuba.', 'Timpani As, Des.',
                  'Violini I.', 'Violini II.', 'Viole.', 'Celli.', 'Contra Bassi.']
STRINGS = [12, 13, 14, 15, 16]
WOODWIND_141_1 = ["treble", "treble", "treble", "treble", "bass"]
STRINGS_137_0 = ["treble", "treble", "bass", "bass", "bass"]
STRINGS_138_0 = ["treble", "treble", None, "bass", "bass"]
STRINGS_AS_PRINTED = ["treble", "treble", "alto", "bass", "bass"]
FLAG = "OMR_FAMILY_BLOCK_NEEDS_CLEFS"


def _document(lineup, later, clefs):
    """System 0 prints `lineup` (names); system 1 prints `len(clefs)` staves with no names and these header clef reads."""
    log = Log()
    for s, names in enumerate([lineup, [None] * len(clefs)]):
        log.observe(R.system(0, s), Q.SYSTEM_STAFF_COUNT, len(names), reader=READERS.GEOMETRY, frame="system")
        for i, name in enumerate(names):
            sub = R.staff(0, s, i)
            log.observe(sub, Q.STAFF_ORDINAL, i, reader=READERS.GEOMETRY, frame="system")
            if name is not None:
                log.observe(sub, Q.MARGIN_LABEL, name, reader=READERS.SURYA, frame="page")
            kind = clefs[i] if s == 1 else None
            if kind is None:
                continue
            log.observe(sub, Q.CLAIMED_AREA, [10.0, 0.0, 40.0, 80.0], reader=READERS.CV_CLAIMED_REGISTER, frame="cell:0",
                        cell=0, owner="clef", owner_row=None, owner_glyph=None, unit="area", standing="READ",
                        source="clef_pagewide", change=False, kind=kind, family=None, boxes_inside={})
    adjudicate.run(log)
    return [log.verdict(Q.SLOT_INDEX, R.staff(0, 1, i)) for i in range(len(clefs))]


def _arm(on, clefs, lineup=TCH_FIRST_PAGE):
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
        return _document(lineup, None, clefs)


class TestTheWoodwindSystemIsNotTheStrings(unittest.TestCase):

    def test_off_decides_the_woodwinds_as_strings_the_fault(self):
        """THE FAULT, seen OFF (so the ON test below can fail): the count alone decides Violin I .. Contrabass."""
        got = _arm(False, WOODWIND_141_1)
        self.assertEqual([v.outcome for v in got], [Outcome.DECIDED] * 5)
        self.assertEqual([v.value for v in got], STRINGS)

    def test_on_the_woodwind_system_is_narrowed_with_the_woodwinds_among_its_candidates(self):
        got = _arm(True, WOODWIND_141_1)
        self.assertEqual([v.outcome for v in got], [Outcome.NARROWED] * 5)
        self.assertEqual({v.reason for v in got}, {"family_block_clefs_disagree"})
        # the print's answer (Fl. I, Fl. II, Ob., Cl., Fag. = slots 1..5) is among the candidates, staff for staff
        for v, want in zip(got, [1, 2, 3, 4, 5]):
            self.assertIn(want, [c.value for c in v.candidates])
        gate = got[0].detail["clef_gate"]
        self.assertEqual(gate["basis"], "a_read_clef_this_family_never_prints_here")
        self.assertEqual(gate["clashes"], 1)                 # a treble clef in the viola's place
        self.assertEqual(gate["other_families"]["woodwind"]["clashes"], 0)
        self.assertEqual(gate["margin"], -1)                 # the other family fits better


class TestTheStringSystemsStayDecided(unittest.TestCase):

    def test_strings_as_printed_are_decided_on_the_alto(self):
        got = _arm(True, STRINGS_AS_PRINTED)
        self.assertEqual([v.outcome for v in got], [Outcome.DECIDED] * 5)
        self.assertEqual([v.value for v in got], STRINGS)
        self.assertEqual(got[2].detail["clef_gate"]["basis"], "clefs_fit_this_family_only")

    def test_strings_with_the_viola_clef_unread_are_decided_on_the_count_and_say_so(self):
        got = _arm(True, STRINGS_138_0)
        self.assertEqual([v.value for v in got], STRINGS)
        gate = got[0].detail["clef_gate"]
        self.assertEqual(gate["basis"], "count_with_clefs_unread")
        self.assertIn("brass", gate["also_fits"])

    def test_a_viola_read_as_bass_is_never_a_decided_viola(self):
        """THE NEVER, on 2.539's misread: a bass clef is a clef the viola never prints at a system start. The block narrows
        (its cost on Tchaikovsky is counted in the FINDINGS), the string slots stay among the candidates."""
        got = _arm(True, STRINGS_137_0)
        self.assertEqual([v.outcome for v in got], [Outcome.NARROWED] * 5)
        for v, want in zip(got, STRINGS):
            self.assertIn(want, [c.value for c in v.candidates])


class TestAFootBlockBelowNamedStaves(unittest.TestCase):

    def test_litolff_strings_with_a_tenor_cello_stay_decided(self):
        """Litolff 4/0 (a real plate): six named staves above five unnamed, viola alto, cello TENOR. Unchanged ON."""
        lineup = ["Flauti", "Oboi", "Clarinetti in B.", "Fagotti", "Corni in Es.", "Trombe in C.", "Timpani in C.G.",
                  "Violino I", "Violino II", "Viola", "Violoncello", "Contrabasso"]
        log = Log()
        later = lineup[:6] + [None] * 5
        clefs = [None] * 6 + ["treble", "treble", "alto", "tenor", "bass"]
        for s, names in enumerate([lineup, later]):
            log.observe(R.system(0, s), Q.SYSTEM_STAFF_COUNT, len(names), reader=READERS.GEOMETRY, frame="system")
            for i, name in enumerate(names):
                sub = R.staff(0, s, i)
                log.observe(sub, Q.STAFF_ORDINAL, i, reader=READERS.GEOMETRY, frame="system")
                if name is not None:
                    log.observe(sub, Q.MARGIN_LABEL, name, reader=READERS.SURYA, frame="page")
                if s == 1 and clefs[i]:
                    log.observe(sub, Q.CLAIMED_AREA, [10.0, 0.0, 40.0, 80.0], reader=READERS.CV_CLAIMED_REGISTER,
                                frame="cell:0", cell=0, owner="clef", owner_row=None, owner_glyph=None, unit="area",
                                standing="READ", source="clef_pagewide", change=False, kind=clefs[i], family=None,
                                boxes_inside={})
        with mock.patch.dict(os.environ, {FLAG: "1"}):
            adjudicate.run(log)
        got = [log.verdict(Q.SLOT_INDEX, R.staff(0, 1, i)) for i in range(6, 11)]
        self.assertEqual([v.outcome for v in got], [Outcome.DECIDED] * 5)
        self.assertEqual([v.value for v in got], [7, 8, 9, 10, 11])


if __name__ == "__main__":
    unittest.main()
