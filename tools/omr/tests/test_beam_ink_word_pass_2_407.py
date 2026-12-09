"""ROADMAP 2.407 (STAGED GATHER `beam_ink.letters_in_areas(pass_px)`, flag `OMR_WORD_LETTER_MAY_PASS_ITS_BOX`, built OFF). A WORD'S LETTER IS HELD WHOLE.

Control is REAL (CLAUDE rule 7): `fixtures/beam_ink_2_407/` is a crop of the real Litolff p13 page canvas (the raster the page stroke map is built on) around the
"ff" that touches the beamed chord of eighths at cell 1/2 (`glyph/13/1/2/8/{3,4,8,9}`). The word's area claim takes the rows of ink wholly inside its box; a letter's
last pixels stand 1-2 px past the OCR box, so a piece of the f was left as band ink and the middle stem walked down into it (tip 2515 for a beam edge at 2506),
the beam was not found at the tip and the four eighths were narrowed (`claimed_ink_at_tip`). The print: one beam over the three stems. No record, no PDF."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI

HERE = pathlib.Path(__file__).parent / "fixtures" / "beam_ink_2_407"
C = json.loads((HERE / "controls.json").read_text())
Z = np.load(HERE / "crops.npz")
H, W = C["shape"]
OX, OY = C["origin"]
INK = np.unpackbits(Z["ink"], axis=1)[:, :W].astype(bool)
RAW = np.unpackbits(Z["raw"], axis=1)[:, :W].astype(bool)
AREA = [C["word_area_page_px"][0] - OX, C["word_area_page_px"][1] - OY, C["word_area_page_px"][2] - OX, C["word_area_page_px"][3] - OY]
SP = C["sp"]
PASS = int(round(BI.WORD_LETTER_PASS_SPACES * SP))


def read(stem: str, pass_px: int):
    cl = BI.letters_in_areas(INK, [AREA], pass_px)
    page = BI.prepare(INK, SP, cl, raw=RAW)
    x0, x1 = C["stems_page_px"][stem]
    return BI.read_end(page, x0 - OX, x1 - OX, C["end_y"] - OY, "bottom"), cl


def test_off_the_middle_stem_is_narrowed_by_the_letter_left_as_band():
    r, _ = read("middle", 0)
    assert (r["state"], r.get("why")) == ("narrowed", "claimed_ink_at_tip"), r


@pytest.mark.parametrize("stem", ["left", "middle", "right"])
def test_on_every_stem_reads_the_one_beam(stem):
    r, _ = read(stem, PASS)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (stem, r)
    assert abs(r["tip_y"] - (C["end_y"] - OY)) <= 2, r["tip_y"]


def test_the_beam_keeps_its_own_ink_the_word_does_not_take_it():
    _, cl = read("middle", PASS)
    rows, cols = slice(2497 - OY, 2505 - OY), slice(1580 - OX, 1630 - OX)       # the beam body between two stems
    assert INK[rows, cols].mean() > 0.9 and not cl[rows, cols].any()


def test_the_letters_are_held_whole():
    _, cl = read("middle", PASS)
    rows, cols = slice(2507 - OY, 2554 - OY), slice(1558 - OX, 1624 - OX)       # under the beam, inside the word's box: the f's
    below, held = INK[rows, cols], cl[rows, cols]
    assert held.sum() >= 0.97 * below.sum(), (int(held.sum()), int(below.sum()))
    _, cl0 = read("middle", 0)
    assert cl0[rows, cols].sum() < held.sum()


def test_pass_zero_is_the_old_claim():
    assert (BI.letters_in_areas(INK, [AREA]) == BI.letters_in_areas(INK, [AREA], 0)).all()
