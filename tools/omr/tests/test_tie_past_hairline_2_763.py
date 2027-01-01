"""ROADMAP 2.763 (STAGED) -- the other note of a held chord, where a hairline hid a chord's stem and the partner's curve is in the ink
(switch `OMR_CHORD_TIE_WHERE_A_HAIRLINE_HID_THE_STEM_AND_THE_CURVE_IS_IN_THE_INK`, default ON 2027-01-01; `chord_tie_pair.stemmed_notes` /
`curve_in_ink` / `_ask_past_hairlines`).

The fixture is REAL: Litolff full size page 1, Flutes bars 45-46 (C6+Eb6, Sean's bar truth ties both notes), the strokes, heads and stems the
page binding read on the 12-31 landing gather with 2.752 on. Two curves are printed; no reader traced the lower one, whose ink is in the page's
strokes. The controls take that ink away, or flatten it: then no second tie.
"""
from __future__ import annotations

import copy
import json
import pathlib
import types

from tools.omr.staged import chord_tie_pair as C

FIX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "tie_past_hairline_2_763.json").read_text())
LOWER_CURVE = (3508, 3560, 3564, 3578, 3580, 3589, 3601)


def _notes():
    n = FIX["notes"]
    heads = [{"members": []} for _ in range(max(h["i"] for h in n["heads"]) + 1)]
    for h in n["heads"]:
        heads[h["i"]] = {"members": h["members"]}
    return {"strokes": {int(k): v for k, v in n["strokes"].items()}, "owner": {int(k): set(v) for k, v in n["owner"].items()},
            "stem_of": {int(k): v for k, v in n["stem_of"].items()}, "stem_heads": {int(k): v for k, v in n["stem_heads"].items()}, "heads": heads}


def _partner(heads):
    return C.partner_reading(FIX["start"], FIX["stop"], heads, FIX["rests"], FIX["signed"], share=FIX["share"])


def _head(heads, key):
    return next(h for h in heads if key in h["keys"])


def _curve(strokes):
    heads = FIX["stemless_fixed"]
    got = _partner(heads)
    first, second = _head(heads, got["start_keys"][0]), _head(heads, got["stop_keys"][0])
    taken = set(FIX["curve_own"]) | set(_notes()["owner"]) | set(_notes()["stem_of"])
    return C.curve_in_ink(first, second, first["cy"] > _head(heads, FIX["start"])["cy"], strokes, taken, FIX["sp"])


def test_the_switch_is_on_unset_and_off_only_by_an_off_word(monkeypatch):
    monkeypatch.delenv(C.SLIVER_ENV, raising=False)
    assert C.sliver_enabled()
    for v in ("", "1", "true", "on", "yes"):
        monkeypatch.setenv(C.SLIVER_ENV, v)
        assert C.sliver_enabled(), v
    for v in ("0", "false", "no", "off"):
        monkeypatch.setenv(C.SLIVER_ENV, v)
        assert not C.sliver_enabled(), v


def test_a_hairline_hid_the_second_chords_stem():
    got = _partner(FIX["plain"])
    assert got["fails"] == ["second_chord_stem_not_read_by_ink"], got
    notes = C.stemmed_notes(_notes(), FIX["sp"])
    upper, lower = notes["glyph/1/1/0/12/11"], notes["glyph/1/1/0/12/8"]
    assert upper == lower and upper.startswith("stem:"), (upper, lower)
    got = _partner(FIX["stemless_fixed"])
    assert got["ok"], got
    assert "glyph/1/1/0/11/3" in got["start_keys"] and "glyph/1/1/0/12/8" in got["stop_keys"]          # the C of 45 to the C of 46


def test_the_lower_curve_is_seen_in_the_ink():
    seen = _curve(_notes()["strokes"])
    assert seen and seen["side"] == "below" and set(seen["strokes"]) <= set(LOWER_CURVE), seen


def test_no_second_curve_ink_no_second_tie():
    assert _curve({o: s for o, s in _notes()["strokes"].items() if o not in LOWER_CURVE}) is None


def test_a_flat_line_is_no_curve():
    strokes = copy.deepcopy(_notes()["strokes"])
    for o in LOWER_CURVE:
        if o in strokes:
            b = strokes[o]["box"]
            strokes[o]["box"] = [b[0], 3813.0, b[2], 3828.0]          # every piece at one height: a beam, a line, never a tie
    assert _curve(strokes) is None


def _asked(strokes):
    """`_ask_past_hairlines` over the real heads, both as the page read them and with the hairlines set aside."""
    plain_notes = {k: "as_read" for k in ()}
    I = types.SimpleNamespace(note_of=plain_notes, notes=_notes(), strokes=strokes, signed=set(FIX["signed"]), consts={"share": FIX["share"]})
    I.heads = lambda home, own: copy.deepcopy(FIX["plain"] if I.note_of is plain_notes else FIX["stemless_fixed"])
    was = _partner(FIX["plain"])
    curves = [{"home": "staff/1/1/0", "sp": FIX["sp"], "own": set(FIX["curve_own"])}]
    return was, C._ask_past_hairlines(I, {"start": FIX["start"], "stop": FIX["stop"]}, "staff/1/1/0", (), {"rests": FIX["rests"]}, was, curves)


def test_the_partner_is_asked_again_and_taken_only_with_its_curve():
    was, got = _asked(_notes()["strokes"])
    assert got["ok"] and got["curve_in_ink"]["side"] == "below", got
    was, got = _asked({o: s for o, s in _notes()["strokes"].items() if o not in LOWER_CURVE})
    assert got == was and not got["ok"], got
