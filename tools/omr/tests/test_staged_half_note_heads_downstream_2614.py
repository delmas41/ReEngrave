"""ROADMAP 2.614 round 7 controls (STAGED; flag `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, landed ON 2026-12-22): what hangs on a half-note head
read along its stem -- its tie or slur, its doubt, an alteration a tie carries.

Every control is built from the RECORD ROWS of a real mark on Sean's full-size Litolff truth pages (copied from the lane's replay of the
saved gathered records -- the reader's own rows, the binder's own evidence, the written notes as EXPORT held them; nothing drawn), and
each is also run where it FAILS (the switch off, or the clause it guards taken out) so it can fail:

  (a1) an arc whose kind is unread is drawn dashed and marked, never dropped -- p8 Horn 251-252, his E4 tie: both ends read along their
       stems at one place, their boxes' centres 0.7 space apart;
  (a2) two neighbouring notes at one place across a system break whose written pitches differ -- p1 Bassoons 48 D3 -> p2 49, his D3 tie:
       the p2 head read at the D3 place, written Eb3 from its box: the kind is unread and marked, never a plain slur;
  (a3) a head whose pitch waits on an unbound accidental still says WHERE it stands, for its tie only -- p2 Clarinets 49, his G4 tied
       into bar 50: read at the G4 place (its box's centre a step higher);
  (b)  a place read along the stem keeps the box readers' doubt -- p5 Horn 145, his E4: written E4 and still blue;
  (c)  a tie carrying a guessed alteration carries the guess, along a chain -- p2 Bassoons 49-50-51: a printed natural the family reader
       called a sharp by 0.01 (his B2): the two carried notes are blue, never B#2 plain.
"""
from __future__ import annotations

import collections

import pytest

from tools.omr.staged import consequences as C
from tools.omr.staged import export as E
from tools.omr.staged import half_note_heads_along_stem as H
from tools.omr.staged.adjudicate import REGISTRY, adjudicate_one
from tools.omr.staged.adjudicators import ownership as OW
from tools.omr.staged.adjudicators import position as P
from tools.omr.staged.record import Log, Outcome, Q, Subject, Verdict


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")
    monkeypatch.setenv("OMR_ARC_SYSTEM_END_JOIN_BY_INK", "0")       # 2.703: these scenes carry box places, no note ink


@pytest.fixture
def off(monkeypatch):
    monkeypatch.setenv(H.ENV, "0")
    monkeypatch.setenv("OMR_ARC_SYSTEM_END_JOIN_BY_INK", "0")


# ── (a1) p8 Horn 251-252: the binder's own evidence for the run (litB record, `Q.PAGE_ARC_BINDING` kind_evidence) ──────────────────────
_HORN_251 = {"start": "glyph/8/0/4/4/3", "stop": "glyph/8/0/4/5/3", "start_step": 8, "stop_step": 8, "start_step_source": "half_note_head_ink",
             "stop_step_source": "half_note_head_ink", "dy_spaces": 0.699, "local_dy_spaces": 0.425, "local_positions": [7.95, 7.1],
             "between": 0, "crosses_barline": True, "relation": "conflict"}


def test_a1_an_arc_at_two_read_places_whose_boxes_disagree_is_drawn_never_dropped():
    assert OW.kind_unread_drawn("step_conflict", dict(_HORN_251))
    # where the places were the boxes' own (no reading along the stem) the old path keeps the detector's arc: not this rule's to draw
    boxes = dict(_HORN_251, start_step_source="geometry", stop_step_source="geometry")
    assert not OW.kind_unread_drawn("step_conflict", boxes)
    # never an end not bound to a note
    assert not OW.kind_unread_drawn("step_conflict", dict(_HORN_251, stop=None))


def test_a1_the_control_fails_without_the_clause(monkeypatch):
    """the round-6 clause taken out (the predicate as it stood before): the same run is not drawn -- the dashed arc of his tie is lost"""
    def before(why, b):
        return bool(b.get("start") and b.get("stop")) and (why == "step_between" or (why == "step_unread" and b.get("relation_source") == "head_place_guessed"))
    assert not before("step_conflict", dict(_HORN_251))
    assert OW.kind_unread_drawn("step_conflict", dict(_HORN_251))


