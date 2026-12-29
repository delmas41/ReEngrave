"""ROADMAP 2.715 (switch `OMR_MARK_WRITTEN_AT_ITS_NOTE`): every dynamic and word is written at the note it is printed with, not at the start of its bar.

Sean (2026-10-09): "If it is on a note, it starts on the note. If it's between notes, it impacts the next one coming up."
The bars are REAL (`data_mark_place_2715.json`, cut from the saved reads of Sean's answered pages by `$S/l2715/mkfix.py`): the page rows, the bar's
written events and its marks. Every expected beat is his answer in `data/hand-truth/bars`, or the print where the case says so. The rule's never: a mark is
never moved to another bar, never placed on a note that is not written, never placed by a guess.
"""
from __future__ import annotations

import json
import os
import pathlib
import re
import unittest
from collections import Counter
from types import SimpleNamespace
from unittest import mock

from tools.omr.staged import bar_truth as BT
from tools.omr.staged import export as E
from tools.omr.staged import lilypond as LY
from tools.omr.staged import mark_place as MP
from tools.omr.staged.record import Q

CASES = json.load(open(pathlib.Path(__file__).parent / "data_mark_place_2715.json"))


class _Rec:
    def __init__(self, case):
        self.observations = [r for r in case["rows"] if r["in"] == "observations"]
        self.abstentions = [r for r in case["rows"] if r["in"] == "abstentions"]
        self.verdicts = case["verdicts"]

    def verdicts_of(self, q):
        return [v for v in self.verdicts if v["quantity"] == q]

    def verdict(self, q, sub):
        return next((v for v in self.verdicts if v["quantity"] == q and v["subject"] == sub), None)


def _bar(name, drop=()):
    c = CASES[name]
    page, system, staff, index = (int(t) for t in c["cell"].split("/"))
    made = {}
    lanes = [[made.setdefault(e["id"], dict(e)) for e in lane] for lane in c["lanes"]]
    cell = SimpleNamespace(index=index, directions=[tuple(d) for d in c["directions"]], dropped_heads=[{"sub": s} for s in c["dropped"]], unplaced=[])
    rec = _Rec(c)
    rec.observations = [o for o in rec.observations if o["quantity"] not in drop]
    return rec, SimpleNamespace(page=page, system=system, staff=staff), cell, lanes, c["two_voices"]


def _shown(kind, text):
    if kind == "marking":
        m = json.loads(text)
        return " ".join([m["word"]] + m["dynamics"])
    return json.loads(text)["text"] if kind in ("dynamics_guess", "words_guess") else text


def _beats(name, drop=()):
    """{mark: its beat in the file} and {mark: why}, by the placement alone."""
    del MP.LOG[:]
    rec, run, cell, lanes, two = _bar(name, drop)
    head, at = MP.place(rec, run, cell, lanes[0], lanes if two else None)
    beats = {_shown(k, t): 0.0 for _x, k, t in head}
    for lane in lanes:
        t0 = 0
        for e in lane:
            for _x, k, t in at.get(id(e), ()):
                beats[_shown(k, t)] = t0 / 48.0
            t0 += e["units"]
    return beats, {_shown(r["kind"], t): r["why"] for r, (_x, _k, t) in zip(MP.LOG, cell.directions)}, len(head)


class TestSeansBars(unittest.TestCase):

    def check(self, name, want, why=None):
        beats, reasons, _n = _beats(name)
        for mark, beat in want.items():
            self.assertAlmostEqual(beats[mark], beat, msg="%s: %s stands at %s (%s)" % (name, mark, beats[mark], reasons.get(mark)))
        for mark, r in (why or {}).items():
            self.assertEqual(reasons[mark], r, name)

    def test_a_dynamic_under_the_rest_before_its_note_is_the_notes(self):
        self.check("f_under_the_rest_before_it", {"f": 1.5}, {"f": "next_onset"})

    def test_two_marks_at_one_note_and_the_a2_over_the_first_single_note(self):
        self.check("mf_and_a2_clarinet_70", {"mf": 1.0, "a 2": 1.0})
        self.check("a2_clarinet_75", {"a2": 1.0})

    def test_p_cresc_is_one_marking(self):
        self.check("p_cresc_two_marks", {"p": 0.5, "cresc.": 0.5}, {"cresc.": "with_the_dynamic_before_it"})

    def test_p_dolce_at_the_bars_last_note(self):
        rec, run, cell, lanes, two = _bar("p_dolce_on_the_last_note")
        _head, at = MP.place(rec, run, cell, lanes[0], lanes if two else None)
        self.assertEqual([[t for _x, _k, t in v] for v in at.values()], [["p", "dolce"]])      # his 1.5 is the chord both are printed under

    def test_a_wide_sf_starts_on_the_first_of_the_two_heads_it_stands_over(self):
        self.check("sf_over_two_heads", {"sf": 0.0}, {"sf": "at_first_of_two_notes"})

    def test_a_words_first_letter_on_the_staff_line_is_still_its_first_letter(self):
        self.check("cresc_first_letter_on_the_line", {"cresc": 0.0}, {"cresc": "at_note"})

    def test_a_word_may_begin_at_a_rest(self):
        self.check("cresc_begins_at_a_rest", {"cresc.": 0.0}, {"cresc.": "at_note"})

    def test_a_guessed_word_has_its_own_line_box(self):
        self.check("arco_guessed_word", {"arco": 0.5})

    def test_a_beam_beside_the_letters_is_not_their_ink(self):
        self.check("ff_beside_a_beam", {"ff": 0.5})           # the PRINT: the two letters stand under the first of three notes (his 0 is a carried 0)


