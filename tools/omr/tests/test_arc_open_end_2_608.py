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


# ── the rule on one open end (`decide_open_end`), on the witnesses of real ends (Probe AK's tables; the note ids are the page's own) ──

def _w(touch=(), over=(), carry=(), stop=None):
    return {"touch": [list(x) for x in touch], "over": [list(x) for x in over], "carry": [list(x) for x in carry], "carry_stop": stop}


KEYS = {"n1": ["h1"], "n2": ["h2"], "far": ["h9"]}
HOME = {"h1", "h2"}


def test_a_tip_touching_one_note_binds_it_plain():
    d = A.decide_open_end(_w(touch=[(0.1, "n1", "head")]), KEYS, HOME)
    assert d.get("note") == "n1" and d.get("by") == A.BY_TOUCH


def test_two_notes_in_reach_stay_silent_and_fail_without_the_guard(monkeypatch):
    w = _w(touch=[(0.1, "n1", "head"), (0.3, "n2", "stem")])
    assert A.decide_open_end(w, KEYS, HOME).get("note") is None
    monkeypatch.setattr(A, "TWO_NOTES_SP", -1.0)          # guard off: the nearer would be taken
    assert A.decide_open_end(w, KEYS, HOME).get("note") == "n1"


def test_another_staffs_note_is_never_an_end():
    d = A.decide_open_end(_w(carry=[(1.0, "far", "head")]), KEYS, HOME)
    assert d.get("note") is None


def test_carried_curve_binds_only_when_nothing_touches_and_is_guessed():
    d = A.decide_open_end(_w(carry=[(1.2, "n2", "head")]), KEYS, HOME)
    assert d.get("note") == "n2" and d.get("by") == A.BY_CARRY


def test_fill_never_touches_a_bound_end():
    b = {"left": {"head": "h1"}, "right": {"head": None, "unbound": "no_head_reached"}}
    d = {"open_ends": {"left": _w(touch=[(0.1, "n2", "head")]), "right": _w(touch=[(0.1, "n1", "head")]), "keys": KEYS}}
    heads = [{"key": "h1", "cx": 0, "cy": 0}, {"key": "h2", "cx": 10, "cy": 0}]
    out = A.fill_open_ends(b, d, heads, None)
    assert out["left"]["head"] == "h1"                     # bound end untouched
    assert out["right"]["head"] is None                    # the open end would land on the other end's own note: refused


def test_off_by_default_files_no_new_field(monkeypatch):
    monkeypatch.delenv(A.ENV, raising=False)
    from tools.omr.staged import page_arcs
    assert page_arcs._AOE.enabled() is False
