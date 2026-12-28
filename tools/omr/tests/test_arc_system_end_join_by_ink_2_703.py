"""ROADMAP 2.703 (STAGED EXPORT, `OMR_ARC_SYSTEM_END_JOIN_BY_INK`, built OFF): a tie or slur broken across a system end is joined by its INK -- the
chord is the heads on one stem's ink, "the last note of its system" and "the first of the next" are read from the heads' own ink strokes along the line,
one place is the line or space each pitch was written at. The scenes are the Probe DT / Trace DP cases (benchmarks/loss-ledger-2601-2026-12/FINDINGS.md):
Litolff full-size p1 bar 48 Flutes F6 -> F6 (box places -9/-8, a slur written: Sean's truth is a tie); p5 bar 157 Violin D5 with D6 of its own chord 4.7 px
to its left by box centre (a slur written: a tie); and the nevers. Each scene fails on the box path (switch unset) where it says so."""
import collections
import os
import unittest

from tools.omr.staged import export as E
from tools.omr.staged import page_arc_bind as PB

ENV = "OMR_ARC_SYSTEM_END_JOIN_BY_INK"


def _det(key, x, pitch, w=40):
    return {"glyph": key, "category": "notehead", "bbox_page": [x, 1000, w, 30], "pitch": pitch}


class _Switch:
    def __init__(self, on):
        self.on = on

    def __enter__(self):
        self.was = os.environ.pop(ENV, None)
        if self.on:
            os.environ[ENV] = "1"

    def __exit__(self, *a):
        os.environ.pop(ENV, None)
        if self.was is not None:
            os.environ[ENV] = self.was


def _ink(entries):
    """{glyph key: (note id, (x0, x1) | None)} -> the ink map `_system_end_note_ink` builds."""
    return {k: {"note": (1, nid), "x": x} for k, (nid, x) in entries.items()}


def _pair_scene(dets_a, dets_b, a_key, b_key, ink, positions=None):
    """two runs of one part (bar 0 ends system 0, bar 1 opens system 1 of page 1), one right-edge piece on `a_key`, one left-edge piece on `b_key`."""
    measures = [{"detections": dets_a, "bbox_page_px": [3000, 900, 4500, 1100]},
                {"detections": dets_b, "bbox_page_px": [400, 2900, 1200, 3100]}]
    edges = [{"curve": "page_arc/obs:1", "side": "right", "head": a_key, "x_end": 4490.0, "sp": 30.0},
             {"curve": "page_arc/obs:2", "side": "left", "head": b_key, "x_end": 410.0, "sp": 30.0}]
    pos = positions or {d["glyph"]: 0 for d in dets_a + dets_b}
    counters = collections.Counter()
    E._SYSTEM_END_INK["rec"], E._SYSTEM_END_INK["ink"] = "test", _ink(ink)
    try:
        slurs, ties = E._across_system_spans(None, [], measures, [1], {}, edges, pos, set(), counters)
    finally:
        E._SYSTEM_END_INK["rec"], E._SYSTEM_END_INK["ink"] = None, None
    return slurs, ties, counters


# the dispatch in `_across_system_spans` builds the ink map from the record; these scenes hand it in, so the record is None (the map then stays empty)
_orig_note_ink = E._system_end_note_ink


def setUpModule():
    E._system_end_note_ink = lambda rec: E._SYSTEM_END_INK["ink"] or {}


def tearDownModule():
    E._system_end_note_ink = _orig_note_ink


setup_module, teardown_module = setUpModule, tearDownModule


