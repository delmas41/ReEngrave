"""ROADMAP 2.373 r3 -- A HEAD THAT TOUCHES ANOTHER MARK IS STILL A HEAD; A CLAIM THE REGISTER RULED ON IS NOT ASKED AGAIN (flag `OMR_INK_OWNER_ASKED`).

Sean 2026-12-01, `out/print/claimed-ink/answers_gate_removes_r2_9.json`: tiles 1, 2, 3, 4, 6, 7 "a half note" -- six REAL half notes the gate removed; tiles 5
"most of a tremolo slash", 8 "a stem", 9 "part of a natural sign on top of a bar line" -- right removals. Sean 2026-11-30, `answers_gate_removes.json`: 21
accidental / slash pieces, right removals. Every row below is copied from the 2026-12-01 measure's ON gathers (both flags on, lane-2.373 r2 tree) into
`fixtures/ink_owner_judged_2_373_r3.json` (`benchmarks/claim-audit-2373/r3/make_fixture.py`).

CAUSE (r3): five half notes were held by a WORD's area through `area_claims_by_ink` -- an OCR box over the music ("Fag." on Litolff p4, "sempre A" on p8) --
after the register had already ruled on that claim for that box (2.221: a word over a stemmed head NARROWS); the sixth (tile 4) by a tremolo claim on a
tie leaving the head, which holds the head's rim pieces (0.73 of its own ink). The rule: a head the page head reader read (`own_head_read`) is still a head
where it touches another mark; a claim the register ruled on is its answer.
"""
from __future__ import annotations

import json
import os
import pathlib
import unittest
from types import SimpleNamespace
from unittest import mock

from tools.omr.staged import ink_owner as IO
from tools.omr.staged.record import Subject

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "ink_owner_judged_2_373_r3.json").read_text())["marks"]
REAL = ["glyph/4/0/3/1/3", "glyph/4/0/3/0/7", "glyph/8/0/5/14/1", "glyph/4/0/4/8/5", "glyph/4/0/3/1/2", "glyph/8/0/5/12/1"]
#: the heads the ON arm removed that Sean called not a note (the rests -- two stems boxed as rests -- are the rest decider's, untouched here)
NOT_NOTES = [k for k, m in FIX.items() if k not in REAL and (m["on_reason"] or "").startswith("claimed_by:")]


def _ask(key, register_ruled=()):
    m = FIX[key]
    claims = [SimpleNamespace(id=c["id"], detail=c["detail"], value=c["value"]) for c in m["claims"]]
    ink = {key: m["page_ink"]}
    box = SimpleNamespace(subject=Subject.from_key(key))
    # ROADMAP 2.383 landed ON 2026-12-07: with its switches the gate also reads the evidence (`dynamic_ink_claims`), which this stand-in (ev=None) has not got.
    # These rows are pinned to the 2.373 r3 gate they were judged under; the six half notes under the 2.383 gate are held by the judged score on
    # Litolff p4 and p8 in the round 7 read (right->wrong 0).
    with mock.patch.dict(os.environ, {IO.ENV_ASKED: "1", IO.ENV_MORE: "0", IO.ENV_NAMED: "0"}):
        return IO.ask(None, box, "head", claims,
                      strokes_of=lambda s: [SimpleNamespace(id="gs:" + s.to_key(), detail={"page_ink": ink[s.to_key()]})] if s.to_key() in ink else [],
                      refused_as_head=lambda s: None, register_ruled=register_ruled)


def _raw_share(key):
    """what the r2 gate measured: every claim on the box's ink obeyed, the register's areas asked again by ink (no head reading, no register answer)"""
    m = FIX[key]
    pi = m["page_ink"]
    rows = [c for c in m["claims"] if c["detail"].get("owner") != "head"]
    return IO.box_on_claimed_ink(pi, IO.claims_by_page_stroke(rows + IO.area_claims_by_ink(pi, rows), own=IO.OWN_KINDS["head"]))


