"""ROADMAP 2.531 round 3 -- a rest is never a tie's or slur's ink (`OMR_REST_LINE_AND_SIDE`, OFF). STAGED ADJUDICATE.

Controls are REAL rows (`benchmarks/rest-line-and-side-2531-2026-12/real_rows_r3.json`, cut from the saved 12-13 / 12-14 / 12-15 records by
streaming): the page stroke under each box and the page strokes of the arc boxes that cover it, with their ends in page px. Sean's own answers
(2026-12-15, the lane's sheet): Litolff p11 `glyph/11/0/2/4/5` is *"a part of a tie where it coincides with a staff line"*; Mozart tiles 2-6 are
half rests. Every other label is OUR look at the print, said so in the row's `note`."""
import json
import pathlib
from types import SimpleNamespace as NS

import pytest

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged.adjudicators import rhythm as R

ROWS = json.loads((pathlib.Path(__file__).resolve().parents[3] / "benchmarks" / "rest-line-and-side-2531-2026-12" / "real_rows_r3.json").read_text())


def _v(d):
    b = d["bbox_page_px"]
    return NS(ordinal=d["ordinal"], box=(b[0], b[1], b[2] - b[0], b[3] - b[1]), ends=tuple(d["ends"]), space_px=d["staff_space_local_px"], kind=d["kind"])


def _sv(d):
    b = d["bbox_page_px"]
    return BS.StrokeView(ordinal=d["ordinal"], kind=d["kind"], box=(b[0], b[1], b[2] - b[0], b[3] - b[1]), length=0.0, thickness=0.0, sagitta=None,
                         angle=0.0, touches=(), space_px=d["staff_space_local_px"], ends=tuple(d["ends"]), end_steps=tuple(d["end_steps_from_top"]))


def _by(role):
    return [r for r in ROWS if r["role"] == role]


def _continues(r):
    return R.rest_block_continues_into_arc(_v(r["block"]), [_v(p) for p in r["arc_pieces"]])


def test_rows_are_there():
    assert len(_by("tie_ink")) == 3 and len(_by("half")) == 6 and len(_by("rest_stays")) >= 5
    assert {r["plate"] for r in _by("rest_stays")} == {"litolff", "brahms", "mozart", "tchaikovsky"}       # one per publisher, at least


@pytest.mark.parametrize("r", _by("tie_ink"), ids=lambda r: r["subject"])
def test_the_block_where_a_tie_crosses_a_line_is_the_arcs_ink(r):
    m = _continues(r)
    assert m["continues"], m


def test_seans_tile_one_is_refused_with_its_margins():
    r = next(x for x in ROWS if x["subject"] == "glyph/11/0/2/4/5")
    m = _continues(r)
    assert m["continues"] and m["piece"] == 803 and min(m["margin_gap"], m["margin_level"], m["margin_leaves"]) > 0.5


@pytest.mark.parametrize("r", [x for x in _by("rest_stays") if x["arc_pieces"]], ids=lambda r: r["subject"])
def test_a_real_rest_with_an_arc_box_over_it_stays_a_rest(r):
    m = _continues(r)
    assert not m["continues"], m
    assert m["pieces_seen"] > 0                         # the arc's ink was there to be measured: the rule looked and found no piece leaving the rest's end


@pytest.mark.parametrize("r", _by("half") + _by("rest_stays_under_slur"), ids=lambda r: r["subject"])
def test_a_rest_with_no_arc_ink_at_its_ends_is_never_refused(r):
    assert not _continues(r)["continues"]


@pytest.mark.parametrize("r", _by("half"), ids=lambda r: r["subject"])
def test_seans_half_rests_read_half_by_the_edge_rule(r):
    m = R.rest_line_and_side(_sv(r["block"]))
    assert m["side"] == "sits", m


def test_the_control_can_fail():
    """Tile 1 with its arc piece taken away, or the cut closed, is no longer refused: the rule rests on the piece's ink."""
    r = next(x for x in ROWS if x["subject"] == "glyph/11/0/2/4/5")
    assert not R.rest_block_continues_into_arc(_v(r["block"]), [])["continues"]
    far = dict(r["arc_pieces"][0]); far["ends"] = [far["ends"][0] - 200, far["ends"][1], far["ends"][2] - 200, far["ends"][3]]
    far["bbox_page_px"] = [far["bbox_page_px"][0] - 200, far["bbox_page_px"][1], far["bbox_page_px"][2] - 200, far["bbox_page_px"][3]]
    assert not R.rest_block_continues_into_arc(_v(r["block"]), [_v(far)])["continues"]
    # a piece that lies flat along the block's own height (a staff-line stub, not an arc leaving the line) is not an arc leaving it
    flat = dict(r["arc_pieces"][0]); e = flat["ends"]; flat["ends"] = [e[0], e[1], e[2], e[1]]
    assert not R.rest_block_continues_into_arc(_v(r["block"]), [_v(flat)])["continues"]


def test_the_refusal_is_registered_and_the_flag_is_off(monkeypatch):
    from tools.omr.staged import margins
    assert "rest_is_arc_ink" in margins.PARTIAL["adjudicate_rest_is_not_a_rest"]
    monkeypatch.delenv(R.REST_LINE_AND_SIDE_ENV, raising=False)
    assert R.rest_is_arc_ink(None, NS(value=["restWhole"])) is None       # OFF: nothing is read, nothing said
