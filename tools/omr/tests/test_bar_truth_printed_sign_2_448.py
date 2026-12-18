"""The bar-truth scorer reads Sean's `!` (a sign the page PRINTS though the key already gives it: `Ab5!`), as the 2.448 session's
`fill.py` writes it. The real case: Litolff p4, the bars whose last eighth carries a printed flat the key already gives (his words on tile
81: "the very last eighth note should have a flat sign in front of it"). The scorer's copy of the grammar had fallen behind and raised
`bad pitch 'Ab5!'`, so the whole page could not be scored (2026-12-18)."""
import json
import pathlib

import pytest

from tools.omr.staged import bar_truth as BT

ROOT = pathlib.Path(__file__).resolve().parents[3]
PAGE4 = ROOT / "data" / "hand-truth" / "bars" / "imslp984073" / "4.json"


def test_a_printed_sign_is_the_same_pitch_and_is_flagged():
    assert BT._pitch("Ab5!") == ("A", 5, -1, True)
    assert BT._pitch("Ab5") == ("A", 5, -1, False)        # the control: the same note with no printed sign is not flagged
    assert BT._pitch("An5") == ("A", 5, 0, True)          # a natural was always a printed sign


def test_his_real_bars_parse_with_the_printed_sign_on_one_note_of_a_chord_too():
    one = BT.parse_bar("Bb4+Bb5/8 C6/8 Bb5/8 Ab5!/8")[0]
    assert [(p["step"], p["octave"], p["alter"]) for p in one[-1]["pitches"]] == [("A", 5, -1)]
    assert one[-1]["pitches"][0]["natural"] is True and one[0]["pitches"][0]["natural"] is False
    chord = BT.parse_bar("C5+C6/8 D5+D6/8 C5+C6/8 Bb4!+Bb5!/8")[0]
    assert [(p["step"], p["octave"], p["alter"], p["natural"]) for p in chord[-1]["pitches"]] == [("B", 4, -1, True), ("B", 5, -1, True)]


def test_a_stray_mark_is_still_refused():
    for bad in ("Ab5!!", "A!b5", "!Ab5", "Ab!"):
        with pytest.raises(ValueError):
            BT._pitch(bad)


def test_every_bar_of_his_page_4_parses():
    if not PAGE4.exists():
        pytest.skip("the page-4 truth file is not in this tree")
    text = PAGE4.read_text()
    assert "!" in text                                        # the control: the page really uses the mark
    bars, n = json.loads(text), 0
    for b in (bars if isinstance(bars, list) else bars.get("bars") or []):
        ev = b.get("events") if isinstance(b, dict) else None
        if isinstance(ev, str) and ev.strip():
            BT.parse_bar(ev)
            n += 1
    assert n > 100
