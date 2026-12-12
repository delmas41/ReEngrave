"""ROADMAP 2.449 -- a string chord with mixed lengths is reprinted as printed (flag `OMR_STRING_CHORD_REPRINT`, default OFF). STAGED EXPORT
`export._settle_string_stems_first`, `_event_duration_certain`, `_string_chord_reprint` / `_measure_events_xml`.

Sean 2026-12-12 (page-facts, stem / string staff entry): on a string staff a chord whose printed notes differ in length is ONE chord on one stem,
lasting its longest printed note; the shorter notes keep their printed look (a black head on the chord's longer value, no dot where none is
printed); never a second voice, never an invented rest.

Controls from REAL rows (CLAUDE rule 7): `fixtures/string_chord_reprint_2_449.json` holds the exporter's own head rows of four Brahms bars, as the
20261210-night record re-adjudicated with 2.447 ON (`OMR_STRING_NOTE_KEEPS_ITS_LENGTH=1`) gives them to EXPORT -- each a violin triple stop whose
bottom note is printed undotted under two dotted quarters (5/1/10/6, 5/1/9/2, 5/0/10/5; 3/0/10/4 with its 16th beam after it).
"""
from __future__ import annotations

import collections
import copy
import json
import pathlib
from types import SimpleNamespace

import pytest

FX = json.loads((pathlib.Path(__file__).parent / "fixtures" / "string_chord_reprint_2_449.json").read_text())
FLAG = "OMR_STRING_CHORD_REPRINT"
DIV = 8


def _settled(bar: str, family: str, monkeypatch):
    """The bar's head rows after the pre-pass, on a staff of `family`; and its events."""
    from tools.omr.staged import export as E
    from tools.omr.staged import staff_family as SF
    dets = copy.deepcopy(FX[bar]["detections"])
    runs = {"k": SimpleNamespace(key="k", cells={0: SimpleNamespace(detections=dets)})}
    monkeypatch.setattr(SF, "families_of_record", lambda rec, keys: {"k": {"family": family}})
    E._settle_string_stems_first(None, runs, {})
    return dets, E._group_chords(dets)


def _stop(events):
    return next(e for e in events if len({h["duration_beats"] for h in e.get("noteheads") or ()}) > 1)


def test_flag_default_off(monkeypatch):
    from tools.omr.staged import export as E
    monkeypatch.delenv(FLAG, raising=False)
    assert not E.string_chord_reprint_enabled()
    for on in ("1", "true", "yes", "on"):
        monkeypatch.setenv(FLAG, on)
        assert E.string_chord_reprint_enabled()


@pytest.mark.parametrize("bar", sorted(FX))
def test_the_cause_a_triple_stop_was_timed_by_its_lowest_note(bar, monkeypatch):
    """OFF: before 2.89 runs, the chord is grouped lowest first and `_event_units` reads its first head -- the undotted bottom note, a quarter
    (8 units); ON: the chord lasts its longest printed note, the dotted quarter (12), from the first bar decision on."""
    from tools.omr.staged import export as E
    monkeypatch.delenv(FLAG, raising=False)
    _, evs = _settled(bar, "strings", monkeypatch)
    assert E._event_units(_stop(evs), DIV) == 8
    monkeypatch.setenv(FLAG, "1")
    _, evs = _settled(bar, "strings", monkeypatch)
    assert E._event_units(_stop(evs), DIV) == 12
    assert _stop(evs).get("string_stop_mixed")


def test_5_1_10_6_the_two_voice_bar_adds_up_so_its_rests_are_written_once(monkeypatch):
    """Brahms 5/1/10/6 (6/8: an eighth chord, two eighth rests, the triple stop). OFF the upper voice came to 2.5 eighths short of the bar, the
    bar was declined and written as the old split with both rests in BOTH voices; ON it is placed in time, each rest once."""
    from tools.omr.staged import export as E
    from tools.omr.voicing import split_events_into_voices
    meter = FX["5/1/10/6"]["meter"]
    for flag, placed in ((None, False), ("1", True)):
        if flag:
            monkeypatch.setenv(FLAG, flag)
        else:
            monkeypatch.delenv(FLAG, raising=False)
        _, evs = _settled("5/1/10/6", "strings", monkeypatch)
        c = collections.Counter()
        got = E._place_voices_in_time(split_events_into_voices(evs), meter, DIV, (), c)
        assert isinstance(got, list) is placed, dict(c)
        if not placed:
            assert c["two_voice_bars_not_placed_the_fuller_voice_does_not_come_to_the_bar"] == 1


