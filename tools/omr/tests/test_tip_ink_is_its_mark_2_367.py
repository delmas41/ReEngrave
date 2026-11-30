"""ROADMAP 2.367 -- ink at a stem tip that belongs to another mark is not a beam (flag `OMR_TIP_INK_IS_ITS_MARK`, default ON since 2026-11-29). STAGED ADJUDICATE.

Controls from REAL judged pixels (CLAUDE rule 7), each shown to fail against the old behaviour (flag OFF):
  * Sean's group-B dotted quarters (`out/print/tip-ink-2/answers_groupB.json`, `out/print/step0-notes/`): the run's own rows of their cells
    (Brahms pages re-gathered on main with 2.365/2.366 ON, `data/tip_ink_2_367.json.gz`: each cell's `Q.STROKE` rows, its `Q.STROKE_OWNER`
    verdict and the note's glyph box). OFF the count is narrowed `claimed_ink_at_tip`; ON it reads NO beam (the dotted quarter).
  * The must-stay cases, from 2.365's fixture (`data/beam_ink_2_365.json.gz`, the 20261127-night rows, owner re-run with 2.365/2.366 ON):
    Sean's real beams (tiles 3-8, 11, 14, 17, 20-22) still count ONE beam; his beam corners (tiles 9, 23 -- Litolff p8 1/1/0, the 2.318 r6
    case `claimed_ink_at_tip` was built for, and p13 1/8/8: a `dynamic_letters` area over a short flat corner), the staff line (1, 10, 18),
    the f of sf (13: a detector box), the hairpin of tile 15 (2.365's beam test passes on it), the beam under a false head box (Litolff p2
    13/1, the 2.318 r4 case) and under a hairpin trace in the old gather (tiles 19, 24) stay exactly as OFF.
"""
from __future__ import annotations

import dataclasses
import functools
import gzip
import json
import pathlib

import pytest

DATA = pathlib.Path(__file__).parent / "data" / "tip_ink_2_367.json.gz"
FLAG = "OMR_TIP_INK_IS_ITS_MARK"


# ── the must-stay cases (2.365's fixture) ────────────────────────────────────────────────────────────────────────────────────────────────
def _t365():
    from tools.omr.tests import test_beam_ink_not_held_2_365 as T
    return T


@functools.lru_cache(maxsize=2)
def _owner365(plate: str):
    from tools.omr.staged import claim_readout as CR
    T = _t365()
    return CR.owner_verdicts(T._rows()[plate], {"OMR_BEAM_INK_NOT_HELD": "1", "OMR_BEAM_INK_FALSE_HEAD": "1"})


def _settle(views, detail, raw):
    from tools.omr.staged import beam_strokes as BS
    st = (detail or {}).get("strokes") or {}
    return [dataclasses.replace(s, settled=BS.settled_mark(st.get(str(s.ordinal)) or (), raw[s.ordinal]))
            if s.kind in ("owned", "contested") else s for s in views]


def _count365(plate: str, glyph: str, on: bool):
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.staged.record import STROKE_GLYPH_BASE
    T = _t365()
    ck = tuple(int(x) for x in glyph.split("/")[1:5])
    rows = T._rows()[plate]["observations"]
    box = next(o["value"] for o in rows if o["quantity"] == "glyph_box" and o["subject"] == glyph)
    det = _owner365(plate).get(ck)
    v = T._views(plate, ck, det)
    if on:
        raw = {int(o["subject"].split("/")[5]) - STROKE_GLYPH_BASE: str(o["value"]) for o in rows
               if o["quantity"] == "stroke" and o["subject"].startswith("glyph/%d/%d/%d/%d/" % ck)}
        v = _settle(v, det, raw)
    got = BS.beam_count(v, BS.roles(v, face_join=True, trough=True, one_count=True), box[1:5], T.SIDE.get(glyph))
    return got["state"], got["certain"], got["possible"], sorted({c for s in got["stems"] for c in s.get("causes", [])})


