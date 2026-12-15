"""ROADMAP 2.530 -- ONE READER OF A STAFF'S PART (flag `OMR_ONE_READER_OF_THE_PART`, default ON). STAGED ADJUDICATE + EXPORT:
`staff_family.part_of` / `part_mates_on_evidence`, read by `structure.adjudicate_group_symbol` (`_group_symbol_by_part`), `header._concert`
(`_transposition_of_part`: `adjudicate_system_key`'s witness and `_system_checked`), `text._staff_family`, and EXPORT
`_connect_unnamed_staff_kind` -> `run_unison_family` (`_x_placed_streams`, `_tag_wind_voice_cells`).

Controls are REAL rows (CLAUDE rule 7), never drawings:
  * `fixtures/one_reader_of_the_part_2_530.json`: Mozart 40 (Baerenreiter) whole-movement record of 2026-12-14 -- system p0/0 prints the
    names (Flauto, Obo1, Fagotti, two Corni, Violino II, Viola, Violoncello e Basso; Violino I is not read); p0/1 and p3/0 print none, every
    staff's slot DECIDED `full_lineup`; p0/1/7 is the viola slot read in BASS clef (our misread: the part's named staff reads alto).
  * `fixtures/staff_kind_from_part_2_521.json` (2.521's cut of the 12-13 night records): the Litolff cello slot in tenor clef (p4/0/9), the
    Brahms (C) horn whose slot also holds a horn read in bass clef (4/0/5).
"""
import json
import os
from types import SimpleNamespace

import pytest

from tools.omr.staged import export as E
from tools.omr.staged import staff_family as SF
from tools.omr.staged.adjudicators import header as H
from tools.omr.staged.adjudicators import structure as ST
from tools.omr.staged.adjudicators import text as TX
from tools.omr.staged.record import Kind, Q, Subject

HERE = os.path.dirname(__file__)
MOZ = os.path.join(HERE, "fixtures", "one_reader_of_the_part_2_530.json")
FX21 = os.path.join(HERE, "fixtures", "staff_kind_from_part_2_521.json")


class _Ev:
    """The four `Evidence` queries the part reader and its consumers make, over real rows (a verdict row -> an object with `subject`,
    `outcome`, `value`, `id`, as `Log` hands them in)."""

    def __init__(self, subject, verdicts, labels=()):
        self.subject = subject
        self._v = {}
        for r in verdicts:
            self._v[(r["quantity"], r["subject"])] = SimpleNamespace(
                id=r["id"], subject=Subject.from_key(r["subject"]), outcome=SimpleNamespace(value=r["outcome"]), value=r["value"])
        self._labels = {}
        for r in labels:
            self._labels.setdefault(r["subject"], []).append(SimpleNamespace(id=r["id"], value=r["value"]))

    def verdict(self, q, *, subject=None):
        return self._v.get((q, (subject or self.subject).to_key()))

    def verdicts(self, q, *, scope=None, subject=None):
        return tuple(v for (qq, _k), v in sorted(self._v.items()) if qq == q)

    def rows(self, q, *, scope=None, subject=None):
        assert q == Q.MARGIN_LABEL
        return tuple(self._labels.get((subject or self.subject).to_key(), ()))

    def subjects(self, kind):
        return tuple(sorted({v.subject for v in self._v.values() if v.subject.kind is kind}))


def _moz():
    with open(MOZ) as f:
        d = json.load(f)
    return d["verdicts"], d["margin_labels"]


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(SF.ONE_READER_ENV, "1")


@pytest.fixture
def off(monkeypatch):
    monkeypatch.setenv(SF.ONE_READER_ENV, "0")


def _staff(key):
    return Subject.from_key(key)


def test_default_is_on(monkeypatch):
    monkeypatch.delenv(SF.ONE_READER_ENV, raising=False)
    assert SF.one_reader_enabled() is True


def test_part_of_own_name_wins_and_never_from_position_alone():
    assert SF.part_of("Oboe", "treble", 1, [("x", "Flute", "treble")])["family"] == SF.WOODWIND      # own name, whatever the slot says
    assert SF.part_of(None, "treble", None, [("x", "Flute", "treble")])["family"] == SF.UNKNOWN      # no decided slot: nothing
    assert SF.part_of(None, "treble", 3, [])["why"] == "no_named_staff_in_its_part"
    assert SF.part_of(None, "treble", 3, [("a", "Flute", "treble"), ("b", "Violin", "treble")])["family"] == SF.UNKNOWN
    assert SF.part_of(None, "bass", 9, [("a", "Timpani", "bass")])["why"] == "part_kind_gives_nothing"


def test_mozart_unnamed_staves_read_their_part_name_only_in_its_clef(on):
    verdicts, labels = _moz()
    ev = _Ev(_staff("system/3/0"), verdicts, labels)
    flute = SF.part_of(*SF.part_mates_on_evidence(ev, _staff("staff/3/0/0")))
    assert (flute["family"], flute["name"], flute["clef_agrees"]) == (SF.WOODWIND, "Flute", True)
    # the viola slot read in BASS clef on p0/1 (the part's named staff reads alto): the KIND, never the name
    viola = SF.part_of(*SF.part_mates_on_evidence(ev, _staff("staff/0/1/7")))
    assert (viola["family"], viola["name"], viola["why"]) == (SF.STRINGS, None, "clef_differs_from_its_part")
    # Violino I: its slot has no named staff (the label was not read) -> nothing
    assert SF.part_of(*SF.part_mates_on_evidence(ev, _staff("staff/3/0/5")))["family"] == SF.UNKNOWN


