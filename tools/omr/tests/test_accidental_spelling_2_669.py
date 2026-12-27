"""ROADMAP 2.669 -- the three accidental rules, each built OFF behind its own switch (allow-list).

  * `OMR_SIGNED_SPELLING_FIRST` (rule 1): EVALUATE `respell_accidental` narrows, INFER `choose_signed_spelling`, EXPORT `signed_spelling_guess_of`.
  * `OMR_OTHER_STAFF_SIGN` (rule 2): EVALUATE `narrow_by_another_staffs_sign`, INFER `choose_other_staff_sign`, EXPORT `other_staff_sign_guess_of`.
  * `OMR_SIGN_HEIGHT_FROM_INK` (rule 3): ADJUDICATE `ownership._sign_height_of` (`sign_height_ink`).

This file holds the switch tests and the pure arithmetic each rule rests on; the rules on Sean's judged bars are in
`test_accidental_spelling_2_669_cases.py` (real saved rows cut from the case book)."""

import os
import unittest
from unittest import mock

from tools.omr.staged import evaluate as E
from tools.omr.staged import infer as I
from tools.omr.staged import other_staff_sign as OS
from tools.omr.staged import sign_height_ink as SH
from tools.omr.staged import signed_spelling as SS

SWITCHES = (SS.ENV, OS.ENV, SH.ENV)


class TestSwitchesAreBuiltOff(unittest.TestCase):
    def test_rules_1_and_2_are_on_unset_and_off_only_by_the_deny_list(self):
        """Landing run 11 (2026-12-27): rules 1 and 2 land ON by default; only 0/false/no/off turn one off."""
        for env, fn in ((SS.ENV, SS.enabled), (OS.ENV, OS.enabled)):
            for val in (None, "", "1", "yess", "ON!"):
                e = {k: v for k, v in os.environ.items() if k not in SWITCHES}
                if val is not None:
                    e[env] = val
                with mock.patch.dict(os.environ, e, clear=True):
                    self.assertTrue(fn(), (env, val))
            for val in ("0", "off", "no", "false"):
                with mock.patch.dict(os.environ, {env: val}):
                    self.assertFalse(fn(), (env, val))

    def test_rule_3_stays_off_unset_empty_and_typos(self):
        """Rule 3 (`OMR_SIGN_HEIGHT_FROM_INK`) stays OFF (the manager's ruling): an allow-list."""
        for env, fn in ((SH.ENV, SH.enabled),):
            for val in (None, "", "0", "off", "yess", "ON!"):
                e = {k: v for k, v in os.environ.items() if k not in SWITCHES}
                if val is not None:
                    e[env] = val
                with mock.patch.dict(os.environ, e, clear=True):
                    self.assertFalse(fn(), (env, val))
            for val in ("1", "true", "yes", "on", "ON"):
                with mock.patch.dict(os.environ, {env: val}):
                    self.assertTrue(fn(), (env, val))

    def test_infer_switches_read_the_same_predicates(self):
        with mock.patch.dict(os.environ, {SS.ENV: "1", OS.ENV: "1"}):
            self.assertTrue(I.SIGNED_SPELLING_SWITCH() and I.OTHER_STAFF_SIGN_SWITCH())
        e = {k: v for k, v in os.environ.items() if k not in SWITCHES}
        with mock.patch.dict(os.environ, e, clear=True):
            self.assertTrue(I.SIGNED_SPELLING_SWITCH() and I.OTHER_STAFF_SIGN_SWITCH())      # ON by default since landing run 11
        with mock.patch.dict(os.environ, dict(e, **{SS.ENV: "0", OS.ENV: "0"}), clear=True):
            self.assertFalse(I.SIGNED_SPELLING_SWITCH() or I.OTHER_STAFF_SIGN_SWITCH())

    def test_switched_off_the_plans_are_empty(self):
        e = {k: v for k, v in os.environ.items() if k not in SWITCHES}
        e.update({SS.ENV: "0", OS.ENV: "0"})       # landing run 11: OFF is the switch set off, not unset
        with mock.patch.dict(os.environ, e, clear=True):
            self.assertEqual(SS.open_signs_on_staff(None, None), {})
            self.assertEqual(OS.system_plan(None, None), {})


