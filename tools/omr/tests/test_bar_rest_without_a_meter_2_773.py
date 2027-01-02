"""ROADMAP 2.773 -- A WHOLE REST ALONE IN ITS BAR IS THE BAR'S REST, METER OR NO METER (`OMR_BAR_REST_WRITTEN_WITH_NO_METER`, default ON 2027-01-01).
STAGED EXPORT.

Sean: *"A whole rest means the BAR whatever the meter"* (page-facts §1). The fault (Probe EO, 2.772): ten of his fourteen answered pages are
read without the page that prints the time signature, so a lone whole rest was written as a plain whole rest of four quarters in a bar of three
(Brahms) or two (Litolff): 720 rests.

The real cases are the inputs the switch itself received on the saved reads of 2027-01-01 (`fixtures/bar_rest_without_a_meter_2_773.json.gz`):
the events, the voice lines and the system's own meter verdict, both publishers. Each case fails with the switch off.
"""
from __future__ import annotations

import collections
import copy
import gzip
import json
import os
import pathlib
import unittest
import xml.etree.ElementTree as ET
from unittest import mock

from tools.omr.staged import export as SX
from tools.omr.staged import lilypond as LY
from tools.omr.staged.record import Q
from tools.omr.tests.test_staged_export import _add_rest, _one_staff_page, _vrd

FLAG = SX.BAR_REST_NO_METER_ENV
FX = json.loads(gzip.decompress((pathlib.Path(__file__).parent / "fixtures" / "bar_rest_without_a_meter_2_773.json.gz").read_bytes()))
THREE_EIGHT_LONG = {"numerator": 6, "denominator": 8, "raw": "6/8"}
UNFLAGGED_WHOLE = {"beats": 4.0, "written": 4.0, "dots": 0, "is_rest": True}


def _on(on: bool = True):
    return mock.patch.dict(os.environ, {FLAG: "1" if on else "0"})


class _Rec:
    """The one thing the switch asks the record: this system's meter verdict, as the read filed it."""
    def __init__(self, verdict):
        self._v = verdict

    def verdict(self, quantity, subject):
        return self._v if quantity == Q.METER else None


class _Run:
    def __init__(self, case):
        self.page, self.system, self.staff = case["page"], case["system"], case["staff"]


def _apply(case, on=True, judged=None):
    counters = collections.Counter()
    events = copy.deepcopy(case["events"])
    # the exporter's voice lines hold the very dicts of `events`; the fixture's JSON copies are linked back to them
    streams = None if case["streams"] is None else [[next(e for e in events if e == s) for s in line] for line in case["streams"]]
    before = (copy.deepcopy(events), copy.deepcopy(streams))
    with _on(on):
        out = SX._bar_rest_without_a_meter(_Rec(case["meter_verdict"]), _Run(case), events, streams,
                                           judged if judged is not None else case["judged"], case["divisions"], counters)
    return before, out, counters


def _rests(events):
    return [e for e in events if (e.get("rest") or {}).get("class") == "restWhole"]


class RealBarRestsOnBothPublishers(unittest.TestCase):
    WANT = {"brahms_trumpet_272": 3.0, "brahms_horn_67": 3.0,
            "litolff_timpani_277": 2.0, "litolff_viola_209": 2.0}

    def test_the_lone_whole_rest_takes_the_bar_the_system_names(self):
        for name, quarters in self.WANT.items():
            with self.subTest(name):
                case = FX[name]
                (before, _s), (events, streams), counters = _apply(case)
                rest = _rests(events)[0]
                self.assertTrue(rest["rest"]["measure_rest"])
                self.assertEqual(rest["duration_beats"], quarters)
                self.assertIsNone(rest["rest"].get("guess"))
                self.assertEqual(counters["bar_rests_written_with_no_meter"], 1)
                self.assertFalse(_rests(before)[0]["rest"].get("measure_rest"))

    def test_with_the_switch_off_nothing_changes(self):
        for name in self.WANT:
            with self.subTest(name):
                (events0, streams0), (events, streams), counters = _apply(FX[name], on=False)
                self.assertEqual((events, streams), (events0, streams0))
                self.assertFalse(counters)

    def test_a_meter_in_force_is_left_alone(self):
        case = FX["brahms_trumpet_272"]
        (events0, _s), (events, _st), counters = _apply(case, judged=THREE_EIGHT_LONG)
        self.assertEqual(events, events0)
        self.assertFalse(counters)

    def test_two_rests_in_one_line_are_left_alone(self):
        """Brahms p4 Horn 75 (Probe EO cause F): one rest boxed in two halves stands in one line -- not a lone rest."""
        case = FX["brahms_horn_75_two_rests"]
        (events0, _s), (events, _st), counters = _apply(case)
        self.assertEqual(events, events0)
        self.assertFalse(counters)

    def test_a_system_whose_bars_disagree_is_blue_with_what_it_saw(self):
        """Litolff system 6/0: fourteen bars read two quarters, one reads one."""
        case = FX["litolff_disputed_system"]
        self.assertTrue(case["meter_verdict"]["detail"]["bars_disagree"])
        (_b, _s), (events, _st), counters = _apply(case)
        rest = _rests(events)[0]
        self.assertTrue(rest["rest"]["measure_rest"])
        self.assertEqual(rest["duration_beats"], 2.0)
        guess = rest["rest"]["guess"]
        self.assertEqual(guess["rule"], SX.BAR_REST_LENGTH_DISPUTED_RULE)
        self.assertEqual([c["value"] for c in guess["candidates"]], [1.0, 2.0])
        self.assertEqual(counters["bar_rests_written_with_no_meter_length_not_agreed"], 1)

    def test_a_system_that_names_no_length_is_blue_and_keeps_four(self):
        case = copy.deepcopy(FX["brahms_trumpet_272"])
        case["meter_verdict"] = {"outcome": "abstained", "reason": "no_evidence", "detail": {}}
        (_b, _s), (events, _st), _c = _apply(case)
        rest = _rests(events)[0]
        self.assertEqual(rest["duration_beats"], 4.0)
        self.assertTrue(rest["rest"]["measure_rest"])
        self.assertEqual(rest["rest"]["guess"]["rule"], SX.BAR_REST_LENGTH_UNKNOWN_RULE)


