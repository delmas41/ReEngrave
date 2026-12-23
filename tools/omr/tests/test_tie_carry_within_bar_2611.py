"""ROADMAP 2.611 -- a tie carries its accidental inside the bar too (STAGED EXPORT, `export._record_tie_spans`, switch
`OMR_TIE_CARRIES_ACCIDENTAL_WITHIN_BAR`, default ON).

THE RULE, as a musician says it: a note tied from another is the same note -- it keeps the first note's pitch whether the tie crosses a
barline or stays inside the bar, however many ties in a row. NEVER where the tied-to note prints an accidental of its own; NEVER through an
arc that is not a decided tie; NEVER by changing the first note.
page-facts §3 (Sean 2026-10-30: "A tie carries an accidental even across a bar line"; 2026-11-24: "The rule should be as simple as the same notes").

The control is the REAL case (rule 7): Brahms (imslp317803) p4, Violin staff, his bars 68 -> 69. A B natural is printed in bar 68
(glyph/4/0/9/9/7, B4); the dotted tie over the barline carries it to glyph/4/0/9/10/7 (read Bb4 from the key); the tie from there to
glyph/4/0/9/10/8 stays INSIDE bar 69, where no sign was printed in THIS bar, so nothing carried: B4 against Bb4, the tie dropped as
`tie_spelling_differs`, the note written B flat plain. The fixture holds the rows `_record_tie_spans` reads for cells 9 and 10 of that staff
(`fixtures/tie_carry_within_bar_brahms_p4_2611.json.gz`: the decided and abstained tie pairs, the accidental owners, the notes' mark groups,
and each head's pitch as the exporter held it).
"""
from __future__ import annotations

import collections
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as SX
from tools.omr.staged.record import Q

FIX = pathlib.Path(__file__).parent / "fixtures" / "tie_carry_within_bar_brahms_p4_2611.json.gz"
SW = SX.TIE_CARRY_WITHIN_BAR_ENV
B68, B69_0, B69_15 = "glyph/4/0/9/9/7", "glyph/4/0/9/10/7", "glyph/4/0/9/10/8"


def _raw():
    return json.loads(gzip.open(FIX, "rt").read())


def _run(switch, drop_pair=None, own_sign_on=None, order=None, rec_mutate=None):
    raw = _raw()
    verdicts = raw["verdicts"]
    if drop_pair is not None:
        verdicts = [v for v in verdicts if not (v["quantity"] == Q.TIE_PAIR and isinstance(v.get("value"), dict)
                                                and (v["value"]["start"], v["value"]["stop"]) == drop_pair)]
    if own_sign_on is not None:                      # the tied-to note prints a sign of its own
        verdicts = verdicts + [{"id": "vrd:x1", "subject": "glyph/4/0/9/10/90", "quantity": Q.ACCIDENTAL_OWNER, "outcome": "decided",
                                "value": own_sign_on, "reason": "immediately_right_same_position"}]
    rec = SX.Record({"record": {"observations": raw["observations"], "verdicts": verdicts, "abstentions": []}})
    ties = SX._record_tie_pairs(rec)
    if order is not None:                            # the order the record gave the pairs in
        ties["pairs"] = {k: ties["pairs"][k] for k in order if k in ties["pairs"]}
    heads = {}
    measures = []
    for m in raw["measures"]:
        dets = []
        for d in m["dets"]:
            heads[d["glyph"]] = dict(d)
            dets.append(heads[d["glyph"]])
        measures.append({"detections": dets})
    dropped, counters = collections.Counter(), collections.Counter()
    env = {SW: switch} if switch is not None else {}
    with mock.patch.dict(os.environ, env, clear=False):
        if switch is None:
            os.environ.pop(SW, None)
        spans = SX._record_tie_spans(measures, ties, {}, dropped, rec=rec, counters=counters)
    return heads, spans, dropped, counters, ties


