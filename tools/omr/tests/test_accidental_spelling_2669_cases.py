"""ROADMAP 2.669 -- rules 1 (`OMR_SIGNED_SPELLING_FIRST`) and 2 (`OMR_OTHER_STAFF_SIGN`) on REAL judged cases (CLAUDE.md [2.7]).

The rows are cut from the case book v1 (`python3 -m tools.omr.staged.case_book fixture`): real saved GATHER rows of the 2026-12-25 gathers
(`fresh-1225`, tree 9cf6723b0), the union of each named case's slice, full-size Litolff (imslp575951) and Brahms (imslp317803). Every bar
here is one Sean answered (the truth pages); the expected spellings are HIS notes, the "unset" spellings are what the tree writes today.

  fixtures/accidental_spelling_2669_f013.json.gz    Litolff pp 1, 3: Oboes 21, Viola 84, Clarinet 101, Clarinets 18, Violin 101
  fixtures/accidental_spelling_2669_f0259.json.gz   Litolff pp 5, 9: Clarinet 149, 155, 296, 302
  fixtures/accidental_spelling_2669_f078.json.gz    Litolff p 7:     Clarinet 223, Oboe 231, Violin 229, Bassoon 221
  fixtures/accidental_spelling_2669_br014.json.gz   Brahms p 1:      Horn 8, Violin 9

A spelling is written as the case book writes it: letter, alteration (-1 flat, 1 sharp, none natural), octave ("B-14" is B-flat 4, "C14"
C-sharp 4); with the flag for blue.

THE CONTROL CAN FAIL: run this file with `ACC2669_FORCE_UNSET=1` and the ON arm is decided with every switch unset -- every "reads" test
fails (seen 2026-12-27: 14 failed, the 14 "reads" tests; 42 passed ON). Each case decides its slice twice (about 20 s and 1.5 GB each): slow tier.
"""
from __future__ import annotations

import gzip
import json
import os
import pathlib

import pytest

from tools.omr.staged import case_book as CB

pytestmark = pytest.mark.slow

FIX = pathlib.Path(__file__).resolve().parent / "fixtures"
SWITCHES = ("OMR_SIGNED_SPELLING_FIRST", "OMR_OTHER_STAFF_SIGN", "OMR_SIGN_HEIGHT_FROM_INK")
R1 = {"OMR_SIGNED_SPELLING_FIRST": "1"}
R2 = {"OMR_OTHER_STAFF_SIGN": "1"}
BOTH = {"OMR_SIGNED_SPELLING_FIRST": "1", "OMR_OTHER_STAFF_SIGN": "1"}
#: the OLD arm ("unset" in these tests' words: the tree without the lane's rules). Rules 1 and 2 are ON by default since landing run 11
#: (2026-12-27), so leaving a switch out of the environment no longer turns it off.
OFF = {s: "0" for s in SWITCHES}
#: the two later switches (also ON since landing run 11) that now read Violin 101's sign as HIS natural: held off where the case is the flat reading
FLAT_AS_CUT = {"OMR_SIGN_TWO_READINGS": "0", "OMR_FLAT_BOWL_TOO_TALL": "0"}

_FX: dict = {}
_OUT: dict = {}


def _fixture(read: str) -> dict:
    if read not in _FX:
        with gzip.open(FIX / ("accidental_spelling_2669_%s.json.gz" % read), "rt") as fh:
            _FX[read] = json.load(fh)
    return _FX[read]


def _written(case: str, env: dict) -> dict:
    """The bar's written notes {glyph: (spelling, blue)} when its book slice is decided by the real five stages under `env` alone."""
    if os.environ.get("ACC2669_FORCE_UNSET", "").strip() == "1":
        env = {}
    k = (case, json.dumps(env, sort_keys=True))
    if k not in _OUT:
        fx = _fixture(case.split(".")[0])
        key = tuple(fx["cases"][case]["key"])
        saved = {s: os.environ.pop(s, None) for s in (*SWITCHES, *env)}
        try:
            os.environ.update({**OFF, **env})
            sl, _ = CB.slice_rows(fx["record"], key, "book")
            j, xml, _ = CB.decide(sl)
        finally:
            for s in saved:
                os.environ.pop(s, None)
                if saved[s] is not None:
                    os.environ[s] = saved[s]
        _OUT[k] = {g: (w[1], bool(w[3])) for g, w in CB.bar_outcome(j, xml, key)["written"].items() if w[0] == "note"}
    return _OUT[k]


