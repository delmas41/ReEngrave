"""ROADMAP 2.770 -- the deciding stage made faster: the same answers, and each test fails on a planted error.

STAGED ADJUDICATE, speed only. Three places keep or skip something: `Evidence.correlated_groups` holds each row against the
clusters already found instead of against every other row; a `Subject` keeps its key; a vocabulary keeps its members.
"""
from __future__ import annotations

import dataclasses
import random
from unittest import mock

import pytest

from tools.omr.staged import adjudicate as A
from tools.omr.staged import record as R
from tools.omr.staged.record import ABSTAIN, Kind, Log, Outcome, Q, READERS, Subject, Verdict

SUB = Subject(Kind.STAFF, page=0, system=0, staff=0)


def brute(log, ids):
    """The definition, spelled out: components of the `_one_signal` graph over every pair, groups of two or more."""
    rows = [log.row(i) for i in dict.fromkeys(ids)]
    parent = {r.id: r.id for r in rows}

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x

    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if isinstance(a, R.Observation) and isinstance(b, R.Observation):
                same = (a.reader, a.frame, a.quantity) == (b.reader, b.frame, b.quantity)
            else:
                same = bool((log.closure(a.id) & log.closure(b.id)) - {a.id, b.id})
            if same and find(a.id) != find(b.id):
                parent[find(b.id)] = find(a.id)
    groups = {}
    for r in rows:
        groups.setdefault(find(r.id), []).append(r.id)
    return tuple(frozenset(g) for g in groups.values() if len(g) > 1)


def random_log(seed):
    """Observations (some resting on earlier rows), verdicts citing earlier rows, in random order (an abstention has no ancestry: none enters a
    decision's `_seen`)."""
    rng = random.Random(seed)
    log, ids = Log(), []
    for n in range(rng.randint(2, 26)):
        kind = rng.choice(("obs", "obs", "obs", "vrd", "vrd"))
        sub = Subject(Kind.GLYPH, page=0, system=0, staff=0, cell=0, glyph=n)
        cited = tuple(rng.sample(ids, min(len(ids), rng.choice((0, 0, 1, 1, 2, 3)))))
        if kind == "obs":
            row = log.observe(sub, rng.choice((Q.CLEF_GLYPH, Q.CLEF_SEED)), "v",
                              reader=rng.choice((READERS.DETECTOR, READERS.DOSSIER)),
                              frame="cell:%d" % rng.randint(0, 3),
                              derived_from=cited if rng.random() < 0.3 else ())
        else:
            row = log.record(Verdict(id=log._next_id("vrd"), subject=sub, quantity=Q.CLEF, outcome=Outcome.DECIDED,
                                     value="x", decider="d", reason="r", considered=cited, basis=cited))
        ids.append(row.id)
    seen = [rng.choice(ids) for _ in range(rng.randint(1, 2 * len(ids)))]
    return log, seen


def grouped(log, seen):
    ev = A.Evidence.__new__(A.Evidence)
    ev.log, ev._seen = log, list(seen)
    return ev.correlated_groups()


def disagreements():
    out = []
    for seed in range(600):
        log, seen = random_log(seed)
        got, want = grouped(log, seen), brute(log, seen)
        # the record writes each group sorted, in this order
        if [sorted(g) for g in got] != [sorted(g) for g in want]:
            out.append(seed)
    return out


def test_groups_are_the_definition_on_600_logs():
    assert disagreements() == []


def test_every_pair_is_answered_as_the_definition_answers_it():
    """`_one_signal` answers from the rows two rest on directly where it can; the whole ancestry says the same."""
    for seed in range(200):
        log, seen = random_log(seed)
        rows = [log.row(i) for i in dict.fromkeys(seen)]
        for a in rows:
            for b in rows:
                if a is b or (isinstance(a, R.Observation) and isinstance(b, R.Observation)):
                    continue
                want = bool((log.closure(a.id) & log.closure(b.id)) - {a.id, b.id})
                assert A._one_signal(log, a, b) is want, (seed, a.id, b.id)


