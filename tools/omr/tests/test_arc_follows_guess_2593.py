"""ROADMAP 2.593 r7 (`OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`, built OFF, now default ON; STAGED EXPORT `export.arc_follows_guess_of`): the tie or slur a guessed
(blue) note's WRITTEN pitch implies is written blue with it at both notes, carrying the other kind -- a guess that follows a guess, never plain.
Real runs of the round-7 Litolff ON record (re-adjudicated with the switch on):
  - p3 Bassoons bars 52 -> 53 (Sean: Eb3 tied to Eb3): the bar-53 head's ink allowed steps [3, 4, 2], first 3 = Eb3; the tie it implies is
    written, blue (round 6 had it unread, red);
  - p3 Viola bars 65 -> 66: a slur whose guessed end's candidates [1, 2, 0] ALL give a slur -- decided, plain, as before;
  - p3 Clarinets bars 49 -> 50: an OPEN run (one end unbound) -- never written by this rule; 2.594's red words stay."""
import os
import unittest

from tools.omr.staged import export as E
from tools.omr.staged import head_place_ink as H
from tools.omr.staged.record import Q

FOLLOWS = {"row": "obs:098957", "status": "written", "kind": "tie", "start": "glyph/3/0/3/3/7", "stop": "glyph/3/0/3/4/6",
           "relation": "same", "rule": "page_binding_same_pitch_adjacent",
           "kind_follows_guessed_head": {"chosen": "tie", "candidates": ["tie", "slur"]}, "witnesses": ["glyph/3/0/3/3/9"]}
AGREE = {"row": "obs:098963", "status": "written", "kind": "slur", "start": "glyph/3/1/6/0/9", "stop": "glyph/3/1/6/1/0",
         "relation": "different", "rule": "page_binding_different_pitch", "witnesses": []}
OPEN = {"ordinal": 29, "row": "obs:098980", "status": "abstained", "witnesses": ["glyph/3/0/2/0/3", "glyph/3/0/3/0/1"],
        "home": "staff/3/0/2", "why": "end_unbound",
        "left": {"unbound": "unread_ink_at_end", "candidates": [["glyph/3/0/2/0/7", "glyph/3/0/2/0/7", "glyph/3/0/2/0/9", "glyph/3/0/2/0/7"],
                                                               "page_stroke:332"], "margin_spaces": -0.973},
        "right": {"head": "glyph/3/0/2/1/7"}}


class _Rec:
    def __init__(self, runs):
        self.v = {"subject": "page/3", "quantity": Q.PAGE_ARC_BINDING, "outcome": "decided", "detail": {"runs": list(runs)}}

    def verdicts_of(self, q):
        return [self.v] if q == Q.PAGE_ARC_BINDING else []

    def verdict(self, q, sub):
        return self.v if q == Q.PAGE_ARC_BINDING and sub == "page/3" else None


