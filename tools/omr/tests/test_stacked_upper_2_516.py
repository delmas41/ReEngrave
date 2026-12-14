"""ROADMAP 2.516 (STAGED GATHER): two heads stacked on one stem share the ink between them; the upper is measured as a whole head.

Every control is the REAL pixels of a named case (Beethoven 5, Litolff 1870, imslp984073, page 2/3 at 600 dpi: a crop of the page raster and the two
detector boxes of the current-main read, `fixtures/stacked_upper_2_516/`), with the truth step from Sean's hand-truth bars. Each must FAIL with the
rule off: the box's own centre is a step high on the cases it must fix.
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
    return RASTER[name + "__raster"], m["upper"], m["lower"], m["space"], m["top_line"], m


def _steps(name):
    """(the box centre's step, the whole-head middle's step, the helper's answer, the case): the gather's own box step plus the distance the
    middle lies from the box centre, in half-staff-spaces."""
    r, ub, lb, sp, top, m = _case(name)
    res = SU.whole_head_middle(r, ub, lb, sp)
    box = float(m.get("box_position", 0.0))
    if res["middle"] is None:
        return int(round(box)), None, res, m
    return int(round(box)), int(round(box + (res["middle"] - (ub[1] + ub[3]) / 2.0) / (sp / 2.0))), res, m


def test_off_by_default(monkeypatch):
    monkeypatch.delenv(SU.ENV, raising=False)
    assert SU.enabled() is False
    monkeypatch.setenv(SU.ENV, "1")
    assert SU.enabled() is True


@pytest.mark.parametrize("name", ["bassoons_p3_bar50", "oboes_p3_bar53", "oboes_p3_bar55", "right_stack_p4_68"])
def test_step_high_stacks_come_right(name):
    # Sean's step-high stacks (Bassoons p3 50, Oboes p3 53 and 55) and one more the hand-truth bars call a step off (Bassoons p4 68)
    box, mid, res, m = _steps(name)
    assert box != m["truth_upper_step"], "control cannot fail: the box centre already reads the truth step"
    assert mid == m["truth_upper_step"], (name, box, mid, res)


@pytest.mark.parametrize("name", ["right_stack_p5_44", "right_stack_p4_70"])
def test_right_stack_does_not_move(name):
    box, mid, res, m = _steps(name)
    assert box == m["truth_upper_step"]
    assert mid == box, (name, box, mid)


def test_a_stack_the_rule_cannot_right_is_not_made_worse():
    # Clarinets p3 48 (Sean: a step high): the middle is still short of the truth step; it stays where the box put it, never past it
    box, mid, res, m = _steps("clarinets_p3_bar48")
    assert box != m["truth_upper_step"] and mid == box


def test_fifth_across_white_paper_is_refused():
    # Bassoons p3 (Sean's 69): a bare staff line crosses the gap between the two heads; the paper either side of it is paper
    box, mid, res, m = _steps("bassoons_p3_69_fifth")
    assert mid is None and res["why"] == "white_between", res


def test_a_second_apart_is_not_a_stack():
    box, mid, res, m = _steps("second_apart")
    assert mid is None and res["why"] == "not_stacked", res


def test_single_head_has_no_lower_to_stack_on():
    # the upper box of a real stack against a box far to the right on the same page: no shared column
    r, ub, lb, sp, top, m = _case("bassoons_p3_bar50")
    far = [lb[0] + 4 * sp, lb[1], lb[2] + 4 * sp, lb[3]]
    assert SU.whole_head_middle(r, ub, far, sp)["why"] == "not_stacked"


def test_lower_head_never_moved_and_boxes_touching_refused():
    # the lower head is not a subject of the helper: only the upper box is carried; touching boxes (no ink between) are refused
    r, ub, lb, sp, top, m = _case("bassoons_p3_bar50")
    touching = [ub[0], ub[3] - 3.0, ub[2], ub[3] + (lb[3] - lb[1])]
    assert SU.whole_head_middle(r, ub, touching, sp)["why"] in ("boxes_touch", "lower_not_hollow", "not_head_sized")
    res = SU.whole_head_middle(r, ub, lb, sp)
    assert res["middle"] == pytest.approx((ub[1] + lb[1]) / 2.0)   # middle of the upper head: its top to the lower head's top


def test_black_lower_head_is_not_a_hollow_stack():
    r, ub, lb, sp, top, m = _case("bassoons_p3_bar50")
    black = r.copy()
    x0, y0, x1, y1 = [int(v) for v in lb]
    black[y0:y1 + 1, x0:x1 + 1] = 0
    assert SU.whole_head_middle(black, ub, lb, sp)["why"] == "lower_not_hollow"
