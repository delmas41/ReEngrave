"""ROADMAP 2.594 -- nothing we had in hand is dropped without a trace. Real cases from the 2.592 ledger, the record rows cut from Litolff pp 2-3
re-adjudicated on main (`data_not_dropped_2594.json.gz`). Each rule's control FAILS with its switch off (today's main) and passes with it on."""
import gzip
import json
import pathlib

import pytest

from tools.omr.staged import export as E
from tools.omr.staged import not_dropped as N

DATA = json.load(gzip.open(pathlib.Path(__file__).with_name("data_not_dropped_2594.json.gz"), "rt"))


@pytest.fixture
def rec():
    return E.Record({"record": {"observations": DATA["observations"], "verdicts": DATA["verdicts"], "abstentions": []}})


def _carriers(*glyphs):
    return {g: {"glyph": g, "category": "notehead"} for g in glyphs}


# ── rule 1: a fermata on the written box of its mark ──────────────────────────────────────────────────────────────────────────────────────────

def test_switches_default_on(monkeypatch):
    for name in (N.FERMATA_ENV, N.FERMATA_BAR_REST_ENV, N.ARC_OPEN_ENV, N.ARC_BOTH_NOTES_ENV):
        monkeypatch.delenv(name, raising=False)
    assert N.fermata_on_its_mark_enabled() and N.arc_open_marked_enabled()
    assert N.fermata_on_the_bar_rest_enabled() and N.arc_both_notes_enabled()
    for off in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(N.FERMATA_ENV, off)
        assert not N.fermata_on_its_mark_enabled()


def test_horns_bar_24_fermata_decided_on_the_duplicate_box(rec):
    """Ledger: Litolff p2 Horns bar 24 fermata HIDDEN. The owner is box 4/7/6, which the record decided is a duplicate box of head 4/7/5 (one mark
    group); 4/7/5 is the box written. Today the pause has no carrier (the control fails); the rule puts it on 4/7/5."""
    carriers = _carriers("glyph/2/0/4/7/5")
    assert carriers.get("glyph/2/0/4/7/6") is None                       # main: dropped, `fermata_owning_glyph_not_written`
    assert N.written_same_mark(rec, "glyph/2/0/4/7/6", carriers) == "glyph/2/0/4/7/5"


def test_viola_bar_24_two_boxes_one_head(rec):
    """Ledger: Litolff p2 Viola bar 24 fermata HIDDEN: owner 9/7/6 (black-in-space box) over the head written as 9/7/1 (one mark group)."""
    assert N.written_same_mark(rec, "glyph/2/0/9/7/6", _carriers("glyph/2/0/9/7/1")) == "glyph/2/0/9/7/1"


def test_cello_bar_21_head_box_on_a_rest_s_ink(rec):
    """Ledger: Litolff p2 Cello & Bass bar 21 fermata HIDDEN: owner 10/4/5, a head box refused `claimed_by:rest`; the claim is filed on the cell,
    and the rest box 10/4/2 holds the same page strokes -- joined by ink, not by box."""
    carriers = {"glyph/2/0/10/4/2": {"glyph": "glyph/2/0/10/4/2", "category": "rest"}, "glyph/2/0/10/4/1": {"glyph": "glyph/2/0/10/4/1"}}
    assert N.written_same_mark(rec, "glyph/2/0/10/4/5", carriers) == "glyph/2/0/10/4/2"


def test_never_a_box_the_record_did_not_join(rec):
    """The never: a written box the record did not join to the owner is not taken (here the cello's head 10/4/1, its own mark)."""
    assert N.written_same_mark(rec, "glyph/2/0/10/4/5", {"glyph/2/0/10/4/1": {}}) is None
    assert N.written_same_mark(rec, "glyph/2/0/4/7/6", {}) is None


def test_place_fermatas_end_to_end(rec, monkeypatch):
    """Through `export._place_fermatas` itself: off = dropped (today's main), on = set on the written box."""
    from types import SimpleNamespace
    det = {"glyph": "glyph/2/0/4/7/5", "category": "notehead"}
    runs = {"s": SimpleNamespace(cells={0: SimpleNamespace(detections=[det])})}
    monkeypatch.setenv(N.FERMATA_ENV, "0")          # default ON since 2026-12-17: the OFF arm is set explicitly
    dropped = E._place_fermatas(rec, runs)
    assert dropped.get("fermata_owning_glyph_not_written") and not det.get("fermata")
    monkeypatch.setenv(N.FERMATA_ENV, "1")
    E._place_fermatas(rec, runs)
    assert det.get("fermata") is True


# ── rule 2: an arc whose binding was left open is marked on its note ─────────────────────────────────────────────────────────────────────────

def _run(witness):
    return next(r for r in DATA["runs"] if witness in (r.get("witnesses") or ()))


