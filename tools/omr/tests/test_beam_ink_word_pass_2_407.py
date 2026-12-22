"""ROADMAP 2.407 r2 (STAGED GATHER `word_ink.letter_ink`, filed by `gather` on a dynamic's word claim as `letter_ink_runs`, read by `beam_ink._claimed_mask`; flag
`OMR_DYNAMIC_HOLDS_ITS_LETTERS_BY_INK`, built OFF, now default ON). A SPELLED DYNAMIC HOLDS ITS LETTERS' INK, BY INK.

Controls are REAL (CLAUDE rule 7): `fixtures/beam_ink_2_407/` holds crops of the real Litolff p13 page canvas (the raster the page stroke map is built on) round the two "ff" of cell 1/2 and 1/8,
with each word claim's saved area (obs:120587, obs:120586 of the r1 ON gather). OFF = the claim as the area (`beam_ink.letters_in_areas`: the row runs wholly inside the box).
  * "ff" 1 (`glyph/13/1/2/8/{3,4,8,9}`): a letter's last 1-2 px stand past the OCR box, so a piece of the f was left as band ink and the middle stem's tip walk went into it (tip 2515 for a beam
    edge at 2506), found no beam at that tip and narrowed (`claimed_ink_at_tip`). The print: one beam over the three stems.
  * "ff" 2 (`glyph/13/1/8/8/*`): a note stem runs down through the box into the f; the area claim took the stem's core rows.
No record, no PDF."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI
from tools.omr.staged import word_ink as WI

HERE = pathlib.Path(__file__).parent / "fixtures" / "beam_ink_2_407"
C = json.loads((HERE / "controls.json").read_text())
Z = np.load(HERE / "crops.npz")
SP = C["sp"]


def crop(key_ink, key_raw, meta):
    h, w = meta["shape"]
    return np.unpackbits(Z[key_ink], axis=1)[:, :w].astype(bool), np.unpackbits(Z[key_raw], axis=1)[:, :w].astype(bool)


INK, RAW = crop("ink", "raw", C)
OX, OY = C["origin"]
AREA = [C["word_area_page_px"][0] - OX, C["word_area_page_px"][1] - OY, C["word_area_page_px"][2] - OX, C["word_area_page_px"][3] - OY]
S = C["second"]
INK2, _RAW2 = crop("ink2", "raw2", S)
OX2, OY2 = S["origin"]
AREA2 = [S["word_area_page_px"][0] - OX2, S["word_area_page_px"][1] - OY2, S["word_area_page_px"][2] - OX2, S["word_area_page_px"][3] - OY2]


def claim(on: bool, ink=INK, area=AREA):
    return WI.letter_ink(ink, area, SP) if on else BI.letters_in_areas(ink, [area])


def read(stem: str, on: bool):
    page = BI.prepare(INK, SP, claim(on), raw=RAW)
    x0, x1 = C["stems_page_px"][stem]
    return BI.read_end(page, x0 - OX, x1 - OX, C["end_y"] - OY, "bottom")


def test_off_the_middle_stem_is_narrowed_by_the_letter_left_as_band():
    r = read("middle", False)
    assert (r["state"], r.get("why")) == ("narrowed", "claimed_ink_at_tip"), r


@pytest.mark.parametrize("stem", ["left", "middle", "right"])
def test_on_every_stem_reads_the_one_beam(stem):
    r = read(stem, True)
    assert (r["state"], r["certain"], r["possible"]) == ("read", 1, 1), (stem, r)
    assert abs(r["tip_y"] - (C["end_y"] - OY)) <= 2, r["tip_y"]


def test_the_beam_keeps_its_own_ink_the_word_does_not_take_it():
    cl = claim(True)
    rows, cols = slice(2497 - OY, 2505 - OY), slice(1580 - OX, 1630 - OX)       # the beam body between two stems
    assert INK[rows, cols].mean() > 0.9 and not cl[rows, cols].any()


def test_the_letters_are_held_whole():
    cl = claim(True)
    rows, cols = slice(2507 - OY, 2554 - OY), slice(1558 - OX, 1624 - OX)       # under the beam, inside the word's box: the f's
    below, held = INK[rows, cols], cl[rows, cols]
    assert held.sum() >= 0.9 * below.sum(), (int(held.sum()), int(below.sum()))
    assert claim(False)[rows, cols].sum() < held.sum()


def test_second_ff_off_the_area_takes_the_stem_core_on_the_ink_does_not():
    a, b = S["stem_core_page_px"]
    r0, r1 = S["stem_rows"]
    rows, cols = slice(r0 - OY2, r1 - OY2), slice(a - OX2, b - OX2)
    assert INK2[rows, cols].mean() > 0.9                                         # the stem stands there (print)
    assert claim(False, INK2, AREA2)[rows, cols].mean() > 0.9                    # OFF: the area claim holds it
    assert claim(True, INK2, AREA2)[rows, cols].mean() < 0.1                     # ON: a stem that runs on above the box is the note's


def test_second_ff_the_beam_and_the_letters():
    cl = claim(True, INK2, AREA2)
    beam = (slice(3339 - OY2, 3347 - OY2), slice(1612 - OX2, 1632 - OX2))
    assert INK2[beam].mean() > 0.9 and not cl[beam].any()
    f = (slice(3352 - OY2, 3392 - OY2), slice(1558 - OX2, 1604 - OX2))
    assert cl[f].sum() >= 0.9 * INK2[f].sum()


def test_the_claim_saves_its_ink_and_the_beam_reader_takes_it_from_the_claim():
    from types import SimpleNamespace
    m = claim(True)
    runs = WI.ink_runs(m)
    back = np.zeros_like(m)
    for y, a, b in runs:
        back[y, a:b] = True
    assert (back == m).all()
    row = SimpleNamespace(detail=dict(owner="word", unit="area", letter_ink_runs=runs), frame="page", value=AREA)
    log = SimpleNamespace(rows=lambda *a, **k: [row])
    got, by_owner, words, letters, _slashes = BI._claimed_mask(log, "page/13", SimpleNamespace(scale=1.0, masks=[]), m.shape)
    assert (got == m).all() and not words and by_owner == {"word:ink": 1}
    assert (letters == m).all()             # r3: the claim's own ink is LETTERS (a letter is not a beam: never "claimed ink at the tip")
