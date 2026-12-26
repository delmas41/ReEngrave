"""ROADMAP 2.419 (STAGED GATHER `beam_ink.read_end` / `_column_stack`, behind 2.402's flag `OMR_BEAMS_READ_ON_THE_PAGE`, built OFF, now default ON).
A BEAM IS TOLD FROM A STAFF LINE BY ITS THICKNESS, ITS LENGTH AND ITS STEMS (Sean 2026-12-10).

Controls are REAL marks (CLAUDE rule 7), `fixtures/beam_ink_2_419/` (`benchmarks/beams-on-the-page-2026-12/dev/make_fixture_2419.py`):
  * the tips of the beamed eighths the 2.402 r8 read wrote QUARTERS (OFF wrote them eighths; the print shows each under one beam -- the lane's crops),
    with r8's own reading of each tip from the kept record (`no_band_at_tip`, certain 0): each control fails on the r8 reader;
  * a staff line the eraser left whole on the canvas (Litolff p4, 4 px, two stems hang from it): never a beam, even with stems front and back.
Sean's judged beam counts (`fixtures/beam_ink_2_402`) are replayed with the stroke's length given (the stem rule on), never read wrong.
No record, no gather, no PDF."""
from __future__ import annotations

import json
import pathlib
from unittest import mock

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI

HERE = pathlib.Path(__file__).parent / "fixtures" / "beam_ink_2_419"
DOC = json.loads((HERE / "controls.json").read_text())
CROPS = np.load(HERE / "crops.npz")
TIPS = {t["cell"]: t for t in DOC["r8_quarters"]}


def _arr(name, w):
    return np.unpackbits(CROPS[name], axis=1)[:, :w].astype(bool)


def read(t, length=True):
    h, w = t["shape"]
    ink, raw, let = _arr(t["crop"], w), _arr(t["crop"] + "_raw", w), _arr(t["crop"] + "_letters", w)
    pm = t["page_measure"]
    page = BI.prepare(ink, t["sp"], claimed=let, raw=raw, t=pm["t"], letters=let)
    page.t, page.p = pm["t"], pm["p"]
    return BI.read_end(page, t["stem_x"][0], t["stem_x"][1], t["end_y"], t["end"], length_px=t["length_px"] if length else None)


def r8_reader(t):
    """The same tip read by the r8 reader: no stem rule (2.419's inward reach, 2.407 r4's stem-own-stroke end), no thickness-beside-a-line rule."""
    with mock.patch.object(BI, "_beam_short_of_end", lambda *a, **k: None), mock.patch.object(BI, "_thicker_than_line", lambda *a, **k: None), \
            mock.patch.object(BI, "_own_end", lambda *a, **k: None):
        return read(t)


def test_the_fixture_is_whole():
    assert len(TIPS) == 6 and sum(len(t["notes"]) for t in TIPS.values()) == 8
    assert all((t["r8"]["state"], t["r8"]["certain"], t["r8"]["why"]) == ("read", 0, "no_band_at_tip") for t in TIPS.values())


@pytest.mark.parametrize("cell", sorted(TIPS))
def test_the_r8_reader_reads_no_beam_here(cell):
    """The control can fail: on these real pixels the r8 reader says no beam (as the kept record does) -- a beamed eighth written a quarter."""
    r = r8_reader(TIPS[cell])
    assert (r["state"], r["certain"], r["possible"]) == ("read", 0, 0), (cell, r)


STEM_RUNS_INTO_A_MARK = ["2/0/1/1", "2/1/9/4", "16/1/2/2"]


@pytest.mark.parametrize("cell", STEM_RUNS_INTO_A_MARK)
def test_a_stem_ends_at_its_beams_edge_not_in_the_letter_under_it(cell):
    """STEMS: the stroke runs on past its beam into a dynamic printed touching the beam; a stem ends at its beam's outer edge, where the beam has stems
    joined front and back: one beam, read. Without the stroke's length (the rule not asked) the same pixels read no beam."""
    t = TIPS[cell]
    r = read(t)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (cell, r["L"], r["R"])
    # 2.407 r4: the stem's own stroke finds the same edge where its body can be measured (2/1/9/4); 2.419's inward reach where it cannot
    past = r.get("short_of_end_sp") or r.get("own_end_sp")
    assert past is not None and 0.3 <= past <= BI.INTO_A_MARK_SPACES
    assert read(t, length=False)["certain"] == 0


