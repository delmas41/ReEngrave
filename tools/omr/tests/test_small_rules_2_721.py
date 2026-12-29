"""ROADMAP 2.721 (switch `OMR_SMALL_PRINT_RULES`, default OFF): six small engraving rules, each with its never.

Every bar here is REAL: a bar of Sean's answered pages (`data/hand-truth/bars`, cited by edition page and bar) or a bar of the same prints we looked at,
said so where it is used. `data_small_rules_2721.json` holds the page rows of those bars, cut from the saved reads."""
from __future__ import annotations

import gzip
import json
import os
import pathlib

import pytest

from tools.omr.staged import adjudicators  # noqa: F401 -- registers decisions
from tools.omr.staged import small_rules as SR
from tools.omr.staged.adjudicate import Evidence, REGISTRY
from tools.omr.staged.adjudicators import rhythm as R
from tools.omr.staged import adjudicate as A
from tools.omr.staged.record import Log, Outcome, Q, Subject, Verdict

HERE = pathlib.Path(__file__).parent
CASES = json.loads((HERE / "data_small_rules_2721.json").read_text())
WHOLE = json.loads(gzip.decompress((HERE / "fixtures" / "resting_players_whole_bar_2_627.json.gz").read_bytes()))["ink"]


@pytest.fixture(params=["0", "1"], ids=["off", "on"])
def switch(request, monkeypatch):
    monkeypatch.setenv(SR.ENV, request.param)
    return request.param == "1"


def _log(rows):
    log = Log()
    for r in rows:
        det = {k: v for k, v in (r["detail"] or {}).items() if k not in ("score", "derived_from")}
        log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"] or "fixture", frame=r["frame"] or "page", **det)
    return log


def _ev(rows, glyph, quantity):
    log = _log(rows)
    log.freeze()
    return Evidence(log, Subject.from_key(glyph), REGISTRY[quantity])


# ── the switch ──────────────────────────────────────────────────────────

def test_the_switch_is_off_unless_asked_and_can_name_one_rule(monkeypatch):
    monkeypatch.delenv(SR.ENV, raising=False)
    assert not any(SR.on(r) for r in SR.RULES)
    for v in ("", "0", "off"):
        monkeypatch.setenv(SR.ENV, v)
        assert not any(SR.on(r) for r in SR.RULES), v
    monkeypatch.setenv(SR.ENV, "1")
    assert all(SR.on(r) for r in SR.RULES)
    monkeypatch.setenv(SR.ENV, "fermata, rest_dot")
    assert [r for r in SR.RULES if SR.on(r)] == ["rest_dot", "fermata"]
    with pytest.raises(ValueError):
        SR.on("no_such_rule")


# ── whole_rest ──────────────────────────────────────────────────────────

def test_the_top_of_a_printed_f_is_not_a_tie_running_on_from_the_rest(switch):
    """Litolff p9 Clarinet 277, his `D5/4 r/4 || R`: the block hanging in the second voice was refused as a tie's ink, the "tie" being the top of
    the `f` beside it. The control for the other side is Sean's judged tie (Litolff p11 `glyph/11/0/2/4/5`, test_staged_rest_is_arc_ink.py)."""
    g = "glyph/9/0/2/3/6"
    ev = _ev(CASES["clarinet_277"], g, Q.REST_IS_NOT_A_REST)
    R._PAGE_INK_MEMO["log"] = None
    m = R.rest_is_arc_ink(ev, ev.rows(Q.GLYPH_BOX)[-1])
    assert m is not None and m["continues"] is (not switch), m


@pytest.mark.parametrize("glyph", ["glyph/9/0/0/10/8", "glyph/4/1/4/7/0"])
def test_a_block_the_page_claims_as_a_whole_rest_is_not_taken_by_a_bars_crop(glyph, switch):
    """Litolff p9 Flute 284 (his `C6/4 r/4 || R`; the crop gave the block to the `sf` printed over it) and Brahms p4 Contrabassoon 77 (his `R`; the
    crop gave it to an arc)."""
    import dataclasses
    import types
    from unittest import mock
    ev, detail = _ev(WHOLE[glyph]["rows"], glyph, Q.DURATION), {}
    R._PAGE_INK_MEMO["log"] = None
    views = [dataclasses.replace(v, family=WHOLE[glyph]["run_family"]) for v in R._page_ink(ev, ev.subject.page)["views"]]
    with mock.patch.object(R, "_page_ink", return_value={"views": views}):
        got = R._rest_by_line_and_side(ev, types.SimpleNamespace(value="restWhole"), R.SLOT_NEITHER, 0, [], detail)
    if switch:
        assert got is not None and got.reason == "rest_hangs_from_own_line"
        assert detail["line_and_side"]["owner_in_the_bars_crop"] == WHOLE[glyph]["run_family"]
    else:
        assert got is None and detail["line_and_side"]["why"] == "ink_owned_by:" + WHOLE[glyph]["run_family"]


@pytest.mark.parametrize("change", [{"standing": "GUESSED"}, {"contested": [["dynamic", 1]]}, {"owner": "head"}])
def test_never_a_claim_that_is_guessed_or_contested_or_another_marks(change, monkeypatch):
    monkeypatch.setenv(SR.ENV, "1")
    rows = [dict(r, detail=dict(r["detail"], **change)) if r["quantity"] == "claimed_area" else r for r in WHOLE["glyph/9/0/0/10/8"]["rows"]]
    assert R._whole_rest_claimed(_ev(WHOLE["glyph/9/0/0/10/8"]["rows"], "glyph/9/0/0/10/8", Q.DURATION), 9) == {3351}
    assert R._whole_rest_claimed(_ev(rows, "glyph/9/0/0/10/8", Q.DURATION), 9) == set()