def test_violin_i_bar_75_slur_left_open_is_marked():
    """Ledger: Litolff p3 Violin I bar 75 slur HIDDEN ('page arc traced, binding abstained (end_unbound)'). The run is refused with its left end
    bound; the note there carries the red words when it carries no arc leaving it."""
    r = _run("glyph/3/1/4/10/1")
    assert N.open_runs([r]) == [r]
    note, role = N.open_run_note(r)
    assert role == "start" and note.startswith("glyph/3/1/4/")
    ev = {"noteheads": [{"glyph": note, "open_arc_words": [(E.ARC_KIND_UNREAD_WORD, role)]}]}
    assert N.open_arc_words(ev) == [E.ARC_KIND_UNREAD_WORD]


def test_never_on_a_note_whose_arc_is_written():
    r = _run("glyph/3/1/4/10/1")
    note, role = N.open_run_note(r)
    head = {"glyph": note, "open_arc_words": [(E.ARC_KIND_UNREAD_WORD, role)]}
    assert N.open_arc_words({"noteheads": [head], "slur_states": [(1, "start")]}) == []
    assert N.open_arc_words({"noteheads": [dict(head, tied_to_next=True)]}) == []
    # an arc ARRIVING at the note is another arc: the one leaving it is still unread
    assert N.open_arc_words({"noteheads": [head], "slur_states": [(1, "stop")]}) == [E.ARC_KIND_UNREAD_WORD]


def test_kind_unread_runs_are_not_this_rule_s():
    """Bassoons p3 bar 67: `step_between`, both ends bound, kind unread -- 2.343 r2 marks it already; rule 2 leaves it alone."""
    r = _run("glyph/3/1/2/2/1")
    assert r.get("kind_unread") and N.open_runs([r]) == []


def test_unwitnessed_run_is_never_marked():
    r = dict(_run("glyph/3/1/4/10/1"), witnesses=[])
    assert N.open_runs([r]) == []


# ── rule 1b: a fermata on the bar's decided whole rest ───────────────────────────────────────────────────────────────────────────────────────

def test_trumpets_bar_24_fermata_over_the_bar_rest(rec, monkeypatch):
    """Ledger: Litolff p2 Trumpets bar 24 fermata HIDDEN. No head or rest box in the bar (`no_carrier`); ADJUDICATE decided the empty bar holds a
    whole rest (`empty_bar_whole_rest`), and that rest is the one thing written. Off: dropped (today's main); on: the pause is on the rest."""
    from types import SimpleNamespace
    bar_rest = {"glyph": "cell/2/0/5/7", "category": "rest"}
    runs = {"s": SimpleNamespace(cells={7: SimpleNamespace(detections=[bar_rest])})}
    for name in (N.FERMATA_ENV, N.FERMATA_BAR_REST_ENV):
        monkeypatch.setenv(name, "0")               # default ON since 2026-12-17: the OFF arm is set explicitly
    dropped = E._place_fermatas(rec, runs)
    assert dropped.get("fermata_no_carrier") and not bar_rest.get("fermata")
    monkeypatch.setenv(N.FERMATA_BAR_REST_ENV, "1")
    E._place_fermatas(rec, runs)
    assert bar_rest.get("fermata") is True


def test_never_a_bar_with_anything_else_written(rec):
    carriers = {"cell/2/0/5/7": {"glyph": "cell/2/0/5/7", "category": "rest"}, "glyph/2/0/5/7/9": {"glyph": "glyph/2/0/5/7/9", "category": "notehead"}}
    assert N.decided_bar_rest(rec, "glyph/2/0/5/7/0", carriers) is None
    assert N.decided_bar_rest(rec, "glyph/2/0/6/7/0", {"cell/2/0/6/7": {"glyph": "cell/2/0/6/7", "category": "rest"}}) is None   # no empty_bar_whole_rest decision for that bar in the record given


def test_another_chord_member_s_tie_does_not_hide_the_mark():
    """Litolff p2 Horns bar 44-45: the chord's E5 is tied, its C5's tie is the open run -- a tie joins two heads, so only the marked head's own tie
    on that side counts; a slur hangs on the event and does."""
    r = _run("glyph/2/1/4/10/6")
    note, role = N.open_run_note(r)
    head = {"glyph": note, "open_arc_words": [(E.ARC_KIND_UNREAD_WORD, role)]}
    other = {"glyph": "glyph/x", "tied_from_prev": True, "tied_to_next": True}
    assert N.open_arc_words({"noteheads": [head, other]}) == [E.ARC_KIND_UNREAD_WORD]
    assert N.open_arc_words({"noteheads": [dict(head, tied_from_prev=True, tied_to_next=True), other]}) == []


