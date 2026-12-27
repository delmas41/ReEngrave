"""ROADMAP 2.697 -- a chord's two ties are read as a pair (switch `OMR_CHORD_TWO_TIES_READ_AS_A_PAIR`, built OFF, an allow-list). STAGED:
`chord_tie_pair` (both rules, the LAST step of the page arc pass), `adjudicators/held_chord_ties` (the entries) and EXPORT
`export._held_chord_tie_pairs`.

Every case is REAL: what the page binding asked each pure rule on the 12-25 saved gathers of Sean's truth pages (Litolff full size f013, f0259,
f078; Brahms), dumped by the lane's harness (`benchmarks/chord-tie-pair-2697/page_run.py` with `LANE_DUMP=1`) and cut to the heads round the two
chords by `benchmarks/chord-tie-pair-2697/build_fixture.py`, which replays each cut case and refuses a cut that changes the answer. `truth` in a
case is what his bar truth says at that place. Each never has a real case it stops and a test that the rule answers the other way once that
never is taken out -- so a test fails if a never is removed.
"""
from __future__ import annotations

import json
import pathlib
import types

import pytest

from tools.omr.staged import chord_tie_pair as C
from tools.omr.staged import held_chord_ties as H
from tools.omr.staged.adjudicators import held_chord_ties as HA
from tools.omr.staged.record import Outcome, Q, Subject

FIX = pathlib.Path(__file__).parent / "fixtures" / "chord_tie_pair_2_697.json"
ALL = json.loads(FIX.read_text())
RECORDS = ALL["__records__"]
HEADS = ALL["__heads__"]
CASES = {k: v for k, v in ALL.items() if not k.startswith("__")}
TWO = {k: v for k, v in CASES.items() if v["rule"] == "two"}
ONE = {k: v for k, v in CASES.items() if v["rule"] == "one"}


def _two(case, **kw):
    return C.pair_reading(case["cap"], case["cup"], case["heads"], case["sp"], case["rests"], case["signed"], consts=case["consts"], **kw)


def _one(case, **kw):
    return C.partner_reading(case["start"], case["stop"], case["heads"], case["rests"], case["signed"], share=case["share"], **kw)


# ----------------------------------------------------------------------------------------------------------------------------------------
# the switch

def test_switch_is_on_unset_and_a_deny_list(monkeypatch):
    """Landing run 11 (2026-12-27): both rules ON by default; only 0/false/no/off turn both off; `one` / `two` keep one rule alone."""
    monkeypatch.delenv(C.ENV, raising=False)
    assert C.enabled() and C.one_enabled() and C.two_enabled()
    for v in ("0", "false", "no", "off", " OFF "):
        monkeypatch.setenv(C.ENV, v)
        assert not C.enabled(), v
    for v in ("", "1", "true", "yes", "on", " ON ", "2", "both", "maybe"):
        monkeypatch.setenv(C.ENV, v)
        assert C.one_enabled() and C.two_enabled(), v
    monkeypatch.setenv(C.ENV, "one")
    assert C.one_enabled() and not C.two_enabled()
    monkeypatch.setenv(C.ENV, "two")
    assert C.two_enabled() and not C.one_enabled()


def test_the_fixture_holds_both_rules_and_real_places():
    assert len(TWO) >= 8 and len(ONE) >= 4
    assert all(c["where"] and c["truth"] and c["read"] for c in CASES.values())


# ----------------------------------------------------------------------------------------------------------------------------------------
# rule TWO: two curves between two neighbouring two-note chords, one over the top notes and one under the bottom notes

@pytest.mark.parametrize("name", sorted(TWO))
def test_two_every_real_case_answers_as_recorded(name):
    case = TWO[name]
    got = _two(case)
    assert bool(got.get("ok")) == case["expect"]["ok"], (name, got)
    assert got.get("why") == case["expect"]["why"], (name, got)
    assert [[w["which"], w["how"], sorted(w["start_keys"]), sorted(w["stop_keys"])] for w in got.get("write", [])] == case["expect"]["write"]


def test_two_reads_both_refused_curves_of_a_held_chord():
    """Litolff p3 Horn 100-101: the binder refused both curves (one head's place between two, one end unbound); the pair reads both as ties."""
    got = _two(TWO["two_both_refused_become_ties_horn_100"])
    assert got["ok"] and sorted(w["which"] for w in got["write"]) == ["cap", "cup"]
    assert all(w["how"] in ("one_line_or_space", "runs_level") for w in got["write"])


