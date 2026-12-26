"""ROADMAP 2.423 (STAGED GATHER, `beam_ink._not_a_beam` in `beam_ink.read_end`, flag `OMR_BEAM_JOINS_STEMS`, built OFF, now default ON). A BEAM JOINS STEMS.

The rule (Sean 2026-12-10, 2.419: *"beams are unique because they have stems attached to them at the edge of its unique thickness, both in the front and
behind"*; page-facts, Sean 2026-10-09: *"A beam must not only connect to its note but also to another note"*): band ink at a stem's tip that is joined by
ink to no second stem front and back is not a beam -- a dynamic's letter, a slur crossing the tip, tremolo slashes no claim holds -- and the tip reads no
beam there. Never: a real beam lost; an end standing at a notehead moved (it may be the stem's foot); a stroke too short to tell its tip from its foot
moved.

Cause (main a70db3fa4, one-page gathers of Litolff 2, 4 and Brahms 11, 15): each false band is a mark another reader SAW (a dynamicF box on the ff, a
slur, the slashes) but no claim held at the time the beam pass read, so its ink stood as band ink; and the pass asked of the band at a tip only that it
touch some other upright more than half a space away (`_side`'s "outer joins"), or, joining none, that it be longer than a flag -- held "cannot tell" --
never Sean's witness, stems front and back, which 2.419 asked only of a thin level and of the reach past a stem's end.

Controls are REAL (CLAUDE rule 7), `fixtures/beam_joins_stems_2_423/` (`benchmarks/beams-on-the-page-2026-12/dev/make_fixture_2423.py`): crops of the
band-ink inputs as the beam pass saw them round a note's tip end, the page's notehead boxes in the crop, the page's beam measure, and the full page's
own reading there. No record, no gather, no PDF."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import beam_ink as BI

HERE = pathlib.Path(__file__).parent / "fixtures" / "beam_joins_stems_2_423"
DOC = json.loads((HERE / "controls.json").read_text())
CROPS = np.load(HERE / "crops.npz")
CASES = {c["name"]: c for c in DOC["cases"]}
FIXED = sorted(n for n in CASES if n.startswith("fix_"))
KEPT = sorted(n for n in CASES if n.startswith("keep_"))


def _arr(c, k):
    h, w = c["shape"]
    return np.unpackbits(CROPS[c["name"] + "_" + k], axis=1)[:, :w].astype(bool)


def read(c, monkeypatch, rule=True, heads=True):
    monkeypatch.setenv(BI.JOINS_ENV, "1" if rule else "0")
    pm = DOC["pages"]["%s_%d" % (c["plate"], c["page_index"])]
    sp = pm["sp"]
    page = BI.prepare(_arr(c, "ink"), sp, claimed=_arr(c, "claimed"), raw=_arr(c, "raw"), t=pm["t0"], letters=_arr(c, "letters"),
                      slashes=_arr(c, "slashes"))
    page.t, page.p = pm["t"], pm["p"]
    page.head_boxes = c["head_boxes"] if heads else []
    return BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"], length_px=c["length_px"])


def _beams(r):
    return r["state"], r["certain"], r["possible"]


def test_the_fixture_holds_both_kinds():
    assert len(FIXED) >= 5 and len(KEPT) >= 6


def test_the_switch_is_default_on(monkeypatch):
    monkeypatch.delenv(BI.JOINS_ENV, raising=False)
    assert BI.joins_rule_enabled()
    for on in ("1", "true", "yes", "on"):
        monkeypatch.setenv(BI.JOINS_ENV, on)
        assert BI.joins_rule_enabled()
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(BI.JOINS_ENV, off)
        assert not BI.joins_rule_enabled()


@pytest.mark.parametrize("name", sorted(CASES))
def test_the_crop_reads_as_the_page_did_with_the_rule_off(name, monkeypatch):
    """The crop stands for the page: with the rule off it reads what the full page's gather filed at this end."""
    c = CASES[name]
    r, pr = read(c, monkeypatch, rule=False), c["page_reading"]
    assert _beams(r) == (pr["state"], pr["certain"], pr["possible"])


@pytest.mark.parametrize("name", FIXED)
def test_off_the_mark_reads_as_a_beam_or_cannot_tell(name, monkeypatch):
    """The control can fail: with the rule off the letter / slur / slashes at the tip read a beam, or 'cannot tell'."""
    off = read(CASES[name], monkeypatch, rule=False)
    assert off["possible"] >= 1


@pytest.mark.parametrize("name", FIXED)
def test_on_a_band_joined_to_no_second_stem_is_no_beam(name, monkeypatch):
    on = read(CASES[name], monkeypatch)
    assert _beams(on) == ("read", 0, CASES[name]["truth"]), on
    assert on["not_a_beam"] and all(s["possible"] >= 1 for s in on["not_a_beam"])


@pytest.mark.parametrize("name", KEPT)
def test_a_kept_reading_stays(name, monkeypatch):
    """A beam joined to stems front and back keeps its count; an end at a head, a short stroke and another cause's reading do not move."""
    c = CASES[name]
    off, on = read(c, monkeypatch, rule=False), read(c, monkeypatch)
    assert _beams(on) == _beams(off)
    assert not on.get("not_a_beam")
    if c["truth"] is not None:
        assert _beams(on) == ("read", c["truth"], c["truth"])


def test_the_head_guard_can_fail(monkeypatch):
    """Litolff 2/0/8/13/9: the beam count is read at the HEADS (the stem goes up to its beam); with no head boxes to tell that end may be the stem's
    foot, the heads' ink is ruled 'no beam' -- and the eighth would be written a quarter."""
    c = CASES["keep_foot_lit_2_0_8_13_9"]
    assert _beams(read(c, monkeypatch, heads=False)) == ("read", 0, 0)


def test_the_short_stroke_guard_can_fail(monkeypatch):
    """Litolff 2/1/4/14/6: a hollow head's rim (1.5 sp) taken for the stem; were a stroke that short read for its tip, the other head's rim at its end
    would be ruled 'no beam'."""
    c = CASES["keep_short_lit_2_1_4_14_6"]
    monkeypatch.setattr(BI, "OWN_STROKE_MIN_SPACES", 1.0)
    assert _beams(read(c, monkeypatch)) == ("read", 0, 0)


def test_no_head_boxes_on_the_page_decides_nothing(monkeypatch):
    """A page that carries no head boxes (`head_boxes` None: nothing to tell a tip from a foot by) moves no reading."""
    c = CASES["fix_slur_15_1_12_9_3"]
    monkeypatch.setenv(BI.JOINS_ENV, "1")
    pm = DOC["pages"]["brahms_15"]
    page = BI.prepare(_arr(c, "ink"), pm["sp"], claimed=_arr(c, "claimed"), raw=_arr(c, "raw"), t=pm["t0"], letters=_arr(c, "letters"),
                      slashes=_arr(c, "slashes"))
    page.t, page.p = pm["t"], pm["p"]
    r = BI.read_end(page, c["stem_x"][0], c["stem_x"][1], c["end_y"], c["end"], length_px=c["length_px"])
    assert _beams(r) == ("narrowed", 0, 1)
