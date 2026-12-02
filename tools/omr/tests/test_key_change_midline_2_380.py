"""ROADMAP 2.380 -- a key change printed inside the line (STAGED; flag OMR_KEY_CHANGE_MIDLINE, ON since 2026-12-02).

The page controls are built from the REAL marks of Brahms p10 system 1 (the detector's boxes and the steps measured off the page's own ink,
copied into `fixtures/key_change_2_380_p10.json` from the lane's one-page gather): the change Sean read (his tiles 3 and 13: B natural after
it), and the first note's own sharp on the bassoon (his tiles 4/10/17/18 are D sharps printed on their notes) that must never join the key.
"""
import json
import os
import pathlib

import pytest

from tools.omr.staged import key_change as KC

FIX = pathlib.Path(__file__).parent / "fixtures" / "key_change_2_380_p10.json"


def _fix():
    return json.loads(FIX.read_text())


def test_flag_is_on_by_default(monkeypatch):
    monkeypatch.delenv(KC.ENV, raising=False)
    assert KC.enabled() is True
    for off in ("0", "false", "no", "off"):
        monkeypatch.setenv(KC.ENV, off)
        assert KC.enabled() is False


# ── the real page: Brahms p10, system 1, the bar after the repeat (cell 3) ─────────────────────────────────────────────────────────

def test_p10_change_reads_two_sharps_after_three_naturals_on_every_staff_that_prints_it():
    """Sean (2026-11-30, tile 3): "I see the key change before 3 now. That is definitely a B natural." The group on each staff that
    prints it is three naturals then two sharps (F, C): D major, fifths +2 -- the D sharps of his tiles 4/10/17/18 are printed on their notes."""
    f = _fix()
    got = {}
    for st, g in f["groups"].items():
        r = KC.read_group(g["marks"], g["spacing"])
        got[st] = (r["clean"], r["naturals"], r["acc"], r["fifths"], r["why"])
    clean = {st: v for st, v in got.items() if v[0]}
    assert len(f["groups"]) > f["n_staves"] / 2, got           # most staves of the system show it (9 of 14; horns, trumpets, timpani, B clarinet print none)
    assert len(clean) > len(f["groups"]) / 2, got              # most of those read it clean (7 of 9)
    assert {v[3] for v in clean.values()} == {2}, got
    assert all(v[1] == 3 and v[2] == "#" for v in clean.values()), got


def test_p10_bassoon_note_sharp_is_not_a_member_of_the_key():
    """The bassoon's first bar after the change: the first note's own printed sharp (a note's accidental) never joins the group."""
    f = _fix()
    g = f["bassoon_opening"]
    boxes = [tuple([b[0], b[1], tuple(b[2])]) for b in g["boxes"]]
    window = KC.opening_window(boxes, g["lines"], g["spacing"])
    slots = KC.opening_slots([], boxes, window, g["spacing"])
    ids = {m["id"] for m in slots}
    assert not (ids & set(g["note_own_accidentals"])), (ids, g["note_own_accidentals"])


def test_control_a_note_accidental_alone_is_never_a_key():
    """CONTROL (it must be able to fail): the real D-sharp the bassoon prints on its own note (tiles 4/10/17/18's staff), read as if it
    were a group by itself, is refused -- one sharp with no cancelling naturals is a note's accidental."""
    f = _fix()
    m = f["note_sharp_mark"]
    r = KC.read_group([m], f["note_sharp_spacing"])
    assert r["clean"] is False and r["why"] == "too_few_marks"


def test_control_out_of_order_group_is_unread():
    """CONTROL: the real p10 marks with one natural moved after the sharps no longer read (a slot out of order is never forced)."""
    f = _fix()
    st, g = next((st, g) for st, g in f["groups"].items() if KC.read_group(g["marks"], g["spacing"])["clean"])
    marks = list(g["marks"])
    moved = marks[1:3] + marks[3:] + [marks[0]]
    r = KC.read_group(moved, g["spacing"])
    assert r["clean"] is False


def test_control_group_off_its_slots_is_unread():
    """CONTROL: the same real marks with the last sharp moved two steps down the staff fit no clef's fixed order (a whole group moved by
    whole steps can fit another clef -- the count never depends on the clef -- so one mark is moved)."""
    f = _fix()
    st, g = next((st, g) for st, g in f["groups"].items() if KC.read_group(g["marks"], g["spacing"])["clean"])
    moved = [dict(m) for m in g["marks"]]
    moved[-1]["step"] = float(moved[-1]["step"]) + 2.0
    r = KC.read_group(moved, g["spacing"])
    assert r["clean"] is False and r["why"] == "off_the_fixed_slots"


# ── EVALUATE / EXPORT bookkeeping ─────────────────────────────────────────────────────────────────────────────────────────────────

def _value():
    return {"changes": [{"cell": 3, "x": 2700.0, "established": True, "cautionary": False,
                         "staves": {"3": {"state": "read", "fifths": 4}, "2": {"state": "none_printed", "fifths": None},
                                    "9": {"state": "unread", "fifths": None}}},
                        {"cell": 9, "x": 5800.0, "established": True, "cautionary": True,
                         "staves": {"3": {"state": "read", "fifths": -3}}}]}


def test_in_force_from_its_bar_on_and_cautionary_governs_nothing():
    ch = KC.changes_for_staff(_value(), 3)
    assert KC.in_force(ch, 2) is None
    assert KC.in_force(ch, 3, 2800.0)["fifths"] == 4
    assert KC.in_force(ch, 3, 2600.0) is None            # left of the change in its own bar: the header's key
    assert KC.in_force(ch, 9, 5900.0)["fifths"] == 4     # the line-end change governs no bar on this line


def test_unread_and_none_printed_states_reach_the_staff():
    assert KC.in_force(KC.changes_for_staff(_value(), 9), 4)["state"] == "unread"
    assert KC.in_force(KC.changes_for_staff(_value(), 2), 4)["state"] == "none_printed"
    assert KC.changes_for_staff(_value(), 0) == []
