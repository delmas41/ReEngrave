"""ROADMAP 2.402 (STAGED GATHER `beam_ink.gather_beam_ink` / `read_end`, ADJUDICATE `beam_ink.join_count` from `rhythm._one_beam_count`; flag
`OMR_BEAMS_READ_ON_THE_PAGE`, built OFF). BEAMS ARE READ ONCE ON THE PAGE, FROM THEIR INK.

Controls are REAL (CLAUDE rule 7): `fixtures/beam_ink_2_402/` holds crops of the real page canvases -- the raster the page stroke map is built on
(master cell map, staff-erased bands, barline columns carved) -- around each control stem, 9 sp either side and 6 sp above and below its end, with the
page's own beam thickness and pitch measured on the WHOLE page (`page_measure`). Who says what each is:
  * Sean's judged beam counts (the 2.317 / 2.318 tiles L01-L12, B01-B12 and the other judged notes there; Brahms p0 2.78 tile 5): truth 1 or 2;
  * the two eighths over a hairpin, Brahms p18 cell 1/11/5 (`glyph/18/1/11/5/1`, `/13`): one beam over three eighths on the print; 2.397's tip walk
    wrote them sixteenths (a hairpin piece counted as a second beam). The print, not Sean.
  * 2.397's Brahms notes on pp5/18 that read `beams_ambiguous` today (blob-typed beam ink): two beams on the print by the lane's crop, not Sean's.
The OFF arm (today's one beam count on the same notes' stroke views) is `test_two_beams_at_stem_2_349` / the 2.397 page read: the fused sixteenths
narrowed, the hairpin eighths made sixteenths ON 2.397. No record, no gather, no PDF."""
from __future__ import annotations

import json
import os
import pathlib
from unittest import mock

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI

HERE = pathlib.Path(__file__).parent / "fixtures" / "beam_ink_2_402"
CONTROLS = {c["key"]: c for c in json.loads((HERE / "controls.json").read_text())["controls"]}
CROPS = np.load(HERE / "crops.npz")

SIXTEENTHS = ["glyph/17/0/11/4/3", "glyph/17/0/12/0/6", "glyph/4/1/13/5/6", "glyph/4/1/12/5/4", "glyph/0/0/12/1/1"]     # Sean: B01 B04 B06 B10, tile 5
L12 = "glyph/6/0/8/0/3"            # Sean "8th": one beam with a staff-line lump as thick as two beams at the stem
L11 = "glyph/13/1/8/8/2"           # Sean "8th" (2.317 tile L11): narrowed today (claimed ink at the tip)
HAIRPIN_EIGHTHS = ["glyph/18/1/11/5/1", "glyph/18/1/11/5/13"]
NAMED_2397_TWO = ["glyph/5/0/1/6/6", "glyph/5/0/1/7/6", "glyph/18/0/3/6/7"]
#: judged notes whose value today comes from elsewhere (`src` shared): their stem's tip carries no beam on either reading
NO_BEAM_AT_THIS_TIP = {"glyph/13/0/0/8/12"}


def read(key: str):
    c = CONTROLS[key]
    h, w = c["shape"]
    ink = np.unpackbits(CROPS[c["crop"]], axis=1)[:, :w].astype(bool)
    raw = np.unpackbits(CROPS[c["crop"] + "_raw"], axis=1)[:, :w].astype(bool)
    page = BI.prepare(ink, c["sp"], raw=raw)
    page.t, page.p = c["page_measure"]["t"], c["page_measure"]["p"]
    return BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"])


def test_the_fixture_is_whole():
    assert len(CONTROLS) == 34
    assert all(CONTROLS[k]["truth"] == 2 for k in SIXTEENTHS)
    assert all(CONTROLS[k]["page_measure"]["t_how"] == "measured" for k in CONTROLS)


@pytest.mark.parametrize("key", SIXTEENTHS)
def test_seans_fused_sixteenths_read_two_beams(key):
    r = read(key)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 2, 2), (key, r["L"], r["R"])


@pytest.mark.parametrize("key", sorted(k for k, c in CONTROLS.items() if c["truth"] is not None))
def test_no_judged_count_is_read_wrong(key):
    """Every judged (or print-settled) note: a count READ is the truth; a narrowed count holds the truth between its ends (never right -> wrong)."""
    c = CONTROLS[key]
    truth = 0 if key in NO_BEAM_AT_THIS_TIP else c["truth"]
    r = read(key)
    if r["state"] == "read":
        assert r["certain"] == truth, (key, c["who"], r)
    else:
        assert r["certain"] <= truth <= r["possible"], (key, c["who"], r)


