"""ROADMAP 2.374 (a), STAGED EXPORT (`_partial_bar_plan`), flag `OMR_GAP_UNREAD_ONLY`, default ON since 2026-12-01 (these controls call `_partial_bar_plan` with it passed explicitly).

THE RULE, as a musician says it: "a red gap marks the unread ink; a note that was read stays written beside it."

Controls are the REAL bars of Sean's dropped-at-render sheets (21 notes he judged real, Brahms p1 p2 p3 p4 p5 p10, Litolff p4 p7), saved
from the record by one-page replays: events (with heads' boxes), voice streams, the refused boxes filed for the bar (`Cell.unplaced`, with
y, h). NOT a drawing of the case.

Why the old window existed: `tol = 0.6 head widths` was written in the 2.117 WIP commit efdb441d5 ("unfinished, unvalidated"), a stand-in
for the box's half-width. It swallowed a read head beside the box, or a scrap box stretched it over one.
"""
import json
import pathlib
import unittest

import pytest

from tools.omr.staged import export as E


@pytest.fixture(autouse=True)
def _round_one_alone(monkeypatch):
    """2.374 round 1 is measured without round 2's `OMR_GAP_MATE_MARKED` (ON since 2026-12-01): pinned OFF here, explicitly; its own file tests it ON."""
    monkeypatch.setenv("OMR_GAP_MATE_MARKED", "0")


BARS = json.load(open(pathlib.Path(__file__).parent / "data" / "gap_2_374_dropped_bars.json"))
VALUE = {"eighth note": 0.5, "quarter note": 1.0, "dotted quarter": 1.5, "dotted eighth note": 0.75, "16th note": 0.25, "dotted half": 3.0,
         "unison eighth notes": 0.5}

#: judged real notes the new gap WRITES in the partial plan
WRITTEN = {"glyph/1/0/8/0/6", "glyph/1/0/8/0/9", "glyph/10/0/12/7/3", "glyph/3/1/4/0/5", "glyph/4/1/3/3/1", "glyph/4/1/3/3/12",
           "glyph/5/0/1/7/1", "glyph/5/0/1/7/10", "glyph/4/1/2/13/8", "glyph/7/0/4/4/3", "glyph/7/0/4/4/4", "glyph/7/0/5/4/3",
           "glyph/7/0/5/4/6"}
#: a gap located ONLY by scrap boxes that would drop a read row is refused: the bar is written red whole, every event (so the note is written)
RED_WHOLE = {"glyph/1/0/2/5/9", "glyph/4/1/2/3/6", "glyph/5/1/12/3/0", "glyph/4/0/4/12/1", "glyph/4/0/4/12/3", "glyph/4/0/8/9/2"}
#: order in doubt: a read head whose own x stands inside a REAL unread box (a chord mate unread at the same x, or another voice's unread note):
#: today's behaviour, and COUNTED under its own reason, never the generic gap
COUNTED = {"glyph/2/0/11/5/12", "glyph/4/1/2/13/0"}


def _plan(bar, unread_only):
    ev = bar["events"]
    st = [[ev[i] for i in s] for s in bar["streams"]] if bar["streams"] is not None else None
    return E._partial_bar_plan(ev, st, bar["divisions"], bar["meter"], bar["unplaced"], unread_only=unread_only)


def _glyphs(events):
    return [h["glyph"] for e in events for h in e.get("noteheads") or []]


class TestAReadNoteStaysWritten(unittest.TestCase):
    def test_the_judged_notes_are_the_ones_named(self):
        every = {g for b in BARS for g in b["tiles"]}
        self.assertEqual(every, WRITTEN | RED_WHOLE | COUNTED)

    def test_control_the_old_gap_drops_every_one_of_them(self):
        """It must be able to fail: with the margin window every judged note is dropped or sits in a plan that does."""
        for b in BARS:
            p = _plan(b, False)
            self.assertTrue(p["ok"], b["tiles"])
            w = set(_glyphs(p["written"]))
            for g in b["tiles"]:
                self.assertNotIn(g, w, g)

    def test_written_notes_are_written_with_sean_s_value(self):
        for b in BARS:
            p = _plan(b, True)
            for g in b["tiles"]:
                if g not in WRITTEN:
                    continue
                self.assertTrue(p["ok"], g)
                heads = [h for e in p["written"] for h in e.get("noteheads") or [] if h["glyph"] == g]
                self.assertEqual(len(heads), 1, g)
                self.assertAlmostEqual(float(heads[0]["duration_beats"]), VALUE[b["tile_answers"][g]], places=3, msg=g)

    def test_red_whole_bars_are_refused_so_the_red_bar_writes_every_event(self):
        for b in BARS:
            for g in b["tiles"]:
                if g in RED_WHOLE:
                    p = _plan(b, True)
                    self.assertFalse(p["ok"], g)
                    self.assertEqual(p["why"], "gap_located_only_by_scraps_would_drop_read_rows")

    def test_the_order_in_doubt_cases_keep_today_s_drop_and_are_counted(self):
        for b in BARS:
            for g in b["tiles"]:
                if g in COUNTED:
                    p = _plan(b, True)
                    self.assertTrue(p["ok"], g)
                    self.assertNotIn(g, _glyphs(p["written"]))
                    self.assertEqual(sum(p["gap_reasons"].values()), p["gap_rows"])
                    self.assertIn("read_head_inside_an_unread_box", p["gap_reasons"])
                    self.assertNotIn(g, _glyphs(_plan(b, False)["written"]))      # as today

    def test_never_a_head_twice_never_a_note_lost_that_was_written(self):
        for b in BARS:
            old, new = _plan(b, False), _plan(b, True)
            if not new["ok"]:
                continue                                  # the red bar writes every event: nothing is lost
            wn = _glyphs(new["written"])
            self.assertEqual(len(wn), len(set(wn)), b["tiles"])
            self.assertFalse(set(wn) & set(_glyphs(new["unwritten"])), b["tiles"])
            if old["ok"]:
                self.assertTrue(set(_glyphs(old["written"])) <= set(wn), b["tiles"])
            # a head keeps its own onset: the written events are the plan's prefix and suffix, in their own order
            self.assertEqual(new["written_rows"] + new["gap_rows"], E._bar_event_rows(b["events"]))

    def test_a_scrap_box_does_not_stretch_a_gap_over_a_read_head(self):
        """Litolff p7 (judged eighths 7/0/4/4/3, 4/4): a real unread box stands at one end, two clipped fragments over the read heads."""
        b = next(b for b in BARS if "glyph/7/0/4/4/3" in b["tiles"])
        self.assertIn("glyph/7/0/4/4/3", _glyphs(_plan(b, True)["written"]))


if __name__ == "__main__":
    unittest.main()
