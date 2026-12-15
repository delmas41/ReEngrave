"""ROADMAP 2.547 -- THE READERS 2.530 LEFT: the range check (`ownership._range_veto` -> `adjudicate_glyph_owner`) and EVALUATE `name_part` ask the
staff's PART (`staff_family.name_backed_part_*`), three flags, each default OFF (`SF.RANGE_HELD_ENV`, `SF.NAME_FROM_PART_ENV`, `SF.CLEF_HELD_ENV`). The clef reader's instrument term is NOT
connected (Step 0: no verdict's outcome changes; benchmarks/three-readers-of-the-part-2547-2026-12/FINDINGS.md).

Controls are REAL rows (CLAUDE rule 7): `fixtures/three_readers_of_the_part_2547.json`, cut by `make_fixture.py` from the Mozart 40 (Baerenreiter)
and Tchaikovsky 4 (Jurgenson) whole-movement records. Mozart p1/0/0 is the Flute slot (printed on p0 only; every later staff `full_lineup`); the head
`glyph/1/0/0/6/13` is the lower staff's head the Flute cell was cut around (print: a half note on a ledger line two staves down). Each control can
fail both ways: an in-range head on the same staff, a non-head, and a part decided by `family_block` all stand."""
import json
import os
from types import SimpleNamespace

import pytest

from tools.omr.staged import consequences as C
from tools.omr.staged import staff_family as SF
from tools.omr.staged.adjudicators import ownership as OW
from tools.omr.staged.record import Kind, Outcome, Q, Scope, Subject

FX = json.load(open(os.path.join(os.path.dirname(__file__), "fixtures", "three_readers_of_the_part_2547.json")))
G = FX["glyphs"]


class _Ev:
    """The `Evidence` queries `_range_veto` makes, over real rows."""

    def __init__(self, subject, doc):
        self.subject = subject
        self._v = {}
        for r in doc["verdicts"]:
            self._v[(r["quantity"], r["subject"])] = SimpleNamespace(
                id=r["id"], subject=Subject.from_key(r["subject"]), outcome=SimpleNamespace(value=r["outcome"]), value=r["value"], reason=r.get("reason"))
        self._obs = [o for o in doc["obs"]]

    def verdict(self, q, *, subject=None):
        return self._v.get((q, (subject or self.subject).to_key()))

    def verdicts(self, q, *, scope=None, subject=None):
        return tuple(v for (qq, _k), v in sorted(self._v.items()) if qq == q)

    def rows(self, q, *, subject=None, scope=None):
        return tuple(SimpleNamespace(id=o["id"], value=o["value"], detail=o["detail"]) for o in self._obs
                     if o["quantity"] == q and o["subject"] == self.subject.to_key())


def _band(ev, cand):
    return next(r for r in ev.rows(Q.GLYPH_BAND_DISTANCE) if r.detail.get("candidate") == cand)


def _veto(doc, glyph, cand):
    ev = _Ev(Subject.from_key(glyph), doc)
    return OW._range_veto(ev, cand, _band(ev, cand))


ALL = (SF.RANGE_HELD_ENV, SF.NAME_FROM_PART_ENV, SF.CLEF_HELD_ENV)


def _only(monkeypatch, *flags):
    monkeypatch.setenv(SF.ONE_READER_ENV, "1")
    for f in ALL:
        monkeypatch.setenv(f, "1" if f in flags else "0")


@pytest.fixture
def on(monkeypatch):
    """All three on (today's old flag ON); the per-reader tests below pin each flag alone."""
    _only(monkeypatch, *ALL)


@pytest.fixture
def range_on(monkeypatch):
    _only(monkeypatch, SF.RANGE_HELD_ENV)


@pytest.fixture
def name_on(monkeypatch):
    _only(monkeypatch, SF.NAME_FROM_PART_ENV)


@pytest.fixture
def clef_on(monkeypatch):
    _only(monkeypatch, SF.CLEF_HELD_ENV)


PREDICATES = (SF.range_held_enabled, SF.name_from_part_enabled, SF.clef_held_enabled)


