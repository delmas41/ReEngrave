"""ROADMAP 2.608 (`OMR_ARC_OPEN_END_FROM_ITS_LINE`, built OFF, now default ON): a slur or tie end the binder leaves open is read from the arc's own line.

Controls from REAL marks (CLAUDE §2 rule 7): the pixels are cut from Litolff p4 at 600 dpi (Probe AK's page ink, `benchmarks/loss-ledger`), each a
mark in his truth page; every control is shown to fail without its guard."""
import json
import os
import pathlib

import numpy as np
import pytest

from tools.omr.staged import arc_open_end as A

FIX = pathlib.Path(__file__).parent / "fixtures"


def _tips():
    meta = json.loads((FIX / "arc_open_end_tips_2_608.json").read_text())
    z = np.load(FIX / "arc_open_end_tips_2_608.npz")
    for k, m in meta.items():
        h, w = m["shape"]
        raw = np.unpackbits(z["raw_" + k], axis=1)[:, :w].astype(bool)
        ink = np.unpackbits(z["ink_" + k], axis=1)[:, :w].astype(bool)
        yield k, m, raw, ink


def test_switch_is_on_unless_turned_off(monkeypatch):
    """Default ON since 2026-12-22 (Sean: "Land it"): deny-list -- 0/false/no/off and the empty string turn it off."""
    monkeypatch.delenv(A.ENV, raising=False)
    assert A.enabled()
    for v in ("", "0", "no", "off", "false"):
        monkeypatch.setenv(A.ENV, v)
        assert not A.enabled()
    monkeypatch.setenv(A.ENV, "1")
    assert A.enabled()


@pytest.mark.parametrize("case", ["125553", "125547", "125546"])
def test_the_line_ends_at_its_own_tip_not_where_the_tracker_ran_on(case):
    """Three run-on ends from his truth page (a Horn tie into the next head's rim, a Horn tie into the following tie, a Cello slur through the flat
    after its last note): the slur's own line ends short of where the tracker's core end ran on."""
    for k, m, raw, ink in _tips():
        if k != case:
            continue
        sp = m["sp"]
        t = A.tip_of(m["pts"], m["core"], ink, raw, sp)
        side = m["side"]
        core_x = m["core"][0 if side == "left" else 1][0]
        assert abs(t[side][0] - m["tip"][0]) < 1.0
        assert abs(t[side][0] - core_x) > 2.0 * sp          # the old end is two spaces or more past the line's own end
        assert t["why"][0 if side == "left" else 1] == m["tip_why"]


def test_without_its_guards_the_tip_runs_on_to_the_old_end(monkeypatch):
    """The control can fail: with the three stops switched off (no blank-paper stop, no thickness stop, no turn) every tip runs to the tracker's end."""
    monkeypatch.setattr(A, "GAP_SP", 1e9)
    monkeypatch.setattr(A, "THICK_RATIO", 1e9)
    monkeypatch.setattr(A, "THICK_ADD_SP", 1e9)
    monkeypatch.setattr(A, "TURN_DEG", 1e9)
    for k, m, raw, ink in _tips():
        sp = m["sp"]
        t = A.tip_of(m["pts"], m["core"], ink, raw, sp)
        side = m["side"]
        core_x = m["core"][0 if side == "left" else 1][0]
        assert abs(t[side][0] - core_x) < 0.5 * sp, k


# ── the rule on one open end (`decide_open_end`, round 2's order: on its note, stands over, the carried curve; no reach chooses) ──

def _it(g, nid, how="head", o=1, keys=None):
    return [g, nid, how, o, list(keys if keys is not None else KEYS.get(nid, []))]


def _w(at=(), up=(), down=(), carry=(), stop=None, beside=(), tip=None, sp=10.0):
    return {"at": [list(x) for x in at], "over": {"up": [list(x) for x in up], "down": [list(x) for x in down]},
            "carry": [list(x) for x in carry], "carry_stop": stop, "beside": [list(x) for x in beside], "tip": tip, "sp": sp}


KEYS = {"n1": ["h1"], "n2": ["h2"], "far": ["h9"]}
HOME = {"h1", "h2"}


def test_a_tip_on_one_note_binds_it_plain():
    d = A.decide_open_end(_w(at=[_it(0.06, "n1")]), KEYS, HOME)
    assert d.get("note") == "n1" and d.get("by") == A.BY_TOUCH


def test_two_notes_at_the_tip_stay_open():
    assert A.decide_open_end(_w(at=[_it(0.06, "n1"), _it(0.2, "n2", "stem")]), KEYS, HOME).get("note") is None