@pytest.mark.parametrize("planted", [
    # a row's direct rows kept by what it decides, not by the row: two different rows get one answer
    lambda self, row: self._direct_cache.setdefault(row.quantity, frozenset(self._edges(row))),
    # "both rest on something" taken for "on the same thing"
    lambda self, row: frozenset({"any"}) if self._edges(row) else frozenset(),
])
def test_a_planted_direct_rows_error_is_caught(planted):
    with mock.patch.object(Log, "direct", planted):
        assert disagreements() != []


def test_the_cases_are_not_trivial():
    sizes = [brute(*random_log(s)) for s in range(600)]
    assert sum(1 for g in sizes if len(g) >= 2) > 50       # several groups at once
    assert sum(1 for g in sizes if any(len(x) > 4 for x in g)) > 50


def test_a_planted_pair_rule_is_caught():
    """Compares what two rows rest on DIRECTLY instead of their whole ancestry."""
    def planted(log, a, b):
        return bool(set(getattr(a, "basis", ())) & set(getattr(b, "basis", ())))

    with mock.patch.object(A, "_one_signal", planted):
        assert disagreements() != []


def test_a_planted_bucket_key_missing_one_input_is_caught():
    """The crop left out of the (reader, crop, quantity) key: two crops' readings become one signal."""
    real = Log.row

    def planted(self, row_id):
        row = real(self, row_id)
        return dataclasses.replace(row, frame="any") if isinstance(row, R.Observation) else row

    wrong = []
    for seed in range(600):
        log, seen = random_log(seed)
        want = [sorted(g) for g in brute(log, seen)]
        with mock.patch.object(Log, "row", planted):
            if [sorted(g) for g in grouped(log, seen)] != want:
                wrong.append(seed)
    assert wrong


def test_a_planted_first_match_only_is_caught():
    """A row that belongs to two clusters is joined to the first only."""
    real, matched = A._one_signal, set()

    def planted(log, a, b):        # `b` is the row being placed
        if (id(log), b.id) in matched or not real(log, a, b):
            return False
        matched.add((id(log), b.id))
        return True

    logs = []                       # kept alive, so that id(log) is not used twice
    wrong = []
    for seed in range(600):
        log, seen = random_log(seed)
        logs.append(log)
        with mock.patch.object(A, "_one_signal", planted):
            if [sorted(g) for g in grouped(log, seen)] != [sorted(g) for g in brute(log, seen)]:
                wrong.append(seed)
    assert wrong


def test_a_planted_skipping_of_derived_readings_is_caught():
    real = A._one_signal

    def planted(log, a, b):
        return not isinstance(b, R.Observation) and real(log, a, b)

    with mock.patch.object(A, "_one_signal", planted):
        assert disagreements() != []


# ── the kept subject key ───────────────────────────────────────────────────

def _subjects():
    base = dict(page=1, system=2, staff=3, cell=4, glyph=5)
    out = [Subject(Kind.GLYPH, **base)]
    for name in base:
        out.append(Subject(Kind.GLYPH, **{**base, name: base[name] + 10}))
    out += [Subject(Kind.CELL, page=1, system=2, staff=3, cell=4), Subject(Kind.STAFF, page=1, system=2, staff=3),
            Subject(Kind.PAGE, page=1), Subject(Kind.DOCUMENT)]
    return out


def _keys_right(subjects):
    return all(Subject.from_key(s.to_key()) == s for s in subjects + subjects)


def test_a_kept_key_is_the_subjects_own():
    assert _keys_right(_subjects())
    a, b = Subject(Kind.PAGE, page=1), Subject(Kind.PAGE, page=1)
    a.to_key()
    assert a == b and hash(a) == hash(b) and repr(a) == repr(b) and not a < b and not b < a