def test_two_writes_only_the_refused_curve_beside_a_written_tie():
    got = _two(TWO["two_one_already_a_tie_flute"])
    assert got["ok"] and [w["which"] for w in got["write"]] == ["cup"] and got["cap"]["how"] == "already_a_tie"


def test_two_never_where_a_note_moves_and_the_curve_tilts_his_double_slur():
    """THE CONTROL (Litolff p2 Bassoons 73, his truth: two slurs): refused with the never; without it BOTH curves are written ties -- two
    invented ties. The test fails if the never is removed."""
    case = TWO["two_double_slur_bassoons_73"]
    assert _two(case) == dict(_two(case), ok=False, why="a_note_moves_or_the_curve_tilts")
    loose = _two(case, never_tilt=False)
    assert loose["ok"] and sorted(w["which"] for w in loose["write"]) == ["cap", "cup"]
    assert all(w["how"] == "never_dropped" for w in loose["write"] if w["places"][0] != w["places"][1] or w["places"][0] is None)


def test_two_the_never_costs_a_true_tie_which_stays_unread():
    """Litolff p2 Horns 54 C5 is a true tie whose curve tilts just over one line or space while one head's place is unread: the never refuses it
    (cannot tell stays cannot tell); rule ONE reads it from its partner instead."""
    case = TWO["two_true_tie_refused_by_tilt_horns_54"]
    assert _two(case)["why"] == "a_note_moves_or_the_curve_tilts" and _two(case, never_tilt=False)["ok"]


def test_two_never_overturns_a_written_slur_even_without_the_tilt_never():
    case = TWO["two_written_slur_never_overturned"]
    assert _two(case)["why"] == "a_curve_is_read_a_slur" and _two(case, never_tilt=False)["why"] == "a_curve_is_read_a_slur"


def test_two_an_unread_accidental_stays_a_refusal():
    """Clarinet 94 (both tied in his truth): the binder refused for an accidental it could not read; the pair never turns that into an answer."""
    case = TWO["two_accidental_unknown_clarinet_94"]
    assert _two(case)["why"] == "the_binder_could_not_read_the_accidental" and not _two(case, never_tilt=False)["ok"]


def test_two_never_two_chords_that_are_not_neighbours():
    assert _two(TWO["two_something_between"])["why"] == "something_stands_between"


def test_two_never_one_curve_of_each_of_two_chords():
    assert _two(TWO["two_curves_at_different_chords"])["why"] == "the_two_curves_end_at_different_chords"


def test_two_a_pair_between_two_staves_fits_one_staff_only():
    """The under-curve of low ledger notes is filed with the staff below: the pair is asked against each neighbouring staff's heads by ink and
    fits exactly one."""
    assert not _two(TWO["two_asked_of_the_wrong_staff"])["ok"] and _two(TWO["two_asked_of_its_own_staff"])["ok"]


# ----------------------------------------------------------------------------------------------------------------------------------------
# rule ONE: on one stem, one tied note of a two-note chord ties its partner into the very next two-note chord

@pytest.mark.parametrize("name", sorted(ONE))
def test_one_every_real_case_answers_as_recorded(name):
    case = ONE[name]
    for arm, kw in (("rule", {}), ("without_stems", dict(never_two_stems=False)), ("without_next", dict(never_not_next=False)),
                    ("without_both", dict(never_two_stems=False, never_not_next=False))):
        got, want = _one(case, **kw), case["expect"][arm]
        assert bool(got.get("ok")) == want["ok"] and list(got.get("fails") or []) == want["fails"], (name, arm, got)
        if want["ok"]:
            assert sorted(got["start_keys"]) == want["start_keys"] and sorted(got["stop_keys"]) == want["stop_keys"]


def test_one_names_the_partner_of_a_tied_note():
    """Litolff p3 Horn 102: G4 is tied into the next chord on one stem, so G3 is (his truth: tied; lost before)."""
    got = _one(ONE["one_partner_named_horn_102"])
    assert got["ok"] and got["stem"]["how"] == "ink" and got["start_keys"] == ["glyph/3/1/4/4/4"] and got["stop_keys"] == ["glyph/3/1/4/5/3"]


def test_one_never_across_two_stems():
    """Horn 83: the two notes stand on two stems (each tie has its own curve). Refused; with the never dropped a partner is named."""
    case = ONE["one_two_stems_horn_83"]
    assert not _one(case)["ok"] and _one(case, never_two_stems=False)["ok"]


def test_one_the_stem_is_read_from_ink_or_the_rule_abstains():
    case = ONE["one_stem_not_read_horn_84"]
    assert _one(case)["fails"] == ["first_chord_stem_not_read_by_ink"] and _one(case, never_two_stems=False)["ok"]