class TestTheNevers(unittest.TestCase):

    def test_a_dynamic_with_no_note_after_it_stays_at_the_bars_start(self):
        beats, why, n = _beats("f_after_cresc_under_a_rest")
        self.assertEqual((beats["f"], why["f"], n), (0.0, "under_a_rest_no_note_after", 1))

    def test_a_dynamic_at_a_note_that_is_not_written_is_not_given_to_a_neighbour(self):
        rec, run, cell, lanes, two = _bar("p_at_a_note_not_written")          # two `p`: one at a written note, one at a head the file leaves out (red)
        del MP.LOG[:]
        head, at = MP.place(rec, run, cell, lanes[0], lanes if two else None)
        self.assertEqual((len(head), sum(len(v) for v in at.values())), (1, 1))
        self.assertEqual(sorted(r["why"] for r in MP.LOG), ["its_note_is_not_written", "next_onset"])

    def test_with_no_place_for_the_notes_every_mark_stays_and_says_so(self):
        """The control that can fail: the same bar without the heads' and rests' places on the page."""
        beats, why, _n = _beats("f_under_the_rest_before_it", drop=(Q.GLYPH_BOX, Q.HEAD_INK))
        self.assertEqual((beats["f"], why["f"]), (0.0, "no_note_with_a_place"))

    def test_a_mark_whose_own_place_is_gone_stays_and_says_so(self):
        beats, why, _n = _beats("f_under_the_rest_before_it", drop=(Q.DYNAMIC_LETTER, Q.DYNAMIC_PAGE_READ))
        self.assertEqual((beats["f"], why["f"]), (0.0, "mark_has_no_place"))

    def test_a_note_without_a_place_before_the_next_note_is_not_jumped_over(self):
        """Clarinet 70 without its F's place on the page: the `mf` may not go on to the A after it."""
        rec, run, cell, lanes, two = _bar("mf_and_a2_clarinet_70")
        f3 = [e for e in lanes[0] if e["kind"] == "chord"][1]
        gone = {h["glyph"] for h in f3["noteheads"]}
        rec.observations = [o for o in rec.observations if o["subject"] not in gone]
        rec.abstentions = [o for o in rec.abstentions if o["subject"] not in gone]
        cell.directions = [d for d in cell.directions if d[1] == "dynamics"]
        cell.dropped_heads = []
        del MP.LOG[:]
        head, at = MP.place(rec, run, cell, lanes[0], lanes if two else None)
        self.assertEqual((len(head), at, MP.LOG[0]["why"]), (1, {}, "a_note_before_it_has_no_place"))

    def test_an_a_2_goes_to_the_note_its_own_reader_names(self):
        """2.710 r3's "a 2" carries the head it was found over: that note, whatever the marking's box says; a head the bar does not write is not replaced."""
        for f3, why in ((True, "its_reader_names_the_note"), (False, "its_note_is_not_written")):
            rec, run, cell, lanes, two = _bar("mf_and_a2_clarinet_70")
            chords = [e for e in lanes[0] if e["kind"] == "chord"]
            last = chords[-1]
            key = last["noteheads"][0]["glyph"] if f3 else "glyph/4/1/2/0/999"
            guess = {"text": "a 2", "guess": {"rule": "letter_mold_players", "witness": {"head": key}}}
            cell.directions = [(0.0, "words_guess", json.dumps(guess))]             # its x says the bar's start: not asked
            del MP.LOG[:]
            head, at = MP.place(rec, run, cell, lanes[0], lanes if two else None)
            self.assertEqual(MP.LOG[0]["why"], why)
            self.assertEqual((list(at), len(head)), ([id(last)], 0) if f3 else ([], 1))

    def test_no_mark_is_lost_or_made(self):
        for name in CASES:
            rec, run, cell, lanes, two = _bar(name)
            head, at = MP.place(rec, run, cell, lanes[0], lanes if two else None)
            self.assertEqual(Counter(head + [m for v in at.values() for m in v]), Counter(cell.directions), name)

    def test_red_unread_text_stays_where_it_is(self):
        rec, run, cell, lanes, two = _bar("f_under_the_rest_before_it")
        cell.directions = [(cell.directions[0][0], "words_unread", "unread text")]
        head, at = MP.place(rec, run, cell, lanes[0], lanes if two else None)
        self.assertEqual((head, at), (cell.directions, {}))

    def test_two_of_the_same_dynamic_are_two_places(self):
        """Litolff p5 Cello 145: the bar's two `p` stand at 879 and 976 on the page; looked up by their text both got the second one's place."""
        detail = {"words": [{"text": "p", "x_page": 879.3}, {"text": "p", "x_page": 975.9}]}
        self.assertEqual([w["x_page"] for w in MP.words_in_order(["p", "p"], detail)], [879.3, 975.9])
        self.assertEqual({w.get("text"): w for w in detail["words"]}["p"]["x_page"], 975.9)      # what the writer does with the switch off


