"""ROADMAP 2.556 round 3 -- Rule A (`OMR_KEY_OWN_SIGNS`) must not refuse a real signature.

The controls are REAL rows from the saved records (`fixtures/keysig_own_signs_2556_r3_real.json`: marker rows, the cell's glyph boxes, the page-wide
clef claim and the key object's own read pieces of 24 staves): 14 real signatures round 2 refused or could refuse (Litolff 11: the first flat
hard against the clef unboxed, or set into the clef's tail; Barenreiter 3), 4 bass-clef first sharps the clef's ink claim overreaches (they failed
a first draft of this round: a control that can fail), and 6 staves that must still refuse (a bar's flat, a no-signature staff's flat
boxed inside its clef, a neighbour's ink).
"""
from __future__ import annotations

import json
import pathlib
from types import SimpleNamespace as NS

import pytest

from tools.omr.staged import key_header_ink as KHI
from tools.omr.staged.adjudicators import header as H

FX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "keysig_own_signs_2556_r3_real.json").read_text())


def _run(rec):
    marks = [NS(value=m["v"], detail=m["d"]) for m in rec["markers"]]
    boxes = [NS(value=g["box"], frame="cell:0", detail={"bbox_page_px": g["bbox"]}) for g in rec["glyph_boxes"]]
    claims = [NS(value=c["value"], detail=c["d"]) for c in rec["clef_claims"]]
    sp = rec["cellsp"]
    ink = H.clef_own_ink_right(claims, boxes)
    box_right = H.clef_right_x(boxes, marks, sp)
    pieces = H.key_pieces_canonical({"read_pieces": rec["read_pieces"]}, boxes)
    widths = {id(m): H.marker_box_width(boxes, m) for m in marks}
    widths = {k: v for k, v in widths.items() if v is not None}
    margins = {}
    kept, refused = H.own_sign_split(marks, sp, ink[0] if ink else box_right, pieces, widths, box_right=box_right, margins=margins, before_from_box=True)
    return marks, kept, refused, margins


REAL = [k for k, v in FX.items() if v["kind"] == "real"]
REFUSE = [k for k, v in FX.items() if v["kind"] == "refuse" and k != "beet 4/1/9"]


def test_fixture_counts():
    assert len(REAL) == 18 and len(REFUSE) == 5
    assert sum(k.startswith("beet") for k in REAL) == 11 and sum(k.startswith("mozart") for k in REAL) == 3


@pytest.mark.parametrize("key", [k for k in REAL if k not in ("mozart 8/0/5", "mozart 18/0/0")])
def test_a_real_signature_keeps_every_sign_but_a_neighbours(key):
    marks, kept, refused, _ = _run(FX[key])
    assert kept, key
    assert all(w == "outside_own_height" for _, w in refused), (key, [(m.detail["x"], w) for m, w in refused])


@pytest.mark.parametrize("key", ["mozart 8/0/5", "mozart 18/0/0"])
def test_neighbour_ink_alone_is_refused_in_a_real_signature(key):
    _, kept, refused, _ = _run(FX[key])
    assert kept and [w for _, w in refused] == ["outside_own_height"]


@pytest.mark.parametrize("key", REFUSE)
def test_what_is_not_the_signature_is_still_refused(key):
    _, kept, refused, _ = _run(FX[key])
    assert refused and (len(kept) < len(FX[key]["markers"]))
    assert kept == []


def test_a_flat_box_over_an_alto_clefs_ink_is_not_refused_here():
    """Litolff p4 s1 staff 9: the clef's ink is boxed once as a keyFlat. Refusing it by the clef's INK claim changes the run the OFF reading
    counted (the sharp-class twin of the 594 flat is no longer dropped: `mixed_marker_kinds`, measured at page level), so the test is the clef BOX's
    edge, and no box was found: not judged (cannot tell)."""
    _, kept, refused, _ = _run(FX["beet 4/1/9"])
    assert refused == [] and len(kept) == 5


def test_a_run_beyond_two_spaces_is_kept_only_where_the_key_objects_pieces_start_at_the_clef():
    """Litolff 9/0/0: the detector boxed slots 2 and 3, 2.1 spaces out; the raster pieces start hard against the clef. Without the pieces the
    run is refused (the control that can fail), with them it stands."""
    rec = dict(FX["beet 9/0/0"])
    _, kept, _, _ = _run(rec)
    assert len(kept) == 2
    _, kept, refused, margins = _run(dict(rec, read_pieces=[]))
    assert kept == [] and [w for _, w in refused] == ["not_next_to_clef"] * 2 and margins["margin_spaces"] < 0


def test_the_clef_edge_is_the_clefs_ink_not_the_boxs():
    """Litolff 1/0/9 (alto): the detector's clef box ends 0.3 spaces short of the clef's ink; measured from the box the first flat is 2.04 away."""
    rec = FX["beet 1/0/9"]
    _, kept, _, _ = _run(rec)
    assert len(kept) == 2
    _, kept, _, _ = _run(dict(rec, clef_claims=[], read_pieces=[]))
    assert kept == []