class ArcFollowsGuessedHead(unittest.TestCase):
    def setUp(self):
        self._old = os.environ.get(H.ARC_FOLLOWS_GUESS_ENV)
        os.environ[H.ARC_FOLLOWS_GUESS_ENV] = "1"
        E._ARC_GUESS_INDEX.clear()

    def tearDown(self):
        if self._old is None:
            os.environ.pop(H.ARC_FOLLOWS_GUESS_ENV, None)
        else:
            os.environ[H.ARC_FOLLOWS_GUESS_ENV] = self._old
        E._ARC_GUESS_INDEX.clear()

    def test_the_tie_the_written_pitch_implies_is_blue_at_both_notes(self):
        rec = _Rec([FOLLOWS, AGREE, OPEN])
        for sub, role in (("glyph/3/0/3/3/7", "start"), ("glyph/3/0/3/4/6", "stop")):
            g = E.arc_follows_guess_of(rec, sub)
            self.assertIsNotNone(g)
            self.assertEqual(g["quantity"], Q.ARC_KIND)
            self.assertEqual(g["chosen"], {"value": "tie"})
            self.assertEqual([c["value"] for c in g["candidates"]], ["tie", "slur"])       # the other kind is its candidate
            self.assertEqual(g["role"], role)
        self.assertTrue(E.arc_guess_starts(E.arc_follows_guess_of(rec, "glyph/3/0/3/3/7")))

    def test_the_tie_is_drawn_blue(self):
        g = E.arc_follows_guess_of(_Rec([FOLLOWS]), "glyph/3/0/3/3/7")
        xml = ('      <note>\n        <pitch><step>E</step><alter>-1</alter><octave>3</octave></pitch>\n        <tie type="start"/>\n'
               '        <notations>\n          <tied type="start"/>\n        </notations>\n      </note>')
        # ROADMAP 2.761 (`OMR_CURVE_DOUBT_LEAVES_ITS_NOTE_BLACK`) keeps this note black with it ON; this case is the writer with it OFF
        old = os.environ.get(E.CURVE_DOUBT_ENV)
        os.environ[E.CURVE_DOUBT_ENV] = "0"
        try:
            out = E.mark_guessed_note_xml(xml, g)
        finally:
            if old is None:
                os.environ.pop(E.CURVE_DOUBT_ENV, None)
            else:
                os.environ[E.CURVE_DOUBT_ENV] = old
        self.assertIn('<note color="%s">' % E.GUESS_COLOR, out)
        # r8: the ELEMENT carries the guess -- its colour and an id naming the run and side the note's guess record lists
        self.assertIn('<tied color="%s" id="%s" type="start"/>' % (E.GUESS_COLOR, E.arc_guess_element_id("obs:098957", "start")), out)
        self.assertIn("arc_kind_follows_guessed_head", out)

    def test_candidates_agreeing_stay_plain(self):
        rec = _Rec([FOLLOWS, AGREE, OPEN])
        self.assertIsNone(E.arc_follows_guess_of(rec, "glyph/3/1/6/0/9"))
        self.assertIsNone(E.arc_follows_guess_of(rec, "glyph/3/1/6/1/0"))

    def test_an_open_arc_is_never_written_by_this_rule(self):
        rec = _Rec([FOLLOWS, AGREE, OPEN])
        for sub in ("glyph/3/0/2/0/7", "glyph/3/0/2/0/9", "glyph/3/0/2/1/7"):
            self.assertIsNone(E.arc_follows_guess_of(rec, sub))
        from tools.omr.staged import not_dropped as N
        self.assertIn(("glyph/3/0/2/1/7", "stop"), N.open_run_notes(OPEN))               # its red words are 2.594's, unchanged

    def test_off_writes_nothing(self):
        os.environ[H.ARC_FOLLOWS_GUESS_ENV] = "0"
        E._ARC_GUESS_INDEX.clear()
        self.assertIsNone(E.arc_follows_guess_of(_Rec([FOLLOWS]), "glyph/3/0/3/3/7"))


class _RecGroups(_Rec):
    def __init__(self, runs, groups):
        super().__init__(runs)
        self.g = groups

    def obs_of(self, q):
        return [{"subject": s, "value": v} for s, v in self.g] if q == Q.MARK_GROUP else []


class GuessOnTheWrittenBox(unittest.TestCase):
    """r8, the real rows of Litolff p3 Horns bars 72 -> 73 -> 74 (r8 ON record): the runs name glyph/3/1/3/8/5, one of three boxes over the one
    head (`Q.MARK_GROUP` mg/3/1/123); the file writes 8/4. The arc moves to 8/4 (`export_unison.written_member`); its guess goes with it."""
    RUNS = [{"row": "obs:099036", "status": "written", "kind": "slur", "start": "glyph/3/1/3/7/1", "stop": "glyph/3/1/3/8/5",
             "relation": "different", "kind_follows_guessed_head": {"chosen": "slur", "candidates": ["slur", "tie"]}},
            {"row": "obs:099051", "status": "written", "kind": "slur", "start": "glyph/3/1/3/8/5", "stop": "glyph/3/1/3/9/1",
             "relation": "different", "kind_follows_guessed_head": {"chosen": "slur", "candidates": ["slur", "tie"]}}]
    GROUPS = [("glyph/3/1/3/8/3", "mg/3/1/123"), ("glyph/3/1/3/8/4", "mg/3/1/123"), ("glyph/3/1/3/8/5", "mg/3/1/123")]

    def setUp(self):
        self._old = os.environ.get(H.ARC_FOLLOWS_GUESS_ENV)
        os.environ[H.ARC_FOLLOWS_GUESS_ENV] = "1"
        E._ARC_GUESS_INDEX.clear()

    def tearDown(self):
        if self._old is None:
            os.environ.pop(H.ARC_FOLLOWS_GUESS_ENV, None)
        else:
            os.environ[H.ARC_FOLLOWS_GUESS_ENV] = self._old
        E._ARC_GUESS_INDEX.clear()

    def test_the_written_box_carries_both_arcs_guesses(self):
        g = E.arc_follows_guess_of(_RecGroups(self.RUNS, self.GROUPS), "glyph/3/1/3/8/4")
        self.assertIsNotNone(g)
        self.assertEqual(sorted((r, ro) for _k, ro, r in E.arc_guess_ends(g)), [("obs:099036", "stop"), ("obs:099051", "start")])

    def test_a_box_of_no_group_gets_nothing(self):
        self.assertIsNone(E.arc_follows_guess_of(_RecGroups(self.RUNS, []), "glyph/3/1/3/8/4"))