def test_one_never_a_stem_with_three_heads():
    assert _one(ONE["one_three_heads_on_the_stem_horn_293"])["fails"] == ["second_chord_more_than_two_heads_on_the_stem"]


def test_one_never_when_the_next_event_is_not_that_chord_brahms_bassoon_10():
    """THE CONTROL (Brahms p1 Bassoon bar 10 into 11; his truth: B3 a half note tied, B2 an eighth NOT tied). On the page's ink each never stops
    it alone: the two notes stand on two stems; and with that never dropped, other notes stand between the B2 and the next chord. With BOTH
    dropped a tie is named on B2 -- invented. The test fails if either never stops stopping it, or if both are removed."""
    case = ONE["one_control_brahms_bassoon_10"]
    assert _one(case)["fails"] == ["first_chord_no_second_head_on_the_stem", "second_chord_no_second_head_on_the_stem"]
    assert _one(case, never_two_stems=False)["fails"] == ["something_stands_between"]          # NEVER when the next event is not that chord
    assert not _one(case, never_not_next=False)["ok"]                                              # NEVER across two stems
    loose = _one(case, never_two_stems=False, never_not_next=False)
    assert loose["ok"] and loose["start_keys"] == ["glyph/1/0/3/2/4"] and loose["stop_keys"] == ["glyph/1/0/3/3/23"]


# ----------------------------------------------------------------------------------------------------------------------------------------
# a printed head: a box with no ink of its own is none; one head boxed twice or as two halves is one

@pytest.mark.parametrize("name", sorted(HEADS))
def test_printed_heads_real_groups(name):
    h = HEADS[name]
    got = C.printed_heads(h["heads"], h["share"])
    assert [dict(keys=list(g["keys"]), place=g["place"], note=g["note"], fused=bool(g.get("fused"))) for g in got] == h["expect"]
    keys = [k for g in got for k in g["keys"]]
    assert len(keys) == len(set(keys))                                   # a box is in one printed head
    assert all(g["ink"] for g in got)                                    # never a head with no ink of its own
    for x in h["heads"]:                                                 # a box with no ink of its own, alone in its group, is no printed head
        grp = set(x.get("group") or ()) | {x["key"]}
        if not any(y.get("ink") for y in h["heads"] if (set(y.get("group") or ()) | {y["key"]}) & grp):
            assert x["key"] not in keys


def test_printed_heads_has_real_cases_of_each_kind():
    whys = " ".join(h["why"] for h in HEADS.values())
    assert "no_ink" in whys and "merged" in whys


# ----------------------------------------------------------------------------------------------------------------------------------------
# the record: what a run becomes, the entries, the ties the file writes (real rows: Litolff p3 Horn bars 100-102)

def _run(runs, row):
    return dict(next(r for r in runs if r["row"] == row))


def test_a_refused_run_becomes_a_guessed_tie_that_is_never_a_plain_tie():
    r = _run(RECORDS["runs_unset"], "obs:067028")
    assert r["status"] == "abstained" and r["why"] == "step_between"
    ev = RECORDS["two_evidence"]
    C._write_run(r, C.RULE_TWO, C.WORD_TWO, ev["start_keys"][0], ev["stop_keys"][0], r["home"], ev)
    assert (r["status"], r["kind"], r["start"], r["stop"]) == ("written", "tie", "glyph/3/1/4/3/3", "glyph/3/1/4/4/15")
    assert "why" not in r and "kind_unread" not in r
    assert r[C.RUN_KEY]["was"] == RECORDS["two_filed"]["was"] and r[C.RUN_KEY]["candidates"] == ["tie", "no tie"]
    assert r[C.RUN_KEY]["rule"] == C.RULE_TWO
    assert not H.plain_tie(r)                # GUESSED: never the witness of 2.672 or of rule ONE (a guess never proves a guess)


class _Ev:
    def __init__(self, tie_pairs):
        self._v = [types.SimpleNamespace(outcome=Outcome(t["outcome"]), value=t["value"], reason=t["reason"], subject=Subject.from_key(t["subject"]))
                   for t in tie_pairs]

    def verdicts(self, q, scope=None, subject=None):
        return self._v if q == Q.TIE_PAIR else []


class _KeptHeads:
    """The page's kept heads, as `_partner_entry` asks them."""

    def __init__(self, kept):
        self.kept = set(kept)

    def row_of(self, key):
        return key if key in self.kept else None

    def owned_here(self, row):
        return True


G3 = ("glyph/3/1/4/4/4", "glyph/3/1/4/5/3")


