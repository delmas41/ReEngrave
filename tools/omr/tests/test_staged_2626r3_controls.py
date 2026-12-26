"""ROADMAP 2.626 round 3 controls (STAGED; all built OFF). Every control is a REAL mark of Sean's full-size Litolff truth pages: the record
rows the pipeline filed for it (copied from the lane's re-adjudications of the saved page records, nothing drawn), or its page pixels
(round 2's fixture, `fixtures/head_own_ink_on_a_dynamic_2626r2.*`), and each is also run where it must FAIL (the switch off, or a real mark
the rule must leave alone).

  (a) `OMR_HALF_NOTE_PLACE_UNDECIDED_IS_BLUE` -- EVALUATE `consequences.restate_pitch` / `_half_note_undecided_verdict`: p9 Clarinet 296, his
      G#4: its place read along the stem (G4, ink) held back by an unbound sharp, its box's place A4 went out PLAIN; now G4 written blue with
      A4 beside it. Control: p9 Bassoon 274, his D4, the same abstention naming the box's own place: exactly as today (plain).
  (b) `OMR_ARC_END_ON_A_TALL_BOX_TAKES_ITS_HEAD` -- ADJUDICATE `ownership._page_binding` / `arc_claim.head_for_a_tall_box_end`: p3 Bassoon 94,
      his D4 tie: the tie bound to a 2.8-space box of the head; its one head-sized box takes the end. Controls: the head-sized box itself,
      p5 Flute(s) 168's twin boxes (both head-sized), p2's tall box whose head has one head-sized box.
  (c) `OMR_HOLLOW_HEAD_ON_A_DYNAMIC_KEEPS_ITS_RING` round 3 -- ADJUDICATE `notehead_precision._ink_owner_refusal` / `_dynamic_ink_ring_kept`:
      p3 Viola 94, his D4: the f's ink held its whole ring; its own ring closed round paper keeps it. Controls: a black box on an ff stroke
      and a Brahms half-head box on an f's tail (no note on his pages) stay refused.
  (d) round 2's lines in `ink_owner.ask`: p3 Trumpet 98, his G3: a dynamic claim that measured the head by its letters' ink is never asked of it
      by its rectangle. Control: the same claim as filed with the switch off is asked, and refuses.
"""
from __future__ import annotations

import json
import pathlib
from types import SimpleNamespace

import numpy as np
import pytest

from tools.omr.staged import arc_claim as AC
from tools.omr.staged import consequences as C
from tools.omr.staged import export as E
from tools.omr.staged import gather as G
from tools.omr.staged import half_note_heads_along_stem as H
from tools.omr.staged import ink_owner as IO
from tools.omr.staged.adjudicators import notehead_precision as NP
from tools.omr.staged.adjudicators import ownership as OW
from tools.omr.staged.adjudicators import position as P
from tools.omr.staged.record import Log, Outcome, Q, Subject, Verdict


# ── (a) ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────
_CL296 = "glyph/9/1/2/8/9"       # f0259 record, page 9 replayed with round 2's switch on: its rows as filed
_BN274 = "glyph/9/0/3/0/6"


def _head_log(sub, staff, clef, box_pos, ink_pos, hn_reason, hn_detail, refused=False):
    log = Log()
    g = Subject.from_key(sub)
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION, box_pos, reader="geometry", frame="cell:0", residual=abs(box_pos - round(box_pos)), rounded=int(round(box_pos)))
    log.observe(g, Q.NOTEHEAD_STAFF_POSITION_INK, float(ink_pos), reader="geometry", frame="cell:0", residual=0.0, rounded=int(ink_pos),
                head_place_from_ink=int(ink_pos), detector_position_float=box_pos)
    log.record(Verdict(id=log._next_id("vrd"), subject=g, quantity=Q.HALF_NOTE_HEAD_PLACE, outcome=Outcome.ABSTAINED, value=None,
                       decider="adjudicate_half_note_head_place", reason=hn_reason, considered=(), basis=(), detail=hn_detail))
    if refused:
        log.record(Verdict(id=log._next_id("vrd"), subject=g, quantity=Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, outcome=Outcome.DECIDED, value=True,
                           decider="test", reason="head_cut_piece", considered=(), basis=()))
    cv = log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(staff), quantity=Q.CLEF, outcome=Outcome.DECIDED, value=clef,
                            decider="test", reason="scored", considered=(), basis=()))
    return log, cv


def _cl296(refused=False):
    return _head_log(_CL296, "staff/9/1/2", "treble", 5.32, 5, P.HALF_NOTE_ACCIDENTAL_UNBOUND,
                     {"accidentals": ["glyph/9/1/2/8/15"], "place_read": 6}, refused=refused)


