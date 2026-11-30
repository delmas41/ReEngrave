"""ROADMAP 2.370 r2 (`OMR_DECIDED_VOICES_STAND`, default OFF), STAGED EXPORT.

Two voices the page has already decided stay two voices when each fills the same time. The settle step (`_settle_divisi_pairs`) counted
EVERY rest in BOTH streams (`voicing.split_events_into_voices`, a V1 rendering convenience) and took the stem directions off a bar the
record had split into two equal voices; the heads at one x then fused and `_recorded_voice_split` refused the chord that straddled the
two streams.

CONTROLS ARE REAL BARS: the cells' detections as EXPORT held them at the settle step, and their `Q.VOICES` verdicts, cut from the
20261127-night Brahms record (pages 7 and 21), `fixtures/real_bars_2_370_brahms_p7_p21.json`. Judged tile 12 is 21/1/1/5.
"""
import copy
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as E
from tools.omr.staged.record import Q

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "real_bars_2_370_brahms_p7_p21.json").read_text())
FLAG = E.DECIDED_VOICES_STAND_ENV


class _Rec:
    """Just `verdict`, which is all the settle step and `_recorded_voice_split` ask of the record."""

    def __init__(self, bar):
        self.bar = bar

    def verdict(self, quantity, subject):
        if quantity != Q.VOICES or self.bar["voices"] is None:
            return None
        return {"outcome": self.bar["voices"], "value": self.bar["value"]}


def _settle(name, flag):
    bar = FIX[name]
    page, system, staff, index = bar["cell"]
    run = E.StaffRun(key="k", page=page, system=system, staff=staff)
    cell = E.Cell(page, system, staff, index, detections=copy.deepcopy(bar["dets"]))
    run.cells[index] = cell
    stats = {}
    with mock.patch.dict(os.environ, {FLAG: flag}):
        E._settle_divisi_pairs({"k": run}, stats, _Rec(bar))
    return run, index, cell, stats


def _kept(cell):
    return any(d.get("stem_direction") for d in cell.detections)


def _written_split(name, flag):
    run, index, cell, stats = _settle(name, flag)
    events = E._group_chords(cell.detections)
    why = []
    streams = E._recorded_voice_split(_Rec(FIX[name]), run, index, events, why)
    return cell, events, streams, why, stats


class TestDecidedTwoVoicesStand(unittest.TestCase):

    def test_tile_12_stays_two_voices_and_each_voice_adds_up(self):
        cell, events, streams, why, stats = _written_split("tile12", "1")
        self.assertTrue(_kept(cell))
        self.assertEqual(stats.get("bars_kept_two_voices_by_the_record"), 1)
        self.assertIsNotNone(streams, why)
        self.assertEqual(len(streams), 2)
        totals = [sum(E._event_units(e, 720) for e in s) for s in streams]
        self.assertEqual(totals[0], totals[1])
        self.assertEqual(totals[0], 12 * 180)       

    def test_bar_21_1_1_9_stays_two_voices_and_each_voice_adds_up(self):
        cell, events, streams, why, stats = _written_split("bar21_1_1_9", "1")
        self.assertTrue(_kept(cell))
        self.assertIsNotNone(streams, why)
        totals = [sum(E._event_units(e, 720) for e in s) for s in streams]
        self.assertEqual(totals[0], totals[1])

    def test_no_head_is_written_twice_or_dropped(self):
        for name in ("tile12", "bar21_1_1_9"):
            cell, events, streams, why, _ = _written_split(name, "1")
            heads = [id(h) for e in events for h in (e.get("noteheads") or ())]
            written = [id(h) for s in streams for e in s for h in (e.get("noteheads") or ())]
            self.assertEqual(sorted(heads), sorted(written), name)
            self.assertEqual(len(written), len(set(written)), name)

    def test_flag_off_is_today_the_directions_come_off_and_the_chord_is_refused(self):
        for name in ("tile12", "bar21_1_1_9"):
            cell, events, streams, why, stats = _written_split(name, "0")
            self.assertFalse(_kept(cell), name)
            self.assertIn("bars_left_fused_streams_carry_unequal_time", stats)
            self.assertIsNone(streams)
            self.assertIn("event_straddles_two_streams", why)

    def test_a_real_bar_whose_streams_are_unequal_stays_as_today(self):
        for name in ("unequal_21_1_3_9", "unequal_21_1_4_0"):
            on = _settle(name, "1")
            off = _settle(name, "0")
            self.assertFalse(_kept(on[2]), name)
            self.assertEqual([d.get("stem_direction") for d in on[2].detections],
                             [d.get("stem_direction") for d in off[2].detections], name)
            self.assertNotIn("bars_kept_two_voices_by_the_record", on[3])

    def test_a_bar_already_kept_is_the_same_either_way(self):
        for name in ("equal_already_7_1_1_4", "equal_already_21_1_1_7"):
            on = _settle(name, "1")
            off = _settle(name, "0")
            self.assertEqual([d.get("stem_direction") for d in on[2].detections],
                             [d.get("stem_direction") for d in off[2].detections], name)
            self.assertNotIn("bars_kept_two_voices_by_the_record", on[3])

    def test_a_bar_whose_voices_are_not_decided_is_never_kept_by_this_rule(self):
        on = _settle("abstained_7_1_3_5", "1")
        self.assertNotIn("bars_kept_two_voices_by_the_record", on[3])
        self.assertEqual([d.get("stem_direction") for d in on[2].detections],
                         [d.get("stem_direction") for d in _settle("abstained_7_1_3_5", "0")[2].detections])

    def test_a_note_the_verdict_puts_in_both_streams_refuses_the_keep(self):
        bar = copy.deepcopy(FIX["tile12"])
        v = bar["value"]
        v["voices"][1] = list(v["voices"][1]) + [v["voices"][0][0]]     # a note named by both streams
        rec = _Rec(bar)
        page, system, staff, index = bar["cell"]
        run = E.StaffRun(key="k", page=page, system=system, staff=staff)
        events = E._group_chords(copy.deepcopy(bar["dets"]))
        self.assertFalse(E._recorded_streams_carry_equal_time(rec, run, index, events))


if __name__ == "__main__":
    unittest.main()