# (case, his note's glyph, what the tree writes unset, what the rule writes: HIS spelling, blue)
READS_RULE_1 = [
    ("f013.p1.s0.st1.c4", "glyph/1/0/1/4/4", ("B-14", True), ("B4", True)),      # Oboes 21: the natural read by its ink, left open
    ("f013.p3.s0.st8.c1", "glyph/3/0/8/1/4", ("A-13", True), ("A3", True)),      # Viola 84 beat 0.5
    ("f013.p3.s0.st8.c1", "glyph/3/0/8/1/2", ("A-13", False), ("A3", True)),     # Viola 84 a later note on the line: plain wrong -> blue his
    ("f013.p3.s1.st2.c3", "glyph/3/1/2/3/7", ("B-14", True), ("B4", True)),      # Clarinet 101 beat 0.5
    ("f013.p3.s1.st2.c3", "glyph/3/1/2/3/6", ("B-14", False), ("B4", True)),     # Clarinet 101 beat 1.5 follows
    ("f078.p7.s0.st2.c17", "glyph/7/0/2/17/5", ("B-14", True), ("B4", True)),    # Clarinet 223
    ("f078.p7.s1.st1.c3", "glyph/7/1/1/3/9", ("A-14", True), ("A4", True)),      # Oboe 231
    ("f078.p7.s1.st6.c1", "glyph/7/1/6/1/1", ("B-14", True), ("B4", True)),      # Violin 229
]
READS_RULE_2 = [
    ("f013.p1.s0.st2.c1", "glyph/1/0/2/1/9", ("C4", False), ("C14", True)),      # Clarinets 18: the bassoon's B natural at the beat
    ("f013.p1.s0.st2.c1", "glyph/1/0/2/1/3", ("C4", True), ("C14", True)),
    ("f0259.p5.s0.st2.c4", "glyph/5/0/2/4/6", ("C5", False), ("C15", True)),     # Clarinet 149
    ("f0259.p9.s1.st2.c8", "glyph/9/1/2/8/9", ("G4", True), ("G14", True)),      # Clarinet 296
    ("f0259.p9.s1.st2.c14", "glyph/9/1/2/14/4", ("C5", False), ("C15", True)),   # Clarinet 302
    ("f078.p7.s0.st3.c15", "glyph/7/0/3/15/5", ("A-14", False), ("A4", True)),   # Bassoon 221
]


@pytest.mark.parametrize("case,glyph,unset,on", READS_RULE_1)
def test_rule_1_reads_his_spelling(case, glyph, unset, on):
    assert _written(case, {})[glyph] == unset, "the tree no longer writes what the case was cut for: re-cut the fixture"
    assert _written(case, R1)[glyph] == on


@pytest.mark.parametrize("case,glyph,unset,on", READS_RULE_2)
def test_rule_2_reads_his_spelling(case, glyph, unset, on):
    assert _written(case, {})[glyph] == unset, "the tree no longer writes what the case was cut for: re-cut the fixture"
    assert _written(case, R2)[glyph] == on


@pytest.mark.parametrize("case,env", [(c, e) for c in sorted({r[0] for r in READS_RULE_1 + READS_RULE_2}) for e in (R1, R2)])
def test_never_a_right_note_moved_never_plain(case, env):
    """Every other note of the bar is written as unset, and nothing either rule writes is plain where unset was not."""
    unset, on = _written(case, {}), _written(case, env)
    targets = {g for c, g, _u, _o in READS_RULE_1 + READS_RULE_2 if c == case}
    assert set(unset) == set(on)
    for g in on:
        if on[g] != unset[g]:
            assert on[g][1], "%s written plain by a rule" % g
            assert g in targets or on[g][0] in {o[0] for c, gg, _u, o in READS_RULE_1 + READS_RULE_2 if c == case}, g


def test_violin_101_a_flat_stays_blue():
    """Litolff p3 Violin 101: his A natural 5, squeezed in a chord, read by the strokes as a flat. No rule of this lane may write it plain."""
    for env in (R1, R2, BOTH):
        w = _written("f013.p3.s1.st7.c3", {**env, **FLAT_AS_CUT})
        assert w["glyph/3/1/7/3/4"] == ("A-15", True) and w["glyph/3/1/7/3/5"] == ("A-15", True)