def _pitch(log, staff, clef, sub):
    out = C.restate_pitch(log, Subject.from_key(staff), clef)
    return next(v for v in out if v.subject.to_key() == sub and v.quantity == Q.PITCH)


def test_a_clarinet_296_is_written_blue_at_the_place_its_ink_reads(monkeypatch):
    monkeypatch.setenv(H.UNDECIDED_BLUE_ENV, "1")
    log, cv = _cl296()
    v = _pitch(log, "staff/9/1/2", cv, _CL296)
    assert v.value == "G4" and [c.value for c in v.candidates] == ["G4", "A4"]
    assert v.reason == H.UNDECIDED_PITCH_REASON and v.detail["box_position"] == 5 and v.detail["ink_position"] == 6
    rec = E.Record({"record": {"observations": [], "verdicts": [v.to_json() if hasattr(v, "to_json") else _vj(v)], "abstentions": []}})
    g = E.stacked_upper_guess_of(rec, _CL296)
    assert g is not None and g["rule"] == H.UNDECIDED_REASON and g["chosen"]["value"] == "G4"     # painted blue by EXPORT


def _vj(v):
    return {"id": v.id, "subject": v.subject.to_key(), "quantity": v.quantity, "outcome": v.outcome.value, "value": v.value, "reason": v.reason,
            "decider": v.decider, "candidates": [{"value": c.value, "support": c.support} for c in v.candidates or ()], "detail": dict(v.detail or {}),
            "basis": list(v.basis or ())}


def test_a_the_control_fails_with_the_switch_unset(monkeypatch):
    """today: the box's A4, PLAIN (the hidden row of round 2)"""
    monkeypatch.setenv(H.UNDECIDED_BLUE_ENV, "0")      # the old reader (LANDED ON 2026-12-24: unset is ON)
    log, cv = _cl296()
    v = _pitch(log, "staff/9/1/2", cv, _CL296)
    assert v.value == "A4" and v.reason == "position_and_clef" and not v.candidates


def test_a_bassoon_274_where_the_two_places_agree_stays_as_today(monkeypatch):
    monkeypatch.setenv(H.UNDECIDED_BLUE_ENV, "1")
    log, cv = _head_log(_BN274, "staff/9/0/3", "tenor", 0.66, 1, P.HALF_NOTE_ACCIDENTAL_UNBOUND,
                        {"accidentals": ["glyph/9/0/3/0/1", "glyph/9/0/3/0/3", "glyph/9/0/3/0/4"], "place_read": 1})
    v = _pitch(log, "staff/9/0/3", cv, _BN274)
    assert v.value == "D4" and v.reason == "position_and_clef" and not v.candidates


def test_a_never_a_box_refused_as_a_head(monkeypatch):
    monkeypatch.setenv(H.UNDECIDED_BLUE_ENV, "1")
    log, cv = _cl296(refused=True)
    v = _pitch(log, "staff/9/1/2", cv, _CL296)
    assert v.reason == "position_and_clef" and not v.candidates


@pytest.mark.parametrize("reason,detail", [
    (P.HALF_NOTE_FAR_HEAD, {"far": ["glyph/9/1/2/8/9"]}),                       # placed by its ledger lines only
    ("half_note_head_place_contested", {"step": 6, "also": [5]}),                # two places fit: no single place named
    (P.HALF_NOTE_ACCIDENTAL_UNBOUND, {"accidentals": ["glyph/9/1/2/8/15"]}),     # the place itself not read
    (P.HALF_NOTE_ACCIDENTAL_UNBOUND, {"accidentals": [], "place_read": 11}),     # beyond the staff's next space
])
def test_a_never_where_no_single_place_inside_the_staff_was_read(reason, detail):
    assert H.undecided_place("abstained", reason, detail) is None
    assert H.undecided_place("decided", P.HALF_NOTE_ACCIDENTAL_UNBOUND, {"place_read": 6}) is None
    assert H.undecided_place(Outcome.ABSTAINED, P.HALF_NOTE_ACCIDENTAL_UNBOUND, {"place_read": 6}) == 6


@pytest.mark.parametrize("env", [H.UNDECIDED_BLUE_ENV, AC.ENV_TALL_BOX_END])
@pytest.mark.parametrize("val,want", [("1", True), ("on", True), ("", True), ("banana", True), ("0", False), ("false", False),
                                      ("FALSE", False), ("no", False), ("off", False)])
