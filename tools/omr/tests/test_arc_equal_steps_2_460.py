"""ROADMAP 2.460: two ends read to ONE step, and not shown at two positions, are one note (`OMR_ARC_EQUAL_STEPS_ONE_POSITION`, default ON since 2026-12-12). STAGED ADJUDICATE.
Controls built from REAL recorded measurements: the `kind_evidence` of every page-ink run `adjudicate_page_arc_binding` refused for `step_conflict` / `step_between` on
Litolff pdf pages 2 and 3 (the 20261210-night GATHER re-adjudicated on main 62c23e29c), copied into `data/arc_equal_steps_2_460.json` with Sean's bar truth beside each
(`data/hand-truth/bars/imslp984073/{2,3}.json`: a start bar printed tied `~` is a tie) -- never a drawing.

  YES    the equal-step refusals Sean's truth calls ties (Horn 66->67, 67->68, 53->54, 54->55; Flute 52->53; Viola p2 36->37; Bassoons p2 36->37): OFF refuses, ON is one position.
  NEVER  adjacent steps (`step_between`: ties and slurs both, indistinguishable by position), steps that differ by one at one height (Flute 53->54, 54->55, ledger counts),
         equal steps the positions show apart (>= the binder's 0.435 sp), an unread step.
"""
from __future__ import annotations

import json
import pathlib

from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged.adjudicators.ownership import BIND_DIFFERENT_POSITION_SPACES as DIFF

CASES = json.loads((pathlib.Path(__file__).parent / "data" / "arc_equal_steps_2_460.json").read_text())


def _holds(c):
    return PB.equal_steps_one_position(c["start_step"], c["stop_step"], c["dy_spaces"], c["local_dy_spaces"], DIFF)


def test_flag_default_on(monkeypatch):
    monkeypatch.delenv(PB.ENV_EQUAL_STEPS_ONE_POSITION, raising=False)
    assert PB.equal_steps_one_position_enabled()
    monkeypatch.setenv(PB.ENV_EQUAL_STEPS_ONE_POSITION, "0")
    assert not PB.equal_steps_one_position_enabled()


def test_every_equal_step_refusal_on_the_two_pages_is_a_tie_in_seans_truth():
    eq = [c for c in CASES if c["start_step"] == c["stop_step"]]
    assert len(eq) >= 7
    assert all(c["truth_tie"] for c in eq), [c["label"] for c in eq if not c["truth_tie"]]
    assert all(_holds(c) for c in eq)           # every one is inside the binder's own 0.435 sp


def test_only_equal_steps_pass():
    for c in CASES:
        assert _holds(c) == (c["start_step"] == c["stop_step"]), c["label"]


def test_never_cases():
    assert not PB.equal_steps_one_position(5, 6, 0.42, 0.42, DIFF)               # adjacent steps: Clarinet 50->51 (a tie), Bassoon 67->68 (a slur) look alike
    assert not PB.equal_steps_one_position(-6, -5, 0.059, 0.12, DIFF)            # Flute 53->54: ledger counts differ by one at one height
    assert not PB.equal_steps_one_position(6, 6, 0.44, 0.30, DIFF)               # the boxes show two positions
    assert not PB.equal_steps_one_position(6, 6, 0.30, 0.44, DIFF)               # the local measure shows two positions
    assert not PB.equal_steps_one_position(None, 6, 0.1, 0.1, DIFF)              # an unread step decides nothing here
    assert PB.equal_steps_one_position(6, 6, 0.295, None, DIFF)                  # no local measure read: the boxes alone are not two positions