def test_two_boxed_signs_of_two_kinds_is_neither_witness_nor_target():
    """Litolff p5 Clarinet 155 beat 0: a flat box and a sharp box tied to one head (his G sharp). Rule 2 leaves that head as it is."""
    for env in (R2, BOTH):
        assert _written("f0259.p5.s0.st2.c10", env)["glyph/5/0/2/10/8"] == _written("f0259.p5.s0.st2.c10", {})["glyph/5/0/2/10/8"]


@pytest.mark.parametrize("case", ["br014.p1.s0.st5.c0", "br014.p1.s0.st9.c1"])
def test_brahms_bars_unchanged(case):
    """Brahms p1 Horn 8 (a horn: a transposing staff) and Violin 9 (two sign shapes fit): both rules together change nothing."""
    assert _written(case, BOTH) == _written(case, {})


# ── the two nevers no judged bar shows on its own: one value of a real decided bar moved (as `case_book.plant` does) ──

def _decided_log(case: str):
    from tools.omr.staged.review import rerun as RR
    fx = _fixture(case.split(".")[0])
    sl, _ = CB.slice_rows(fx["record"], tuple(fx["cases"][case]["key"]), "book")
    saved = {s: os.environ.pop(s, None) for s in SWITCHES}
    try:
        os.environ.update(OFF)
        log, _ = RR.rebuild_gather(sl)
        RR.run_stages(log)
    finally:
        for s, v in saved.items():
            os.environ.pop(s, None)
            if v is not None:
                os.environ[s] = v
    return log


class _MovedTransposition:
    """The decided log with ONE staff's `Q.PART_TRANSPOSITION` replaced: dropped (not DECIDED) or with its chromatic step moved."""

    def __init__(self, log, staff, chromatic=None):
        self._log, self._staff, self._chromatic = log, staff, chromatic

    def __getattr__(self, name):
        return getattr(self._log, name)

    def verdicts(self, q, *a, **k):
        from tools.omr.staged.record import Q
        out = self._log.verdicts(q, *a, **k)
        if q is not Q.PART_TRANSPOSITION:
            return out
        res = []
        for v in out:
            if getattr(v.subject, "staff", None) == self._staff:
                if self._chromatic is None:
                    continue
                v = self._moved.setdefault(v.id, _Moved(v, dict(v.value, chromatic=self._chromatic)))
            res.append(v)
        return res

    def verdict(self, q, sub, *a, **k):
        v = self._log.verdict(q, sub, *a, **k)
        from tools.omr.staged.record import Q
        if q is Q.PART_TRANSPOSITION and v is not None and getattr(sub, "staff", None) == self._staff:
            return None if self._chromatic is None else self._moved.setdefault(v.id, _Moved(v, dict(v.value, chromatic=self._chromatic)))
        return v

    @property
    def _moved(self):
        if "_m" not in self.__dict__:
            self.__dict__["_m"] = {}
        return self.__dict__["_m"]


class _Moved:
    def __init__(self, v, value):
        self._v, self.value = v, value

    def __getattr__(self, name):
        return getattr(self._v, name)


def _plan(log, case):
    from tools.omr.staged import other_staff_sign as OS
    from tools.omr.staged import record as R
    key = CB.parse_case_id(case)[1]
    os.environ["OMR_OTHER_STAFF_SIGN"] = "1"
    try:
        return OS.system_plan(log, R.system(key[0], key[1]))
    finally:
        os.environ.pop("OMR_OTHER_STAFF_SIGN", None)


def test_never_a_staff_whose_transposition_is_not_decided():
    """Clarinets 18 (a B-flat clarinet staff): with its part's pitch left undecided, rule 2 plans nothing on that staff."""
    case = "f013.p1.s0.st2.c1"
    log = _decided_log(case)
    assert "glyph/1/0/2/1/9" in _plan(log, case)
    moved = _MovedTransposition(log, staff=2)
    assert not [k for k in _plan(moved, case) if k.startswith("glyph/1/0/2/")]


def test_never_where_the_witnesses_disagree():
    """Clarinet 155 B4 (his B natural): the oboe, flute and bassoon print A natural at that sounding note. Move the bassoon's sounding a
    semitone and the witnesses disagree: rule 2 plans nothing for the note."""
    case = "f0259.p5.s0.st2.c10"
    log = _decided_log(case)
    assert "glyph/5/0/2/10/3" in _plan(log, case)
    moved = _MovedTransposition(log, staff=3, chromatic=-1)
    assert "glyph/5/0/2/10/3" not in _plan(moved, case)