# ── (a2) p1 Bassoons 48 D3 -> p2 49 (fs0123 record): the two written notes as `_join_one_pair` held them, the places read for the join ──
def _bassoons_48_49():
    first = {"glyph": "glyph/1/1/3/14/4", "category": "notehead", "pitch": "D3", "bbox_page": [4705.5075, 4646.21, 49.2, 34.44],
             "guess": {"stage": "ADJUDICATE", "rule": "head_place_near_steps: no reading of the head's ink fits; its near steps carried",
                       "quantity": "pitch", "candidates": [{"value": "D3"}, {"value": "E3"}, {"value": "F3"}], "chosen": {"value": "D3"}}}
    last = {"glyph": "glyph/2/0/3/0/15", "category": "notehead", "pitch": "Eb3", "bbox_page": [887.145, 1322.565, 46.055, 27.45],
            "guess": {"stage": "ADJUDICATE", "rule": "head_place_near_steps: no reading of the head's ink fits; its near steps carried",
                      "quantity": "pitch", "candidates": [{"value": "E3"}, {"value": "D3"}], "chosen": {"value": "E3"}}}
    a = {"curve": "page_arc/obs:068393", "side": "right", "head": first["glyph"], "x_end": 4935.4, "sp": 30.75, "home": "staff/1/1/3"}
    b = {"curve": "page_arc/obs:101704", "side": "left", "head": last["glyph"], "x_end": 822.6, "sp": 30.75, "home": "staff/2/0/3"}
    measures = [{"detections": [first]}, {"detections": [last]}]
    index = {first["glyph"]: (0, first), last["glyph"]: (1, last)}
    # the places: p1's head read at D3 along its stem, p2's head read at D3 too (its pitch held back by an unbound accidental)
    positions = {first["glyph"]: 4, last["glyph"]: 4}
    return a, b, first, last, measures, index, positions


def _join(a, b, measures, index, positions):
    counters = collections.Counter()
    out = E._join_one_pair(a, 0, b, 1, 0, index, {}, set(), positions, measures, {0: 0, 1: 1}, {0: 0, 1: 1}, counters)
    return out, counters


def test_a2_one_place_two_written_pitches_is_marked_never_a_plain_slur(on):
    a, b, first, last, measures, index, positions = _bassoons_48_49()
    (slur, tie), counters = _join(a, b, measures, index, positions)
    assert tie is None and slur is not None
    assert E.ARC_KIND_UNREAD_WORD in first.get("unread_arc_words", [])
    assert id(last) in first.get("unread_kind_arc_to", [])          # drawn dashed, unread red (`_pair_arcs`)
    assert counters["arc_across_systems_one_place_two_alterations_unread"] == 1


def test_a2_the_control_fails_with_the_switch_off(off):
    """switch off: the same two notes are joined by a PLAIN slur -- his tie written as a slur, unmarked"""
    a, b, first, last, measures, index, positions = _bassoons_48_49()
    (slur, tie), _ = _join(a, b, measures, index, positions)
    assert slur is not None and not first.get("unread_arc_words") and not first.get("unread_kind_arc_to")


def test_a2_the_round_6_wording_alone_would_not_mark_it(on):
    """round 6 marked only pitches differing by an alteration (same letter, same octave); D3 / Eb3 differ in letter -- that wording leaves
    a plain slur here, which is why round 7 marks any two written pitches at one place"""
    _a, _b, first, last, *_ = _bassoons_48_49()
    same_letter = str(first["pitch"])[:1] == str(last["pitch"])[:1] and str(first["pitch"])[-1:] == str(last["pitch"])[-1:]
    assert not same_letter


# ── (a3) p2 Clarinets 49 (litC record): the reader's own rows on the unit, the accidental nobody bound ──────────────────────────────────
_CL49 = ["glyph/2/0/2/0/10", "glyph/2/0/2/0/12", "glyph/2/0/2/0/15", "glyph/2/0/2/0/6"]
_CL49_HEADS = [dict(step=6, side="L", x=901.0, y=1104.9, margin=0.222, contested=[]),
               dict(step=8, side="L", x=904.0, y=1135.6, margin=0.344, contested=[])]
_CL49_HEAD_OF = {"glyph/2/0/2/0/10": 0, "glyph/2/0/2/0/12": 1, "glyph/2/0/2/0/15": 1, "glyph/2/0/2/0/6": 1}
_CL49_KEEPER = {"glyph/2/0/2/0/10": "glyph/2/0/2/0/10", "glyph/2/0/2/0/12": "glyph/2/0/2/0/15", "glyph/2/0/2/0/15": "glyph/2/0/2/0/15",
                "glyph/2/0/2/0/6": "glyph/2/0/2/0/15"}


