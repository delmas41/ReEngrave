"""ROADMAP 2.527 -- THE PART JOIN SURVIVES ONE SHORT SYSTEM (flag `OMR_JOIN_BY_FIRST_LINEUP`, default OFF). STAGED EXPORT
`export._first_lineup_join` -> `identity.first_lineup_plan`; the held places written unread by `export._held_out_span`.

Controls are REAL verdict rows cut from the saved whole-movement record of Mozart 40 i, Baerenreiter 1957 (lane 2.525;
`fixtures/first_lineup_join_2_527.json`): systems p0/0 (the only one that prints names: 8 of 9 read, Violino I not), p0/1 (the viola
staff's alto clef MISREAD as bass on the print), p5/1 (8 staves found for 9 printed: the cello-and-bass staff not found, its other
staves misread past a wrong left edge -- 'Viola' and 'Bassoon' read out of clefs and flats), p9/0 and p9/1 (full systems, no names).
The variants that remove a staff are the same real rows with one staff's rows taken out -- exactly what the p5/1 miss looks like.
"""
import json
import os
import re

import pytest

from tools.omr.staged import export as E
from tools.omr.staged.adjudicators import identity as I

FX = os.path.join(os.path.dirname(__file__), "fixtures", "first_lineup_join_2_527.json")


def _rows():
    with open(FX) as f:
        return json.load(f)["verdicts"]


def _result(rows):
    return {"record": {"observations": [], "verdicts": rows, "abstentions": []}, "summary": {}}


def _drop_staff(rows, system, staff):
    """The real rows of `system` with staff `staff` taken out (the staves below move up one, as a missed staff leaves them)."""
    p, s = system.split("/")
    pre = "staff/%s/%s/" % (p, s)
    out = []
    for r in rows:
        r = dict(r)
        if r["subject"].startswith(pre):
            i = int(r["subject"].rsplit("/", 1)[1])
            if i == staff:
                continue
            if i > staff:
                r["subject"] = pre + str(i - 1)
                if r["quantity"] == "staff_ordinal":
                    r["value"] = i - 1
        if r["subject"] == "system/%s" % system and r["quantity"] == "system_staff_count":
            r["value"] = r["value"] - 1
        out.append(r)
    return out


def _build(rows):
    rec = E.Record(_result(rows))
    return rec, E.build(rec)


def test_off_by_default_the_join_is_todays(monkeypatch):
    monkeypatch.delenv(E.JOIN_BY_FIRST_LINEUP_ENV, raising=False)
    _rec, (parts, prov, *_rest) = _build(_rows())
    assert prov["join_used"] == "fragments"
    assert len(parts) == 44                      # 5 systems, 9 + 9 + 8 + 9 + 9 staves: one part each
    assert "first_lineup" not in prov


def test_full_systems_take_the_first_pages_lineup_and_the_short_one_is_held_out(monkeypatch):
    monkeypatch.setenv(E.JOIN_BY_FIRST_LINEUP_ENV, "1")
    _rec, (parts, prov, *_rest) = _build(_rows())
    fl = prov["first_lineup"]
    assert prov["join_used"] == "first_lineup" and len(parts) == 9
    names = [next((r.name for r in p if r.name), None) for p in parts]
    assert names == ["Flute", "Oboe", "Bassoon", "Horn", "Horn", None, "Violin", "Viola", "Cello"]   # Violino I: not read on p0
    for slot, p in enumerate(parts):
        here = {(r.page, r.system): r.staff for r in p}
        assert here[(9, 0)] == slot and here[(9, 1)] == slot          # page 9: every staff to its own slot
        assert (5, 1) not in here                                     # the short system: no staff joined
    assert fl["systems_held_out"] == {"5/1": {"how": "held_out", "why": "no_fit", "fits": []}}
    # the p0/1 viola misread as bass: held out of the viola part, the rest of the system joined
    assert fl["staves_held_out_on_full_systems"] == {"0/1/7": "clef_contradicts_the_lineup"}
    assert sorted(fl["held_places"]["7"]) == ["0/1", "5/1"]
    # never a name from position: the p5/1 staves read 'Viola' / 'Bassoon' out of clefs and flats name no part
    assert all(r.key not in ("staff/5/1/0", "staff/5/1/4", "staff/5/1/5") for p in parts for r in p)


def test_held_places_are_written_unread_in_every_part_never_as_silence(monkeypatch):
    monkeypatch.setenv(E.JOIN_BY_FIRST_LINEUP_ENV, "1")
    xml, rep = E.to_musicxml(_result(_rows()))
    assert rep["part_join"]["parts"] == 9
    assert rep["unread_bar_marks"]["held_out_system"] == 9 * 7 + 6     # p5/1's 7 bars in 9 parts + the viola's 6 on p0/1
    parts = re.findall(r'<part id="P\d+">(.*?)</part>', xml, re.S)
    counts = {len(re.findall(r"<measure ", b)) for b in parts}
    per_system = {v["subject"].rsplit("/", 1)[0]: v["value"] for v in _rows()
                  if v["quantity"] == "measure_partition" and v["outcome"] == "decided"}
    assert counts == {sum(per_system.values())}    # every part holds every system's bars, the held-out one included
    assert rep["tacet_padding"]["tacet_bar_total"] == 0