def test_the_switch_is_a_deny_list(env, val, want, monkeypatch):
    """LANDED ON 2026-12-24 (ROADMAP 2.626): unset is ON; 0/false/no/off is the old reader."""
    fn = H.undecided_blue_enabled if env == H.UNDECIDED_BLUE_ENV else AC.tall_box_end_enabled
    monkeypatch.setenv(env, val)
    assert fn() is want
    monkeypatch.delenv(env)
    assert fn() is True


# ── (b) the boxes as GATHER filed them (page px) and 2.290's page head members ─────────────────────────────────────────────────────────
_BN94 = {"glyph/3/0/3/11/5": [3937.1, 1235.9, 3990.8, 1288.4], "glyph/3/0/3/11/6": [3933.5, 1203.6, 3991.1, 1289.3],
         "glyph/3/0/3/12/1": [4102.0, 1240.2, 4143.5, 1280.8], "glyph/3/0/3/12/2": [4206.3, 1333.2, 4250.9, 1373.2],
         "glyph/3/0/3/12/3": [4104.2, 1364.0, 4146.3, 1406.1], "glyph/3/0/3/12/4": [4206.6, 1366.5, 4249.7, 1406.4],
         "glyph/3/0/3/11/10": [3943.8, 1368.6, 3987.8, 1399.1]}
_BN94_MEMBERS = ["glyph/3/0/2/11/7", "glyph/3/0/3/11/5", "glyph/3/0/3/11/6"]
_BN94_MEAN_H = 41.63          # the staff's 39 head boxes (the binder's own mean)
_P5 = {"glyph/5/1/0/11/1": [4627.0, 3377.0, 4669.8, 3406.2], "glyph/5/1/0/11/8": [4627.0, 3376.7, 4669.5, 3404.6]}
_P2 = {"glyph/2/1/2/12/5": [3690.1, 4781.5, 3738.7, 4818.4], "glyph/2/1/2/12/7": [3689.8, 4779.4, 3738.7, 4839.0]}
SP = 30.75


def _by_key(boxes):
    return {k: {"key": k, "w": b[2] - b[0], "h": b[3] - b[1]} for k, b in boxes.items()}


def _to(end, boxes, members, mean_h):
    from tools.omr.staged import head_ink as HI
    return AC.head_for_a_tall_box_end(end, _by_key(boxes), members, lambda k: True, OW.TALL_BOX_HEAD_HEIGHTS * mean_h, HI.MIN_SPACES * SP)


def test_b_bassoon_94_the_tie_end_on_the_tall_box_is_the_heads():
    assert _to("glyph/3/0/3/11/6", _BN94, _BN94_MEMBERS, _BN94_MEAN_H) == "glyph/3/0/3/11/5"


def test_b_never_a_head_sized_box_or_a_head_with_two_head_sized_boxes():
    assert _to("glyph/3/0/3/11/5", _BN94, _BN94_MEMBERS, _BN94_MEAN_H) is None                 # the head-sized box: as today
    assert _to("glyph/5/1/0/11/8", _P5, list(_P5), 34.07) is None                                # p5: both twins head-sized
    two = dict(_BN94, **{"glyph/3/0/3/11/99": _BN94["glyph/3/0/3/11/5"]})                        # a second head-sized box (Bassoon 94's own, twice)
    assert _to("glyph/3/0/3/11/6", two, _BN94_MEMBERS + ["glyph/3/0/3/11/99"], _BN94_MEAN_H) is None
    assert _to("glyph/3/0/3/11/6", _BN94, ["glyph/3/0/2/11/7", "glyph/3/0/3/11/6"], _BN94_MEAN_H) is None   # only another staff's box
    assert AC.head_for_a_tall_box_end("glyph/3/0/3/11/6", _by_key(_BN94), _BN94_MEMBERS, lambda k: k != "glyph/3/0/3/11/5",
                                      OW.TALL_BOX_HEAD_HEIGHTS * _BN94_MEAN_H, 0.6 * SP) is None             # the head-sized box not usable


def test_b_p2_tall_box_with_one_head_sized_box():
    assert _to("glyph/2/1/2/12/7", _P2, list(_P2), 36.8) == "glyph/2/1/2/12/5"


