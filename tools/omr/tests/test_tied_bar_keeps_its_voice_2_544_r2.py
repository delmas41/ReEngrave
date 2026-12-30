"""ROADMAP 2.544 round 2 -- two STAGED EXPORT rules, each behind its own switch, both default OFF.

RULE 1 (`OMR_TIED_BAR_KEEPS_ITS_VOICE`): a bar written in one voice is written in the voice of the note it is tied to in the bar beside it. NEVER with a
tied stem read up; NEVER where its ties lead into both voices; NEVER a bar in two voices; no pitch, value, rest or beat moves.
The control is the REAL case (rule 7): Brahms p5 Flute, bars 80 -> 81 (Sean's bar truth: both notes tied). `fixtures/tied_bar_voice_brahms_p5_flute_2544.json.gz`
holds the saved record's own rows for the staff's first four bars, cut to the rows that change nothing in either file when they are left out; both writers run
on it whole. Bar 80 is in two voices, the tie starts in the lower; bar 81 is one voice, so the tie ended in voice 1 and LilyPond drew nothing.

RULE 2 (`OMR_TIE_UNDER_ANOTHER_CURVE_STAYS`): a tie read at both its notes gives way only to a written curve on those same two notes. Rows: Brahms p4 Horn
71 G4 (`4/1/3/1/1 -> 4/1/3/1/3`, tied in Sean's bar truth), whose box a slur ending on the same note also names; and Brahms p1 Violin 16 C4.
"""
import collections
import gzip
import json
import pathlib
import xml.etree.ElementTree as ET

import pytest

from tools.omr.staged import export as SX
from tools.omr.staged import lilypond as LY

FIX = pathlib.Path(__file__).parent / "fixtures" / "tied_bar_voice_brahms_p5_flute_2544.json.gz"


@pytest.fixture
def voice_rule(monkeypatch):
    def set_(on):
        monkeypatch.setenv(SX.TIED_BAR_VOICE_ENV, "1") if on else monkeypatch.delenv(SX.TIED_BAR_VOICE_ENV, raising=False)
    return set_


def _notes():
    out = SX.to_musicxml({"record": json.loads(gzip.open(FIX, "rt").read())})
    xml = out[0] if isinstance(out, tuple) else out
    root = ET.fromstring(xml.encode() if isinstance(xml, str) else xml)
    return [dict(bar=int(m.get("number")), pitch=(n.findtext("pitch/step") or "rest") + (n.findtext("pitch/octave") or ""), type=n.findtext("type"),
                 dots=len(n.findall("dot")), voice=n.findtext("voice"), ties=[t.get("type") for t in n.findall("tie")])
            for p in root.findall("part")[:1] for m in p.findall("measure") for n in m.findall("note")]


def _lily_bars():
    out = LY.to_lilypond({"record": json.loads(gzip.open(FIX, "rt").read())})
    text = out[0] if isinstance(out, tuple) else out
    return [ln.strip() for ln in text.splitlines() if ln.strip().endswith("|")]


def _tie_voices(notes):
    return ({n["voice"] for n in notes if n["bar"] == 2 and "start" in n["ties"]}, {n["voice"] for n in notes if n["bar"] == 3 and "stop" in n["ties"]})


def test_the_real_case_fails_with_the_switch_off(voice_rule):
    voice_rule(False)
    notes = _notes()
    assert sum("start" in n["ties"] for n in notes if n["bar"] == 2) == 2          # both ties are in the file ...
    assert _tie_voices(notes) == ({"2"}, {"1"})                                    # ... from one voice into another
    assert "\\context Voice" not in "".join(_lily_bars())


def test_the_real_case_is_one_voice_with_the_switch_on(voice_rule):
    voice_rule(False)
    before, lily_before = _notes(), _lily_bars()
    voice_rule(True)
    after, lily_after = _notes(), _lily_bars()
    assert _tie_voices(after) == ({"2"}, {"2"})
    assert {n["voice"] for n in after if n["bar"] == 3} == {"2"}                   # the whole bar, never one note split off it
    plain = lambda ns: [{k: v for k, v in n.items() if k != "voice"} for n in ns]
    assert plain(before) == plain(after)                                           # no note, rest, value, tie or order moved
    assert [n for n in before if n["bar"] != 3] == [n for n in after if n["bar"] != 3]
    body = lily_before[2][:-len(" |")]
    assert lily_after[2] == '\\context Voice = "2" { \\oneVoice ' + body + " } |"
    assert lily_after[:2] + lily_after[3:] == lily_before[:2] + lily_before[3:]


