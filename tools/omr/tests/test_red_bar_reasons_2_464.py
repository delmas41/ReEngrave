"""ROADMAP 2.464: every red bar (unread / red / partial) names the reason it was FIRST lost, and the counter changes no exported byte.

STAGED EXPORT. Each case is a one-staff page built by the export tests' own helper; the control that can fail is a planted refused
head (`ink_is_a_whole_rest` is a head box the export refuses), which must show `box_refused:ink_is_a_whole_rest`, and the same page
without the refusal, which must NOT.
"""
import os
import unittest
from unittest import mock

from tools.omr.staged import export as SX
from tools.omr.staged import red_bar_reasons as RBR
from tools.omr.staged.record import Q
from tools.omr.tests.test_staged_export import QUARTER, _one_staff_page, _vrd

FOUR_FOUR = {"numerator": 4, "denominator": 4, "raw": "4/4"}
FULL = [("C4", QUARTER), ("D4", QUARTER), ("E4", QUARTER), ("F4", QUARTER)]


def _go(page):
    with mock.patch.dict(os.environ, {"OMR_RED_BARS": "1", "OMR_PARTIAL_BARS": "on"}):
        return SX.to_musicxml(page)


def _reasons(rep, kind):
    return rep["red_bar_reasons"][kind]["by_reason"]


class TestFirstLossReason(unittest.TestCase):
    def test_no_box_drawn_names_an_empty_cell(self):
        _, rep = _go(_one_staff_page(notes=[], meter=FOUR_FOUR))
        self.assertEqual(_reasons(rep, "unread"), {"no_box_drawn": 1})
        self.assertEqual(rep["red_bar_reasons"]["unread"]["bars"], rep["unread_empty_bars"]["bars"])

    def test_a_planted_refused_head_names_its_reason(self):
        """The control that can fail: the same one-head page with and without the refusal."""
        plain = _one_staff_page(notes=[("C4", QUARTER)], meter=FOUR_FOUR)
        _, rep0 = _go(plain)
        self.assertNotIn("box_refused:ink_is_a_whole_rest", _reasons(rep0, "unread"))
        page = _one_staff_page(notes=[("C4", QUARTER)], meter=FOUR_FOUR)
        page["record"]["verdicts"].append(_vrd(500, "glyph/0/0/0/0/0", Q.NOTEHEAD_IS_A_WHOLE_REST, True))
        _, rep = _go(page)
        self.assertEqual(rep["unread_empty_bars"]["bars"], 1)
        self.assertEqual(_reasons(rep, "unread"), {"box_refused:ink_is_a_whole_rest": 1})

    def test_a_red_short_bar_is_bar_sum_short(self):
        _, rep = _go(_one_staff_page(notes=FULL[:3], meter=FOUR_FOUR))
        self.assertEqual(_reasons(rep, "red"), {"bar_sum_short_all_read": 1})
        self.assertEqual(rep["red_bar_reasons"]["red"]["bars"], rep["bars_written_red"]["bars"])

    def test_a_red_long_bar_is_bar_sum_long(self):
        _, rep = _go(_one_staff_page(notes=FULL + [("G4", QUARTER)], meter=FOUR_FOUR))
        self.assertEqual(_reasons(rep, "red"), {"bar_sum_long_all_read": 1})

    def test_a_narrowed_value_is_named_before_the_sum(self):
        _, rep = _go(_one_staff_page(notes=[("C4", QUARTER), ("D4", None), ("E4", QUARTER)], meter=FOUR_FOUR))
        kinds = {k: rep["red_bar_reasons"][k]["by_reason"] for k in RBR.KINDS}
        self.assertEqual(sum(sum(v.values()) for v in kinds.values()), 1, kinds)
        self.assertEqual(list(kinds["red"]) + list(kinds["partial"]), ["value_narrowed"], kinds)

    def test_a_bar_that_adds_up_is_in_no_list(self):
        _, rep = _go(_one_staff_page(notes=FULL, meter=FOUR_FOUR))
        self.assertEqual([rep["red_bar_reasons"][k]["bars"] for k in RBR.KINDS], [0, 0, 0])