def test_brahms_timpani_bar_9_an_end_that_continues_in_another_curve_names_no_note():
    """Round 2 (Brahms p1 run obs:098181, a piece at the system's right edge in bar 12): its left end continues in another curve and its only
    candidate is the Timpani's bar-9 note, three bars from the ink. That end names no note; the edge names none; the run is not marked."""
    run = {"ordinal": 182, "row": "obs:098181", "status": "abstained", "witnesses": ["glyph/1/0/8/4/1"], "home": "staff/1/0/8",
           "left": {"unbound": "continues_in_another_curve", "candidates": ["glyph/1/0/8/1/1"], "margin_spaces": None},
           "right": {"edge": True}, "why": "system_edge",
           "unbound": {"left": {"unbound": "continues_in_another_curve", "candidates": ["glyph/1/0/8/1/1"], "margin_spaces": None}}}
    assert N.open_runs([run]) == [run]
    assert N.open_run_note(run) is None
    # the other side still names its note where the binder bound one
    bound = dict(run, right={"head": "glyph/1/0/8/4/3"})
    assert N.open_run_note(bound) == ("glyph/1/0/8/4/3", "stop")


def test_litolff_flutes_bar_46_the_half_s_note_in_the_arcs_own_bar_is_still_marked():
    """Round 2 control (Litolff p2 run obs:064923, the Flutes' C6 tie in bar 46, lost and hidden OFF): the left end continues in another curve,
    its closest note stands in the bar of the arc's own box -- that note is still marked (measured: hiding it lost one hidden->marked tie)."""
    run = {"row": "obs:064923", "status": "abstained", "why": "end_unbound", "witnesses": ["glyph/2/1/0/12/2"],
           "left": {"unbound": "continues_in_another_curve", "candidates": ["glyph/2/1/0/12/10"]},
           "right": {"unbound": "end_far_beyond_head", "candidates": ["glyph/2/1/0/13/1"]}}
    assert N.open_run_note(run) == ("glyph/2/1/0/12/10", "start")


# ── round 3: an open run is marked at every note it names (`OMR_NOT_DROPPED_ARC_BOTH_NOTES`) ──────────────────────────────────────────────────

def _flutes_46(right_bound: bool):
    """Litolff p2 run obs:064923 as the record holds it: OFF both ends open; with `OMR_ARC_END_AT_ITS_STEM` its right end binds glyph/2/1/0/13/3
    at its stem (reach 0.92 sp) and the left end still continues in another curve."""
    left = {"unbound": "continues_in_another_curve", "candidates": ["glyph/2/1/0/12/10"], "margin_spaces": None}
    right = ({"head": "glyph/2/1/0/13/3", "at_its_stem": True, "by_ink": True, "reach_spaces": 0.924} if right_bound
             else {"unbound": "end_far_beyond_head", "candidates": ["glyph/2/1/0/13/3"], "margin_spaces": -0.1})
    unb = {"left": left} if right_bound else {"left": left, "right": right}
    return {"row": "obs:064923", "status": "abstained", "why": "end_unbound", "witnesses": ["glyph/2/1/0/12/2"],
            "left": left, "right": right, "unbound": unb}


def test_both_notes_switch_defaults_on(monkeypatch):
    monkeypatch.delenv(N.ARC_BOTH_NOTES_ENV, raising=False)
    assert N.arc_both_notes_enabled()
    monkeypatch.setenv(N.ARC_BOTH_NOTES_ENV, "0")
    assert not N.arc_both_notes_enabled()


def test_flutes_46_with_one_end_bound_the_open_ends_note_keeps_its_mark():
    """Measured (round 3): with the right end bound at its stem the one-note rule moves the mark to bar 47's note and the tie's start, the C6 in
    bar 46, goes from marked to hidden (the control fails: `open_run_note`); every note the run names keeps the mark (`open_run_notes`)."""
    bound = _flutes_46(True)
    assert N.open_run_note(bound) == ("glyph/2/1/0/13/3", "stop")                       # the bar-46 start is no longer marked
    assert N.open_run_notes(bound) == [("glyph/2/1/0/12/10", "start"), ("glyph/2/1/0/13/3", "stop")]
    assert N.open_run_notes(_flutes_46(False)) == [("glyph/2/1/0/12/10", "start"), ("glyph/2/1/0/13/3", "stop")]


def test_both_notes_keeps_the_round_2_rule_for_half_of_another_curve():
    """Brahms p1 run obs:098181 (round 2): the end continuing in another curve names the Timpani's bar-9 note, three bars away -- still no note."""
    run = {"row": "obs:098181", "status": "abstained", "witnesses": ["glyph/1/0/8/4/1"], "why": "system_edge",
           "left": {"unbound": "continues_in_another_curve", "candidates": ["glyph/1/0/8/1/1"], "margin_spaces": None}, "right": {"edge": True}}
    assert N.open_run_notes(run) == []
