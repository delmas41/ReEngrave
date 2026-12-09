"""ROADMAP 2.408 (STAGED GATHER `beam_ink._tip`, flag `OMR_STEM_TIP_ENDS_AT_ITS_BEAM`, built OFF). A STEM'S END IS WHERE ITS INK ENDS, NEVER OUT IN ANOTHER MARK.

Controls are REAL (CLAUDE rule 7): `fixtures/beam_ink_2_408/` holds crops of the real Litolff p13 page canvas (the raster the page stroke map is built on), with the ink the page's
dynamic claims hold (their saved `letter_ink_runs`, 2.407 r2 ON gather) and the stroke's recorded box.
  * A (`glyph/13/1/8/8/375031` bottom), B (`glyph/13/1/1/8/375026` bottom), C (`glyph/13/1/4/8/375026` top): a note stem runs down through its beam and on into the upright of the "f" hung
    under it; the stroke map fuses stem and letter, so the stroke's end stands 1-1.6 sp out in the letter, the tip walk starts there, finds no beam and narrows
    (`claimed_ink_at_tip`) or reads a clean tip (0 beams). The print: one beam, the stem ends at its outer edge.
  * N1..N3: free stem ends (no claimed ink against the stem) that an unguarded "beam inward of the end" rule moved onto a head or another group's beam: they never move.
No record, no PDF."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI

HERE = pathlib.Path(__file__).parent / "fixtures" / "beam_ink_2_408"
C = json.loads((HERE / "controls.json").read_text())
Z = np.load(HERE / "crops.npz")
SP = C["sp"]
ENV = BI.ENV_TIP_AT_BEAM


def load(name):
    m = C["cases"][name]
    h, w = m["shape"]
    g = lambda k: np.unpackbits(Z["%s_%s" % (name, k)], axis=1)[:, :w].astype(bool)
    return m, g("ink"), g("claimed"), g("raw")


def read(name, on, monkeypatch):
    if on:
        monkeypatch.setenv(ENV, "1")
    else:
        monkeypatch.delenv(ENV, raising=False)
    m, ink, cl, raw = load(name)
    page = BI.prepare(ink, SP, cl, raw=raw)
    ox, oy = m["origin"]
    x0, y0, x1, y1 = m["bbox_page_px"]
    y = y1 if m["end"] == "bottom" else y0
    return BI.read_end(page, x0 - ox, x1 - ox, y - oy, m["end"], stem_len=y1 - y0), oy


@pytest.mark.parametrize("name,tip", [("A_ff2_right", 3346), ("B_ff_staff1", 2366), ("C_ff_staff4", 2693)])
def test_flag_off_the_end_in_the_letter_is_not_read_as_a_beam(name, tip, monkeypatch):
    r, _oy = read(name, False, monkeypatch)
    assert (r["state"], r["certain"], r["possible"]) != ("read", 1, 1), r


@pytest.mark.parametrize("name,tip", [("A_ff2_right", 3346), ("B_ff_staff1", 2366), ("C_ff_staff4", 2693)])
def test_flag_on_the_tip_is_the_beams_outer_edge_and_it_reads_one_beam(name, tip, monkeypatch):
    r, oy = read(name, True, monkeypatch)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), r
    assert abs(r["tip_y"] + oy - tip) <= 2, (r["tip_y"] + oy, tip)


@pytest.mark.parametrize("name", ["N1_free_end", "N2_free_end", "N3_free_end"])
def test_a_free_end_never_moves(name, monkeypatch):
    off, _ = read(name, False, monkeypatch)
    on, _ = read(name, True, monkeypatch)
    assert (on["tip_y"], on["state"], on["certain"], on["possible"]) == (off["tip_y"], off["state"], off["certain"], off["possible"]), (off, on)


def test_off_is_the_default(monkeypatch):
    monkeypatch.delenv(ENV, raising=False)
    assert BI.tip_at_beam_enabled() is False