def test_the_look_straight_over_the_tip_is_gone():
    """Round 4: round 2's step 2 (the first ink straight over or under the tip, up to 2.0 spaces) chooses nothing -- it had no boundary and re-bound two
    ties' runs to the wrong head (Breitkopf p1 Viola 17, Flute 12)."""
    w = _w(up=[_it(0.7, "n1", "stem")])
    assert A.decide_open_end(w, KEYS, HOME, "right").get("note") is None
    assert "over" not in A.ORDER


def test_ink_two_heads_share_at_the_tip_leaves_the_end_open():
    """Litolff p4 Violin 104: one piece of ink holds the G and the F -- two notes; open, never the curve's F."""
    w = _w(at=[[0.1, None, "shared", 7, ["n1", "n2"]]], carry=[_it(0.57, "n2")])
    assert A.decide_open_end(w, KEYS, HOME, "right").get("note") is None


# beside: [note, place x, own ink x0, own ink x1, keys]; sp = 10 px
_B = [["n1", 100.0, 95.0, 105.0, ["h1"]], ["n2", 130.0, 125.0, 135.0, ["h2"]]]


def test_a_tip_just_past_its_note_ends_there_guessed_with_the_next_note_its_other_candidate():
    d = A.decide_open_end(_w(beside=_B, tip=[108.0, 80.0], carry=[_it(1.2, "n2")]), KEYS, HOME, "right")
    assert d.get("note") == "n1" and d.get("by") == A.BY_PASSED and d["other"] == "n2"
    assert abs(d["past_spaces"] - 0.3) < 1e-6 and abs(d["gap_to_next_spaces"] - 2.0) < 1e-6
    assert A.guessed_sides({"open_end": {"right": d["by"]}}) == ["right"]


def test_a_tip_well_past_its_note_carries_the_curve_on():
    d = A.decide_open_end(_w(beside=_B, tip=[112.0, 80.0], carry=[_it(1.2, "n2")]), KEYS, HOME, "right")
    assert d.get("note") == "n2" and d.get("by") == A.BY_CARRY


def test_the_left_end_reads_the_other_way():
    d = A.decide_open_end(_w(beside=_B, tip=[122.0, 80.0]), KEYS, HOME, "left")
    assert d.get("note") == "n2" and d.get("by") == A.BY_PASSED and d["other"] == "n1"


def test_a_note_just_passed_with_no_ink_of_its_own_stays_open_never_the_box():
    b = [["n1", 100.0, None, None, ["h1"]], _B[1]]
    d = A.decide_open_end(_w(beside=b, tip=[104.0, 80.0], carry=[_it(1.2, "n2")]), KEYS, HOME, "right")
    assert d.get("note") is None and d.get("refused") == A.PASSED_NO_INK


def test_two_notes_at_the_place_just_passed_stay_open():
    b = [_B[0], ["n2", 102.0, 97.0, 107.0, ["h2"]]]
    d = A.decide_open_end(_w(beside=b, tip=[108.0, 80.0]), KEYS, HOME, "right")
    assert d.get("note") is None and d.get("refused") == A.TWO_PASSED


def test_other_ink_first_in_the_column_hands_on_to_the_curve():
    w = _w(down=[[0.3, None, None, 7, []], _it(0.9, "n1")], carry=[_it(1.2, "n2")])
    d = A.decide_open_end(w, KEYS, HOME)
    assert d.get("note") == "n2" and d.get("by") == A.BY_CARRY


def test_the_curve_meeting_ink_of_no_note_first_stays_open():
    """Litolff p4 Violin 94: the curve meets a head nobody read before the stem of the note above it."""
    d = A.decide_open_end(_w(carry=[[0.63, None, None, 3, []]]), KEYS, HOME)
    assert d.get("note") is None and d.get("refused") == A.OTHER_INK


def test_another_staffs_note_is_never_an_end():
    assert A.decide_open_end(_w(carry=[_it(1.0, "far")]), KEYS, HOME).get("note") is None


def test_carried_curve_binds_only_when_nothing_stands_over_and_is_guessed():
    d = A.decide_open_end(_w(carry=[_it(1.2, "n2")]), KEYS, HOME)
    assert d.get("note") == "n2" and d.get("by") == A.BY_CARRY
    assert A.guessed_sides({"open_end": {"right": d["by"]}}) == ["right"]


