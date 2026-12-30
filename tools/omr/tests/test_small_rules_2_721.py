"""ROADMAP 2.721 (switch `OMR_SMALL_PRINT_RULES`, default ON since 2026-12-29, `rest_dot` alone built OFF): six small engraving rules, each with its never.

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

def test_the_switch_is_on_unless_turned_off_and_can_name_one_rule(monkeypatch):
    monkeypatch.delenv(SR.ENV, raising=False)
    landed = [r for r in SR.RULES if r != "rest_dot"]                 # `rest_dot` does not match his dotted-rest ruling
    assert [r for r in SR.RULES if SR.on(r)] == landed
    for v in ("", "1", "on"):
        monkeypatch.setenv(SR.ENV, v)
        assert [r for r in SR.RULES if SR.on(r)] == landed, v
    for v in ("0", "false", "no", " OFF "):
        monkeypatch.setenv(SR.ENV, v)
        assert not any(SR.on(r) for r in SR.RULES), v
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



@pytest.mark.parametrize("name", ["flute_167", "oboe_268", "oboe_33"])
def test_with_no_meter_the_whole_rest_still_never_stands_in_the_notes_line(name, switch):
    """2.627's real bars, the part having declared no `<time>` (pages read without page index 0): his notes `|| R`. The rest gets its own voice and keeps
    its written length (2.98: never an invented meter); a block two readers saw is still one rest, and the other reading is counted."""
    import collections
    import types
    from tools.omr.staged import export as E
    from tools.omr.tests.test_resting_players_whole_bar_2_627 import FX, _Rec
    b, counters = FX["bars"][name], collections.Counter()
    ev = [dict(e) for e in b["events"]]
    ev2, streams = E._own_voice_from_written_events(_Rec(b["rows"]), ev, None, counters, b["divisions"], run=types.SimpleNamespace(name=b["staff_name"], kind_from_part=None))
    if not switch:
        assert streams is None and ev2 == ev
        return
    notes, rest = streams
    whole = [(e.get("rest") or {}).get("class") == "restWhole" for e in ev2]
    assert whole.count(True) == 1 and len(rest) == 1 and rest[0]["rest"]["class"] == "restWhole" and not rest[0]["rest"].get("measure_rest")
    assert rest[0]["duration_beats"] == 4.0 and all((e.get("rest") or {}).get("class") != "restWhole" for e in notes)
    assert len(ev) - len(ev2) == counters["other_players_whole_rests_not_given_a_voice"] == (1 if name == "flute_167" else 0)


@pytest.mark.parametrize("staff_name, stem", [("Timpani", None), (None, "down")])
def test_with_no_meter_the_nevers_of_2_627_hold(staff_name, stem, monkeypatch):
    """OURS, derived from Oboe 268 as 2.627's own controls are: a one-player staff, and notes already stemmed both ways."""
    import collections
    import types
    from tools.omr.staged import export as E
    from tools.omr.tests.test_resting_players_whole_bar_2_627 import FX, _Rec
    monkeypatch.setenv(SR.ENV, "1")
    b = FX["bars"]["oboe_268"]
    ev = [dict(e) for e in b["events"]]
    if stem:
        next(e for e in ev if e.get("kind") == "chord" and e.get("stem_direction") == "up")["stem_direction"] = stem
    out = E._own_voice_from_written_events(_Rec(b["rows"]), ev, None, collections.Counter(), b["divisions"],
                                           run=types.SimpleNamespace(name=staff_name or b["staff_name"], kind_from_part=None))
    assert out[1] is None


# ── gap_dynamic ─────────────────────────────────────────────────────────

def _case_log(name, change=None):
    """The bar's own rows and verdicts in a `Log`, and {row id in the saved read: row id here}."""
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
    return case, log, new


def _gap_owner(name, cell, change=None):
    """`adjudicate_dynamic_gap_owner` through `adjudicate_one`, and the id of the mark's page row in this log."""
    case, log, new = _case_log(name, change)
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


# ── rest_dot ────────────────────────────────────────────────────────────

