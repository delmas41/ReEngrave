"""ROADMAP 2.472 -- a bass clef at the start of a line is never read as a treble clef (STAGED GATHER, `clef_pagewide.read_g` /
`read_header_ink`).

THE CAUSE (replayed on Brahms p22 s1 staff 9, 20261213-night): the system barline's ragged edge touches the cello's bass clef on its left;
the glyph is one piece of ink, so the piece ran 2.5 spaces past the staff above and below, and 2.453's small-treble-clef branch
("its own ink runs past the staff both sides, and curls round line 2") took that hair for the clef's loop and tail; the bass clef's body and
dots also hold two paper pockets across line 2. THE RULE: a treble clef's loop and tail are strokes as thick as the clef's own -- never the
hair-thin edge of a barline stuck to its side.

`data_bass_clef_at_line_start_2_472.npz`: the real pixels of that clef (`benchmarks/clef-change-read-from-ink-2026-12/make_fixture_2472.py`).
Who says it is a bass clef: the print (our look); the 20261210-night record read it bass.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.staged import clef_pagewide as CP

_Z = np.load(pathlib.Path(__file__).with_name("data_bass_clef_at_line_start_2_472.npz"))
META = json.loads(str(_Z["meta"]))


def _case():
    sh = META["shape"]
    return np.unpackbits(_Z["bass_p22_s1_st9"])[: sh[0] * sh[1]].reshape(sh).astype(bool)


def _header(ink):
    return CP.read_header_ink(ink, META["place"], META["lines"], META["sp"])


def test_the_bass_clef_with_a_barline_edge_on_its_side_is_read_bass(monkeypatch):
    monkeypatch.setenv(CP.ENV_FROM_INK, "1")
    got = _header(_case())
    assert got["passed"] and got["family"] == "F" and got["kind"] == "bass", got


def test_control_the_barline_edge_is_a_hair_not_a_stroke():
    """The control can fail: with the thickness test removed (strokes of any width) the same pixels read as a treble clef."""
    ink, sp, ll = _case(), META["sp"], META["lines"]
    pc = CP.glyph_piece(ink, [672.0 - 590, META["place"][1], META["place"][2], META["place"][3]], ll, sp)
    hair = (ll[0] - pc["box"][1]) / sp, (pc["box"][3] - ll[4]) / sp
    assert min(hair) >= CP.G_OWN_PAST_MIN_SPACES, hair          # by its box the piece runs past the staff both ways: the old test passed
    up, dn = CP.own_stroke_reach(pc, ll, sp)
    assert min(up, dn) < CP.G_OWN_PAST_MIN_SPACES, (up, dn)     # by strokes as thick as a clef's own it does not


def test_flag_off_still_bass(monkeypatch):
    monkeypatch.setenv(CP.ENV_FROM_INK, "0")
    assert _header(_case())["kind"] == "bass"