class TestRule2RunsAfterEverySign(unittest.TestCase):
    def test_order(self):
        E._ensure_rules()
        order = [r.consequence.value for r in E.execution_order()]
        i = order.index("narrow_by_another_staffs_sign")
        self.assertGreater(i, order.index("apply_printed_accidental"))
        self.assertGreater(i, order.index("apply_sign_read_before_its_note"))
        self.assertGreater(i, order.index("move_glyph"))
        self.assertGreater(i, order.index("carry_part_transposition"))
        self.assertLess(i, order.index("settle_arc_by_sounding"))


class TestSoundingPitch(unittest.TestCase):
    """The note names Probe DB's reads rest on (its `READS` list, 12-26): a B-flat clarinet's written C-sharp sounds B (Clarinets 18 against
    the bassoons' B), its G-sharp sounds F-sharp (Clarinet 155 against the oboe's F-sharp)."""

    BB_CLARINET = {"diatonic": -1, "chromatic": -2, "octave_change": 0}
    F_HORN = {"diatonic": -4, "chromatic": -7, "octave_change": 0}

    def test_b_flat_clarinet(self):
        self.assertEqual(OS.sounding("C", 4, 1, self.BB_CLARINET), ("B", 3, 0))
        self.assertEqual(OS.sounding("G", 4, 1, self.BB_CLARINET), ("F", 4, 1))
        self.assertEqual(OS.sounding("C", 5, 0, self.BB_CLARINET), ("B", 4, -1))

    def test_horn_in_f_and_concert(self):
        self.assertEqual(OS.sounding("F", 4, 0, self.F_HORN), ("B", 3, -1))
        self.assertEqual(OS.sounding("A", 4, -1, {"diatonic": 0, "chromatic": 0}), ("A", 4, -1))


class _Row:
    def __init__(self, value=None, detail=None, id="r"):
        self.value, self.detail, self.id = value, detail or {}, id


class TestHeightFromInk(unittest.TestCase):
    """Probe DG round 5's formula (`own4.py`): the filed position moved by how far the ink's middle stands from the box's anchor, less the
    page's learned place of the sign beside its note."""

    def test_reading_must_share_half_its_ink_with_the_box(self):
        box = "glyph/5/0/2/3/7"
        rows = [_Row(detail={"kind": "sharp", "extent": [1, 2, 3, 4], "centre": [10, 100], "signs_on_this_ink": [{"subject": box, "kind": "sharp", "share": 0.4}]}),
                _Row(detail={"kind": "sharp", "extent": [1, 2, 3, 4], "centre": [10, 120], "signs_on_this_ink": [{"subject": box, "kind": "sharp", "share": 0.6}]}, id="b")]
        self.assertEqual(SH.ink_reading_of_box(rows, box).id, "b")
        self.assertIsNone(SH.ink_reading_of_box(rows[:1], box))
        self.assertIsNone(SH.ink_reading_of_box([_Row(value="census", detail={"places": {}})], box))

    def test_place_from_census_then_row(self):
        row = _Row(detail={"place": {"up_down": 0.25}})
        self.assertEqual(SH.place_dy([_Row(value="census", detail={"places": {"sharp": {"dy": 0.1}}})], "sharp", row), 0.1)
        self.assertEqual(SH.place_dy([_Row(value="census", detail={"places": {"flat": {"dy": -0.4}}})], "sharp", row), 0.25)
        self.assertIsNone(SH.place_dy([], "sharp", _Row()))

    def test_height(self):
        # box in cell: y=50, h=20 for page y 500..540 (scale 0.5); anchor at y0 + 0.5*(y1-y0) = 60; space 10 -> half-step 5
        box = _Row(value=["accidentalSharp", 0, 50, 10, 20], detail={"bbox_page_px": [0, 500, 10, 540]})
        ink = _Row(detail={"centre": [5, 530]})                  # page 530 -> cell 65: 5 px (one half-step) below the anchor
        got = SH.height(4.0, {"y0": 50, "y1": 70, "anchor_fraction": 0.5}, box, ink, 0.0, 10.0)
        self.assertAlmostEqual(got, 5.0)
        got = SH.height(4.0, {"y0": 50, "y1": 70, "anchor_fraction": 0.5}, box, ink, 0.5, 10.0)
        self.assertAlmostEqual(got, 4.0)                          # the page prints the sign half a space below its note
        self.assertIsNone(SH.height(4.0, {"y0": 50, "y1": 70}, _Row(value=["x", 0, 50, 10, 20]), ink, 0.0, 10.0))


if __name__ == "__main__":
    unittest.main()