def test_cause_an_old_pairing_the_file_retires_is_not_already_tied():
    """THE CAUSE of 2.672's refusals Trace DP could not explain: the old `Q.TIE_PAIR` on Horn 102 G3 has reason `paired` -- EXPORT retires it,
    the tie is in no file -- yet it was counted as "the other note already tied"."""
    old = [t for t in RECORDS["tie_pairs"] if (t["value"]["start"], t["value"]["stop"]) == G3]
    assert old and all(t["outcome"] == "decided" and t["reason"] == "paired" for t in old)
    pairs, starts, stops = HA._ties_the_file_writes(_Ev(RECORDS["tie_pairs"]), Subject.from_key("page/3"), RECORDS["runs_one"])
    assert G3 not in pairs and G3[0] not in starts and G3[1] not in stops
    assert ("glyph/3/1/4/4/15", "glyph/3/1/4/5/5") in pairs               # the witness tie the binding wrote


def test_the_partner_entry_is_guessed_and_refused_where_the_file_already_ties_it():
    witness = _run(RECORDS["runs_one"], "obs:066995")
    assert H.plain_tie(witness) and witness[C.PARTNER_KEY]["fails"] == []
    ev = _Ev(RECORDS["tie_pairs"])
    pairs, starts, stops = HA._ties_the_file_writes(ev, Subject.from_key("page/3"), RECORDS["runs_one"])
    P = _KeptHeads(RECORDS["kept"])
    e = HA._partner_entry(P, witness, witness[C.PARTNER_KEY], pairs, starts, stops)
    assert e["fails"] == [] and (e["start"], e["stop"]) == G3 and e["rule"] == C.RULE_ONE and e["word"] == C.WORD_ONE
    assert e["witness"] == {"run": "obs:066995", "start": "glyph/3/1/4/4/15", "stop": "glyph/3/1/4/5/5"}
    # never a second tie where the file already writes that very pair, or ties either note to another note
    e2 = HA._partner_entry(P, witness, witness[C.PARTNER_KEY], pairs | {G3}, starts | {G3[0]}, stops | {G3[1]})
    assert e2["fails"] == ["the_other_note_already_tied"]
    e3 = HA._partner_entry(P, witness, witness[C.PARTNER_KEY], pairs, starts | {G3[0]}, stops)
    assert e3["fails"] == ["the_other_note_tied_elsewhere"]
    # a partner head the file keeps no note for is never tied
    e4 = HA._partner_entry(_KeptHeads(set(RECORDS["kept"]) - {G3[1]}), witness, witness[C.PARTNER_KEY], pairs, starts, stops)
    assert e4["fails"] == ["partner_note_not_kept"]


def test_plain_tie_refuses_a_run_the_pair_rule_wrote():
    base = {"status": "written", "kind": "tie", "start": "glyph/0/0/0/1/1", "stop": "glyph/0/0/0/2/1"}
    assert H.plain_tie(base) and not H.plain_tie(dict(base, **{C.RUN_KEY: {"rule": C.RULE_TWO}}))


# ----------------------------------------------------------------------------------------------------------------------------------------
# EXPORT: the one reader

class _Rec:
    def __init__(self, hct, pitches, pairs=True, old=()):
        self._v = {Q.HELD_CHORD_TIE: hct, Q.TIE_PAIR: ([{"subject": "glyph/0/0/0/9/9", "outcome": "decided", "value": {}}] if pairs else []) + list(old)}
        self._p = pitches

    def verdicts_of(self, q):
        return self._v.get(q, [])

    def verdict(self, q, sub):
        return next((v for v in self._v.get(q, []) if v["subject"] == sub), None)

    def value(self, q, sub):
        return self._p.get(sub)


def _hct():
    return [{"subject": "page/0", "detail": {"ties": [
        {"status": H.GUESSED, "start": "a", "stop": "b", "witness": {}},                                                      # 2.672's own
        {"status": H.GUESSED, "start": "c", "stop": "d", "start_keys": ["c", "c2"], "stop_keys": ["d"], "rule": C.RULE_ONE, "witness": {}},
        {"status": H.GUESSED, "start": "e", "stop": "f", "rule": C.RULE_TWO, "run_written": True, "witness": {}},
        {"status": "first_chord_stem_not_read_by_ink", "rule": C.RULE_ONE, "fails": ["first_chord_stem_not_read_by_ink"]}]}}]


