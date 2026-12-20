"""ROADMAP 2.568 (`OMR_CANNOT_TELL_NEVER_OVERTURNS`, landed ON 2026-12-16): a note's length once read is not reopened by a reader that cannot tell.

Rule 1: where the stem's own stroke count read its tip and the page beam band reader cannot tell, the count stands -- never where the band
reads a count of its own, never where the stem's own count was open. Rule 2: where the stem reader joined a stem to the head and the beam
counter's own search finds no stroke at the head, the counter counts the beams on THAT stem -- never a stem nobody joined.

Controls from REAL rows: rule 1 on the readings the 20261216-night record holds for Litolff p2 Viola bar 38 (glyph/2/1/9/4/8, Sean: an
eighth; the stem's own count 1, the band "3 or 4"); rule 2 on every stroke of Brahms p1 Timpani bar 8 from the same night's record
(glyph/1/0/8/0/13, Sean: an eighth). Each control fails with the rule off (the OFF arm is the inverted rule: the open reading wins)."""
import json
import os
from types import SimpleNamespace

import pytest

from tools.omr.staged import beam_ink as BI
from tools.omr.staged import beam_strokes as BS
from tools.omr.staged.adjudicators.rhythm import _owner_mask

FX = os.path.join(os.path.dirname(__file__), "data", "brahms_p1_timpani_b8_strokes_2568.json")
ENV = BS.CANNOT_TELL_ENV


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(ENV, "1")


@pytest.fixture
def off(monkeypatch):
    monkeypatch.setenv(ENV, "0")          # default is ON since 2026-12-16; the off arm sets it explicitly


# ---------------------------------------------------------------- rule 1 (tile 8's real readings)

def _tile8(page_reading):
    """The one beam count's stem as the night record filed it before the page join (`was` [1, 1, []]), and its stroke view carrying the
    band reader's reading at the tip (stem down: the bottom end)."""
    box = (800.0, 606.0, 19.0, 331.0)
    view = SimpleNamespace(box=box, page_beam={"bottom": page_reading, "top": None})
    st = {"stem": 28, "side": "down", "certain": 1, "possible": 1, "causes": [], "stem_box": list(box), "beams": [6]}
    got = {"state": "read", "certain": 1, "possible": 1, "why": "", "stems": [st], "side": "down"}
    return got, {28: view}


OPEN = {"state": "narrowed", "certain": 3, "possible": 4, "why": "open", "tip_y": 3485}


def test_rule1_off_the_open_band_reopens_the_eighth(off):
    got, by_o = _tile8(OPEN)
    out = BI.join_count(got, by_o)
    assert (out["state"], out["certain"], out["possible"]) == ("narrowed", 3, 4)     # 32nd or 64th: neither right (Sean: an eighth)


def test_rule1_on_the_stems_own_count_stands(on):
    got, by_o = _tile8(OPEN)
    out = BI.join_count(got, by_o)
    assert (out["state"], out["certain"], out["possible"]) == ("read", 1, 1)
    assert out["stems"][0]["page_beam_cannot_tell"]["why"] == "open"               # shown, not taken


def test_rule1_never_where_the_band_reads_a_count(on):
    got, by_o = _tile8({"state": "read", "certain": 2, "possible": 2, "why": "", "tip_y": 3485})
    out = BI.join_count(got, by_o)
    assert (out["certain"], out["possible"]) == (2, 2)                                # two answers: not chosen between here


def test_rule1_never_where_the_stems_own_count_was_open(on):
    got, by_o = _tile8(OPEN)
    got["stems"][0].update(certain=1, possible=2, causes=["stub"])
    got.update(state="narrowed", certain=1, possible=2)
    out = BI.join_count(got, by_o)
    assert (out["certain"], out["possible"]) == (3, 4)


# ---------------------------------------------------------------- rule 2 (tile 1's real strokes)

def _views(owned=True, fx_path=FX):
    fx = json.load(open(fx_path))
    mask = _owner_mask(SimpleNamespace(value=fx["owner_value"])) if owned else {}
    base = 375000
    views = []
    for r in fx["strokes"]:
        d = r["detail"]
        o = int(r["subject"].split("/")[-1]) - base
        views.append(BS.StrokeView(
            ordinal=o, kind=mask.get(o, str(r["value"])), box=tuple(float(v) for v in d["stroke_box"][:4]),
            length=float(d.get("length_spaces") or 0.0), thickness=float(d.get("thickness_spaces") or 0.0),
            sagitta=d.get("sagitta_spaces"), angle=float(d.get("angle_deg") or 0.0),
            touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())), space_px=float(d.get("staff_space_local_px") or 0.0),
            row_id=r["id"], profile=tuple(int(v) for v in (d.get("profile_sixteenths") or ())),
            ends=tuple(float(v) for v in (d.get("ends") or ())[:4]), end_steps=tuple(float(v) for v in (d.get("end_steps_from_top") or ())[:2])))
    return fx, views


def _count(fx, views, joined):
    role = BS.roles(views, face_join=True, trough=True, one_count=True)
    return BS.beam_count(views, role, fx["head_box"], fx["side"], finder_stem=True, joined_stem_boxes=joined)


def test_rule2_tile1_off_the_counter_finds_no_stem(off):
    fx, views = _views()
    got = _count(fx, views, [fx["joined_stem_box"]])
    assert got["state"] == "silent" and got["why"] == "no_vertical_touches_the_head"


def test_rule2_tile1_never_takes_a_stroke_another_mark_claimed(on):
    # The CAUSE on tile 1: the stem's stroke (ordinal 73) is owned by a quarter-rest box of the staff above (glyph/1/0/7/0/10), which is
    # itself refused later (`rest_clipped_by_crop`). Rule 2 never takes claimed ink (claim order): tile 1 stays open ON.
    fx, views = _views()
    assert {v.ordinal: v.kind for v in views}[73] == "owned"
    got = _count(fx, views, [fx["joined_stem_box"]])
    assert got["state"] == "silent"


def test_tile1_with_the_claim_lifted_the_stem_carries_one_beam(off):
    # what the refused rest's claim hides: with no owner the counter finds the stem itself and reads one beam -- Sean's eighth
    fx, views = _views(owned=False)
    got = _count(fx, views, [])
    assert (got["state"], got["certain"], got["possible"]) == ("read", 1, 1)


def test_rule2_never_a_stem_nobody_joined(on):
    fx, views = _views()
    got = _count(fx, views, [])
    assert got["state"] == "silent"


def test_rule2_never_a_stroke_the_map_does_not_hold_there(on):
    fx, views = _views()
    got = _count(fx, views, [[5.0, 5.0, 2.0, 40.0]])                                   # a joined box with no vertical stroke at its place
    assert got["state"] == "silent"
