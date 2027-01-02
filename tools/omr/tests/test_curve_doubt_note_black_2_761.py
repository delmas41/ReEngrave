"""ROADMAP 2.761 (`OMR_CURVE_DOUBT_LEAVES_ITS_NOTE_BLACK`, built OFF; Sean 2027-01-01 "Leave note black."): where only a tie or slur is guessed, the
curve is blue and its note black; a note with a doubt of its own stays blue. The cases are real notes of the saved reads of 12-31, decided again
on this tree and exported with the switch OFF (`data_curve_doubt_2_761.json`):
  - Litolff p3 Oboe, a half note A blue only for its tie (Probe EM crop 1);
  - Brahms p5 Violin, the lower E flat of a held chord (Probe EM crop 2);
  - the control: a note with a guess of its own AND a doubted curve."""
import collections
import json
import os
import pathlib
import re
import unittest

from tools.omr.staged import export as E
from tools.omr.staged import lilypond as LY
from tools.omr.staged.record import Q

CASES = json.loads((pathlib.Path(__file__).parent / "data_curve_doubt_2_761.json").read_text())
ONLY_CURVE = ("litolff_oboe_half", "brahms_violin_lower_e_flat")
CONTROL = "note_doubt_and_curve"


def _unmarked(xml):
    """The note as the legacy writer gave it: our colours, ids and record taken off again."""
    xml = re.sub(r' rg="[^"]*"', "", xml)
    xml = re.sub(r'[ \t]*<other-notation type="single">reengrave:guessed .*?</other-notation>\n', "", xml)
    xml = xml.replace('<note color="%s"' % E.GUESS_COLOR, "<note")
    xml = re.sub(r' color="%s" id="rg-arc-guess-[^"]*"' % E.GUESS_COLOR, "", xml)          # a dashed "seen, not joined" curve keeps its colour
    return re.sub(r"[ \t]*<notations>\s*</notations>\n", "", xml)


def _mark(case, head=None):
    return E.mark_guessed_note_xml(_unmarked(case["xml"]), case["guess"], None, head if head is not None else {})


def _curves(xml):
    return collections.Counter(re.findall(r'<(tied|slur) (?=[^>]*\bcolor="%s")[^>]*\btype="(\w+)"' % E.GUESS_COLOR, xml))


def _note_blue(xml):
    return bool(re.search(r'<note\b[^>]*\bcolor="%s"' % E.GUESS_COLOR, xml))


class _Switch(unittest.TestCase):
    value = "1"

    def setUp(self):
        self._old = os.environ.get(E.CURVE_DOUBT_ENV)
        if self.value is None:
            os.environ.pop(E.CURVE_DOUBT_ENV, None)
        else:
            os.environ[E.CURVE_DOUBT_ENV] = self.value

    def tearDown(self):
        if self._old is None:
            os.environ.pop(E.CURVE_DOUBT_ENV, None)
        else:
            os.environ[E.CURVE_DOUBT_ENV] = self._old


class SwitchOff(_Switch):
    value = "0"      # ON by default since 2027-01-01; 0 gives the old marking

    def test_every_case_is_marked_exactly_as_the_file_had_it(self):
        for name, case in CASES.items():
            if name == "chord_slur_on_the_first_note":
                continue                                                        # its slur stands on the chord's first note
            xml = _mark(case)
            self.assertTrue(_note_blue(xml), name)
            self.assertIn("reengrave:guessed ", xml, name)
            self.assertNotIn("curve-guessed", xml, name)
            self.assertEqual(_curves(xml), _curves(case["xml"]), name)


class SwitchOn(_Switch):
    def test_only_the_curve_guessed_the_curve_is_blue_and_the_note_black(self):
        for name in ONLY_CURVE:
            case = CASES[name]
            xml = _mark(case)
            self.assertFalse(_note_blue(xml), name)
            self.assertEqual(_curves(xml), _curves(case["xml"]), name)          # no curve loses its colour
            self.assertTrue(_curves(xml), name)
            record = re.search(r"reengrave:curve-guessed (\{.*?\})</other-notation>", xml)
            self.assertEqual(json.loads(record.group(1)), case["guess"], name)  # the candidates stay on the record
            self.assertNotIn("reengrave:guessed ", xml, name)

    def test_control_a_note_with_a_doubt_of_its_own_stays_blue(self):
        case = CASES[CONTROL]
        xml = _mark(case)
        self.assertTrue(_note_blue(xml))
        self.assertIn("reengrave:guessed ", xml)
        self.assertEqual(_curves(xml), _curves(case["xml"]))

    def test_a_pitch_that_came_over_a_doubted_tie_stays_blue(self):
        g = {"rule": "tie_or_slur_by_ink", "quantity": Q.ARC_KIND, "role": "stop", "run": "x", "chosen": {"value": "tie"}}
        self.assertFalse(E.only_the_curve_is_guessed(g, {"pitch_before_tie_carry": "Ab4"}))
        self.assertTrue(E.only_the_curve_is_guessed(g, {}))
        # the doubted curve LEAVES this note: its pitch came over another, read, tie
        self.assertTrue(E.only_the_curve_is_guessed(dict(g, role="start"), {"pitch_before_tie_carry": "Ab4"}))

    def test_a_curve_not_coloured_on_this_note_keeps_the_note_blue(self):
        case = CASES["brahms_violin_lower_e_flat"]
        bare = re.sub(r"[ \t]*<(tied|slur) [^>]*/>\n", "", _unmarked(case["xml"]))
        self.assertTrue(_note_blue(E.mark_guessed_note_xml(bare, case["guess"], None, {})))

    def test_a_chords_slur_is_coloured_on_the_first_note_and_the_later_note_is_black(self):
        case = CASES["chord_slur_on_the_first_note"]
        member = _mark(case)
        self.assertTrue(_note_blue(member))                                     # the note alone has no curve to colour
        first0 = _unmarked(case["first"])
        first, member2 = E.curve_on_the_chords_first_note(first0, member, case["guess"], None, {})
        self.assertFalse(_note_blue(member2))
        self.assertIn("reengrave:curve-guessed ", member2)
        self.assertTrue(_curves(first))
        bare = re.sub(r"[ \t]*<slur [^>]*/>\n", "", first0)
        self.assertEqual(E.curve_on_the_chords_first_note(bare, member, case["guess"], None, {}), (bare, member))

    def test_a_guess_that_names_no_curve_kind_stays_blue(self):
        g = {"rule": "r", "quantity": Q.ARC_KIND, "role": "start", "run": "x", "chosen": {"value": None}}
        self.assertFalse(E.only_the_curve_is_guessed(g, {}))

    def test_lilypond_head_black_only_where_its_curve_is_written(self):
        case = CASES["litolff_oboe_half"]
        roles = {role for _k, role, _r in E.arc_guess_ends(case["guess"])}
        head = {"guess": dict(case["guess"])}
        self.assertFalse(LY._head_is_blue(head, "a'2~ ("))
        if "start" in roles:
            self.assertTrue(LY._head_is_blue(head, "a'2"))                     # nothing there to colour: the note keeps the doubt


if __name__ == "__main__":
    unittest.main()