def _cl49(acc_outcome):
    log = Log()
    for k in _CL49:
        j = _CL49_HEAD_OF[k]
        log.observe(Subject.from_key(k), Q.HALF_NOTE_HEADS_ALONG_STEM, _CL49_HEADS[j]["step"], reader="geometry", frame="page", unit=list(_CL49),
                    staff=2, heads=_CL49_HEADS, head=j, keeper=_CL49_KEEPER[k], why=None, merged=[], refused=[])
    log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key("glyph/2/0/2/0/3"), quantity=Q.ACCIDENTAL_OWNER, outcome=acc_outcome,
                       value="glyph/2/0/2/0/10" if acc_outcome == Outcome.DECIDED else None, decider="test", reason="is_a_key_signature_marker",
                       considered=(), basis=()))
    return adjudicate_one(log, REGISTRY[Q.HALF_NOTE_HEAD_PLACE], Subject.from_key("glyph/2/0/2/0/10"))


def test_a3_a_head_held_back_by_an_unbound_accidental_still_says_where_it_stands():
    v = _cl49(Outcome.ABSTAINED)
    assert v.outcome == Outcome.ABSTAINED and v.reason == P.HALF_NOTE_ACCIDENTAL_UNBOUND
    assert (v.detail or {}).get("place_read") == 6                   # his G4's place; the box's centre stands at 5
    assert P.half_note_place_for_arcs(v.outcome, v.value, v.reason, v.detail) == 6
    # the same unit with the accidental bound: the place is DECIDED, and it is the same place
    d = _cl49(Outcome.DECIDED)
    assert d.outcome == Outcome.DECIDED and d.value == 6


def test_a3_the_control_fails_without_the_place():
    """the round-6 abstention (no place said): the arc asks the box, whose centre stands a step off (step 5 against 6: 'step between',
    his tie left unread)"""
    v = _cl49(Outcome.ABSTAINED)
    assert P.half_note_place_for_arcs(v.outcome, v.value, v.reason, {k: x for k, x in (v.detail or {}).items() if k != "place_read"}) is None
    # never a pitch: a place said only for an arc is not a decided place
    assert v.value is None


def test_a3_never_where_the_place_is_contested():
    heads = [dict(_CL49_HEADS[0], contested=[5]), _CL49_HEADS[1]]
    log = Log()
    for k in _CL49:
        j = _CL49_HEAD_OF[k]
        log.observe(Subject.from_key(k), Q.HALF_NOTE_HEADS_ALONG_STEM, heads[j]["step"], reader="geometry", frame="page", unit=list(_CL49),
                    staff=2, heads=heads, head=j, keeper=_CL49_KEEPER[k], why=None, merged=[], refused=[])
    log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key("glyph/2/0/2/0/3"), quantity=Q.ACCIDENTAL_OWNER, outcome=Outcome.ABSTAINED,
                       value=None, decider="test", reason="is_a_key_signature_marker", considered=(), basis=()))
    v = adjudicate_one(log, REGISTRY[Q.HALF_NOTE_HEAD_PLACE], Subject.from_key("glyph/2/0/2/0/10"))
    assert v.reason == P.HALF_NOTE_ACCIDENTAL_UNBOUND and "place_read" not in (v.detail or {})


# ── (b) p5 Horn 145 (fs057 record): the head's own rows, its place read along the stem, the staff's clef ────────────────────────────────
_HORN_145 = "glyph/5/0/4/0/5"


def _horn_145_log():
    log = Log()
    g = Subject.from_key(_HORN_145)
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION, 8.0, reader="geometry", frame="cell:0", residual=0.0, rounded=8, from_head_hole=[8.0],
                detector_position_float=6.92, hole_ink_position=7.536)
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION_INK, 8.0, reader="geometry", frame="cell:0", residual=0.0, rounded=8, from_head_hole=[8.0],
                detector_position_float=6.92, hole_ink_position=7.536, head_place_refused="no reading of this head's ink fits",
                head_place_ink_margin=0.32, head_place_ink_steps=[7, 8, 6])
    log.observe(g, Q.HEAD_PLACE_SECOND_LOOK, [6, 7, 8], reader="geometry", frame="page", line_entry=None, page_heads=8, silent=None,
                line_thickness_px=7, staff_space_px=30.75)
    log.record(Verdict(id=log._next_id("vrd"), subject=g, quantity=Q.HALF_NOTE_HEAD_PLACE, outcome=Outcome.DECIDED, value=8,
                       decider="adjudicate_half_note_head_place", reason=P.HALF_NOTE_SEEN_AGAIN, considered=(), basis=()))
    clef = log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key("staff/5/0/4"), quantity=Q.CLEF, outcome=Outcome.DECIDED,
                              value="treble", decider="test", reason="scored", considered=(), basis=()))
    return log, clef


