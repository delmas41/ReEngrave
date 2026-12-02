"""ROADMAP 2.374 r3, STAGED (EVALUATE `respell_accidental` / `apply_printed_accidental`, brought back over the heads INFER pitched by
`carry_clef_past_unread_mark`), flag `OMR_UNREAD_CARRY_ACCIDENTAL`, default OFF.

THE RULE, as a musician says it: "a note sharps or flats exactly as the key and the accidental printed on it say, whoever named its letter."
Never on a pitch still narrowed between two letters; never the header's key after a key printed mid-staff that nobody read.

Controls are Sean's REAL pitch-sheet tiles (answers_pitch_unread_clef_brahms.json): Brahms p10 staff 10/1/3 tiles 4, 10 (D sharp, the sharp
printed on the note, owned by the head), tiles 3 and 13 (B NATURAL -- a key printed mid-staff, boxed `keySharp`, unread: the header's three flats
must NOT reach them); p2 staff 12 tile 23 and p4 staff 3 tile 21 (A flat, the key's three flats, nothing printed on the note). Rows are the
saved gather rows (data/clef_unread_2_374_*) plus the verdict rows ADJUDICATE wrote on the real record (key -3, the accidental owners).
"""
import os
import unittest
from unittest import mock

from tools.omr.staged import consequences  # noqa: F401 -- registers EVALUATE
from tools.omr.staged import evaluate, infer
from tools.omr.staged.record import Log, Outcome, Q, Subject, Verdict
from tools.omr.tests.test_clef_unread_carry_2_374 import _log, _run

ON = {"OMR_CLEF_UNREAD_CARRY": "1", "OMR_UNREAD_CARRY_ACCIDENTAL": "1"}
OFF = {"OMR_CLEF_UNREAD_CARRY": "1", "OMR_UNREAD_CARRY_ACCIDENTAL": "0"}


def _decide(log, subject, quantity, value, **detail):
    return log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(subject), quantity=quantity, outcome=Outcome.DECIDED, value=value,
                              decider="test_real_row", reason="real_record_row", candidates=(), basis=(), detail=detail))


def _run_p10(env, owners=True):
    with mock.patch.dict(os.environ, env):
        log, d, st = _log(10, "staff/10/1/3")
        # real ADJUDICATE rows on the saved record (20261127-night replay): the header key, and two printed sharps owned by their heads
        _decide(log, "staff/10/1/3", Q.KEY_SIGNATURE, -3)
        if owners:
            _decide(log, "glyph/10/1/3/3/11", Q.ACCIDENTAL_OWNER, "glyph/10/1/3/3/7", alteration="#")
            _decide(log, "glyph/10/1/3/6/3", Q.ACCIDENTAL_OWNER, "glyph/10/1/3/6/2", alteration="#")
        _run(log)
    return log


def _alter(log, glyph):
    v = log.verdict(Q.ACCIDENTAL, Subject.from_key(glyph))
    return None if v is None else v.value


class TestUnreadCarryAccidental(unittest.TestCase):
    def test_control_flag_off_the_printed_sharp_is_lost(self):
        """The control must be able to fail: today's file writes the bare letter on Sean's tiles 4 and 10."""
        log = _run_p10(OFF)
        for g in ("glyph/10/1/3/3/7", "glyph/10/1/3/6/2"):
            self.assertEqual(log.verdict(Q.PITCH, Subject.from_key(g)).decider, "infer:carry_clef_past_unread_mark", g)
            self.assertIsNone(_alter(log, g), g)

    def test_flag_on_the_printed_sharp_is_written_and_the_note_stays_guessed(self):
        log = _run_p10(ON)
        for g in ("glyph/10/1/3/3/7", "glyph/10/1/3/6/2"):
            self.assertEqual(_alter(log, g), "#", g)
            v = log.verdict(Q.PITCH, Subject.from_key(g))
            self.assertEqual(v.decider, "infer:carry_clef_past_unread_mark")      # still INFER's labelled guess, never promoted to READ
            self.assertGreaterEqual(len({str(c.value) for c in v.candidates}), 2)  # and it keeps its candidates

    def test_a_key_printed_mid_staff_and_unread_is_not_the_header_key(self):
        """Sean: tiles 3 and 13 are B NATURAL (a key of sharps printed after the double bar). The header's flats must not reach a B after it."""
        for env in (OFF, ON):
            log = _run_p10(env)
            for g in ("glyph/10/1/3/6/9", "glyph/10/1/3/5/11"):
                self.assertEqual(log.verdict(Q.PITCH, Subject.from_key(g)).value[0], "B", g)
                self.assertIsNone(_alter(log, g), g)

    def test_the_second_pass_writes_each_printed_accidental_once(self):
        log = _run_p10(ON)
        for g in ("glyph/10/1/3/3/7", "glyph/10/1/3/6/2"):
            rows = [v for v in log.verdicts(Q.ACCIDENTAL, Subject.from_key(g)) if v.decider == "apply_printed_accidental"]
            self.assertEqual(len(rows), 1, g)


class TestKeyFlatReachesAGuessedNote(unittest.TestCase):
    """Sean's A flat tiles: the key's three flats are READ (-3), nothing printed on the note."""

    def _go(self, env, page, staff, glyph):
        with mock.patch.dict(os.environ, env):
            log, d, st = _log(page, staff)
            _decide(log, staff, Q.KEY_SIGNATURE, -3)
            _run(log)
        return log

    def test_p2_tile_23_a_flat(self):
        g = "glyph/2/1/12/4/0"
        off = self._go(OFF, 2, "staff/2/1/12", g)
        on = self._go(ON, 2, "staff/2/1/12", g)
        self.assertEqual(on.verdict(Q.PITCH, Subject.from_key(g)).value[0], "A")
        self.assertIsNone(_alter(off, g))
        self.assertEqual(_alter(on, g), "b")
        self.assertEqual(on.verdict(Q.PITCH, Subject.from_key(g)).decider, "infer:carry_clef_past_unread_mark")

    def test_p4_tile_21_a_flat(self):
        g = "glyph/4/1/3/8/7"
        off = self._go(OFF, 4, "staff/4/1/3", g)
        on = self._go(ON, 4, "staff/4/1/3", g)
        self.assertEqual(on.verdict(Q.PITCH, Subject.from_key(g)).value[0], "A")
        self.assertIsNone(_alter(off, g))
        self.assertEqual(_alter(on, g), "b")


if __name__ == "__main__":
    unittest.main()
