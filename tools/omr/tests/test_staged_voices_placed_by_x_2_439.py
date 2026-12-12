"""ROADMAP 2.439 (`OMR_VOICES_PLACED_BY_X`, default ON since 2026-12-12) -- two players on one staff are placed by where their marks stand across the page
before the voices are counted. STAGED, EXPORT.

Owning rules (page-facts): marks printed at the same place sound together; where two are printed, the upper head is the upper player's; a
rest printed over or under the other player's notes is that player's rest at that time; a single note or rest in a two-voice bar speaks for
both (Sean 2026-11-19). NEVER: a voice the page does not print; a rest copied into a voice that has its own events.

CONTROLS: the REAL exporter inputs of bars the 2.435 scoreboard's print readers named (events, the meter in force, the run, `Q.VOICES` and
the bar's `Q.GLYPH_OWNER` verdicts), dumped from the 20261210-night records replayed ADJUDICATE..EXPORT on this tree
(`data_voices_placed_by_x_2_439.json`). Each "fix" control FAILS with the flag off and passes with it on; each "never" control is identical
both ways. The readers were models, not Sean -- the print, as they read it, is quoted per bar.
"""
import collections
import copy
import json
import os
import unittest
from types import SimpleNamespace
from unittest import mock

from tools.omr.staged import export as E

FX = os.path.join(os.path.dirname(__file__), "data_voices_placed_by_x_2_439.json")
ENV = E.VOICES_PLACED_BY_X_ENV


class _Rec:
    """The two verdicts these functions read, from the dumped bar; every other quantity has no verdict."""

    def __init__(self, d):
        self._v = {E.R_cell_key(_run(d), int(d["bar"].split("/")[3])): d["voices"]}
        self._o = d["owners"]

    def verdict(self, q, sub):
        if q == E.Q.VOICES:
            v = self._v.get(sub)
            return v if v and v.get("outcome") else None
        if q == E.Q.GLYPH_OWNER:
            return self._o.get(sub)
        return None


def _run(d, unplaced=()):
    r = d["run"]
    cell = SimpleNamespace(unplaced=list(unplaced), detections=[])
    return SimpleNamespace(page=r["page"], system=r["system"], staff=r["staff"], name=r["name"],
                           cells={int(d["bar"].split("/")[3]): cell})


def _bar(name):
    with open(FX) as f:
        d = json.load(f)[name]
    return d, [copy.deepcopy(e) for e in d["events"]], int(d["bar"].split("/")[3])


def _on(flag):
    return mock.patch.dict(os.environ, {ENV: "1" if flag else "0"})


def _units(stream, div):
    return sum(E._event_units(e, div) for e in stream)


def _printed_kinds(stream):
    return [e.get("kind") for e in stream if e.get("kind") not in (E.FORWARD_KIND, E.UNISON_COPY_KIND)]


