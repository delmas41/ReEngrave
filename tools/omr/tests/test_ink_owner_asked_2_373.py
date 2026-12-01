"""ROADMAP 2.373 -- EVERY READER IS TOLD WHAT INK IS ALREADY CLAIMED (STAGED, ADJUDICATE `ink_owner.ask` / `box_on_claimed_ink`, flag `OMR_INK_OWNER_ASKED`;
GATHER `page_ledger.box_page_ink`, decides nothing; GATHER `page_tremolo.own_strokes_by_ink`, flag `OMR_SLASH_OWNS_ITS_INK`).

Rules, as a musician says them:
  * a mark is not made from ink another mark already holds: a box whose own ink (its stem left out) is mostly an earlier claim's ink is that mark's;
  * a spanner (an arc, a hairpin) marks ink, never takes it -- a head under a slur stays;
  * a claim never erases a mark that merely touches it -- a box whose own ink is mostly its own stays;
  * a line the claimant does not own (the head's stem) is neither the box's ink nor the claim's.

Every control is REAL: the box's ink by page stroke and the slash claims' page strokes as Litolff p13 files them (one-page gather on lane-2.373, both
flags on), on Sean's slash sheet (`out/print/small-marks-claim/answers_tremolo_or_note_12.json`, 2026-11-30):
  tile 5 glyph/13/1/6/9/11 "tremolo slash"   tile 6 glyph/13/1/10/11/5 "tremolo slash"   tile 4 glyph/13/1/2/11/7 "half note" (must stay)
"""
from __future__ import annotations

import os
import unittest
from unittest import mock

from tools.omr.staged import ink_owner as IO
from tools.omr.staged import page_ledger as PL

# (page_ink [[page stroke, px, line]], the slash claim's id, its page strokes) -- copied from the record, never drawn
TILE5 = ([[2909, 132, 1], [2878, 125, 0], [2917, 25, 0]], "obs:052092", [2878, 2917])
TILE6 = ([[3491, 160, 1], [3523, 131, 0]], "obs:052106", [3447, 3523])
TILE4 = ([[3459, 96, 0], [3457, 83, 1], [3433, 55, 0], [3502, 55, 0], [3511, 22, 1], [3458, 14, 0], [3524, 14, 0], [3486, 13, 0]],
         "obs:052102", [3407, 3417, 3433, 3502])


def _claim(cid, strokes, owner="tremolo", standing="READ"):
    return {"id": cid, "detail": {"owner": owner, "unit": "page_ink", "standing": standing, "page_strokes": strokes}}


def _ask(tile, owner="tremolo"):
    pi, cid, strokes = tile
    return IO.box_on_claimed_ink(pi, IO.claims_by_page_stroke([_claim(cid, strokes, owner)], own=IO.OWN_KINDS["head"]))


class TestSlashSheet(unittest.TestCase):
    def test_slashes_sean_named_are_the_slashs_ink(self):
        for t in (TILE5, TILE6):
            got = _ask(t)
            self.assertTrue(got["refuse"], got)
            self.assertEqual(got["owner"], "tremolo")
            self.assertEqual(got["claims"], [t[1]])

    def test_the_half_note_stays(self):
        got = _ask(TILE4)
        self.assertFalse(got["refuse"], got)
        self.assertLess(got["share"], IO.MOSTLY)

    def test_the_stem_is_left_out_on_both_sides(self):
        """tile 5's stem (2909, a line no claim holds) is not counted: the box's own ink is the slash's 150 px, all of it held"""
        got = _ask(TILE5)
        self.assertEqual((got["held_px"], got["own_px"]), (150, 150))

    def test_control_can_fail_a_trace_never_takes(self):
        """the same ink under an ARC's claim: the arc marks it, the head stays (a head under a slur)"""
        self.assertIsNone(_ask(TILE5, owner="arc"))
        self.assertIsNone(_ask(TILE5, owner="hairpin"))

    def test_a_heads_own_claim_is_not_another_marks(self):
        self.assertIsNone(_ask(TILE5, owner="head"))

    def test_an_unread_claim_takes_nothing(self):
        pi, cid, strokes = TILE5
        self.assertIsNone(IO.box_on_claimed_ink(pi, IO.claims_by_page_stroke([_claim(cid, strokes, standing="NARROWED")])))

    def test_flag_off_asks_nothing(self):
        with mock.patch.dict(os.environ, {IO.ENV_ASKED: "0"}):
            self.assertIsNone(IO.ask(object(), object()))


def _gate(page_ink, claims, family, member_ink=None, refused=(), strict=False, me=""):
    """`ink_owner.ask`'s own steps on copied rows: claims on none of the box's ink skipped, a claim from boxes set aside where `claim_not_obeyed`
    says so (`strict`: every claim obeyed -- the gate WITHOUT the rule a claim must be right), then `box_on_claimed_ink`."""
    under = {int(e[0]) for e in page_ink}
    kept = []
    for c in claims:
        d = c["detail"]
        if not under & set(d["page_strokes"]):
            continue
        mem = [m for m in d.get("members") or () if m != me]
        if strict or not mem or d["owner"] in IO.OWN_KINDS[family]:
            kept.append(c)
        elif IO.claim_not_obeyed(mem, page_ink, member_ink or {}, set(refused), d["page_strokes"]) is None:
            kept.append(c)
    return IO.box_on_claimed_ink(page_ink, IO.claims_by_page_stroke(kept, own=IO.OWN_KINDS[family]))


def _head_claim(cid, strokes, members):
    return {"id": cid, "detail": {"owner": "head", "unit": "page_ink", "standing": "READ", "page_strokes": strokes, "members": members}}