class TheRuleInPlaces(unittest.TestCase):
    def test_line_or_space_is_letter_and_octave(self):
        self.assertEqual(PB.line_or_space_of("C4"), 28)
        self.assertEqual(PB.line_or_space_of("Eb4"), PB.line_or_space_of("E4"))
        self.assertEqual(PB.line_or_space_of("F6") - PB.line_or_space_of("D6"), 2)
        self.assertIsNone(PB.line_or_space_of(None))
        self.assertIsNone(PB.line_or_space_of("x"))

    def test_same_line_or_space_one_pitch_is_a_tie(self):
        a = {"key": "glyph/1/0/0/9/1", "pitch": "F6"}
        self.assertEqual(PB.edge_to_first_note_by_ink(a, [a], [{"key": "b", "pitch": "F6"}]), {"to": "b", "kind": "tie"})

    def test_a_chord_member_by_its_line_or_space(self):
        a = {"key": "a1", "pitch": "D6"}
        chord_a = [a, {"key": "a2", "pitch": "F6"}]
        nxt = [{"key": "b1", "pitch": "F6"}, {"key": "b2", "pitch": "D6"}]
        self.assertEqual(PB.edge_to_first_note_by_ink(a, chord_a, nxt), {"to": "b2", "kind": "tie"})

    def test_reprinted_accidental_is_one_pitch_a_natural_never(self):
        a = {"key": "a", "pitch": "E4"}
        self.assertEqual(PB.edge_to_first_note_by_ink(a, [a], [{"key": "b", "pitch": "Eb4"}])["kind"], "tie")
        self.assertEqual(PB.edge_to_first_note_by_ink(a, [a], [{"key": "b", "pitch": "En4"}])["kind"], "unread")

    def test_never_two_heads_on_its_line_or_space(self):
        a = {"key": "a", "pitch": "G4"}
        got = PB.edge_to_first_note_by_ink(a, [a], [{"key": "b1", "pitch": "G4"}, {"key": "b2", "pitch": "G4"}])
        self.assertEqual(got, {"refused": "two_heads_on_its_line_or_space"})

    def test_never_a_place_no_reader_read(self):
        a = {"key": "a", "pitch": "G4"}
        self.assertEqual(PB.edge_to_first_note_by_ink(a, [a], [{"key": "b", "pitch": None}]), {"refused": "place_unread"})
        self.assertEqual(PB.edge_to_first_note_by_ink(a, [a], []), {"refused": "no_first_note"})

    def test_never_a_chord_member_the_places_do_not_name(self):
        a = {"key": "a", "pitch": "G4"}
        got = PB.edge_to_first_note_by_ink(a, [a, {"key": "a2", "pitch": "B4"}], [{"key": "b1", "pitch": "C5"}, {"key": "b2", "pitch": "E5"},
                                                                                {"key": "b3", "pitch": "A4"}])
        self.assertEqual(got, {"refused": "chord_member_by_place_unclear"})

    def test_the_switch_is_an_allow_list_built_off(self):
        with _Switch(False):
            self.assertFalse(PB.system_end_join_by_ink_enabled())
        for v, on in (("1", True), ("on", True), ("0", False), ("", False), ("no", False)):
            os.environ[ENV] = v
            try:
                self.assertIs(PB.system_end_join_by_ink_enabled(), on, v)
            finally:
                os.environ.pop(ENV, None)


