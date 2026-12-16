"""ROADMAP 2.562 (`OMR_NEIGHBOUR_HEAD_NOT_A_VOICE`, default OFF) -- a head the page owner gave to ANOTHER staff is not a voice of this bar. STAGED ADJUDICATE
(`rhythm.adjudicate_voices`).

Owning rules (page-facts): the ledger lines name the owner; a head is one staff's. NEVER: a head this staff owns; a head whose owner is not decided; a bar of
nothing but another staff's heads (left as it was). This lane only reads the owner verdict, it decides no owner (CLAUDE.md rule 6).

CONTROLS are REAL bars of the 20261216-night Litolff record (`data_neighbour_head_not_a_voice_2_562.json`: the recorded events, each head's box, stem
direction, duration and owner verdict, as read). Each "leaves" control FAILS with the flag off and passes with it on; each "stays" control is identical both
ways. The print, as the lane looked at it (not Sean): in all three bars the heads named are on the neighbouring staff's lines.
"""
import json
import os
import unittest
from unittest import mock

from tools.omr.staged import adjudicate
from tools.omr.staged import adjudicators  # noqa: F401
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Outcome, Q, READERS, Verdict

FX = os.path.join(os.path.dirname(__file__), "data_neighbour_head_not_a_voice_2_562.json")
ENV = "OMR_NEIGHBOUR_HEAD_NOT_A_VOICE"
CELL = R.cell(0, 0, 0, 0)
STAFF = R.staff(0, 0, 0)


def _fx(name):
    with open(FX) as f:
        return json.load(f)[name]


def _v(log, sub, q, outcome, value, reason="t"):
    return log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=q, outcome=outcome, value=value, decider="test",
                              reason=reason, detail={}, candidates=()))


def _build(d, owner_override=None):
    """The real bar's rows on a fresh log. `owner_override`: {glyph: ("abstain" | staff string)} replaces that head's recorded owner verdict."""
    log = Log()
    log.observe(STAFF, Q.STAFF_SPACING, float(d["spacing"]), reader=READERS.GEOMETRY, frame="page")
    for gs, x in d["glyphs"].items():
        g = R.glyph(0, 0, 0, 0, int(gs))
        isrest = x["cls"].startswith("rest")
        log.observe(g, Q.REST if isrest else Q.NOTEHEAD_CLASS, x["cls"], reader=READERS.DETECTOR, frame="cell:0", score=0.9)
        bx = x["box"]
        log.observe(g, Q.GLYPH_BOX, (x["cls"], bx[0], bx[1], bx[2], bx[3]), reader=READERS.DETECTOR, frame="cell:0", score=0.9,
                    category="rest" if isrest else "notehead", bbox_page_px=x["bbox_page"])
        if x["direction"]:
            _v(log, g, Q.STEM_DIRECTION, Outcome.DECIDED, x["direction"])
        if x["duration"] is not None:
            b = float(x["duration"])
            _v(log, g, Q.DURATION, Outcome.DECIDED, {"beats": b, "written": b, "dots": 0})
        own = x["owner"]
        ov = (owner_override or {}).get(int(gs), "keep")
        if ov == "abstain":
            _v(log, g, Q.GLYPH_OWNER, Outcome.ABSTAINED, None, reason="margin_too_small")
        elif ov != "keep":
            _v(log, g, Q.GLYPH_OWNER, Outcome.DECIDED, ov)
        elif own:
            _v(log, g, Q.GLYPH_OWNER, Outcome.DECIDED, "staff/0/0/0" if own == d["staff"] else "staff/0/0/9")
    return log


def _voices(d, flag, **kw):
    log = _build(d, **kw)
    log.freeze()
    adjudicate._ensure_decisions()
    env = {ENV: "1"} if flag else {ENV: "0"}
    with mock.patch.dict(os.environ, env):
        adjudicate.run(log, order=(Q.EVENT, Q.VOICES))
    return log.verdict(Q.VOICES, CELL), log.verdict(Q.EVENT, CELL)


def _events(d):
    return sorted(sorted(e["glyphs"]) for e in d["events"])


class TestFlagIsOffByDefault(unittest.TestCase):
    def test_off_unless_asked(self):
        from tools.omr.staged.adjudicators import rhythm
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop(ENV, None)
            self.assertFalse(rhythm.neighbour_head_not_a_voice_enabled())
        for v in ("1", "true", "yes", "on"):
            with mock.patch.dict(os.environ, {ENV: v}):
                self.assertTrue(rhythm.neighbour_head_not_a_voice_enabled())
        for v in ("0", "", "off", "no", "2"):
            with mock.patch.dict(os.environ, {ENV: v}):
                self.assertFalse(rhythm.neighbour_head_not_a_voice_enabled())


