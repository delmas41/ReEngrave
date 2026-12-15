"""ROADMAP 2.516 round 2 (STAGED GATHER): the pair of two stacked hollow heads is read as ONE printed shape; the upper head is placed from it.

Every control is the REAL pixels of a named case (Beethoven 5, Litolff 1870, imslp984073, page 2/3 at 600 dpi: a crop of the page raster and the two
detector boxes of the current-main read, `fixtures/stacked_upper_2_516/`), with the truth step from Sean's hand-truth bars. Each case that must come
right has a box step that is NOT the truth, so it fails with the rule off.
"""
import json
import os

import numpy as np
import pytest

from tools.omr.staged import stacked_upper as SU

D = os.path.join(os.path.dirname(__file__), "fixtures", "stacked_upper_2_516")
META = json.load(open(os.path.join(D, "cases.json")))
RASTER = np.load(os.path.join(D, "cases.npz"))


def _case(name):
    m = META[name]
    return RASTER[name + "__raster"], m["upper"], m["lower"], m["space"], m


def _read(name):
    """(the pair's reading, the downward step the rule gives or None, the case)."""
    r, ub, lb, sp, m = _case(name)
    pr = SU.read_pair(r, ub, lb, sp)
    if pr["why"] is not None:
        return pr, None, m
    dn = SU.downward_step(m["box_position"], (ub[1] + ub[3]) / 2.0, sp / 2.0, m["truth_lower_step"], pr["middle"], pr["top"])
    return pr, dn, m


def test_off_by_default(monkeypatch):
    monkeypatch.delenv(SU.ENV, raising=False)
    assert SU.enabled() is False
    monkeypatch.setenv(SU.ENV, "1")
    assert SU.enabled() is True


# Sean's step-high stacks the pair's ink carries right: (case, written plain?)  -- blue where the two measures of the one ink disagree
@pytest.mark.parametrize("name,plain", [("bassoons_p3_bar50", True), ("oboes_p3_bar53", True), ("oboes_p3_bar55", True),
                                        ("clarinets_p3_bar50", True), ("bassoons_p3_bar53", True), ("clarinets_p2_bar45", False),
                                        ("clarinets_p2_bar48", False), ("bassoons_p3_bar52", False)])
def test_step_high_stacks_come_right(name, plain):
    pr, dn, m = _read(name)
    assert int(round(m["box_position"])) != m["truth_upper_step"], "control cannot fail: the box centre already reads the truth step"
    assert dn["step"] == m["truth_upper_step"], (name, dn)
    assert dn["plain"] is plain, (name, dn)


@pytest.mark.parametrize("name", ["right_stack_p5_44", "right_stack_p4_70", "right_stack_p2_36"])
def test_right_stack_does_not_move(name):
    pr, dn, m = _read(name)
    assert int(round(m["box_position"])) == m["truth_upper_step"]
    assert dn["step"] is None, (name, dn)


@pytest.mark.parametrize("name", ["bassoons_p3_bar49"])
def test_the_chord_the_ink_cannot_right_is_not_made_worse(name):
    # Sean's step-high chord whose pair ink top is a tie's end (Bassoons p3 49, ROUND 3): left where it is, never moved wrong
    pr, dn, m = _read(name)
    assert pr["why"] is None and dn["step"] is None, (name, pr, dn)
    assert int(round(m["box_position"])) != m["truth_upper_step"]


def test_never_a_second():
    pr, dn, m = _read("second_apart")
    assert pr["why"] == "not_stacked", pr


def test_separate_heads_are_read_one_by_one_never_across_the_paper():
    # Bassoons p3 69: a fifth (Bb2/F3, both heads on lines), a bare staff line across the gap, paper between: not one piece of ink. The pair's
    # middle is never asked (own_only); the upper head's OWN ink top says where it is, and it says the box is right: not moved.
    pr, dn, m = _read("bassoons_p3_69_fifth")
    assert pr["why"] is None and pr.get("own_only") and pr["middle"] is None, pr
    assert dn["step"] is None and dn["ink_top_step"] == m["truth_upper_step"], dn
    # Bassoons p3 52: a fourth with paper between; the head's own ink top puts it one step lower, ONE measure, so blue
    pr, dn, m = _read("bassoons_p3_bar52")
    assert pr.get("own_only") and dn["step"] == m["truth_upper_step"] and dn["plain"] is False, (pr, dn)


def test_single_head_has_no_lower_to_stack_on():
    r, ub, lb, sp, m = _case("bassoons_p3_bar50")
    far = [lb[0] + 4 * sp, lb[1], lb[2] + 4 * sp, lb[3]]
    assert SU.read_pair(r, ub, far, sp)["why"] == "not_stacked"


def test_black_lower_head_is_not_a_hollow_stack():
    r, ub, lb, sp, m = _case("bassoons_p3_bar50")
    black = r.copy()
    x0, y0, x1, y1 = [int(v) for v in lb]
    black[y0:y1 + 1, x0:x1 + 1] = 0
    assert SU.read_pair(black, ub, lb, sp)["why"] == "lower_not_hollow"


def test_never_higher_never_more_than_a_step_never_as_low_as_the_head_below():
    hs = 8.0
    # ink says one step lower: one step
    assert SU.downward_step(3.0, 100.0, hs, 9, 100.0 + hs, 100.0 + hs - SU.HEAD_HALF_HEIGHT * hs)["step"] == 4
    # ink says three steps lower: not a cut-short box, nothing (never more than a step)
    assert SU.downward_step(3.0, 100.0, hs, 9, 100.0 + 3 * hs, 100.0 + 3 * hs - SU.HEAD_HALF_HEIGHT * hs)["step"] is None
    # ink says higher: nothing
    assert SU.downward_step(3.0, 100.0, hs, 9, 100.0 - 2 * hs, 100.0 - 2 * hs)["step"] is None
    # the step lower would be the head below's own step: refused
    assert SU.downward_step(3.0, 100.0, hs, 4, 100.0 + hs, 100.0 + hs - SU.HEAD_HALF_HEIGHT * hs)["step"] is None
