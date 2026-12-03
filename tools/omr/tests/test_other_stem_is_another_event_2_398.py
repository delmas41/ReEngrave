"""ROADMAP 2.398 -- a stray head on another stem does not hold a chord (flag `OMR_OTHER_STEM_IS_ANOTHER_EVENT`, default OFF). STAGED EXPORT
`export._settle_by_stem` -> `_hold_the_stray_stems`.

Controls from REAL rows (CLAUDE rule 7): `data/other_stem_event_2_398.json` holds the verdict rows (head_stem, duration, pitch, box) of Brahms
p12 bar 231 in the 20261202-night record: glyph/12/1/0/0/6 and /15 (a dotted quarter chord on one stem, Sean: a real note) and /14 (the hook of a
printed f, its own stem). The unison controls reuse 2.368's judged unison notes (`data/thin_beam_unison_2_368.json.gz`).
"""
from __future__ import annotations

import json
import pathlib
from types import SimpleNamespace

import pytest

FLAG = "OMR_OTHER_STEM_IS_ANOTHER_EVENT"
DATA = pathlib.Path(__file__).parent / "data" / "other_stem_event_2_398.json"
CHORD = ("glyph/12/1/0/0/6", "glyph/12/1/0/0/15")
STRAY = "glyph/12/1/0/0/14"


def _types(beats: float, dots: int) -> str:
    written = beats / (2.0 - 0.5 ** dots)
    return {4.0: "whole", 2.0: "half", 1.0: "quarter", 0.5: "eighth", 0.25: "16th"}[written]


def _det(glyph, h):
    beats = float(h["duration"]["beats"])
    dots = int(h["duration"]["dots"])
    x, y, w, ht = h["bbox_page_px"]
    return {"glyph": glyph, "category": "notehead", "pitch": h["pitch"], "bbox": [x, y, w, ht], "duration_beats": beats,
            "duration_type": _types(beats, dots), "dots": dots, "stem_id": h["stem_id"], "stem_direction": None}


def _real():
    return json.loads(DATA.read_text())["heads"]


def _dets():
    return [_det(g, h) for g, h in _real().items()]


def _held(dets, monkeypatch, on, family="woodwind"):
    from tools.omr.staged import export as E, staff_family as SF
    cell = E.Cell(0, 0, 0, 0, detections=list(dets))
    cell.two_stems_declined = True         # the bar's two-stems writer declined it (the only way one x-group holds two stems)
    runs = {"r": SimpleNamespace(cells={0: cell}, key="staff/0/0/0")}
    fams = {"staff/0/0/0": {"family": family}}
    monkeypatch.setenv("OMR_CHORD_BY_STEM_INK", "1")
    monkeypatch.setenv(FLAG, "1" if on else "0")
    monkeypatch.setattr(SF, "families_of_record", lambda rec, staves: fams)
    stats = {}
    held = sorted(d["glyph"] for d in E._chords_whose_value_would_be_voted(runs, rec=object(), stats=stats))
    return held, cell, stats


def test_flag_default_off(monkeypatch):
    from tools.omr.staged import export as E
    monkeypatch.delenv(FLAG, raising=False)
    assert not E.other_stem_is_another_event_enabled()
    monkeypatch.setenv(FLAG, "1")
    assert E.other_stem_is_another_event_enabled()


@pytest.mark.parametrize("family", ["woodwind", "strings", "brass"])
def test_brahms_bar_231_the_real_chord_is_written_and_only_the_f_hook_is_held(monkeypatch, family):
    """Fails before (flag OFF holds all three heads: `held_two_stems_differ`); passes after (the chord /6 + /15 written, /14 alone held)."""
    held_off, _c, _s = _held(_dets(), monkeypatch, on=False, family=family)
    assert held_off == sorted([*CHORD, STRAY])
    held, cell, stats = _held(_dets(), monkeypatch, on=True, family=family)
    assert held == [STRAY]
    assert sorted(d["glyph"] for d in cell.detections) == sorted(CHORD)
    assert all((d["duration_beats"], d["dots"]) == (1.5, 1) for d in cell.detections)       # Sean: a dotted quarter
    assert stats.get("stem_chord_held_other_stem_head") == 1


def test_two_stems_of_one_head_each_are_all_held_as_before(monkeypatch):
    """Nothing is chosen between two lone heads on two stems."""
    dets = [d for d in _dets() if d["glyph"] in (CHORD[0], STRAY)]
    held, _c, _s = _held(dets, monkeypatch, on=True)
    assert held == sorted(d["glyph"] for d in dets)


def test_a_chord_whose_own_heads_disagree_is_never_written(monkeypatch):
    dets = _dets()
    for d in dets:
        if d["glyph"] == CHORD[1]:
            d.update(duration_beats=1.0, duration_type="quarter", dots=0)
    held, _c, _s = _held(dets, monkeypatch, on=True)
    assert held == sorted(d["glyph"] for d in dets)


def test_a_guessed_value_in_the_chord_is_held_with_the_rest(monkeypatch):
    dets = _dets()
    for d in dets:
        if d["glyph"] == CHORD[1]:
            d["guess"] = {"rule": "x"}
    held, _c, _s = _held(dets, monkeypatch, on=True)
    assert held == sorted(d["glyph"] for d in dets)


def _unison_dets():
    """2.368's judged unison notes (one printed head, a stem up and a stem down): the head and its twin carry two stems and two values."""
    from tools.omr.tests import test_thin_beam_unison_2_368 as T
    notes = {g: n for g, n in T._fx()["notes"].items() if n["rule"] == "a" and n["expect_on"] == "one_value"}
    assert notes
    out = []
    for g, n in sorted(notes.items())[:3]:
        x, y, w, ht = [float(v) for v in (n["box"] if not isinstance(n["box"], str) else json.loads(n["box"]))]
        head = {"glyph": g, "category": "notehead", "pitch": "C4", "bbox": [x, y, w, ht], "duration_beats": 0.5, "duration_type": "eighth", "dots": 0,
                "stem_id": "obs:up_" + g, "stem_direction": None, "unison_head": True}
        twin = dict(head, duration_beats=1.0, duration_type="quarter", stem_id="obs:down_" + g, unison_head=False, unison_twin=True)
        out.append((head, twin))
    return out


def test_a_unison_head_with_a_stem_each_way_is_never_split_into_a_chord_member_and_a_stranger(monkeypatch):
    for head, twin in _unison_dets():
        for on in (False, True):
            held, cell, _s = _held([dict(head), dict(twin)], monkeypatch, on=on)
            assert held == [head["glyph"]] and not cell.detections, (head["glyph"], on)       # the pair is one printed head, held once
        # and beside a real agreeing chord of two heads on a third stem: the unison pair is still held whole, as flag OFF holds all of it
        chord = [dict(d, stem_id="obs:chord", glyph="chord/%d" % i, duration_beats=1.5, duration_type="quarter", dots=1,
                      bbox=[head["bbox"][0], head["bbox"][1] + 40 * i, head["bbox"][2], head["bbox"][3]], unison_head=False, unison_twin=False)
                 for i, d in enumerate((head, head))]
        held_off, _c, _s = _held([dict(head), dict(twin), *chord], monkeypatch, on=False)
        held_on, _c, _s = _held([dict(head), dict(twin), *chord], monkeypatch, on=True)
        assert held_on == held_off
