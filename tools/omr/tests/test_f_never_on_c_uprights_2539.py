"""ROADMAP 2.539: an F clef is never read where the ink has a C clef's uprights (flag OMR_F_CLEF_NEVER_ON_C_UPRIGHTS, default ON).
The real-pixel controls (14 alto clefs read as F, 19 real F clefs unchanged) are in benchmarks/alto-decided-bass-2539-2026-12/."""
import numpy as np

from tools.omr.staged import clef_pagewide as CP


def test_flag_default_on(monkeypatch):
    monkeypatch.delenv(CP.ENV_F_NEVER_ON_C_UPRIGHTS, raising=False)
    assert CP.f_never_on_c_uprights_enabled() is True
    monkeypatch.setenv(CP.ENV_F_NEVER_ON_C_UPRIGHTS, "1")
    assert CP.f_never_on_c_uprights_enabled() is True
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(CP.ENV_F_NEVER_ON_C_UPRIGHTS, off)
        assert CP.f_never_on_c_uprights_enabled() is False


def _staff(sp=20):
    ink = np.zeros((400, 300), dtype=bool)
    lines = [100 + sp * i for i in range(5)]
    return ink, lines, sp


def test_pinholed_thick_bar_is_an_upright():
    ink, lines, sp = _staff()
    ink[100:181, 50:60] = True            # 0.5 space wide, full staff height
    ink[130, 50:60] = False               # a pinhole row breaks every unbroken run
    up = CP.c_uprights(ink, lines, sp, 40, 120)
    assert up["width_spaces"] >= CP.C_UPRIGHT_MIN_WIDTH_SPACES


def test_barline_running_past_the_staff_is_not_an_upright():
    ink, lines, sp = _staff()
    ink[40:240, 50:60] = True             # runs on past the staff above and below
    assert CP.c_uprights(ink, lines, sp, 40, 120)["width_spaces"] == 0.0


def test_a_clef_with_no_upright_measures_zero():
    ink, lines, sp = _staff()
    ink[100:130, 60:80] = True            # a ball and a curve, nowhere near full height
    assert CP.c_uprights(ink, lines, sp, 40, 120)["width_spaces"] == 0.0
