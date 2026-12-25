"""ROADMAP 2.642 (flag `OMR_WRITE_THE_MARKS_THAT_HAD_NO_WRITER`, LANDED ON 2026-12-24: a deny-list). STAGED EXPORT, the LilyPond file only.

A tremolo slash read on a note's stem is written on that note in the LilyPond file exactly as the MusicXML writes it -- the same strokes,
the note's length its own. The controls are REAL written events: each one is a note the pipeline wrote with `<tremolo type="single">1`
in the MusicXML on Sean's truth pages, in a bar whose answered events carry the slash (`/2*`, `/2.*`), dumped from the lane's proof arms
(`data_no_writer_marks_2642.json`: the event as EXPORT handed it to the LilyPond renderer, the legacy text before the switch, and the
page/system/staff/cell of its head and his bar's event). No real slashed eighth stands on his pages, so the note's-own-bars guard is
proven on a real note only where it is zero (a half, a dotted half); the eighth's number is a unit fact of LilyPond's spelling below.
"""
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import no_writer_marks as NW
from tools.omr.staged import lilypond as LY

DATA = pathlib.Path(__file__).resolve().parent / "data_no_writer_marks_2642.json"
ENV = NW.WRITE_NO_WRITER_MARKS_ENV


def _cases():
    return json.loads(DATA.read_text())["cases"]


class RealSlashesWritten(unittest.TestCase):
    def test_fixture_holds_real_judged_cases_of_both_publishers(self):
        cases = _cases()
        self.assertTrue(any(c["plate"] == "brahms" for c in cases))
        self.assertTrue(any(c["plate"] == "litolff-fullsize" for c in cases))
        for c in cases:
            self.assertIn("*", c["his_event"], c)           # his answered bar carries the slash on this note

    def test_each_real_slash_written_with_its_number_after_value_and_dots(self):
        for c in _cases():
            counters = {}
            out = NW.with_slash_tremolo(c["text_in"], c["event"], counters)
            self.assertEqual(out, c["text_expected"], c["place"])
            self.assertEqual(counters.get("slash_tremolos_written_lilypond"), 1)

    def test_the_note_length_is_unchanged(self):
        # the text with the `:N` taken out again is the legacy text, byte for byte: nothing else about the note moved
        for c in _cases():
            out = NW.with_slash_tremolo(c["text_in"], c["event"], {})
            n = ":%d" % NW.lily_subdivision(1, NW._value_text(c["event"])[0])
            self.assertEqual(out.replace(n, "", 1), c["text_in"])

    def test_a_dotted_note_takes_the_strokes_after_its_dot(self):
        dotted = [c for c in _cases() if c["event"].get("dots") or "dotted" in str(c["event"].get("duration_type"))]
        self.assertTrue(dotted, "a real dotted-half slash (Brahms) must be in the fixture")
        for c in dotted:
            self.assertIn(".:8", NW.with_slash_tremolo(c["text_in"], c["event"], {}))

    def test_never_without_a_slash_read(self):
        for c in _cases():
            ev = json.loads(json.dumps(c["event"]))
            for h in ev["noteheads"]:
                h.pop("slash_tremolo", None)
            self.assertEqual(NW.with_slash_tremolo(c["text_in"], ev, {}), c["text_in"])

    def test_never_where_the_heads_of_one_stem_disagree(self):
        # a real chord with one head's strokes changed (the change is ours: no real disagreeing stem stands on his pages)
        chords = [c for c in _cases() if len(c["event"]["noteheads"]) > 1]
        self.assertTrue(chords)
        ev = json.loads(json.dumps(chords[0]["event"]))
        strokes = next(h["slash_tremolo"] for h in ev["noteheads"] if h.get("slash_tremolo"))
        for h in ev["noteheads"]:
            h["slash_tremolo"] = strokes
        ev["noteheads"][-1]["slash_tremolo"] = strokes + 1
        counters = {}
        self.assertEqual(NW.with_slash_tremolo(chords[0]["text_in"], ev, counters), chords[0]["text_in"])
        self.assertEqual(counters, {"slash_tremolos_not_written_lilypond:heads_of_one_stem_disagree": 1})

    def test_never_a_value_the_note_does_not_carry(self):
        c = _cases()[0]
        ev = dict(c["event"], duration_type="unknown_value")
        counters = {}
        self.assertEqual(NW.with_slash_tremolo(c["text_in"], ev, counters), c["text_in"])
        self.assertEqual(counters, {"slash_tremolos_not_written_lilypond:value_not_read": 1})

    def test_never_on_a_rest(self):
        self.assertEqual(NW.event_strokes({"kind": "rest", "noteheads": [{"slash_tremolo": 1}]}), (None, "rest"))


class SwitchOffIsMain(unittest.TestCase):
    def test_unset_the_renderer_writes_the_strokes(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(ENV, None)
            self.assertTrue(NW.enabled())
            for c in _cases():
                ev = json.loads(json.dumps(c["event"]))
                self.assertIn(":8", LY._lily_event_marked(ev, {}, None, None, False))

    def test_off_the_renderer_writes_the_legacy_text(self):
        with mock.patch.dict(os.environ, {ENV: "0"}):
            self.assertFalse(NW.enabled())
            for c in _cases():
                ev = json.loads(json.dumps(c["event"]))
                self.assertNotIn(":8", LY._lily_event_marked(ev, {}, None, None, False))

    def test_on_the_renderer_writes_the_strokes(self):
        with mock.patch.dict(os.environ, {ENV: "1"}):
            for c in _cases():
                ev = json.loads(json.dumps(c["event"]))
                self.assertIn(":8", LY._lily_event_marked(ev, {}, None, None, False))

    def test_deny_list(self):
        for word, on in (("", True), ("1", True), ("true", True), ("yes", True), ("on", True), ("lilypond_slash_tremolo", True),
                         ("0", False), ("false", False), ("no", False), ("off", False), (" OFF ", False)):
            with mock.patch.dict(os.environ, {ENV: word}):
                self.assertIs(NW.enabled(), on, word)


class LilyPondSpelling(unittest.TestCase):
    """LilyPond's `:N` is the value the strokes divide the note into; a note's own flags or beams are bars already."""

    def test_numbers(self):
        self.assertEqual(NW.lily_subdivision(1, "2"), 8)
        self.assertEqual(NW.lily_subdivision(3, "4"), 32)
        self.assertEqual(NW.lily_subdivision(3, "8"), 64)
        self.assertEqual(NW.lily_subdivision(2, "16"), 64)
        self.assertIsNone(NW.lily_subdivision(0, "4"))
        self.assertIsNone(NW.lily_subdivision(True, "4"))
        self.assertIsNone(NW.lily_subdivision(1, "7"))


if __name__ == "__main__":
    unittest.main()
