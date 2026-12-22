"""ROADMAP 2.612 (flags `OMR_BARLINE_MAY_BREAK_FOR_A_WORD`, `OMR_STEMS_BESIDE_A_BARLINE_ARE_NOT_A_BARLINE`, both OFF; STAGED GATHER via
the shared barline pass `measure_extractor._system_barline_columns`).

The rule (wording ours, Sean 2026-12-21 shown Sheet B: "Yes, build it"): "A barline runs from the top line to the bottom line of every staff
in the system, whether the staff holds notes or rests. Between the staves the printer may break it for a word. A row of stems stands only
where there are notes, and each stem ends at a notehead. A row of stems right beside a real barline is never a second barline."

Controls from REAL page ink (`fixtures/barline_broken_for_a_word_2612.json.gz`, cut by the lane from the 600 dpi render: each WHOLE system
(full height and width, so its own narrowest bar is read as on the page), with the page-wide pass's own clusters, votes and per-staff x, and the old rule's lists for that system):
  * the missed barline -- full-size Litolff (imslp575951) p7 s0 x=3155, his 218|219, stopped between the staves for "sempre piu p": READ;
  * the invented column and its real neighbour -- full-size p8 s1 x=2854, a tutti chord's stems 3.5 spaces right of the barline at 2746:
    ONE barline;
  * two barlines broken in some gaps that read right today (full-size p1 s0 x=1407, pocket imslp984073 p2 s0 x=774): STAY;
  * two refused look-alikes, chord stems on many staves (full-size p1 s0 x=1688 and 1891; Breitkopf imslp317803 p1 s0 x=2022): STAY
    REFUSED;
  * round 2: Eulenburg (imslp575952) p17 s1 x=1083, a chord's stems 3.5 spaces beside its barline, worst gap 0.49: never read as a
    second barline, even with the share lowered to 0.45.
Each control is shown to fail with its guard removed (the share raised or lowered past the measured fills, or the switch off).
"""
from __future__ import annotations

import base64
import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

import numpy as np

from tools.omr import measure_extractor as M
from tools.omr.types import Staff

FIX = pathlib.Path(__file__).parent / "fixtures" / "barline_broken_for_a_word_2612.json.gz"


def _cases():
    d = json.loads(gzip.decompress(FIX.read_bytes()))
    out = {}
    for c in d["cases"]:
        bits = np.unpackbits(np.frombuffer(base64.b64decode(c["bits"]), dtype=np.uint8))
        n = c["shape"][0] * c["shape"][1]
        ink = bits[:n].reshape(c["shape"]).astype(bool)
        img = np.where(ink, 0, 255).astype(np.uint8)            # the page raster: ink dark
        staves = [Staff(**s) for s in c["staves"]]
        out[c["name"]] = (c, img, staves)
    return out


CASES = _cases()


def _read(name, *, may_break=False, stems_beside=False):
    """The page-wide pass's column reading of the cut-out, as `extract_measures` calls it. Returns (xs in page px, evidence, counts, census)."""
    c, img, staves = CASES[name]
    xb = [{int(k): v for k, v in d.items()} for d in c["x_by_staff"]]
    obs = [[(x, si) for x, si in o] for o in c["cluster_obs"]]
    counts, census = {}, []
    res = M._system_barline_columns(img, staves, c["clusters"], obs, lambda ci: xb[ci], c["accepted_old"], counts,
                                    may_break=may_break, stems_beside=stems_beside,
                                    accepted_raw=c["accepted_raw"] if stems_beside else None, census=census)
    assert res is not None
    xs, ev = res
    return [x + c["x0"] for x in xs], {x + c["x0"]: e for x, e in ev.items()}, counts, census


def _has(xs, x, tol=12):
    return any(abs(a - x) <= tol for a in xs)