class TestANeighboursHeadLeavesTheCount(unittest.TestCase):
    """Timpani bar 43 (Litolff p2): his bar truth is `C3/4 r/4` (one line). Heads 1, 2, 3, 5, 8 are the staves above and below's."""

    def setUp(self):
        self.d = _fx("timpani_43_litolff_p2_s1_st6_c9")

    def test_the_record_was_read_as_the_real_one(self):
        v, e = _voices(self.d, False)
        self.assertEqual(sorted(sorted(x["glyphs"]) for x in e.value["events"]), _events(self.d))

    def test_OFF_the_neighbours_make_two_voices(self):
        v, _ = _voices(self.d, False)
        self.assertEqual(v.reason, "two_voices_same_beat")
        self.assertEqual(v.value["n_voices"], 2)

    def test_ON_the_bar_is_one_voice_of_its_own_marks(self):
        v, _ = _voices(self.d, True)
        self.assertIs(v.outcome, Outcome.DECIDED)
        self.assertEqual(v.value["n_voices"], 1)
        self.assertEqual(sorted(v.value["voices"][0]), [7, 10])
        self.assertEqual(v.detail["neighbour_heads_left_out"], [1, 2, 3, 5, 8])

    def test_a_violin_bar_with_two_neighbour_heads(self):
        d = _fx("violin_litolff_p7_s0_st8_c12")
        off, _ = _voices(d, False)
        on, _ = _voices(d, True)
        self.assertEqual(off.reason, "two_voices_same_beat")
        self.assertEqual(on.value["n_voices"], 1)
        self.assertEqual(on.value["voices"][0], [8])


class TestAHeadThisStaffOwnsStays(unittest.TestCase):
    """Flute bar (Litolff p12): head 3 is the staff below's; heads 2, 5, 6, 8, 12 are this staff's own, one of them a unison."""

    def setUp(self):
        self.d = _fx("flute_litolff_p12_s1_st0_c9")

    def test_only_the_neighbours_head_leaves(self):
        v, _ = _voices(self.d, True)
        self.assertEqual(v.detail["neighbour_heads_left_out"], [3])
        kept = {g for vs in v.value["voices"] for g in vs}
        self.assertEqual(kept, {2, 5, 6, 8, 12})

    def test_a_head_the_owner_names_this_staff_is_never_left_out(self):
        # same bar, the neighbour's head now owned by THIS staff: nothing leaves, ON is exactly OFF
        ov = {3: "staff/0/0/0"}
        on, _ = _voices(self.d, True, owner_override=ov)
        off, _ = _voices(self.d, False, owner_override=ov)
        self.assertNotIn("neighbour_heads_left_out", on.detail)
        self.assertEqual(on.value, off.value)
        self.assertIn(3, {g for vs in on.value["voices"] for g in vs})


class TestAnUndecidedOwnerStaysAndIsCounted(unittest.TestCase):
    def test_timpani_bar_with_one_neighbour_head_undecided(self):
        d = _fx("timpani_43_litolff_p2_s1_st6_c9")
        on, _ = _voices(d, True, owner_override={8: "abstain"})
        self.assertEqual(on.detail["neighbour_heads_left_out"], [1, 2, 3, 5])
        self.assertIn(8, {g for vs in on.value["voices"] for g in vs})

    def test_every_owner_undecided_changes_nothing(self):
        d = _fx("timpani_43_litolff_p2_s1_st6_c9")
        ov = {g: "abstain" for g in (1, 2, 3, 5, 8)}
        on, _ = _voices(d, True, owner_override=ov)
        off, _ = _voices(d, False, owner_override=ov)
        self.assertEqual(on.value, off.value)
        self.assertEqual(on.reason, off.reason)


class TestABarOfOnlyNeighboursHeadsIsLeftAlone(unittest.TestCase):
    def test_no_own_mark_left_no_change(self):
        d = json.loads(json.dumps(_fx("violin_litolff_p7_s0_st8_c12")))
        ov = {8: "staff/0/0/9"}                     # even the one own head now a neighbour's
        on, _ = _voices(d, True, owner_override=ov)
        off, _ = _voices(d, False, owner_override=ov)
        self.assertEqual(on.value, off.value)
        self.assertNotIn("neighbour_heads_left_out", on.detail)


class TestARestIsNeverLeftOut(unittest.TestCase):
    """A rest's owner is 2.356's contest, not this flag's: even a rest whose owner names another staff stays in the bar's events."""

    def test_a_rest_owned_elsewhere_stays(self):
        d = _fx("timpani_43_litolff_p2_s1_st6_c9")
        on, _ = _voices(d, True, owner_override={7: "staff/0/0/9"})
        self.assertIn(7, {g for vs in on.value["voices"] for g in vs})
        self.assertNotIn(7, on.detail["neighbour_heads_left_out"])


if __name__ == "__main__":
    unittest.main()