def test_a_short_system_whose_clefs_and_brackets_name_the_missing_staff_is_joined_and_says_which(monkeypatch):
    monkeypatch.setenv(E.JOIN_BY_FIRST_LINEUP_ENV, "1")
    rows = _drop_staff(_rows(), "9/0", 8)          # p9/0 as p5/1 was found: the cello-and-bass staff missed
    _rec, (parts, prov, *_rest) = _build(rows)
    fl = prov["first_lineup"]
    assert fl["systems_joined_one_staff_left_out"] == {
        "9/0": {"how": "one_staff_left_out", "missing_slot": 8, "missing_name": "Cello"}}
    for slot, p in enumerate(parts):
        here = {(r.page, r.system): r.staff for r in p}
        assert here.get((9, 0)) == (slot if slot < 8 else None)
    assert "9/0" in fl["held_places"]["8"]


def test_two_staves_that_look_alike_leave_the_short_system_held_out(monkeypatch):
    monkeypatch.setenv(E.JOIN_BY_FIRST_LINEUP_ENV, "1")
    rows = _drop_staff(_rows(), "9/0", 6)          # Violin II missed: Violin I or II, the brackets and clefs cannot say which
    _rec, (_parts, prov, *_rest) = _build(rows)
    held = prov["first_lineup"]["systems_held_out"]["9/0"]
    assert held["why"] == "fits_more_than_one_way" and held["fits"] == [5, 6]


def test_with_the_page0_names_removed_nothing_is_named(monkeypatch):
    monkeypatch.setenv(E.JOIN_BY_FIRST_LINEUP_ENV, "1")
    rows = [r for r in _rows() if not (r["subject"].startswith("staff/0/0/") and r["quantity"] in ("instrument", "part_name"))]
    _rec, (parts, prov, *_rest) = _build(rows)
    assert prov["first_lineup"]["lineup"]["names"] == [None] * 9
    assert all(next((r.name for r in p if r.name), None) is None for p in parts)
    # p5/1: with no names to contradict, its brackets fit four ways (any string staff left out): still held out
    assert prov["first_lineup"]["systems_held_out"]["5/1"]["why"] == "fits_more_than_one_way"


def test_the_record_s_slot_join_is_never_touched(monkeypatch):
    """Litolff and Brahms join by slot (their names are printed on every system): the plan is never asked."""
    monkeypatch.setenv(E.JOIN_BY_FIRST_LINEUP_ENV, "1")
    rows = [dict(r) for r in _rows()]
    for r in rows:
        if r["quantity"] == "part_partition":
            r["value"] = {"join": "slot", "slots": list(range(9))}
            r["reason"] = "slot"
    rec = E.Record(_result(rows))
    runs = {k: E.StaffRun(key=k, page=int(k.split("/")[1]), system=int(k.split("/")[2]), staff=int(k.split("/")[3]))
            for k in {v["subject"] for v in rows if v["subject"].startswith("staff/")}}
    assert E._first_lineup_join(rec, runs) is None


@pytest.mark.parametrize("n_short", [7])
def test_a_system_more_than_one_staff_short_is_held_out(monkeypatch, n_short):
    monkeypatch.setenv(E.JOIN_BY_FIRST_LINEUP_ENV, "1")
    rows = _drop_staff(_drop_staff(_rows(), "9/1", 8), "9/1", 7)
    _rec, (_parts, prov, *_rest) = _build(rows)
    assert prov["first_lineup"]["systems_held_out"]["9/1"] == {
        "how": "held_out", "why": "not_one_staff_short", "n_staves": n_short, "lineup": 9}


def test_a_system_printing_another_lineup_ends_the_join_there():
    """Pure rule: a later system that prints names (half its staves or more) that are not the first page's starts a new lineup; it
    and every system after it are held out -- never joined to the first lineup by position."""
    def st(name=None, clef=None, group=0, slot=None):
        return {"name": name, "clef": clef, "group": group, "slot": slot, "slot_reason": "full_lineup"}
    first = [st("Flute", slot=0), st("Oboe", slot=1), st("Violin", group=1, slot=2)]
    other = [st("Trumpet", slot=0), st("Timpani", slot=1), st(None, group=1, slot=2)]
    later = [st(slot=0), st(slot=1), st(group=1, slot=2)]
    plan = I.first_lineup_plan([((0, 0), first), ((1, 0), other), ((2, 0), later)])
    assert plan["systems"][(1, 0)]["why"] == "prints_a_different_lineup"
    assert plan["systems"][(2, 0)]["why"] == "after_a_printed_change_of_lineup"
    assert not any(k[0] in ((1, 0), (2, 0)) for k in plan["slot_of"])
