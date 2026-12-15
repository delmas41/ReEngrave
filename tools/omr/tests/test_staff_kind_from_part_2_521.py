"""ROADMAP 2.521 -- A STAFF WITH NO NAME OF ITS OWN TAKES ITS KIND FROM THE PART IT CONTINUES (flag `OMR_STAFF_KIND_FROM_ITS_PART`, default
OFF). STAGED EXPORT: `export._connect_unnamed_staff_kind`, `export.run_unison_family`.

Controls are REAL verdict rows cut from the saved 12-13 night records (`fixtures/staff_kind_from_part_2_521.json`):
  * Litolff p2 system 0: the four string staves print no margin label (later Litolff pages name only the winds); each has a decided slot
    whose page-1 staff is named (Violin, Viola, Cello) with the same clef -> strings.
  * Litolff p4/0/9: the cello slot printed in TENOR clef while its named staves read bass -> stays unknown (a clef that differs).
  * Litolff p2/0/10: its first slot verdict was narrowed and later decided (supersession is read as the record reads it).
  * Brahms 4/0/6: the (Es) horn staff, `Hr.` printed once between the brace -> brass from its slot's named treble-clef horns.
  * Brahms 4/0/5: the (C) horn staff, whose slot holds a horn read in BASS clef (26/1/5) -> stays unknown.
"""
import json
import os

from tools.omr.staged import export as E

FX = os.path.join(os.path.dirname(__file__), "fixtures", "staff_kind_from_part_2_521.json")


def _record(plate):
    with open(FX) as f:
        rows = json.load(f)[plate]
    return E.Record({"record": {"observations": [], "verdicts": rows, "abstentions": []}})


def _runs(rec):
    keys = sorted({v["subject"] for v in rec.verdicts})
    runs = {}
    for k in keys:
        _, p, s, st = k.split("/")
        r = E.StaffRun(key=k, page=int(p), system=int(s), staff=int(st))
        name = rec.value(E.Q.PART_NAME, k)
        r.name = name if isinstance(name, str) else None
        runs[k] = r
    return runs


def test_off_by_default_sets_nothing_and_family_is_the_own_name(monkeypatch):
    monkeypatch.delenv(E.STAFF_KIND_FROM_ITS_PART_ENV, raising=False)
    monkeypatch.setenv("OMR_ONE_READER_OF_THE_PART", "0")      # 2.530 (default ON) also connects a kind; this test pins 2.521 alone
    rec = _record("litolff")
    runs = _runs(rec)
    E._connect_unnamed_staff_kind(rec, runs)
    assert all(r.kind_from_part is None for r in runs.values())
    assert E.run_unison_family(runs["staff/2/0/7"]) == E.FAMILY_UNKNOWN
    assert E.run_unison_family(runs["staff/1/0/0"]) == E.FAMILY_WIND


def test_litolff_bare_string_staves_are_strings_from_their_part(monkeypatch):
    monkeypatch.setenv(E.STAFF_KIND_FROM_ITS_PART_ENV, "1")
    monkeypatch.setenv("OMR_ONE_READER_OF_THE_PART", "0")      # 2.530 (default ON) also connects a kind; this test pins 2.521 alone
    rec = _record("litolff")
    runs = _runs(rec)
    E._connect_unnamed_staff_kind(rec, runs)
    for k in ("staff/2/0/7", "staff/2/0/9", "staff/2/0/10", "staff/6/1/7"):
        assert runs[k].name is None, k                       # never a name
        assert E.run_unison_family(runs[k]) == E.FAMILY_STRING, k
    # p2/0/8 is Violin II: its slot (8) has no named staff in this cut -> nothing to connect
    assert E.run_unison_family(runs["staff/2/0/8"]) == E.FAMILY_UNKNOWN
    # the cello slot printed in tenor clef: the clef differs from its named staves -> unknown
    assert E.run_unison_family(runs["staff/4/0/9"]) == E.FAMILY_UNKNOWN
    # a named staff keeps its own name's answer
    assert E.run_unison_family(runs["staff/1/0/0"]) == E.FAMILY_WIND


def test_brahms_horn_with_only_a_crook_is_brass_unless_its_part_reads_another_clef(monkeypatch):
    monkeypatch.setenv(E.STAFF_KIND_FROM_ITS_PART_ENV, "1")
    monkeypatch.setenv("OMR_ONE_READER_OF_THE_PART", "0")      # 2.530 (default ON) also connects a kind; this test pins 2.521 alone
    rec = _record("brahms")
    runs = _runs(rec)
    E._connect_unnamed_staff_kind(rec, runs)
    assert runs["staff/4/0/6"].kind_from_part == "brass"
    assert E.run_unison_family(runs["staff/4/0/6"]) == E.FAMILY_WIND
    assert runs["staff/4/0/5"].kind_from_part is None       # slot 5 holds a horn read in bass clef
    assert E.run_unison_family(runs["staff/4/0/5"]) == E.FAMILY_UNKNOWN


def test_the_control_can_fail_without_the_slot_rows_nothing_connects(monkeypatch):
    monkeypatch.setenv(E.STAFF_KIND_FROM_ITS_PART_ENV, "1")
    monkeypatch.setenv("OMR_ONE_READER_OF_THE_PART", "0")      # 2.530 (default ON) also connects a kind; this test pins 2.521 alone
    with open(FX) as f:
        rows = [r for r in json.load(f)["litolff"] if r["quantity"] != "slot_index"]
    rec = E.Record({"record": {"observations": [], "verdicts": rows, "abstentions": []}})
    runs = _runs(rec)
    E._connect_unnamed_staff_kind(rec, runs)
    assert all(r.kind_from_part is None for r in runs.values())
