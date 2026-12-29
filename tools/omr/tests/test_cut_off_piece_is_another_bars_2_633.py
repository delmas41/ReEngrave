"""ROADMAP 2.633 (`OMR_CUT_OFF_PIECE_IS_ANOTHER_BARS`, STAGED EXPORT, LANDED ON 2026-12-23): a piece of the neighbouring staff's mark, cut off at the
edge of a bar's strip, is not "a glyph of this bar not written" -- it does not stop the bar's two players being placed in time.

THE RULE, as a musician says it: a mark cut off at the edge of a bar's strip is another bar's mark, read where it is whole; never a note of
this bar left unread. NEVER a refused piece of the bar's OWN ink (a head cut inside the strip, a value left open): those still stop the placement.

THE CONTROLS ARE REAL CASES (rule 7): the saved arguments `_place_items_in_time` was called with for Brahms Horn 68 (p4 4/0/6/9) and Clarinet 10
(p1 1/0/2/2), Brahms Oboe 9 (1/0/1/1, a cut-off rest AND two values left open), and three Litolff full-size bars -- captured from the re-adjudicated
12-22 page records (`tools/omr/tests/data_cut_off_piece_2_633.json.gz`, 7 calls, ~4 KB). Each control is shown able to fail: the rule removed
(an empty fate list) puts Horn 68 and Clarinet 10 back in the refused bars."""
import collections
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as E

DATA = pathlib.Path(__file__).resolve().parent / "data_cut_off_piece_2_633.json.gz"
FLAG = E.CUT_OFF_PIECE_IS_ANOTHER_BARS_ENV
REFUSED = "two_voice_bars_not_placed_a_glyph_of_the_bar_was_not_written"


def _fixtures():
    with gzip.open(DATA, "rt") as g:
        return json.load(g)


def _place(name, switch):
    fx = _fixtures()[name]
    # switch "0" = OFF; "1" = ON; None = unset, which since 2026-12-23 is ON
    counters = collections.Counter()
    with mock.patch.dict(os.environ, clear=False):
        # this file tests the 2.633 rule ALONE: 2.687's own rule (`export._players_fill_the_bar`: each player's own notes fill the bar, so no note is missing)
        # places some of these bars for another reason, so its switch is at 0 here.  What it does with them: `test_note_stems_round7_2687.py`
        os.environ["OMR_HEAD_STEM_FROM_THE_NOTE_STEM"] = "0"
        if switch is None:
            os.environ.pop(FLAG, None)
        else:
            os.environ[FLAG] = switch
        placed = E._place_items_in_time([(e, v) for e, v in fx["items"]], fx["judged"], fx["divisions"], fx["unplaced"], counters,
                                        family=fx["family"])
    return placed, counters


class TestTheSwitch(unittest.TestCase):
    def test_it_is_a_deny_list_on_unless_zero_false_no_off(self):
        for v in ("0", "no", "OFF", " False ", "false"):
            with mock.patch.dict(os.environ, {FLAG: v}):
                self.assertFalse(E.cut_off_piece_is_another_bars_enabled(), repr(v))
        for v in ("", "1", "true", "yes", "on", "2", "enabled"):
            with mock.patch.dict(os.environ, {FLAG: v}):
                self.assertTrue(E.cut_off_piece_is_another_bars_enabled(), repr(v))
        with mock.patch.dict(os.environ, clear=False):
            os.environ.pop(FLAG, None)
            self.assertTrue(E.cut_off_piece_is_another_bars_enabled())

    def test_the_fates_are_the_adjudicators_own_reason_words(self):
        from tools.omr.staged import adjudicators  # noqa: F401  (registers every decider)
        from tools.omr.staged.adjudicate import REGISTRY
        from tools.omr.staged.record import Q
        self.assertIn("clipped_fragment", REGISTRY[Q.NOTEHEAD_IS_NOT_A_NOTEHEAD].reasons)
        self.assertIn("rest_clipped_by_crop", REGISTRY[Q.REST_IS_NOT_A_REST].reasons)
        self.assertEqual(E._CUT_BY_THE_STRIPS_EDGE_FATES,
                         {"not_a_notehead:clipped_fragment", "not_a_rest:rest_clipped_by_crop"})