def test_export_reads_each_rule_only_with_its_switch(monkeypatch):
    from tools.omr.staged import export as E
    pitches = {"a": "C5", "b": "C5", "c": None, "c2": "D6", "d": "D6", "e": "F5", "f": "G5"}
    monkeypatch.setenv(H.ENV, "0")
    monkeypatch.setenv(C.ENV, "0")                  # landing run 11: ours is ON by default, so OFF is the switch set off
    assert E._held_chord_tie_pairs(_Rec(_hct(), pitches)) == []                                     # both switches off: nothing
    monkeypatch.setenv(H.ENV, "1")
    assert [k for k, _e, _w in E._held_chord_tie_pairs(_Rec(_hct(), pitches))] == [("a", "b")]      # ours off: 2.672's entries only
    monkeypatch.delenv(C.ENV, raising=False)
    got = E._held_chord_tie_pairs(_Rec(_hct(), pitches))                                            # ours unset = ON: both rules
    assert [(k, w) for k, _e, w in got] == [(("a", "b"), ""), (("c2", "d"), ""), (("e", "f"), "")]
    monkeypatch.setenv(C.ENV, "one")
    assert [k for k, _e, _w in E._held_chord_tie_pairs(_Rec(_hct(), pitches))] == [("a", "b"), ("c2", "d")]
    monkeypatch.setenv(C.ENV, "two")
    assert [k for k, _e, _w in E._held_chord_tie_pairs(_Rec(_hct(), pitches))] == [("a", "b"), ("e", "f")]
    monkeypatch.setenv(C.ENV, "1")
    got = E._held_chord_tie_pairs(_Rec(_hct(), pitches))
    assert [(k, w) for k, _e, w in got] == [(("a", "b"), ""), (("c2", "d"), ""), (("e", "f"), "")]


def test_export_rule_one_writes_only_where_the_two_notes_are_one_pitch(monkeypatch):
    """The partner tie is written on whichever boxes of the two printed heads the file wrote at ONE pitch; never a pitch changed by the tie."""
    from tools.omr.staged import export as E
    monkeypatch.setenv(H.ENV, "0")
    monkeypatch.setenv(C.ENV, "one")
    got = E._held_chord_tie_pairs(_Rec(_hct(), {"c": "D6", "c2": None, "d": "D6"}))
    assert [(k, w) for k, _e, w in got] == [(("c", "d"), "")]
    got = E._held_chord_tie_pairs(_Rec(_hct(), {"c": "D6", "c2": "D6", "d": "E6"}))
    assert [(k, w) for k, _e, w in got] == [(("c", "d"), "held_chord_tie_pitches_differ")]
    got = E._held_chord_tie_pairs(_Rec(_hct(), {"c": "D6", "d": "D6"}, pairs=False))
    assert got[0][2] == "held_chord_tie_no_record_pairing"


def test_export_a_run_the_binding_wrote_is_never_left_plain_for_a_pitch(monkeypatch):
    """Rule TWO's tie is a run the page binding itself wrote: its guess follows that run wherever it is written (blue), whatever the pitches."""
    from tools.omr.staged import export as E
    monkeypatch.setenv(H.ENV, "0")
    monkeypatch.setenv(C.ENV, "two")
    got = E._held_chord_tie_pairs(_Rec(_hct(), {"e": "F5", "f": "G5"}))
    assert [(k, w) for k, _e, w in got] == [(("e", "f"), "")]


def test_export_never_makes_a_decided_tie_a_guess(monkeypatch):
    """Litolff p3 Horn 102-103 G3 and Flute 102 Bb5 (real rows): a standing `Q.TIE_PAIR` whose curve was bound at both ends already names the two
    notes -- the tie was written plain before this rule. The run the pair rule wrote there says the same again: no guess entry, the tie stays
    plain. An old pairing EXPORT retires (reason `paired`) is no such reading: there the guess stands (blue)."""
    from tools.omr.staged import export as E
    monkeypatch.setenv(H.ENV, "0")
    monkeypatch.setenv(C.ENV, "two")
    kept = [t for t in RECORDS["tie_pairs"] if t["reason"] == "paired_by_page_binding"][0]
    gone = [t for t in RECORDS["tie_pairs"] if t["reason"] == "paired"][0]
    def hct(t):
        return [{"subject": "page/3", "detail": {"ties": [{"status": H.GUESSED, "start": t["value"]["start"], "stop": t["value"]["stop"],
                                                             "rule": C.RULE_TWO, "run_written": True, "witness": {}}]}}]
    assert E._held_chord_tie_pairs(_Rec(hct(kept), {}, old=RECORDS["tie_pairs"])) == []
    got = E._held_chord_tie_pairs(_Rec(hct(gone), {}, old=RECORDS["tie_pairs"]))
    assert [(k, w) for k, _e, w in got] == [((gone["value"]["start"], gone["value"]["stop"]), "")]
