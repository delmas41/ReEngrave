"""ROADMAP 2.488 -- a C clef at the start of a line is its thick bar and its mirrored bowls; where the thin bar beside the thick one is too
faint for the scan to keep, the detector's C-clef box over the bar is its second witness (`OMR_C_CLEF_BAR_IN_ITS_BOX`, default ON;
STAGED GATHER `clef_pagewide.c_bars` / `read_box`).

THE CAUSE (replayed on Simrock p4 s0 staff 12 with the 2.479 grid ON): the thick bar measures 0.44 space, under the 0.45 cut measured on
Litolff, and the thin bar printed beside it binarises to a 0-2 px broken hair, so the 2.324 r11 pair test never sees it: `bar_too_thin`,
the C box is refused (`c_no_bar_and_bowls`), and the by-ink reader then reads the alto clef's bowls as an F clef's body and dots --
BASS, written plain.

`data_c_clef_bar_in_its_box_2_488.npz`: real pixels from the pipeline's own page binary
(`benchmarks/clef-at-line-start-third-publisher-2026-12/make_fixture_2488.py`). Who says what they are: the print (our look); Sean has
not judged these.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

from tools.omr.staged import clef_pagewide as CP

_Z = np.load(pathlib.Path(__file__).with_name("data_c_clef_bar_in_its_box_2_488.npz"))
META = json.loads(str(_Z["meta"]))


def _case(name):
    m = META[name]
    sh = m["shape"]
    return np.unpackbits(_Z[name])[: sh[0] * sh[1]].reshape(sh).astype(bool), m


def _read(name, cls=None, header=True):
    ink, m = _case(name)
    return CP.read_box(cls or m["cls"], m["box"], ink, CP.local_lines(ink, m["lines"], m["sp"], m["box"][0]), m["sp"], header=header)


def test_the_alto_clef_with_a_faint_thin_bar_reads_alto(monkeypatch):
    monkeypatch.setenv(CP.ENV_C_BAR_IN_BOX, "1")
    for shape in ("0", "1"):                                  # 2.624: read alto with the shape switch off AND on (round 6)
        monkeypatch.setenv(CP.ENV_C_SHAPE, shape)
        got = _read("alto_refused_st12")
        assert got["passed"] and got["family"] == "C" and got["kind"] == "alto", (shape, got)


def test_control_flag_off_refuses_it_and_the_by_ink_reader_reads_bass(monkeypatch):
    """The control can fail: today the box is refused and the by-ink reader at the same place reads the alto clef as BASS."""
    monkeypatch.setenv(CP.ENV_C_BAR_IN_BOX, "0")
    monkeypatch.setenv(CP.ENV_F_NEVER_ON_C_UPRIGHTS, "0")      # 2.539 now ON refuses the bass misreading this control reproduces
    monkeypatch.setenv(CP.ENV_C_BY_INK, "0")                  # 2.554 now ON would read the clef from its own ink; this control is the old reading
    monkeypatch.setenv(CP.ENV_C_SHAPE, "0")                   # 2.624 ON reads it by its shape (test_c_clef_by_its_shape_2624); this control is 2.488's
    got = _read("alto_refused_st12")
    assert not got["passed"] and got["why"] == "c_no_bar_and_bowls", got
    ink, m = _case("alto_refused_st12")
    sp, b = m["sp"], m["box"]
    ll = CP.local_lines(ink, m["lines"], sp, b[0])
    wrong = CP.read_header_ink(ink, [b[0] - 0.3 * sp, ll[0] - 2.5 * sp, b[2] + 0.3 * sp, ll[4] + 2.5 * sp], ll, sp)
    assert wrong["passed"] and wrong["kind"] == "bass", wrong


def test_never_without_the_box(monkeypatch):
    monkeypatch.setenv(CP.ENV_C_BAR_IN_BOX, "1")
    ink, m = _case("alto_refused_st12")
    sp, b = m["sp"], m["box"]
    ll = CP.local_lines(ink, m["lines"], sp, b[0])
    assert not [c for c in CP.c_bars(ink, ll, sp, b[0] - 0.5 * sp, b[2]) if c["passed"]]


def test_never_inside_a_line(monkeypatch):
    monkeypatch.setenv(CP.ENV_C_BAR_IN_BOX, "1")
    assert not _read("alto_refused_st12", header=False)["passed"]


def test_never_a_treble_clef_under_a_c_box(monkeypatch):
    """A treble clef's spine is as thick as these bars (0.43 space on Simrock): a C box drawn over it reads no C clef."""
    monkeypatch.setenv(CP.ENV_C_BAR_IN_BOX, "1")
    got = _read("treble_st11", cls="clefCAlto")
    assert not got["passed"], got


def test_the_alto_clef_read_today_is_unchanged(monkeypatch):
    for v in ("0", "1"):
        monkeypatch.setenv(CP.ENV_C_BAR_IN_BOX, v)
        got = _read("alto_read_st7")
        assert got["passed"] and got["kind"] == "alto", (v, got)
