"""ROADMAP 2.608 (`OMR_ARC_OPEN_END_FROM_ITS_LINE`, built OFF): a slur or tie end the binder leaves open is read from the arc's own line.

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


def test_switch_is_off_unless_named(monkeypatch):
    monkeypatch.delenv(A.ENV, raising=False)
    assert not A.enabled()
    for v in ("", "0", "no", "off", "ture"):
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


def _w(at=(), up=(), down=(), carry=(), stop=None):
    return {"at": [list(x) for x in at], "over": {"up": [list(x) for x in up], "down": [list(x) for x in down]},
            "carry": [list(x) for x in carry], "carry_stop": stop}


KEYS = {"n1": ["h1"], "n2": ["h2"], "far": ["h9"]}
HOME = {"h1", "h2"}


def test_a_tip_on_one_note_binds_it_plain():
    d = A.decide_open_end(_w(at=[_it(0.06, "n1")]), KEYS, HOME)
    assert d.get("note") == "n1" and d.get("by") == A.BY_TOUCH


def test_two_notes_at_the_tip_stay_open():
    assert A.decide_open_end(_w(at=[_it(0.06, "n1"), _it(0.2, "n2", "stem")]), KEYS, HOME).get("note") is None


def test_standing_over_comes_before_the_carried_curve_and_no_nearer_note_wins():
    """Round 1's fault (Litolff p4 Violin 100): the next note's head within reach of the tip was taken before the note the tip stands under."""
    w = _w(up=[_it(0.7, "n1", "stem")], carry=[_it(0.69, "n2")])
    d = A.decide_open_end(w, KEYS, HOME)
    assert d.get("note") == "n1" and d.get("by") == A.BY_OVER


def test_ink_two_heads_share_in_the_column_leaves_the_end_open():
    """Litolff p4 Violin 104: the ink straight under the tip is one piece holding the G and the F -- two notes; open, never the curve's F."""
    w = _w(down=[[0.8, None, "shared", 7, ["n1", "n2"]]], carry=[_it(0.57, "n2")])
    assert A.decide_open_end(w, KEYS, HOME).get("note") is None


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


def test_off_by_default_files_no_new_field(monkeypatch):
    monkeypatch.delenv(A.ENV, raising=False)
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
    r = A.decide_open_end(wit[side], wit["keys"], home)
    hd = A.member_of(r.get("member_keys") or (), [{"key": k} for k in sorted(home)], None) if r.get("note") else None
    return (hd or {}).get("key"), r, meta["expect"]


@pytest.mark.parametrize("name", ["violin100", "viola107"])
def test_a_short_slur_ends_on_the_note_its_tip_stands_under_not_the_next(name):
    got, r, want = _end(name)
    assert got == want and r["by"] == A.BY_OVER


@pytest.mark.parametrize("name", ["violin100", "viola107"])
def test_without_standing_over_first_the_curve_takes_the_next_note(name, monkeypatch):
    """The control can fail: with the look straight over or under taken out, the carried curve runs on into the NEXT head (round 1's fault)."""
    monkeypatch.setattr(A, "ORDER", ("at", "carry"))
    got, r, want = _end(name)
    assert got is not None and got != want


def test_ink_two_heads_share_leaves_violin_104_open_and_fails_without_it(monkeypatch):
    got, r, _ = _end("violin104")
    assert got is None and r.get("refused") == A.TWO_NOTES
    monkeypatch.setattr(A, "SHARED_INK_NAMES_NEITHER", False)
    got2, r2, _ = _end("violin104")
    assert got2 == "glyph/4/1/8/6/5"                       # the F (beat 1): wrong by his truth -- the guard is what keeps it open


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
    got, r, want = _end("cello88")
    assert got == want and r["by"] == A.BY_CARRY