def test_a_dot_beside_a_rest_is_set_aside_and_the_rest_written_blue(switch, monkeypatch):
    """Litolff p8 Trumpet 250, his `r/8 G4+G5/8*3`: the eighth rest was read dotted. The rule never refuses the dot: the rest is written without it,
    a guess that carries the dotted length and names the dot."""
    from tools.omr.staged import export as E
    if switch:
        monkeypatch.setenv(SR.ENV, "rest_dot")                        # built OFF: only naming it turns it on
    _case, log, _new = _case_log("trumpet_250")
    v = A.adjudicate_one(log, A.REGISTRY[Q.DURATION], Subject.from_key("glyph/8/0/5/3/16"))
    assert v.outcome is Outcome.DECIDED and v.value["is_rest"], v
    assert (v.value["beats"], v.value["dots"]) == ((0.5, 0) if switch else (0.75, 1)), v
    aside = (v.detail or {}).get("dot_beside_a_rest")
    if not switch:
        assert aside is None
        return
    assert aside["dots"] == ["glyph/8/0/5/3/15"]
    assert [(c["value"]["beats"], c["value"]["dots"]) for c in aside["candidates"]] == [(0.5, 0), (0.75, 1)]
    verdict = {"id": v.id, "quantity": "duration", "subject": "glyph/8/0/5/3/16", "value": v.value, "outcome": "decided", "reason": v.reason,
               "decider": v.decider, "detail": v.detail, "basis": [], "candidates": []}
    guess = E.guess_of(E.Record({"record": {"observations": [], "verdicts": [verdict], "abstentions": []}}), "glyph/8/0/5/3/16")
    assert guess and guess["rule"] == "a_rest_carries_no_dot", guess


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


FLUTE_78, OBOE_78 = "cell/4/1/0/8", "cell/4/1/1/8"


def _direction(change=None):
    _case, log, _new = _case_log("flute_78", change)
    return A.adjudicate_one(log, A.REGISTRY[Q.DIRECTION], Subject.from_key(FLUTE_78))


def test_the_a_2_between_two_staves_goes_to_the_single_line_below(switch):
    """Brahms p4 bar 78: "a 2" between the Flutes' `Ab5+F6` and the Oboes' single `F5` is the Oboes' (his words 2026-12-28; the flute's "a 2" in his
    truth for this bar is a known slip). The Oboes' bar holds no word of its own, so the ONE verdict says where the word went."""
    v = _direction()
    given = (v.detail or {}).get("words_of_the_staff_below") or []
    if not switch:
        assert v.value == ["a 2"] and not given, v
        return
    assert v.outcome is Outcome.DECIDED and v.value == [] and v.reason == "no_words", v
    assert [(w["cell"], w["text"], w["rule"]) for w in given] == [(OBOE_78, "a 2", SR.PART_WORD_RULE)]
    assert [c["support"] for c in given[0]["guess_candidates"]] == [1.0, 0.0]


@pytest.mark.parametrize("name", ["the staff below is not read", "the staff below has its own"])
def test_never_moved_onto_a_staff_that_is_not_read_or_has_its_own(name, monkeypatch):
    monkeypatch.setenv(SR.ENV, "1")

    def change(c):
        if "own" in name:
            row = next(o for o in c["observations"] if o["quantity"] == "direction_word")
            c["observations"].append(dict(row, id="obs:own", subject="glyph/4/1/1/8/90099"))
        else:
            c["observations"] = [o for o in c["observations"] if not (o["quantity"] == "glyph_box" and o["subject"].startswith("glyph/4/1/1/8/"))]
    v = _direction(change)
    assert v.value == ["a 2"] and not (v.detail or {}).get("words_of_the_staff_below"), v


def test_export_writes_the_moved_word_below_and_never_loses_it(monkeypatch):
    """EXPORT: on the receiving bar; where the file has no such bar, in the bar it is printed under."""
    from types import SimpleNamespace as NS
    from tools.omr.staged import export as E
    monkeypatch.setenv(SR.ENV, "1")                                   # off, the record is not asked at all
    w = {"cell": OBOE_78, "text": "a 2", "x_page": 5195.0, "rule": SR.PART_WORD_RULE}
    v = {"id": "vrd:1", "quantity": "direction", "subject": FLUTE_78, "value": [], "outcome": "decided", "detail": {"words_of_the_staff_below": [w]}}
    rec = E.Record({"record": {"observations": [], "verdicts": [v], "abstentions": []}})
    staff = lambda s: NS(page=4, system=1, staff=s, n_measures=9)  # noqa: E731
    assert E._words_of_the_staff_below(rec, {"a": staff(0), "b": staff(1)}) == {OBOE_78: [w]}
    assert E._words_of_the_staff_below(rec, {"a": staff(0)}) == {FLUTE_78: [w]}
