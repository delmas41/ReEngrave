"""ROADMAP 2.651: two notes beyond the staff joined by an arc across the barline stand at one line or space when counting each note's own ledger lines puts
them there; the boxes' heights never overrule that count (`OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT`, LANDED ON 2026-12-24). STAGED ADJUDICATE, `ownership._page_binding`.

Controls built from REAL recorded verdicts (CLAUDE.md rule 7): each end's `Q.NOTEHEAD_POSITION` verdict as the binder read it on Litolff full-size pp 1, 2, 3,
5, 9 (Probe CJ round 2), copied into `data/far_tie_by_ledger_count_2_651.json` with his carried bar truth beside each -- never a drawing.

  YES    the six refused `step_conflict` across a barline, both counts agreeing, all his ties (Oboe 90, 91; Oboe 298, 299; Flute 299; p1 E-flat).
  NEVER  inside one bar (Violin I 43: C then B); where the two counts differ (every page-run arc across a barline with differing counts); a count whose last
         line was found at the box (a written tie with `staff_side_edge` / `through_the_box_middle`); a box taller than a head; a guessed end; a step not taken
         from the ledger count; a bar beyond the next.
"""
from __future__ import annotations

import json
import pathlib

import pytest

from tools.omr.staged import far_tie_by_ledger_count as F

ROWS = json.loads((pathlib.Path(__file__).parent / "data" / "far_tie_by_ledger_count_2_651.json").read_text())


def _cell(key):
    return int(key.split("/")[4])


def _judge(r, **kw):
    return F.judge(r["steps"][0], r["steps"][1], kw.pop("src_a", "ledger"), kw.pop("src_b", "ledger"), r["a"], r["b"],
                   kw.pop("cell_a", _cell(r["start"])), kw.pop("cell_b", _cell(r["stop"])), **kw)


def test_switch_on_deny_list(monkeypatch):
    monkeypatch.delenv(F.ENV, raising=False)
    assert F.enabled()
    for v in ("", "1", "true", "yes", "on", " ON "):
        monkeypatch.setenv(F.ENV, v)
        assert F.enabled()
    for v in ("0", "false", "no", "off", " OFF "):
        monkeypatch.setenv(F.ENV, v)
        assert not F.enabled()


def test_mode_default_plain_guessed_on_request(monkeypatch):
    monkeypatch.delenv(F.MODE_ENV, raising=False)
    assert F.mode() == F.MODE_PLAIN
    monkeypatch.setenv(F.MODE_ENV, "guessed")
    assert F.mode() == F.MODE_GUESSED
    assert F.guessed_carrier()["candidates"] == ["tie", "slur"]


def test_the_rule_sentence_is_the_musicians():
    assert F.RULE.startswith("two notes beyond the staff joined by an arc across the barline stand at one line or space")
    assert "never overrule" in F.RULE


@pytest.mark.parametrize("r", ROWS["lost"], ids=[r["row"] for r in ROWS["lost"]])
def test_two_notes_beyond_the_staff_across_the_barline_at_one_place_by_their_own_ledger_lines(r):
    d, why = _judge(r)
    assert why == F.REASON, why
    assert d["place"] == r["steps"][0] == r["steps"][1]


def test_never_inside_one_bar_violin_I_43():
    r = ROWS["violin43"][0]
    assert r["steps"][0] == r["steps"][1]          # both counts read one place; his bar is C then B
    d, why = _judge(r)
    assert d is None and why == "inside_one_bar"


def test_never_a_count_through_the_box_middle_violin_I_43_stop():
    # the second count of Violin I 43 went through the box's middle: even across a barline it is not a count of the head's own lines
    r = ROWS["violin43"][0]
    d, why = _judge(r, cell_a=1, cell_b=2)
    assert d is None and why == "stop_line_found_at_the_box:through_the_box_middle"


@pytest.mark.parametrize("r", ROWS["differ"], ids=[r["row"] for r in ROWS["differ"]])
def test_never_where_the_two_counts_differ(r):
    d, why = _judge(r)
    assert d is None


def test_two_counts_differ_is_its_own_never():
    hits = [r for r in ROWS["differ"] if _judge(r)[1] == "the_two_counts_differ"]
    assert hits, "a real row must reach the counts-differ guard itself"


@pytest.mark.parametrize("r", ROWS["box_how"], ids=[r["row"] for r in ROWS["box_how"]])
def test_never_a_count_whose_line_was_found_at_the_box(r):
    d, why = _judge(r)
    assert d is None and why.split(":")[-1] in ("staff_side_edge", "through_the_box_middle"), why


def test_never_a_box_taller_than_a_head_nor_a_guessed_end_nor_a_step_not_from_the_count():
    r = ROWS["lost"][0]
    assert _judge(r, tall=True)[0] is None
    assert _judge(r, guessed=True)[0] is None
    assert _judge(r, src_a="ink_place")[0] is None
    assert _judge(r, src_b="geometry")[0] is None


def test_never_into_a_bar_beyond_the_next():
    r = ROWS["lost"][0]
    c = _cell(r["start"])
    d, why = _judge(r, cell_b=c + 2)
    assert d is None and why == "not_into_the_next_bar"


def test_own_ledger_count_reads_only_the_heads_own_ink():
    assert F.own_ledger_count("DECIDED", -2, "ledger_position",
                              {"ledger_reason": "on ledger 1 (ink:rung_through_the_middle; 0 between it and the staff, 1.35 sp out)"}) == (-2, "ink:rung_through_the_middle")
    assert F.own_ledger_count("DECIDED", -2, "ledger_position",
                              {"ledger_reason": "on ledger 1 (through_the_middle; 0 between it and the staff, 1.44 sp out)"}) == (-2, "through_the_middle")
    assert F.own_ledger_count("DECIDED", -4, "ledger_position",
                              {"ledger_reason": "on ledger 2 (through_the_box_middle; 1 between it and the staff, 2.11 sp out)"})[0] is None
    assert F.own_ledger_count("ABSTAINED", None, "ledger_not_read", {})[0] is None
    assert F.own_ledger_count("DECIDED", -2, F.OWN_INK_FIRST_LEDGER, {"own_ink": "ledger_1"}) == (-2, "own_ink:ledger_1")


def test_never_a_place_not_decided_nor_an_own_ink_reading_that_is_silent():
    r = ROWS["lost"][0]
    for side in ("a", "b"):
        v = dict(r[side])
        v["outcome"] = "NARROWED"          # the same real verdict, held in doubt: no count
        rr = dict(r, **{side: v})
        assert _judge(rr)[0] is None
    own = next(x for x in ROWS["lost"] if x["a"]["reason"] == F.OWN_INK_FIRST_LEDGER)
    v = dict(own["a"], detail=dict(own["a"]["detail"], own_ink="none"))
    assert _judge(dict(own, a=v))[0] is None


def test_never_a_step_other_than_the_count():
    r = ROWS["lost"][0]
    assert _judge(dict(r, steps=[r["steps"][0] - 1, r["steps"][1] - 1]))[0] is None
