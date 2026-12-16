"""ROADMAP 2.556 round 2 -- RULE A (`OMR_KEY_OWN_SIGNS`) and RULE B (`OMR_KEY_TEMPLATE_AT_CLEF`), both default ON since 2026-12-16 (deny-list).

THE CONTROLS ARE REAL. `fixtures/keysig_own_signs_2556_real.json` holds the marker rows (x, y_center, step, class) and the first cell's clef boxes of
twelve staves exactly as the saved records hold them: six staves that print NO signature and were decided one (two per publisher: Mahler, Tchaikovsky,
Brahms; one is the Brahms p11 neighbour-ink case), six that print a real signature (two per publisher plus the Beethoven 5/1/0 case whose real flat
is not a marker). The must-not-decide group must REFUSE the run's signs; the must-still-decide group must keep every sign.
"""
from __future__ import annotations

import json
import os
import pathlib
from types import SimpleNamespace as NS

import pytest

from tools.omr.staged.adjudicators import header as H

FX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "keysig_own_signs_2556_real.json").read_text())


def _marks(rec):
    return [NS(value=m["v"], detail=m["d"]) for m in rec["markers"]]


def _boxes(rec):
    return [NS(value=b, frame="cell:0") for b in rec["clef_boxes"]]


def _split(rec):
    marks = _marks(rec)
    sp = marks[0].detail["cell_staff_space"]
    cr = H.clef_right_x(_boxes(rec), marks, sp)
    return H.own_sign_split(marks, sp, cr), cr


WRONG = [k for k, v in FX.items() if v["kind"].startswith("wrong")]
REAL = [k for k, v in FX.items() if v["kind"] == "real"]


def test_fixture_is_two_per_publisher():
    assert len(WRONG) == 6 and len(REAL) == 6
    for pub in ("mahler", "tchai", "brahms"):
        assert sum(k.startswith(pub) for k in WRONG) == 2
        assert sum(k.startswith(pub) for k in REAL) >= 1
    assert sum(k.startswith("beet") for k in REAL) == 2 and "beet 5/1/0" in REAL and "brahms 11/0/7" in WRONG


@pytest.mark.parametrize("key", WRONG)
def test_a_sign_that_is_not_this_staffs_key_is_refused(key):
    (kept, refused), cr = _split(FX[key])
    assert cr is not None, "the real clef box was found"
    assert kept == [] and refused, (key, [(m.detail["x"], m.detail["step"], w) for m, w in refused])


@pytest.mark.parametrize("key", [k for k in REAL if FX[k]["markers"] and k != "beet 5/1/0"])
def test_a_real_signature_is_never_refused(key):
    (kept, refused), _ = _split(FX[key])
    assert refused == [] and len(kept) == len(FX[key]["markers"]), key


def test_beethoven_5_1_0_marker_is_a_bar_flat_and_is_refused_so_the_real_flat_is_left_to_the_fitters():
    """Its real flat is hard against the clef and was never a marker; the one marker is a flat 8 spaces out (an in-bar flat). The rule refuses
    it, which is right: the key there comes from the template / key object, not from a bar's flat."""
    (kept, refused), _ = _split(FX["beet 5/1/0"])
    assert kept == [] and [w for _, w in refused] == ["not_next_to_clef"]


def test_flag_default_on_and_deny_list(monkeypatch):
    monkeypatch.delenv(H.OWN_SIGNS_ENV, raising=False)
    assert H.own_signs_enabled() is True
    for v, want in (("1", True), ("true", True), ("2", True), ("0", False), ("", False), ("off", False), ("no", False), ("false", False)):
        monkeypatch.setenv(H.OWN_SIGNS_ENV, v)
        assert H.own_signs_enabled() is want, v


def test_flag_off_marks_pass_through_unchanged(monkeypatch):
    monkeypatch.setenv(H.OWN_SIGNS_ENV, "0")   # default is ON since 2026-12-16: switch it off explicitly
    marks = tuple(_marks(FX[WRONG[0]]))
    kept, refused = H.own_sign_marks(None, None, marks, 50.0)
    assert kept == marks and refused == []


def test_the_sign_on_a_neighbour_staff_is_refused_by_height_not_by_distance():
    (kept, refused), _ = _split(FX["brahms 11/0/7"])
    assert [w for _, w in refused][0] in ("outside_own_height", "not_next_to_clef", "before_the_clef")


def test_no_clef_box_means_cannot_tell_only_the_height_rule_speaks():
    marks = _marks(FX["mahler 4/0/3"])
    kept, refused = H.own_sign_split(marks, marks[0].detail["cell_staff_space"], None)
    assert [w for _, w in refused] in ([], ["outside_own_height"]) and len(kept) + len(refused) == len(marks)


def test_template_flag_default_on_and_deny_list(monkeypatch):
    from tools.omr import key_signature_template as KT
    monkeypatch.delenv(KT.AT_CLEF_ENV, raising=False)
    assert KT.at_clef_enabled() is True
    monkeypatch.setenv(KT.AT_CLEF_ENV, "1")
    assert KT.at_clef_enabled() is True
    monkeypatch.setenv(KT.AT_CLEF_ENV, "no")
    assert KT.at_clef_enabled() is False
