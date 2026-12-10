"""ROADMAP 2.400 -- a head with white inside its oval and a stem is a half note (STAGED ADJUDICATE, `rhythm`, `OMR_WHITE_INSIDE_THE_HEAD`, default ON).

THE RULE, as a musician says it: a head with white paper inside the oval, standing on a stem, is a half note -- held, written blue with
the quarter beside it, never plain. NEVER a head the box read BLACK (a READ black is never overturned, Sean 2026-10-28); never a head
fused to a beam, a ledger line or a neighbouring head (the paper between two fused heads is not the inside of an oval); never a head with
no stem; never white a staff line alone makes.

Every case is a head Sean has judged, with the 20261202-night record's own readings (`fixtures/white_inside_head_2_400.json`): Litolff
p5 `glyph/5/0/3/15/5` (night-1202 tile 22, "a half note", written a quarter in both voices); the 2.355 material's `check-hollow` answers
(Litolff p4 `glyph/4/1/5/4/3` "half", its black eighths and the fused pair "one and a half eighth heads"); Brahms heads Sean judged black
whose own ink reads hollow (fused pairs, a dot's neighbour). The record's cell is replayed as a head-sized box on its own stem, as
`test_hollow_head_wins_2_341` does. Each positive has a control that fails with the flag off.
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged.adjudicators import rhythm
from tools.omr.staged.record import READERS, Log, Outcome, Q
from tools.omr.tests.stroke_map_fixture import file_note_ink
from tools.omr.tests.test_staged_head_fill_first_2_148 import _head

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "white_inside_head_2_400.json").read_text())["cases"]
FLAG = rhythm.WHITE_INSIDE_THE_HEAD_ENV


def _group(*names):
    return {k: c for k, c in FIX.items() if c["group"] in names}


def _replay(c, on, beam=False, share=None, stem=True):
    """A head-sized black head on its own stem carrying the record's two reads, through ADJUDICATE."""
    log = Log()
    br, oi = c["box_read"], c["own_ink"]
    g = _head(log, share=br["rows_share"] if share is None else share, stem=stem)
    if stem:
        file_note_ink(log, (100, 90, 20, 16), sp=16, side="up", beams=1 if beam else 0)     # the stem the one beam count reads (2.319)
    log.observe(g, Q.HEAD_INK, oi["value"], reader=READERS.CV_HEAD_INK, frame="cell:0", margin=oi["margin"], slit=oi["slit"],
                extent_sp=oi["extent_sp"], foreign_share=oi["foreign_share"] or 0.0)
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
        adjudicate.run(log)
    return log.verdict(Q.DURATION, g)


def _values(v):
    if v.outcome is Outcome.DECIDED:
        return {v.value["written"]}
    return {c.value["written"] for c in v.candidates}


def _guess(v):
    return (v.detail or {}).get(rhythm.HEAD_INK_GUESS_KEY)


class _Ev:
    """The two guards' inputs, empty: no dynamic letter on the head, no slash verdict; one `Q.HEAD_INK` row's detail."""

    def __init__(self, foreign=0.0):
        self.foreign = foreign

    def rows(self, q=None, *_a, **_k):
        if q == Q.HEAD_INK:
            return [mock.Mock(detail={"foreign_share": self.foreign})]
        return []


def _reads(c):
    br, oi = c["box_read"], c["own_ink"]
    sh = br["rows_share"]
    hf = {"fill": "hollow" if sh >= 0.18 else "black" if sh <= 0.06 else None, "rows_share": sh, "row": "obs:1"}
    hi = {"value": oi["value"], "why": None, "row": "obs:2", "slit": oi["slit"], "extent_sp": oi["extent_sp"],
          "not_one_head": None, "margin": oi["margin"]}
    return hf, hi