def test_the_range_check_and_the_part_name_default_on_the_clef_one_off(monkeypatch):
    """Landed 2026-12-15: the first two are deny-list (unset = ON); the clef reader stays default OFF."""
    for f in ALL:
        monkeypatch.delenv(f, raising=False)
    monkeypatch.setenv(SF.ONE_READER_ENV, "1")
    assert [p() for p in PREDICATES] == [True, True, False]
    for f in (SF.RANGE_HELD_ENV, SF.NAME_FROM_PART_ENV):
        for off in ("0", "", "false", "no", "off"):
            monkeypatch.setenv(f, off)
            assert [p() for p in PREDICATES][ALL.index(f)] is False
        monkeypatch.delenv(f)


def test_each_needs_the_one_reader_too(monkeypatch):
    monkeypatch.setenv(SF.ONE_READER_ENV, "0")
    for f in ALL:
        monkeypatch.setenv(f, "1")
    assert [p() for p in PREDICATES] == [False, False, False]


def test_each_flag_turns_on_only_its_own_predicate(monkeypatch):
    for f, p in zip(ALL, PREDICATES):
        _only(monkeypatch, f)
        assert [q() for q in PREDICATES] == [q is p for q in PREDICATES]


# ---------------- the gate: a part counts only where its slot rests on a name or a lineup carried from one ----------------
@pytest.mark.parametrize("reason,gives", [("full_lineup", True), ("named", True), ("paired_by_name", True), ("paired_by_crook", True),
                                          ("family_block", False), ("forced_by_constraints", False), (None, False),
                                          ("a_condensed_violoncello_e_basso_staff_takes_the_cello_slot", False)])
def test_slot_reason_gate(reason, gives):
    part = SF.part_of(None, "treble", 0, [("staff/0/0/0", "Flute", "treble")])
    assert part["name"] == "Flute"
    assert bool(SF.name_backed(part, reason)["name"]) is gives


def test_a_clef_that_differs_gives_no_name_even_on_a_lineup():
    part = SF.part_of(None, "bass", 0, [("staff/0/0/0", "Flute", "treble")])
    assert SF.name_backed(part, "full_lineup")["name"] is None


def test_own_name_is_never_overruled():
    assert SF.name_backed(SF.part_of("Oboe", "treble", 0, [("staff/0/0/0", "Flute", "treble")]), "full_lineup")["name"] is None


# ---------------- the range reader, REAL Mozart rows ----------------
def test_real_head_far_below_its_flute_gets_the_parts_term(range_on):
    t = _veto(FX["mozart"], G["mozart_head_far_below_its_flute"], "staff/1/0/0")
    assert t is not None and t.name == OW.RANGE_IMPOSSIBLE_BY_PART and t.weight == 0.0


def test_flag_off_the_staff_has_no_instrument(monkeypatch):
    _only(monkeypatch, SF.NAME_FROM_PART_ENV, SF.CLEF_HELD_ENV)       # the other two on: this reader still stands down
    assert _veto(FX["mozart"], G["mozart_head_far_below_its_flute"], "staff/1/0/0") is None


def test_control_a_real_head_in_range_is_left_alone(range_on):
    assert _veto(FX["mozart"], G["mozart_head_in_flute_range"], "staff/1/0/0") is None


def test_control_a_real_non_head_is_left_alone(range_on):
    assert _veto(FX["mozart"], G["mozart_nonhead_out_of_range"], "staff/1/0/0") is None


def test_control_a_part_decided_by_family_block_is_not_asked(range_on):
    """Tchaikovsky 137/0/1: the head is out of its part's range (Step 0 'all' arm) but the staff's slot is `family_block`: no veto."""
    g = G["tch_head_part_by_family_block"]
    ev = _Ev(Subject.from_key(g), FX["tchaikovsky"])
    cand = next(r.detail["candidate"] for r in ev.rows(Q.GLYPH_BAND_DISTANCE))
    assert ev.verdict(Q.SLOT_INDEX, subject=Subject.from_key(cand)).reason == "family_block"
    assert OW._range_veto(ev, cand, _band(ev, cand)) is None


