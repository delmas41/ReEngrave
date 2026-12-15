"""ROADMAP 2.551 -- A STAFF WE HOLD OUT IS WRITTEN AS UNREAD, NEVER DROPPED (flag `OMR_HELD_OUT_IS_MARKED`, default ON since 2026-12-15; set 0 to turn off). STAGED
EXPORT `export._held_out_marked` (in `build`), `_number_line_held_runs`, `_held_places_by_part`, `_pad_tacet_span(unsized_unread=)`,
written by `_held_out_span`; the LilyPond twin in `lilypond._collect_bars` / `to_lilypond`.

Controls are REAL verdict rows cut from the saved whole-movement record of Tchaikovsky 4 iii, Jurgenson (lane 2.533;
`fixtures/held_out_is_marked_2_551.json`, header rows only): 136/0 (the full first system, 17 staves, names read, 2/4), 138/0 (five
string staves, all named by the family block, NO meter read), 140/2 (seven staves, six held out `unnamed_in_short_system`, no meter),
141/0 (five staves, two held out) and 143/0 (the trio: eight staves, EVERY one held out). Each OFF test shows the fault on these rows,
so the ON test beside it fails wherever the flag does not act.
"""
import collections
import json
import os
import re

import pytest

from tools.omr.staged import export as E
from tools.omr.staged import lilypond as L

FX = os.path.join(os.path.dirname(__file__), "fixtures", "held_out_is_marked_2_551.json")


def _rows():
    with open(FX) as f:
        return json.load(f)["verdicts"]


def _result():
    return {"record": {"observations": [], "verdicts": _rows(), "abstentions": []}, "summary": {}}


def _system_bars():
    """Each system's bar count off its own staves' decided `measure_partition` (the print's barlines)."""
    votes = collections.defaultdict(set)
    for r in _rows():
        if r["quantity"] == "measure_partition" and r["outcome"] == "decided":
            p, s = r["subject"].split("/")[1:3]
            votes["%s/%s" % (p, s)].add(int(r["value"]))
    assert all(len(v) == 1 for v in votes.values())
    return {k: next(iter(v)) for k, v in votes.items()}


def _parts(xml):
    return {m.group(1): m.group(2) for m in re.finditer(r'<part id="(P\d+)">(.*?)</part>', xml, re.S)}


def _measures(body):
    return re.findall(r"<measure number=\"(\d+)\">(.*?)</measure>", body, re.S)


def _export(monkeypatch, on):
    if on:
        monkeypatch.setenv(E.HELD_OUT_IS_MARKED_ENV, "1")
    else:
        monkeypatch.setenv(E.HELD_OUT_IS_MARKED_ENV, "0")
    monkeypatch.delenv(E.JOIN_BY_FIRST_LINEUP_ENV, raising=False)
    return E.to_musicxml(_result())


def _held_staves():
    """(system, staff) of every staff whose slot is not decided -- the join holds these out."""
    out = set()
    for r in _rows():
        if r["quantity"] == "slot_index" and not (r["outcome"] == "decided" and isinstance(r["value"], int)):
            p, s, i = r["subject"].split("/")[1:4]
            out.add(("%s/%s" % (p, s), int(i)))
    return out


def test_the_fixture_holds_the_cases():
    held = _held_staves()
    by_sys = collections.Counter(s for s, _i in held)
    assert by_sys["143/0"] == 8 and by_sys["140/2"] == 6 and by_sys["141/0"] == 2
    assert "136/0" not in by_sys and "138/0" not in by_sys


def test_off_the_fault_a_wholly_held_system_is_missing_and_a_held_system_writes_rests(monkeypatch):
    xml, rep = _export(monkeypatch, on=False)
    bars = _system_bars()
    movement = sum(bars.values())
    counts = {pid: len(_measures(b)) for pid, b in _parts(xml).items()}
    # the trio system, every staff held out, is not in the file at all; parts come out shorter than the movement
    assert "143/0" not in {r["system"] for r in rep["measure_numbering"]["systems"]}
    assert max(counts.values()) < movement
    assert len(set(counts.values())) > 1                       # and not all the same length
    assert "held_out_marked" not in rep["part_join"]
    # 141/0 (meter read): a part with no staff there is padded with whole rests that assert silence
    assert rep["tacet_padding"]["bars_padded"] > 0
    assert rep["tacet_padding"]["bars_not_padded_without_meter"] > 0


def test_on_every_part_has_every_bar_of_every_printed_system(monkeypatch):
    xml, rep = _export(monkeypatch, on=True)
    bars = _system_bars()
    movement = sum(bars.values())
    counts = {pid: len(_measures(b)) for pid, b in _parts(xml).items()}
    assert set(counts.values()) == {movement}
    assert rep["measure_numbering"]["document_bars"] == movement
    hm = rep["part_join"]["held_out_marked"]
    assert set(hm["systems"]) == {"140/2", "141/0", "143/0"}
    assert hm["systems"]["143/0"]["every_staff_held"] is True
    assert hm["systems"]["141/0"]["staves_held"] == sorted(i for s, i in _held_staves() if s == "141/0")


def test_on_a_held_system_writes_no_rest_that_means_silence(monkeypatch):
    """141/0 has a meter: OFF writes whole rests (`measure="yes"`) in every part without a staff there; ON writes none on a system
    where a staff was held out -- every such bar is the red unread mark, which withholds `measure="yes"`."""
    xml, rep = _export(monkeypatch, on=True)
    _xml_off, rep_off = _export(monkeypatch, on=False)
    assert rep_off["tacet_padding"]["bars_padded"] > rep["tacet_padding"]["bars_padded"]
    held_sys = set(rep["part_join"]["held_out_marked"]["systems"])
    tacet = rep["tacet_padding"]
    assert tacet["balanced"] is True
    # every bar the walk did not give an own staff: held (unread) or a sized tacet on a system with no held staff
    for row in tacet["spans"]:
        assert not (set(row["systems"]) & held_sys)
    ubm = rep["unread_bar_marks"]
    places = sum(len(v) for v in rep["part_join"]["held_out_marked"]["held_places"].values())
    assert places > 0
    assert ubm["held_out_system"] == sum(_system_bars()[s] for v in rep["part_join"]["held_out_marked"]["held_places"].values()
                                         for s in v)


