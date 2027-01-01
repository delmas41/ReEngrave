"""ROADMAP 2.724 (a) (`OMR_SECOND_PLAYER_OVER_A_GUESSED_LENGTH`, STAGED EXPORT, built OFF 2026-12-29): where the only thing in the way of the second
player's line is a length we GUESSED, and with that guess each player's line fills the bar exactly, the second player's notes are written, in blue.

Sean 2026-12-29, shown Litolff p3 Clarinets bar 110 and asked "Yes, in blue" or "No, leave them out, as we do now": *"Yes"*.
NEVER where a length was not read at all; never where a player's line comes out short or long; never plain; never a read note moved.

THE CASES ARE REAL (rule 7): the arguments `_place_items_in_time` was called with (`data_second_player_guessed_length_2_724.json`). `clarinets_110` is
HIS bar as it stood when he was asked: page 3 re-read from its saved gather on the tree and switches the question was cut from (landing run 19 with
2.714 round 1, commit dd01deef1); today's reader reads that length, so today's record no longer holds the case. The others are from the saved
reads of 2026-12-29, except two from the night of 2026-12-26: `brahms_p5_cello_92`, and `litolff_p0_forward`, whose list of unwritten glyphs is emptied here, because in the real
bar that older refusal comes first and this rule's own never would not be reached."""
import collections
import copy
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as E

DATA = pathlib.Path(__file__).resolve().parent / "data_second_player_guessed_length_2_724.json"
FLAG = E.SECOND_PLAYER_OVER_A_GUESSED_LENGTH_ENV
RULE = E.SECOND_PLAYER_OVER_A_GUESSED_LENGTH_RULE
REFUSED = "two_voice_bars_not_placed_a_value_was_not_read"
PLACED = "two_voice_bars_placed_over_a_guessed_length"
LEFT = "two_voice_bars_over_a_guessed_length_left_"
CASES = json.loads(DATA.read_text())


def _place(case, switch="1", blue_copies=None):
    """`blue_copies`: None = ask the copy's writer as it stands; True / False = as if it did / did not keep the guess."""
    c = copy.deepcopy(CASES[case]) if isinstance(case, str) else copy.deepcopy(case)
    counters = collections.Counter()
    items = [(e, v) for e, v in c["items"]]
    with mock.patch.dict(os.environ, clear=False):
        os.environ.pop(FLAG, None)
        if switch is not None:
            os.environ[FLAG] = switch
        ctx = mock.patch.object(E, "_copies_come_out_blue", return_value=blue_copies) if blue_copies is not None else mock.MagicMock()
        with ctx:
            placed = E._place_items_in_time(items, c["judged"], c["divisions"], c["unplaced"], counters, family=c["family"])
    return placed, counters, items


def _copies(placed):
    return [e for st in placed for e in st if e["kind"] == E.UNISON_COPY_KIND]


class TestTheSwitch(unittest.TestCase):
    def test_on_unset_and_zero_turns_it_off(self):
        for v, want in (("", True), ("0", False), ("off", False), ("no", False), ("2", True), ("1", True), ("true", True), (" ON ", True), ("yes", True)):
            with mock.patch.dict(os.environ, {FLAG: v}):
                self.assertEqual(E.second_player_over_a_guessed_length_enabled(), want, repr(v))

    def test_switched_off_every_case_is_left_as_it_was(self):
        for name in CASES:
            placed, ctr, _ = _place(name, switch="0", blue_copies=True)
            self.assertIsNone(placed, name)
            self.assertEqual(dict(ctr), {REFUSED: 1}, name)


class TestHisBar(unittest.TestCase):
    def test_clarinets_110_is_placed_and_its_copy_is_a_guess_with_the_candidates(self):
        placed, ctr, items = _place("clarinets_110", blue_copies=True)
        self.assertIsNotNone(placed)
        self.assertEqual(ctr[PLACED], 1)
        want = 2 * CASES["clarinets_110"]["divisions"]                                    # 2/4
        for st in placed:                                                                 # each player's line fills the bar exactly
            self.assertEqual(sum(E._event_units(e, CASES["clarinets_110"]["divisions"]) for e in st), want)
        guessed = [e for e, _v in items if not E._event_duration_certain(e)]
        self.assertEqual(len(guessed), 1)                                                 # the chord he was shown
        self.assertEqual(sorted(h["pitch"] for h in guessed[0]["noteheads"]), ["A4", "F5"])
        self.assertTrue(_copies(placed))
        for c in _copies(placed):
            self.assertEqual((c["guess"]["rule"], c["guess"]["quantity"]), (RULE, "duration"))
            self.assertEqual(c["guess"]["candidates"], E._length_guesses(guessed[0])[0]["candidates"])
            self.assertTrue(c["guess"]["candidates"])

    def test_while_the_copys_writer_drops_the_guess_the_bar_is_left_and_counted(self):
        placed, ctr, _ = _place("clarinets_110", blue_copies=False)
        self.assertIsNone(placed)
        self.assertEqual(dict(ctr), {REFUSED: 1, LEFT + "its_copy_would_be_written_plain": 1})

    def test_the_copys_writer_keeps_the_guess(self):
        """The writer itself, not a stand-in: his bar is placed, and the not-printed F5 comes out blue with its candidates."""
        placed, _ctr, _ = _place("clarinets_110")
        self.assertIsNotNone(placed)
        (cp,) = _copies(placed)
        xml = "".join(E._unison_copy_lines(cp, CASES["clarinets_110"]["divisions"], 1))
        for want in ('print-object="no"', E.GUESS_COLOR, "<step>F</step>", RULE, '"candidates"'):
            self.assertIn(want, xml)
        cp.pop("guess")                                                                   # a copy that rests on nothing guessed stays as it was
        self.assertNotIn(E.GUESS_COLOR, "".join(E._unison_copy_lines(cp, CASES["clarinets_110"]["divisions"], 1)))

    def test_never_plain_whatever_the_writer_does_today(self):
        """With the writer as it stands: either the bar is left, or every copy of it comes out blue."""
        for name, c in CASES.items():
            placed, _ctr, _ = _place(name)
            for cp in _copies(placed or []):
                self.assertIn(E.GUESS_COLOR, "".join(E._unison_copy_lines(cp, c["divisions"], 2)), name)