def test_a_planted_key_missing_one_part_is_caught():
    kept = {}

    def planted(self):      # keyed without the glyph
        k = (self.kind, self.page, self.system, self.staff, self.cell)
        if k not in kept:
            kept[k] = "/".join([self.kind.value] + [str(getattr(self, n)) for n in R._KIND_FIELDS[:R._KIND_DEPTH[self.kind]]])
        return kept[k]

    with mock.patch.object(Subject, "to_key", planted):
        assert not _keys_right(_subjects())


# ── the kept vocabulary ────────────────────────────────────────────────────

def _vocabularies_stay_apart():
    for cls, other in ((Q, ABSTAIN), (ABSTAIN, Q), (READERS, Q)):
        cls.check(sorted(cls.all())[0], "x")
        foreign = sorted(other.all() - cls.all())[0]
        try:
            cls.check(foreign, "x")
        except ValueError:
            continue
        return False
    return True


def test_a_kept_vocabulary_is_its_own_class():
    assert _vocabularies_stay_apart()
    with pytest.raises(ValueError):
        Q.check("no_such_quantity", "quantity")


def test_a_member_added_later_is_known():
    Q.check(Q.CLEF, "quantity")
    with mock.patch.object(Q, "ADDED_FOR_2770", "added_for_2770", create=True):
        assert Q.check("added_for_2770", "quantity") == "added_for_2770"


def test_a_planted_vocabulary_kept_without_its_class_is_caught():
    kept = set()

    def planted(cls, value, what):
        kept.update(cls.all())
        if value not in kept:
            raise ValueError(value)
        return value

    with mock.patch.object(R._Vocab, "check", classmethod(planted)):
        assert not _vocabularies_stay_apart()


# ── the kept answer of a wider `rows` query ────────────────────────────────

def _rows_follow_the_log():
    log = Log()
    cell = Subject(Kind.CELL, page=0, system=0, staff=0, cell=0)
    head = Subject(Kind.GLYPH, page=0, system=0, staff=0, cell=0, glyph=1)

    def add(sub):
        return log.observe(sub, Q.CLEF_GLYPH, "v", reader=READERS.DETECTOR, frame="page").id

    def ask(sub, scope):
        return [r.id for r in log.rows(Q.CLEF_GLYPH, sub, scope=scope)]

    a, b = add(cell), add(head)
    got = [ask(cell, R.Scope.SELF_AND_DESCENDANTS), ask(head, R.Scope.SELF_AND_ANCESTORS), ask(cell, R.Scope.EXACT),
           ask(cell, R.Scope.SELF_AND_ANCESTORS)]
    want = [[a, b], [b, a], [a], [a]]
    c = add(head)                 # a row filed after the question was first asked
    got += [ask(cell, R.Scope.SELF_AND_DESCENDANTS), ask(head, R.Scope.SELF_AND_ANCESTORS)]
    want += [[a, b, c], [b, c, a]]
    return got == want


def test_rows_of_a_wider_scope_follow_the_log():
    assert _rows_follow_the_log()


@pytest.mark.parametrize("left_out", ["scope", "count"])
def test_a_planted_kept_answer_missing_one_part_is_caught(left_out):
    real, kept = Log.rows, {}

    def planted(self, quantity, subject, *, scope=R.Scope.EXACT):
        key = (quantity, subject.to_key()) + (() if left_out == "scope" else (scope,))
        if left_out != "count":
            key += (self._quantity_version.get(quantity, 0),)
        if key not in kept:
            kept[key] = tuple(self._obs[i] for i in self._ids(quantity, subject, scope) if i in self._obs)
        return kept[key]

    assert Log.rows is real
    with mock.patch.object(Log, "rows", planted):
        assert not _rows_follow_the_log()


def test_rows_of_a_quantity_are_all_rows_filtered():
    for seed in range(50):
        log, _ = random_log(seed)
        wanted = (Q.CLEF, Q.CLEF_SEED)
        assert sorted(r.id for r in log.rows_of(wanted)) == sorted(r.id for r in log.all_rows() if r.quantity in wanted)