def _meterless_page():
    page = _one_staff_page(notes=[], meter=None)
    _add_rest(page, 0, "restWhole", dict(UNFLAGGED_WHOLE))
    page["record"]["verdicts"].append(_vrd(9001, "system/0/0", Q.METER, None))
    v = page["record"]["verdicts"][-1]
    v.update(outcome="abstained", reason="bars_name_a_length_without_a_form",
             detail={"length": 3.0, "bars_disagree": 0, "bar_lengths_seen": {"3.0": 10}})
    return page


class TheWrittenFiles(unittest.TestCase):
    def test_musicxml_says_the_bar_and_writes_no_time(self):
        with _on():
            xml, rep = SX.to_musicxml(_meterless_page())
        root = ET.fromstring(xml)
        self.assertEqual(root.find(".//rest").get("measure"), "yes")
        self.assertEqual(int(root.find(".//note/duration").text), 3 * int(root.find(".//divisions").text))
        self.assertIsNone(root.find(".//time"))
        self.assertIsNone(root.find(".//note/type"))
        self.assertEqual(rep["written"]["bar_rests_written_with_no_meter"], 1)

    def test_lilypond_writes_the_same_length(self):
        with _on():
            ly, _rep = LY.to_lilypond(_meterless_page())
        self.assertIn("r2.", ly)
        self.assertNotIn("\\time", ly)
        # the barlines fall where the bars end: timing only, nothing printed
        self.assertIn("\\set Timing.measureLength = #(ly:make-moment 6/8)", ly)
        with _on(False):
            self.assertNotIn("measureLength", LY.to_lilypond(_meterless_page())[0])

    def test_off_is_the_old_plain_whole_rest(self):
        """The control that must fail where the switch is off."""
        with _on(False):
            xml, _rep = SX.to_musicxml(_meterless_page())
        self.assertIsNone(ET.fromstring(xml).find(".//rest").get("measure"))
        self.assertEqual(ET.fromstring(xml).find(".//note/type").text, "whole")

    def test_unset_is_on_and_only_an_off_word_turns_it_off(self):
        for v, want in ((None, True), ("", True), ("1", True), ("on", True), ("0", False), ("false", False), ("no", False), ("OFF", False)):
            with mock.patch.dict(os.environ, {} if v is None else {FLAG: v}):
                if v is None:
                    os.environ.pop(FLAG, None)
                self.assertEqual(SX.bar_rest_with_no_meter_enabled(), want, v)


class TheScorerSaysWhetherAMeterWasInForce(unittest.TestCase):
    def test_a_page_with_no_time_is_named_and_its_bar_rest_counted_apart(self):
        from tools.omr.staged import bar_truth as BT, lane_report as LR
        with _on(False), LR.traced_export():
            xml, _rep = SX.to_musicxml(_meterless_page())
        truth = {("brahms", 0): [dict(events="R", place=dict(system=0, staff=0, cell=0, bar="1", staff_name="Flute"), marks="", kinds_complete=[])]}
        res = BT.score_file(xml, "brahms", [0], truth)
        if res["covered"]:
            self.assertIsNone(res["meter"][0]["meter"])
            self.assertIn("NO METER", BT.meter_line(0, res["meter"][0]))
            self.assertEqual(sum(1 for i in res["items"] if i.get("no_meter")), 1)
        else:
            self.fail("the read did not hold the page")

    def test_a_page_with_a_time_says_where_it_came_from(self):
        from tools.omr.staged import bar_truth as BT
        line = BT.meter_line(4, dict(bars=10, without=0, meter="3/4", from_page=1))
        self.assertEqual(line, "p4: meter: known from page 1 (3/4)")


if __name__ == "__main__":
    unittest.main()
