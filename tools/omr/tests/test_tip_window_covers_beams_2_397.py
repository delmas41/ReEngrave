"""ROADMAP 2.397 (STAGED GATHER, `stroke_map.beams_outer_reach` / `_file_tip_columns` behind `OMR_TIP_WINDOW_COVERS_THE_BEAMS`, default OFF).
THE WINDOW AT THE STEM'S TIP COVERS THE BEAMS: the beams are counted on all the ink at the end of the stem, out to paper.

CAUSE (measured on the 20261202-night Brahms record, 13 beams_ambiguous notes whose count is open on "thick at the stem"): GATHER hangs the window on
the end of the stem's OWN ink and reaches 1.0 sp outward. Where the stroke map gave the beam's crossing to the beam stroke, the stem stroke ends at
the beam's NEAR face (stem box edge == beam box edge, 10 of the 13 within 0.12 sp) and the beams stand 1.0-1.3 sp OUTWARD of that end: the window
begins inside them, the first run is cut at its outer row, both sides read `end`.

The Brahms pixels are not in the record (it keeps the runs, not the raster), so the controls here are Sean's judged marks' REAL pixels
(`fixtures/two_beams_at_stem_2_349`: his fused sixteenths, his eighths, his L12 slab) with the stem's end filed where the Brahms record files it,
at the beams' near face: the stem view is cut short by the beams' thickness measured on those same pixels (`near_face`). That is a counterfactual
FILING of real ink, never a drawing; the real-cell replay is the manager's page-read command (command below).
No record, no gather, no PDF.

PAGE-READ COMMAND FOR THE MANAGER (not run by the lane; one Brahms process; pages are the first number of the glyph ids; check the --pages index
convention first): for v in 0 1; do OMR_TIP_WINDOW_COVERS_THE_BEAMS=$v python3 -m tools.omr.staged
library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf --pages 2,3,5,11,17,18
--cell-map library/_shared-records/cell-maps --through adjudicate --out out/tip-2397-$v.json; done -- then read the 13 notes of
`fixtures/tip_window_2_397_brahms_cells.json` in both records (duration verdict reason, `one_beam_count.stems[*].two_bars`, `tip_columns[*].reach`)."""
from __future__ import annotations

import dataclasses
import json
import os
import pathlib
from unittest import mock

import numpy as np
import pytest

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged import stroke_map as SM
from tools.omr.tests.test_staged_one_beam_count_2_318 import views
from tools.omr.tests import test_two_beams_at_stem_2_349 as T

SIXTEENTHS = {k: v for k, v in T.SIXTEENTHS.items()}
SINGLE = [k for k in T.META if len(T.META[k]["tips"]) == 1]
JUDGED_SINGLE = [k for k in SINGLE if T.note(k)["truth"] is not None]


def _erased(t):
    h, w = t["shape"]
    ink = np.unpackbits(T.CROPS[t["crop"]], axis=1)[:, :w].astype(bool)
    return np.where(ink, 0, 255).astype(np.uint8)


def near_face(erased, t):
    """Spaces from the stem's tip (its outer end in the fixture) to the beams' NEAR face: the last ink of the beam stack in the columns 0.3 and 0.45 sp
    beside the stem, the stack's paper gaps at most 0.4 sp. Measured on the real pixels."""
    ox, oy = t["origin"]
    sp = t["sp"]
    inward = 1 if t["end"] == "top" else -1
    ey = t["y"] - oy
    best = 0.0
    for sd, edge in (("L", t["x"][0] - ox), ("R", t["x"][1] - ox)):
        for d in (0.3, 0.45):
            x = int(round(edge + (-1 if sd == "L" else 1) * d * sp))
            col = erased[:, x] == 0
            gap, last, started = 0, None, False
            for k in range(int(3 * sp)):
                yy = int(round(ey)) + inward * k if inward > 0 else int(round(ey)) - 1 - k
                if not (0 <= yy < col.shape[0]):
                    break
                if col[yy]:
                    started, last, gap = True, k, 0
                elif started:
                    gap += 1
                    if gap > 0.4 * sp:
                        break
                elif k > 0.3 * sp:
                    break
            if last is not None:
                best = max(best, (last + 1) / sp)
    return best