class TheWhiteInsideTheOval(unittest.TestCase):

    def test_the_controls_are_enough(self):
        self.assertIn("lit:5/0/3/15/5", _group("tile_22"))
        self.assertGreaterEqual(len(_group("half_in_the_band")), 3)
        self.assertGreaterEqual(len(_group("black_own_ink_hollow")), 8)
        self.assertGreaterEqual(len(_group("half_box_read_black")), 2)

    def test_RED_flag_off_Seans_tile_22_is_written_a_plain_quarter(self):
        """The fault: the box fill 0.1733 sits under the 0.18 cut, the head's own ink reads hollow, the black class wins."""
        c = FIX["lit:5/0/3/15/5"]
        self.assertAlmostEqual(c["box_read"]["rows_share"], 0.1733, places=4)
        v = _replay(c, on=False)
        self.assertEqual((v.outcome, _values(v)), (Outcome.DECIDED, {1.0}))
        self.assertIsNone(_guess(v))

    def test_on_Seans_tile_22_is_a_half_held_blue_with_the_quarter_beside_it(self):
        v = _replay(FIX["lit:5/0/3/15/5"], on=True)
        self.assertEqual((v.outcome, v.reason, v.value["written"]), (Outcome.DECIDED, "head_reads_disagree", 2.0))
        g = _guess(v)
        self.assertTrue(g["marks_blue"])
        self.assertEqual(g["rule"], rhythm.WHITE_INSIDE_THE_HEAD_RULE)
        self.assertEqual(sorted(x["written"] for x in g["candidates"]), [1.0, 2.0])

    def test_RED_and_GREEN_every_judged_half_in_the_band(self):
        for k, c in _group("tile_22", "half_in_the_band").items():
            off, on = _replay(c, on=False), _replay(c, on=True)
            self.assertEqual((off.outcome, _values(off)), (Outcome.DECIDED, {1.0}), k)           # fails before
            self.assertEqual((on.outcome, on.value["written"]), (Outcome.DECIDED, 2.0), k)        # passes after
            self.assertTrue(_guess(on)["marks_blue"], k)

    def test_NEVER_a_head_the_box_read_black_is_overturned(self):
        """Sean's halves whose box read BLACK stay as they are (a READ black is never overturned): a stated limit, not a fix."""
        for k, c in _group("half_box_read_black", "black_own_ink_hollow").items():
            off, on = _replay(c, on=False), _replay(c, on=True)
            self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value), k)

    def test_NEVER_a_black_head_Sean_judged_becomes_a_half_with_a_beam_on_its_stem(self):
        """Beamed eighths and the fused pair (2.355's false openings): the beam on the stem says black (2.43)."""
        for k, c in _group("black_own_ink_hollow").items():
            off, on = _replay(c, on=False, beam=True), _replay(c, on=True, beam=True)
            self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value), k)

    def test_NEVER_a_head_with_no_stem_is_made_a_half(self):
        """No stem: a whole note's question, not this rule's."""
        c = FIX["lit:5/0/3/15/5"]
        off, on = _replay(c, on=False, stem=False), _replay(c, on=True, stem=False)
        self.assertEqual((on.outcome, on.reason, on.value), (off.outcome, off.reason, off.value))

    def test_NEVER_white_that_is_a_sliver_or_a_narrow_oval_the_gap_between_fused_heads(self):
        """Counterfactual, named: Brahms' three black heads (fused pairs, a dot's neighbour) with their box read put INTO the band.
        Their own ink's slit (0.19-0.26) and width (1.28-1.32 sp) are below a half's (0.36 and 1.46 sp up): the rule stays silent."""
        for k, c in _group("black_own_ink_hollow").items():
            if not k.startswith("bra:"):
                continue
            v_on, v_off = _replay(c, on=True, share=0.1), _replay(c, on=False, share=0.1)
            self.assertEqual((v_on.outcome, v_on.reason, v_on.value), (v_off.outcome, v_off.reason, v_off.value), k)
            hf, hi = _reads(dict(c, box_read={"rows_share": 0.1}))
            self.assertIsNone(rhythm._white_inside_the_head(_Ev(), hi, hf, False, None, True), k)

    def test_the_function_gates_each_one_a_reason(self):
        c = FIX["lit:5/0/3/15/5"]
        hf, hi = _reads(c)
        f = lambda hi=hi, hf=hf, ev=None, refused=False, stem=True: rhythm._white_inside_the_head(ev or _Ev(), hi, hf, refused, None, stem)
        self.assertEqual(f()["rule"], rhythm.WHITE_INSIDE_THE_HEAD_RULE)
        self.assertIsNone(f(stem=False))                                                  # a whole note's question
        self.assertIsNone(f(refused=True))
        self.assertIsNone(f(hf=dict(hf, fill="black")))                                   # a READ black is never overturned
        self.assertIsNone(f(hf=dict(hf, fill="hollow")))                                  # already decided as a half elsewhere
        self.assertIsNone(f(hf=dict(hf, not_head_sized=True)))                            # another rule's branch
        self.assertIsNone(f(hi=dict(hi, value="filled")))
        self.assertIsNone(f(hi=dict(hi, slit=0.25)))                                      # a sliver
        self.assertIsNone(f(hi=dict(hi, extent_sp=[1.3, 1.4])))                           # narrower than a half's oval
        self.assertIsNone(f(ev=_Ev(foreign=0.3)))                                         # ink of another mark touches the head

    def test_the_flag_is_on_by_default(self):
        """Landed ON 2026-12-08 (Sean: "On"): unset = ON; 0/false/no/off/empty disables."""
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertTrue(rhythm.white_inside_the_head_enabled())
        for v in ("0", "", "false", "no", "off"):
            with mock.patch.dict(os.environ, {FLAG: v}):
                self.assertFalse(rhythm.white_inside_the_head_enabled())