def test_l12_slab_never_reads_two():
    """2.393: a slab as thick as two beams that its band never shows apart stays open -- one or two, never decided two."""
    r = read(L12)
    assert r["state"] == "narrowed" and r["certain"] == 1 and r["possible"] == 2, r


def test_l11_eighth_is_read_one():
    r = read(L11)
    assert (r["state"], r["certain"]) == ("read", 1), r


@pytest.mark.parametrize("key", HAIRPIN_EIGHTHS)
def test_hairpin_under_a_beam_is_never_a_second_beam(key):
    r = read(key)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (key, r["L"], r["R"])


@pytest.mark.parametrize("key", NAMED_2397_TWO)
def test_blob_typed_beams_are_read(key):
    """2.397: beam ink the stroke map typed `blob` is a beam on the page: two beams, read (the lane's crop of the print)."""
    r = read(key)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 2, 2), (key, r["L"], r["R"])


def test_a_beam_on_a_staff_line_is_read():
    """Brahms p0 0/0/4: one beam lying on a staff line, which the staff eraser thins below a beam's thickness; the page render gives it back (r2 ON,
    before `restore_on_lines`, wrote these eighths as quarters)."""
    r = read("glyph/0/0/0/4/9")
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (r["L"], r["R"])
    c = CONTROLS["glyph/0/0/0/4/9"]
    h, w = c["shape"]
    page = BI.prepare(np.unpackbits(CROPS[c["crop"]], axis=1)[:, :w].astype(bool), c["sp"])         # no render: the control fails
    page.t, page.p = c["page_measure"]["t"], c["page_measure"]["p"]
    assert BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"])["certain"] == 0


def test_a_lump_is_one_beam_not_two():
    """A run thicker than one beam but thinner than two cannot hold two beams."""
    assert BI.levels_of(0.84, 0.62, 0.8)[:2] == (1, 1)
    assert BI.levels_of(1.42, 0.62, 0.8, apart=2)[:2] == (2, 2)
    assert BI.levels_of(1.42, 0.62, 0.8, apart=1)[:2] == (1, 2)      # never seen apart: open


def test_join_count_takes_the_tip_reading_and_keeps_a_stem_without_one():
    from tools.omr.staged.beam_strokes import StrokeView
    v = StrokeView(ordinal=3, kind="vertical", box=(0, 0, 2, 50), length=3.0, thickness=0.1, sagitta=None, angle=90.0, touches=(), space_px=20.0,
                   page_beam={"bottom": {"state": "read", "certain": 2, "possible": 2, "why": "", "tip_y": 50}, "top": {"state": "read", "certain": 0,
                                                                                                                  "possible": 0, "why": "", "tip_y": 0}})
    got = {"state": "narrowed", "certain": 1, "possible": 2, "stems": [{"stem": 3, "side": "down", "certain": 1, "possible": 2, "causes": ["thick_at_stem"]}]}
    out = BI.join_count(got, {3: v})
    assert (out["state"], out["certain"], out["possible"]) == ("read", 2, 2)
    assert out["stems"][0]["was"] == [1, 2, ["thick_at_stem"]]
    bare = BI.join_count(got, {3: StrokeView(ordinal=3, kind="vertical", box=(0, 0, 2, 50), length=3.0, thickness=0.1, sagitta=None, angle=90.0,
                                             touches=(), space_px=20.0)})
    assert (bare["state"], bare["certain"], bare["possible"]) == ("narrowed", 1, 2)
    nr = dict(v.page_beam["bottom"], state="narrowed", certain=0, possible=1, why="claimed_ink_at_tip")
    out = BI.join_count(got, {3: StrokeView(ordinal=3, kind="vertical", box=(0, 0, 2, 50), length=3.0, thickness=0.1, sagitta=None, angle=90.0,
                                            touches=(), space_px=20.0, page_beam={"bottom": nr})})
    assert (out["state"], out["certain"], out["possible"]) == ("narrowed", 0, 1)          # cannot tell narrows, never answers


def test_flag_is_off_by_default():
    with mock.patch.dict(os.environ, {}, clear=False):
        os.environ.pop(BI.ENV, None)
        assert BI.enabled() is False
    with mock.patch.dict(os.environ, {BI.ENV: "1"}):
        assert BI.enabled() is True