# Sean's whole-rest-or-note sheet (`out/print/claimed-ink/answers_whole_rest_or_note.json`, 2026-11-30), rows copied from the Litolff ON gather of the
# frozen sample (lane-2.373 tree, both flags on): tile 21 "whole note rest" -- the written rest glyph/16/0/6/16/2 and a black-head box
# glyph/16/0/6/16/1 on the same blob, whose head claim (page stroke 3893) names it; tile 22 "the stem of a couple of eighth notes" -- a quarter-rest
# box glyph/4/1/0/12/16 (0.8 x 5.5 sp) over a stem and two real heads' claims.
T21 = dict(page_ink=[[3893, 217, 0]], claims=[_head_claim("obs:396724", [3893], ["glyph/16/0/6/16/1"])],
           member_ink={"glyph/16/0/6/16/1": [[3893, 232, 0]]}, me="glyph/16/0/6/16/2")
T22 = dict(page_ink=[[3608, 253, 1], [3603, 239, 0], [-1, 163, 1], [3607, 78, 0], [3598, 35, 0], [3642, 34, 0]],
           claims=[_head_claim("obs:108431", [3598, 3607], ["glyph/4/1/0/12/0"]),
                   _head_claim("obs:108432", [3603], ["glyph/4/1/0/12/13", "glyph/4/1/0/12/14"])],
           member_ink={"glyph/4/1/0/12/0": [[3598, 293, 0], [3607, 93, 0], [3641, 20, 0]], "glyph/4/1/0/12/13": [[3603, 317, 0], [3607, 18, 0]],
                       "glyph/4/1/0/12/14": [[3603, 479, 0]]}, me="glyph/4/1/0/12/16")


class TestAClaimMustBeRight(unittest.TestCase):
    def test_tile21_the_right_rest_stays_under_its_twins_head_claim(self):
        self.assertIsNone(_gate(T21["page_ink"], T21["claims"], "rest", T21["member_ink"], me=T21["me"]))

    def test_tile21_control_the_strict_gate_would_hold_it(self):
        """the control that can fail: obey every claim and Sean's right rest is held by the false head claim"""
        got = _gate(T21["page_ink"], T21["claims"], "rest", T21["member_ink"], strict=True, me=T21["me"])
        self.assertTrue(got["refuse"])
        self.assertEqual(got["owner"], "head")

    def test_tile22_a_stem_boxed_as_a_rest_is_held_by_the_heads(self):
        got = _gate(T22["page_ink"], T22["claims"], "rest", T22["member_ink"], me=T22["me"])
        self.assertTrue(got["refuse"], got)
        self.assertEqual(got["owner"], "head")

    def test_tile22_is_no_twin_of_either_head(self):
        for c in T22["claims"]:
            for m in c["detail"]["members"]:
                self.assertFalse(IO.twins(T22["page_ink"], T22["member_ink"][m], c["detail"]["page_strokes"]), m)

    def test_a_claim_from_refused_boxes_is_not_obeyed(self):
        """the same tile-22 ink, its claimant heads refused as heads: nothing holds the box (a refused box owns nothing)"""
        refused = list(T22["member_ink"])
        self.assertIsNone(_gate(T22["page_ink"], T22["claims"], "rest", T22["member_ink"], refused=refused, me=T22["me"]))
        self.assertEqual(IO.claim_not_obeyed(["glyph/4/1/0/12/0"], T22["page_ink"], {}, {"glyph/4/1/0/12/0"}), "claimant_refused")

    def test_a_claim_naming_no_box_is_always_obeyed(self):
        self.assertIsNone(IO.claim_not_obeyed([], T21["page_ink"], {}, set()))


class TestTheGateIsWired(unittest.TestCase):
    def test_every_gated_family_decider_asks(self):
        from tools.omr.staged import wiring as W
        got = W.claim_gate()
        for name in ("adjudicate_notehead_is_not_a_notehead", "adjudicate_rest_is_not_a_rest", "adjudicate_accidental_is_not_an_accidental"):
            self.assertIn(name, got["asking"])

    def test_control_the_check_goes_red_when_a_decider_does_not_ask(self):
        """run where it fails: with no gate call recognised, every mark decider is reported, and none is on KNOWN_GAPS for the three gated ones"""
        from tools.omr.staged import wiring as W
        with mock.patch.object(IO, "GATE_CALLS", ("__never_called__(",)):
            got = W.claim_gate()
        self.assertEqual(got["asking"], [])
        probs = ["CLAIM %s makes a mark and never asks the ink gate (ink_owner.ask)" % n for n in got["missing"]]
        red = W.unaccounted(probs)
        self.assertIn("CLAIM adjudicate_rest_is_not_a_rest makes a mark and never asks the ink gate (ink_owner.ask)", red)
        self.assertEqual(len(red), 3)


class TestBoxPageInk(unittest.TestCase):
    def test_counts_ink_only_by_page_stroke(self):
        import numpy as np

        class _L:
            scale = 1.0
            n_strokes = 2
            raw = np.zeros((10, 10), np.int32)
        L = _L()
        L.raw[2:4, 2:6] = 1          # stroke 0: 8 px
        L.raw[5:9, 4] = 2            # stroke 1: 4 px, a line
        L.raw[0:10, 8] = 3           # a carved barline rule (n + 0 + 1)
        got = PL.box_page_ink((0, 0, 7, 10), L, lines={1})
        self.assertEqual(got, [[0, 8, 0], [1, 4, 1]])
        got = PL.box_page_ink((0, 0, 10, 10), L, lines={1})
        self.assertIn([PL.BARLINE_INK, 10, 1], got)


if __name__ == "__main__":
    unittest.main()