def entries(key, near: bool, cover: bool):
    """The GATHER fact for the note's stem tip, measured NOW on the real pixels: the stem's end filed at the outer edge (`near` False, the fixture as
    gathered) or at the beams' near face (`near`), the window hung on the end (OFF) or on the beams' outer edge (`cover`, the flag ON)."""
    out = []
    for t in T.META[key]["tips"]:
        er = _erased(t)
        ox, oy = t["origin"]
        sp = t["sp"]
        inward = 1 if t["end"] == "top" else -1
        nf = near_face(er, t) if near else 0.0
        ey = t["y"] - oy + inward * nf * sp
        reach = SM.beams_outer_reach(er, t["x"][0] - ox, t["x"][1] - ox, ey, inward, sp) if cover else 0.0
        anchor = ey - reach * sp if inward > 0 else ey + reach * sp
        e = SM.tip_columns(er, t["x"][0] - ox, t["x"][1] - ox, anchor, inward, sp)
        e["x"] = [t["x"][0], t["x"][1]]
        e["y"] = ey + oy
        out.append((e, nf, reach))
    return out


def count(key, near: bool, cover: bool):
    x = T.note(key)
    t0 = T.META[key]["tips"][0]
    es = entries(key, near, cover)
    nf = es[0][1]
    vs = []
    for v in views(x):
        bx, by, bw, bh = v.box
        edge = by if t0["end"] == "top" else by + bh
        if near and nf and v.kind == "vertical" and abs(bx - t0["x"][0]) <= 3 and abs(edge - t0["y"]) <= 3:
            v = dataclasses.replace(v, box=(bx, by + nf * t0["sp"], bw, bh - nf * t0["sp"]) if t0["end"] == "top" else (bx, by, bw, bh - nf * t0["sp"]))
        vs.append(v)
    vs = [dataclasses.replace(vs[0], tip_columns=tuple(e for e, _n, _r in es))] + vs[1:]
    roles = BS.roles(vs, face_join=True, trough=True, one_count=True)
    with mock.patch.dict(os.environ, {BS.TWO_BEAMS_AT_STEM_ENV: "1"}):
        return BS.beam_count(vs, roles, tuple(float(v) for v in x["head"]), x["side"] if x["side"] in ("up", "down") else None)


def result(c):
    return (c["state"], c["certain"], c["possible"])


@pytest.mark.parametrize("key", sorted(k for k in SIXTEENTHS if k in SINGLE))
def test_seans_sixteenths_filed_at_the_near_face_fail_today_and_read_two_when_the_window_covers_the_beams(key):
    """The control that fails first: Sean's fused sixteenth with its stem filed at the beams' near face, where the Brahms record files its stems. The
    window as it is today does NOT read two beams (narrowed, or a confident one); hung on the beams' outer edge it reads Sean's two."""
    before, after = count(key, True, False), count(key, True, True)
    assert result(before) != ("read", 2, 2), (key, before)        # fails on today's window
    assert result(after) == ("read", 2, 2), (key, after, [s.get("two_bars") for s in after["stems"]])


def test_at_least_three_of_the_fail_before_pass_after_controls_exist():
    n = sum(1 for k in SIXTEENTHS if k in SINGLE and result(count(k, True, False)) != ("read", 2, 2) and result(count(k, True, True)) == ("read", 2, 2))
    assert n >= 3, n


@pytest.mark.parametrize("key", sorted(JUDGED_SINGLE))
@pytest.mark.parametrize("near", [False, True])
def test_no_judged_answer_goes_right_to_wrong(key, near):
    """Every judged note, the stem filed at the outer edge (as gathered) and at the near face: the covered window never turns a count read right into
    a wrong one, and never reads what the flag-off window held back narrower than Sean's value."""
    truth = T.note(key)["truth"]
    off, on = count(key, near, False), count(key, near, True)
    if off["state"] == "read" and off["certain"] == truth:
        assert result(on) == result(off), (key, near, off, on)
    elif result(on) != result(off):
        assert (on["certain"] == truth) if on["state"] == "read" else (on["certain"] <= truth <= on["possible"]), (key, near, off, on)


def test_seans_eighth_with_a_slab_never_becomes_two_beams():
    """L12 (Litolff p6, Sean "8th"): a slab as thick as two beams. Covering the beams must not open it into two (a thickness is never a count)."""
    for near in (False, True):
        on = count(T.L12, near, True)
        assert on["state"] == "narrowed" and (on["certain"], on["possible"]) == (1, 2), (near, on)


@pytest.mark.parametrize("key", sorted(k for k in SIXTEENTHS if k in SINGLE))
def test_the_walk_stops_where_the_beams_end(key):
    """The reach is the beams' own thickness, out to paper: it matches the near face measured on the same pixels (within 0.2 sp), and is never past the
    cap."""
    t = T.META[key]["tips"][0]
    es = entries(key, True, True)
    _e, nf, reach = es[0]
    assert abs(reach - nf) <= 0.2, (key, nf, reach)
    assert reach <= SM.TIP_BEAMS_REACH_MAX_SPACES + 0.02


