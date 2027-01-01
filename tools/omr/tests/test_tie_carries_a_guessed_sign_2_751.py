"""ROADMAP 2.751 -- a note that takes its sign across a tie from a GUESSED note is guessed too (STAGED EXPORT, `export._record_tie_spans`,
switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`, default ON 2027-01-01). CLAUDE.md [4.1]: nothing uncertain is written unmarked.

The case is REAL (rule 7): Litolff (imslp575951) full-size, page index 10, Bassoon. A natural is printed before a half note B
(`glyph/10/1/3/13/6`); INFER chose it, so it is written blue. It is tied over the barline to `glyph/10/1/3/14/4`, read B flat from the key,
which the tie makes B natural -- and it was written PLAIN. The fixture holds the two heads as EXPORT held them, their arcs and mark groups."""
from __future__ import annotations

import collections
import copy
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as SX
from tools.omr.staged import sign_at_notes_height as S
from tools.omr.staged.record import Q

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "tie_carries_a_guessed_sign_litolff_p10_2751.json").read_text())
START, STOP = FIX["start"], FIX["stop"]
RULE = "tie_carries_a_guessed_alteration"


def _run(switch="1", first=None, third=False):
    """EXPORT's tie step over the two real heads. `third` adds a copy of the second (read from the key) tied after it, to follow a chain."""
    a, b = copy.deepcopy(FIX["first"]), copy.deepcopy(FIX["last"])
    if first is not None:
        first(a)
    heads = {START: a, STOP: b}
    measures = [{"detections": [a]}, {"detections": [b]}]
    pairs = {(START, STOP): tuple(FIX["arcs"])}
    if third:
        c = dict(copy.deepcopy(FIX["last"]), glyph="glyph/10/1/3/15/0")
        heads[c["glyph"]] = c
        measures.append({"detections": [c]})
        pairs[(STOP, c["glyph"])] = ()
    ties = {"pairs": pairs, "reasons": {}, "refused": collections.Counter(), "consumed": set(), "contradictions": [], "linked": []}
    rec = SX.Record({"record": {"observations": FIX["mg"], "verdicts": [], "abstentions": []}})
    counters = collections.Counter()
    with mock.patch.dict(os.environ, {S.ENV: switch}):
        spans = SX._record_tie_spans(measures, ties, {}, collections.Counter(), rec=rec, counters=counters)
    return heads, spans, counters


def _rules(d):
    g = d.get("guess") or {}
    return [x.get("rule") for x in [g] + list(g.get("also") or ()) if x]


class TestTheGuessCrossesTheTie(unittest.TestCase):
    def test_the_fixture_is_the_real_case(self):
        self.assertEqual((FIX["first"]["pitch"], FIX["last"]["pitch"]), ("B2", "Bb2"))
        self.assertEqual(FIX["first"]["guess"]["rule"], "choose_sign_at_notes_height")
        self.assertNotIn("guess", FIX["last"])
        self.assertIsNone(FIX["last"]["printed_accidental"])

    def test_on_the_tied_note_is_guessed_with_both_spellings(self):
        heads, spans, counters = _run()
        d = heads[STOP]
        self.assertEqual((d["pitch"], len(spans)), ("B2", 1))
        g = d["guess"]
        self.assertEqual((g["rule"], g["stage"], g["carried_from"], g["chosen"]["value"]), (RULE, "EXPORT", START, "B2"))
        self.assertEqual([c["value"] for c in g["candidates"]], ["B2", "Bb2"])
        self.assertEqual(counters["tie_carried_a_guessed_alteration"], 1)
        self.assertEqual(heads[START]["guess"], FIX["first"]["guess"])            # the first note is not touched

    def test_off_the_carry_is_as_before(self):
        for sw in ("", "0", "false", "no", "off"):
            heads, spans, counters = _run(sw)
            self.assertEqual((heads[STOP]["pitch"], len(spans)), ("B2", 1), sw)   # the carry itself is 2.252's
            self.assertNotIn("guess", heads[STOP], sw)

    def test_a_chain_of_ties_stays_guessed(self):
        heads, _, counters = _run(third=True)
        self.assertEqual(_rules(heads["glyph/10/1/3/15/0"]), [RULE])
        self.assertEqual(counters["tie_carried_a_guessed_alteration"], 2)

    def test_never_from_a_note_whose_sign_was_read(self):
        heads, _, _ = _run(first=lambda d: d.pop("guess"))
        self.assertNotIn("guess", heads[STOP])

    def test_never_for_a_doubt_that_is_not_about_the_sign(self):
        heads, _, _ = _run(first=lambda d: d["guess"].update(quantity=Q.DURATION))
        self.assertNotIn("guess", heads[STOP])


if __name__ == "__main__":
    unittest.main()