def test_which_head_by_ink_never_by_nearness():
    heads = [{"key": "h1", "cx": 0, "cy": 0}, {"key": "h2", "cx": 10, "cy": 0}, {"key": "t1", "cx": 0, "cy": 0, "head_id": "x"},
             {"key": "t2", "cx": 3, "cy": 0, "head_id": "x"}]
    assert A.member_of(["h2"], heads, None)["key"] == "h2"           # a head's own ink names that head
    assert A.member_of(["h1", "h2"], heads, None) is None           # a chord met at its stem: which head is unread, open
    assert A.member_of(["t1", "t2"], heads, None)["key"] == "t1"    # two boxes of one head: the same head


def test_fill_never_touches_a_bound_end():
    b = {"left": {"head": "h1"}, "right": {"head": None, "unbound": "no_head_reached"}}
    d = {"open_ends": {"left": _w(at=[_it(0.06, "n2")]), "right": _w(at=[_it(0.06, "n1")]), "keys": KEYS}}
    heads = [{"key": "h1", "cx": 0, "cy": 0}, {"key": "h2", "cx": 10, "cy": 0}]
    out = A.fill_open_ends(b, d, heads, None)
    assert out["left"]["head"] == "h1"                     # bound end untouched
    assert out["right"]["head"] is None                    # the open end would land on the other end's own note: refused


def test_switched_off_files_no_new_field(monkeypatch):
    """Default ON since 2026-12-22; set to 0 it is the old reading."""
    monkeypatch.setenv(A.ENV, "0")
    from tools.omr.staged import page_arcs
    assert page_arcs._AOE.enabled() is False


# ── round 2: the whole chain on REAL ends of his truth page (Litolff p4, the page stroke map's own pixels and the page's heads, cut from the gather) ──

STAFF = {"violin100": "glyph/4/1/8/", "viola107": "glyph/4/1/9/", "violin104": "glyph/4/1/8/", "violin94": "glyph/4/0/6/",
         "violin101": "glyph/4/1/7/", "cello88": "glyph/4/0/9/"}


def _end(name):
    meta = json.loads((FIX / "arc_open_end_ends_2_608.json").read_text())[name]
    lab = np.load(FIX / "arc_open_end_ends_2_608.npz")["lab_" + name].astype(np.int32)
    tip = dict(meta["tip"], own=np.array(meta["tip"]["own"], float))
    ink = A.ink_at_tip(tip, lab, 1.0, meta["sp"], [np.array(o, float) for o in meta["others"]])
    notes = A.notes_of_page({int(k): v for k, v in meta["strokes"].items()}, meta["heads"])
    side = meta["side"]
    wit = A.witness_of_run({side: ink[side], "own": ink["own"]}, notes, {"left": meta["tip"]["left"], "right": meta["tip"]["right"]}, meta["sp"])
    home = {k for h in meta["heads"] for k in h["members"] if k.startswith(STAFF[name])}
    r = A.decide_open_end(wit[side], wit["keys"], home, side)
    hd = A.member_of(r.get("member_keys") or (), [{"key": k} for k in sorted(home)], None) if r.get("note") else None
    return (hd or {}).get("key"), r, meta["expect"]


@pytest.mark.parametrize("name", ["violin100", "viola107"])
def test_a_short_slur_ends_on_the_note_its_tip_has_just_passed_not_the_next(name):
    """Round 4: the tip stands just past its note's own ink (0.19 and 0.13 of a space) -- that note, GUESSED (round 2 read it by the look straight
    over or under, now gone)."""
    got, r, want = _end(name)
    assert got == want and r["by"] == A.BY_PASSED and r["past_spaces"] <= A.PASSED_SP


@pytest.mark.parametrize("name", ["violin100", "viola107"])
def test_without_the_note_just_passed_the_curve_takes_the_next_note(name, monkeypatch):
    """The control can fail: with "just past its note" taken out, the carried curve runs on into the NEXT head (round 1's fault)."""
    monkeypatch.setattr(A, "ORDER", ("at", "carry"))
    got, r, want = _end(name)
    assert got is not None and got != want


def test_violin_104_stays_open_where_merged_ink_leaves_its_note_none_of_its_own():
    """Litolff p4 Violin 104 (his answer: the slur over the first two eighths). The tip has just passed the G -- but Litolff merged the G into the F
    beside it, and the G has no ink of its own: how far past it the tip stands cannot be read from ink, so the end stays OPEN (never read off the
    box). Round 4's known cost: his answer is the G; the box would have found it. Without "the note just passed", the carried curve is no better."""
    got, r, _ = _end("violin104")
    assert got is None and r.get("refused") == A.PASSED_NO_INK


