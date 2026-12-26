"""ROADMAP 2.442 (STAGED ADJUDICATE: `beam_strokes._chain_members`, `beam_ink.join_count`), flag `OMR_STEM_ENDS_AT_ITS_OWN_BEAM`, landed ON 2026-12-12.

A STEM ENDS AT ITS OWN BEAM: the stem chain never walks past the outer edge of a beam its ink meets into another mark's stroke (unless the beam itself
cut the stem: the piece beyond meets that beam), and where the count cut the stem at its own beam the page reading at the stroke's far end (inside a
letter) is set aside.

Controls are REAL (CLAUDE rule 7): `fixtures/stem_ends_at_its_beam_2_442/controls.json` holds each head's cell stroke rows from the 20261210-night
records, re-adjudicated on this lane's tree. Each "fixed" head reads wrong OFF and as the print ON (the print: FINDINGS); each "never" head reads
the same both ways. No record, no PDF (fast tier)."""
from __future__ import annotations

import json
import os
import pathlib

import pytest

from tools.omr.staged import beam_ink as BI
from tools.omr.staged import beam_strokes as BS

FIXTURE = pathlib.Path(__file__).parent / "fixtures" / "stem_ends_at_its_beam_2_442" / "controls.json"
HEADS = {h["plate"] + ":" + h["head"]: h for h in json.loads(FIXTURE.read_text())["heads"]}

#: What the print shows (looked at on crops, FINDINGS): one beam at the stem's own tip.
FIXED = {
    "litolff:glyph/4/1/3/13/5": "three eighths under one beam; the chain crossed 3 px of paper into staff 2's beam",
    "litolff:glyph/12/1/2/9/6": "a beamed eighth chord; the chain walked past the beam into the next staff's stem",
    "litolff:glyph/7/0/1/4/4": "beamed eighths over 'piu f'; the chain walked past the beam into the letter i",
    "litolff:glyph/7/1/1/7/3": "a beamed eighth over 'ff'; chain past the beam and the page read inside the letter",
    "litolff:glyph/2/0/2/5/3": "a beamed eighth over 'ff'; the stem cut at its beam, the page read inside the letter",
}
#: Must not change: a half note with a short slab (not one beam: the page's 0 stands), a chord stem through a row of heads, the Litolff p4 bar
#: 4/1/2/4 (an eighth chord, read 1 both ways), a chord stem through a row of heads, a flagged stem (Litolff, Brahms), a quarter's stem (Brahms).
NEVER = ["litolff:glyph/4/0/2/0/7", "litolff:glyph/9/0/0/0/3", "litolff:glyph/4/1/2/4/0", "litolff:glyph/9/0/0/1/1",
         "litolff:glyph/15/1/9/17/0", "brahms:glyph/18/1/7/0/2", "brahms:glyph/2/0/1/2/1"]


def _view(d):
    d = dict(d)
    for k in ("box", "touches", "profile", "ends", "end_steps", "tip_columns"):
        if d.get(k) is not None:
            d[k] = tuple(tuple(t) if isinstance(t, list) else t for t in d[k])
    return BS.StrokeView(**d)


def _count(h, on, monkeypatch):
    monkeypatch.setenv(BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV, "1" if on else "0")
    monkeypatch.setenv(BI.END_NOTE_KEEPS_ITS_BEAM_ENV, "0")     # 2.663 rule A (default ON since 2026-12-25) reaches these three heads too: pinned OFF for this control (its own test covers it)
    views = [_view(v) for v in h["views"]]
    roles = {int(k): v for k, v in h["roles"].items()}
    got = BS.beam_count(views, roles, h["head_box"], h["side"] if h["side"] in ("up", "down") else None, finder_stem=h["finder_stem"],
                        other_heads=[tuple(o) for o in h.get("other_heads") or ()])
    got = BI.join_count(got, {v.ordinal: v for v in views})
    return [got.get("state"), got.get("certain"), got.get("possible")]


def test_flag_is_on_by_default(monkeypatch):
    monkeypatch.delenv(BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV, raising=False)
    assert BS.stem_ends_at_its_own_beam_enabled()
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV, off)
        assert not BS.stem_ends_at_its_own_beam_enabled()


