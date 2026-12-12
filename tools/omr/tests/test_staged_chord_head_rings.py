"""ROADMAP 2.444 -- a chord's other half notes, found by their ring on a boxed head's stem (STAGED GATHER, `OMR_CHORD_HEAD_RINGS`).

Controls are REAL pixels of the Litolff plate (Beethoven 5/i, pp. 8/12/13), cut around the mark (`fixtures/chord_head_rings_2444.npz`,
crop px; `heads` are the head boxes the current main's GATHER filed there, `target` the mark):

* four half notes the print shows as a chord's second or third head on a boxed head's stem -- each FAILS with the flag off (no box
  holds it: nothing reads it) and PASSES on (one hollow ring found at the mark);
* five NEVER cases that must not become a head: two naturals and a sharp beside a boxed head, a letter, the inside of a C clef.
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import stem_end_heads as SEH
from tools.omr.staged.gather import head_interior_white, notehead_ink_under

FIX = pathlib.Path(__file__).parent / "fixtures" / "chord_head_rings_2444.npz"
SPACE = 15.75


def _cases():
    z = np.load(FIX)
    meta = json.loads(str(z["meta"]))
    return [(m, z[m["name"]]) for m in meta]


CASES = _cases()


def _held(m, heads):
    tx, ty = m["target"]
    return [h for h in heads if h[0] - 2 <= tx <= h[2] + 2 and h[1] - 2 <= ty <= h[3] + 2]


def _on(m, b):
    seen = [list(h) for h in m["heads"]]
    got = []
    for h in m["heads"]:
        for r in SEH.chord_rings_beside_head(b, h, SPACE, seen, [], head_interior_white, notehead_ink_under):
            seen.append(r["rim_box"])
            got.append(r)
    return got


def _at_target(m, got):
    tx, ty = m["target"]
    return [r for r in got if abs(r["white"]["cx"] - tx) <= 10 and abs(r["white"]["cy"] - ty) <= 10]


REAL = [c for c in CASES if c[0]["kind"] == "real"]
NEVER = [c for c in CASES if c[0]["kind"] == "never"]


@pytest.mark.parametrize("m,b", REAL, ids=[c[0]["name"] for c in REAL])
def test_chord_half_fails_off_passes_on(m, b):
    assert not _held(m, m["heads"]), "flag off: a box already holds it, so it is not this reader's"
    at = _at_target(m, _on(m, b))
    assert len(at) == 1
    r = at[0]
    assert r["value"] == "hollow"
    # about a staff space tall and a head wide; joined to the boxed head by one stem of ink
    w, h = r["extent_sp"]
    assert 1.0 <= w <= 2.0 and 0.9 <= h <= 1.7
    assert r["stem"]["length_sp"] >= SEH.CHORD_STEM_MIN_SP


@pytest.mark.parametrize("m,b", NEVER, ids=[c[0]["name"] for c in NEVER])
def test_never_cases_unchanged(m, b):
    assert not _at_target(m, _on(m, b))


def test_lean_guard_can_fail():
    """The control can fail: a half note's white leans; with the lean band moved off it, the real chord half is not read."""
    real = REAL[0]
    m, b = real
    keep = SEH.HOLE_LEAN_DEG
    try:
        SEH.HOLE_LEAN_DEG = (80.0, 90.0)          # nothing a half note's white does
        assert not _at_target(m, _on(m, b))
    finally:
        SEH.HOLE_LEAN_DEG = keep


def test_stem_by_ink_is_required():
    m, b = REAL[0]
    keep = SEH.CHORD_STEM_MIN_SP
    try:
        SEH.CHORD_STEM_MIN_SP = 50.0               # no stroke on the page is that long
        assert not _at_target(m, _on(m, b))
    finally:
        SEH.CHORD_STEM_MIN_SP = keep


def test_a_head_already_boxed_is_never_read_again():
    m, b = REAL[0]
    tx, ty = m["target"]
    boxed = dict(m, heads=list(m["heads"]) + [[tx - 10, ty - 8, tx + 10, ty + 8]])
    assert not _at_target(m, _on(boxed, b))


def test_flag_default_off(monkeypatch):
    monkeypatch.delenv(SEH.CHORD_RINGS_ENV, raising=False)
    assert not SEH.chord_rings_enabled()
    monkeypatch.setenv(SEH.CHORD_RINGS_ENV, "1")
    assert SEH.chord_rings_enabled()


def test_is_ink_only_names_the_chord_ring():
    assert SEH.is_ink_only({"source": SEH.CHORD_RING_SOURCE})
    assert not SEH.is_ink_only({"source": "detector"})


GAPS = [c for c in NEVER if c[0]["name"].startswith(("p12_1267_864_gap", "p13_2185_742_gap"))]


@pytest.mark.parametrize("m,b", GAPS, ids=[c[0]["name"] for c in GAPS])
def test_a_gap_against_a_line_fails_without_the_guard(m, b, monkeypatch):
    """The page read's one wrong pitch (p12: the white between the staff line, the stem and a head ON the line, read as a head in
    the space above) and a gap under a head: refused by `closed_by_a_line_alone`, taken without it -- the control can fail."""
    assert not _at_target(m, _on(m, b))
    monkeypatch.setattr(SEH, "closed_by_a_line_alone", lambda *a, **k: None)
    assert _at_target(m, _on(m, b))
