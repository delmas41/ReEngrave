"""ROADMAP 2.520 -- a stroke at the tip of a stem is a beam only if it IS a beam (flag `OMR_BEAM_IS_A_BEAM`, default ON since 2026-12-14). STAGED ADJUDICATE.

Controls from REAL page strokes (CLAUDE rule 7), cut from the 20261213-night record (`data/beam_is_a_beam_2_520.json.gz`: every page stroke within
12 staff spaces of the head, and the bar's other kept heads):
  * `flute9`: Brahms p1 Flute bar 9, the left Ab6 (a printed quarter): the page count read the bowl of a printed `p` (2.2 sp, 0.92 thick, joined to
    the stem's tip, and by the ink of the letter's own descender to a "second stem" that carries no note) as one beam. The control that must fail
    OFF and pass ON;
  * three heads whose real beam the page count reads (Brahms p26, Litolff p10 -- one of the seeded look's right eighths -- and p13): the beam
    reaches a second stem that stands on a head of the bar, and stays.
"""
from __future__ import annotations

import functools
import gzip
import json
import pathlib

from tools.omr.staged import beam_strokes as BS
from tools.omr.staged.adjudicators import rhythm as RH

DATA = pathlib.Path(__file__).parent / "data" / "beam_is_a_beam_2_520.json.gz"


@functools.lru_cache(maxsize=1)
def _fix():
    with gzip.open(DATA, "rt") as f:
        return json.load(f)


def _views(case):
    out = []
    for d in case["strokes"]:
        out.append(BS.StrokeView(
            ordinal=d["ordinal"], kind=d["kind"], box=tuple(float(v) for v in d["box"][:4]), length=float(d["length"]), thickness=float(d["thickness"]),
            sagitta=d.get("sagitta"), angle=float(d.get("angle") or 0.0), touches=tuple((int(a), float(b)) for a, b in d["touches"]),
            space_px=float(d["space_px"]), family=(d.get("family") or ""), profile=tuple(int(v) for v in d.get("profile") or ()),
            ends=tuple(float(v) for v in (d.get("ends") or ())[:4]), end_steps=tuple(float(v) for v in (d.get("end_steps") or ())[:2])))
    return out


def _count(name, side):
    case = _fix()[name]
    near = _views(case)
    role = BS.roles(near, face_join=True, trough=True, one_count=True)
    hb = tuple(case["head"])
    pg = BS.beam_count(near, role, hb, side, finder_stem=True)
    heads = [tuple(h) for h in case["kept_other_heads"]]
    return case, near, role, hb, pg, heads


def test_the_page_count_reads_the_p_as_a_beam_today():
    case, near, role, hb, pg, heads = _count("flute9", "up")
    assert pg["stems"][0]["stem"] == case["stem"] == 2573
    assert pg["stems"][0]["beams"] == [2425]                  # the control that fails: the bowl of the p is one beam level, OFF
    assert (pg["certain"], pg["possible"]) == (1, 1)
    assert role[2425]["stem_ordinals"] == [2434, 2573]        # ...because the letter's descender 2434 is counted as a second stem


def test_the_bowl_of_the_p_reaches_no_second_stem_on_a_head():
    case, near, role, hb, pg, heads = _count("flute9", "up")
    got = RH._beams_with_no_second_stem_on_a_head(near, role, 2573, "up", pg["stems"][0]["beams"], heads)
    assert [r["stroke"] for r in got] == [2425] and got[0]["other_stems"] == [2434]
    role2 = dict(role)
    role2[2425] = {**role[2425], "role": "other"}
    again = BS.beam_count(near, role2, hb, "up", finder_stem=True)
    assert again["stems"] and again["stems"][0]["beams"] == [] and (again["certain"], again["possible"]) == (0, 0)


def test_a_head_under_the_second_stem_keeps_the_beam():
    """The never: where the other stem stands on a head, the stroke is a beam. The same strokes with a head placed on the letter's descender."""
    case, near, role, hb, pg, heads = _count("flute9", "up")
    by = {v.ordinal: v for v in near}
    d = by[2434]
    foot = (d.box[0] - 6.0, d.box[1] + d.box[3] - 24.0, d.box[2] + 12.0, 30.0)
    assert RH._beams_with_no_second_stem_on_a_head(near, role, 2573, "up", [2425], heads + [foot]) == []


def test_real_beams_stay():
    for name, side in (("brahms_p26", "up"), ("litolff_p10", None), ("litolff_p13", None)):
        case, near, role, hb, pg, heads = _count(name, side)
        if not pg["stems"]:
            continue
        beams = list(dict.fromkeys(b for st in pg["stems"] for b in st["beams"]))
        assert beams, name
        assert RH._beams_with_no_second_stem_on_a_head(near, role, pg["stems"][0]["stem"], side or pg["stems"][0]["side"], beams, heads) == [], name


def test_the_flag_is_on_by_default(monkeypatch):
    monkeypatch.delenv("OMR_BEAM_IS_A_BEAM", raising=False)
    assert RH.beam_is_a_beam_enabled() is True
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv("OMR_BEAM_IS_A_BEAM", off)
        assert RH.beam_is_a_beam_enabled() is False, off
    monkeypatch.setenv("OMR_BEAM_IS_A_BEAM", "1")
    assert RH.beam_is_a_beam_enabled() is True
