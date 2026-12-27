"""ROADMAP 2.684 (a), STAGED EVALUATE (`consequences._key_mark_stands_where_a_key_can`, read by `_key_printed_unread_before`, the 2.374 r3
guard that keeps the header's key off a pitch INFER wrote after an unread clef when a key was printed later on the staff and not read),
flag `OMR_KEY_ON_INFERRED_PITCH`, default OFF.

THE RULE, as a musician says it: the key printed in a staff stands IN that staff; a flat three spaces below it is not a key printed on it,
so it never stops the key in force from reaching a note. Never drops a sign with no reading of its own place; never one in or next to
the staff.

REAL rows (fixture `key_on_inferred_pitch_2684.json.gz`): full-size Litolff p3 Bassoon bars 111-112, where Sean has B-flat 3 and E-flat 3
and the file writes B3 and E3 -- the keyFlat boxes of cells 8-10 stand 14.4-14.9 steps from the top line (the next staff's signs). The
control: a keyFlat box ON its staff (p2 staff/2/0/10, place -1.34) still counts with the switch ON.
"""
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import consequences as C
from tools.omr.staged.record import Log, Subject

FIX = pathlib.Path(__file__).resolve().parent / "fixtures" / "key_on_inferred_pitch_2684.json.gz"
ON = {C.KEY_ON_INFERRED_PITCH_ENV: "1", "OMR_UNREAD_CARRY_ACCIDENTAL": "1"}
#: landing run 11 (2026-12-27): the switch is ON by default; "today's" arm is the switch set explicitly OFF
UNSET = {C.KEY_ON_INFERRED_PITCH_ENV: "0", "OMR_UNREAD_CARRY_ACCIDENTAL": "1"}


def _fx():
    return json.loads(gzip.decompress(FIX.read_bytes()))


def _log(rows):
    log = Log()
    for o in rows:
        log.observe(Subject.from_key(o["subject"]), o["quantity"], o["value"], reader=o["reader"] or "fixture", frame=o["frame"] or "cell:0",
                    **(o["detail"] or {}))
    log.freeze()
    return log


class TestKeyOnInferredPitch(unittest.TestCase):
    def setUp(self):
        os.environ.pop(C.KEY_ON_INFERRED_PITCH_ENV, None)

    def test_switch_is_on_by_default_and_an_explicit_off_works(self):
        self.assertTrue(C.key_on_inferred_pitch_enabled())            # landing run 11: ON by default (deny-list)
        for off in ("0", "false", "no", "off"):
            with mock.patch.dict(os.environ, {C.KEY_ON_INFERRED_PITCH_ENV: off}):
                self.assertFalse(C.key_on_inferred_pitch_enabled(), off)

    def test_unset_the_signs_below_the_staff_stop_the_key(self):
        """The control must be able to fail: today the guard fires for every head INFER pitched in bar 111 (its flats are lost)."""
        fx = _fx()
        log = _log(fx["bassoon"])
        with mock.patch.dict(os.environ, UNSET):
            for h in fx["bassoon_heads"]:
                self.assertTrue(C._key_printed_unread_before(log, Subject.from_key("staff/3/1/3"), Subject.from_key(h)), h)

    def test_on_a_sign_three_spaces_below_is_no_key_of_this_staff(self):
        fx = _fx()
        log = _log(fx["bassoon"])
        with mock.patch.dict(os.environ, ON):
            for g in ("glyph/3/1/3/8/4", "glyph/3/1/3/9/4", "glyph/3/1/3/10/4"):
                self.assertFalse(C._key_mark_stands_where_a_key_can(log, Subject.from_key(g)), g)
            for h in fx["bassoon_heads"]:
                self.assertFalse(C._key_printed_unread_before(log, Subject.from_key("staff/3/1/3"), Subject.from_key(h)), h)

    def test_on_a_sign_on_its_staff_still_counts(self):
        fx = _fx()
        log = _log(fx["control"])
        with mock.patch.dict(os.environ, ON):
            self.assertTrue(C._key_mark_stands_where_a_key_can(log, Subject.from_key("glyph/2/0/10/4/0")))
            self.assertTrue(C._key_printed_unread_before(log, Subject.from_key("staff/2/0/10"), Subject.from_key(fx["control_head"])))

    def test_on_no_place_row_keeps_todays_answer(self):
        fx = _fx()
        rows = [r for r in fx["bassoon"] if r["quantity"] == "glyph_box"]
        log = _log(rows)
        with mock.patch.dict(os.environ, ON):
            self.assertTrue(C._key_mark_stands_where_a_key_can(log, Subject.from_key("glyph/3/1/3/8/4")))


if __name__ == "__main__":
    unittest.main()
