"""ROADMAP 2.369 r6 / 2.377: a hairpin's two arms are straight; a curve piece is never a hairpin. Controls from the REAL pixels of Brahms p15, p19
and p26 (band components saved as the arms reader sees them): the 18 printed hairpins the arms pass gained (Brahms p15/p19/p26), the widest-fitting
other read, and the THREE CURVE PIECES r5b boxed as hairpins (p19 obs:052679 and obs:052675, p26 obs:046569; p19 obs:052675 sits over a real
violin tie that the flag then turned into a slur).

  * every printed hairpin is read, with the arms' own straightness and bow far inside the rule;
  * none of the three curve pieces is read, by the straightness rule alone, and by the bow rule alone with straightness left at r5b's value
    (so neither witness is carrying the other);
  * the control fails where the fix is missing: at r5b's straightness bound the three pieces are read.
"""
import json
import pathlib

import numpy as np
import pytest
from tools.omr import hairpin_detection as H

DATA = pathlib.Path(__file__).parent / "data"
META = json.load(open(DATA / "hairpin_arms_2_369r6.json"))
_Z = np.load(DATA / "hairpin_arms_2_369r6.npz")


def _mask(key):
    shp = tuple(_Z[key + "_shape"])
    return np.unpackbits(_Z[key], axis=-1)[:, :shp[1]].astype(bool)


TRUE = sorted(k for k, m in META.items() if not m["false"])
FALSE = sorted(k for k, m in META.items() if m["false"])


def test_the_fixture_is_the_real_set():
    assert len(TRUE) == 19 and len(FALSE) == 3


@pytest.mark.parametrize("key", TRUE)
def test_a_printed_hairpin_is_read(key):
    got = H.find_arms(_mask(key), META[key]["sp"])
    assert len(got) == 1 and got[0]["kind"] == META[key]["kinds"][0]
    assert got[0]["rms_sp"] <= 0.75 * H.ARMS_MAX_RMS_SP     # room on the printed side of the bound


@pytest.mark.parametrize("key", FALSE)
def test_a_curve_piece_is_never_a_hairpin(key):
    assert H.find_arms(_mask(key), META[key]["sp"]) == []


@pytest.mark.parametrize("key", FALSE)
def test_the_bow_alone_refuses_a_curve_piece(key, monkeypatch):
    monkeypatch.setattr(H, "ARMS_MAX_RMS_SP", 0.06)         # straightness loosened past anything seen: the bow still refuses the curve
    why = []
    assert H.find_arms(_mask(key), META[key]["sp"], why) == []
    assert any(r == "arm_bowed" for r, _n in why)


@pytest.mark.parametrize("key", FALSE)
def test_at_the_old_bounds_the_curve_piece_is_read(key, monkeypatch):
    """The control must be able to fail: r5b's bounds (straightness 0.04, no bow rule) read all three."""
    monkeypatch.setattr(H, "ARMS_MAX_RMS_SP", 0.04)
    monkeypatch.setattr(H, "ARMS_MAX_BOW_SP", 99.0)
    assert len(H.find_arms(_mask(key), META[key]["sp"])) == 1


def test_both_sides_of_each_bound_are_measured():
    """The bound sits between the printed hairpins' worst and the curve pieces' best, with room on both sides."""
    rms_true = max(max(m["old_rms"]) for k, m in META.items() if not m["false"])
    rms_false = min(min(m["old_rms"]) for k, m in META.items() if m["false"])
    assert rms_true < 0.75 * H.ARMS_MAX_RMS_SP and H.ARMS_MAX_RMS_SP < 0.85 * rms_false
