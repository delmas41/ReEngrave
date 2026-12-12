"""ROADMAP 2.445 -- a found whole rest is written past a rest box that cannot hide a note (STAGED EXPORT, `_place_found_whole_rests`,
flag `OMR_FOUND_REST_PAST_REST_BOXES`, default OFF).

THE RULE, as a musician says it: a whole rest the search found in a bar that holds no note is written even where the detector also boxed
a rest there -- that box is the same block seen twice, or the next staff's rest seen in the margin of the cut. NEVER: a head box, or a
rest of another length close to this staff, keeps the bar unread, as before.

Real marks (fixture `found_rest_past_rest_boxes_2_445.json.gz`: each bar's search row, verdict, head/rest/ledger boxes, staff lines and
the exporter's own fate for every box, cut from a real export of the 20261210-night records on this tree). Our crop look at the print
: each WRITTEN bar prints one whole rest and nothing else on its staff.
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import export as E
from tools.omr.staged.record import Q

FX = json.loads(gzip.decompress((pathlib.Path(__file__).parent / "fixtures" / "found_rest_past_rest_boxes_2_445.json.gz").read_bytes()))
FLAG = E.FOUND_REST_PAST_REST_BOXES_ENV

#: unread OFF, written ON: the rest's own block narrowed whole|half (Litolff), the next staff's rest clipped by the crop or outside the staff
WRITTEN_ON = ["litolff|4/0/1/0", "litolff|6/0/1/0", "litolff|10/0/2/0", "litolff|2/0/5/5",
              "brahms|13/0/4/11", "brahms|3/0/6/10", "brahms|12/1/7/8", "brahms|4/1/6/7"]
#: unread OFF and ON: a head box (Litolff a wide box, Brahms a narrow one), or a short rest clipped but close to the staff
NEVER = ["litolff|2/1/5/12", "brahms|15/1/0/2", "brahms|13/1/6/6", "brahms|16/0/6/10"]
#: written OFF and ON: a bar whose only boxes are ledger lines
ALWAYS = ["litolff|6/0/1/5"]


class _Rec:
    """One bar of the record, as `_place_found_whole_rests` and its helpers read it."""

    def __init__(self, bar):
        self.bar = bar

    def obs_of(self, q):
        if q == Q.EMPTY_BAR_REST_SEARCH:
            return [self.bar["search"]]
        if q == Q.GLYPH_BOX:
            return list(self.bar["glyph_boxes"])
        return []

    def obs(self, q, key):
        if q == Q.GLYPH_BOX:
            return [o for o in self.bar["glyph_boxes"] if o["subject"] == key]
        if q == Q.STAFF_LINES and key == self.bar["staff"]:
            return list(self.bar["staff_lines"])
        return []

    def verdict(self, q, subject):
        return self.bar["verdict"] if q == Q.EMPTY_BAR_WHOLE_REST and subject == self.bar["search"]["subject"] else None


def written(key: str, on: bool) -> bool:
    bar = FX[key]
    s = E._parse_subject(bar["search"]["subject"])
    run = E.StaffRun(key=bar["staff"], page=s["page"], system=s["system"], staff=s["staff"], n_measures=s["cell"] + 1)
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0", E.FOUND_WHOLE_REST_ENV: "1", E.WHOLE_REST_SEARCH_OWN_BAR_ENV: "1"}):
        E._place_found_whole_rests(_Rec(bar), {bar["staff"]: run}, None, {}, bar["fates"])
    cell = run.cells.get(s["cell"])
    return bool(cell and any(d.get("found_whole_rest") for d in cell.detections))


class FoundRestPastRestBoxes(unittest.TestCase):

    def test_flag_default_off(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertFalse(E.found_rest_past_rest_boxes_enabled())

    def test_fixture_holds_every_case(self):
        self.assertEqual(set(FX), set(WRITTEN_ON + NEVER + ALWAYS))

    def test_unread_off(self):
        for key in WRITTEN_ON:
            self.assertFalse(written(key, on=False), key)

    def test_written_on(self):
        for key in WRITTEN_ON:
            self.assertTrue(written(key, on=True), key)

    def test_never_cases_stay_unread(self):
        for key in NEVER:
            self.assertFalse(written(key, on=False), key)
            self.assertFalse(written(key, on=True), key)

    def test_ledger_only_bar_written_both_ways(self):
        for key in ALWAYS:
            self.assertTrue(written(key, on=False), key)
            self.assertTrue(written(key, on=True), key)

    def test_the_rests_own_block_must_hold_the_found_ink(self):
        # the same narrowed whole-rest box, moved off the found ink by its own width, is no longer the same block: unread ON
        bar = json.loads(json.dumps(FX["litolff|4/0/1/0"]))
        for g in bar["glyph_boxes"]:
            pb = g["detail"]["bbox_page_px"]
            w = pb[2] - pb[0]
            g["detail"]["bbox_page_px"] = [pb[0] + 2 * w, pb[1], pb[2] + 2 * w, pb[3]]
        FX["_moved"] = bar
        try:
            self.assertFalse(written("_moved", on=True))
        finally:
            FX.pop("_moved")


if __name__ == "__main__":
    unittest.main()