def test_b_the_binding_moves_the_end_and_keeps_the_box_it_was_bound_to(monkeypatch):
    rows = {k: SimpleNamespace(subject=Subject.from_key(k)) for k in _BN94}
    ev = SimpleNamespace(rows=lambda q, subject=None, **kw: [SimpleNamespace(detail={"identity": "page_head", "members": _BN94_MEMBERS})]
                         if q == Q.MARK_GROUP and subject.to_key() in ("glyph/3/0/3/11/5", "glyph/3/0/3/11/6") else [])
    heads = [dict(v, h=v["h"]) for v in _by_key(_BN94).values()]
    b = {"left": {"head": "glyph/3/0/3/11/6", "distance_spaces": 0.0}, "right": {"head": "glyph/3/0/3/12/1"}}
    OW._tall_box_ends_to_their_heads(ev, b, heads, rows, SP, lambda k: True)
    assert b["left"]["head"] == "glyph/3/0/3/11/5" and b["left"]["from_tall_box"] == "glyph/3/0/3/11/6"
    assert b["right"] == {"head": "glyph/3/0/3/12/1"}


# ── (c) p3 Viola 94's pixels (round 2's fixture) and the two letter pieces ─────────────────────────────────────────────────────────────
FIX = pathlib.Path(__file__).parent / "fixtures"
META = {m["key"]: m for m in json.loads((FIX / "head_own_ink_on_a_dynamic_2626r2.json").read_text())}
_Z = np.load(FIX / "head_own_ink_on_a_dynamic_2626r2.npz")
#: the f's box GATHER measured Viola 94 against (`Q.NOTEHEAD_LETTER_INK` letter glyph/3/0/8/11/8), in the crop's frame
_VIOLA_F_BOX = [45.18, 46.76, 155.88, 221.42]
#: what `ink_owner.ask` answered for Viola 94 on the record (its refusal's detail)
_VIOLA_ASK = {"refuse": True, "owner": "dynamic", "share": 1.0, "held_px": 249, "own_px": 249, "margin": 0.5, "claims": [], "glyph_strokes": []}


def _arr(name):
    shp = tuple(_Z[name + "__shape"])
    return np.unpackbits(_Z[name])[: shp[0] * shp[1]].reshape(shp).astype(bool)


def _ring_decision(key, letter_box, monkeypatch, on):
    from tools.omr.staged import record as R
    from tools.omr.staged.record import READERS
    m = META[key]
    ink = _arr(key + "__ink")
    hb, cls = m["heads"][0]["box"], m["heads"][0]["cls"]
    if letter_box is None:
        ys, xs = np.nonzero(_arr(key + "__letters"))
        letter_box = [float(xs.min()), float(ys.min()), float(xs.max() + 1), float(ys.max() + 1)]
    li = G.head_letter_ink((ink * 255).astype(np.uint8), hb, letter_box, m["sp"])
    iw = G.head_interior_white(np.where(ink, 0, 255).astype(np.uint8), (hb[0], hb[1], hb[2] - hb[0], hb[3] - hb[1]))
    if on:
        monkeypatch.setenv(NP.HOLLOW_HEAD_ON_A_DYNAMIC_ENV, "1")
    else:
        monkeypatch.setenv(NP.HOLLOW_HEAD_ON_A_DYNAMIC_ENV, "0")      # the old reader (LANDED ON 2026-12-24)
    monkeypatch.setattr(IO, "ask", lambda *a, **k: dict(_VIOLA_ASK))
    log = Log()
    g = R.glyph(m["page"], 0, 0, 0, 0)
    log.observe(g, Q.GLYPH_BOX, (cls, 200.0, 200.0, 140.0, 100.0), reader=READERS.DETECTOR, frame="cell:0", score=0.4, category="notehead",
                bbox_page_px=[float(v) for v in hb])
    log.observe(g, Q.NOTEHEAD_LETTER_INK, li["disc_spaces"], reader=READERS.CV_NOTEHEAD_LETTER_INK, frame="page", letter_ink_share=li["letter_ink_share"],
                head_in_letter=1.0, letter="glyph/0/0/0/0/9", letter_class="dynamicF", letter_w_spaces=3.6, letter_h_spaces=5.68,
                head_box_page=[float(v) for v in hb], sp=m["sp"])
    log.observe(g, Q.NOTEHEAD_INK, 0.6, reader=READERS.CV_NOTEHEAD_INK, frame="cell:0", interior_white=iw)
    kind = "black" if "Black" in cls else "half"
    w, h = m["page_size"][kind]
    log.observe(R.page(m["page"]), Q.PAGE_SIZE, kind, reader=READERS.PAGE_SIZES, frame="page", kind=kind, n=9, width_sp={"median": w}, height_sp={"median": h})
    log.freeze()
    from tools.omr.staged.adjudicate import Evidence, REGISTRY
    ev = Evidence(log, g, REGISTRY[Q.NOTEHEAD_IS_NOT_A_NOTEHEAD])
    box_row = log.rows(Q.GLYPH_BOX, g)[-1]
    return NP._ink_owner_refusal(ev, box_row), li, iw