def test_a_beam_lying_on_a_line_is_thicker_than_the_line():
    """THICKNESS: Litolff 16/0/6/2, a beam lying on the second line, 8-9 px with the line inside it -- thinner than the page's beam (10 px) but twice the
    line (4 px), with stems front and back: one beam, read. With the cut back at the page's beam (r8) it reads none."""
    t = TIPS["16/0/6/2"]
    r = read(t)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (r["L"], r["R"])
    assert r.get("short_of_end_sp") is None


@pytest.mark.parametrize("cell", ["2/1/9/5", "16/1/1/2"])
def test_a_beam_the_letters_cut_is_never_read_no_beam(cell):
    """Where a letter claim cuts the beam (2/1/9/5: the "sf" area holds the sloped beam's top rows) or an "ff" merges with it (16/1/1/2: line + beam +
    letter top one 17 px run), the reader cannot tell one beam from none or two: it narrows (rule 8), never answers "no beam"."""
    r = read(TIPS[cell])
    assert r["state"] == "narrowed" and r["possible"] >= 1, (cell, r)
    assert r["certain"] <= 1 <= r["possible"]


def _line_page(share=None):
    ln = DOC["line"]
    h, w = ln["shape"]
    page = BI.prepare(_arr(ln["crop"], w), ln["sp"], raw=_arr(ln["crop"] + "_raw", w), t=ln["page_measure"]["t"])
    page.t, page.p = ln["page_measure"]["t"], ln["page_measure"]["p"]
    return ln, page


def test_a_staff_line_is_never_a_beam_even_with_stems_front_and_back():
    """THICKNESS, the never: the staff line the eraser left whole (Litolff p4) has stems hanging from it at two places -- stems front and back -- but it
    is no thicker than a line: a stem end standing on it carries no beam. With the cut lowered to the line's own thickness the line is counted (the
    control can fail)."""
    ln, page = _line_page()
    lab = int(page.labels[ln["line_top"] + 1, int(ln["stems_x"][0]) + 8])
    assert lab > 0 and BI.stems_front_and_back(page, lab, 1)
    assert page.line_px == pytest.approx(4.5, abs=1.0)

    def line_levels(page):
        """The stack levels at the line (its outer edge at the tip): a level there is the line counted as a beam (a head a half space below the line
        is another matter: it joins one stem)."""
        out = []
        for sx in ln["stems_x"]:
            r = BI.read_end(page, sx - 1.5, sx + 1.5, ln["line_top"], "top", length_px=4 * ln["sp"])
            out += [run for s in ("L", "R") for run in (r[s].get("runs") or ()) if run[0] < 0.35]
        return out
    assert line_levels(page) == []
    with mock.patch.object(BI, "LINE_TO_BEAM_SHARE", 0.0):
        assert line_levels(_line_page()[1]) != []


# ───────────────────────────── Sean's judged beams, with the stem rule asked ─────────────────────────────

J = pathlib.Path(__file__).parent / "fixtures" / "beam_ink_2_402"
JC = {c["key"]: c for c in json.loads((J / "controls.json").read_text())["controls"]}
JCROPS = np.load(J / "crops.npz")
NO_BEAM_AT_THIS_TIP = {"glyph/13/0/0/8/12"}


def _judged(key, length_sp):
    c = JC[key]
    h, w = c["shape"]
    ink = np.unpackbits(JCROPS[c["crop"]], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(JCROPS[c["crop"] + "_raw"], axis=1)[:, :w].astype(bool)
    letters = None
    if c["crop"] + "_letters" in JCROPS.files:
        letters = np.unpackbits(JCROPS[c["crop"] + "_letters"], axis=1)[:, :w].astype(bool)
    page = BI.prepare(ink, c["sp"], claimed=letters, raw=raw, t=c["page_measure"]["t"], letters=letters)
    page.t, page.p = c["page_measure"]["t"], c["page_measure"]["p"]
    return BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"], length_px=length_sp * c["sp"])


@pytest.mark.parametrize("key", sorted(k for k, c in JC.items() if c["truth"] is not None))
def test_no_judged_count_is_read_wrong_with_the_stem_rule(key):
    """Every judged (or print-settled) count of 2.402's fixture, the stem rule asked with a long stroke (the reach cap governs): a count READ is the truth;
    a narrowed one holds it. Includes the plain quarters whose stems run into an "sf" (truth 0): no beam stands short of their end."""
    c = JC[key]
    truth = 0 if key in NO_BEAM_AT_THIS_TIP else c["truth"]
    r = _judged(key, 8.0)
    if r["state"] == "read":
        assert r["certain"] == truth, (key, c["who"], r)
    else:
        assert r["certain"] <= truth <= r["possible"], (key, c["who"], r)
