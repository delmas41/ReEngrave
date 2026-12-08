"""ROADMAP 2.386 r10 -- A HEAD A HAIR FROM THE STEM IS NOT SHOWN TO BE OFF IT. STAGED ADJUDICATE `stem_group_ink.stands_a_hair_from_the_stem`
(wired in `heads_on_this_stem`, `Q.STEM_DIRECTION`), flag `OMR_STEM_GROUP_KEEPS_A_HEAD_BESIDE_ITS_STEM` (default OFF).

Controls are the REAL rows of the 20261206 Litolff gather (stroke / glyph_box / stem rows of the whole cell, cut by the lane, nothing drawn) and the REAL
pixels of the page (a 34 x 32 px window of page 16's binary, ink '#'):
  * Litolff p16 cell 16/1/8/8, glyph 0 -- a real G3 on ledger lines, the bottom head of a three-note chord (0, 3, 4) on one stem rising 8.125 sp (Sean
    reads these plates; the crop shows the head). Frozen-sample read of 2026-12-06: with `OMR_STEM_GROUP_BY_INK` ON the head was dropped from its stem's group.
  * the same cell's neighbouring chord (glyphs 1, 5, 2) groups as before, flag on or off.
  * Litolff p4 cell 4/1/7/7, glyph 8 -- a 0.30-score box with no ink of its own (it covers no stroke): still dropped from the group, flag on or off.
"""
import json
import pathlib

import pytest

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged import stem_group_ink as G
from tools.omr.staged.record import STROKE_GLYPH_BASE

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "stem_group_hair_2386_r10.json").read_text())
CELL = "litolff:16/1/8/8"
BOTTOM, MIDDLE, TOP = "glyph/16/1/8/8/0", "glyph/16/1/8/8/3", "glyph/16/1/8/8/4"
NEIGHBOURS = ("glyph/16/1/8/8/1", "glyph/16/1/8/8/2", "glyph/16/1/8/8/5")


def _views(key):
    out = []
    for r in FIX[key]:
        if r["quantity"] != "stroke":
            continue
        d = r["detail"]
        g = int(r["subject"].split("/")[-1])
        out.append(BS.StrokeView(
            ordinal=g - STROKE_GLYPH_BASE, kind=str(r["value"]), box=tuple(float(v) for v in d["stroke_box"][:4]),
            length=float(d.get("length_spaces") or 0), thickness=float(d.get("thickness_spaces") or 0), sagitta=None,
            angle=float(d.get("angle_deg") or 0), touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())),
            space_px=float(d.get("staff_space_local_px") or 0), row_id=r["id"],
            profile=tuple(int(v) for v in (d.get("profile_sixteenths") or ())), ends=tuple(float(v) for v in (d.get("ends") or ())[:4]),
            end_steps=tuple(float(v) for v in (d.get("end_steps_from_top") or ())[:2]), cut=str(d.get("cut") or "")))
    return out


def _heads(key):
    return {r["subject"]: [float(v) for v in r["value"][1:5]] for r in FIX[key]
            if r["quantity"] == "glyph_box" and r["detail"].get("category") == "notehead"}


def _stems(key):
    return [tuple(float(v) for v in r["value"]) for r in FIX[key] if r["quantity"] == "stem"]


def _overlaps(a, b):
    return a[0] <= b[0] + b[2] and a[0] + a[2] >= b[0] and a[1] <= b[1] + b[3] and a[1] + a[3] >= b[1]


def _group(key, head):
    h = _heads(key)
    stem = next(s for s in _stems(key) if _overlaps(s, h[head]))
    return stem, [(k, b) for k, b in h.items() if _overlaps(b, stem)], h


def test_the_page_ink_joins_the_bottom_head_to_the_stem_the_cause():
    """On the page's own pixels the head and the stem are one piece of ink (4-connected), so the head IS on the stem."""
    ndi = pytest.importorskip("scipy.ndimage")
    rows = FIX["page16_ink_x1798_y3330"]
    ink = [[ch == "#" for ch in row] for row in rows]
    lab, _n = ndi.label(ink)
    at = lambda x, y: lab[y - 3330][x - 1798]
    assert at(1814, 3348) != 0                       # the bottom head's own ink
    assert at(1814, 3348) == at(1823, 3331)          # ...and the stem above it (the part of the stem that rises past the ledger lines)


