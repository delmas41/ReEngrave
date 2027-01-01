"""ROADMAP 2.754 (`OMR_HEAD_WITH_WHITE_INSIDE_IS_MEASURED_AS_A_HALF_NOTE`, STAGED GATHER, `far_head_reader`): a head with white inside is
measured as a half note whatever the box calls it. Controls are REAL page pixels (CLAUDE rule 7), `fixtures/white_inside_2754/` (made by
`make_fixture.py` there): Litolff full size Violin II bar 224 and Horn bar 169 (half notes the detector called black), Flute bar 169 (a half note
called black that is already counted right and stays), Flute bar 245 (a black head whose ink is taller than one black head: no white, it
stays) and Viola bar 295 (two heads in one piece of ink, black-boxed, that stay)."""
from __future__ import annotations

import json
import pathlib

import numpy as np
import pytest

from tools.omr.annotate import far_head_reader as FH

HERE = pathlib.Path(__file__).parent / "fixtures" / "white_inside_2754"
CASES = json.loads((HERE / "cases.json").read_text())
CROPS = np.load(HERE / "crops.npz")


def _read(name, monkeypatch, on):
    c = CASES[name]
    if on:
        monkeypatch.setenv(FH.WHITE_INSIDE_HALF_ENV, "1")
    else:
        monkeypatch.setenv(FH.WHITE_INSIDE_HALF_ENV, "0")
    boxes = [(s, k, tuple(b)) for s, k, b in c["boxes"]]
    heads = [dict(subject=s, box=b, cls=k, pos=0, score=0.0, global_lines=c["global_lines"]) for s, k, b in boxes if k.startswith("notehead")]
    ctx = FH.FarHeadPage(CROPS[name], heads, boxes, {c["staff"]: c["staff_lines"]})
    ctx.shape, ctx.shape_source = c["shape"], c["shape_source"]
    ctx.hollow_height_sp = c["hollow_height_sp"]
    return ctx.read(c["subject"], tuple(c["box"]), c["cls"], c["global_lines"])


def test_the_switch_is_on_unset_and_zero_turns_it_off(monkeypatch):
    monkeypatch.delenv(FH.WHITE_INSIDE_HALF_ENV, raising=False)
    assert FH.white_inside_is_half_enabled()
    monkeypatch.setenv(FH.WHITE_INSIDE_HALF_ENV, "0")
    assert not FH.white_inside_is_half_enabled()


def test_violin_224_is_counted_from_its_own_ink(monkeypatch):
    off, on = _read("violin_224", monkeypatch, False), _read("violin_224", monkeypatch, True)
    assert off["pos"] == 11 and off["detail"]["note_first"]["ink"]["why"] == "too_tall"
    assert on["pos"] == 12 and on["detail"]["note_first"]["ink"]["ok"]
    assert on["white_inside"]["rows_share"] >= 0.18 and "white_inside" not in off


def test_horn_169_is_counted_from_its_own_ink(monkeypatch):
    off, on = _read("horn_169", monkeypatch, False), _read("horn_169", monkeypatch, True)
    assert off["pos"] == 11 and off["detail"]["note_first"]["ink"]["why"] == "too_tall"
    assert on["pos"] == 10 and on["detail"]["note_first"]["ink"]["ok"]


def test_a_half_note_called_black_and_already_right_stays(monkeypatch):
    off, on = _read("flute_169_black", monkeypatch, False), _read("flute_169_black", monkeypatch, True)
    assert "white_inside" in on and on["pos"] == off["pos"] == -6


@pytest.mark.parametrize("name", ["flute_245_black", "viola_295_two_black"])
def test_a_black_head_or_two_heads_do_not_change(monkeypatch, name):
    off, on = _read(name, monkeypatch, False), _read(name, monkeypatch, True)
    assert not off["detail"]["note_first"]["ink"]["ok"]
    assert "white_inside" not in on
    assert (on["pos"], on["reason"], on["box_source"]) == (off["pos"], off["reason"], off["box_source"])


def test_the_control_can_fail(monkeypatch):
    """With the white question answered "yes" for any ink, the black Flute head IS measured as a half note: the white is what holds it."""
    from tools.omr.staged import head_ink
    monkeypatch.setattr(head_ink, "SLIT_HOLLOW_MIN", -1.0)
    assert "white_inside" in _read("flute_245_black", monkeypatch, True)