# ── gap_dynamic ─────────────────────────────────────────────────────────

def _gap_owner(name, cell, change=None):
    """`adjudicate_dynamic_gap_owner` through `adjudicate_one` on the bar's own rows and verdicts, and the id of the mark's page row in this log."""
    case, log, new = json.loads(json.dumps(CASES[name])), Log(), {}
    if change:
        change(case)
    for r in sorted(case["observations"], key=lambda o: o["quantity"] == "dynamic_in_a_gap"):
        det = dict(r["detail"])
        if det.get("page_read_row"):
            det["page_read_row"] = new[det["page_read_row"]]
        new[r["id"]] = log.observe(Subject.from_key(r["subject"]), r["quantity"], r["value"], reader=r["reader"], frame=r["frame"], **det).id
    for v in case["verdicts"]:
        log.record(Verdict(id=v["id"], subject=Subject.from_key(v["subject"]), quantity=v["quantity"], outcome=Outcome(v["outcome"]), value=v["value"],
                           decider=v["decider"], reason=v["reason"], detail=v["detail"]))
    A._ensure_decisions()
    mark = next(o for o in case["observations"] if o["quantity"] == "dynamic_in_a_gap" and o["subject"] == cell)
    return A.adjudicate_one(log, A.REGISTRY[Q.DYNAMIC_GAP_OWNER], Subject.from_key(cell)), new[mark["detail"]["page_read_row"]]


HORN_22 = "cell/1/1/6/7"


def test_a_dynamic_under_a_resting_staff_is_the_playing_staffs(switch):
    """Brahms p1 Horn 22: the `pp` stands between the upper horns' whole rest and the lower horns' `C5/2.~ || E4/2.~`; his truth has it on the lower."""
    v, row = _gap_owner("horn_22", HORN_22)
    assert v.outcome is Outcome.DECIDED and v.value == ([row] if switch else []), v
    if switch:
        assert v.reason == SR.STAFF_ABOVE_RESTS_REASON


def _rest_above(case):
    return next(v for v in case["verdicts"] if v["quantity"] == "duration" and v["subject"].startswith("glyph/1/1/5/7/") and v["detail"].get("rest"))


@pytest.mark.parametrize("name, change", [
    ("unread", lambda c: _rest_above(c).update(outcome="abstained", value=None)),
    ("missing", lambda c: c.update(observations=[o for o in c["observations"] if o["subject"] != _rest_above(c)["subject"]])),
    ("a half rest", lambda c: _rest_above(c)["detail"].update(rest="restHalf")),
])
def test_never_on_a_rest_that_is_not_read(name, change, monkeypatch):
    monkeypatch.setenv(SR.ENV, "1")
    v, _row = _gap_owner("horn_22", HORN_22, change)
    assert v.value == [] and v.reason != SR.STAFF_ABOVE_RESTS_REASON, (name, v)


# ── fermata ───────────────────────────────────────────────────────────

def test_a_staff_without_the_fermata_its_system_has_is_named():
    """Litolff p0 bar 2 (we looked at the print: all twelve staves have it; eleven were read) and the other side, Litolff p3 bar 109, where one
    staff of eleven carries a fermata that is not printed: a lone mark says nothing of the others."""
    assert SR.staves_missing_a_fermata({i: i != 3 for i in range(12)}) == [3]
    assert SR.staves_missing_a_fermata({i: i == 0 for i in range(11)}) == []
    assert SR.staves_missing_a_fermata({i: i < 6 for i in range(12)}) == []          # half is not most
    assert SR.staves_missing_a_fermata({0: True, 1: False}) == []                    # two staves are no witness


# ── beat_place ──────────────────────────────────────────────────────────

def test_the_beat_to_look_at():
    beat = SR.beat_quarters({"numerator": 2, "denominator": 4})
    assert beat == 1.0 and SR.beat_quarters({"numerator": 6, "denominator": 8}) == 1.5 and SR.beat_quarters({"numerator": 3, "denominator": 8}) == 0.5
    assert SR.beat_quarters(None) is None
    # an eighth, a quarter over the second beat: the trouble begins on beat 1; a quarter first, then the same: on beat 2
    assert SR.beat_to_look_at([(0.5, False), (1.0, False)], beat) == 1
    assert SR.beat_to_look_at([(1.0, False), (0.5, False), (1.0, False)], beat) == 2
    # never a rest, never a note that starts on the beat however long
    assert SR.beat_to_look_at([(0.5, False), (1.0, True)], beat) is None
    assert SR.beat_to_look_at([(1.0, False), (2.0, False)], beat) is None


# ── part_word ───────────────────────────────────────────────────────────

def test_what_is_a_part_word():
    for t in ("a 2", "a2", "a 2.", "1.", "2.", "I.", "II.", "1mo"):
        assert SR.is_part_word(t), t
    for t in ("arco", "a tempo", "12", "p", "", None, "cresc."):
        assert not SR.is_part_word(t), t


def test_the_part_word_moves_only_onto_a_single_line_from_a_double_one():
    assert SR.part_word_is_the_staff_belows(2, 1)
    for above, below in ((1, 1), (2, 2), (1, 2), (None, 1), (2, None), (3, 1)):
        assert not SR.part_word_is_the_staff_belows(above, below), (above, below)
