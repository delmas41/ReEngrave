"""ROADMAP 2.372 round 2 -- Sean's 17 judged holds (2026-12-01), real pixels: the stroke map of each held box's cell, cut by place from the
20261127-night Brahms record (`fixtures/symbol_size_2372_r2_holds.json`, cut by `out/print/size-rules-2372/cut_r2_fixture.py`).
Sean: 15 holds right (stems, sharps, flats, part of a rehearsal letter); tile 4 a real quarter rest, tile 9 a real note.

A stem is a straight stroke that STANDS IN ITS BOX longer than a rest is tall; a head's tall box is held only where another box that
is itself one head tall stands on the head and writes it."""
import json
import pathlib

import pytest

from tools.omr.staged import symbol_size as SS

CASES = {c["tile"]: c for c in json.loads((pathlib.Path(__file__).parent / "fixtures" / "symbol_size_2372_r2_holds.json").read_text())}
BRAHMS = "imslp317803"


def _rest(c, with_box=True):
    strokes = {int(k): v for k, v in c["strokes"].items()}
    bx, by, bw, bh = c["box"]
    kw = dict(box_y=by, box_h=bh) if with_box else {}
    return SS.rest_box_is_not_one_rest(c["cls"], bh / c["space"], strokes, c["covered"], BRAHMS, **kw)


def _head(c, others=None):
    strokes = {int(k): v for k, v in c["strokes"].items()}
    return SS.tall_box_hold(strokes, c["covered"], [tuple(b) for b in (c["others"] if others is None else others)],
                            on_a_stem=c["on_a_stem"], space=c["space"])


def test_tile_4_a_real_quarter_rest_is_kept():
    c = CASES[4]
    assert c["sean"] == "a quarter note rest"
    assert _rest(c) is None


def test_control_the_whole_stroke_measure_held_tile_4():
    """The control that can fail: measured by the stroke's whole length (the r1 way) the same rest IS held -- the stroke map had
    joined its slanting body to the stem of a neighbouring head above the box (1.1 spaces of it stand outside the box)."""
    said = _rest(CASES[4], with_box=False)
    assert said is not None and said["longest_stroke_sp"] > SS.REST_STRAIGHT_STROKE_MAX_SP
    inside = _rest_inside_length(CASES[4])
    assert inside < SS.REST_STRAIGHT_INSIDE_BOX_MAX_SP


def _rest_inside_length(c):
    bx, by, bw, bh = c["box"]
    best = 0.0
    for o in c["covered"]:
        s = c["strokes"][str(o)]
        if s["kind"] != "vertical":
            continue
        y, h = s["stroke_box"][1], s["stroke_box"][3]
        best = max(best, max(0.0, min(y + h, by + bh) - max(y, by)) / s["staff_space_local_px"])
    return best


@pytest.mark.parametrize("tile", [5, 6, 7, 12, 14, 16, 17])
def test_the_right_rest_holds_stay_held(tile):
    """Sean's stems (and the note he called an eighth with head, stem and flag) boxed as quarter rests: still held."""
    said = _rest(CASES[tile])
    assert said is not None and said["margin"] > 0, (tile, CASES[tile]["sean"])


@pytest.mark.parametrize("tile", [1, 2, 3, 8, 10, 11, 13, 15])
def test_the_right_head_holds_stay_held(tile):
    c = CASES[tile]
    assert SS.head_box_taller_than_one_head(c["cls"], c["box"][3] / c["space"]) is not None
    assert _head(c)["hold"], (tile, c["sean"])


def test_tile_9_the_held_box_is_a_real_note_whose_head_another_box_writes():
    """Sean: 'most of an eighth note: the head and stem, and most of the flag'. The hold is right only because the head inside is
    carried by another box one head tall -- and says so."""
    c = CASES[9]
    said = _head(c)
    assert said["hold"] and said["carried_by"], said
    assert all(c["others"][i][3] / c["space"] <= SS.HEAD_BOX_MAX_H_SP for i in said["carried_by"])


def test_control_a_tall_box_does_not_carry_a_head():
    """The control that can fail: with the head's other box itself taller than one head it writes nothing, so it carries nothing and
    the head would be lost -- the box is left alone, never held."""
    c = CASES[9]
    taller = [(x, y, w, 3.0 * c["space"]) for x, y, w, h in c["others"]]
    said = _head(c, others=taller)
    assert not said["hold"] and said["why"] == "a_head_inside_no_other_box_holds"
