"""ROADMAP 2.374 r2 (a2), STAGED EXPORT (`_partial_bar_plan`), flag `OMR_GAP_MATE_MARKED` (with `OMR_GAP_UNREAD_ONLY`), default OFF.

THE RULE, as a musician says it: "a read note stays written; the unread note standing straight above or below it is marked red in its own place."
Never: the read head written at a wrong onset, the unread one invented.

Controls are the REAL bars of the two judged notes 2.374 still dropped (`read_head_inside_an_unread_box`): Brahms p2 `glyph/2/0/11/5/12`
(Sean: an eighth; the unread box `.../5/9` is its chord mate under it, same x) and Litolff p4 `glyph/4/1/2/13/0` (Sean: an eighth; the unread
box `.../13/16` stands under it at the same x).
"""
import collections
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as E

BARS = json.load(open(pathlib.Path(__file__).parent / "data" / "gap_2_374_dropped_bars.json"))
BRAHMS = "glyph/2/0/11/5/12"
LITOLFF = "glyph/4/1/2/13/0"


def _bar(glyph):
    return next(b for b in BARS if glyph in b["tiles"])


def _plan(bar, mate):
    ev = bar["events"]
    st = [[ev[i] for i in s] for s in bar["streams"]] if bar["streams"] is not None else None
    with mock.patch.dict(os.environ, {"OMR_GAP_MATE_MARKED": "1" if mate else "0"}):
        return E._partial_bar_plan(ev, st, bar["divisions"], bar["meter"], bar["unplaced"], unread_only=True)


def _glyphs(p):
    return [h["glyph"] for e in p.get("written", []) for h in e["noteheads"]]


class TestMateMarked(unittest.TestCase):
    def test_control_without_the_flag_the_head_is_dropped_and_counted_inside(self):
        for g in (BRAHMS, LITOLFF):
            p = _plan(_bar(g), False)
            self.assertTrue(p["ok"])
            self.assertNotIn(g, _glyphs(p))
            self.assertEqual(p["gap_reasons"], {E._GAP_INSIDE_REFUSAL: 1})

    def test_brahms_head_is_written_with_sean_s_eighth_and_its_mate_is_marked(self):
        b = _bar(BRAHMS)
        p = _plan(b, True)
        self.assertTrue(p["ok"])
        heads = [h for e in p["written"] for h in e["noteheads"] if h["glyph"] == BRAHMS]
        self.assertEqual(len(heads), 1)
        self.assertAlmostEqual(float(heads[0]["duration_beats"]), 0.5)
        self.assertEqual(p["gap_rows"], 0)
        self.assertEqual(len(p["mate_events"]), 1)
        self.assertIs(p["mate_events"][0], b["events"][2])
        # the gap is the unread chord at x 1382 alone: one eighth, the value the bar lacks
        self.assertEqual(p["gap_units"], 4)

    def test_the_mark_is_a_red_words_direction_before_the_event_and_no_note_is_invented(self):
        b = _bar(BRAHMS)
        p = _plan(b, True)
        for ev in p["mate_events"]:
            ev["unread_mate_beside"] = True
        c = collections.Counter()
        lines, _ = E._measure_events_xml([b["events"][2]], b["divisions"], c)
        text = "\n".join(lines)
        self.assertEqual(c["unread_mates_marked"], 1)
        self.assertLess(text.index("<words"), text.index("<note"))
        self.assertEqual(text.count("<note"), 1)          # one read head, not two: the unread one is never written
        self.assertIn(E.UNREAD_BAR_MARK_COLOR, text)

    def test_litolff_head_is_never_written_at_a_guessed_onset(self):
        """Nothing else locates a span in that bar, so the planner refuses (the red bar writes every event); it never drops the read head."""
        p = _plan(_bar(LITOLFF), True)
        self.assertFalse(p["ok"])
        self.assertEqual(p["why"], "gap_located_only_by_scraps_would_drop_read_rows")

    def test_a_box_not_over_any_head_still_locates_the_gap(self):
        b = _bar(BRAHMS)
        for u in b["unplaced"]:
            if u["sub"].endswith("/5/6") or u["sub"].endswith("/5/10"):
                self.assertIsNone(E._read_head_the_box_stands_over(u, b["events"]))


if __name__ == "__main__":
    unittest.main()