def _pitch_of(out):
    v = next(x for x in out if x.subject.to_key() == _HORN_145 and x.quantity == Q.PITCH)
    return v.value, [c.value for c in (v.candidates or ())]


def test_b_a_read_place_keeps_the_box_readers_doubt():
    log, clef = _horn_145_log()
    value, cands = _pitch_of(C.restate_pitch(log, Subject.from_key("staff/5/0/4"), clef))
    assert value == "E4"                      # his E4, the place read along the stem
    assert cands and cands[0] == "E4" and len(cands) >= 2        # GUESSED: written blue, the boxes' steps carried after it


def test_b_the_control_fails_without_the_keep(monkeypatch):
    """the round-6 keep taken out (the read place stands first and the doubt is dropped): the same head is written E4 PLAIN"""
    real = C._stacked_upper_verdict

    def dropped(log, row, pos_basis, kind, basis, first_step=None):
        return real(log, row, pos_basis, kind, basis, first_step=None)
    monkeypatch.setattr(C, "_stacked_upper_verdict", dropped)
    log, clef = _horn_145_log()
    value, cands = _pitch_of(C.restate_pitch(log, Subject.from_key("staff/5/0/4"), clef))
    assert value == "E4" and not cands


# ── (c) p2 Bassoons 49-50-51 (fs0123 record): the accidental's own verdicts, the three tied notes as EXPORT held them ───────────────────
_B49, _B50, _B51 = "glyph/2/0/3/0/14", "glyph/2/0/3/1/11", "glyph/2/0/3/2/0"
_FAMILY = {"type": "sharp", "why": "stems_level", "margin": 0.01,
           "features": {"n_stems": 2, "n_members": 4, "stagger_top_sp": 0.13, "stagger_bottom_sp": 0.19, "stem_gap_sp": 0.5,
                        "stem_len_sp": [2.25, 2.31], "n_bars": 0, "class_sign_stands": True},
           "detector_class": "accidentalNatural", "detector_type": "natural", "candidates": ["natural"], "agrees_with_detector": False}


def _bassoons_chain():
    vs = [
        {"id": "vrd:176519", "subject": "glyph/2/0/3/0/6", "quantity": Q.ACCIDENTAL_OWNER, "outcome": "decided", "value": _B49,
         "reason": "nearest_head", "detail": {"alteration": "#", "detector_class": "accidentalNatural", "family": _FAMILY}, "basis": []},
        {"id": "vrd:209247", "subject": _B49, "quantity": Q.ACCIDENTAL, "outcome": "decided", "value": "#", "reason": "printed_glyph",
         "basis": ["vrd:176519"]},
        {"id": "vrd:207566", "subject": _B50, "quantity": Q.ACCIDENTAL, "outcome": "decided", "value": "b", "reason": "from_key_signature", "basis": []},
        {"id": "vrd:207569", "subject": _B51, "quantity": Q.ACCIDENTAL, "outcome": "decided", "value": "b", "reason": "from_key_signature", "basis": []},
    ]
    rec = E.Record({"record": {"observations": [], "verdicts": vs, "abstentions": []}})
    fam_guess = {"stage": "ADJUDICATE", "rule": "accidental_family", "quantity": "accidental",
                 "candidates": [{"value": "sharp", "support": 0.01}, {"value": "natural", "support": 1.0}], "chosen": {"value": "sharp"}, "margin": 0.01}
    near = {"stage": "ADJUDICATE", "rule": "head_place_near_steps: no reading of the head's ink fits; its near steps carried", "quantity": "pitch",
            "candidates": [{"value": "B2"}, {"value": "C3"}, {"value": "A2"}], "chosen": {"value": "B2"}}
    d49 = {"glyph": _B49, "category": "notehead", "pitch": "B#2", "bbox_page": [885.925, 1373.5, 46.36, 24.705], "guess": dict(fam_guess)}
    d50 = {"glyph": _B50, "category": "notehead", "pitch": "Bb2", "bbox_page": [1180.12, 1367.705, 46.055, 29.89], "guess": dict(near)}
    d51 = {"glyph": _B51, "category": "notehead", "pitch": "Bb2", "bbox_page": [1512.595, 1356.725, 42.7, 40.565]}
    measures = [{"detections": [d49]}, {"detections": [d50]}, {"detections": [d51]}]
    ties = {"pairs": {(_B49, _B50): ["glyph/2/0/3/0/2"], (_B50, _B51): ["glyph/2/0/3/1/2"]}, "consumed": set(), "contradictions": [], "linked": []}
    return rec, measures, ties, d50, d51