#: notes whose tip ink must stay as today (Sean's tiles; the two protected cases)
STAY = {
    "litolff": ["glyph/8/1/1/0/2", "glyph/8/1/1/0/10",              # tile 9, beam corner under a dynamic_letters area (2.318 r6 case p8 1/1/0)
                "glyph/13/1/8/8/2", "glyph/13/1/8/8/14",            # tile 23, beam corner under a dynamic_letters area
                "glyph/12/0/2/6/0", "glyph/12/0/2/6/1", "glyph/12/0/2/6/2", "glyph/12/0/2/6/4",   # tiles 1, 10, 18: a staff line held by an arc box
                "glyph/14/1/8/10/3",                                # tile 13: the f of sf, a dynamicF box
                "glyph/13/1/10/0/3", "glyph/13/1/10/0/4", "glyph/13/1/10/0/5"],                   # tiles 19, 24 (old gather): 2.365 calls it a beam
    "brahms": ["glyph/13/1/2/4/1", "glyph/13/1/2/4/6",              # tile 15: a hairpin arm 2.365's beam test passes (two stems end on it)
               "glyph/25/0/9/0/6"],                                 # a beam under a head box (not_one_head)
}


#: the 2.318 r4 case (Litolff p2 13/1: a beam piece under a false head box, Sean's judged eighths), released by 2.366 (b): still one beam ON
P2_13_1 = ["glyph/2/1/5/13/0", "glyph/2/1/5/13/1", "glyph/2/1/5/13/2", "glyph/2/1/5/13/4"]


def test_real_beams_still_count_one_beam_on():
    T = _t365()
    for plate, glyphs in list(T.BEAM_NOTES.items()) + [("litolff", P2_13_1)]:
        for g in glyphs:
            assert _count365(plate, g, True) == _count365(plate, g, False) == ("read", 1, 1, []), g


def test_corners_staff_line_box_claims_and_beam_tested_ink_stay_as_today():
    for plate, glyphs in STAY.items():
        for g in glyphs:
            off = _count365(plate, g, False)
            assert off[0] == "narrowed" and "claimed_ink_at_tip" in off[3], (g, off)
            assert _count365(plate, g, True) == off, g


#: notes the rule decides on 2.365's fixture that Sean has NOT given a value for (his tiles named only the ink): the lane's sheet asks them
DECIDED_UNJUDGED = {"brahms": {"glyph/6/1/1/8/0": "word", "glyph/6/1/1/8/5": "word",          # tiles 2, 12: "the d of dim."
                               "glyph/6/0/3/7/7": "hairpin_trace"}}                            # tile 16: "a hairpin"


def test_d_of_dim_and_tile_16_hairpin_read_no_beam_on():
    for plate, gs in DECIDED_UNJUDGED.items():
        for g in gs:
            assert _count365(plate, g, False) == ("narrowed", 0, 1, ["claimed_ink_at_tip"]), g
            assert _count365(plate, g, True) == ("read", 0, 0, []), g


# ── Sean's group-B dotted quarters (re-gathered rows) ───────────────────────────────────────────────────────────────────────────────────
@functools.lru_cache(maxsize=1)
def _fx():
    return json.load(gzip.open(DATA, "rt"))


def _count_fx(glyph: str, on: bool):
    from tools.omr.staged import beam_strokes as BS
    from tools.omr.staged.record import STROKE_GLYPH_BASE
    fx = _fx()
    ck = "/".join(glyph.split("/")[1:5])
    c = fx["cells"][ck]
    st = (c["owner"] or {}).get("strokes") or {}
    val = c["owner_value"] or {}
    mask = {int(o): "owned" for o in val.get("owned") or ()}
    mask.update({int(o): "contested" for o in val.get("contested") or ()})
    views = []
    for r in c["strokes"]:
        o = int(r["subject"].split("/")[5]) - STROKE_GLYPH_BASE
        d = r["detail"]
        row = st.get(str(o))
        views.append(BS.StrokeView(cut=str(d.get("cut") or ""), family=(row[1] if (row and o in mask) else ""), ordinal=o,
                                   kind=mask.get(o, str(r["value"])), box=tuple(float(v) for v in d["stroke_box"][:4]),
                                   length=float(d.get("length_spaces") or 0), thickness=float(d.get("thickness_spaces") or 0),
                                   sagitta=d.get("sagitta_spaces"), angle=float(d.get("angle_deg") or 0),
                                   touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())),
                                   space_px=float(d.get("staff_space_local_px") or 0), row_id=r["id"],
                                   profile=tuple(int(v) for v in (d.get("profile_sixteenths") or ())),
                                   ends=tuple(float(v) for v in (d.get("ends") or ())[:4]),
                                   end_steps=tuple(float(v) for v in (d.get("end_steps_from_top") or ())[:2]),
                                   tip_columns=tuple(d.get("tip_columns") or ()),
                                   settled=(BS.settled_mark(row or (), str(r["value"])) if on and o in mask else "")))
    n = fx["notes"][glyph]
    got = BS.beam_count(views, BS.roles(views, face_join=True, trough=True, one_count=True), n["box"], n["side"])
    return got["state"], got["certain"], got["possible"], sorted({c_ for s in got["stems"] for c_ in s.get("causes", [])})