def test_a_curve_meeting_an_unread_head_stays_open_and_fails_without_it(monkeypatch):
    got, r, _ = _end("violin94")
    assert got is None and r.get("refused") == A.OTHER_INK
    monkeypatch.setattr(A, "CURVE_STOPS_AT_ANY_INK", False)
    _got2, r2, _ = _end("violin94")
    assert r2.get("refused") != A.OTHER_INK                # carried on past the unread head (on the page, to the stem of the note above: a slur he never printed)


def test_three_heads_in_one_piece_of_ink_stay_open():
    got, r, _ = _end("violin101")
    assert got is None


def test_seans_own_example_cello_88_89_the_carried_curve_meets_the_second_quarter():
    """His "continue the curve" case: the tip has gone 0.63 of a space past the first quarter's own ink -- well past (Litolff's nearest going-on end
    but one, beside Violin 100's left end at 0.57): the curve is carried on and meets the second quarter."""
    got, r, want = _end("cello88")
    assert got == want and r["by"] == A.BY_CARRY


def test_cello_88_89_with_the_number_widened_ends_on_the_wrong_note(monkeypatch):
    """The control can fail: with "a little past" widened to a whole space the end is taken on the first quarter, which his answer rejects."""
    monkeypatch.setattr(A, "PASSED_SP", 1.0)
    got, r, want = _end("cello88")
    assert got is not None and got != want and r["by"] == A.BY_PASSED


# ── round 4: the tip just past its note (`PASSED_SP`), and a tie is not this reader's -- REAL ends cut from the nine saved gathers (the page arc as
#    GATHER filed it: its tip and the ink at it; the page stroke map's strokes and the page's heads around it) ──

def _r4(name):
    m = json.loads((FIX / "arc_open_end_r4_2_608.json").read_text())[name]
    notes = A.notes_of_page({int(k): v for k, v in m["strokes"].items()}, m["heads"])
    side, t = m["side"], m["tip_ends"]
    wit = A.witness_of_run({side: m["tip_ink"][side], "own": m["tip_ink"].get("own") or []}, notes, {"left": t[0], "right": t[1]}, m["sp"])
    home = {k for h in m["heads"] for k in h["members"] if k.startswith(m["home"])}
    pn = A.passed_note(wit[side], side, wit["keys"], home)
    r = A.decide_open_end(wit[side], wit["keys"], home, side)
    hd = A.member_of(r.get("member_keys") or (), [{"key": k} for k in sorted(home)], None) if r.get("note") else None
    return (hd or {}).get("key"), r, pn, wit["keys"], m


@pytest.mark.parametrize("name, past", [("violinI38", 0.254), ("violin8", 0.484)])
def test_the_nearest_judged_end_on_the_note_on_each_plate_is_inside_the_number(name, past):
    """His ends ON the note nearest the number: Litolff p2 Violin I bar 38 (0.25) and Breitkopf p1 Violin bar 8 (0.48): the note just passed, GUESSED."""
    got, r, pn, keys, m = _r4(name)
    assert abs(pn["past_spaces"] - past) < 0.01 and pn["past_spaces"] <= A.PASSED_SP
    assert m["expect"] in keys[pn["note"]]
    if name == "violinI38":                          # an open end of the binder's: the whole chain binds his note
        assert got == m["expect"] and r["by"] == A.BY_PASSED


@pytest.mark.parametrize("name, past", [("violin100L", 0.571), ("violin90", 0.698), ("cello8", 0.64)])
def test_the_nearest_judged_ends_that_go_on_are_outside_the_number(name, past, monkeypatch):
    """His ends that go ON past the note nearest the number: Litolff p4 Violin 100 left end (0.57), Violin 90-93 (0.70), Breitkopf p1 Cello 8 (0.64):
    never the note just passed. The control can fail: widen the number to a whole space and each is taken on the note his answer rejects."""
    got, r, pn, keys, m = _r4(name)
    assert abs(pn["past_spaces"] - past) < 0.01 and pn["past_spaces"] > A.PASSED_SP
    assert r.get("by") != A.BY_PASSED and m["expect"] not in keys[pn["note"]]
    monkeypatch.setattr(A, "PASSED_SP", 1.0)
    _g, r2, _p, _k, _m = _r4(name)
    assert r2.get("by") == A.BY_PASSED and m["expect"] not in (r2.get("member_keys") or ())