def _carry():
    rec, measures, ties, d50, d51 = _bassoons_chain()
    counters = {}
    assert E.one_ink_guess_of(rec, _B49)["rule"] == "accidental_family"          # the sharp is a guess, margin 0.01
    E._record_tie_spans(measures, ties, {}, collections.Counter(), rec, counters)
    return d50, d51, counters


def _rules(d):
    g = d.get("guess") or {}
    return [g.get("rule")] + [x.get("rule") for x in g.get("also") or ()]


def test_c_a_tie_carries_the_guess_with_the_alteration_along_the_chain(on):
    d50, d51, counters = _carry()
    assert d50["pitch"] == "B#2" and "tie_carries_a_guessed_alteration" in _rules(d50)
    assert d51["pitch"] == "B#2" and d51["guess"]["rule"] == "tie_carries_a_guessed_alteration"       # the chain: carried from bar 50
    assert d51["guess"]["carried_from"] == _B50
    assert counters.get("tie_carried_a_guessed_alteration") == 2


def test_c_the_control_fails_with_the_switch_off(off, monkeypatch):
    """switch off (main today, 2.252's carry): the alteration is carried and the guess is not -- bar 51 is written B#2 PLAIN (his B2)"""
    monkeypatch.setenv("OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT", "0")   # ON by default since 2027-01-01; it carries the guess on its own
    d50, d51, _ = _carry()
    assert d51["pitch"] == "B#2" and not d51.get("guess")
    assert "tie_carries_a_guessed_alteration" not in _rules(d50)


# ── one rule in one place: the head boxed twice ─────────────────────────────────────────────────────────────────────────────────────────
def test_one_head_boxed_twice_reads_the_stem_only_with_its_switch(monkeypatch):
    """switch off ("0"): the map is 2.610's pictures alone, and the reading along the stem is never asked (the file byte-identical to main's)"""
    pic = {"glyph/1/1/2/14/3": "glyph/1/1/2/14/11"}

    def never(rec):
        raise AssertionError("the reading along the stem is not asked with its switch off")
    monkeypatch.setattr(E, "_one_head_boxed_twice_by_pictures", lambda rec: dict(pic))
    monkeypatch.setattr(E, "_half_note_heads_seen_again", never)
    monkeypatch.setenv(H.ENV, "0")
    assert E._one_head_boxed_twice(object()) == pic
    monkeypatch.setenv(H.ENV, "1")
    with pytest.raises(AssertionError):
        E._one_head_boxed_twice(object())


def test_one_head_boxed_twice_the_stem_reading_governs_the_boxes_it_decided(monkeypatch):
    """p1 (litA record) staff 2 cell 14: the pictures call box 3 box 11 seen again; the stem reading read box 3 as box 2's head seen again
    (step 8) and box 11 a head of its own (step 6). The stem reading says which box writes the head it decided; the pictures' answer stands
    for a box the stem reading did not decide, moved on to the box that writes its keeper."""
    monkeypatch.setenv(H.ENV, "1")
    pic = {"glyph/1/1/2/14/3": "glyph/1/1/2/14/11", "glyph/1/0/9/6/9": "glyph/1/0/9/6/4"}
    stem = {"glyph/1/1/2/14/3": "glyph/1/1/2/14/2", "glyph/1/0/9/6/4": "glyph/1/0/9/6/5"}
    decided = frozenset({"glyph/1/1/2/14/2", "glyph/1/1/2/14/3", "glyph/1/1/2/14/11", "glyph/1/0/9/6/4", "glyph/1/0/9/6/5"})
    monkeypatch.setattr(E, "_one_head_boxed_twice_by_pictures", lambda rec: dict(pic))
    monkeypatch.setattr(E, "_half_note_heads_seen_again", lambda rec: dict(stem))
    monkeypatch.setattr(E, "_half_note_heads_decided", lambda rec: decided)
    got = E._one_head_boxed_twice(object())
    assert got["glyph/1/1/2/14/3"] == "glyph/1/1/2/14/2"
    assert got["glyph/1/0/9/6/9"] == "glyph/1/0/9/6/5"           # not decided by the stem: the pictures' keeper, moved to its writer
    assert "glyph/1/0/9/6/5" not in got                          # a writer is never dropped

