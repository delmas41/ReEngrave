"""ROADMAP 2.496: a dynamic printed down the orchestra is read on the staff that read it short, only where that staff's own ink shows the missing letter.
Numbers are REAL page strokes / marks of Litolff Beethoven 5 p2 system 1 (night 20261213), page px."""
import os

from tools.omr.staged.adjudicators import text as T


def test_flag_default_off(monkeypatch):
    monkeypatch.delenv(T.DYNAMIC_ORCHESTRA_ENV, raising=False)
    assert T.dynamic_orchestra_enabled() is False
    monkeypatch.setenv(T.DYNAMIC_ORCHESTRA_ENV, "1")
    assert T.dynamic_orchestra_enabled() is True


def test_shorter_run_of_the_same_letters():
    assert T._is_subsequence("sf", "sff") and T._is_subsequence("f", "sf")
    assert not T._is_subsequence("ff", "sf")


def test_s_ink_real_cases():
    # Flutes bar 39: the printed `sf` whose box holds only the f (box 1210..1242 x 2259..2297) -- strokes of the s stand in its left third; the timpani's real plain `f` (box 1791..1836 x 3017..3065) has none
    flute_strokes = [[1209.0, 2259.0, 1230.0, 2297.0], [1210.0, 2261.0, 1233.0, 2270.0]]
    timp_strokes = [[1804.0, 3074.0, 1809.0, 3154.0], [1808.0, 3031.0, 1828.0, 3035.0], [1834.0, 3076.0, 1846.0, 3124.0]]
    assert T._zone_ink(flute_strokes, (1210.0, 2259.0, 1242.0, 2297.0)) >= T.ORCHESTRA_S_INK_MIN
    assert T._zone_ink(timp_strokes, (1791.0, 3017.0, 1836.0, 3065.0)) < T.ORCHESTRA_S_INK_MIN
