"""ROADMAP 2.407 r4 (STAGED GATHER, `beam_ink._own_end` in `beam_ink.read_end`, under `OMR_BEAMS_READ_ON_THE_PAGE`). A STEM'S END IS FOUND ON THE STEM'S OWN INK.

The rule (Sean 2026-11-18, join and separate by ink, never by box; Sean 2026-12-10, stems at the edge of a beam's own thickness): a stem is a straight vertical stroke of
its own width; its end is where that stroke ends, and a beam it meets there, at the beam's edge, is its beam. Ink that runs on past the beam wider than the stem or off its
line (a letter's stroke) is another mark's.

Controls are REAL (CLAUDE rule 7), `fixtures/stem_own_end_2_407r4/` (`benchmarks/beams-on-the-page-2026-12/dev/make_fixture_2407r4.py`): crops of the Litolff page render
and canvas round stem ends, the letter ink the r3 ON read's dynamic claims saved, each stem's stroke geometry, and the r3 ON record's reading there.
  * 13/1/1/8 and 13/1/8/8 -- r3's four lost eighths (the middle stem of a 3-note group; the stroke runs on into the "ff" hung under the beam): the walk follows the letter and
    reads "no beam" with the change off, one beam with it on;
  * 13/1/4/8 -- the same on an up stem (an "ff" printed on its beam): the agent's look at the print, not judged;
  * L13 (Sean's eighth 13/1/8/8/2) -- a guard: one beam either way;
  * 16/1/1/2 -- an r8-lost eighth: with 2.419's inward reach taken away, the stem's own stroke alone finds its beam;
  * four plain stems whose end must not move: the two other stems of the 13/1/1/8 group (their beam, nothing past it), and two up stems a looser walk moved 2.6-2.8 sp
    (a staff line's remnant, a fillet where a band meets the stem): a row or two of edge noise is not a letter. 13/0/5/3 can fail: with two rows enough, it moves.
No record, no gather, no PDF."""
from __future__ import annotations

import json
import pathlib
from unittest import mock

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI

HERE = pathlib.Path(__file__).parent / "fixtures" / "stem_own_end_2_407r4"
DOC = json.loads((HERE / "controls.json").read_text())
CROPS = np.load(HERE / "crops.npz")
CASES = {c["name"]: c for c in DOC["cases"]}
LOST = ["ff_under_13_1_1_8", "ff_under_13_1_8_8", "ff_over_13_1_4_8"]
PLAIN = [n for n, c in CASES.items() if c["truth"] is None]


def _arr(c, k):
    h, w = c["shape"]
    return np.unpackbits(CROPS[c["name"] + k], axis=1)[:, :w].astype(bool)


def read(c, own=True, reach=True):
    canvas, raw, let = _arr(c, "_ink"), _arr(c, "_raw"), _arr(c, "_let")
    pm = c["page_measure"]
    page = BI.prepare(canvas, c["sp"], claimed=let, raw=raw, t=pm["t"], letters=let)
    page.t, page.p = pm["t"], pm["p"]
    patches = []
    if not own:
        patches.append(mock.patch.object(BI, "_own_end", lambda *a, **k: None))
    if not reach:
        patches.append(mock.patch.object(BI, "_beam_short_of_end", lambda *a, **k: None))
    for p in patches:
        p.start()
    try:
        return BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"], length_px=c["length_px"])
    finally:
        for p in patches:
            p.stop()


def _beams(r):
    return r["state"], r["certain"], r["possible"]


@pytest.mark.parametrize("name", sorted(CASES))
def test_the_crop_reads_as_the_record_did_with_the_change_off(name):
    """The crop stands for the page: with the change off it reads what the r3 ON record filed at this end (count and tip)."""
    c = CASES[name]
    r = read(c, own=False)
    rec = c["r3_record"]
    assert _beams(r) == (rec["state"], rec["certain"], rec["possible"])
    assert abs(int(r["tip_y"]) - int(rec["tip_y"])) <= 1


@pytest.mark.parametrize("name", LOST)
def test_off_the_walk_follows_the_letter(name):
    """The control can fail: with the change off the tip walk runs on into the letter's ink, past the beam, and reads no beam."""
    r = read(CASES[name], own=False)
    assert _beams(r) == ("read", 0, 0) and r["why"] == "no_band_at_tip"


@pytest.mark.parametrize("name", LOST)
def test_on_the_stem_ends_at_its_beam(name):
    c = CASES[name]
    off, on = read(c, own=False), read(c)
    assert _beams(on) == ("read", c["truth"], c["truth"])
    # the end is the beam's outer edge: inward of where the walk followed the letter, by less than the stroke ran past it
    assert (off["tip_y"] - on["tip_y"]) * (1 if c["end"] == "bottom" else -1) > 0.5 * c["sp"]


def test_seans_eighth_l13_is_kept():
    """Guard (Sean's L11 eighth 13/1/8/8/2): one beam with the change off and on, at the same tip (its stroke ends at its beam)."""
    c = CASES["L13_13_1_8_8"]
    off, on = read(c, own=False), read(c)
    assert _beams(off) == _beams(on) == ("read", 1, 1)
    assert off["tip_y"] == on["tip_y"]


def test_r8_lost_eighth_is_read_by_the_stems_own_stroke():
    """16/1/1/2: 2.419's inward reach read it; with the reach taken away the old walk reads no beam (the control can fail), and the stem's own stroke reads the one beam at
    the same tip the reach found."""
    c = CASES["r8_ff_under_16_1_1_2"]
    assert _beams(read(c, own=False, reach=False)) != ("read", 1, 1)
    alone, both = read(c, own=True, reach=False), read(c, own=False, reach=True)
    assert _beams(alone) == _beams(both) == ("read", 1, 1)
    assert abs(int(alone["tip_y"]) - int(both["tip_y"])) <= 1


@pytest.mark.parametrize("name", PLAIN)
def test_a_plain_stem_end_does_not_move(name):
    c = CASES[name]
    off, on = read(c, own=False), read(c)
    assert on["tip_y"] == off["tip_y"] and _beams(on) == _beams(off)


@pytest.mark.parametrize("name", ["plain_13_0_5_3"])
def test_the_plain_control_can_fail(name):
    """With a row or two of ink past the band enough to call it another mark's (the fillet where the band meets the stem), this stem end moves: the control can fail."""
    c = CASES[name]
    off = read(c, own=False)
    with mock.patch.object(BI, "OWN_LEAVES_SPACES", 0.0):
        loose = read(c)
    assert loose["tip_y"] != off["tip_y"]