def test_the_switches_are_off_unless_named(monkeypatch):
    for env, on in ((SX.TIED_BAR_VOICE_ENV, SX.tied_bar_keeps_its_voice_enabled), (SX.TIE_UNDER_ANOTHER_CURVE_ENV, SX.tie_under_another_curve_stays_enabled)):
        monkeypatch.delenv(env, raising=False)
        assert on() is False
        for word, want in (("", False), ("0", False), ("off", False), ("1", True), ("true", True), ("yes", True), ("on", True)):
            monkeypatch.setenv(env, word)
            assert on() is want


# --- the nevers of rule 1, on the rule itself


def _rule(voices_of_first, stem="down", second_split=None, tied=True):
    """Three bars: bar 0 in two voices holding the tied note `a` in `voices_of_first`; bar 1 one voice; bar 2 one voice, or two with `second_split`."""
    a, b, c, d = ({"glyph": g} for g in "abcd")
    b["stem_direction_read"] = stem
    cells = [SX.Cell(5, 0, 0, i) for i in range(3)]
    bars = [(cells[0], {id(a): voices_of_first}), (cells[1], None), (cells[2], None if second_split is None else {id(d): second_split})]
    spans = [((0, 0), (1, 0), a, b), ((1, 1), (2, 0), c, d)] if tied else []
    counters = {}
    SX._tied_bars_keep_their_voice(bars, spans, counters)
    return [x.written_voice for x in cells], counters


def test_one_held_line_moves_together():
    assert _rule({2}) == ([0, 2, 2], {"tied_bars_written_in_the_lower_voice": 2})


def test_never_a_tied_stem_read_up():
    assert _rule({2}, stem="up") == ([0, 0, 0], {"tied_bar_left_a_tied_stem_read_up": 1})


def test_never_where_the_ties_lead_into_both_voices():
    assert _rule({2}, second_split={1}) == ([0, 0, 0], {"tied_bar_left_its_ties_lead_into_both_voices": 1})


def test_never_where_the_tied_note_shares_its_beat_with_a_stem_read_the_other_way(monkeypatch):
    """Brahms p1 Bassoon 14 -> 15 (Sean's answer: "the first eighth is two voices (stems up and down)"): the tied Db3, stem down, and E4, stem up, on one
    beat of a bar the file writes in one voice. The bar stays where it is: the notes after it are the first player's."""
    a, db, e = {"glyph": "glyph/1/0/3/6/3"}, {"glyph": "Db3", "stem_direction_read": "down"}, {"glyph": "glyph/1/1/3/0/14", "stem_direction_read": "up"}
    monkeypatch.setattr(SX, "_events", lambda cell: [{"noteheads": [db, e]}])
    for other, want in (("up", 0), ("down", 2)):
        e["stem_direction_read"] = other
        cells = [SX.Cell(1, 0, 3, 6), SX.Cell(1, 1, 3, 0)]
        SX._tied_bars_keep_their_voice([(cells[0], {id(a): {2}}), (cells[1], None)], [((0, 0), (1, 0), a, db)], {})
        assert cells[1].written_voice == want


def test_nothing_moves_from_the_upper_voice_from_a_unison_or_without_a_tie():
    assert _rule({1}) == ([0, 0, 0], {}) and _rule({1, 2}) == ([0, 0, 0], {}) and _rule({2}, tied=False) == ([0, 0, 0], {})


# --- LilyPond: an arc that was drawn before is still drawn


def _bar(kind="single", moved=False, **ev):
    b = LY._Bar(kind, None, "treble", None, events=[dict(ev)] if kind == "single" else [])
    b.written_voice = 2 if moved else 0
    return b


def test_a_slur_out_of_a_moved_bar_takes_the_next_bar_with_it():
    """A slur from a moved bar that ends two plain bars on would not be drawn from one context into another."""
    bars = [_bar(moved=True, slur_states=[(1, "start")]), _bar(slur_states=[]), _bar(slur_states=[(1, "stop")]), _bar()]
    LY._bars_in_one_context(bars, {})
    assert [b.written_voice for b in bars] == [2, 2, 2, 0]