class FlutesF6(unittest.TestCase):
    """Litolff p1 bar 48 -> p2: Flutes F6 over D6 on one stem, tied to F6 over D6. GATHER's box places for the two F6 heads were -9 and -8 (the box
    path writes a slur), their pitches F6 and F6 (the ink place). Sean's truth: a tie."""
    A_F, A_D = "glyph/1/1/0/12/3", "glyph/1/1/0/12/4"
    B_F, B_D = "glyph/2/0/0/0/1", "glyph/2/0/0/0/2"

    def scene(self, on, ink=None):
        da = [_det(self.A_F, 4400, "F6"), _det(self.A_D, 4401, "D6"), _det("glyph/1/1/0/11/0", 4000, "C6")]
        db = [_det(self.B_F, 500, "F6"), _det(self.B_D, 501, "D6"), _det("glyph/2/0/0/0/7", 800, "E6")]
        ink = ink or {self.A_F: (7, (4398, 4442)), self.A_D: (7, (4399, 4443)), "glyph/1/1/0/11/0": (6, (3998, 4040)),
                      self.B_F: (2, (498, 541)), self.B_D: (2, (499, 542)), "glyph/2/0/0/0/7": (3, (798, 840))}
        pos = {self.A_F: -9, self.A_D: -6, "glyph/1/1/0/11/0": -7, self.B_F: -8, self.B_D: -6, "glyph/2/0/0/0/7": -7}
        with _Switch(on):
            return _pair_scene(da, db, self.A_F, self.B_F, ink, pos)

    def test_box_path_writes_a_slur(self):
        slurs, ties, _c = self.scene(False)
        self.assertEqual((len(slurs), len(ties)), (1, 0))

    def test_ink_path_writes_the_tie(self):
        slurs, ties, c = self.scene(True)
        self.assertEqual((len(slurs), len(ties)), (0, 1))
        self.assertEqual((ties[0][2]["glyph"], ties[0][3]["glyph"]), (self.A_F, self.B_F))
        self.assertEqual(c["tie_spans_across_systems_by_ink"], 1)

    def test_never_a_tie_when_a_note_follows_in_its_system(self):
        ink = {self.A_F: (7, (4398, 4442)), self.A_D: (7, (4399, 4443)), "glyph/1/1/0/11/0": (6, (4460, 4490)),
               self.B_F: (2, (498, 541)), self.B_D: (2, (499, 542)), "glyph/2/0/0/0/7": (3, (798, 840))}
        slurs, ties, _c = self.scene(True, ink)
        self.assertEqual(ties, [])

    def test_never_on_a_head_with_no_ink_of_its_own(self):
        ink = {self.A_F: (7, None), self.A_D: (7, (4399, 4443)), "glyph/1/1/0/11/0": (6, (3998, 4040)),
               self.B_F: (2, (498, 541)), self.B_D: (2, (499, 542)), "glyph/2/0/0/0/7": (3, (798, 840))}
        slurs, ties, c = self.scene(True, ink)
        self.assertEqual(slurs + ties, [])
        self.assertEqual(c["arc_across_systems_ink_unread"], 1)


class ViolinD5WithD6OnItsStem(unittest.TestCase):
    """Litolff p5 bar 157: Violin D5 with D6 of its OWN chord a hair to its left by box centre (the box path finds a note 'before' the second and writes a
    slur). On one stem the two are one note: the tie stands."""
    A, B5, B6 = "glyph/5/0/5/14/2", "glyph/5/1/5/0/2", "glyph/5/1/5/0/1"

    def scene(self, on, same_note=True):
        da = [_det(self.A, 4400, "D5")]
        db = [_det(self.B5, 500, "D5"), _det(self.B6, 495.3, "D6")]
        ink = {self.A: (11, (4398, 4442)), self.B5: (2, (498, 541)), self.B6: (2 if same_note else 3, (493, 536))}
        with _Switch(on):
            return _pair_scene(da, db, self.A, self.B5, ink)

    def test_box_path_writes_a_slur(self):
        slurs, ties, _c = self.scene(False)
        self.assertEqual((len(slurs), len(ties)), (1, 0))

    def test_ink_path_writes_the_tie(self):
        slurs, ties, _c = self.scene(True)
        self.assertEqual((len(slurs), len(ties)), (0, 1))

    def test_never_a_tie_past_another_note_whose_ink_stands_before(self):
        # the same boxes, but D6 is its OWN note whose ink ends before D5's begins -- something stands between: no tie
        da = [_det(self.A, 4400, "D5")]
        db = [_det(self.B5, 500, "D5"), _det(self.B6, 440, "D6")]
        ink = {self.A: (11, (4398, 4442)), self.B5: (2, (498, 541)), self.B6: (3, (438, 480))}
        with _Switch(True):
            slurs, ties, _c = _pair_scene(da, db, self.A, self.B5, ink)
        self.assertEqual(ties, [])


class OffIsUnchanged(unittest.TestCase):
    def test_unset_never_reads_the_ink_map(self):
        called = []
        was = E._system_end_note_ink
        E._system_end_note_ink = lambda rec: called.append(rec) or {}
        try:
            with _Switch(False):
                FlutesF6().scene(False)
        finally:
            E._system_end_note_ink = was
        self.assertEqual(called, [])


if __name__ == "__main__":
    unittest.main()
