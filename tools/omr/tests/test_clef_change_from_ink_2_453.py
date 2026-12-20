"""ROADMAP 2.453 -- a clef changed mid-line is read from its own ink (`OMR_CLEF_CHANGE_FROM_INK`, default ON), STAGED GATHER
(`clef_pagewide.f_joint_scan` / `f_joint_read`, `c_bars`, `read_g`).

THE CAUSE (2.451 census, Brahms, the 20261210-night record): ten clef changes printed inside a line were missed and 85 notes pitched from
the clef before them. Breitkopf prints a change small and crowded: an F clef's curve is crossed by the rest before it, its dots touch the
natural or the chord after it -- so the dot PAIR (separate pieces) is not found and the page's body alone, with the touching ink counted
against it, scores 0.35-0.45 where the no-box reader reads at 0.65; a C clef's bowls touch the next chord and "piu f" stands under it, so
ink past the staff in its columns passes for a treble clef's tail; a small treble clef's loop stands 0.44 space above the top line, short
of the band the full-size test looks in.

THE RULES: an F clef is its body and its two dots TOGETHER (the page's own clef, body and dots, laid over the ink; a mark touching it from
outside lies outside its outline) -- never over a stem, never without both dots; a C clef is two bars of one height side by side, a treble
clef one spine; a treble clef runs past the staff above and below by its own ink and curls round line 2.

`data_clef_change_from_ink_2_453.npz`: real pixels from the pipeline's own page binary (master cell map), cut by
`benchmarks/clef-change-read-from-ink-2026-12/make_fixture.py`. What each place is: the print, our look (not judged by Sean).
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import clef_pagewide as CP

DATA = pathlib.Path(__file__).with_name("data_clef_change_from_ink_2_453.npz")
_Z = np.load(DATA)
META = json.loads(str(_Z["meta"]))
F_CLEFS = [k for k, v in META.items() if isinstance(v, dict) and v.get("kind") == "F"]
NOT_F = [k for k, v in META.items() if isinstance(v, dict) and v.get("kind") == "notF"]
C_CLEFS = [k for k, v in META.items() if isinstance(v, dict) and v.get("kind") == "C"]
G_CLEFS = [k for k, v in META.items() if isinstance(v, dict) and v.get("kind") == "G"]


def _bits(key, shape):
    return np.unpackbits(_Z[key])[: shape[0] * shape[1]].reshape(shape).astype(bool)


def _case(name):
    m = META[name]
    return _bits(name, m["shape"]), m


def _templates(m):
    out = []
    for t in META[m["templates"]]:
        out.append({"whole": _bits(t["key"], t["shape"]), "mask": _bits(t["key"] + "_body", t["body_shape"]), "sp": t["sp"],
                    "dy_line": t["dy_line"], "dx_to_dots": t["dx_to_dots"], "whole_dot_left": t["whole_dot_left"],
                    "body_width": t["body_width"]})
    return out


def _fits_near(name):
    ink, m = _case(name)
    sp = m["sp"]
    prep = CP.f_joint_prepare(_templates(m), sp)
    fits = CP.f_joint_scan(ink, m["lines"], sp, m["x"] - 2.0 * sp, m["x"] + 2.0 * sp, prep, min_score=0.3)
    return ink, m, [f for f in fits if abs(f["x"] - m["x"]) <= 1.0 * sp]


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(CP.ENV_FROM_INK, "1")


@pytest.fixture
def off(monkeypatch):
    monkeypatch.setenv(CP.ENV_FROM_INK, "0")


def test_flag_default_on(monkeypatch):
    monkeypatch.delenv(CP.ENV_FROM_INK, raising=False)
    assert CP.from_ink_enabled()
    for v in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(CP.ENV_FROM_INK, v)
        assert not CP.from_ink_enabled(), v


@pytest.mark.parametrize("name", F_CLEFS)
def test_the_f_clef_is_read_bass_from_its_body_and_dots(name, on):
    ink, m, fits = _fits_near(name)
    reads = [CP.f_joint_read(ink, m["lines"], m["sp"], f) for f in fits]
    assert any(r["passed"] and r["plain"] and r["kind"] == "bass" for r in reads), (name, fits, reads)


@pytest.mark.parametrize("name", F_CLEFS)
def test_control_the_no_box_reader_misses_it(name):
    """The control can fail: main's no-box F reader (a separate dot pair AND the page's body alone) reads none of them."""
    ink, m = _case(name)
    sp = m["sp"]
    got = CP.f_nobox(ink, m["lines"], sp, m["x"] - 2.0 * sp, m["x"] + 4.0 * sp, _templates(m))
    assert not any(g["read"] for g in got), got


@pytest.mark.parametrize("name", NOT_F)
def test_never_an_f_clef_on_a_note_its_dot_a_rest_a_meter_or_a_barline(name, on):
    """No READ and no candidate: the stem never, the dot never or the cut refuses each (a dotted note, chords of seconds on a stem,
    quarter rests, the 9/8 meter, the barline after a clef)."""
    ink, m, fits = _fits_near(name)
    for f in fits:
        r = CP.f_joint_read(ink, m["lines"], m["sp"], f)
        assert not (r["passed"] and f["score"] >= CP.F_JOINT_CANDIDATE_SCORE), (name, f["score"], r)


def _passing_scores(name):
    ink, m, fits = _fits_near(name)
    return [f["score"] for f in fits if CP.f_joint_read(ink, m["lines"], m["sp"], f)["passed"]]


def test_the_cut_has_both_sides():
    """Among fits that keep every never (no stem, both dots, no G's or C's ink), the candidate cut stands above the highest non-clef
    and the read cut at or below the lowest real clef -- both sides measured on these places."""
    lo_real = min(max(_passing_scores(n)) for n in F_CLEFS)
    hi_not = max(max(_passing_scores(n), default=0.0) for n in NOT_F)
    assert hi_not < CP.F_JOINT_CANDIDATE_SCORE <= CP.F_JOINT_READ_SCORE <= lo_real, (hi_not, lo_real)


@pytest.mark.parametrize("name", C_CLEFS)
def test_the_c_clef_with_ink_past_the_staff_beside_it_is_read(name, on):
    ink, m = _case(name)
    sp = m["sp"]
    bars = CP.c_bars(ink, m["lines"], sp, m["x"] - 0.5 * sp, m["x"] + 1.0 * sp)
    assert any(b["passed"] and b.get("g_shape_is_another_marks") for b in bars), bars
    got = [CP.name_c_bar(b, m["lines"]) for b in bars if b["passed"]]
    assert got and got[0][0] == "tenor", got


@pytest.mark.parametrize("name", C_CLEFS)
def test_control_off_the_c_clef_is_refused_as_a_g(name, off):
    ink, m = _case(name)
    sp = m["sp"]
    bars = CP.c_bars(ink, m["lines"], sp, m["x"] - 0.5 * sp, m["x"] + 1.0 * sp)
    assert not any(b["passed"] for b in bars) and any(b["why"] == "g_clef_shape" for b in bars), bars


def _read_g(name):
    ink, m = _case(name)
    sp = m["sp"]
    b = m["g_box"]
    ll = CP.local_lines(ink, m["lines"], sp, b[0])
    return CP.read_g(ink, [b[0], ll[0] - 2.5 * sp, b[2], ll[4] + 2.5 * sp], ll, sp, box_witness=False)


@pytest.mark.parametrize("name", G_CLEFS)
def test_the_small_treble_clef_is_read(name, on):
    got = _read_g(name)
    assert got["passed"] and got["kind"] == "treble" and got["curl"] >= CP.G_CURL_MIN_REGIONS, got


@pytest.mark.parametrize("name", G_CLEFS)
def test_control_off_the_small_treble_clef_has_no_ink_past_the_staff(name, off):
    got = _read_g(name)
    assert not got["passed"] and got["why"] == "g_no_ink_past_the_staff", got