def test_violin_90_93_goes_on_and_the_carried_curve_meets_his_note():
    got, r, pn, keys, m = _r4("violin90")
    assert got == m["expect"] and r["by"] == A.BY_CARRY


def test_violin_106_stays_open_where_merged_ink_leaves_its_note_none_of_its_own():
    """Litolff p4 Violin 106 (his answer: over the first two notes, like 104): the note just passed has no ink of its own (merged into its
    neighbour), so the end stays open, never read off the box -- round 2's carried curve took the third note (wrong)."""
    got, r, pn, keys, m = _r4("violin106")
    assert got is None and r.get("refused") == A.PASSED_NO_INK
    monkeypatch_order = A.ORDER
    try:
        A.ORDER = ("at", "carry")                    # the control can fail: without "the note just passed", the curve takes the wrong note
        g2, r2, *_ = _r4("violin106")
        assert g2 is not None and g2 != m["expect"]
    finally:
        A.ORDER = monkeypatch_order


class _Row:
    def __init__(self, v):
        self.value = v


class _V:
    def __init__(self, v):
        from tools.omr.staged.record import Outcome
        self.outcome, self.value = Outcome.DECIDED, v


class _Ev:
    """The two facts `_witnesses_a_tie` reads, from the real record: each witness box's detector class (`Q.ARC_BOX`) and its tie pair (`Q.TIE_PAIR`)."""
    def __init__(self, m, with_pairs=True):
        self.cls, self.tp = m["witness_class"], set(m.get("witness_tie_pair") or ()) if with_pairs else set()

    def rows(self, q, subject=None):
        from tools.omr.staged.record import Q
        k = subject.to_key()
        return [_Row(self.cls[k])] if q == Q.ARC_BOX and k in self.cls else []

    def verdict(self, q, subject=None):
        from tools.omr.staged.record import Q
        return _V({"start": "a", "stop": "b"}) if q == Q.TIE_PAIR and subject.to_key() in self.tp else None


def test_a_tie_is_not_this_readers_viola_17():
    """Breitkopf p1 Viola 17 (his tie; round 2 re-bound the tie's run and EXPORT wrote a slur in place of the detector's tie): the run witnesses a box the
    detector read as a tie -- left as the binder left it."""
    from tools.omr.staged.adjudicators.ownership import _witnesses_a_tie
    _g, _r, _p, _k, m = _r4("viola17tie")
    assert _witnesses_a_tie(_Ev(m), {"witnesses": sorted(m["witness_class"])})


def test_without_the_tie_guard_viola_17s_run_is_re_bound():
    """The control can fail: Viola 17's open end, asked by the rule, binds a note -- the tie's run re-bound, what the guard prevents."""
    got, r, *_ = _r4("viola17tie")
    assert got is not None


def test_flute_12_the_detector_called_its_tie_a_slur_and_the_end_stays_open_on_its_own():
    """Breitkopf p1 Flute 12 (his tie): the detector called the box a slur (the tie pair decided on it is not read here: it would close a loop with
    `settle_page_arc_by_sounding`), so the tie guard does not see it -- and with the look straight over the tip gone (round 2's fault here) the end stays
    open on its own: the carried curve meets ink that is no note's."""
    from tools.omr.staged.adjudicators.ownership import _witnesses_a_tie
    got, r, _p, _k, m = _r4("flute12tie")
    assert not _witnesses_a_tie(_Ev(m), {"witnesses": sorted(m["witness_class"])})
    assert got is None and r.get("refused") == A.OTHER_INK


# ── round 5: three guards, each from a REAL end that went wrong at full size or on his nine pages (the page arc as GATHER filed it, the page stroke map's
#    strokes and heads around it, and the binder's own two ends for that run as the ON re-adjudication found them: `benchmarks/.../r5/fix.py`) ──

def _r5(name):
    m = json.loads((FIX / "arc_open_end_r5_2_608.json").read_text())[name]
    notes = A.notes_of_page({int(k): v for k, v in m["strokes"].items()}, m["heads"])
    t = m["tip_ends"]
    wit = A.witness_of_run({"left": m["tip_ink"]["left"], "right": m["tip_ink"]["right"], "own": m["tip_ink"].get("own") or []}, notes,
                           {"left": t[0], "right": t[1]}, m["sp"])
    home = sorted({k for h in m["heads"] for k in h["members"] if k.startswith(m["home"])})
    heads = [{"key": k} for k in home]
    b = {s_: dict(m["binder"][s_]) for s_ in ("left", "right")}
    out = A.fill_open_ends(b, {"open_ends": wit}, heads, None)
    return out, wit, m