def test_a_staff_with_its_own_instrument_keeps_the_old_veto(range_on):
    doc = FX["mozart"]
    named = next(r for r in doc["verdicts"] if r["quantity"] == "instrument" and r["outcome"] == "decided" and isinstance(r["value"], dict))
    ev = _Ev(Subject.from_key(G["mozart_head_far_below_its_flute"]), doc)
    row = _band(ev, "staff/1/0/0")
    # the same staff, handed an instrument of its own: the old term (weight -6), never the part's
    ev._v[(Q.INSTRUMENT, "staff/1/0/0")] = SimpleNamespace(id="vrd:x", subject=Subject.from_key("staff/1/0/0"), outcome=SimpleNamespace(value="decided"),
                                                           value=dict(named["value"], written_range=[59, 96], unpitched=False), reason="label")
    t = OW._range_veto(ev, "staff/1/0/0", row)
    assert t.name == "range_impossible" and t.weight == OW.W_RANGE_IMPOSSIBLE


def test_the_new_reason_is_held_out_and_declared():
    assert "range_impossible_by_part" in OW.OWNER_NOT_READ_REASONS
    from tools.omr.staged.adjudicate import REGISTRY
    assert "range_impossible_by_part" in REGISTRY[Q.GLYPH_OWNER].reasons


# ---------------- EVALUATE name_part, REAL Mozart rows ----------------
class _Log:
    def __init__(self, doc):
        self._v = {}
        for r in doc["verdicts"]:
            self._v[(r["quantity"], r["subject"])] = SimpleNamespace(
                id=r["id"], subject=Subject.from_key(r["subject"]), outcome=Outcome(r["outcome"]), value=r["value"], reason=r.get("reason"))
        self.recorded = []
        self._n = 0

    def verdict(self, q, subject):
        return self._v.get((q, subject.to_key()))

    def verdicts(self, q, subject, scope=None):
        return tuple(v for (qq, _k), v in sorted(self._v.items()) if qq == q)

    def _next_id(self, p):
        self._n += 1
        return "%s:t%d" % (p, self._n)

    def record(self, v):
        self.recorded.append(v)
        return v


def _nameless_staff(log):
    for (q, k), v in sorted(log._v.items()):
        if q == Q.INSTRUMENT and v.outcome is not Outcome.DECIDED and k.startswith("staff/1/0/"):
            sv = log.verdict(Q.SLOT_INDEX, v.subject)
            if sv is not None and sv.outcome is Outcome.DECIDED and sv.reason == "full_lineup":
                return v
    raise AssertionError("no real nameless full_lineup staff on Mozart p1")


def test_name_part_gives_a_nameless_staff_its_parts_name(name_on):
    log = _Log(FX["mozart"])
    inst = _nameless_staff(log)
    out = C.name_part(log, inst.subject, inst)
    assert len(out) == 1 and out[0].quantity == Q.PART_NAME and out[0].reason == "from_part" and out[0].value
    # the name is the one every named staff of that slot carries
    slot = log.verdict(Q.SLOT_INDEX, inst.subject).value
    names = {v.value["name"] for (q, _k), v in log._v.items() if q == Q.INSTRUMENT and isinstance(v.value, dict)
             and getattr(log.verdict(Q.SLOT_INDEX, v.subject), "value", None) == slot}
    assert {out[0].value} == names


def test_name_part_flag_off_writes_nothing_for_a_nameless_staff(monkeypatch):
    _only(monkeypatch, SF.RANGE_HELD_ENV, SF.CLEF_HELD_ENV)
    log = _Log(FX["mozart"])
    inst = _nameless_staff(log)
    assert C.name_part(log, inst.subject, inst) == []


def test_name_part_a_named_staff_is_unchanged_either_way(monkeypatch):
    log = _Log(FX["mozart"])
    named = next(v for (q, _k), v in sorted(log._v.items()) if q == Q.INSTRUMENT and v.outcome is Outcome.DECIDED and isinstance(v.value, dict))
    for flag in (False, True):
        _only(monkeypatch, *((SF.NAME_FROM_PART_ENV,) if flag else ()))
        out = C.name_part(log, named.subject, named)
        assert len(out) == 1 and out[0].value == named.value["name"] and out[0].reason == "from_instrument"


def test_name_part_control_a_part_by_family_block_gets_no_name(name_on):
    log = _Log(FX["tchaikovsky"])
    fb = next(v for (q, _k), v in sorted(log._v.items()) if q == Q.INSTRUMENT and v.outcome is not Outcome.DECIDED
              and getattr(log.verdict(Q.SLOT_INDEX, v.subject), "reason", None) == "family_block")
    assert C.name_part(log, fb.subject, fb) == []


