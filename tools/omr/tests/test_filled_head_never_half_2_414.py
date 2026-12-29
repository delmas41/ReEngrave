"""ROADMAP 2.414 -- a head filled with ink is never written a half note (STAGED ADJUDICATE, `OMR_FILLED_HEAD_NEVER_A_HALF`, default ON since 2026-12-10).

THE RULE, as a musician says it: a head filled with ink is a quarter or shorter. Two places a black head was written a half (census 2.403,
Litolff red bars 31 and 33; the 20261208-night record, our look, not Sean's):

(a) PAPER BESIDE A HEAD IS NOT ITS WHITE (`rhythm._paper_beside_the_head`). 2.70's bare-stem half reads the late centre window of the
detector box; a box wider than any head puts the window on paper. NEVER a head whose own ink reads hollow; never a box a head fills.
Real marks (fixture `head_fill_own_ink_2_351.json.gz`, GATHER rows of the 20261123-night cells, re-adjudicated): Litolff 2/0/10/2/13 (Sean
2026-11-25, "was a quarter") and 4/1/4/5/7 fail OFF (written a half) and pass ON. The other side: real halves (own ink hollow, or a
narrow box) stay halves, and Sean's judged halves, whose boxes reach 1.94 sp, are not touched (the cut is 2.2 sp).

(b) A GUESS NEVER OUTVOTES A FILLED HEAD ON ITS STEM (`stem_value`). Litolff 1/0/9/6 (night 20261208, print bar 7 staff 9 of page 1): the head
6/0 reads an eighth (a beam read), a 0.7-sp-tall blob 6/6 on the same stem is a blue own-ink guess `head_ink_hollow_over_black`, and the stem
took the guess: 6/0 written a half. Fixture `filled_head_2_414.json.gz` (the cell's GATHER rows from the 20261208 record).
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged.adjudicators import rhythm
from tools.omr.staged.record import Outcome, Q, Subject
from tools.omr.staged.review import rerun as RR

_FX = pathlib.Path(__file__).parent / "fixtures"
F351 = json.loads(gzip.decompress((_FX / "head_fill_own_ink_2_351.json.gz").read_bytes()))
F414 = json.loads(gzip.decompress((_FX / "filled_head_2_414.json.gz").read_bytes()))
FLAG = rhythm.FILLED_HEAD_NEVER_A_HALF_ENV


def _verdict(fix, key, on):
    sub = Subject.from_key(key.split("|")[1])
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
        log = _gather(fix[key]) if fix is F414 else RR.rebuild_gather(fix[key])[0]      # (a) reads no stem join; (b) does
        adjudicate.run(log)
    return log.verdict(Q.DURATION, sub)


def _written(v):
    return (v.outcome, v.reason, v.value.get("written") if isinstance(v.value, dict) else None)


def _w(fix, key, on):
    return _written(_verdict(fix, key, on))[2]


def _gather(rec):
    """The cell's GATHER rows. ROADMAP 2.687 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`): with move 2 on, a head's stem is the stem whose INK touches
    it (`Q.NOTE_STEM_AT`, filed by GATHER's `note_stems`, move 1). These cells were gathered before move 1 from the pocket Litolff, which is not
    read again (Sean 12-26), so the scene DECLARES the ink join's rows: each head's stem as the box join reads it on these same cells (the same
    stem, the way its stem direction gives), never a stem of its own. Same expectation; only where the join is read from changes."""
    from tools.omr.staged import note_stems as NST
    from tools.omr.staged import record as R
    from tools.omr.staged.record import Kind, READERS
    log, _ = RR.rebuild_gather(rec)
    if not NST.join_enabled():
        return log
    with mock.patch.dict(os.environ, {NST.ENV_JOIN: "0"}):
        off, _ = RR.rebuild_gather(rec)
        adjudicate.run(off)
    for g in off.subjects(Kind.GLYPH):
        hs = off.verdict(Q.HEAD_STEM, g)
        if hs is None:
            continue
        sd = off.verdict(Q.STEM_DIRECTION, g)
        way = sd.value if sd is not None and sd.outcome == Outcome.DECIDED else None
        ids = [hs.value] if hs.outcome == Outcome.DECIDED else [c.value for c in (hs.candidates or ())] if hs.outcome == Outcome.NARROWED else []
        ids = [i for i in ids if isinstance(i, str)]
        if not ids:
            log.abstain(g, Q.NOTE_STEM_AT, reader=READERS.NOTE_STEM_INK, frame="page", reason=R.ABSTAIN.NO_STEM_INK_AT_THE_HEAD, role="head")
            continue
        joins = [dict(stem=int(i.split(":")[-1]), side="left" if way == "down" else "right", by="touch", cell_stem=i, cell_stem_rows=[i],
                      past_up=0.0 if way == "down" else 60.0, past_down=60.0 if way == "down" else 0.0, reach=1.0) for i in ids]
        log.observe(g, Q.NOTE_STEM_AT, [j["stem"] for j in joins], reader=READERS.NOTE_STEM_INK, frame="page", role="head", joins=joins)
    return log


def _stem(fix, key, on):
    """The stem's written value (`Q.STEM_VALUE`; `share_stem_value` then writes it over the head's own duration)."""
    sub = Subject.from_key(key.split("|")[1])
    with mock.patch.dict(os.environ, {FLAG: "1" if on else "0"}):
        log = _gather(fix[key])
        adjudicate.run(log)
    v = log.verdict(Q.STEM_VALUE, sub)
    return v.value.get("written") if v is not None and isinstance(v.value, dict) else None


#: black heads in a box wider than any head, own ink not hollow: written a half on main
WIDE_BOX_BLACK = ["litolff|glyph/2/0/10/2/13", "litolff|glyph/4/1/4/5/7"]
#: NOT reached, said plainly: two black heads in a 1.97 sp box (31 px); 0.03 sp above Sean's widest judged half box, too near to cut there
NOT_REACHED = "litolff|glyph/2/0/1/4/7"
#: real halves the rule must leave alone (own ink hollow in a wide-ish box; a narrow box with own ink filled), and Sean's judged halves
KEPT = ["litolff|glyph/7/0/8/10/5", "litolff|glyph/4/1/9/14/10", "litolff|glyph/10/1/10/1/3", "litolff|glyph/4/0/3/6/2",
        "litolff|glyph/6/1/5/11/1"]


class PaperBesideTheHead(unittest.TestCase):

    def test_flag_default_on_deny_list(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(FLAG, None)
            self.assertTrue(rhythm.filled_head_never_a_half_enabled())
        for w in ("0", "false", "no", "off", ""):
            with mock.patch.dict(os.environ, {FLAG: w}):
                self.assertFalse(rhythm.filled_head_never_a_half_enabled())

    def test_control_fails_off(self):
        for k in WIDE_BOX_BLACK:
            with self.subTest(k):
                self.assertEqual(_written(_verdict(F351, k, False)), (Outcome.DECIDED, "hollow_head_bare_stem", 2.0))

    def test_black_head_in_a_wide_box_is_not_a_half_on(self):
        for k in WIDE_BOX_BLACK:
            with self.subTest(k):
                o, r, w = _written(_verdict(F351, k, True))
                self.assertNotEqual(r, "hollow_head_bare_stem")
                self.assertNotEqual(w, 2.0)

    def test_a_box_under_the_cut_is_not_reached(self):
        self.assertEqual(_w(F351, NOT_REACHED, True), _w(F351, NOT_REACHED, False))

    def test_real_and_judged_halves_unchanged(self):
        for k in KEPT:
            with self.subTest(k):
                self.assertEqual(_written(_verdict(F351, k, True)), _written(_verdict(F351, k, False)))

    def test_the_cut_is_above_every_judged_half_box(self):
        # Sean's judged halves' boxes reach 1.94 sp (2.220 tiles; 9/0/4/2/8 is 1.91): the 2.351 cut at 1.9 lost 9/0/4/2/8
        self.assertGreater(rhythm.WIDE_BOX_PAPER_MIN_SPACES, 1.94)


class AGuessNeverOutvotesAFilledHead(unittest.TestCase):
    KEY = "litolff|glyph/1/0/9/6/0"          # print: page 1, bar 7, three black heads on a beam; written a half

    def test_control_fails_off(self):
        # the bug lived on the box join; ROADMAP 2.687 move 2 (the ink join, its rows declared in `_gather`) never reaches it -- there the stem's own
        # beam already refuses the half with this flag off (`hollow_head_on_a_beamed_stem`): never a half, but no control. So the control is
        # asked on the box join, and the ink join is held to "never a half" with the flag off too.
        from tools.omr.staged import note_stems as NST
        with mock.patch.dict(os.environ, {NST.ENV_JOIN: "0"}):
            self.assertEqual(_stem(F414, self.KEY, False), 2.0)
        with mock.patch.dict(os.environ, {NST.ENV_JOIN: "1"}):
            self.assertNotEqual(_stem(F414, self.KEY, False), 2.0)

    def test_the_filled_head_keeps_its_own_value_on(self):
        self.assertEqual(_stem(F414, self.KEY, True), 0.5)

    def test_a_filled_class_with_no_ink_of_its_own_is_no_witness(self):
        # Litolff p2 bar 46, top staff (REAL pixels; Sean 2026-12-10 "Half notes"): a second of two black-class heads on one stem. 12/8's own ink
        # reads hollow (a blue guess over the class); 12/10's own ink could not tell (`not_one_head`, the two heads touch) and no flag or beam
        # is read, so 12/10 is only a detector class. Round 1 let that class outvote the hollow reading: two quarters. Fails OFF/round 1 (the
        # flag-ON arm wrote 1.0), passes now: the stem stays a half, ON as OFF.
        k = "litolff|glyph/2/1/0/12/8"
        self.assertEqual(_stem(F414, k, False), 2.0)
        self.assertEqual(_stem(F414, k, True), 2.0)

    def test_the_other_stem_of_the_night_record_answers_by_a_filled_head(self):
        self.assertIsNotNone(_verdict(F414, "litolff|glyph/14/1/0/8/6", True))


if __name__ == "__main__":
    unittest.main()