class TestTheRealCase(unittest.TestCase):
    def test_the_fixture_is_the_real_chain(self):
        raw = _raw()
        pitches = {d["glyph"]: d["pitch"] for m in raw["measures"] for d in m["dets"]}
        self.assertEqual((pitches[B68], pitches[B69_0], pitches[B69_15]), ("B4", "Bb4", "Bb4"))
        rec = SX.Record({"record": {"observations": raw["observations"], "verdicts": raw["verdicts"], "abstentions": []}})
        pairs = SX._record_tie_pairs(rec)["pairs"]
        self.assertIn((B68, B69_0), pairs)
        self.assertIn((B69_0, B69_15), pairs)
        self.assertTrue(SX._has_printed_accidental(rec, B68))                 # the natural of bar 68 is printed
        self.assertFalse(SX._fold_has_printed_accidental(rec, B69_15))        # and bar 69's second note prints nothing

    def test_off_is_the_old_answer_the_inside_tie_is_dropped(self):
        for sw in ("", "0", "false", "no", "off"):
            heads, spans, dropped, counters, _ = _run(sw)
            self.assertEqual(heads[B69_0]["pitch"], "B4")                      # the barline carry (2.252 r4) still works
            self.assertEqual(heads[B69_15]["pitch"], "Bb4", sw)                # nothing carried inside the bar
            self.assertEqual(dropped["tie_spelling_differs"], 1, sw)
            self.assertNotIn("tie_carries_the_accidental_within_a_bar", counters)

    def test_on_the_inside_tie_carries_and_is_written(self):
        for sw in (None, "1", "true", "yes", "on", "ON"):
            heads, spans, dropped, counters, ties = _run(sw)
            self.assertEqual(heads[B69_0]["pitch"], "B4")
            self.assertEqual(heads[B69_15]["pitch"], "B4", sw)                 # the same note
            self.assertEqual(heads[B69_15]["pitch_before_tie_carry"], "Bb4")   # the stop's own reading kept on the note
            self.assertEqual(dropped["tie_spelling_differs"], 0)
            self.assertEqual(counters["tie_carries_the_accidental_within_a_bar"], 1)
            self.assertEqual(counters["tie_carries_the_accidental"], 1)        # the barline carry, counted beside it, unchanged
            self.assertEqual(heads[B68]["pitch"], "B4")                        # never the first note changed
            self.assertIn((B69_0, B69_15), [(s[2]["glyph"], s[3]["glyph"]) for s in spans])

    def test_the_chain_carries_link_by_link_whatever_order_the_pairs_arrive_in(self):
        later_first = [(B69_0, B69_15), (B68, B69_0)]                          # the inside link BEFORE the link that carries into it
        heads, spans, dropped, counters, ties = _run("1", order=later_first)
        self.assertEqual(list(ties["pairs"])[0], (B69_0, B69_15))              # the record's order is what we gave it
        self.assertEqual((heads[B69_0]["pitch"], heads[B69_15]["pitch"]), ("B4", "B4"))
        self.assertEqual(dropped["tie_spelling_differs"], 0)
        # and the same pairs in the order the record gives them
        heads2, *_ = _run("1")
        self.assertEqual((heads2[B69_0]["pitch"], heads2[B69_15]["pitch"]), ("B4", "B4"))

    def test_a_tied_to_note_that_prints_its_own_sign_is_untouched(self):
        heads, spans, dropped, counters, _ = _run("1", own_sign_on=B69_15)
        self.assertEqual(heads[B69_15]["pitch"], "Bb4")                        # that disagreement is EVALUATE's, not ours
        self.assertNotIn("pitch_before_tie_carry", heads[B69_15])
        self.assertEqual(dropped["tie_spelling_differs"], 1)
        self.assertNotIn("tie_carries_the_accidental_within_a_bar", counters)

    def test_an_arc_that_is_not_a_decided_tie_carries_nothing(self):
        heads, spans, dropped, counters, _ = _run("1", drop_pair=(B69_0, B69_15))     # the record holds no decided tie there (a slur, or nothing)
        self.assertEqual(heads[B69_15]["pitch"], "Bb4")
        self.assertNotIn("pitch_before_tie_carry", heads[B69_15])
        self.assertNotIn("tie_carries_the_accidental_within_a_bar", counters)

    def test_the_first_note_is_never_changed(self):
        for sw in (None, "1"):
            heads, *_ = _run(sw)
            self.assertEqual(heads[B68]["pitch"], "B4")
            self.assertNotIn("pitch_before_tie_carry", heads[B68])

    def test_the_switch_rides_the_barline_switch(self):
        with mock.patch.dict(os.environ, {SX.TIE_CARRY_ENV: "0"}):
            heads, spans, dropped, counters, _ = _run("1")
        self.assertEqual(heads[B69_15]["pitch"], "Bb4")


class TestChainOrder(unittest.TestCase):
    def test_a_pair_runs_after_the_pair_that_ends_at_its_start(self):
        pairs = {("c", "d"): 1, ("a", "b"): 2, ("b", "c"): 3}
        self.assertEqual([k for k, _ in SX._tie_pairs_in_chain_order(pairs, {})], [("a", "b"), ("b", "c"), ("c", "d")])

    def test_unchained_pairs_keep_the_records_order(self):
        pairs = {("x", "y"): 1, ("p", "q"): 2, ("m", "n"): 3}
        self.assertEqual([k for k, _ in SX._tie_pairs_in_chain_order(pairs, {})], list(pairs))

    def test_a_cycle_does_not_loop(self):
        pairs = {("a", "b"): 1, ("b", "a"): 2}
        self.assertEqual(len(SX._tie_pairs_in_chain_order(pairs, {})), 2)


class TestSwitch(unittest.TestCase):
    def test_default_on_deny_list(self):
        for v, want in (("1", True), ("true", True), ("yes", True), ("on", True), (" On ", True), ("2", True), ("", False), ("0", False), ("false", False), ("no", False), ("off", False), (" OFF ", False)):
            with mock.patch.dict(os.environ, {SW: v}):
                self.assertIs(SX.tie_carry_within_bar_enabled(), want, v)
        with mock.patch.dict(os.environ):
            os.environ.pop(SW, None)
            self.assertIs(SX.tie_carry_within_bar_enabled(), True)


if __name__ == "__main__":
    unittest.main()