class TestBarlineBrokenForAWord(unittest.TestCase):

    def test_the_missed_barline_is_read(self):
        """Full-size p7 s0 x=3155: eight of nine staves see the line; between the staves it is inked on 75-88% of the rows of every usual gap
        (the gap test asks 90%). Unset: refused (the control fails OFF). ON: a barline, its reason word on it."""
        xs, _ev, _c, _ = _read("missed_broken_for_a_word")
        self.assertFalse(_has(xs, 3155))
        xs, ev, counts, census = _read("missed_broken_for_a_word", may_break=True)
        self.assertTrue(_has(xs, 3155))
        x = next(a for a in xs if abs(a - 3155) <= 12)
        self.assertEqual(ev[x].get("reason"), "system_column_broken_for_a_word")
        self.assertGreaterEqual(counts.get("n_barline_columns_broken_for_a_word", 0), 1)
        self.assertTrue(any(l["what"] == "broken_for_a_word" for l in census))

    def test_the_missed_barline_needs_the_share(self):
        """Guard removed the other way: asked for 80% of the sure barlines' fill in every gap, the break (75% in its worst gap) is not read."""
        with mock.patch.object(M, "BROKEN_RULE_SHARE_OF_SURE", 0.8):
            xs, _ev, _c, _ = _read("missed_broken_for_a_word", may_break=True)
        self.assertFalse(_has(xs, 3155))

    def test_stems_beside_the_barline_are_not_a_second_one(self):
        """Full-size p8 s1: the old rule's tie-break dropped the real barline (2746); the through-ink pass put it back and kept the chord's
        stems (2854) on the old rule's word. Unset: both stand (the control fails OFF). ON: one barline, the real one."""
        xs, _ev, _c, _ = _read("invented_stems_beside")
        self.assertTrue(_has(xs, 2746) and _has(xs, 2854))
        for may_break in (False, True):
            xs, _ev, counts, census = _read("invented_stems_beside", stems_beside=True, may_break=may_break)
            self.assertTrue(_has(xs, 2746))
            self.assertFalse(_has(xs, 2854))
            self.assertEqual(counts.get("n_barline_columns_stems_beside_a_barline"), 1)
            self.assertTrue(any(l["what"] == "stems_beside_a_barline" for l in census))

    def test_stems_beside_needs_the_ink_test(self):
        """Guard removed: with no share asked (every column 'runs through'), the stems are not told from a barline and stay."""
        with mock.patch.object(M, "BROKEN_RULE_SHARE_OF_SURE", 0.0):
            xs, _ev, _c, _ = _read("invented_stems_beside", stems_beside=True)
        self.assertTrue(_has(xs, 2854))

    def test_the_stems_are_not_read_as_a_broken_barline(self):
        """NEVER a barline from stems alone: the chord stems fill 6 of the 7 usual gaps at half the sure fill but one at a quarter; the
        word-break rule asks every gap, so it does not read them."""
        _xs, ev, _c, census = _read("invented_stems_beside", may_break=True)
        x = next(a for a in ev if abs(a - 2854) <= 12)
        self.assertNotEqual(ev[x].get("reason"), "system_column_broken_for_a_word")
        self.assertTrue(any(l["what"] == "broken_near_miss" and abs(l["x"] + CASES["invented_stems_beside"][0]["x0"] - 2854) <= 12
                            for l in census))

    def test_barlines_broken_for_a_word_read_right_today_stay(self):
        """Full-size p1 s0 x=1407 and pocket p2 s0 x=774: kept today on the old rule's word; with both switches they stay, now read as
        broken for a word. Guard: asked for more than their own fill (0.8), the word-break rule no longer reads them."""
        for name, x in (("broken_read_right_full", 1407), ("broken_read_right_pocket", 774)):
            xs0, _ev, _c, _ = _read(name)
            xs, ev, _c, _ = _read(name, may_break=True, stems_beside=True)
            self.assertTrue(_has(xs0, x), name)
            self.assertTrue(_has(xs, x), name)
            self.assertEqual(sorted(xs0), sorted(xs), name)
            k = next(a for a in xs if abs(a - x) <= 12)
            self.assertEqual(ev[k].get("reason"), "system_column_broken_for_a_word", name)
            with mock.patch.object(M, "BROKEN_RULE_SHARE_OF_SURE", 0.8):
                _xs, ev2, _c, _ = _read(name, may_break=True)
            k2 = next(a for a in ev2 if abs(a - x) <= 12)
            self.assertNotEqual(ev2[k2].get("reason"), "system_column_broken_for_a_word", name)

    def test_chord_stems_on_many_staves_stay_refused(self):
        """Full-size p1 s0 x=1688 (9 of 11 staves), 1891 (8 of 11); Breitkopf p1 s0 x=2022 (8 of 14): refused today and with both switches.
        Guard removed (no share asked): they would be read as barlines -- the control can fail."""
        for name in ("chord_stems_refused_full", "chord_stems_refused_breitkopf"):
            c = CASES[name][0]
            for x in [t + c["x0"] for t in c["targets"]]:
                xs0, _e, _c, _ = _read(name)
                xs, _e, _c, _ = _read(name, may_break=True, stems_beside=True)
                self.assertFalse(_has(xs0, x), (name, x))
                self.assertFalse(_has(xs, x), (name, x))
                with mock.patch.object(M, "BROKEN_RULE_SHARE_OF_SURE", 0.0), mock.patch.object(M, "BROKEN_NEVER_BESIDE_A_BARLINE", False):
                    xs1, _e, _c, _ = _read(name, may_break=True)
                self.assertTrue(_has(xs1, x), (name, x))

    def test_stems_beside_a_barline_are_never_read_as_a_broken_barline(self):
        """Round 2, Eulenburg (imslp575952) p17 s1 x=1083: a chord's stems and heads 3.5 spaces left of the real barline (x=1196), worst usual
        gap 0.49 of the sure fill -- 0.01 under the share. With the share lowered to 0.45 and the never removed it is READ as a second
        barline (the control fails); with the never in place it is refused and counted; at the real share it is refused as today."""
        name = "stems_beside_broken_share_eulenburg"
        xs0, _e, _c, _ = _read(name)
        xs, _e, _c, _ = _read(name, may_break=True, stems_beside=True)
        self.assertFalse(_has(xs0, 1083))
        self.assertFalse(_has(xs, 1083))
        self.assertTrue(_has(xs, 1196))
        with mock.patch.object(M, "BROKEN_RULE_SHARE_OF_SURE", 0.45), mock.patch.object(M, "BROKEN_NEVER_BESIDE_A_BARLINE", False):
            xs1, _e, _c, _ = _read(name, may_break=True, stems_beside=True)
        self.assertTrue(_has(xs1, 1083) and _has(xs1, 1196))
        with mock.patch.object(M, "BROKEN_RULE_SHARE_OF_SURE", 0.45):
            xs2, _e, counts, census = _read(name, may_break=True, stems_beside=True)
        self.assertFalse(_has(xs2, 1083))
        self.assertTrue(_has(xs2, 1196))
        self.assertEqual(counts.get("n_barline_columns_broken_beside_a_barline"), 1)
        self.assertTrue(any(l["what"] == "broken_beside_a_barline" for l in census))

    def test_both_switches_set_to_zero_is_the_old_reading(self):
        """Both switches set to 0 (they are default ON since 2026-12-21): the call is the old call -- same columns, same evidence,
        same counters, on every cut-out."""
        staged = mock.Mock(staged_page_wide=True)
        with mock.patch.dict(os.environ, {M.BREAK_FOR_A_WORD_ENV: "0", M.STEMS_BESIDE_ENV: "0"}):
            may_break = M._barline_may_break_for_a_word_enabled(staged)
            stems_beside = M._stems_beside_a_barline_enabled(staged)
        self.assertFalse(may_break)
        self.assertFalse(stems_beside)
        for name in CASES:
            c, img, staves = CASES[name]
            xb = [{int(k): v for k, v in d.items()} for d in c["x_by_staff"]]
            obs = [[(x, si) for x, si in o] for o in c["cluster_obs"]]
            c1, c2 = {}, {}
            a = M._system_barline_columns(img, staves, c["clusters"], obs, lambda ci: xb[ci], c["accepted_old"], c1)
            b = M._system_barline_columns(img, staves, c["clusters"], obs, lambda ci: xb[ci], c["accepted_old"], c2,
                                          may_break=may_break, stems_beside=stems_beside, accepted_raw=None, census=None)
            self.assertEqual(a, b, name)
            self.assertEqual(c1, c2, name)

    def test_switches_are_staged_only_and_on_by_default(self):
        staged, legacy = mock.Mock(staged_page_wide=True), mock.Mock(staged_page_wide=False)
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(M.BREAK_FOR_A_WORD_ENV, None)
            os.environ.pop(M.STEMS_BESIDE_ENV, None)
            self.assertTrue(M._barline_may_break_for_a_word_enabled(staged))
            self.assertTrue(M._stems_beside_a_barline_enabled(staged))
            self.assertFalse(M._barline_may_break_for_a_word_enabled(legacy))
            self.assertFalse(M._stems_beside_a_barline_enabled(legacy))
            self.assertFalse(M._barline_may_break_for_a_word_enabled(None))
        for off in ("0", "false", "no", "off", ""):
            with mock.patch.dict(os.environ, {M.BREAK_FOR_A_WORD_ENV: off, M.STEMS_BESIDE_ENV: off}):
                self.assertFalse(M._barline_may_break_for_a_word_enabled(staged), off)
                self.assertFalse(M._stems_beside_a_barline_enabled(staged), off)
        with mock.patch.dict(os.environ, {M.BREAK_FOR_A_WORD_ENV: "1", M.STEMS_BESIDE_ENV: "1"}):
            self.assertTrue(M._barline_may_break_for_a_word_enabled(staged))
            self.assertTrue(M._stems_beside_a_barline_enabled(staged))
            self.assertFalse(M._barline_may_break_for_a_word_enabled(legacy))
            self.assertFalse(M._stems_beside_a_barline_enabled(legacy))


if __name__ == "__main__":
    unittest.main()