class GuessedArcElementR8(unittest.TestCase):
    """r8: the guessed arc ELEMENT carries the guess (colour + id to its record), only its own element is coloured, LilyPond draws it blue,
    and an open arc's red words stay where the arc the note carries is another run the page wrote (Litolff p3 Bassoons bar 67)."""

    G = {"quantity": Q.ARC_KIND, "chosen": {"value": "tie"}, "candidates": [{"value": "tie"}, {"value": "slur"}], "role": "start",
         "run": "obs:098962", "rule": "arc_kind_follows_guessed_head"}

    def test_only_the_guessed_arc_element_is_blue(self):
        xml = ('      <note>\n        <pitch><step>A</step><alter>-1</alter><octave>3</octave></pitch>\n        <notations>\n'
               '          <slur number="1" type="stop"/>\n          <tied type="start"/>\n        </notations>\n      </note>')
        out = E.mark_guessed_note_xml(xml, self.G)
        self.assertIn('<tied color="%s" id="rg-arc-guess-obs098962-start" type="start"/>' % E.GUESS_COLOR, out)
        self.assertIn('<slur number="1" type="stop"/>', out)                        # another arc on the note keeps its own colour
        self.assertIn('"run":"obs:098962"', out)                                     # the id names the run its record carries

    def test_lilypond_draws_the_guessed_tie_and_slur_blue(self):
        from tools.omr.staged import lilypond as LY
        self.assertEqual(LY._tweak_first("aes2~", "~"), "aes2-\\tweak color #guessedColor ~")
        self.assertEqual(LY._tweak_first("c4.\\p(", "("), "c4.\\p-\\tweak color #guessedColor (")
        self.assertEqual(LY._tweak_first('c4^\\markup { "a (b)" }', "("), 'c4^\\markup { "a (b)" }')   # never inside a markup
        self.assertEqual(LY._tweak_first("c4\\(", "("), "c4\\(")                                       # never a phrasing slur's escape

    def _words(self, on, written):
        from tools.omr.staged import not_dropped as N
        head = {"glyph": "glyph/3/1/2/2/9", "tied_to_next": True, "open_arc_words": [("arc: tie or slur unread", "start")]}
        if written:
            head["arc_runs_written"] = {"start": 1}
        old = os.environ.get(N.OPEN_ARC_CHORD_MEMBERS_ENV)
        os.environ[N.OPEN_ARC_CHORD_MEMBERS_ENV] = "1" if on else "0"
        try:
            return N.open_arc_words({"noteheads": [head], "slur_states": []})
        finally:
            if old is None:
                os.environ.pop(N.OPEN_ARC_CHORD_MEMBERS_ENV, None)
            else:
                os.environ[N.OPEN_ARC_CHORD_MEMBERS_ENV] = old

    def test_bassoons_67_the_written_tie_does_not_hide_the_open_arc(self):
        self.assertEqual(self._words(True, True), ["arc: tie or slur unread"])

    def test_a_tie_that_is_no_written_run_still_hides_it(self):
        self.assertEqual(self._words(True, False), [])

    def test_off_unchanged(self):
        self.assertEqual(self._words(False, True), [])


if __name__ == "__main__":
    unittest.main()