class TestTheWriters(unittest.TestCase):
    """The bar's two writers hang the marks on the same events."""

    def _events(self):
        rest = {"kind": "rest", "x_position": 10, "duration_beats": 1, "duration_type": "quarter", "rest": {"duration_type": "quarter"}}
        note = {"kind": "chord", "x_position": 50, "duration_beats": 1, "duration_type": "quarter",
                "noteheads": [{"pitch": "C4", "duration_type": "quarter", "duration_beats": 1}]}
        return rest, note

    def test_the_mark_is_written_just_before_its_note_in_the_music(self):
        rest, note = self._events()
        note["marks_here"] = (1, [(0.0, "dynamics", "f"), (1.0, "words", "arco")])
        out, _units = E._measure_events_xml([rest, note], 4, Counter())
        text = "\n".join(out)
        self.assertLess(text.index("<rest"), text.index("<f/>"))
        self.assertLess(text.index("<f/>"), text.index("arco"))
        self.assertLess(text.index("arco"), text.index("<pitch>"))

    def test_a_rest_both_voices_share_carries_its_mark_once(self):
        rest, note = self._events()
        rest["marks_here"] = (1, [(0.0, "words", "cresc.")])
        a, _ = E._measure_events_xml([rest, note], 4, Counter(), voice=1)
        b, _ = E._measure_events_xml([rest], 4, Counter(), voice=2)
        self.assertEqual(("\n".join(a + b)).count("cresc."), 1)

    def test_lilypond_puts_it_on_the_same_note(self):
        rest, note = self._events()
        note["marks_here"] = (1, [(0.0, "dynamics", "f")])
        got = LY._dyns_of([rest, note], 1, "", Counter())
        self.assertEqual(got[id(rest)], "")
        self.assertTrue(re.search(r"\\f\b", got[id(note)]))
        self.assertNotIn(id(note), LY._dyns_of([rest, note], 2, "", Counter()))      # not the voice it was hung on


class TestTheMeasure(unittest.TestCase):
    """`bar_truth beats`: the score that asks at which beat a mark stands, and why it stands wrong."""

    HIS = "r/4 r/8 G3+G4/8 r/8 r/8"                                       # Brahms p4 Trumpet 68; his f@1.5

    def _cause(self, ours, t, g, his=None):
        return BT._beat_cause(BT.parse_bar(his or self.HIS), BT.parse_bar(ours), t, g)

    def test_a_right_bar_with_the_mark_at_its_start_is_the_marks_place(self):
        self.assertEqual(self._cause(self.HIS, 1.5, 0.0), "place")

    def test_a_missed_rest_before_the_right_note_is_the_bars_lengths(self):
        self.assertEqual(self._cause("r/8 G3+G4/8 r/8 r/8", 1.5, 0.5), "bar_lengths")
        self.assertEqual(self._cause("Ab4/8*3", 0.5, 0.0, his="r/8 Ab4/8*3"), "bar_lengths")       # Litolff p1 Violin I 25

    def test_a_mark_printed_along_a_held_note_is_a_place_not_a_length(self):
        self.assertEqual(self._cause("C6~+En6/2.", 1.5, 0.0, his="C6~+En6/2."), "place")           # Brahms p25 Flute 490, his dim.@1.5

    def test_the_table_keeps_a_2_apart_and_names_each_right_to_wrong(self):
        row = dict(page=4, system=0, staff=7, cell=9, bar="68", staff_name="Trumpet", n=0, red_bar=False)
        was = [dict(row, kind="dynamic", name="f", his=0.0, ours=0.0, verdict="right", cause=None), dict(row, kind="word", name="a2", his=1.0, ours=0.0, verdict="wrong", cause="place")]
        now = [dict(was[0], ours=1.5, verdict="wrong", cause="place"), dict(was[1], ours=1.0, verdict="right", cause=None)]
        lines = BT.beat_lines(now, was)
        self.assertEqual([ln.split()[0] for ln in lines], ["dynamics", "dynamics", "words", "words", "a", "a", "RIGHT->WRONG"])
        self.assertIn("a 2       after  right beat   1", lines[5])


class TestTheSwitch(unittest.TestCase):

    def test_default_on_deny_list(self):
        for value, want in ((None, True), ("", True), ("0", False), ("false", False), ("no", False), ("off", False), ("1", True), ("on", True)):
            with mock.patch.dict(os.environ, {} if value is None else {MP.ENV: value}):
                if value is None:
                    os.environ.pop(MP.ENV, None)
                self.assertEqual(MP.enabled(), want, value)


if __name__ == "__main__":
    unittest.main()
