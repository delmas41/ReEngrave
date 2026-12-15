"""ROADMAP 2.522 -- the yardstick counts what is printed: three known faults of the bar-truth scorer, each held by a REAL bar.

  (1) SLURS  A slur is ONE mark with two ends, counted once where it starts (2.507 round 2 landed that: `test_bar_truth_2_507_r2.py`), and is
      RIGHT only when both ends sit on his notes. 2.522 adds the last part: an end at his bar and beat on a pitch he did not print there
      is that end's own fault -- never right -- and hangs on the pitch error beneath it (Litolff Violin I bar 39: printed E5, written Eb5).
  (2) A WHOLE-BAR REST WITH NO GLYPH is placed by its CELL stamp (`rg="cell/page/system/staff/cell"`), exactly. Before it was placed only by a
      guess from its neighbours, which cannot reach a run's end, and a padded part's unstamped rest was read in its place (Litolff Clarinets
      bar 82: the file wrote a BLUE guessed whole-bar rest and the score read it as a plain Oboe rest).
  (3) A CHORD WITH ONE MEMBER UNWRITTEN pairs by pitch, nearest first (2.507 round 1: `test_bar_truth_2_507.py`, Litolff Oboes bar 45).
The controls are real bars of the 12-13 night export (`benchmarks/bar-truth-first-loss-2026-12/real_cases/`); `controls_2522.py` there runs each
against the module before this change to show it FAILS.
"""
import pathlib

import pytest

from tools.omr.staged import bar_truth as BT

DIR = pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "bar-truth-first-loss-2026-12" / "real_cases"

CASES = {
    "litolff_clarinets_82_cell_stamped_whole_rest": ("litolff", [3]),
    "litolff_violin_i_39_slur_end_on_another_note": ("litolff", [2]),
}


def check_case(mod, name):
    """The failures of one control against `mod` ([] = it holds). Shared with controls_2522.py, which runs it against the old module."""
    plate, pages = CASES[name]
    bad = []
    try:
        r = mod.score_file((DIR / (name + ".xml")).read_text(), plate, pages)
        if name == "litolff_clarinets_82_cell_stamped_whole_rest":
            rest = [i for i in r["items"] if i["where"] == "Clarinets bar 82" and i["kind"] == "rest"]
            if len(rest) != 1:
                bad.append("Clarinets bar 82 has one rest item: %d" % len(rest))
            elif rest[0]["verdict"] != "right":
                bad.append("the file wrote the whole-bar rest: %s, not right" % rest[0]["verdict"])
            elif rest[0]["flag"] != "blue":
                bad.append("the rest it wrote is a GUESS (blue), not the padded Oboe's plain one: %s" % rest[0]["flag"])
        elif name == "litolff_violin_i_39_slur_end_on_another_note":
            sl = [i for i in r["items"] if i["where"] == "Violin I bar 39" and i["kind"] == "slur"]
            p = [i for i in r["items"] if i["where"] == "Violin I bar 39" and i["kind"] == "pitch" and i["sub"] == "beat 0.5 E5"]
            if len(sl) != 1 or len(p) != 1:
                bad.append("one slur and one E5: %d, %d" % (len(sl), len(p)))
            else:
                if sl[0]["verdict"] != "wrong" or sl[0].get("lost") != "stop" or not sl[0].get("on_note"):
                    bad.append("printed on E5, written on Eb5: the stop is on another note, not right: %s %s" % (sl[0]["verdict"], sl[0].get("lost")))
                elif sl[0].get("root") != list(BT._ikey(p[0])):
                    bad.append("the slur hangs on the wrong pitch beneath it, one first loss: %s" % sl[0].get("root"))
    except (AssertionError, KeyError, TypeError) as e:
        bad.append("%s: %s" % (type(e).__name__, e))
    return bad


@pytest.mark.parametrize("name", sorted(CASES))
def test_real_case(name):
    assert check_case(BT, name) == []


def test_a_cell_stamp_is_a_place_and_a_glyph_stamp_is_not_confused_with_it():
    assert BT.cell_of_cell_rg("cell/3/1/1/17") == (3, 1, 1, 17)
    assert BT.cell_of_cell_rg("glyph/3/1/1/17/0") is None
    assert BT.cell_of_rg("cell/3/1/1/17") is None
    assert BT.cell_of_cell_rg(None) is None


def test_the_cell_stamped_bar_is_placed_not_filled():
    w = BT.read_written((DIR / "litolff_clarinets_82_cell_stamped_whole_rest.xml").read_text())
    assert w.cell_stamped == 1
    assert w.bars[(3, 1, 1, 17)]["voices"][0][0]["rest"]
    assert w.bars[(3, 1, 1, 17)]["part"] == "P3"


def test_a_slur_end_on_a_pitch_he_printed_at_that_beat_is_right_and_a_rest_says_nothing():
    chain = [dict(page=2, place=dict(system=0, staff=0, cell=0), events="C5/4 E5/4 G5/2")]
    cell = (2, 0, 0, 0)
    assert not BT._end_on_another_note(chain, dict(cell=cell, t=0.0), (0, 0.0, "C5"))
    assert BT._end_on_another_note(chain, dict(cell=cell, t=0.0), (0, 0.0, "D5"))
    assert not BT._end_on_another_note(chain, dict(cell=cell, t=0.0), (0, 0.0, None))     # a rest (or no pitch): nothing to say
    assert not BT._end_on_another_note(chain, dict(cell=cell, t=0.5), (0, 0.5, "D5"))     # a beat where his bar has no note: nothing to say


def test_the_first_loss_table_splits_marked_into_bar_blue_red():
    """The brief's table: hidden / marked / blue. `marked` stays every case Sean can see; `bar`, `blue`, `red` say how."""
    items = [dict(kind="pitch", verdict="wrong", page=1, system=0, staff=0, cell=i, sub="beat 0 C5", seen=seen, root=["pitch", 1, 0, 0, i, "beat 0 C5"],
                  loss="note one step off") for i, seen in enumerate(("hidden", "marked", "blue", "blue", "red"))]
    for i in items:
        i["root"] = list(BT._ikey(i))
    c = BT.first_losses(items)["note one step off"]
    assert (c["hidden"], c["marked"], c["bar"], c["blue"], c["red"]) == (1, 4, 1, 2, 1)
    assert "bar 1 + blue 2 + red 1" in BT.ranking_lines(items)[1]
