"""ROADMAP 2.377: a hairpin claims its ink before an arc is traced. Controls from the REAL pixels of Brahms p15 (fixture made by
benchmarks/hairpin-claim-2026-12/make_fixture.py): K.-Fag. bar 9, where Sean read "A tie followed by a hairpin" (2026-12-01), and K.-B.
bar 3, a tie under a slur leaving one head beside a real hairpin.

  * the hairpin the tie touches is unread by the reader as it stands (the control fails without the fix) and read by its two arms with
    `arms=True`, from its point -- never taking the tie;
  * a tie under a slur from one head (two curves meeting at a point) is never read as a hairpin;
  * the arc trace with the hairpin's arms claimed (`OMR_ARC_STOPS_AT_HAIRPIN`) keeps the tie G -> G and runs no further; without the hairpin
    read it runs on along the arm (the run Sean was shown).
"""
import json
import pathlib

import numpy as np
from tools.omr import hairpin_detection as H
from tools.omr.staged import page_arcs as PA

DATA = pathlib.Path(__file__).parent / "data"


def _load():
    z = np.load(DATA / "hairpin_arms_2_377.npz")
    meta = json.load(open(DATA / "hairpin_arms_2_377.json"))
    arr = {}
    for k in z.files:
        if k.endswith("_shape"):
            continue
        shp = tuple(z[k + "_shape"])
        arr[k] = np.unpackbits(z[k], axis=-1)[:, :shp[1]].astype(bool)
    return arr, meta


ARR, META = _load()
# K.-Fag. bar 9 in the window's frame (origin 3950, 4780): the tie runs from the first G (x ~96) to the second (x ~313-351); the hairpin's
# point is at x ~338 and its mouth at x ~519, under the staff
TIE_END_X = 351 - 20
HAIRPIN = (332, 176, 520, 215)


def _detect(name, arms):
    a = ARR
    ink = a[name + "_ink"].astype(np.uint8) * 255
    blanked = a[name + "_blanked"].astype(np.uint8) * 255
    h_ = ink.shape[0]
    staves = [s for s in META["windows"][name]["staves"] if s["top"] >= 0 and s["bottom"] < h_]   # staves whose band lies in the window
    return H.detect_hairpins(ink, staves, blanked, reach=True, no_beams=True, two_arms=True, arms=arms)


def _overlaps(h, box):
    return min(h.x + h.width, box[2]) > max(h.x, box[0]) and min(h.y + h.height, box[3]) > max(h.y, box[1])


def test_the_hairpin_a_tie_touches_is_unread_without_the_arms_pass():
    """The control fails where the fix is missing: the reader as it stands reads nothing at K.-Fag. bar 9."""
    assert not [h for h in _detect("kfag_bar9", arms=False) if _overlaps(h, HAIRPIN)]


def test_the_hairpin_a_tie_touches_is_read_by_its_two_arms_from_its_point():
    got = [h for h in _detect("kfag_bar9", arms=True) if _overlaps(h, HAIRPIN)]
    assert len(got) == 1
    h = got[0]
    assert h.kind == "crescendo"
    assert h.x >= TIE_END_X, "the hairpin starts at its point, never on the tie"
    assert abs((h.x + h.width) - HAIRPIN[2]) <= 8, "it reaches its mouth"


def test_a_tie_under_a_slur_from_one_head_is_never_a_hairpin():
    """K.-B. bar 3: the tie and the slur leaving one G sharp meet at a point and part like two arms; their bowls are not straight. The real
    hairpin to its right is read."""
    got = _detect("kb_bar3", arms=True)
    curves = (63, 136, 212, 200)         # the two curves' stretch under the heads (window frame, origin 1780, 6890)
    assert not [h for h in got if h.x < curves[2] - 20 and _overlaps(h, curves)]
    assert [h for h in got if h.x > 215 and h.kind == "crescendo"], "the real hairpin beside them is read"


def _runs(name, with_hairpin, stop):
    import os
    w = META["windows"][name]
    rows = [tuple(r) for r in w["rows"]]
    if with_hairpin:
        rows.append(("claimed_area", "", [], {"owner": "hairpin", "unit": "ink", "bbox_page_px": list(HAIRPIN), "kind": "crescendo"}))
    boxes, areas, arc_boxes = PA.inputs_from_rows(rows)
    canvas = np.where(ARR[name + "_canvas"], 0, 255).astype(np.uint8)
    raw = np.where(ARR[name + "_raw"], 0, 255).astype(np.uint8)
    old = os.environ.get(PA.HAIRPIN_INK_ENV)
    try:
        if stop:
            os.environ[PA.HAIRPIN_INK_ENV] = "1"
        else:
            os.environ.pop(PA.HAIRPIN_INK_ENV, None)
        res = PA.read_runs(canvas, float(META["sp_page"]), w["line_ys"], boxes, areas, raw=raw, arc_boxes=arc_boxes)
    finally:
        if old is None:
            os.environ.pop(PA.HAIRPIN_INK_ENV, None)
        else:
            os.environ[PA.HAIRPIN_INK_ENV] = old
    return res["runs"]


def _tie_run(runs):
    return [r for r in runs if r["box"][0] < 120 and r["box"][2] > 250 and r["box"][1] > 140]


def test_without_the_hairpin_read_the_arc_trace_runs_on_along_its_arm():
    """The run Sean was shown: one trace from the tie onto the hairpin's line (control that fails without the fix)."""
    tie = _tie_run(_runs("kfag_bar9", with_hairpin=False, stop=False))
    assert tie and max(r["box"][2] for r in tie) > HAIRPIN[0] + 60


def test_with_the_hairpin_read_and_its_arms_claimed_the_tie_stays_a_tie_and_ends_at_its_note():
    tie = _tie_run(_runs("kfag_bar9", with_hairpin=True, stop=True))
    assert len(tie) == 1
    assert tie[0]["box"][2] <= TIE_END_X + 5, tie[0]["box"]


def test_a_hairpin_claimed_only_by_its_box_does_not_stop_the_tie_at_the_point():
    """Why the arm-ink claim is needed (control): the box claim takes only ink pieces wholly inside the box -- nothing, where the tie touches
    the point -- and the run goes on past the second G onto the hairpin's point."""
    tie = _tie_run(_runs("kfag_bar9", with_hairpin=True, stop=False))
    assert tie and tie[0]["box"][2] > TIE_END_X + 30


def test_a_read_hairpin_owns_its_arms_ink_and_not_the_tie_that_ends_at_its_point():
    ink = ARR["kfag_bar9_canvas"]
    own = PA.hairpin_arm_ink(ink, [("hairpin", list(HAIRPIN))], float(META["sp_page"]))
    in_box = ink[HAIRPIN[1]:HAIRPIN[3] + 1, HAIRPIN[0]:HAIRPIN[2] + 1].sum()
    assert own.sum() >= 0.8 * in_box
    assert not own[:, :HAIRPIN[0]].any(), "nothing left of the point (the tie) is the hairpin's"
