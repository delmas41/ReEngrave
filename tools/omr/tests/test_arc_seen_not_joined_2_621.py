"""ROADMAP 2.621 (STAGED, EXPORT): an arc line the page reader traced, whose ink ends up in no arc of our file, is drawn once as a BLUE dashed
curve with its kind left open (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`, default ON).

Every control is a REAL line of Brahms p1 (`imslp317803`, the saved 2.620 record `l2620/logd/br014.base.result.pkl`), cut to its own ink, the
written notes near it (their claimed head and stem ink), the word and hairpin claims on its page and the file's own curves by notes
(`fixtures/arc_seen_not_joined_2_621.json`): never a drawing of what we think the case is."""
import collections
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import arc_seen_not_joined as S
from tools.omr.staged import export as SX

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "arc_seen_not_joined_2_621.json").read_text())


def _decide(name, *, draw_reason=None, guard=True):
    """The rule over one real line, with the file's notes, chords, voices and curves as the replay found them."""
    c = FIX[name]
    page = c["page"]
    lines = {c["row"]: c["line"]}
    others = []
    for o in c["others"]:
        lines[o["row"]] = o["line"]
        others.append(o)
    index = dict(lines=lines, heads={}, strokes={}, claims={page: c["claims"]})
    home = tuple(c["home"])
    ln = dict(key=(c["row"], c["run"].get("piece")), run=c["run"], page=page, home=home, ink=S.line_ink(index, c["run"]), in_file=False)
    rows = [ln]
    for o in others:
        rows.append(dict(key=(o["row"], o["run"].get("piece")), run=o["run"], page=page, home=tuple(c["home"]), ink=S.line_ink(index, o["run"]),
                         in_file=True))
    notes = {g: dict(staff=tuple(n["staff"]), boxes=n["boxes"]) for g, n in c["notes"].items()}
    chord = c["chord"]
    curves = {(a, b) for _k, a, b in c["file_curves"]}
    # `one_voice`: whether the voice map the part's slur pairing reads (`export._voice_of_notehead` / `_slur_in_one_voice`, the same test every slur
    # of the file passes) holds the two notes in one voice, as the replay found it
    def draw(dec):
        if draw_reason:
            return draw_reason
        if not c["one_voice"]:
            return S.ENDS_IN_TWO_VOICES
        return None

    dec = S.choose(rows, notes, same_note=lambda a, b: chord.get(a) == chord.get(b) and chord.get(a) is not None,
                   order=lambda g: (int(g.split("/")[4]), min(b_[0] for b_ in notes[g]["boxes"])),
                   curve_on=(lambda a, b: (chord.get(a), chord.get(b)) in curves) if guard else (lambda a, b: False),
                   draw=draw, index=index)
    return [d for d in dec if d["row"] == c["row"]][0]


class TheRealLines(unittest.TestCase):
    """Each never, on the real line that exposed it. Each was run where it fails first: `test_each_control_can_fail` below."""

    def test_his_arc_is_drawn_on_both_his_notes(self):
        # p1 Violin bar 22, his slur beat 0 -> beat 2.5: the binder joined the right end; the left comes from the line's own tip (1.45 spaces off)
        d = _decide("drawn_both_his")
        self.assertTrue(d["drawn"], d)
        self.assertEqual((d["first"], d["last"]), (FIX["drawn_both_his"]["expect"]["first"], FIX["drawn_both_his"]["expect"]["last"]))
        self.assertEqual([e["by"] for e in d["ends"]], ["tip", "joined"])

    def test_a_line_the_file_already_draws_on_these_two_notes_is_not_drawn_again(self):
        d = _decide("file_has")
        self.assertFalse(d["drawn"])
        self.assertEqual(d["why"], S.THE_FILE_HAS_A_CURVE_ON_THESE_TWO_NOTES)

    def test_a_line_whose_two_notes_our_tie_already_joins_is_not_drawn(self):
        # BY NOTES, not ink: the file's tie joins these two notes, so a second curve there is held back (a real second arc held is a known cost)
        d = _decide("tie_under_slur")
        self.assertFalse(d["drawn"])
        self.assertEqual(d["why"], S.THE_FILE_HAS_A_CURVE_ON_THESE_TWO_NOTES)

    def test_both_ends_at_one_note_is_not_drawn(self):
        d = _decide("one_note")
        self.assertFalse(d["drawn"])
        self.assertEqual(d["why"], S.BOTH_ENDS_AT_ONE_NOTE)

    def test_cresc_is_not_an_arc(self):
        # p1 the word `cresc.`: the line lies on ink the word claimed
        d = _decide("cresc")
        self.assertFalse(d["drawn"])
        self.assertEqual(d["why"], S.NOT_AN_ARC_CLAIMED_BY + "word")
        self.assertGreaterEqual(d["claimed_share"], S.CLAIMED_SHARE)

    def test_a_second_trace_of_a_drawn_arc_is_not_drawn(self):
        d = _decide("second_trace")
        self.assertFalse(d["drawn"])
        self.assertEqual(d["why"], S.SECOND_TRACE_OF_A_DRAWN_ARC)

    def test_two_voice_bar_is_refused_not_folded(self):
        # the 2.595 r10 lesson: a slur is paired inside one voice; a pair across two voices is refused, never made one voice. (p1 Flute bar 11:
        # the slur pairing's voice map splits the two notes, though the written file puts both in voice 2 -- a leftover, not this lane's to change)
        d = _decide("two_voices")
        self.assertFalse(d["drawn"])
        self.assertEqual(d["why"], S.ENDS_IN_TWO_VOICES)

    def test_each_control_can_fail(self):
        """Each control, run where it fails: the never taken away, the line comes out drawn (or drawn elsewhere)."""
        with mock.patch.object(S, "CLAIMED_SHARE", 1.01):
            self.assertNotEqual(_decide("cresc")["why"], S.NOT_AN_ARC_CLAIMED_BY + "word")
        with mock.patch.object(S, "SAME_INK_SHARE", 1.01):
            self.assertNotEqual(_decide("second_trace")["why"], S.SECOND_TRACE_OF_A_DRAWN_ARC)
        self.assertNotEqual(_decide("file_has", guard=False)["why"], S.THE_FILE_HAS_A_CURVE_ON_THESE_TWO_NOTES)
        self.assertNotEqual(_decide("tie_under_slur", guard=False)["why"], S.THE_FILE_HAS_A_CURVE_ON_THESE_TWO_NOTES)
        self.assertFalse(_decide("drawn_both_his", draw_reason=S.ENDS_IN_TWO_VOICES)["drawn"])
        FIX["two_voices"]["one_voice"] = True
        try:
            self.assertTrue(_decide("two_voices")["drawn"])
        finally:
            FIX["two_voices"]["one_voice"] = False