@pytest.mark.parametrize("key", sorted(FIXED))
def test_fixed_reads_one_beam_on_and_not_off(key, monkeypatch):
    h = HEADS[key]
    off, on = _count(h, False, monkeypatch), _count(h, True, monkeypatch)
    assert off == h["off"] and off != ["read", 1, 1], (key, off)      # the control fails OFF
    assert on == ["read", 1, 1], (key, FIXED[key], on)


@pytest.mark.parametrize("key", NEVER)
def test_never_changes(key, monkeypatch):
    h = HEADS[key]
    assert _count(h, False, monkeypatch) == _count(h, True, monkeypatch) == h["off"]


def test_a_chord_stem_through_a_row_of_heads_is_still_followed(monkeypatch):
    """Litolff p9 0/0/1: a chord's stem through a row of heads run together (a slab 1.56 sp thick, the cell calls it a beam): not one beam thick,
    so the chain steps on through it, flag on or off. (The other exception -- a piece beyond a ONE-beam-thick stroke whose ink meets it -- has no
    real instance among the 188 captured heads of FINDINGS; it is not exercised by a real control.)"""
    h = HEADS["litolff:glyph/9/0/0/1/1"]
    views = [_view(v) for v in h["views"]]
    by = {v.ordinal: v for v in views}
    for on in (False, True):
        monkeypatch.setenv(BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV, "1" if on else "0")
        assert [m.ordinal for m in BS._chain_members(views, by[18], "down")][:2] == [18, 20]


def test_the_chain_stops_at_its_beam(monkeypatch):
    """Litolff p4 1/3/13: the up stem 34 ends at its beam (27); the 0.9 sp piece 35 of staff 2's beam beyond 3 px of paper is not followed ON."""
    h = HEADS["litolff:glyph/4/1/3/13/5"]
    views = [_view(v) for v in h["views"]]
    by = {v.ordinal: v for v in views}
    monkeypatch.setenv(BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV, "0")
    assert [m.ordinal for m in BS._chain_members(views, by[34], "up")] == [34, 35]
    monkeypatch.setenv(BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV, "1")
    assert [m.ordinal for m in BS._chain_members(views, by[34], "up")] == [34]


def test_reading_past_the_tip_is_set_aside_only_at_a_beam():
    """`join_count`'s pick: a cut stem whose tip stands at a one-beam-thick stroke keeps its count; elsewhere the page's reading stands."""
    beam = BS.StrokeView(ordinal=2, kind="horizontal", box=(0, 500, 400, 60), length=4.0, thickness=0.6, sagitta=0.0, angle=0.0, touches=(),
                         space_px=100.0)
    slab = BS.StrokeView(ordinal=3, kind="horizontal", box=(0, 500, 150, 60), length=1.5, thickness=0.6, sagitta=0.0, angle=0.0, touches=(),
                         space_px=100.0)
    stroke = BS.StrokeView(ordinal=1, kind="vertical", box=(100, 100, 30, 900), length=9.0, thickness=0.3, sagitta=0.0, angle=90.0,
                           touches=((2, 1.0),), space_px=100.0, page_beam={"bottom": {"state": "read", "certain": 0, "possible": 0, "why": "x"}})
    got = {"state": "read", "certain": 1, "possible": 1,
           "stems": [{"stem": 1, "side": "down", "certain": 1, "possible": 1, "causes": [], "beams": [2], "stem_box": [100, 100, 30, 460]}]}
    by = {1: stroke, 2: beam, 3: slab}
    old = os.environ.get(BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV)
    try:
        os.environ[BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV] = "1"
        assert BI.join_count(got, by)["certain"] == 1
        got2 = {**got, "stems": [{**got["stems"][0], "beams": [3]}]}
        assert BI.join_count(got2, by)["certain"] == 0
        os.environ[BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV] = "0"
        assert BI.join_count(got, by)["certain"] == 0
    finally:
        if old is None:
            os.environ.pop(BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV, None)
        else:
            os.environ[BS.STEM_ENDS_AT_ITS_OWN_BEAM_ENV] = old
