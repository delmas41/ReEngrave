"""ROADMAP 2.378 stage 6k -- A HAIRPIN SAYS WHICH INK ON THE PAGE IS ITS OWN (STAGED GATHER; flag `OMR_HAIRPIN_PAGE_INK`, default ON since 2026-12-07).

The rule, as a musician says it: a hairpin is two thin straight lines that meet at a point; the ink along those two lines is the hairpin's, and the claim names that ink on the
page. NEVER the ink of a stem, barline or slur that crosses an arm.

The control is REAL pixels: `fixtures/hairpin_page_ink_brahms_p8.json`, cut by `benchmarks/claim-order-2026-12/stage6k_fixture.py` from the saved Brahms p8 page -- the hairpin
of system 1, staff 2, bars 10-11 (claim row obs:136972), whose arms are cut into three page strokes by a BARLINE that crosses it (page stroke 4152, two cell strokes), with a
notehead piece (3720) and a slur piece (3758) beside it. Each test says how it is made to FAIL (CLAUDE rule 7): a planted wrong link (an arm stroke mapped to the barline's page
stroke) is caught by the same check that passes the real links.
"""
from __future__ import annotations

import json
import pathlib
import types

from tools.omr.staged import gather as G
from tools.omr.staged import page_ledger as PL
from tools.omr.staged import record as R
from tools.omr.staged.record import Log, Q, Subject, READERS

FIX = json.loads(pathlib.Path(__file__).with_name("fixtures").joinpath("hairpin_page_ink_brahms_p8.json").read_text())
ARM_PAGE_STROKES = [3546, 3783, 3784]
CROSSING_PAGE_STROKES = {4152}                              # the barline that crosses the arms
BESIDE_PAGE_STROKES = {3720, 3758}                          # a head piece and a slur piece in the hairpin's box
HOME = (8, 1, 2)
CLAIMED = FIX["claim_rows"][0]["value"]                    # [[10, 24], [11, 1], [11, 2]]


def _log(plant=None, drop_link=None) -> Log:
    """A log holding the fixture's `Q.STROKE` rows (as `gather_stroke_map` files them: `page_stroke: [ordinal, share, cover]`); `plant` {subject: page stroke} re-links a stroke
    to another page stroke (the planted fault), `drop_link` {subject} removes a stroke's link."""
    log = Log()
    for s in FIX["strokes"]:
        link = s["page_stroke"]
        if plant and s["subject"] in plant:
            link = [plant[s["subject"]], 1.0, 1.0]
        if drop_link and s["subject"] in drop_link:
            link = None
        extra = {"page_stroke": link} if link is not None else {}
        log.observe(Subject.from_key(s["subject"]), Q.STROKE, s["value"], reader=READERS.CV_STROKE, frame="cell:%s" % s["subject"].split("/")[5], **extra)
    return log


def _wrong(ids) -> set:
    """What must NEVER be named: the crossing's page strokes (and anything that is not one of the arms)."""
    return set(ids) & (CROSSING_PAGE_STROKES | BESIDE_PAGE_STROKES)


