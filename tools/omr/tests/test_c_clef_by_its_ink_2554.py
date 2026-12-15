"""ROADMAP 2.554: a C clef is read from its own ink where its bars are pinholed or narrow (flag OMR_C_CLEF_BY_ITS_INK, default ON).
The real-pixel controls (22 wrong clefs, 1551 header clef reads on four scores) are in benchmarks/c-clef-by-its-ink-2554-2026-12/."""
import numpy as np

from tools.omr.staged import clef_pagewide as CP

SP = 20
LINES = [100.0 + SP * i for i in range(5)]


def _staff():
    ink = np.zeros((400, 400), dtype=bool)
    for y in LINES:
        ink[int(y) - 1:int(y) + 1, 20:380] = True
    return ink


def _alto(ink, with_twin=True, with_bowls=True, pinhole=True, bowls_x=72):
    ink[100:181, 50:60] = True                 # the thick bar, the staff's height
    if pinhole:
        ink[131:133, 52:54] = False            # a 2 px pinhole: no unbroken run in this column, 0.97 of it is ink
        ink[150:152, 56:58] = False
    if with_twin:
        ink[100:181, 66:69] = True             # the thin twin, the same height
    if with_bowls:
        ink[104:136, bowls_x:96] = True        # the upper bowl
        ink[144:177, bowls_x:96] = True        # the lower bowl (the paper between them meets at the middle line)
    return ink


def test_flag_default_on(monkeypatch):
    monkeypatch.delenv(CP.ENV_C_BY_INK, raising=False)
    assert CP.c_by_its_ink_enabled() is True
    for on in ("1", "true", "yes"):
        monkeypatch.setenv(CP.ENV_C_BY_INK, on)
        assert CP.c_by_its_ink_enabled() is True
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(CP.ENV_C_BY_INK, off)
        assert CP.c_by_its_ink_enabled() is False


def test_pinholed_alto_clef_read_by_its_ink_only_with_the_flag(monkeypatch):
    ink = _alto(_staff())
    monkeypatch.setattr(CP, "f_never_on_c_uprights_enabled", lambda: True)
    monkeypatch.setenv(CP.ENV_C_BY_INK, "0")
    assert not [c for c in CP.c_bars(ink, LINES, SP, 30, 120) if c["passed"]]
    on = [c for c in CP.c_bars(ink, LINES, SP, 30, 120, pinholed=True) if c["passed"]]
    assert on and on[0]["why"] is None
    monkeypatch.setenv(CP.ENV_C_BY_INK, "1")
    got = CP.read_header_ink(ink, [30, 80, 140, 200], LINES, SP)
    assert got["passed"] and got["family"] == "C" and got["kind"] == "alto" and got["witness"] == "c_uprights_and_bowls"


def test_never_a_c_clef_from_one_upright(monkeypatch):
    ink = _alto(_staff(), with_twin=False, bowls_x=62)   # no twin: the bowls stand right of the bar, a mass wider than any line
    monkeypatch.setenv(CP.ENV_C_BY_INK, "1")
    why = {c["why"] for c in CP.c_bars(ink, LINES, SP, 30, 120, pinholed=True)}
    assert "one_upright_only" in why
    assert not CP.read_header_ink(ink, [30, 80, 140, 200], LINES, SP)["passed"]


def test_never_a_c_clef_without_bowls(monkeypatch):
    ink = _alto(_staff(), with_bowls=False)
    monkeypatch.setenv(CP.ENV_C_BY_INK, "1")
    assert not [c for c in CP.c_bars(ink, LINES, SP, 30, 120, pinholed=True) if c["passed"]]


def test_never_over_a_barline(monkeypatch):
    ink = _staff()
    ink[40:240, 50:60] = True                  # a barline running on past the staff
    ink[40:240, 66:69] = True
    monkeypatch.setenv(CP.ENV_C_BY_INK, "1")
    assert not [c for c in CP.c_bars(ink, LINES, SP, 30, 120, pinholed=True) if c["passed"]]


def test_strict_reader_unchanged_by_the_flag(monkeypatch):
    ink = _staff()
    ink[100:181, 50:70] = True                 # a solid 1 sp bar: the strict test reads it
    ink[104:136, 72:96] = True
    ink[144:177, 72:96] = True
    monkeypatch.setenv(CP.ENV_C_BY_INK, "0")
    off = [c["passed"] for c in CP.c_bars(ink, LINES, SP, 30, 120)]
    monkeypatch.setenv(CP.ENV_C_BY_INK, "1")
    assert [c["passed"] for c in CP.c_bars(ink, LINES, SP, 30, 120)] == off
