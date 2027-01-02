"""ROADMAP 2.734 -- a curve is bound to its two notes first and named afterwards (switch `OMR_ARC_BOUND_FIRST_THEN_NAMED`, default ON 2027-01-01). STAGED: the page arc pass and EXPORT.

THE RULE (Sean, 2026-12-29: "I just mean an accidental that would make it different than what the first note was"): two neighbouring notes on one line or space, no changing sign before
the second: a tie, and the second note has the first one's pitch. Else a slur. A sign seen and not read leaves the curve open.

Every case is REAL. The binder's two are cut from the saved 12-29 reads (`benchmarks/arc-with-its-neighbours-2726/build_fixture.py ... 2.734`): Brahms p25 Clarinet 490-491, Litolff p3
Clarinet 94-95. EXPORT's two are the inputs `_record_tie_spans` was given there: Litolff p2 Flutes 48-50 (F6, read G6, F6) and p3 Horn 102-103 (G3, read A3).
"""
import collections
import copy
import gzip
import json
import pathlib

import pytest

from tools.omr.staged import arc_named_after as N
from tools.omr.staged import export as SX
from tools.omr.staged.record import Q
from tools.omr.tests.arc_cut import bind, load_cut

FIX = pathlib.Path(__file__).parent / "fixtures"
CASES = json.load(gzip.open(FIX / "arc_named_after_2_734.json.gz", "rt"))
EXPORTED = json.load(gzip.open(FIX / "arc_named_after_2_734_export.json.gz", "rt"))


def _runs(name, on=True, change=None):
    c = CASES[name]
    rows = copy.deepcopy(c["rows"])
    for r in rows:
        if change is not None and r[0] == "v":
            change(r)
    return {e["ordinal"]: e for e in bind(load_cut(rows), c["page"], {N.ENV: "1" if on else "0"}) if e["ordinal"] in c["runs"]}


def test_unset_is_on_and_zero_gives_the_old_behaviour(monkeypatch):
    monkeypatch.delenv(N.ENV, raising=False)
    assert N.enabled()
    for v in ("0", "false", "no", "off"):
        monkeypatch.setenv(N.ENV, v)
        assert not N.enabled(), v
    monkeypatch.setenv(N.ENV, "1")
    assert N.enabled()


# ───────────────────────────── the binder ─────────────────────────────

def test_a_natural_only_the_second_reader_read_makes_the_curve_a_slur_and_the_tie_under_it_stays():
    off, on = _runs("clarinet_490_p25", on=False), _runs("clarinet_490_p25")
    assert (off[104]["status"], off[104]["why"]) == ("abstained", "same_pitch_accidental_unknown")
    assert (on[104]["status"], on[104]["kind"], on[104]["rule"]) == ("written", "slur", "page_binding_pitch_changed_by_accidental")
    assert off[5]["kind"] == on[5]["kind"] == "tie" and (off[5]["start"], off[5]["stop"]) == (on[5]["start"], on[5]["stop"])


def test_never_named_where_a_sign_is_seen_and_neither_reader_reads_it():
    def unread(r):
        if r[3] == Q.SIGN_BEFORE_NOTE and r[4] == "decided":
            r[4], r[5], r[7] = "narrowed", None, "two_sign_shapes_fit"
            r[9] = [{"value": {"sign": k}, "support": 1.0} for k in (None, "natural")]
    e = _runs("clarinet_490_p25", change=unread)[104]
    assert e["rule"] == N.RULE_SIGN_NOT_READ and e["ink_judged_guessed"]["candidates"] == ["slur", "tie"]          # blue, both readings; a slur changes no note


def test_a_box_whose_ink_reads_as_no_sign_is_no_sign():
    off, on = _runs("clarinet_94_p3", on=False), _runs("clarinet_94_p3")
    assert [off[k]["status"] for k in (101, 104)] == ["abstained", "abstained"]
    assert [(on[k]["status"], on[k]["kind"]) for k in (101, 104)] == [("written", "tie")] * 2


def test_never_a_tie_where_the_ink_under_the_box_does_read_as_a_sign():
    def reads(r):
        if r[3] == Q.SIGN_BY_ITS_INK:
            r[7] = "no_note_level_just_after"
    e = _runs("clarinet_94_p3", change=reads)[104]
    assert e["kind"] != "tie" and e["rule"] == N.RULE_SIGN_NOT_READ and e["ink_judged_guessed"]


# ───────────────────────────── EXPORT ─────────────────────────────

def _export(monkeypatch, name, on=True, add=(), clef=(), shown=True):
    """ROADMAP 2.744: the copy is made only where the run says both heads' ink read one place (`one_place_by_ink`). These cuts are from before that was filed: `shown`
    files it, to test the copy and its other nevers; `shown=False` is the cut as the binder leaves a head whose ink reads no place."""
    c = copy.deepcopy(EXPORTED[name])
    for v in c["verdicts"]:
        for r in (v.get("detail") or {}).get("runs") or ():
            if shown and r.get("kind") == "tie":
                r["one_place_by_ink"] = 0
    monkeypatch.setenv(N.ENV, "1" if on else "0")
    rec = SX.Record({"record": {"observations": c["observations"], "verdicts": c["verdicts"] + list(add), "abstentions": []}})
    monkeypatch.setattr(SX, "_clef_changes_by_bar", lambda *_a: {b: "bass" for b in clef})
    ties = {"pairs": {tuple(k): v for k, v in c["pairs"]}, "contradictions": [], "linked": [], "consumed": set(), "reasons": {}, "refused": collections.Counter()}
    measures = [{"detections": m["dets"]} for m in c["measures"]]
    dropped, counters = collections.Counter(), collections.Counter()
    spans = SX._record_tie_spans(measures, ties, {}, dropped, rec=rec, counters=counters)
    return {d["glyph"]: d for m in measures for d in m["detections"]}, {(s[2]["glyph"], s[3]["glyph"]) for s in spans}, dropped, ties