def test_the_stroke_map_leaves_a_hair_between_the_head_and_a_stem_longer_than_eight_spaces_the_cause():
    views = _views(CELL)
    h = _heads(CELL)
    got = BS.stems_by_ink(views, h[BOTTOM], None)
    assert got["stems"] == [] and got["why"] == "no_vertical_touches_the_head"      # the map: no stem touches this head's ink
    stem = next(v for v in views if v.ordinal == 7)
    assert stem.length > BS.STEM_MAX_SPACES and not any(j in BS._head_reach(views, h[BOTTOM]) for j, _c in stem.touches)
    own = [v for v in views if v.ordinal in BS._head_ink_ordinals(views, h[BOTTOM])]
    gap = min(max(0.0, stem.box[0] - (v.box[0] + v.box[2])) for v in own) / stem.space_px
    assert 0.0 < gap <= BS.ONE_STEM_BRIDGE_MAX_GAP_SPACES         # 0.12 sp: a hair of paper in the map, none in the ink
    for k in (MIDDLE, TOP):                                         # the chord's other heads touch the stem and find it
        assert {o for st, _sd in BS.stems_by_ink(views, h[k], None)["stems"] for o in (st.ordinal,)} == {7}


def test_by_the_r9_rule_alone_the_bottom_head_is_dropped_and_the_chord_reads_down(monkeypatch):
    monkeypatch.setenv(G.ENV_HAIR, "0")                                    # default ON since the 2026-12-07 landing: switched off here
    stem, group, h = _group(CELL, MIDDLE)
    assert {k for k, _b in group} == {BOTTOM, MIDDLE, TOP}
    keep = G.heads_on_this_stem(_views(CELL), h[MIDDLE], group)
    assert keep == [MIDDLE, TOP]
    assert G.direction_by_ink(stem, [h[k] for k in keep]) == "down"        # the stem rises: the wrong way, hence two voices


@pytest.mark.parametrize("asker", [BOTTOM, MIDDLE, TOP])
def test_with_the_flag_the_bottom_head_stays_on_its_stem(monkeypatch, asker):
    monkeypatch.setenv(G.ENV_HAIR, "1")
    stem, group, h = _group(CELL, asker)
    keep = G.heads_on_this_stem(_views(CELL), h[asker], group)
    assert keep is None                                                    # nobody is dropped: the box group stands
    assert G.direction_by_ink(stem, [b for _k, b in group]) == "up"       # the stem rises from the bottom head, as the print has it


@pytest.mark.parametrize("flag", ["", "1"])
@pytest.mark.parametrize("asker", NEIGHBOURS)
def test_the_neighbouring_chord_groups_as_before(monkeypatch, flag, asker):
    monkeypatch.setenv(G.ENV_HAIR, flag)
    stem, group, h = _group(CELL, asker)
    assert {k for k, _b in group} == set(NEIGHBOURS)
    assert G.heads_on_this_stem(_views(CELL), h[asker], group) is None
    assert G.direction_by_ink(stem, [b for _k, b in group]) == "up"


@pytest.mark.parametrize("flag", ["", "1"])
def test_a_box_with_no_ink_of_its_own_is_still_dropped_from_the_group(monkeypatch, flag):
    """Litolff p4 4/1/7/7 glyph 8: a box over a barline and a stem that covers no stroke. Never over blank paper: the hair rule keeps nothing it has no ink for."""
    monkeypatch.setenv(G.ENV_HAIR, flag)
    key = "litolff:4/1/7/7"
    stem, group, h = _group(key, "glyph/4/1/7/7/3")
    views = _views(key)
    assert "glyph/4/1/7/7/8" in {k for k, _b in group}
    keep = G.heads_on_this_stem(views, h["glyph/4/1/7/7/3"], group)
    assert keep is not None and "glyph/4/1/7/7/8" not in keep
    assert not G.stands_a_hair_from_the_stem(views, h["glyph/4/1/7/7/8"], {1})
