"""ROADMAP 2.438 -- a hollow head is a head, found by its ring of ink at a staff step (STAGED GATHER, `OMR_HOLLOW_HEAD_AT_STEM_END`).

Controls are REAL pixels of the Litolff plate (Beethoven 5/i), cut around the stem whose end is read
(`fixtures/hollow_head_at_stem_end_2438.npz`, page px with the crop origin):

* three half notes the print shows -- each FAILS with the flag off (the tip read gives a black sliver, or the stroke is never
  looked at: the stem finder refused it) and PASSES on (a hollow one-head ring at the stem's end);
* five NEVER cases that must not become a hollow head: the digits "98" and a letter c at a refused stroke, a natural at a stem's
  end, a rest's box at a refused stroke, and a black head (never re-read).
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import stem_end_heads as SEH
from tools.omr.staged.gather import head_interior_white, notehead_ink_under

FIX = pathlib.Path(__file__).parent / "fixtures" / "hollow_head_at_stem_end_2438.npz"


def _cases():
    z = np.load(FIX)
    meta = json.loads(str(z["meta"]))
    return [(m, z[m["name"]]) for m in meta]


CASES = _cases()
IDS = [m["name"] for m, _ in CASES]


def _off(m, b):
    """Flag off: a refused stroke is never read; a stem's end is read at its CV tip."""
    if m["refused_stroke"]:
        return {"head": False, "value": None}
    return SEH.ink_head_at_end(b, tuple(m["stem"]), m["end"], m["space_px"], [], head_interior_white, notehead_ink_under)


def _on(m, b):
    """Flag on, as `gather._stem_end_head_ink` reads it."""
    tip = _off(m, b) if not m["refused_stroke"] else SEH.ink_head_at_end(
        b, tuple(m["stem"]), m["end"], m["space_px"], [], head_interior_white, notehead_ink_under)
    ink = SEH.hollow_head_at_end(b, tuple(m["stem"]), m["end"], m["space_px"], [], head_interior_white, notehead_ink_under,
                                 tip=tip, tip_must_lean=m["refused_stroke"])
    if m["refused_stroke"] and ink["head"] and ink.get("value") != "hollow":
        ink = dict(ink, head=False, why="refused_stroke_needs_a_ring")
    return ink


def _is_hollow(r):
    return bool(r.get("head")) and r.get("value") == "hollow"


@pytest.mark.parametrize("m,b", [c for c in CASES if c[0]["expect"] == "hollow"], ids=[i for i, c in zip(IDS, CASES) if c[0]["expect"] == "hollow"])
def test_half_note_fails_off_passes_on(m, b):
    assert not _is_hollow(_off(m, b))
    on = _on(m, b)
    assert _is_hollow(on), on.get("why")
    # the ring stands at this end of the stem and is about a staff space tall (an oval ring at a staff step)
    w, h = on["extent_sp"]
    assert 1.0 <= w <= 2.0 and 0.9 <= h <= 1.7
    assert SEH.at_stem_end(on["trimmed"], SEH._PageStem(*m["stem"]), m["space_px"]) == m["end"]


@pytest.mark.parametrize("m,b", [c for c in CASES if c[0]["expect"] != "hollow"], ids=[i for i, c in zip(IDS, CASES) if c[0]["expect"] != "hollow"])
def test_never_cases_do_not_become_a_hollow_head(m, b):
    off, on = _off(m, b), _on(m, b)
    assert not _is_hollow(on)
    if m["expect"] == "none":
        assert not on["head"]
    if m["expect"] == "filled":                      # a black head is never re-read: the tip's read, unchanged
        assert off["head"] and off["value"] == "filled"
        assert on == off


def test_tip_read_hollow_digit_is_refused_by_its_inside():
    """The digit "98" reads a hollow one-head ring at the refused stroke's tip; its insides are round, never leaning."""
    m, b = next(c for c in CASES if c[0]["name"].startswith("never_digit"))
    tip = SEH.ink_head_at_end(b, tuple(m["stem"]), m["end"], m["space_px"], [], head_interior_white, notehead_ink_under)
    assert _is_hollow(tip)                           # the case the lean rule exists for
    assert not SEH.inside_leans(b, tip.get("rim_box") or tip["trimmed"], m["space_px"])


def test_half_note_inside_leans():
    for m, b in CASES:
        if m["expect"] == "hollow":
            on = _on(m, b)
            assert SEH.inside_leans(b, on.get("rim_box") or on["trimmed"], m["space_px"]), m["name"]


def test_flag_default_off(monkeypatch):
    monkeypatch.delenv(SEH.HOLLOW_AT_STEM_END_ENV, raising=False)
    assert not SEH.hollow_enabled()
    for v in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(SEH.HOLLOW_AT_STEM_END_ENV, v)
        assert not SEH.hollow_enabled()
    monkeypatch.setenv(SEH.HOLLOW_AT_STEM_END_ENV, "1")
    assert SEH.hollow_enabled()


def test_refused_strokes_are_only_the_two_refusals():
    class C:
        def __init__(self, outcome):
            self.x, self.y, self.w, self.h, self.outcome = 1, 2, 3, 40, outcome
    got = SEH.strokes_refused_for_want_of_a_head([C(o) for o in SEH.REFUSED_FOR_WANT_OF_A_HEAD] + [C("accepted"), C("too short")])
    assert [g.outcome for g in got] == list(SEH.REFUSED_FOR_WANT_OF_A_HEAD)
    assert all(g.refused_for_want_of_a_head for g in got)


def test_a_box_over_two_heads_is_not_the_rings_box():
    """Litolff 11/1/3/3 (page 11, the 20261211 page read): the 0.05 re-run box over two hollow heads on one stem (2.5 x 4.2 sp) held
    the upper ring and was written, pitched from its centre between the heads. The ring's own box is the head; a head-sized box is."""
    ring = {"head": True, "value": "hollow", "rim_box": [890, 2361, 916, 2378], "trimmed": [890, 2361, 916, 2378]}
    assert not SEH.box_is_one_ring([877.3, 2359.6, 916.7, 2426.3], ring, 15.75)
    assert SEH.box_is_one_ring([888.0, 2359.0, 917.0, 2380.0], ring, 15.75)