def _judged_dotted_quarters():
    fx = _fx()
    return sorted(g for g, n in fx["notes"].items() if n["judged"] == "dotted quarter" and n["expect_on"] == "no_beam")


def test_fixture_holds_sean_s_judged_notes():
    # 7 judged dotted quarters the rule decides (hairpin traces on p7, p13, p21; the word "a2" on p5); 4 judged ones it leaves (below)
    assert len(_judged_dotted_quarters()) == 7


def test_sean_s_dotted_quarters_read_no_beam_on_and_are_narrowed_off():
    fx = _fx()
    for g in _judged_dotted_quarters():
        assert _count_fx(g, False) == ("narrowed", 0, 1, ["claimed_ink_at_tip"]), g          # the old behaviour: the control fails here
        assert _count_fx(g, True) == ("read", 0, 0, []), (g, fx["notes"][g]["settled_as"])


def test_held_group_b_notes_stay_narrowed_on():
    """Group-B notes whose tip ink 2.365's beam test calls a beam (a hairpin arm two stems end on) stay as OFF: the rule never overrides it."""
    fx = _fx()
    for g, n in fx["notes"].items():
        if n["expect_on"] == "stay":
            assert _count_fx(g, True) == _count_fx(g, False), g


def test_settled_mark_never_a_box_a_straight_letter_piece_or_a_beam():
    from tools.omr.staged import beam_strokes as BS
    area = ["obs:1", "word", "word", "clear", "area", "area"]
    assert BS.settled_mark(["decided", "word", ["obs:1"], "area", [area]], "blob") == "word"
    assert BS.settled_mark(["decided", "word", ["obs:1"], "area", [area]], "horizontal") == ""          # a beam corner under a word area
    assert BS.settled_mark(["decided", "dynamic", ["g"], "shape", [["g", "dynamic", "dynamicF", "clear", "named", "named"]]], "blob") == ""
    hp = ["obs:2", "hairpin_trace", "hairpin", "clear", "area", "area"]
    assert BS.settled_mark(["decided", "hairpin_trace", ["obs:2"], "area", [hp]], "horizontal") == "hairpin_trace"
    assert BS.settled_mark(["decided", "hairpin_trace", ["obs:2"], "area", [hp, ["beam_ink", "beam", "", "no", "beam_joins_stem_ends",
                                                                               "beam_ink"]]], "horizontal") == ""
    assert BS.settled_mark(["decided", "arc_trace", ["obs:3"], "area", [["obs:3", "arc_trace", "arc", "clear", "area", "area"]]], "curve") == ""
    assert BS.settled_mark(["contested", "word", ["obs:1"], "area", [area]], "blob") == ""


def test_flag_default_on(monkeypatch):
    from tools.omr.staged import beam_strokes as BS
    monkeypatch.delenv(FLAG, raising=False)
    assert BS.tip_ink_is_its_mark_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(FLAG, off)
        assert not BS.tip_ink_is_its_mark_enabled()
    monkeypatch.setenv(FLAG, "1")
    assert BS.tip_ink_is_its_mark_enabled()