def test_clarinet_84_the_carried_curve_names_no_head_of_a_chord():
    """Full-size Litolff p3 Clarinet 84-85 (his answer: D5+F5 half notes, BOTH tied). The run is the UPPER tie's own ink (the detector called its boxes
    slurs; the box path's tie pair wrote his F5 tie with the switch OFF). The binder left its left end open (two heads of one chord equally near); the
    curve carried on from the tip met the LOWER head (D5) first, the run was written D5 -> F5 as a slur, and EXPORT (one mark, one arc) replaced his
    F5 tie with it. The curve names the note -- a chord -- never which of the heads the binder found equally near: open."""
    out, wit, m = _r5("clarinet84tie")
    from tools.omr.staged import arc_claim
    assert m["binder"]["left"]["unbound"] == A.CHORD_END_EQUIDISTANT and arc_claim.UNREAD_INK_AT_END == A.UNREAD_INK_AT_END
    assert out["left"].get("head") is None and out["left"].get("open_end_refused") == A.CHORD_HEAD_UNREAD
    assert m["on_written"][:2] == ["written", "slur"]           # what round 4 wrote there


def test_clarinet_84_without_the_chord_guard_binds_the_lower_head(monkeypatch):
    """The control can fail: without the guard the carried curve binds the chord's lower head (glyph/3/0/2/1/15, D5) -- the slur that cost his tie."""
    monkeypatch.setattr(A, "CARRY_NAMES_NO_CHORD_HEAD", False)
    out, _w, _m = _r5("clarinet84tie")
    assert out["left"].get("head") == "glyph/3/0/2/1/15" and out["left"].get("open_end") == A.BY_CARRY


def test_horn_168_the_carried_curve_never_answers_a_head_nobody_read():
    """Pocket Litolff p6 Horn 168-169 (his answer: C4+C5 half notes tied; our read has no upper C in 169). The binder refused the right end: head-shaped
    ink nobody read stands at it (the unread C5). The carried curve dived past it to the C4 below -- a slur he never printed. A guess never turns the
    binder's "cannot tell" into an answer (rule 8): open."""
    out, _w, m = _r5("horn168")
    assert m["binder"]["right"]["unbound"] == A.UNREAD_INK_AT_END
    assert out["right"].get("head") is None and out["right"].get("open_end_refused") == A.UNREAD_HEAD_AT_END


def test_horn_168_without_the_guard_binds_the_lower_c(monkeypatch):
    monkeypatch.setattr(A, "CARRY_NEVER_PAST_UNREAD_HEAD", False)
    out, _w, _m = _r5("horn168")
    assert out["right"].get("head") == "glyph/6/1/4/11/0" and out["right"].get("open_end") == A.BY_CARRY


def test_violin_16_a_run_neither_of_whose_ends_the_binder_bound_is_not_this_readers():
    """Breitkopf p1 Violin 16: the run is a beam's ink (the detector boxed it a beam three times, no arc box), both its ends left open by the binder;
    round 4 bound both by the tip just past a note and wrote a slur he never printed. The reader finishes an arc the binder began: open."""
    out, _w, m = _r5("violin16beam")
    assert m["witness_class"] == {}
    assert all(out[s_].get("head") is None for s_ in ("left", "right"))
    assert out["left"].get("open_end_refused") == A.NO_END_BOUND


def test_violin_16_without_the_guard_both_ends_are_bound(monkeypatch):
    monkeypatch.setattr(A, "NEEDS_ONE_BOUND_END", False)
    out, _w, _m = _r5("violin16beam")
    assert all(out[s_].get("head") for s_ in ("left", "right"))


def test_oboe_268_known_cost_the_tip_under_its_note_left_of_its_box_middle():
    """Full-size Litolff p8 Oboe 268 (his answer: the slur from the F, beat 2, to the end of the bar). KNOWN COST, not mended: the tip stands under the
    F's own ink but left of its box's middle, so "the note just passed" does not see it and the carried curve takes the G before it (blue). Finding the
    passed note by its ink's inner edge reads it right -- and breaks three judged ends (Breitkopf p1 Violin 8, Flute 12's tie, pocket Violin 104), so
    it is not this round's. Pinned so a change here is seen."""
    out, _w, _m = _r5("oboe268")
    assert out["left"].get("head") == "glyph/8/1/1/6/1" and out["left"].get("open_end") == A.BY_CARRY