class TestFlagIsOnByDefault(unittest.TestCase):
    def test_deny_list(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(ENV, None)
            self.assertTrue(E.voices_placed_by_x_enabled())
        for v in ("0", "false", "no", "off", ""):
            with mock.patch.dict(os.environ, {ENV: v}):
                self.assertFalse(E.voices_placed_by_x_enabled())
        for v in ("1", "true", "on", "yes"):
            with mock.patch.dict(os.environ, {ENV: v}):
                self.assertTrue(E.voices_placed_by_x_enabled())


class TestAColumnNeverHoldsTwoMarksOfOneVoice(unittest.TestCase):
    """Litolff p4 s1 oboes bar (st1 c14). Print (reader): "eighth G5 a2 (stem up and down, flags), 3 eighths E-flat5 a2 (beams above and
    below)"; the file wrote voice 2 without the last two shared heads (red, 2 / 1). Cause: the last two heads stand ONE head-box width apart
    (page px 2559-2586 and 2583-2606) and the walk's column joined them -- two marks of one voice at one place -- so the bar was refused and
    written as flag OFF writes it."""
    BAR = "a2_eighths_down_stems_unjoined_litolff_p4_s1_st1_c14"

    def _place(self, flag):
        d, events, ci = _bar(self.BAR)
        counters = collections.Counter()
        with _on(flag):
            streams = E._voice_split(_Rec(d), _run(d), ci, events, [])
            placed = E._place_voices_in_time(streams, d["judged"], d["divisions"], [], counters, family=E.FAMILY_WIND)
        return placed, counters, d["divisions"]

    def test_off_refuses_as_two_marks_of_one_voice(self):
        placed, counters, _ = self._place(False)
        self.assertIsNone(placed)
        self.assertEqual(counters["two_voice_bars_not_placed_two_events_of_one_voice_at_one_place"], 1)

    def test_on_both_players_play_all_four_eighths(self):
        placed, _c, div = self._place(True)
        self.assertIsNotNone(placed)
        want = 2 * div
        self.assertEqual([_units(s, div) for s in placed], [want, want])
        self.assertEqual(_printed_kinds(placed[0]), ["chord"] * 4)             # the four printed eighths, voice 1
        self.assertEqual(_printed_kinds(placed[1]), ["chord"] * 2)             # the two printed down-stems, voice 2
        self.assertEqual([e["kind"] for e in placed[1][2:]], [E.UNISON_COPY_KIND] * 2)    # the last two: carried for both, not printed


class TestANeverChangesABarTheWalkAlreadyPlaced(unittest.TestCase):
    """Two real bars the 2.314 walk places with the flag off (each holds a rest): placed identically with it on."""

    def _place(self, name, flag):
        d, events, ci = _bar(name)
        with _on(flag):
            streams = E._voice_split(_Rec(d), _run(d), ci, events, [])
            return E._place_voices_in_time(streams, d["judged"], d["divisions"], [], collections.Counter(), family=E.FAMILY_WIND)

    def _sig(self, placed):
        return [[(e.get("kind"), e.get("units"), round(float(e.get("x_position", 0)))) for e in st] for st in placed]

    def test_same_placement(self):
        for name in ("placed_off_with_rest_litolff_p2_s0_st2_c5", "placed_off_with_rest_litolff_p4_s1_st3_c2"):
            off, on = self._place(name, False), self._place(name, True)
            self.assertIsNotNone(off, name)
            self.assertEqual(self._sig(off), self._sig(on), name)


class TestARestAHeadAwayIsNotAtTheNotesPlace(unittest.TestCase):
    """Litolff p1 s0 clarinets (st2 c2). Print (reader): "eighth rest, 3 eighths G4 a2 (beams above and below)". The rest stands one head
    to the LEFT of the first unison head: not over it. Flag off the column took them as one moment (refused, red 2 / 1.5); on, the rest is
    its own moment, a unison for both, and the bar adds up."""
    BAR = "eighth_rest_a_head_before_unison_litolff_p1_s0_st2_c2"

    def test_stand_at_one_place(self):
        d, events, _ci = _bar(self.BAR)
        rest = next(e for e in events if e["kind"] == "rest")
        first = min((e for e in events if e["kind"] == "chord"), key=lambda e: e["x_position"])
        self.assertFalse(E._stand_at_one_place((rest, None), (first, 0), 143.0))

    def test_off_refuses_on_places(self):
        d, events, ci = _bar(self.BAR)
        for flag, ok in ((False, False), (True, True)):
            with _on(flag):
                streams = E._voice_split(_Rec(d), _run(d), ci, copy.deepcopy(events), [])
                placed = E._place_voices_in_time(streams, d["judged"], d["divisions"], [], collections.Counter(), family=E.FAMILY_WIND)
            self.assertEqual(placed is not None, ok, flag)


class TestBAnotherStaffsHeadsAreNoVoiceHere(unittest.TestCase):
    """Timpani bars whose `Q.VOICES` second stream is the NEXT staff's heads (Q.GLYPH_OWNER decided to the staff below/above) plus the one
    rest both streams share. Print (readers): Litolff p2 "quarter C3 (stem up), quarter rest" -- "voice 2 rest ... duplicates voice 1's rest;
    one voice only"; Brahms p16 "quarter G2, 8th rest, three beamed 8ths G2" -- "8th rest copied into a phantom voice 2 at onset 0"."""

    def _split(self, name, flag, owners=None):
        d, events, ci = _bar(name)
        if owners is not None:
            d = dict(d, owners=owners(d))
        with _on(flag):
            return E._recorded_voice_split(_Rec(d), _run(d), ci, events, []), d

    def test_off_writes_a_phantom_voice_on_writes_one_line(self):
        for name in ("staff_below_heads_phantom_litolff_p2_s1_st6_c9", "staff_below_heads_phantom_brahms_p16_s1_st8_c6",
                     "staff_above_head_phantom_litolff_p4_s1_st2_c2"):
            off, _d = self._split(name, False)
            self.assertIsNotNone(off, name)
            self.assertTrue(any(all(e["kind"] == "rest" for e in s) for s in off), name)     # a voice of nothing but the shared rest
            on, _d = self._split(name, True)
            self.assertIsNone(on, name)

    def test_the_one_line_adds_up(self):
        for name in ("staff_below_heads_phantom_litolff_p2_s1_st6_c9", "staff_below_heads_phantom_brahms_p16_s1_st8_c6",
                     "staff_above_head_phantom_litolff_p4_s1_st2_c2"):
            d, events, _ci = _bar(name)
            self.assertIsNone(E._bar_holds_out(events, None, d["divisions"], d["judged"]), name)

    def test_never_where_a_mark_of_the_stream_is_this_staffs_own(self):
        # the same real bar with one of the stream's heads owned by THIS staff (CONSTRUCTED from the real owners): the split stands
        def mine(d):
            here = "staff/%(page)s/%(system)s/%(staff)s" % d["run"]
            o = copy.deepcopy(d["owners"])
            val = d["voices"]["value"]
            g = sorted(set(val["voices"][1]) - set(val["rests_in_every_voice"]))[0]     # a head of the phantom stream
            k = "glyph/%(page)s/%(system)s/%(staff)s/" % d["run"] + d["bar"].split("/")[3] + "/%d" % g
            self.assertNotEqual(o[k]["value"], here)
            o[k]["value"] = here
            return o
        on, _d = self._split("staff_below_heads_phantom_litolff_p2_s1_st6_c9", True, owners=mine)
        self.assertIsNotNone(on)

    def test_never_a_recorded_split_whose_streams_have_their_own_notes(self):
        name = "recorded_two_voices_own_notes_litolff_p4_s1_st0_c12"
        off, _d = self._split(name, False)
        on, _d = self._split(name, True)
        self.assertIsNotNone(off)
        self.assertIsNotNone(on)
        self.assertEqual([[e["kind"] for e in s] for s in off], [[e["kind"] for e in s] for s in on])


class TestCARestOverANoteIsTheOtherPlayers(unittest.TestCase):
    """Brahms p15 s0 bassoons (st3 c7), 6/8. Print (reader): "lower G2 dotted quarter x902 strung after upper quarter rest x896" -- the
    quarter rest stands over the G2. Flag off: one line of 4.5 quarters (red). On: the rest is the upper player's at the time the G2 sounds."""
    BAR = "rest_over_lower_players_note_brahms_p15_s0_st3_c7"

    def _size(self, name, flag, unplaced=()):
        d, events, ci = _bar(name)
        counters = collections.Counter()
        with _on(flag):
            ev, streams = E._size_rest_alone_in_its_voice(_Rec(d), _run(d, unplaced), ci, events, None, d["judged"], counters,
                                                         d["divisions"])
        return streams, counters, d

    def test_off_one_line(self):
        streams, _c, _d = self._size(self.BAR, False)
        self.assertIsNone(streams)

    def test_on_two_players(self):
        streams, c, d = self._size(self.BAR, True)
        self.assertIsNotNone(streams)
        div = d["divisions"]
        self.assertEqual([_units(s, div) for s in streams], [3 * div, 3 * div])
        g2 = streams[1][-1]
        self.assertEqual(g2["kind"], "chord")
        self.assertEqual(g2["noteheads"][0]["stem_direction_read"], "down")
        self.assertEqual(_units(streams[1][:-1], div), int(1.5 * div))      # the G2 sounds at beat 1.5, with the rest over it
        self.assertEqual(_printed_kinds(streams[0]), ["chord", "rest", "rest", "rest"])
        self.assertEqual(c["voices_placed_by_x_bars"], 1)
        self.assertIsNone(E._bar_holds_out(_bar(self.BAR)[1], streams, div, d["judged"]))

    def test_placed_once_never_walked_twice(self):
        streams, _c, d = self._size(self.BAR, True)
        with _on(True):
            again = E._place_voices_in_time(streams, d["judged"], d["divisions"], [], collections.Counter(), family=E.FAMILY_WIND)
        self.assertIs(again, streams)

    def test_never_with_a_glyph_of_the_bar_not_written(self):
        streams, _c, _d = self._size(self.BAR, True, unplaced=[{"sub": "glyph/15/0/3/7/99", "reason": "not_a_notehead:too_narrow"}])
        self.assertIsNone(streams)

    def test_never_a_bar_with_no_rest_over_a_note(self):
        # Brahms p16 s0 contrabasses (st13 c4): one line, over-full, no rest stands over a note -- not this rule's
        streams, c, _d = self._size("one_line_overfull_no_rest_over_note_brahms_p16_s0_st13_c4", True)
        self.assertIsNone(streams)
        self.assertEqual(c["voices_placed_by_x_bars"], 0)

    def test_never_a_one_line_bar_that_adds_up(self):
        streams, _c, _d = self._size("staff_below_heads_phantom_brahms_p16_s1_st8_c6", True)
        self.assertIsNone(streams)


if __name__ == "__main__":
    unittest.main()
