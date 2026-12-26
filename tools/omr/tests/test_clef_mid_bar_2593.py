"""ROADMAP 2.593 r10 -- a clef is never written LATER than its ink (`OMR_CLEF_CHANGE_BAR_FROM_ITS_INK`, built OFF, now default ON). STAGED EXPORT
(`export._clef_at_bar` / `clef_mid_at_bar_start`).

THE ROWS ARE REAL: `data_clef_mid_bar_2593.json.gz`, every GATHER row of Litolff p11 system 0 staff 2 (Bassoons) bars 0, 1, 11, 12 of the
2026-12-17 ON gather (cut with `benchmarks/value-marks-joined-2026-12/make_fixture.py`). In the file's numbering of this slice: bar 1 is the
movement's bar 202 -- a tenor clef printed INSIDE the bar after a rest, before the beamed notes; the rest before it is written from another
box, so its place among the bar's marks cannot be written. Round 9 wrote it at the start of the NEXT bar (the G4s before it read in the old
clef). Bar 12 is the movement's bar 213 -- a bass clef after the bar's note, before the barline: written after that note.
"""
import gzip
import json
import os
import pathlib
import re
import unittest
from unittest import mock

from tools.omr.staged import export as E
from tools.omr.staged.review import rerun as RR

FIX = pathlib.Path(__file__).resolve().parent / "data_clef_mid_bar_2593.json.gz"
FL = ("OMR_HEAD_PLACE_FROM_INK", "OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD", "OMR_OPEN_ARC_CHORD_MEMBERS", "OMR_CLEF_CHANGE_BAR_FROM_ITS_INK")
_X = {}


def _bars(on, fallback=True):
    key = (on, fallback)
    if key not in _X:
        with gzip.open(FIX, "rt") as fh:
            rows = json.load(fh)
        with mock.patch.dict(os.environ, {f: "1" if on else "0" for f in FL}):
            log, _ = RR.rebuild_gather(rows)
            RR.run_stages(log)
            if fallback:
                xml, _r = E.to_musicxml({"record": log.to_json()})
            else:
                with mock.patch.object(E, "clef_mid_at_bar_start", lambda run, i: False):
                    xml, _r = E.to_musicxml({"record": log.to_json()})
        out = {}
        for n, body in re.findall(r'<measure number="(\d+)"[^>]*>(.*?)</measure>', xml, re.S):
            seq = re.findall(r'<clef( color="[^"]+")?>\s*<sign>(\w)</sign>\s*<line>(\d)</line>|<note', body)
            out[int(n)] = ["clef " + x[1] + x[2] + (" blue" if x[0] else "") if x[1] else "note" for x in seq]
        _X[key] = out
    return _X[key]


class TestNeverLaterThanItsInk(unittest.TestCase):
    def test_OFF_writes_the_tenor_clef_at_its_bars_start(self):
        self.assertEqual(_bars(False)[1][0], "clef C4")

    def test_ON_bar_202_the_clef_is_at_its_own_bars_start_marked(self):
        self.assertEqual(_bars(True)[1][0], "clef C4 blue")
        self.assertNotIn("clef C4", " ".join(_bars(True)[2]))

    def test_RED_without_the_rule_it_falls_to_the_next_bar(self):
        b = _bars(True, fallback=False)
        self.assertNotIn("clef C4", " ".join(b[1]))
        self.assertEqual(b[2][0], "clef C4")

    def test_ON_bar_213_the_clef_stays_after_its_note(self):
        self.assertEqual(_bars(True)[12], ["note", "clef F4"])


if __name__ == "__main__":
    unittest.main()