class TheHalfIsKeptInBothVoicesOfAUnison(unittest.TestCase):
    """2.400 r2: tile 22 is a head with a stem each way. The duration verdict held it a half; `unison_two` built each voice's value from the
    head class (black -> quarter) and `export_unison.split` wrote two quarters under a blue label naming the half."""

    def _run(self, on, share=None):
        from tools.omr.staged import export_unison
        from tools.omr.tests.test_staged_unison_both_stems_2_141h import _unison
        c = FIX["lit:5/0/3/15/5"]
        oi = c["own_ink"]
        log = Log()
        g = _unison(log, down_beams=0, up_beams=0)
        log.observe(g, Q.NOTEHEAD_INK, 1.0, reader=READERS.CV_NOTEHEAD_INK, frame="cell:0",
                    ink_raw={"best": 1.0, "best_window": "center", "windows": {"center": 1.0, "ring": 0.8}},
                    interior_white={"rows_share": c["box_read"]["rows_share"] if share is None else share, "hole_share": 0.0,
                                    "rows_read": 20, "box": [143, 523, 139, 124]})
        log.observe(g, Q.HEAD_INK, oi["value"], reader=READERS.CV_HEAD_INK, frame="cell:0", margin=oi["margin"], slit=oi["slit"],
                    extent_sp=oi["extent_sp"], foreign_share=0.0)
        with mock.patch.dict(os.environ, {FLAG: "1" if on else "0", "OMR_TWO_STEMS_ONE_VALUE": "0"}):
            os.environ.pop("OMR_STEM_FINDER", None)
            adjudicate.run(log)
        det = {"duration_beats": 1.0, "duration_type": "quarter", "dots": 0, "beam_levels": 0}
        from tools.omr.staged.export import Record
        export_unison.split(Record({"record": log.to_json()}), g.to_key(), det)
        return log, g, det

    def test_RED_flag_off_both_voices_are_quarters(self):
        _log, _g, det = self._run(False)
        self.assertEqual((det["duration_type"], det["_unison_twin"]["duration_type"]), ("quarter", "quarter"))

    def test_GREEN_on_the_held_half_is_a_half_in_both_voices_and_the_label_is_the_half(self):
        log, g, det = self._run(True)
        d = log.verdict(Q.DURATION, g)
        self.assertEqual(d.value["written"], 2.0)
        self.assertEqual((det["duration_type"], det["_unison_twin"]["duration_type"]), ("half", "half"))
        self.assertEqual(_guess(d)["chosen"]["written"], 2.0)

    def test_NEVER_a_unison_the_box_read_black_becomes_a_half(self):
        _log, _g, det = self._run(True, share=0.0)
        self.assertEqual((det["duration_type"], det["_unison_twin"]["duration_type"]), ("quarter", "quarter"))


if __name__ == "__main__":
    unittest.main()