def test_c_viola_94_keeps_its_ring_against_the_fs_ink(monkeypatch):
    r_on, li, iw = _ring_decision("fs_p3_3_0_8_11_6", _VIOLA_F_BOX, monkeypatch, on=True)
    assert abs(li["letter_ink_share"] - 0.156) < 0.02 and abs(iw["hole_share"] - 0.1698) < 0.01      # the rows the pipeline filed
    assert r_on is None


def test_c_the_control_fails_with_the_switch_unset(monkeypatch):
    r_off, _li, _iw = _ring_decision("fs_p3_3_0_8_11_6", _VIOLA_F_BOX, monkeypatch, on=False)
    assert r_off is not None and r_off.value is True and r_off.reason == "claimed_by:page_claim"


@pytest.mark.parametrize("key", ["fs_p3_3_1_7_4_12", "br_p4_4_0_3_10_6"])
def test_c_a_letter_piece_boxed_as_a_head_stays_refused(key, monkeypatch):
    """a black box on an ff's stroke (no ring to keep) and a Brahms half-head box on an f's tail (no closed hole): refused with the switch on"""
    r_on, _li, iw = _ring_decision(key, None, monkeypatch, on=True)
    assert r_on is not None and r_on.value is True and r_on.reason == "claimed_by:page_claim"
    if "half" in META[key]["heads"][0]["cls"].lower():
        assert iw["hole_share"] == 0.0


def test_c_another_owner_is_never_asked_for_a_ring(monkeypatch):
    monkeypatch.setenv(NP.HOLLOW_HEAD_ON_A_DYNAMIC_ENV, "1")
    assert NP._dynamic_ink_ring_kept(None, None, {"owner": "rest"}) is None


# ── (d) p3 Trumpet 98 (fs038 fresh gather replayed with round 2's switch on): the head's page ink and the f's claim as filed ─────────────
_TR98 = "glyph/3/1/5/0/5"
_TR98_INK = [[396, 216, 1, 905.0, 5393.0, 922.0, 5443.0], [426, 55, 1, 928.0, 5201.0, 938.0, 5432.0], [423, 43, 0, 924.0, 5391.0, 928.0, 5435.0],
             [376, 39, 0, 898.0, 5408.0, 904.0, 5437.0], [364, 18, 0, 892.0, 5389.0, 904.0, 5401.0]]
_TR98_CLAIM_DETAIL = {"cell": None, "scope": "system", "owner": "word", "owner_row": "obs:055610", "owner_glyph": None, "unit": "area", "standing": "READ",
                      "source": "dynamic_letters", "space_page_px": 30.75, "inside_staff": False, "category": "dynamic", "lone": True,
                      "heads_left_out_by_ink": {"glyph/3/1/5/0/5": 0.0, "glyph/3/1/6/0/2": 0.0}}


def _ask_trumpet(detail):
    claim = SimpleNamespace(id="obs:072107", value=[812.0, 5354.0, 930.0, 5444.0], detail=detail)
    box = SimpleNamespace(id="obs:022997", subject=Subject.from_key(_TR98), value=["noteheadBlackInSpace", 1028, 1019, 132, 141],
                          detail={"category": "notehead", "bbox_page_px": [895.11, 5394.3425, 935.7, 5437.7]})
    ev = SimpleNamespace(rows=lambda *a, **k: [], verdict=lambda *a, **k: None)
    return IO.ask(ev, box, "head", [claim], strokes_of=lambda s: [SimpleNamespace(id="obs:039636", detail={"page_ink": _TR98_INK})],
                  refused_as_head=lambda s: None, marks_of=lambda s: [])


def test_d_trumpet_98_the_letters_measured_it_by_ink_so_the_rectangle_is_not_asked():
    got = _ask_trumpet(dict(_TR98_CLAIM_DETAIL))
    assert not (got or {}).get("refuse")


def test_d_the_control_the_same_claim_as_filed_with_the_switch_off_is_asked_and_refuses():
    d = {k: v for k, v in _TR98_CLAIM_DETAIL.items() if k != "heads_left_out_by_ink"}
    got = _ask_trumpet(d)
    assert got and got["refuse"] is True and got["owner"] == "word"
    other = dict(d, heads_left_out_by_ink={"glyph/3/1/6/0/2": 0.0})          # it names only the neighbouring staff's head: this one is still asked
    assert _ask_trumpet(other)["refuse"] is True
