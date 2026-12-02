"""ROADMAP 2.372 -- every symbol has a size it never leaves (STAGED ADJUDICATE, flags OFF by default).

Controls from REAL judged marks (CLAUDE rule 7): the stroke map of each judged mark's cell, cut by place from the 20261127-night
Brahms record (`tools/omr/tests/fixtures/symbol_size_2372_brahms.json`), Sean's answer beside it. Each control can fail: the box
height, the axis these rules refuse, is shown to put Sean's quarters among the eighths.
"""
import json
import os
import pathlib

import pytest

from tools.omr.staged import symbol_size as SS

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "symbol_size_2372_brahms.json").read_text())


def _rest(case):
    strokes = {int(k): v for k, v in case["strokes"].items()}
    ink = SS.rest_ink(strokes, case["covered"])
    return ink, SS.rest_value_by_height(case["class"], ink)


def test_flags_default_on(monkeypatch):
    monkeypatch.delenv(SS.REST_ENV, raising=False)
    monkeypatch.delenv(SS.HEAD_ENV, raising=False)
    assert SS.rest_enabled() and SS.head_enabled()          # default ON since 2026-12-01
    for off in ("0", "false", "no", "off", ""):
        monkeypatch.setenv(SS.REST_ENV, off)
        monkeypatch.setenv(SS.HEAD_ENV, off)
        assert not SS.rest_enabled() and not SS.head_enabled()
    monkeypatch.setenv(SS.REST_ENV, "1")
    monkeypatch.setenv(SS.HEAD_ENV, "1")
    assert SS.rest_enabled() and SS.head_enabled()


def test_scope_is_the_measured_edition():
    assert SS.in_scope({"edition_path": "editions/brahms/symphony-1-op68/brahms--breitkopf-hartel-brahms--imslp317803.pdf"})
    assert not SS.in_scope({"edition_path": "editions/beethoven/x--henry-litolff-s-verlag-1870--imslp984073.pdf"})
    assert not SS.in_scope(None)


def test_seans_quarter_rests_stay_quarters():
    quarters = [c for c in FIX["rests"] if c["sean"] == "quarter rest"]
    assert len(quarters) == 17          # 19 on the sheet; p24 is not in the replayed slice
    for c in quarters:
        ink, said = _rest(c)
        assert ink["read"], c["glyph"]
        assert said["act"] == "agrees", (c["glyph"], ink["height_sp"])


def test_seans_eighth_rests_are_revalued_eighth():
    eighths = [c for c in FIX["rests"] if c["sean"] == "eighth rest"]
    assert len(eighths) == 8            # sheet 5, 8, 13, 24; red-bar tile 7, tile 22 (two); p23 bar 357 (boxed as a 16th)
    for c in eighths:
        _ink, said = _rest(c)
        assert said["act"] == "revalue" and said["kind"] == "eighth", (c["glyph"], said)
        assert said["margin_sp"] >= 0


def test_the_accent_is_not_made_a_rest_value():
    acc = [c for c in FIX["rests"] if "accent" in c["sean"]]
    assert len(acc) == 1
    _ink, said = _rest(acc[0])
    assert said["act"] == "abstain"
    assert "margin_sp" in said and "nearest" in said       # a refusal says how close it came


def test_control_box_height_cannot_tell_them_apart():
    """The control that fails: by BOX height, Sean's quarters reach down among his eighths (2026-11-30 rest sheet)."""
    q = [c["box_height_sp"] for c in FIX["rests"] if c["sean"] == "quarter rest" and c["source"].startswith("rest_height")]
    e = [c["box_height_sp"] for c in FIX["rests"] if c["sean"] == "eighth rest" and c["source"].startswith("rest_height")]
    assert min(q) < max(e)
    eighth_band = next(b for b in SS.REST_HEIGHT_BANDS if b[0] == ("eighth",))
    assert any(eighth_band[1] <= h <= eighth_band[2] for h in q)


