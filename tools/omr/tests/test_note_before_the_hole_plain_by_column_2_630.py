"""ROADMAP 2.630 -- a note kept BEFORE the hole of its bar is written plain when the score's column confirms its beat
(`OMR_NOTE_BEFORE_THE_HOLE_PLAIN_BY_COLUMN`, allow-list, built OFF). STAGED EXPORT `_mark_kept_onsets`.

Sean 2026-12-23, asked whether a note kept in a bar with an unread hole (blue since his 2026-10-14 "write kept notes blue") may be black where it lines up
with other instruments' plainly read notes on the same beat: *"Use it for notes before the hole. But keep the notes after the hole blue."*

CONTROLS ARE REAL BARS (CLAUDE rule 7): `data_kept_by_column_2_630.json.gz` holds seven partial bars of today's main, re-adjudicated from the saved gathers --
full-size Litolff pp 2, 5 (f0259) and p 1 (f013), Brahms pp 1 and 4 -- each with its plan as the export had it BEFORE the kept-onset step (real heads, real boxes,
real guesses), the real column table of its bar and system (every other staff's heads written in bars that add up: where each stands, its beat, whether it was
plain), and the lines the real writer gave with the switch ON and unset. Every control is also run with its guard removed and must FAIL there.
"""
from __future__ import annotations

import collections
import copy
import gzip
import json
import pathlib
import re
import types

import pytest

from tools.omr.staged import export as E

HERE = pathlib.Path(__file__).parent
ENV = E.NOTE_BEFORE_THE_HOLE_PLAIN_ENV


def _bars():
    return json.load(gzip.open(HERE / "data_kept_by_column_2_630.json.gz", "rt"))


def _bar(plate, key, staff):
    for b in _bars():
        if b["plate"] == plate and b["key"] == list(key) and b["staff"] == staff:
            return b
    raise KeyError((plate, key, staff))


def _plan(bar):
    pool = copy.deepcopy(bar["plan"]["events"])
    streams = []
    for s in bar["plan"]["streams"]:
        d = {"status": s["status"], "events": [pool[i] for i in s["events"]]}
        for k in ("pre", "mid", "suf"):
            if k in s:
                d[k] = [pool[i] for i in s[k]]
        if "gap_units" in s:
            d["gap_units"] = s["gap_units"]
        streams.append(d)
    return {"ok": True, "streams": streams, "two_voice": bar["plan"]["two_voice"], "gap_units": bar["plan"]["gap_units"],
            "mate_events": [pool[i] for i in bar["plan"]["mate_events"]]}


def _column(bar, rows=None, counters=None):
    key = tuple(bar["key"])
    E._COLUMN["ink"] = {g: tuple(v) for g, v in bar["ink"].items()}           # where each head's own ink stands (Q.HEAD_INK's trimmed oval)
    return {"table": {key: bar["column_rows"] if rows is None else rows}, "widths": {key[:2]: bar["widths"]}, "key": key, "staff": bar["staff"],
            "divisions": bar["divisions"], "counters": collections.Counter() if counters is None else counters}


def _heads(plan, side):
    return [h for p in plan["streams"] if p["status"] != "complete" for e in p[side] if e.get("kind") != "rest" for h in e["noteheads"]]


def _kept(h):
    g = h.get("guess") or {}
    return [x.get("rule") for x in [g] + list(g.get("also") or ())]


def _run_mark(bar, column=True, rows=None):
    plan = _plan(bar)
    E._mark_kept_onsets(plan, _column(bar, rows) if column else None)
    return plan


@pytest.fixture(autouse=True)
def _clean(monkeypatch):
    monkeypatch.setitem(E._COLUMN, "trace", None)
    monkeypatch.setitem(E._COLUMN, "table", None)
    monkeypatch.setitem(E._COLUMN, "ink", None)
    monkeypatch.delenv(ENV, raising=False)


# ---------------------------------------------------------------- the switch
def test_the_switch_is_an_allow_list(monkeypatch):
    for v in ("", "0", "false", "no", "off", "2", "enabled", "unset"):
        monkeypatch.setenv(ENV, v)
        assert not E.note_before_the_hole_plain_by_column_enabled()
    monkeypatch.delenv(ENV, raising=False)
    assert not E.note_before_the_hole_plain_by_column_enabled()
    for v in ("1", "true", "yes", "on", " ON ", "True"):
        monkeypatch.setenv(ENV, v)
        assert E.note_before_the_hole_plain_by_column_enabled()