def test_group_symbol_off_abstains_on_a_system_that_prints_no_name(off):
    verdicts, labels = _moz()
    ev = _Ev(_staff("system/3/0"), verdicts, labels)
    assert ST._group_symbol_by_part(ev) is None


def test_group_symbol_on_brackets_a_system_whose_parts_are_strings_and_winds(on):
    verdicts, labels = _moz()
    ev = _Ev(_staff("system/3/0"), verdicts, labels)
    r = ST._group_symbol_by_part(ev)
    assert r.value == "bracket" and r.reason == "bracket_by_part"
    assert len(r.detail["kinds_by_part"]) == 8          # Violino I gives nothing


def test_group_symbol_a_harp_part_leaves_the_system_undecided(on):
    verdicts, labels = _moz()
    verdicts = [dict(v, value=dict(v["value"], name="Harp")) if v["subject"] == "staff/0/0/7" and v["quantity"] == "instrument" else v
                for v in verdicts]
    r = ST._group_symbol_by_part(_Ev(_staff("system/3/0"), verdicts, labels))
    assert r.value is None and r.reason == "part_not_a_kind_we_give"


def test_system_key_witness_takes_the_parts_transposition_only_in_its_clef(on):
    verdicts, labels = _moz()
    ev = _Ev(_staff("system/3/0"), verdicts, labels)
    assert H._concert(ev, _staff("staff/3/0/0"), -2) == (-2, "Flute")           # Flauto on p0, offset 0
    assert H._concert(ev, _staff("staff/3/0/3"), 0) == (None, "Horn")            # a horn part: never a witness about the key
    assert H._concert(ev, _staff("staff/0/1/7"), -2) == (None, None)             # viola read in bass: no transposition
    assert H._concert(ev, _staff("staff/0/0/0"), -2) == (-2, "Flute")            # its own label, as before


def test_system_key_witness_off_is_the_old_answer(off):
    verdicts, labels = _moz()
    ev = _Ev(_staff("system/3/0"), verdicts, labels)
    assert H._concert(ev, _staff("staff/3/0/0"), -2) == (None, None)


def test_the_control_can_fail_without_the_slot_rows_no_staff_reads_a_part(on):
    verdicts, labels = _moz()
    verdicts = [v for v in verdicts if v["quantity"] != "slot_index"]
    ev = _Ev(_staff("system/3/0"), verdicts, labels)
    assert ST._group_symbol_by_part(ev) is None
    assert H._concert(ev, _staff("staff/3/0/0"), -2) == (None, None)


def test_direction_family_reads_the_part(on):
    verdicts, labels = _moz()
    ev = _Ev(_staff("cell/3/0/7/4"), verdicts, labels)
    assert TX._staff_family_by_part(ev, _staff("staff/3/0/7")) == "string"
    assert TX._staff_family_by_part(ev, _staff("staff/3/0/1")) == "woodwind"
    assert TX._staff_family_by_part(ev, _staff("staff/3/0/5")) is None


def _record(plate):
    with open(FX21) as f:
        rows = json.load(f)[plate]
    return E.Record({"record": {"observations": [], "verdicts": rows, "abstentions": []}})


def _runs(rec):
    runs = {}
    for k in sorted({v["subject"] for v in rec.verdicts}):
        _, p, s, st = k.split("/")
        r = E.StaffRun(key=k, page=int(p), system=int(s), staff=int(st))
        name = rec.value(E.Q.PART_NAME, k)
        r.name = name if isinstance(name, str) else None
        runs[k] = r
    return runs


def test_export_kind_across_a_differing_clef_never_a_name(on, monkeypatch):
    monkeypatch.delenv(E.STAFF_KIND_FROM_ITS_PART_ENV, raising=False)
    rec = _record("brahms")
    runs = _runs(rec)
    E._connect_unnamed_staff_kind(rec, runs)
    assert runs["staff/4/0/5"].kind_from_part == "brass"          # 2.521's clef guard held it out; a horn read in bass clef is a horn
    assert runs["staff/4/0/5"].name is None
    assert E.run_unison_family(runs["staff/4/0/5"]) == E.FAMILY_WIND
    rec = _record("litolff")
    runs = _runs(rec)
    E._connect_unnamed_staff_kind(rec, runs)
    assert E.run_unison_family(runs["staff/4/0/9"]) == E.FAMILY_STRING   # the cello slot in tenor clef
    assert E.run_unison_family(runs["staff/1/0/0"]) == E.FAMILY_WIND     # own name


def test_export_off_sets_nothing(off, monkeypatch):
    monkeypatch.delenv(E.STAFF_KIND_FROM_ITS_PART_ENV, raising=False)
    rec = _record("brahms")
    runs = _runs(rec)
    E._connect_unnamed_staff_kind(rec, runs)
    assert all(r.kind_from_part is None for r in runs.values())