class TestItChangesNoExportedByte(unittest.TestCase):
    def test_the_file_is_the_same_with_the_counter_off(self):
        for notes in ([], FULL[:3], FULL, [("C4", QUARTER), ("D4", None), ("E4", QUARTER)]):
            page = _one_staff_page(notes=notes, meter=FOUR_FOUR)
            a, _ = _go(page)
            with mock.patch.object(RBR, "classify", lambda *x, **k: {}):
                b, _ = _go(_one_staff_page(notes=notes, meter=FOUR_FOUR))
            self.assertEqual(a, b)


class TestRestrict(unittest.TestCase):
    def test_counts_only_the_sample_pages(self):
        table = {k: {"list": [{"page": 1, "reason": "x"}, {"page": 2, "reason": "x"}, {"page": 2, "reason": "y"}]} for k in RBR.KINDS}
        r = RBR.restrict(table, [2])
        self.assertEqual(r["red"]["bars"], 2)
        self.assertEqual(r["red"]["by_reason"], {"x": 1, "y": 1})


class TestValueNarrowedIsSaidOnlyForANoteTheBarOwns(unittest.TestCase):
    """ROADMAP 2.597: `value_narrowed` = a note or rest the bar OWNS had its length left open. Cells are shaped like real bars of the 2.593 sample
    (Litolff p10 system 1 staff 6 cell 12: an own head narrowed beside boxes another staff owns; p10 system 0 staff 9 cell 10: a box another staff
    owns alone), each box with the fate and duration verdict export files for it."""
    BAR = {"page": 10, "system": 1, "staff": 6, "cell": 12}
    KEY = (10, 1, 6, 12)

    def _loss(self, kind, boxes, fates, verdicts, bar=None):
        cells = {self.KEY: {"head": list(boxes), "rest": []}}
        return RBR.first_loss(kind, dict(self.BAR, **(bar or {})), cells, fates, lambda s: verdicts.get(s), frozenset())

    def test_an_own_head_left_narrowed_keeps_the_word(self):
        v = {"glyph/10/1/6/12/2": {"outcome": "narrowed", "reason": "beams_ambiguous"}}
        self.assertEqual(self._loss("partial", ["glyph/10/1/6/12/2"], {"glyph/10/1/6/12/2": "duration_narrowed"}, v), "value_narrowed")

    def test_boxes_another_staff_owns_never_make_the_word(self):
        subs = ["glyph/10/1/6/12/0", "glyph/10/1/6/12/1"]
        v = {s: {"outcome": "abstained", "reason": "owned_by_another_staff"} for s in subs}
        f = {s: "owned_by_another_staff" for s in subs}
        self.assertEqual(self._loss("red", subs, f, v, bar={"counted_quarters": [3.0], "want_quarters": 4.0}), "bar_sum_short_all_read")
        self.assertEqual(self._loss("unread", subs, f, v), "boxes_written_bar_not_placed")

    def test_a_piece_of_another_mark_beside_a_written_note_never_makes_the_word(self):
        subs = ["glyph/10/1/6/12/0", "glyph/10/1/6/12/1"]
        v = {subs[0]: {"outcome": "abstained", "reason": "not_a_note_mark"}}
        f = {subs[0]: "not_a_notehead:clipped_fragment"}
        self.assertEqual(self._loss("red", subs, f, v, bar={"counted_quarters": [5.0], "want_quarters": 4.0}), "bar_sum_long_all_read")

    def test_a_box_refused_as_a_head_names_the_refusal_not_the_length(self):
        subs = ["glyph/10/1/6/12/0"]
        v = {subs[0]: {"outcome": "abstained", "reason": "not_a_note_mark"}}
        self.assertEqual(self._loss("partial", subs, {subs[0]: "not_a_notehead:too_narrow"}, v), "box_refused:too_narrow")

    def test_CONTROL_the_old_test_said_the_word_for_the_other_staffs_box(self):
        """The control that can fail: the pre-2.597 test (any box of the cell with an open length) calls the other staff's box a narrowed note."""
        subs = ["glyph/10/1/6/12/0"]
        v = {subs[0]: {"outcome": "abstained", "reason": "owned_by_another_staff"}}
        with mock.patch.object(RBR, "_NOT_THIS_BARS_NOTE_REASONS", ()):
            self.assertTrue(RBR._narrowed(subs, lambda s: v.get(s)))                              # neither guard: the old reading
        self.assertFalse(RBR._narrowed(subs, lambda s: v.get(s), {subs[0]: "owned_by_another_staff"}))


if __name__ == "__main__":
    unittest.main()