class TestWhereEachPlayersNotesArePrinted(unittest.TestCase):
    def test_a_bar_that_needs_no_copy_is_placed_with_the_writer_as_it_stands(self):
        for name in ("litolff_p5_two_notes", "litolff_p9_two_notes_each", "brahms_p0_four_notes_each"):
            placed, ctr, items = _place(name, blue_copies=False)
            self.assertIsNotNone(placed, name)
            self.assertEqual(ctr[PLACED], 1, name)
            self.assertEqual(sorted(id(e) for st in placed for e in st), sorted(id(e) for e, _v in items), name)   # all of them, once

    def test_no_mark_is_changed(self):
        """The guess stands on the note already: nothing is chosen here, and a read note keeps what it was read as."""
        for name, c in CASES.items():
            _placed, _ctr, items = _place(name, blue_copies=True)
            for (now, _v), (was, _w) in zip(items, c["items"]):
                self.assertEqual({k: now.get(k) for k in ("duration_beats", "duration_type", "dots", "noteheads", "rest")},
                                 {k: was.get(k) for k in ("duration_beats", "duration_type", "dots", "noteheads", "rest")}, name)


class TestItsNevers(unittest.TestCase):
    def test_a_bar_the_guess_does_not_fill_is_left(self):
        placed, ctr, _ = _place("litolff_p9_does_not_fill", blue_copies=True)
        self.assertIsNone(placed)
        self.assertEqual(ctr[PLACED], 0)

    def test_a_player_whose_time_nobody_accounts_for_is_left(self):
        """Litolff p0: a guessed half over a quarter. One player's line comes out a quarter short."""
        placed, ctr, _ = _place("litolff_p0_forward", blue_copies=True)
        self.assertIsNone(placed)
        self.assertEqual(ctr[LEFT + "a_players_line_comes_out_short"], 1)

    def test_two_players_worked_out_from_a_rest_over_a_note_are_not_two_players_here(self):
        """Brahms p5 Cello bar 92 (his truth: Bb2 quarter, eighth rest, Bb2 eighth, two eighth rests, one line): one rest of the bar is our invention. The bar's sum was the only proof
        that two players stand there; over a guessed length it took the red mark off the bar and hid that rest. Able to fail: the same bar with
        every note given a player is placed."""
        placed, ctr, _ = _place("brahms_p5_cello_92", blue_copies=True)
        self.assertIsNone(placed)
        self.assertEqual(dict(ctr), {REFUSED: 1})
        named = copy.deepcopy(CASES["brahms_p5_cello_92"])
        named["items"] = [[e, 0 if v is None and e["kind"] == "chord" else v] for e, v in named["items"]]
        self.assertIsNotNone(_place(named, blue_copies=True)[0])

    def _spoiled(self, spoil):
        c = copy.deepcopy(CASES["clarinets_110"])
        for e, _v in c["items"]:
            if not E._event_duration_certain(e):
                spoil(e)
        return _place(c, blue_copies=True)

    def test_his_bar_with_the_length_not_read_at_all_is_left(self):
        for what, spoil in (("no candidates", lambda e: [h["guess"].update(candidates=[]) for h in e["noteheads"] if h.get("guess")]),
                            ("no length", lambda e: e.update(duration_beats=None)),
                            ("a note beside it unread", lambda e: e.update(unread_mate_beside=True))):
            placed, ctr, _ = self._spoiled(spoil)
            self.assertIsNone(placed, what)
            self.assertEqual(dict(ctr), {REFUSED: 1}, what)

    def test_his_bar_with_another_length_no_longer_fills_and_is_left(self):
        placed, ctr, _ = self._spoiled(lambda e: (e.update(duration_beats=1.0, duration_type="quarter"),
                                                  [h.update(duration_beats=1.0, duration_type="quarter") for h in e["noteheads"]]))
        self.assertIsNone(placed)
        self.assertEqual(ctr[PLACED], 0)


if __name__ == "__main__":
    unittest.main()
