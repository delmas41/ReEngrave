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
                                        ("clarinets_p2_bar48", False)])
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
def test_the_chords_the_pair_cannot_right_are_not_made_worse(name):
    # Sean's step-high touching-box chords whose ink says no step lower (Clarinets p2 48, Bassoons p3 49): left where they are, never moved wrong
    # (Clarinets p2 48 is reached by the line-rim reading, put back in round 4 under the three nevers)
    pr, dn, m = _read(name)
    assert pr["why"] is None and dn["step"] is None, (name, pr, dn)
    assert int(round(m["box_position"])) != m["truth_upper_step"]


def test_never_a_second():
    pr, dn, m = _read("second_apart")
    assert pr["why"] == "not_stacked", pr


@pytest.mark.parametrize("name", ["bassoons_p3_69_fifth", "bassoons_p3_bar52"])
def test_never_across_white_paper(name):
    # Bassoons p3 69: a fifth, a bare staff line across the gap, paper between the two heads; Bassoons p3 52: a fourth with paper between. Not one
    # piece of ink: not read (reading the upper head alone, ROUND 3, was withdrawn: it moved stem-top clots and right heads on Brahms and Litolff)
    pr, dn, m = _read(name)
    assert pr["why"] == "not_joined", pr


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


# ---- ROUND 4: Sean's seven chords (2026-12-14, his words: both notes of each) and the tenor clef he named, from the REAL pixels ----------------
SD = json.load(open(os.path.join(D, "seans_seven.json")))
SR = np.load(os.path.join(D, "seans_seven.npz"))


def _seven(name):
    m = SD[name]
    h, w = m["shape"]
    r = np.where(np.unpackbits(SR[name + "__raster"], axis=1)[:, :w].astype(bool), 0, 255).astype(np.uint8)
    return r, m


def _decide(name):
    r, m = _seven(name)
    return SU.decide(r, m["upper"], m["lower"], m["half_step"], m["box_position"], int(round(m["lower_recorded"]))), m


# his answers, upper then lower, as steps from the top line (treble: F5 0, D5 2, Bb4 4; tenor, tile 7: F4 -1, D4 1)
SEVEN = [("seans_tile1_clarinets_p5_bar138", "upper"), ("seans_tile2_clarinets_p6_bar146", "pair"), ("seans_tile4_oboes_p9_bar271", "pair"),
         ("seans_tile5_oboes_p10_bar288", "pair"), ("seans_tile6_oboes_p10_bar291", "pair"), ("seans_tile7_bassoons_p11_bar323", "upper"),
         ("seans_tile8_horns_p14_bar405", "upper")]


@pytest.mark.parametrize("name,kind", SEVEN)
def test_seans_seven_upper_comes_right(name, kind):
    dec, m = _decide(name)
    assert int(round(m["box_position"])) != m["truth"][0], "control cannot fail: the box already reads his step"
    assert dec["kind"] == kind and dec["step"] == m["truth"][0], (name, dec)


@pytest.mark.parametrize("name", ["seans_tile2_clarinets_p6_bar146", "seans_tile4_oboes_p9_bar271", "seans_tile5_oboes_p10_bar288",
                                  "seans_tile6_oboes_p10_bar291"])
def test_seans_four_pairs_move_together_and_the_lower_comes_right(name):
    # the upper's new step would be a second with the head below: the lower's own ink says a step lower too, so BOTH move one step (his answer:
    # lower step = recorded + 1)
    dec, m = _decide(name)
    assert dec["kind"] == "pair" and dec["says"] is True
    assert int(round(m["lower_recorded"])) != m["truth"][1], "control cannot fail: the lower already reads his step"
    assert dec["lower_step"] + 1 == m["truth"][1], (name, dec)


@pytest.mark.parametrize("name", ["seans_tile1_clarinets_p5_bar138", "seans_tile7_bassoons_p11_bar323"])
def test_seans_other_lowers_are_not_moved(name):
    # the lower head recorded right stays: no pair move (tile 1's lower ink alone would read 0.7 of a step low: the lower is never moved alone)
    dec, m = _decide(name)
    assert dec["kind"] == "upper"
    assert int(round(m["lower_recorded"])) == m["truth"][1]


def test_the_pair_abstains_where_the_lower_ink_does_not_say_lower():
    # same real tile 2, the lower head's ink cleared of its lower half: it no longer says a step lower, so nothing moves
    r, m = _seven("seans_tile2_clarinets_p6_bar146")
    assert SU.lower_says_lower(None, 1) is False
    assert SU.lower_says_lower(1.2, 1) is False and SU.lower_says_lower(1.6, 1) is True


def test_a_head_at_the_stem_tip_is_never_moved():
    # a stem-top clot: a head box at the very tip of a stem. Built from tile 2's pixels with the pair's boxes shifted so the upper box stands at the
    # stem's far end (tip within TIP_SPACES): never moved
    r, m = _seven("seans_tile2_clarinets_p6_bar146")
    tip = SU.stem_tip(r, m["upper"], m["lower"], 2 * m["half_step"])
    assert tip is not None and tip["d_tip"] > SU.TIP_SPACES, tip
    assert SU.decide(r, m["upper"], m["lower"], m["half_step"], m["box_position"], 1)["kind"] == "pair"


def test_the_tenor_clef_boxes_are_not_moved_once_the_record_has_decided_they_are_no_notehead():
    # Sean: "3 is a tenor clef - all the others are hollow heads". The REAL pixels of p8 Bassoons bar 210: the reading on them would move the box
    # (so this control can fail); the record decided the box is claimed by the clef, and restate_pitch undoes the move
    from tools.omr.staged import consequences as C
    from tools.omr.staged import record as R
    from tools.omr.staged.record import Log, Outcome, Q, Verdict
    dec, m = _decide("seans_tile3_bassoons_p8_bar210_tenor_clef")
    assert dec["kind"] == "pair" and dec["step"] == 0 and dec["box_step"] == -1, dec
    log = Log()
    g = R.glyph(8, 0, 3, 4, 0)
    row = log.observe(g, Q.NOTEHEAD_STAFF_POSITION, 0.0, reader="geometry", frame="cell:4", detector_position_float=-0.72,
                      stacked_move_step=0, stacked_upper_candidates=[0, -1], from_stacked_upper=[1.0, 2.0])
    assert round(float(C._stacked_move_undone(log, row).value)) == 0, "no verdict yet: the move is made"
    log.record(Verdict(id=log._next_id("vrd"), subject=g, quantity=Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, outcome=Outcome.DECIDED, value=True,
                       decider="adjudicate_notehead_is_not_a_notehead", reason="claimed_by:clef", considered=(), basis=()))
    back = C._stacked_move_undone(log, row)
    assert round(float(back.value)) == -1 and "stacked_upper_candidates" not in back.detail and "stacked_move_step" not in back.detail
