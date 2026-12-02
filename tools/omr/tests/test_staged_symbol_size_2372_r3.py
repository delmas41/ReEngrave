"""ROADMAP 2.372 round 3 -- a real quarter rest standing 3.04 spaces of straight stroke in its box is NEVER held as a stem.

Real pixels (cut from the 20261127-night Brahms record by `out/print/size-rules-2372/cut_r3_fixture.py`): every quarter rest Sean judged a
quarter rest on the plate, plus the rest boxed beside his 2.145-review tile 1 mark (Brahms p5, glyph/5/1/0/2/16, *"4 rest"*). In r2 it
was held (3.04 > 3.0) and the notehead box on the same ink, no longer the twin of a written rest, was written as a C5 quarter note --
a judged answer gone right -> wrong. The stems of his 2026-12-01 sheet (tiles 5, 6, 7, 12, 14, 16, 17) stay held (r2 test file)."""
import json
import pathlib

import pytest

from tools.omr.staged import symbol_size as SS

HERE = pathlib.Path(__file__).parent / "fixtures"
RESTS = json.loads((HERE / "symbol_size_2372_r3_rests.json").read_text())
HOLDS = {c["tile"]: c for c in json.loads((HERE / "symbol_size_2372_r2_holds.json").read_text())}
BRAHMS = "imslp317803"


def _said(c):
    strokes = {int(k): v for k, v in c["strokes"].items()}
    bx, by, bw, bh = c["box"]
    return SS.rest_box_is_not_one_rest(c["cls"], bh / c["space"], strokes, c["covered"], BRAHMS, box_y=by, box_h=bh)


@pytest.mark.parametrize("c", RESTS, ids=[c["glyph"] for c in RESTS])
def test_every_judged_quarter_rest_is_kept(c):
    assert _said(c) is None, c["glyph"]


def test_the_rest_beside_the_judged_mark_stands_in_the_overlap():
    """Names the case: its straight stroke inside the box is above the r2 bound and below every stem's -- length alone cannot keep it."""
    c = next(c for c in RESTS if c["glyph"] == "glyph/5/1/0/2/16")
    bx, by, bw, bh = c["box"]
    inside = 0.0
    for o in c["covered"]:
        s = c["strokes"][str(o)]
        if s["kind"] == "vertical":
            y, h = s["stroke_box"][1], s["stroke_box"][3]
            inside = max(inside, max(0.0, min(y + h, by + bh) - max(y, by)) / s["staff_space_local_px"])
    assert SS.REST_STRAIGHT_INSIDE_BOX_MAX_SP < inside < SS.REST_STRAIGHT_CLEAR_MAX_SP


@pytest.mark.parametrize("tile", [5, 6, 7, 12, 14, 16, 17])
def test_every_judged_stem_stays_held(tile):
    c = HOLDS[tile]
    strokes = {int(k): v for k, v in c["strokes"].items()}
    bx, by, bw, bh = c["box"]
    said = SS.rest_box_is_not_one_rest(c["cls"], bh / c["space"], strokes, c["covered"], BRAHMS, box_y=by, box_h=bh)
    assert said is not None and said["margin"] > 0, (tile, c["sean"])


def test_control_without_the_body_witness_the_rest_would_be_held():
    """The control that can fail: the same rest with its bar and hook taken away (a lone straight line) IS held -- so the witness, not
    luck, keeps it."""
    c = next(c for c in RESTS if c["glyph"] == "glyph/5/1/0/2/16")
    strokes = {int(k): v for k, v in c["strokes"].items()}
    lone = [o for o in c["covered"] if strokes[o]["kind"] == "vertical"]
    bx, by, bw, bh = c["box"]
    said = SS.rest_box_is_not_one_rest(c["cls"], bh / c["space"], strokes, lone, BRAHMS, box_y=by, box_h=bh)
    assert said is not None and said["margin"] > 0


def test_a_stem_with_a_head_beside_it_is_held_only_where_clearly_longer_than_any_rest():
    """Cannot tell is not 'stem': a stem 3.2 spaces long with a head blob beside it stands in the overlap, so the rule says nothing."""
    strokes = {0: {"kind": "vertical", "stroke_box": [100, 0, 12, 320], "staff_space_local_px": 100.0, "length_spaces": 3.2},
               1: {"kind": "blob", "stroke_box": [60, 250, 45, 40], "staff_space_local_px": 100.0, "length_spaces": 0.5}}
    assert SS.rest_box_is_not_one_rest("restQuarter", 3.2, strokes, [0, 1], BRAHMS, box_y=0.0, box_h=320.0) is None
    strokes[0]["stroke_box"] = [100, 0, 12, 380]
    assert SS.rest_box_is_not_one_rest("restQuarter", 3.8, strokes, [0, 1], BRAHMS, box_y=0.0, box_h=380.0) is not None