def test_height_between_kinds_and_shared_kinds_abstain():
    ink = {"read": True, "height_sp": 2.55}
    assert SS.rest_value_by_height("restQuarter", ink)["act"] == "abstain"
    ink = {"read": True, "height_sp": 3.0}
    said = SS.rest_value_by_height("rest8th", ink)
    assert said["act"] == "abstain" and said["why"] == "height_names_two_kinds"
    assert SS.rest_value_by_height("restWhole", ink)["act"] == "abstain"
    assert SS.rest_value_by_height("restQuarter", {"read": False, "why": "one_piece_with_a_neighbour"})["act"] == "abstain"


def _head(case):
    sp = case["space"]
    m = SS.head_box_taller_than_one_head(case["class"], case["box"][3] / sp)
    strokes = {int(k): v for k, v in case["strokes"].items()}
    hold = SS.tall_box_hold(strokes, case["covered"], [tuple(b) for b in case["others"]], on_a_stem=case["on_a_stem"])
    return m, hold


@pytest.mark.parametrize("glyph", ["glyph/13/0/0/8/17", "glyph/19/1/8/1/12", "glyph/7/0/5/8/16", "glyph/16/0/2/3/18",
                                   "glyph/14/0/11/1/8", "glyph/6/1/3/3/18", "glyph/11/1/3/5/14"])
def test_seans_tall_not_notes_are_held(glyph):
    case = next(c for c in FIX["heads"] if c["glyph"] == glyph)
    m, hold = _head(case)
    assert m is not None and m > 0
    assert hold["hold"], (glyph, hold)


def test_seans_one_real_head_is_not_held():
    case = next(c for c in FIX["heads"] if "ONE real head" in c["sean"])
    m, hold = _head(case)
    assert m is not None                # it IS twice a head's height -- the rule must still not hold it
    assert not hold["hold"]


def test_slash_on_a_stem_is_handed_on():
    case = next(c for c in FIX["heads"] if "tremolo" in c["sean"])
    _m, hold = _head(case)
    assert not hold["hold"] and hold["why"] == "on_a_stem_the_chord_readers_hold"


def test_a_head_box_is_never_held():
    assert SS.head_box_taller_than_one_head("noteheadBlack", 1.27) is None
    assert SS.head_box_taller_than_one_head("noteheadBlack", 1.52) is None      # the tallest judged-right head box
    assert SS.head_box_taller_than_one_head("restQuarter", 3.0) is None
    assert SS.tall_box_hold({}, [], [])["hold"] is False                         # no stroke map: cannot tell, never held


# ── a stem is not a rest (the "not" half of rule 1): Sean's three stems written as quarter rests ─────────────────────────────────────

def _not_one_rest(case):
    strokes = {int(k): v for k, v in case["strokes"].items()}
    return SS.rest_box_is_not_one_rest(case["class"], case["box_height_sp"], strokes, case["covered"], case["edition"])


@pytest.mark.parametrize("i", [0, 1, 2])
def test_seans_stems_called_quarter_rests_are_held(i):
    case = FIX["stems"][i]
    said = _not_one_rest(case)
    assert said is not None and said["margin"] > 0, case["glyph"]


def test_every_judged_quarter_rest_is_kept():
    """The control that can fail: the replayed judged quarters (and the eighths boxed as quarters) hold no stroke longer than a rest's."""
    n = 0
    for c in FIX["rests"]:
        if c["class"] != "restQuarter":
            continue
        n += 1
        strokes = {int(k): v for k, v in c["strokes"].items()}
        assert SS.rest_box_is_not_one_rest(c["class"], c["box_height_sp"], strokes, c["covered"], "imslp317803") is None, c["glyph"]
    assert n >= 20


def test_the_scoped_editions_only():
    case = FIX["stems"][0]
    strokes = {int(k): v for k, v in case["strokes"].items()}
    assert SS.rest_box_is_not_one_rest(case["class"], case["box_height_sp"], strokes, case["covered"], None) is None
    assert SS.rest_box_is_not_one_rest(case["class"], 3.41, {}, [], "imslp317803") is None      # Brahms goes by the stroke, not the box
    assert SS.hold_edition({"edition_path": "x--imslp984073.pdf"}) == "imslp984073"
    assert SS.hold_edition({"edition_path": "x--imslp1.pdf"}) is None
    assert SS.rest_box_is_not_one_rest("rest8th", 6.0, {}, [], "imslp984073") is None       # only the quarter-rest class