F48, F49, F50 = "glyph/2/0/0/0/16", "glyph/2/0/0/1/5", "glyph/2/0/0/2/1"
G102, G103 = "glyph/3/1/4/5/3", "glyph/3/1/4/6/1"


def test_the_second_note_takes_the_first_notes_pitch_and_the_chain_holds(monkeypatch):
    heads, spans, dropped, _ = _export(monkeypatch, "flutes_49_p2", on=False)
    assert [heads[k]["pitch"] for k in (F48, F49, F50)] == ["F6", "G6", "F6"] and not {(F48, F49), (F49, F50)} & spans and dropped["tie_pitch_contradiction"] == 2
    heads, spans, dropped, ties = _export(monkeypatch, "flutes_49_p2")
    assert [heads[k]["pitch"] for k in (F48, F49, F50)] == ["F6"] * 3 and {(F48, F49), (F49, F50)} <= spans and not dropped["tie_pitch_contradiction"]
    assert heads[F49]["pitch_before_tie_carry"] == "G6" and not ties["contradictions"]          # its own reading is kept


def test_a_chords_second_tie_is_not_lost_for_its_name(monkeypatch):
    assert (G102, G103) not in _export(monkeypatch, "horn_103_p3", on=False)[1]
    heads, spans, _, _ = _export(monkeypatch, "horn_103_p3")
    assert (G102, G103) in spans and heads[G103]["pitch"] == "G3"


@pytest.mark.parametrize("outcome", ["decided", "narrowed"])
def test_never_overwrites_a_note_before_which_a_sign_stands(monkeypatch, outcome):
    sign = {"id": "vrd:x1", "subject": G103, "quantity": Q.SIGN_BEFORE_NOTE, "outcome": outcome, "value": None, "reason": "x", "detail": {"boxes_on_this_head": [G103]}}
    heads, spans, _, _ = _export(monkeypatch, "horn_103_p3", add=[sign])
    assert heads[G103]["pitch"] == "A3" and (G102, G103) not in spans


def test_never_across_a_printed_clef(monkeypatch):
    heads, spans, _, _ = _export(monkeypatch, "horn_103_p3", clef=[6])
    assert heads[G103]["pitch"] == "A3" and (G102, G103) not in spans


def test_never_a_tie_the_page_arc_pass_did_not_name(monkeypatch):
    monkeypatch.setattr(N, "ties_of_the_page", lambda _rec: {})
    assert _export(monkeypatch, "horn_103_p3")[0][G103]["pitch"] == "A3"


def test_the_tie_at_flutes_49_is_written_once_bar_50_is_read_as_it_is_printed(monkeypatch):
    """ROADMAP 2.769. The "tie lost at Flutes 49" was a replay of a gather made before 2.752 turned on: bar 50's top head still said G6. 2.752 gives it F6 from the note printed
    like it (`test_same_print_2_752`, `litolff_p2_flutes_50`); the two notes then carry one name and the tie is written though neither head's ink reads a place (2.744).
    With G6, the next test: no tie, the curve red."""
    as_read = EXPORTED["flutes_49_p2"]
    fixed = copy.deepcopy(as_read)
    for m in fixed["measures"]:
        for d in m["dets"]:
            if d.get("glyph") == F49:
                d["pitch"] = "F6"
    monkeypatch.setitem(EXPORTED, "flutes_49_p2", fixed)
    heads, spans, dropped, ties = _export(monkeypatch, "flutes_49_p2", shown=False)
    assert {(F48, F49), (F49, F50)} <= spans and not ties.get("unsettled") and not dropped["tie_pitch_contradiction"]
    assert "pitch_before_tie_carry" not in heads[F49]          # no name was copied across the curve


@pytest.mark.parametrize("name,start,head,own", [("flutes_49_p2", F48, F49, "G6"), ("horn_103_p3", G102, G103, "A3")])
def test_where_the_run_does_not_say_one_place_by_ink_no_name_is_copied_and_the_curve_is_red(monkeypatch, name, start, head, own):
    """ROADMAP 2.744. On the real reads Flute 49 (ledger count not fitting) and Horn 103 (the same) read NO place from their own ink: these two gains of 2.734 are withdrawn,
    and Sean 2026-12-30: the curve is drawn red, never dropped."""
    heads, spans, dropped, ties = _export(monkeypatch, name, shown=False)
    assert heads[head]["pitch"] == own and (start, head) not in spans and not dropped["tie_pitch_contradiction"]
    curves = [c for c in ties["unsettled"] if c[4] == (start, head)]
    assert len(curves) == 1
    counters, taken = collections.Counter(), []
    SX._draw_unsettled_curves(curves, [{"detections": list(heads.values())}], {}, taken, counters)
    first, last = curves[0][2], curves[0][3]
    number = taken[0][0]
    assert (number, "start") in first["slur_states"] and number in first["unread_slur_numbers"] and number in last["unread_slur_stop_numbers"]
    assert SX.ARC_PLACE_NOT_READ_WORD in first["unread_arc_words"] and counters["unsettled_curve_drawn_red"] == 1
    assert not first.get("tied_to_next") and not last.get("tied_from_prev")
