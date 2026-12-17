"""ROADMAP 2.593 r7 (`OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`, built OFF; STAGED EXPORT `export.arc_follows_guess_of`): the tie or slur a guessed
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
        out = E.mark_guessed_note_xml(xml, g)
        self.assertIn('<note color="%s">' % E.GUESS_COLOR, out)
        self.assertIn('<tied color="%s" type="start"/>' % E.GUESS_COLOR, out)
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


if __name__ == "__main__":
    unittest.main()