class TestTheSixHalfNotes(unittest.TestCase):
    def test_fixture_holds_sean_s_marks(self):
        self.assertEqual(sorted(REAL), sorted(k for k, m in FIX.items() if m["sean"] == "a half note"))
        self.assertGreaterEqual(len(NOT_NOTES), 11)

    def test_control_r2_removed_them(self):
        """the control that fails: what the r2 gate measured removes the five word heads (share 1.0); tile 4 went through the ledger (tremolo 0.73)"""
        for k in REAL:
            if k == "glyph/4/0/4/8/5":
                continue
            got = _raw_share(k)
            self.assertTrue(got and got["refuse"], k)
            self.assertEqual(got["owner"], "word", k)

    def test_r3_keeps_them(self):
        """the register ruled on the word claim for each (the OFF arm's verdict `claim_narrowed:word` cites it); tile 4 and three others carry their own
        head reading, which sets the tremolo / word claim aside"""
        for k in REAL:
            words = [c["id"] for c in FIX[k]["claims"] if c["detail"].get("owner") == "word"]
            got = _ask(k, register_ruled=words)
            self.assertFalse(got and got.get("refuse"), (k, got))

    def test_tile4_own_head_reading_is_named(self):
        m = FIX["glyph/4/0/4/8/5"]
        self.assertEqual(IO.own_head_read("glyph/4/0/4/8/5", m["page_ink"], m["claims"]), "obs:108274")
        got = _ask("glyph/4/0/4/8/5")
        self.assertIn(["obs:108008", "tremolo", "own_head_read"], got["set_aside"])

    def test_a_word_claim_without_the_register_s_answer_is_still_asked(self):
        """the two heads with no head reading are kept by the register's answer alone: without it the word's area still holds them (never silently)"""
        for k in ("glyph/4/0/3/0/7", "glyph/8/0/5/14/1"):
            self.assertIsNone(IO.own_head_read(k, FIX[k]["page_ink"], FIX[k]["claims"]))
            self.assertTrue(_ask(k)["refuse"], k)


class TestTheRightRemovalsStay(unittest.TestCase):
    def test_no_not_note_carries_a_head_reading(self):
        """both sides of the rule on Sean's marks: 0 of the not-notes (accidental pieces, slash pieces, a natural on a barline) has its own head reading"""
        for k in NOT_NOTES:
            self.assertIsNone(IO.own_head_read(k, FIX[k]["page_ink"], FIX[k]["claims"]), k)

    def test_the_gate_still_refuses_the_ones_it_refused(self):
        """every not-note the ON arm refused BY THE GATE (`ink_owner` in its detail -> a claim it names) is refused by r3's gate too"""
        n = 0
        for k in NOT_NOTES:
            raw = _raw_share(k)
            if raw and raw["refuse"]:
                got = _ask(k)
                self.assertTrue(got and got["refuse"], (k, got))
                self.assertEqual(got["owner"], raw["owner"], k)
                n += 1
        self.assertGreaterEqual(n, 8)

    def test_brahms_slash_and_litolff_natural(self):
        for k, owner in (("glyph/12/0/11/0/14", "tremolo"), ("glyph/2/0/7/4/12", "accidental_ink")):
            got = _ask(k)
            self.assertTrue(got["refuse"], k)
            self.assertEqual(got["owner"], owner)


class TestOffAndPure(unittest.TestCase):
    def test_off_reads_nothing(self):
        with mock.patch.dict(os.environ, {IO.ENV_ASKED: "0"}):
            self.assertIsNone(IO.head_read_sets_aside(object(), object(), "tremolo"))

    def test_never_a_rest_whole_rest_or_barline(self):
        with mock.patch.dict(os.environ, {IO.ENV_ASKED: "1"}):
            for by in IO.NOT_SET_ASIDE_BY_A_HEAD_READ:
                self.assertIsNone(IO.head_read_sets_aside(object(), object(), by))

    def test_a_head_claim_naming_another_box_is_not_this_box_s_reading(self):
        m = FIX["glyph/4/0/4/8/5"]
        self.assertIsNone(IO.own_head_read("glyph/4/0/4/8/6", m["page_ink"], m["claims"]))


if __name__ == "__main__":
    unittest.main()