def test_3_0_10_4_the_short_timing_no_longer_lets_a_wrong_split_through(monkeypatch):
    """Brahms 3/0/10/4: timed by its bottom quarter, the triple stop let the stems-apart split "add up" and the bar was written with the 16th
    E-flat alone in voice 1 at the bar's start, its beam to the D lost. Timed by its dotted quarter the split does not add up and the bar is
    written as one voice, the beam kept (as 2.447 OFF writes it)."""
    from tools.omr.staged import export as E
    meter = FX["3/0/10/4"]["meter"]
    for flag, placed in ((None, True), ("1", False)):
        if flag:
            monkeypatch.setenv(FLAG, flag)
        else:
            monkeypatch.delenv(FLAG, raising=False)
        _, evs = _settled("3/0/10/4", "strings", monkeypatch)
        streams = E._stem_pair_streams(evs)
        assert streams is not None
        got = E._place_voices_in_time(streams, meter, DIV, (), collections.Counter())
        assert isinstance(got, list) is placed


@pytest.mark.parametrize("bar", sorted(FX))
def test_the_dotless_bottom_note_does_not_unsettle_the_chords_end(bar, monkeypatch):
    """The bottom note's own (dot-less) length is GUESSED blue (2.375: never given its mate's dot); the chord still ends when its dotted,
    READ notes end, so the chord's length stays read (OFF: the guess made the whole chord 'not read' and the bar could not be placed)."""
    from tools.omr.staged import export as E
    monkeypatch.setenv(FLAG, "1")
    _, evs = _settled(bar, "strings", monkeypatch)
    stop = _stop(evs)
    short = [h for h in stop["noteheads"] if h["duration_beats"] < stop["duration_beats"]]
    assert short and all(h.get("guess") for h in short)
    assert E._event_duration_certain(stop)
    monkeypatch.delenv(FLAG, raising=False)
    assert not E._event_duration_certain(stop)


def test_the_shorter_note_is_reprinted_on_the_chords_value_with_its_own_look(monkeypatch):
    """ON: every note of the stop lasts the chord (12 units); the bottom note is a quarter with NO dot and a black head; the dotted notes keep
    their dot. OFF: the bottom note's own duration (8)."""
    import re
    from tools.omr.staged import export as E
    monkeypatch.setenv(FLAG, "1")
    _, evs = _settled("5/1/10/6", "strings", monkeypatch)
    lines, units = E._measure_events_xml([_stop(evs)], DIV, collections.Counter())
    notes = [ln for ln in lines if "<note" in ln and "<pitch>" in ln]
    assert units == 12 and len(notes) == 3
    assert all("<duration>12</duration>" in n for n in notes)
    short = [n for n in notes if "<dot/>" not in n]
    assert len(short) == 1 and '<notehead filled="yes">normal</notehead>' in short[0] and "<type>quarter</type>" in short[0]
    assert re.search(r"<type>quarter</type>\s*<notehead", short[0])
    monkeypatch.delenv(FLAG, raising=False)
    lines, _ = E._measure_events_xml([_stop(evs)], DIV, collections.Counter())
    assert sum("<duration>8</duration>" in ln for ln in lines if "<note" in ln) == 1
    assert not any("notehead filled" in ln for ln in lines)


@pytest.mark.parametrize("family", ["woodwind", "brass", None])
def test_never_on_a_staff_not_known_to_be_strings(family, monkeypatch):
    """The same real stop on a wind, brass or unknown staff: nothing is settled before the bar is timed, nothing reprinted (held as 2.375 holds
    it; Sean 2026-12-12: those become voices -- not this lane's)."""
    from tools.omr.staged import export as E
    monkeypatch.setenv(FLAG, "1")
    dets, evs = _settled("5/1/10/6", family, monkeypatch)
    assert not any(d.get("stem_chord_own_value") for d in dets)
    assert E._event_units(_stop(evs), DIV) == 8


def test_never_where_the_beams_differ(monkeypatch):
    """Beams and flags hang at the stem's tip: a stop whose notes read different beam counts is held (2.375), never settled or reprinted."""
    from tools.omr.staged import export as E
    from tools.omr.staged import staff_family as SF
    _, evs = _settled("5/1/10/6", "strings", monkeypatch)
    heads = copy.deepcopy(_stop(evs)["noteheads"])
    heads[0]["duration_type"], heads[0]["duration_beats"] = "eighth", 0.5
    assert not E._string_stem_writes_own_values(heads, SF.STRINGS)
