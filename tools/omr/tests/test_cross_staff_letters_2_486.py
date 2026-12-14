"""ROADMAP 2.486: a pitch whose accidental was not read is written GUESSED where another staff sounds the same letter at the same moment
with a different accidental (`cross_staff_letters`, flag `OMR_CROSS_STAFF_LETTER_DOUBT`, default OFF).

The real case (Sean's bar truth, Litolff p3 bar 52, `data/hand-truth/bars/imslp984073/3.json` on the bar-truth branch): the viola prints
G-flat (Gb3 at beats 1 and 1.5); the 12-13 night wrote G3 plain, no sign read on it, while the oboe and clarinet sound G-flat with their
printed flats at the same moment. The never-cases: a note whose own sign was read; a staff that prints no key in a keyed movement (the
trumpets and timpani of Litolff p2 bars 18-21, right notes the first measure turned blue before they were left out)."""
import os
import unittest

from tools.omr.staged import cross_staff_letters as C


def _part(pid, fifths, notes, number="52"):
    """notes: (glyph, step, alter, octave, duration, chord) in order, divisions 4 (a quarter = 4)."""
    body = []
    for g, step, alter, octave, dur, chord in notes:
        alt = "<alter>%d</alter>" % alter if alter else ""
        body.append('      <note %s="%s">%s<pitch><step>%s</step>%s<octave>%d</octave></pitch><duration>%d</duration>'
                    '<voice>1</voice><type>eighth</type></note>' % (C.STAMP, g, "<chord/>" if chord else "", step, alt, octave, dur))
    key = "<attributes><key><fifths>%d</fifths></key></attributes>" % fifths if fifths is not None else ""
    return '<part id="%s">\n    <measure number="%s">%s\n%s\n    </measure>\n</part>' % (pid, number, key, "\n".join(body))


# Litolff p3 bar 52 as the 12-13 night wrote it (three eighths from the half-beat; Oboe's Gb5 carries its read flat)
VIOLA = _part("P9", -3, [("va/r", "E", -1, 3, 2, False), ("va/1", "G", 0, 3, 2, False), ("va/2", "G", 0, 3, 2, False)])
OBOE = _part("P2", -3, [("ob/0", "G", -1, 5, 8, False)])
SIGNED = {"ob/0"}


class CrossStaffLetters(unittest.TestCase):
    def test_flag_default_off(self):
        old = os.environ.pop(C.ENV, None)
        try:
            self.assertFalse(C.enabled())
            os.environ[C.ENV] = "0"
            self.assertFalse(C.enabled())
            os.environ[C.ENV] = "1"
            self.assertTrue(C.enabled())
        finally:
            os.environ.pop(C.ENV, None)
            if old is not None:
                os.environ[C.ENV] = old

    def test_real_case_viola_g_against_oboe_g_flat(self):
        notes = [C._notes_of_part(VIOLA), C._notes_of_part(OBOE)]
        got = C.clashes(notes, ["Viola", "Oboe"], lambda g: g in SIGNED)
        self.assertEqual(sorted(g for _, g in got), ["va/1", "va/2"])
        guess = got[(0, "va/1")]
        self.assertEqual(guess["chosen"]["value"], "G3")
        self.assertEqual([c["value"] for c in guess["candidates"]], ["G3", "Gb3"])
        self.assertEqual(guess["witnesses"], ["Oboe"])

    def test_never_a_note_whose_own_sign_was_read(self):
        notes = [C._notes_of_part(VIOLA), C._notes_of_part(OBOE)]
        got = C.clashes(notes, ["Viola", "Oboe"], lambda g: g in SIGNED | {"va/1", "va/2"})
        self.assertEqual(got, {})

    def test_control_same_accidental_is_no_clash(self):
        viola_right = _part("P9", -3, [("va/1", "G", -1, 3, 4, False)])
        got = C.clashes([C._notes_of_part(viola_right), C._notes_of_part(OBOE)], ["Viola", "Oboe"], lambda g: g in SIGNED)
        self.assertEqual(got, {})

    def test_never_apart_in_time(self):
        late = _part("P2", -3, [("ob/r", "C", 0, 5, 8, False), ("ob/0", "G", -1, 5, 8, False)])
        early = _part("P9", -3, [("va/1", "G", 0, 3, 8, False)])
        got = C.clashes([C._notes_of_part(early), C._notes_of_part(late)], ["Viola", "Oboe"], lambda g: g in SIGNED)
        self.assertEqual(got, {})

    def test_never_a_staff_with_no_key_in_a_keyed_movement(self):
        # Litolff p2 bar 18: the trumpets print no key (written G = sounding G); compared as if transposed they clashed with read signs
        trumpet = _part("P6", 0, [("tr/1", "G", 0, 4, 8, False)])
        strings = _part("P8", -3, [("vn/1", "G", 1, 4, 8, False)])
        got = C.clashes([C._notes_of_part(trumpet), C._notes_of_part(strings), C._notes_of_part(OBOE)],
                        ["Trumpet", "Violin", "Oboe"], lambda g: g == "vn/1")
        self.assertNotIn((0, "tr/1"), got)

    def test_transposing_staff_compared_at_sounding_pitch(self):
        # a clarinet in B-flat prints one flat where the movement prints three; its written A sounds G
        clar_a = _part("P3", -1, [("cl/1", "A", 0, 4, 8, False)])
        clar_ab = _part("P3", -1, [("cl/1", "A", -1, 4, 8, False)])
        self.assertIn((0, "cl/1"), C.clashes([C._notes_of_part(clar_a), C._notes_of_part(OBOE)], ["Clarinet", "Oboe"], lambda g: g in SIGNED))
        self.assertEqual(C.clashes([C._notes_of_part(clar_ab), C._notes_of_part(OBOE)], ["Clarinet", "Oboe"], lambda g: g in SIGNED), {})

    def test_mark_writes_blue_keeps_pitch_and_strips_the_stamp(self):
        counters = {}
        import collections
        counters = collections.Counter()
        out = C.mark([VIOLA, OBOE], ["Viola", "Oboe"], lambda g: g in SIGNED, counters, "#1F6FEB")
        self.assertNotIn(C.STAMP + "=", "".join(out))
        self.assertEqual(out[0].count('color="#1F6FEB"'), 2)
        self.assertEqual(counters["guessed_by_rule:" + C.RULE], 2)
        self.assertEqual(C.strip(OBOE), out[1])
        import re
        pitches = lambda x: re.findall(r"<step>\w</step>(?:<alter>-?\d</alter>)?<octave>\d</octave>", x)
        self.assertEqual(pitches(VIOLA), pitches(out[0]))


if __name__ == "__main__":
    unittest.main()