def test_on_a_part_with_its_own_staff_is_untouched(monkeypatch):
    """Every bar a part writes from its OWN staff is byte-identical OFF and ON (the flag writes only where the part has none)."""
    xml_on, rep_on = _export(monkeypatch, on=True)
    xml_off, rep_off = _export(monkeypatch, on=False)
    on, off = _parts(xml_on), _parts(xml_off)
    assert set(on) == set(off)
    parts, *_rest = E.build(E.Record(_result()))

    def numbers(rep):
        out = {}
        for r in rep["measure_numbering"]["systems"]:
            out[r["system"]] = set(range(r["offset"] + 1, r["offset"] + r["bars"] + 1))
        return out
    n_on, n_off = numbers(rep_on), numbers(rep_off)
    compared = 0
    for i, part in enumerate(parts):
        pid = "P%d" % (i + 1)
        m_on = dict(_measures(on[pid]))
        m_off = dict(_measures(off[pid]))
        for r in part:
            sk = "%d/%d" % (r.page, r.system)
            a = [m_off[str(n)] for n in sorted(n_off[sk])]
            b = [m_on[str(n)] for n in sorted(n_on[sk])]
            assert a == b, (pid, sk)
            compared += len(a)
    assert compared > 0


def test_on_a_held_staff_reaches_no_part(monkeypatch):
    """Never a held-out staff's bars in a guessed part, never two staves of one system in one part."""
    rec = E.Record(_result())
    monkeypatch.setenv(E.HELD_OUT_IS_MARKED_ENV, "1")
    parts, prov, *_rest = E.build(rec)
    held = {"staff/%s/%d" % (s, i) for s, i in _held_staves()}
    for p in parts:
        keys = [r.key for r in p if not r.condensed_from]
        assert not (set(keys) & held)
        assert len({(r.page, r.system) for r in p if not r.condensed_from}) == len(keys)


def test_on_a_tacet_bar_with_no_meter_is_written_unread_not_left_out(monkeypatch):
    """138/0: five named string staves, no meter read. OFF leaves the winds' bars out (no length to write a rest); ON writes them
    unread (red), never a whole rest."""
    _xml, rep = _export(monkeypatch, on=True)
    assert rep["tacet_padding"]["bars_not_padded_without_meter"] == 0
    assert rep["tacet_padding"]["bars_unread_without_meter"] > 0
    assert rep["unread_bar_marks"]["tacet_without_meter"] == rep["tacet_padding"]["bars_unread_without_meter"]


def test_on_lilypond_writes_the_same_marks_and_balances(monkeypatch):
    monkeypatch.setenv(E.HELD_OUT_IS_MARKED_ENV, "1")
    _xml, rep = E.to_musicxml(_result())
    _ly, lrep = L.to_lilypond(_result())
    for k in ("held_out_system", "tacet_without_meter"):
        assert lrep["unread_bar_marks"][k] == rep["unread_bar_marks"][k]


def test_off_is_the_old_file(monkeypatch):
    """Flag '0' and flag 'off' write the same file; flag unset (the default, ON since 2026-12-15) writes the same file as '1'."""
    xml_a, rep_a = _export(monkeypatch, on=False)
    monkeypatch.setenv(E.HELD_OUT_IS_MARKED_ENV, "off")
    xml_b, rep_b = E.to_musicxml(_result())
    assert xml_a == xml_b
    assert "tacet_without_meter" not in rep_a["unread_bar_marks"]
    xml_on, _ = _export(monkeypatch, on=True)
    monkeypatch.delenv(E.HELD_OUT_IS_MARKED_ENV, raising=False)
    xml_unset, _ = E.to_musicxml(_result())
    assert xml_unset == xml_on


def test_on_a_part_the_join_could_not_name_is_not_padded_in_either_file(monkeypatch):
    """The fragment path (Mozart 40, the REAL rows of 2.527's fixture, its flag off: 44 one-system parts, no meter read): ON writes
    the same MusicXML as OFF, and LilyPond writes no unread bar for a fragment either (seen failing: before `mark_unsized` LilyPond
    wrote 115,421 unread bars on the whole Mozart record while MusicXML wrote none)."""
    fx = os.path.join(os.path.dirname(__file__), "fixtures", "first_lineup_join_2_527.json")
    with open(fx) as f:
        rows = json.load(f)["verdicts"]
    res = {"record": {"observations": [], "verdicts": rows, "abstentions": []}, "summary": {}}
    monkeypatch.delenv(E.JOIN_BY_FIRST_LINEUP_ENV, raising=False)
    monkeypatch.setenv(E.HELD_OUT_IS_MARKED_ENV, "0")
    xml_off, _ = E.to_musicxml(res)
    _ly, lrep_off = L.to_lilypond(res)
    monkeypatch.setenv(E.HELD_OUT_IS_MARKED_ENV, "1")
    xml_on, rep_on = E.to_musicxml(res)
    _ly, lrep_on = L.to_lilypond(res)
    assert rep_on["part_join"]["join_used"] == "fragments"
    assert xml_on == xml_off
    assert "tacet_without_meter" not in lrep_on["unread_bar_marks"]
    assert lrep_on["unread_bar_marks"]["written"] == lrep_off["unread_bar_marks"]["written"]