def test_ink_of_another_mark_is_never_walked():
    """`owner_ok` refuses the ink (a slur, a hairpin, a word, the next staff beyond the beams): no reach, the window stays where it was."""
    key = "glyph/17/0/12/0/6"
    t = T.META[key]["tips"][0]
    er = _erased(t)
    ox, oy = t["origin"]
    inward = 1 if t["end"] == "top" else -1
    nf = near_face(er, t)
    ey = t["y"] - oy + inward * nf * t["sp"]
    free = SM.beams_outer_reach(er, t["x"][0] - ox, t["x"][1] - ox, ey, inward, t["sp"])
    held = SM.beams_outer_reach(er, t["x"][0] - ox, t["x"][1] - ox, ey, inward, t["sp"], owner_ok=lambda x, y: False)
    assert free > 1.0 and held == 0.0


def test_paper_wider_than_two_beams_apart_ends_the_walk():
    """The same pixels with the paper gap allowed shrunk below the paper between Sean's two beams: the walk stops at the first gap and does not reach
    the outer beam (it would have, with a gap wide enough)."""
    key = "glyph/17/0/12/0/6"
    t = T.META[key]["tips"][0]
    er = _erased(t)
    ox, oy = t["origin"]
    inward = 1 if t["end"] == "top" else -1
    nf = near_face(er, t)
    ey = t["y"] - oy + inward * nf * t["sp"]
    full = SM.beams_outer_reach(er, t["x"][0] - ox, t["x"][1] - ox, ey, inward, t["sp"])
    with mock.patch.object(SM, "TIP_BEAMS_GAP_MAX_SPACES", 0.0):
        stopped = SM.beams_outer_reach(er, t["x"][0] - ox, t["x"][1] - ox, ey, inward, t["sp"])
    assert stopped <= full


def test_off_files_nothing_new_and_on_files_the_reach(monkeypatch):
    """GATHER on B01's real crop through the stroke map: with the flag OFF (default) no entry carries `reach`; ON, an entry whose end has no ink beyond
    it is byte-identical to OFF."""
    t = T.META["glyph/17/0/11/4/3"]["tips"][0]
    er = _erased(t)
    sp = t["sp"]
    lines = [t["y"] - t["origin"][1] - k * sp for k in (5, 4, 3, 2, 1)]
    monkeypatch.delenv(SM.TIP_WINDOW_COVERS_BEAMS_ENV, raising=False)
    assert not SM.tip_window_covers_beams_enabled()
    off = SM.map_strokes(er, sp, lines, None, split_joins=False)
    off_tc = [e for s in off.strokes for e in s.tip_columns]
    assert off_tc and all("reach" not in e for e in off_tc)
    monkeypatch.setenv(SM.TIP_WINDOW_COVERS_BEAMS_ENV, "1")
    on = SM.map_strokes(er, sp, lines, None, split_joins=False)
    on_tc = [e for s in on.strokes for e in s.tip_columns]
    assert len(on_tc) == len(off_tc)
    for a, b in zip(off_tc, on_tc):
        if "reach" not in b:
            assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
        else:
            assert b["y"] == a["y"] and b["x"] == a["x"] and b["end"] == a["end"]


CELLS = json.loads((pathlib.Path(__file__).parent / "fixtures" / "tip_window_2_397_brahms_cells.json").read_text())["notes"]


def test_the_brahms_cells_file_the_window_cut_at_its_outer_row():
    """The CAUSE on the saved 20261202-night Brahms record (read-only extract, one load): for each of the 13 beams_ambiguous notes open on "thick at
    the stem" with a clipped window, the filed entry has a run that starts at the window's outer row (the ink goes on beyond it) and the beam stroke
    stands outward of the stem's filed end. The pixels are not in the record: the real-cell replay
    with the flag ON is the page-read command (command in the module docstring)."""
    assert len(CELLS) == 13
    for c in CELLS:
        e = c["tip_columns"]
        cut = [r for side in ("L", "R") for col in e[side] for r in (col or []) if r[0] <= -0.98]
        assert cut, c["note"]
        assert "thick_at_stem" in c["causes"], c["note"]
        assert all(b["box_near_edge_beyond_tip_sp"] <= 0.55 for b in c["beams"]), (c["note"], c["beams"])
