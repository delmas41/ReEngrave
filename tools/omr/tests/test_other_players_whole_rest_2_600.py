"""ROADMAP 2.600 -- the other player's whole rest, hanging from a lower line (STAGED ADJUDICATE `rest_search` + EXPORT
`_place_found_whole_rests`, flag `OMR_OTHER_PLAYERS_WHOLE_REST`, default ON since 2026-12-18).

THE RULE, as a musician says it: a whole rest is a filled block hanging below a staff line; in a bar where one player of a pair
plays and the other rests, the resting player's whole rest hangs from the middle line or lower, and it is still that player's
whole rest. NEVER a block sitting on a line, a hollow head, a block narrower than a whole rest, a block another stroke touches,
or a block a head or rest box already reads.

Real marks (fixture `other_players_whole_rest_2_600.json.gz`: each bar's one page stroke from the page stroke map, its cell box,
the detector's boxes in the bar and the whole-rest search row, cut from the 20261213-night Litolff record). Sean's bars
(`data/hand-truth/bars/imslp984073/`): 4/0/1/2 Oboe 85 `C6/2 || R`, 6/0/1/11 Oboe 156 `G5/2 || R`, 9/1/1/4 Oboe 266 `Eb5/2 || R`
(lost today); 8/0/0/9 Flute 215 `Db6/2 || R` (kept today, by its restWhole box); 2/0/6/0 `R` (its one-voice place, found by the
search); 9/0/3/7 `C3+C4/2~`, 2/0/8/5 `r/8 Ab4/8*3`,
6/1/7/10 `Eb5+Eb6/2*` (no whole rest in his bar).
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401 -- registers decisions
from tools.omr.staged import export as E
from tools.omr.staged.adjudicators import rest_search as RS
from tools.omr.staged.record import Log, Outcome, Q, Subject, Kind, cell as R_cell, glyph as R_glyph

FX = json.loads(gzip.decompress((pathlib.Path(__file__).parent / "fixtures" / "other_players_whole_rest_2_600.json.gz").read_bytes()))
FLAG = RS.OTHER_PLAYERS_WHOLE_REST_ENV

LOST = ("4/0/1/2", "6/0/1/11", "9/1/1/4")           # his bar prints the other player's whole rest; no box, no rest read today
KEPT_BY_ITS_BOX = ("8/0/0/9",)                       # the same block under a detector restWhole box: that box reads it
NO_REST = {"9/0/3/7": "not_filled", "2/0/8/5": "narrower_than_a_whole_rest"}   # his bar has no whole rest: a hollow head, a black head
ONE_VOICE = "2/0/6/0"                                # his bar `R`: the whole rest in its one-voice place, read by the search as before
TOUCHED = ("6/1/7/10",)                              # a block at a stem's end: another stroke touches it


def _log(key: str) -> Log:
    bar = FX[key]
    p, s, st, c = (int(v) for v in key.split("/"))
    log = Log()
    log.observe(Subject(Kind.PAGE, page=p), Q.PAGE_STROKE, bar["stroke_value"], reader="cv_page_strokes", frame="page", **bar["stroke"])
    log.observe(R_cell(p, s, st, c), Q.CELL_BOX, bar["cell_box"], reader="geometry", frame="cell:%d" % c)
    for g in bar["glyph_boxes"]:
        gi = int(g["subject"].split("/")[-1])
        log.observe(R_glyph(p, s, st, c, gi), Q.GLYPH_BOX, g["value"], reader="detector", frame="cell:%d" % c, score=g.get("score"),
                    bbox_page_px=g["detail"]["bbox_page_px"])
    log.observe(R_cell(p, s, st, c), Q.EMPTY_BAR_REST_SEARCH, bar["search"]["value"], reader="cv_rest_search", frame="cell:%d" % c,
                **bar["search"]["detail"])
    return log


def decide(key: str, on: bool):
    log = _log(key)
    p, s, st, c = (int(v) for v in key.split("/"))
    log.freeze()
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
        return adjudicate.adjudicate_one(log, adjudicate.REGISTRY[Q.EMPTY_BAR_WHOLE_REST], R_cell(p, s, st, c))


class OtherPlayersWholeRest(unittest.TestCase):

    def test_flag_default_on(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertTrue(RS.other_players_whole_rest_enabled())
        for off in ("0", "false", "no", "off", ""):
            with mock.patch.dict(os.environ, {FLAG: off}):
                self.assertFalse(RS.other_players_whole_rest_enabled(), off)

    def test_off_every_bar_abstains_as_before(self):
        for key in set(FX) - {ONE_VOICE}:
            v = decide(key, on=False)
            self.assertEqual(v.outcome, Outcome.ABSTAINED, key)
            self.assertEqual(v.reason, "not_found_by_search", key)

    def test_on_the_lost_rests_are_read(self):
        for key in LOST:
            v = decide(key, on=True)
            self.assertEqual(v.outcome, Outcome.DECIDED, key)
            self.assertIs(v.value, True)
            self.assertEqual(v.reason, RS.OTHER_PLAYERS_WHOLE_REST_REASON)
            self.assertIn(v.detail["line_and_side"]["line_step"], RS.LOWER_HANG_LINE_STEPS)
            self.assertEqual(len(v.detail["ink_bbox_canonical"]), 4)

    def test_on_a_block_its_rest_box_reads_is_left_to_that_box(self):
        for key in KEPT_BY_ITS_BOX:
            self.assertTrue(RS.other_players_whole_rest(FX[key]["stroke"])["ok"], key)      # by ink it IS the rest ...
            self.assertEqual(decide(key, on=True).outcome, Outcome.ABSTAINED, key)        # ... and its box already reads it

    def test_never_where_his_bar_has_no_whole_rest(self):
        for key, why in NO_REST.items():
            self.assertEqual(RS.other_players_whole_rest(FX[key]["stroke"])["why"], why, key)
            self.assertEqual(decide(key, on=True).outcome, Outcome.ABSTAINED, key)

    def test_never_a_block_another_stroke_touches(self):
        for key in TOUCHED:
            self.assertTrue(FX[key]["stroke"]["touches"], key)
            self.assertEqual(decide(key, on=True).outcome, Outcome.ABSTAINED, key)

    def test_the_one_voice_place_is_the_search_s(self):
        self.assertEqual(RS.other_players_whole_rest(FX[ONE_VOICE]["stroke"])["why"], "not_a_lower_line")
        v = decide(ONE_VOICE, on=True)
        self.assertEqual(v.reason, "whole_rest_found_by_search")       # unchanged: the search reads it

    def test_the_fixture_holds_every_case(self):
        self.assertEqual(set(FX), set(LOST + KEPT_BY_ITS_BOX + TOUCHED + (ONE_VOICE,)) | set(NO_REST))


class ExportPlacesIt(unittest.TestCase):

    def _run(self):
        return E.StaffRun(key="staff/4/0/1", page=4, system=0, staff=1, n_measures=3)

    def test_written_beside_the_notes_as_a_whole_rest_from_ink_blue(self):
        v = decide("4/0/1/2", on=True)
        run = self._run()
        cell = run.cells.setdefault(2, E.Cell(4, 0, 1, 2))
        cell.detections.append({"category": "notehead", "class": "noteheadHalfOnLine", "bbox_page": [790.0, 560.0, 20.0, 12.0]})
        self.assertTrue(E._place_other_players_whole_rest(run, 2, "cell/4/0/1/2", v.detail, {}))
        det = cell.detections[-1]
        self.assertEqual(det["class"], "restWhole")
        self.assertTrue(det["whole_rest_from_ink"])
        self.assertEqual(det["guess"]["rule"], E.OTHER_PLAYERS_WHOLE_REST_RULE)

    def test_never_a_second_rest_on_a_written_rest(self):
        v = decide("4/0/1/2", on=True)
        pb = v.detail["bbox_page_px"]
        run = self._run()
        cell = run.cells.setdefault(2, E.Cell(4, 0, 1, 2))
        cell.detections.append({"category": "rest", "class": "restWhole", "bbox_page": [pb[0] - 1, pb[1] - 1, pb[2] - pb[0] + 2, pb[3] - pb[1] + 2]})
        self.assertFalse(E._place_other_players_whole_rest(run, 2, "cell/4/0/1/2", v.detail, {}))
        self.assertEqual(len(cell.detections), 1)

    def test_taken_back_where_the_bar_gives_it_no_voice_of_its_own(self):
        """p6 Flute/Oboe bar 153 (his `r/8 D6/8*2 C6/8 || R`): a misread head in the bar keeps the notes from filling the meter alone, so
        the rest gets no voice; written into the playing line it pushed his notes two beats late. It is taken back, counted."""
        import collections
        rest = {"kind": "rest", "rest": {"other_players_whole_rest": True, "class": "restWhole"}}
        note = {"kind": "chord"}
        counters = collections.Counter()
        with mock.patch.object(E, "_size_rest_alone_in_its_voice_core", lambda *a: ([note, rest], None)):
            ev, st = E._size_rest_alone_in_its_voice(None, None, 0, [note, rest], None, None, counters, 4)
        self.assertEqual(ev, [note])
        self.assertIsNone(st)
        self.assertEqual(counters["other_players_whole_rests_not_given_a_voice"], 1)

    def test_kept_where_it_stands_alone_in_its_voice(self):
        import collections
        rest = {"kind": "rest", "rest": {"other_players_whole_rest": True, "class": "restWhole"}}
        note = {"kind": "chord"}
        counters = collections.Counter()
        with mock.patch.object(E, "_size_rest_alone_in_its_voice_core", lambda *a: ([note, rest], [[note], [rest]])):
            ev, st = E._size_rest_alone_in_its_voice(None, None, 0, [note, rest], None, None, counters, 4)
        self.assertEqual(ev, [note, rest])
        self.assertEqual(st, [[note], [rest]])
        self.assertEqual(counters["other_players_whole_rests_not_given_a_voice"], 0)


if __name__ == "__main__":
    unittest.main()