class TestRealBarsAreRefusedOffAndPlacedOn(unittest.TestCase):
    CASES = ("brahms_horn_68", "brahms_clarinet_10", "litolff_rest_cut_at_the_edge")

    def test_off_the_bar_is_refused_by_the_cut_off_piece(self):
        for name in self.CASES:
            placed, ctr = _place(name, "0")
            self.assertIsNone(placed, name)
            self.assertEqual(ctr[REFUSED], 1, name)

    def test_on_and_unset_the_two_players_are_placed_in_time_and_the_piece_is_counted(self):
        for name in self.CASES:
            for sw in ("1", None):
                self._on(name, sw)

    def _on(self, name, sw):
        placed, ctr = _place(name, sw)
        self.assertIsNotNone(placed, name)
        self.assertEqual(len(placed), 2, name)
        self.assertEqual(ctr[REFUSED], 0, name)
        self.assertEqual(ctr["two_voice_bars_placed_past_a_cut_off_piece"], 1, name)
        self.assertEqual(ctr["two_voice_cut_off_pieces_not_counted"], len(_fixtures()[name]["unplaced"]), name)

    def test_the_control_can_fail_with_the_rule_removed(self):
        """Horn 68 and Clarinet 10 are placed ONLY because the fate list holds the cut-off reasons: empty it and they are refused again."""
        with mock.patch.object(E, "_CUT_BY_THE_STRIPS_EDGE_FATES", frozenset()):
            for name in ("brahms_horn_68", "brahms_clarinet_10"):
                placed, ctr = _place(name, "1")
                self.assertIsNone(placed, name)
                self.assertEqual(ctr[REFUSED], 1, name)


class TestNeverTheBarsOwnInk(unittest.TestCase):
    OWN = ("brahms_oboe_9_scrap_and_open_value", "brahms_bar_with_one_open_value", "litolff_scrap_and_open_rest_value",
           "litolff_three_scraps_and_open_value")

    def test_a_bar_with_a_cut_off_piece_and_an_own_ink_refusal_stays_refused_on(self):
        for name in self.OWN:
            for sw in ("0", "1", None):
                placed, ctr = _place(name, sw)
                self.assertIsNone(placed, (name, sw))
                self.assertEqual(ctr[REFUSED], 1, (name, sw))
                self.assertEqual(ctr["two_voice_bars_placed_past_a_cut_off_piece"], 0, (name, sw))

    def test_oboe_9_holds_a_cut_off_rest_and_two_open_values_so_the_control_is_a_mixed_bar(self):
        reasons = [u["reason"] for u in _fixtures()["brahms_oboe_9_scrap_and_open_value"]["unplaced"]]
        self.assertEqual(sorted(set(reasons)), ["duration_narrowed", "not_a_rest:rest_clipped_by_crop"])

    def test_this_control_can_fail_a_bar_of_cut_off_pieces_alone_is_placed(self):
        """The same Oboe 9 bar with its two open values taken away is a bar of cut-off pieces alone: placement is then NOT refused by them
        (it may still be refused by something else, which is not what this checks). Shows the refusal above is the values', not the rest's."""
        fx = _fixtures()["brahms_oboe_9_scrap_and_open_value"]
        only_cut = [u for u in fx["unplaced"] if u["reason"] in E._CUT_BY_THE_STRIPS_EDGE_FATES]
        ctr = collections.Counter()
        with mock.patch.dict(os.environ, {FLAG: "1"}):
            E._place_items_in_time([(e, v) for e, v in fx["items"]], fx["judged"], fx["divisions"], only_cut, ctr, family=fx["family"])
        self.assertEqual(ctr[REFUSED], 0)

    def test_a_piece_refused_for_any_other_reason_is_not_set_aside(self):
        for reason in ("not_a_notehead:head_cut_piece", "not_a_notehead:too_narrow", "not_a_rest:rest_outside_its_staff",
                       "not_a_rest:rest_is_the_flag_of_a_stem", "duration_narrowed", "not_a_notehead:on_a_read_meter"):
            with mock.patch.dict(os.environ, {FLAG: "1"}):
                kept, cut = E._glyphs_of_this_bar_not_written([{"reason": reason}])
            self.assertEqual((len(kept), cut), (1, 0), reason)

    def test_off_nothing_is_set_aside(self):
        with mock.patch.dict(os.environ, {FLAG: "0"}):
            u = [{"reason": "not_a_rest:rest_clipped_by_crop"}, {"reason": "not_a_notehead:clipped_fragment"}]
            kept, cut = E._glyphs_of_this_bar_not_written(u)
        self.assertEqual((len(kept), cut), (2, 0))


if __name__ == "__main__":
    unittest.main()