class TheWords(unittest.TestCase):
    def test_every_reason_says_whose_fault(self):
        # the coordinator's correction: a reason never says "no note"; it says the note is not in OUR file
        for r in (S.AN_END_WITH_NO_WRITTEN_NOTE, S.BOTH_ENDS_AT_ONE_NOTE, S.THE_FILE_HAS_A_CURVE_ON_THESE_TWO_NOTES, S.NO_PART_HOLDS_BOTH_NOTES,
                  S.ENDS_IN_TWO_VOICES):
            self.assertTrue(r.startswith("our_file") or "of_ours" in r, r)
            self.assertNotIn("no_note_near", r)

    def test_the_guess_keeps_the_kind_open(self):
        d = _decide("drawn_both_his")
        g = S.guess_of(d)
        self.assertEqual(g["chosen"], {"value": None})
        self.assertEqual({c["value"] for c in g["candidates"]}, {"tie", "slur"})
        self.assertEqual(g["stage"], "EXPORT")


class TheSwitch(unittest.TestCase):
    def test_on_unless_denied(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(S.ENV, None)
            self.assertTrue(S.enabled())
        for v, want in (("1", True), ("on", True), ("0", False), ("", False), ("false", False), ("no", False), ("off", False)):
            with mock.patch.dict(os.environ, {S.ENV: v}):
                self.assertEqual(S.enabled(), want, v)


class TheWriting(unittest.TestCase):
    """MusicXML: the slur pair dashed and blue, its own id, never a `<tied>`; the words blue, carrying the guess."""

    def test_the_slur_element_is_dashed_blue_and_never_a_tie(self):
        ev = {"seen_slur_numbers": [(3, "obs:099934")]}
        xml = '<note><notations><slur number="3" type="start"/></notations></note>'
        c = {}
        out = SX._dashed_seen_slurs(ev, xml, c)
        self.assertIn('line-type="dashed"', out)
        self.assertIn('color="#1F6FEB"', out)
        self.assertIn('id="rg-arc-seen-obs099934-start"', out)
        self.assertNotIn("<tied", out)
        stop = SX._dashed_seen_slurs({"seen_slur_stop_numbers": [(3, "obs:099934")]},
                                     '<note><notations><slur number="3" type="stop"/></notations></note>', c)
        self.assertIn('id="rg-arc-seen-obs099934-stop"', stop)

    def test_it_differs_from_the_red_unread_curve(self):
        out = SX._dashed_seen_slurs({"seen_slur_numbers": [(1, "obs:1")]}, '<slur number="1" type="start"/>', {})
        self.assertNotIn(SX.UNREAD_BAR_MARK_COLOR, out)

    def test_a_note_without_a_seen_curve_is_untouched(self):
        xml = '<note><notations><slur number="1" type="start"/></notations></note>'
        self.assertEqual(SX._dashed_seen_slurs({}, xml, {}), xml)
        self.assertEqual(SX._dashed_seen_slurs(None, xml, {}), xml)

    def test_the_words_are_blue_and_carry_the_guess(self):
        g = S.guess_of(_decide("drawn_both_his"))
        w = SX._seen_arc_word_xml(g)
        self.assertIn('color="#1F6FEB"', w)
        self.assertIn(S.WORD, w)
        self.assertIn("reengrave:guessed", w)
        self.assertIn('"chosen":{"value":null}', w.replace(" ", ""))


if __name__ == "__main__":
    unittest.main()


class TheLilyPondTwin(unittest.TestCase):
    """LilyPond: `\\slurDashed` in the guess colour, the words in blue; a note with no seen curve draws byte-identical."""

    def _event(self, **head):
        h = dict(pitch="C5", slur_states=[("1", "start")], **head)
        return {"kind": "note", "noteheads": [h], "duration_beats": 1.0, "duration_type": "quarter", "dots": 0, "x_position": 100.0}

    def test_dashed_blue_with_blue_words(self):
        from tools.omr.staged import lilypond as LY
        g = S.guess_of(_decide("drawn_both_his"))
        c = collections.Counter()
        text = LY._lily_event_marked(self._event(seen_slur_numbers=[(1, "obs:099934")], seen_arc_words=[g]), {}, None, c)
        self.assertIn("\\once \\slurDashed \\once \\override Slur.color = #guessedColor", text)
        self.assertIn('\\with-color #guessedColor "%s"' % S.WORD, text)
        self.assertEqual(c.get("arcs_seen_not_joined_drawn"), 1)
        plain = LY._lily_event_marked(self._event(), {}, None, collections.Counter())
        self.assertNotIn("slurDashed", plain)
        self.assertNotIn(S.WORD, plain)