def test_the_switch_control_fails_with_a_deny_list(monkeypatch):
    monkeypatch.setattr(E, "note_before_the_hole_plain_by_column_enabled",
                        lambda: E.os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off"))
    with pytest.raises(AssertionError):
        test_the_switch_is_an_allow_list(monkeypatch)


# ---------------------------------------------------------------- the controls (each a real bar)
def _control_before_the_hole_with_a_plain_witness():
    """Brahms p4 system 1, staff 12, bar 8: four notes before the hole stand in columns where other staves' plainly read notes play on the same beat."""
    bar = _bar("br014", (4, 1, 8), 12)
    off = _heads(_run_mark(bar, column=False), "pre")
    c = collections.Counter()
    plan = _plan(bar)
    E._mark_kept_onsets(plan, _column(bar, counters=c))
    on = _heads(plan, "pre")
    assert off and all(_kept(h) == ["onset_from_partial_bar_prefix"] for h in off)      # unset: every one is blue for its beat
    assert all(not h.get("guess") for h in on)                                          # ON: plain
    assert c["notes_before_the_hole_made_plain_by_column"] == len(on) == 4
    assert c["notes_before_the_hole_made_plain_by_two_staves"] == 4                     # at least two staves each
    return bar


def test_control_a_note_before_the_hole_with_a_plain_witness_in_its_column():
    _control_before_the_hole_with_a_plain_witness()


def test_control_a_fails_with_the_switch_unset():
    """Shown failing: with no column (the switch unset) the same notes are blue."""
    bar = _bar("br014", (4, 1, 8), 12)
    heads = _heads(_run_mark(bar, column=False), "pre")
    assert all(h.get("guess") for h in heads)
    with pytest.raises(AssertionError):
        assert all(not h.get("guess") for h in heads)


def _control_after_the_hole_stays_blue():
    """Brahms p1 system 0, staff 8, bar 0: the notes after the hole stand in columns that agree -- and stay blue (his ruling)."""
    bar = _bar("br014", (1, 0, 0), 8)
    c = collections.Counter()
    plan = _plan(bar)
    E._mark_kept_onsets(plan, _column(bar, counters=c))
    suf = _heads(plan, "suf")
    assert suf and all(_kept(h) == ["onset_from_partial_bar_suffix"] for h in suf)
    assert c["notes_after_the_hole_stay_blue"] == len(suf)
    return plan


def test_control_b_a_note_after_the_hole_stays_blue_though_the_column_agrees():
    plan = _control_after_the_hole_stays_blue()
    assert all(not h.get("guess") for h in _heads(plan, "pre"))            # the notes before it in the same bar are plain


def test_control_b_fails_without_its_guard(monkeypatch):
    monkeypatch.setattr(E, "_column_may_lift", lambda side, is_rest: not is_rest)       # the side guard removed: after the hole lifts too
    with pytest.raises(AssertionError):
        _control_after_the_hole_stays_blue()


def _control_the_beat_disagrees():
    """Brahms p1 system 0, staff 3, bar 4: the two notes at beat 2 stand under plainly read notes of other staves on another beat -- Sean judged both wrong."""
    bar = _bar("br014", (1, 0, 4), 3)
    plan = _plan(bar)
    E._mark_kept_onsets(plan, _column(bar))
    by_onset = {}
    u = 0
    for e in plan["streams"][0]["pre"]:
        by_onset[u] = e
        u += E._event_units(e, bar["divisions"])
    assert any(not h.get("guess") for e in by_onset.values() for h in e["noteheads"])             # the first beat's notes agree and are plain
    late = [h for e in by_onset.values() if e is not by_onset[0] for h in e["noteheads"]]
    assert late and all(_kept(h) == ["onset_from_partial_bar_prefix"] for h in late)              # the notes at the other beat stay blue


def test_control_c_a_note_whose_column_names_another_beat_stays_blue():
    _control_the_beat_disagrees()


def test_control_c_fails_without_its_guard(monkeypatch):
    real = E._column_says

    def forgiving(column, head, onset):
        s = real(column, head, onset)
        return dict(s, verdict="agrees") if s["verdict"] == "disagrees" else s       # the beat is not compared

    monkeypatch.setattr(E, "_column_says", forgiving)
    with pytest.raises(AssertionError):
        _control_the_beat_disagrees()


def _control_own_doubt_stays(monkeypatch):
    """A REAL head with a REAL doubt of its own (Brahms p1 system 0, staff 6, bar 0, a note kept after the hole), the column's verdict given as 'agrees':
    only the reason 'its beat rests on nothing having been missed before it' is lifted; the note stays blue for its own doubt."""
    bar = _bar("br014", (1, 0, 0), 6)
    plan = _plan(bar)
    doubt = [h for h in _heads(plan, "suf") if h.get("guess")]
    assert doubt, "the real bar holds a kept note with a doubt of its own"
    own = copy.deepcopy(doubt[0]["guess"])
    for p in plan["streams"]:
        p["pre"], p["suf"] = p["suf"], p["pre"]                      # the same real events, standing before the hole for this control
    monkeypatch.setattr(E, "_column_says", lambda column, head, onset: {"verdict": "agrees", "staves": 2})
    E._mark_kept_onsets(plan, _column(bar))
    after = [h for h in _heads(plan, "pre") if h["glyph"] == doubt[0]["glyph"]][0]
    assert after.get("guess") and after["guess"]["rule"] == own["rule"]
    assert "onset_from_partial_bar_prefix" not in _kept(after)       # the kept reason is lifted, the note's own doubt stays


def test_control_d_a_note_with_a_doubt_of_its_own_stays_blue_for_it(monkeypatch):
    _control_own_doubt_stays(monkeypatch)


def test_control_d_fails_without_its_guard(monkeypatch):
    monkeypatch.setattr(E, "_lift_kept_reason", lambda head: head.pop("guess", None))     # lifting takes every guess off the note
    with pytest.raises(AssertionError):
        _control_own_doubt_stays(monkeypatch)


def _control_a_witness_that_is_a_guess():
    """The real column of Brahms p4 bar 8 with every witness itself a guess (not plain): nothing confirms the beat, the notes stay blue."""
    bar = _bar("br014", (4, 1, 8), 12)
    rows = [dict(r, plain=False) for r in bar["column_rows"]]
    c = collections.Counter()
    plan = _plan(bar)
    E._mark_kept_onsets(plan, _column(bar, rows, c))
    pre = _heads(plan, "pre")
    assert pre and all(_kept(h) == ["onset_from_partial_bar_prefix"] for h in pre)
    assert c["notes_before_the_hole_blue_column_witness_is_a_guess"] == len(pre)
    assert c["notes_before_the_hole_made_plain_by_column"] == 0


def test_control_e_a_column_whose_only_witnesses_are_guesses_keeps_the_note_blue():
    _control_a_witness_that_is_a_guess()


def test_control_e_a_witness_after_a_guessed_event_of_its_own_voice_is_a_guess_too():
    bar = _bar("br014", (4, 1, 8), 12)
    rows = [dict(r, prefix_plain=False) for r in bar["column_rows"]]
    plan = _plan(bar)
    E._mark_kept_onsets(plan, _column(bar, rows))
    assert all(h.get("guess") for h in _heads(plan, "pre"))


def test_control_e_fails_without_its_guard(monkeypatch):
    monkeypatch.setattr(E, "_is_firm_witness", lambda r: True)                      # any head in the column is a witness
    with pytest.raises(AssertionError):
        _control_a_witness_that_is_a_guess()


def test_a_column_with_no_other_staff_note_is_silent_and_the_note_stays_blue():
    """Full-size Litolff p2 (f0259) system 0, staff 4, bar 10: nothing of another staff stands in the column."""
    bar = _bar("f0259", (2, 0, 10), 4)
    c = collections.Counter()
    plan = _plan(bar)
    E._mark_kept_onsets(plan, _column(bar, counters=c))
    notes = _heads(plan, "pre")
    assert notes and all(_kept(h) == ["onset_from_partial_bar_prefix"] for h in notes)
    assert c["notes_before_the_hole_blue_column_silent"] == len(notes)


def test_a_litolff_note_before_the_hole_that_sean_judged_right_is_plain_by_two_staves():
    """Full-size Litolff p5 (f0259), system 0, staff 5, bar 7: judged right by his bar truth."""
    bar = _bar("f0259", (5, 0, 7), 5)
    c = collections.Counter()
    plan = _plan(bar)
    E._mark_kept_onsets(plan, _column(bar, counters=c))
    assert c["notes_before_the_hole_made_plain_by_column"] >= 1 and all(not h.get("guess") for h in _heads(plan, "pre"))


def test_a_head_whose_ink_was_not_read_has_no_place_and_stays_blue():
    """Boxes identify, the ink is read: a kept head with no `Q.HEAD_INK` reading is not placed in a column (it stays blue); the box is never the answer."""
    bar = _bar("br014", (4, 1, 8), 12)
    c = collections.Counter()
    plan = _plan(bar)
    column = _column(bar, counters=c)
    E._COLUMN["ink"] = {}                                           # no head's ink was read
    E._mark_kept_onsets(plan, column)
    pre = _heads(plan, "pre")
    assert pre and all(_kept(h) == ["onset_from_partial_bar_prefix"] for h in pre)
    assert c["notes_before_the_hole_blue_column_silent"] == len(pre)


def test_a_rest_is_never_lifted(monkeypatch):
    """His word was 'notes': a rest kept before the hole stays blue even where its column agrees."""
    bar = _bar("f0259", (2, 0, 10), 4)
    plan = _plan(bar)
    rests = [e for p in plan["streams"] if p["status"] != "complete" for e in p["pre"] if e.get("kind") == "rest"]
    assert rests
    monkeypatch.setattr(E, "_column_says", lambda column, head, onset: {"verdict": "agrees", "staves": 3})
    c = collections.Counter()
    E._mark_kept_onsets(plan, _column(bar, counters=c))
    assert all(r["rest"].get("guess") for r in rests) and c["rests_in_a_kept_bar_stay_blue"] == len(rests)


# ---------------------------------------------------------------- the writer: red mark unchanged, unset byte-identical
def _write(bar, on):
    run = types.SimpleNamespace(page=bar["key"][0], system=bar["key"][1], staff=bar["staff"], condensed_from=None, key="x")
    plan = _plan(bar)
    counters = collections.Counter()
    E._COLUMN["ink"] = {g: tuple(v) for g, v in bar["ink"].items()}
    E._COLUMN["table"] = {tuple(bar["key"]): bar["column_rows"]} if on else None
    E._COLUMN["widths"] = {tuple(bar["key"][:2]): bar["widths"]} if on else None
    try:
        return E._partial_measure_xml(None, run, bar["key"][2], plan, bar["divisions"], counters, bar["why"]), counters
    finally:
        E._COLUMN["table"] = E._COLUMN["widths"] = E._COLUMN["ink"] = None


@pytest.fixture
def no_beams(monkeypatch):
    monkeypatch.setattr(E, "_annotate_beams_for", lambda *a, **k: None)


@pytest.mark.parametrize("i", range(7))
def test_the_real_writer_gives_the_real_lines_unset_and_on(i, no_beams):
    bar = _bars()[i]
    off, _ = _write(bar, on=False)
    on, c = _write(bar, on=True)
    plain = lambda lines: [re.sub(r' rg="[^"]*"', "", ln) for ln in lines]          # the capture was a traced export (each note carries its glyph id)
    assert off == plain(bar["lines_off"])                # unset: exactly what main wrote
    assert on == plain(bar["lines_on"])
    blue = lambda lines: sum(1 for ln in lines if E.GUESS_COLOR in ln and "<note" in ln)
    assert blue(on) == blue(off) - c["notes_before_the_hole_made_plain_by_column"]


def _control_the_bar_keeps_its_red_mark(no_beams_unused=None):
    bar = _bar("br014", (4, 1, 8), 12)
    off, _ = _write(bar, on=False)
    on, c = _write(bar, on=True)
    assert c["notes_before_the_hole_made_plain_by_column"] > 0
    red = lambda lines: [ln for ln in lines if E.UNREAD_BAR_MARK_COLOR in ln and ("<bracket" in ln or ">unread</words>" in ln)]
    assert red(on) and red(on) == red(off)               # the bar's red unread bracket and word are exactly as before


def test_control_f_the_bar_keeps_its_red_mark(no_beams):
    _control_the_bar_keeps_its_red_mark()


def test_control_f_fails_without_the_red_mark(no_beams, monkeypatch):
    monkeypatch.setattr(E, "_gap_xml", lambda *a, **k: [])                         # the gap's red mark removed
    with pytest.raises(AssertionError):
        _control_the_bar_keeps_its_red_mark()


def test_the_unset_path_never_touches_the_column(no_beams):
    bar = _bar("br014", (1, 0, 4), 3)
    plan = _plan(bar)
    before = copy.deepcopy(plan)
    E._mark_kept_onsets(plan)                                                         # no column: the old behaviour for every event
    assert all(_kept(h) == ["onset_from_partial_bar_prefix"] for h in _heads(plan, "pre"))
    assert all(_kept(h) == ["onset_from_partial_bar_suffix"] for h in _heads(plan, "suf") if not (h in _heads(before, "suf") and h.get("guess")))


# ---------------------------------------------------------------- the counters are registered
def test_the_counters_are_known_to_the_registry():
    from tools.omr.staged import counter_kinds as K
    for name in ("notes_before_the_hole_made_plain_by_column", "notes_before_the_hole_made_plain_by_two_staves",
                 "notes_before_the_hole_column_agrees_own_doubt_stays", "notes_before_the_hole_blue_column_silent",
                 "notes_before_the_hole_blue_column_disagrees", "notes_before_the_hole_blue_column_witness_is_a_guess",
                 "notes_after_the_hole_stay_blue", "rests_in_a_kept_bar_stay_blue"):
        assert K.kind_of("written", name) == K.COUNT