class TestTheClaimNamesItsPageStrokes:
    def test_a_hairpin_crossed_by_a_barline_names_its_arm_strokes_and_not_the_barline(self):
        ids, unlinked = G.hairpin_page_strokes(_log(), HOME, CLAIMED)
        assert ids == ARM_PAGE_STROKES and unlinked == []
        assert _wrong(ids) == set()

    def test_the_control_can_fail_a_planted_link_to_the_barlines_stroke_is_caught(self):
        arm = "glyph/8/1/2/11/375001"                                  # an arm piece, re-linked to the barline's page stroke
        ids, _ = G.hairpin_page_strokes(_log(plant={arm: 4152}), HOME, CLAIMED)
        assert _wrong(ids) == {4152}                                   # the same check that passes the real links fails here
        assert ids != ARM_PAGE_STROKES
        ids2, _ = G.hairpin_page_strokes(_log(plant={arm: 3720}), HOME, CLAIMED)    # a neighbour's (a notehead piece's) page stroke
        assert _wrong(ids2) == {3720}

    def test_the_claimed_cell_strokes_are_the_arms_and_not_the_two_barline_pieces(self):
        named = {"glyph/8/1/2/%d/%d" % (c, 375000 + o) for c, o in CLAIMED}
        assert named == {s["subject"] for s in FIX["strokes"] if s["named_by_hairpin"]}
        barline = {s["subject"] for s in FIX["strokes"] if (s["page_stroke"] or [None])[0] in CROSSING_PAGE_STROKES}
        assert len(barline) == 2 and not (barline & named)            # the crossing keeps its ink: neither barline piece is claimed

    def test_a_stroke_with_no_link_is_said_not_guessed(self):
        ids, unlinked = G.hairpin_page_strokes(_log(drop_link={"glyph/8/1/2/11/375001"}), HOME, CLAIMED)
        assert ids == [3546, 3784] and unlinked == [[11, 1]]

    def test_every_stroke_unlinked_gives_no_page_stroke_and_all_of_them_listed(self):
        every = {"glyph/8/1/2/10/375024", "glyph/8/1/2/11/375001", "glyph/8/1/2/11/375002"}
        ids, unlinked = G.hairpin_page_strokes(_log(drop_link=every), HOME, CLAIMED)
        assert ids == [] and unlinked == [[10, 24], [11, 1], [11, 2]]

    def test_a_page_stroke_two_arm_strokes_lie_on_is_named_once(self):
        ids, _ = G.hairpin_page_strokes(_log(plant={"glyph/8/1/2/11/375002": 3783}), HOME, CLAIMED)
        assert ids == [3546, 3783]

    def test_a_cell_stroke_with_no_row_is_unlinked(self):
        ids, unlinked = G.hairpin_page_strokes(Log(), HOME, CLAIMED)
        assert ids == [] and len(unlinked) == 3


class TestTheLedgerHoldsThem:
    def _row(self, with_page_strokes: bool):
        log = Log()
        extra = {"page_strokes": ARM_PAGE_STROKES} if with_page_strokes else {}
        log.observe(R.staff(*HOME), Q.CLAIMED_AREA, CLAIMED, reader=READERS.CV_CLAIMED_REGISTER, frame="page", owner="hairpin", unit="ink", scope="page_hairpin",
                    standing="READ", source="wedge_box", **extra)
        return log

    def test_with_the_field_the_ledger_holds_the_arms_under_hairpin(self):
        led = PL.GatherLedger(types.SimpleNamespace(strokes=[None] * 5000, structure=None), page=8)
        assert led.absorb(self._row(True), "gather_hairpin_claim") == 1
        assert [led.held_by(i) for i in ARM_PAGE_STROKES] == ["hairpin"] * 3
        assert led.held_by(4152) is None                                 # the barline's stroke is not the hairpin's
        assert led.summary()["first_holder"] == {"hairpin": 3}

    def test_without_it_the_row_is_unplaced_as_before(self):
        led = PL.GatherLedger(types.SimpleNamespace(strokes=[None] * 5000, structure=None), page=8)
        assert led.absorb(self._row(False), "gather_hairpin_claim") == 0
        assert led.summary()["first_holder"] == {} and led.summary()["unplaced_rows"] == {"hairpin": 1}


class TestTheFlag:
    def test_default_on_and_an_explicit_off_disables(self, monkeypatch):
        """ROADMAP 2.378 stage 6k+6m went default ON 2026-12-07 (Sean: "Yes, turn on")."""
        monkeypatch.delenv(G.HAIRPIN_PAGE_INK_ENV, raising=False)
        assert G.hairpin_page_ink_enabled() is True
        for v, want in (("1", True), ("true", True), ("0", False), ("", False), ("off", False), ("no", False), ("false", False)):
            monkeypatch.setenv(G.HAIRPIN_PAGE_INK_ENV, v)
            assert G.hairpin_page_ink_enabled() is want
