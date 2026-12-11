"""ROADMAP 2.407 r5 (STAGED GATHER, `beam_ink._own_end` in `beam_ink.read_end`, under `OMR_BEAMS_READ_ON_THE_PAGE`). PAST A BEAM A STEM CROSSES NO PAPER.

The rule (Sean 2026-11-18, join and separate by ink, never by box; Sean 2026-12-10, stems at the edge of a beam's own thickness): a stem ends where its stroke
ends or at the edge of the beam it meets. Between the levels of its own stack the stem's stroke fills the gap, so paper on the stem's own line just past a
beam is where the stem ended: what stands beyond that paper -- a letter printed a hair off the beam, or a letter fused into the beam's band further along --
is another mark's, and the stem's end is the beam's edge. Only the stem's own stroke going on across a break in the scan is still the stem. Never: a stem's
end taken across paper into another mark; a stem end moved where nothing stands past the beam; a line narrower than a stem (a barline the canvas carved)
read as one.

Controls are REAL (CLAUDE rule 7), `fixtures/no_paper_past_the_beam_2_407r5/` (`benchmarks/beams-on-the-page-2026-12/dev/make_fixture_2407r5.py`): crops of
the Litolff page render and canvas round stem ends, the letter ink the r4 ON read's dynamic claims saved, each stem's stroke geometry, the r4 ON record's
reading there.
  * 2/0/1/5 -- r4's lost beamed group (three eighths written flagged): the middle down stem's walk crossed two rows of paper into an ff's hook and read a
    one-stem band (0..2), so the head's two stems disagreed and the export broke the group; its two neighbours read the beam either way;
  * 2/0/3/1/0 -- Sean's judged Eighth (r4: right -> narrowed): the walk crossed paper into a p's bowl over the beam and read it as the stack's next level;
  * 13/1/4/5 -- one beam on a staff line with a p fused into the beam's band past the stem (the agent's look at the print);
  * kept: a sloped beam's edge whose two beams stay read (13/0/1/3), a reading open between one and two that stays open (13/0/1/1), and the cell's
    left-edge stroke (a barline carved to a pixel) whose end never moves -- it moves without the stem-width guard (the control can fail).
With the rule off the walk is r4's exactly (checked on every stem end of Litolff pp2/13/16: 12,116 ends, none differ). No record, no gather, no PDF."""
from __future__ import annotations

import json
import pathlib
from unittest import mock

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI

HERE = pathlib.Path(__file__).parent / "fixtures" / "no_paper_past_the_beam_2_407r5"
DOC = json.loads((HERE / "controls.json").read_text())
CROPS = np.load(HERE / "crops.npz")
CASES = {c["name"]: c for c in DOC["cases"]}
FIXED = ["group_2_0_1_5_mid", "judged_2_0_3_1_0", "p_fused_13_1_4_5"]
KEPT = ["group_2_0_1_5_left", "group_2_0_1_5_right", "keep_13_0_1_3", "keep_narrowed_13_0_1_1", "barline_2_0_8_4"]


def _arr(c, k):
    h, w = c["shape"]
    return np.unpackbits(CROPS[c["name"] + k], axis=1)[:, :w].astype(bool)


def read(c, rule=True, **patch):
    canvas, raw, let = _arr(c, "_ink"), _arr(c, "_raw"), _arr(c, "_let")
    pm = c["page_measure"]
    page = BI.prepare(canvas, c["sp"], claimed=let, raw=raw, t=pm["t"], letters=let)
    page.t, page.p = pm["t"], pm["p"]
    with mock.patch.object(BI, "OWN_NO_PAPER_PAST_THE_BEAM", rule), \
            mock.patch.multiple(BI, **patch) if patch else mock.patch.object(BI, "OWN_NO_PAPER_PAST_THE_BEAM", rule):
        return BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"], length_px=c["length_px"])


def _beams(r):
    return r["state"], r["certain"], r["possible"]


def test_the_fixture_is_whole():
    assert sorted(CASES) == sorted(FIXED + KEPT)


@pytest.mark.parametrize("name", sorted(CASES))
def test_the_crop_reads_as_the_record_did_with_the_rule_off(name):
    """The crop stands for the page: with the rule off it reads what the r4 ON record filed at this end (its count, and its tip where the crop holds it)."""
    c = CASES[name]
    r, rec = read(c, rule=False), c["r4_record"]
    assert _beams(r) == (rec["state"], rec["certain"], rec["possible"])
    if rec["tip_y"] > 0:
        assert abs(int(r["tip_y"]) - int(rec["tip_y"])) <= 1


@pytest.mark.parametrize("name", FIXED)
def test_off_the_walk_crosses_paper_into_another_mark(name):
    """The control can fail: with the rule off the walk runs on across paper past the beam and reads what is not one beam."""
    c = CASES[name]
    assert _beams(read(c, rule=False)) != ("read", c["truth"], c["truth"])


@pytest.mark.parametrize("name", FIXED)
def test_on_the_stem_ends_at_its_beam(name):
    c = CASES[name]
    off, on = read(c, rule=False), read(c)
    assert _beams(on) == ("read", c["truth"], c["truth"]), on
    # the end is the beam's outer edge: inward of where the walk crossed the paper
    assert (off["tip_y"] - on["tip_y"]) * (1 if c["end"] == "bottom" else -1) > 0


def test_the_2_0_1_5_group_reads_one_beam_at_every_stem():
    """r4's lost group: the three down stems read the one beam the print shows (r4: the middle stem's doubt broke the group at export)."""
    assert [_beams(read(CASES[n])) for n in ("group_2_0_1_5_left", "group_2_0_1_5_mid", "group_2_0_1_5_right")] == [("read", 1, 1)] * 3
    assert _beams(read(CASES["group_2_0_1_5_mid"], rule=False)) == ("narrowed", 0, 2)


@pytest.mark.parametrize("name", KEPT)
def test_a_kept_reading_stays(name):
    c = CASES[name]
    off, on = read(c, rule=False), read(c)
    assert _beams(on) == _beams(off)
    if c["truth"] is not None:
        assert _beams(on) == ("read", c["truth"], c["truth"])
    # a tip moves at most along its own beam's edge (a sloped beam: the edge at the stem's own columns), never across a level
    assert abs(int(on["tip_y"]) - int(off["tip_y"])) <= 0.5 * c["sp"]


def test_the_open_reading_stays_open():
    on = read(CASES["keep_narrowed_13_0_1_1"])
    assert on["state"] == "narrowed" and on["certain"] < on["possible"]


def test_the_barline_guard_can_fail():
    """Without the stem-width guard the cell's left-edge stroke (a barline carved to one pixel) is walked as a stem: its end moves to a beam it crosses."""
    c = CASES["barline_2_0_8_4"]
    off = read(c, rule=False)
    loose = read(c, OWN_STEM_MIN_WIDTH_SPACES=0.0)
    assert loose["tip_y"] != off["tip_y"]
    assert read(c)["tip_y"] == off["tip_y"]