def test_no_bar_changes_where_none_was_moved_and_never_across_a_two_voice_bar():
    bars = [_bar(slur_states=[(1, "start")]), _bar(slur_states=[(1, "stop")])]
    LY._bars_in_one_context(bars, {})
    assert [b.written_voice for b in bars] == [0, 0]
    bars = [_bar(moved=True, slur_states=[(1, "start")]), _bar("two_voice"), _bar(slur_states=[(1, "stop")])]
    LY._bars_in_one_context(bars, {})
    assert [b.written_voice for b in bars] == [2, 0, 0]


# --- rule 2


class _Rec:
    def __init__(self, verdicts):
        self._vs = verdicts

    def obs_of(self, q):
        return []

    def verdicts_of(self, q):
        return [v for v in self._vs if v["quantity"] == q]

    def verdict(self, q, sub):
        return next((v for v in self._vs if v["quantity"] == q and v["subject"] == sub), None)


HORN = ("glyph/4/1/3/1/1", "glyph/4/1/3/1/3")


def _read(monkeypatch, on, start="glyph/4/1/3/0/26", kind="slur", reason="paired_by_page_binding"):
    monkeypatch.setenv("OMR_PAGE_ARC_WRITE", "1")
    monkeypatch.setenv(SX.TIE_UNDER_ANOTHER_CURVE_ENV, "1" if on else "0")
    Q = SX.Q
    pair = [{"id": "v%d" % i, "subject": s, "quantity": Q.TIE_PAIR, "outcome": "decided", "reason": reason, "value": {"start": HORN[0], "stop": HORN[1]}}
            for i, s in enumerate(("glyph/4/1/3/1/0", "glyph/4/1/2/1/0"))]
    run = {"id": "r", "subject": "page/4", "quantity": Q.PAGE_ARC_BINDING, "outcome": "decided", "value": {},
           "detail": {"runs": [dict(row="obs:075347", status="written", kind=kind, start=start, stop=HORN[1],
                                    witnesses=["glyph/4/1/2/1/0", "glyph/4/1/3/1/0"])]}}
    r = SX._arc_reading(_Rec(pair + [run]))
    return r, dict(r["counts"])


def test_the_real_tie_is_lost_with_the_switch_off_and_stays_with_it_on(monkeypatch):
    r, _c = _read(monkeypatch, False)
    assert HORN not in r["ties"]["pairs"]
    r, c = _read(monkeypatch, True)
    assert HORN in r["ties"]["pairs"] and c["tie_kept_beside_another_curve"] == 1 and c["page_arc_tie_pairs_replaced"] == 0
    assert "page_arc/obs:075347" in r["slurs"]                                     # the slur is still written


def test_never_where_the_written_curve_joins_the_same_two_notes(monkeypatch):
    r, c = _read(monkeypatch, True, start=HORN[0])
    assert HORN not in r["ties"]["pairs"] and "tie_kept_beside_another_curve" not in c


def test_never_a_pair_the_old_nearest_heads_reading_made(monkeypatch):
    r, _c = _read(monkeypatch, True, reason="paired")
    assert HORN not in r["ties"]["pairs"]


def test_the_red_words_of_the_curve_written_as_the_tie_go_and_only_those(monkeypatch):
    """Brahms p1 Violin 16 (his bar truth: C4 tied): the open run obs:069369 names both the tie's notes and one other; without this the file asked
    `arc: tie or slur unread` at that other note about the curve it had just written as the tie."""
    a, b = "glyph/1/1/9/1/5", "glyph/1/1/9/2/1"
    run = {"row": "obs:069369", "witnesses": ["glyph/1/1/9/1/38", "glyph/1/1/9/2/19"]}
    monkeypatch.setattr(SX._not_dropped, "open_run_notes", lambda r: r.get("n") or [(a, "start"), ("glyph/1/1/9/2/4", "stop"), (b, "stop")])
    kept = {(a, b): ["glyph/1/1/9/1/29", "glyph/1/1/9/1/38", "glyph/1/1/9/2/19"]}

    def rows(run_, start=True, stop=True):
        dets = [{"glyph": a, "category": "notehead", "tied_to_next": start}, {"glyph": b, "category": "notehead", "tied_from_prev": stop}]
        monkeypatch.setattr(SX, "_flatten_part", lambda part: ([{"detections": dets}], []))
        return SX._open_runs_written_as_a_kept_tie([["part"]], [run_], kept)

    assert rows(run) == {"obs:069369"}
    assert rows(run, stop=False) == set()                                          # the tie was not written in the end
    assert rows(dict(run, n=[(a, "start")])) == set()                              # it names one of the two notes
    assert rows(dict(run, witnesses=["glyph/1/1/9/9/9"])) == set()                 # another curve's box