# ---------------- the clef: an instrument may CONTRADICT a read clef, never supply one (2.547 / 2.548), REAL rows ----------------
from tools.omr.staged.adjudicators import clef as CL
from tools.omr.staged.adjudicate import Candidate, Term


def _held(doc, staff, clef, terms=None):
    ev = _Ev(Subject.from_key(staff), doc)
    terms = terms if terms is not None else [Term("clef_column", 4.5, ("obs:1",))]
    return CL._held_by_instrument(ev, clef, {clef: terms}, [Candidate(value=clef, support=4.5)], ev.verdict(Q.SLOT_INDEX))


def test_real_mozart_viola_read_bass_is_held_out_with_its_candidates(clef_on):
    """Mozart p0/1/7: the viola slot (named on p0, this system `full_lineup`), read BASS on an alto clef (2.548: wrong on the print)."""
    r = _held(FX["mozart"], "staff/0/1/7", "bass")
    assert r is not None and r.reason == "clef_outside_its_instrument" and r.value is None
    assert {c.value for c in r.candidates} == {"bass", "alto", "treble"}
    assert r.detail["instrument"] == "Viola" and r.detail["instrument_from"] == "lineup"


def test_flag_off_the_reading_stands(monkeypatch):
    _only(monkeypatch, SF.RANGE_HELD_ENV, SF.NAME_FROM_PART_ENV)
    assert _held(FX["mozart"], "staff/0/1/7", "bass") is None


def test_control_the_same_staff_read_alto_stands(clef_on):
    assert _held(FX["mozart"], "staff/0/1/7", "alto") is None


def test_control_a_clef_in_the_set_stands_even_if_unusual(clef_on):
    assert _held(FX["mozart"], "staff/0/1/7", "treble") is None      # a viola may print treble


def test_control_a_human_reading_stands(clef_on):
    assert _held(FX["mozart"], "staff/0/1/7", "bass", [Term("human_clef_position", 5.0, ("obs:h",))]) is None


def test_control_a_part_decided_by_family_block_never_holds_a_clef(clef_on):
    """Tchaikovsky 137/0/2: a viola slot placed by `family_block`, decided bass on an alto clef (2.548: wrong, count/position part): not asked."""
    doc = FX["tchaikovsky"]
    ev = _Ev(Subject.from_key("staff/137/0/2"), doc)
    assert ev.verdict(Q.SLOT_INDEX, subject=ev.subject).reason == "family_block"
    assert _held(doc, "staff/137/0/2", "bass") is None


def test_the_tuning_table_is_the_instruments_set():
    assert SF.clef_set_of("Cello") == ("bass", "tenor", "treble") and SF.clef_set_of("Bassoon") == ("bass", "tenor")
    assert SF.clef_set_of("Percussion") is None


# ---------------- one flag alone moves only its own reader ----------------
def test_only_the_range_flag_moves_the_range_reader(range_on):
    assert _veto(FX["mozart"], G["mozart_head_far_below_its_flute"], "staff/1/0/0") is not None
    log = _Log(FX["mozart"]); inst = _nameless_staff(log)
    assert C.name_part(log, inst.subject, inst) == []
    assert _held(FX["mozart"], "staff/0/1/7", "bass") is None


def test_only_the_name_flag_moves_name_part(name_on):
    log = _Log(FX["mozart"]); inst = _nameless_staff(log)
    assert len(C.name_part(log, inst.subject, inst)) == 1
    assert _veto(FX["mozart"], G["mozart_head_far_below_its_flute"], "staff/1/0/0") is None
    assert _held(FX["mozart"], "staff/0/1/7", "bass") is None


def test_only_the_clef_flag_moves_the_clef_reader(clef_on):
    assert _held(FX["mozart"], "staff/0/1/7", "bass") is not None
    log = _Log(FX["mozart"]); inst = _nameless_staff(log)
    assert C.name_part(log, inst.subject, inst) == []
    assert _veto(FX["mozart"], G["mozart_head_far_below_its_flute"], "staff/1/0/0") is None
