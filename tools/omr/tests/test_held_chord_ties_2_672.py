"""ROADMAP 2.672 -- a held two-note chord on one stem is tied on both notes or on neither (switch `OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH`, built
OFF). STAGED ADJUDICATE `adjudicators/held_chord_ties.adjudicate_held_chord_tie` and EXPORT `export._held_chord_tie_pairs`.

Every case is REAL: the GATHER rows and the verdicts the decision reads, cut from the saved records of the fresh-1225 reads (Litolff f013,
f0259, f078 against the CARRIED truth, not approved by Sean; Brahms br014) by the lane's `fixture.py` -- the cells of the two chords and the
cells between, the staff's rest boxes, the page's arc binding cut to those cells. Each never has a case where it is the ONE never that stops
the rule, and a test that the rule fires there once that never is taken out (so the test fails if the never is removed).
"""
from __future__ import annotations

import copy
import json
import os
import pathlib

import pytest

from tools.omr.staged import adjudicate as A
from tools.omr.staged import held_chord_ties as H
from tools.omr.staged.adjudicators import held_chord_ties as HA
from tools.omr.staged.record import Candidate, Log, Outcome, Q, Subject, Verdict, is_row_id

FIX = pathlib.Path(__file__).parent / "fixtures" / "held_chord_ties_2_672.json"
CASES = json.loads(FIX.read_text())


def _remap(x, m):
    if isinstance(x, str):
        return m.get(x, x) if is_row_id(x) else x
    if isinstance(x, dict):
        return {_remap(k, m): _remap(v, m) for k, v in x.items()}
    if isinstance(x, list):
        return [_remap(v, m) for v in x]
    return x


def _log_of(case):
    log = Log()
    idm = {}
    for r in sorted(case["rows"], key=lambda r: int(r["id"].split(":")[-1])):
        sub = Subject.from_key(r["subject"])
        det = _remap(r["detail"], idm)
        if r["kind"] == "obs":
            new = log.observe(sub, r["quantity"], _remap(r["value"], idm), reader=r["reader"], frame=r["frame"], **det)
        else:
            new = log.abstain(sub, r["quantity"], reader=r["reader"], frame=r["frame"], reason=r["reason"], **det)
        idm[r["id"]] = new.id
    log.freeze()
    for v in case["verdicts"]:
        log.record(Verdict(id=log._next_id("vrd"), subject=Subject.from_key(v["subject"]), quantity=v["quantity"],
                           outcome=Outcome(v["outcome"]), value=_remap(v["value"], idm), decider=v["decider"], reason=v["reason"],
                           candidates=tuple(Candidate(value=_remap(c[0], idm), support=c[1]) for c in v["candidates"]),
                           detail=_remap(v["detail"], idm)))
    return log


def _entry(name):
    case = CASES[name]
    A._ensure_decisions()
    log = _log_of(case)
    v = A.adjudicate_one(log, A.REGISTRY[Q.HELD_CHORD_TIE], Subject.from_key("page/%d" % case["page"]))
    for e in (v.detail or {}).get("ties") or ():
        if e["witness"]["start"] == case["witness"]:
            return e, v
    raise AssertionError("witness %s not in the verdict" % case["witness"])


def _case_by_never(never):
    names = [n for n, c in CASES.items() if c["expect"]["fails"] == [never]]
    assert names, "no real case stopped by %s alone" % never
    return names[0]


# ----------------------------------------------------------------------------------------------------------------------------------------
# the switch

def test_switch_is_on_unset_and_a_deny_list(monkeypatch):
    """Landed ON 2026-12-26 (landing run 10): unset and empty are ON; only 0, false, no, off turn it OFF."""
    monkeypatch.delenv(H.ENV, raising=False)
    assert H.enabled()
    for v in ("", "1", "true", "yes", "on", "ON", "2"):
        monkeypatch.setenv(H.ENV, v)
        assert H.enabled()
    for v in ("0", "false", "no", "off", " OFF "):
        monkeypatch.setenv(H.ENV, v)
        assert not H.enabled()


def test_unset_files_nothing(monkeypatch):
    """OFF (the switch at 0; landed ON, so unset is no longer OFF), ADJUDICATE's run skips the quantity: no verdict at all (byte-identical record)."""
    monkeypatch.setenv(H.ENV, "0")
    case = CASES[next(iter(CASES))]
    log = _log_of(case)
    A.run(log, order=(Q.HELD_CHORD_TIE,))
    assert log.verdict(Q.HELD_CHORD_TIE, Subject.from_key("page/%d" % case["page"])) is None


# ----------------------------------------------------------------------------------------------------------------------------------------
# the lost ties it reads (his truth), from the saved rows

@pytest.mark.parametrize("name", sorted(n for n, c in CASES.items() if c["expect"]["status"] == H.GUESSED))
def test_lost_tie_on_a_held_chord_is_guessed(monkeypatch, name):
    monkeypatch.setenv(H.ENV, "1")
    e, v = _entry(name)
    exp = CASES[name]["expect"]
    assert e["status"] == H.GUESSED and e["fails"] == []
    assert (e["start"], e["stop"]) == (exp["start"], exp["stop"])
    assert v.reason == "held_chord_ties_guessed"
    # the stem join of both chords was read, ink first: each mate's evidence says how
    hows = {m["how"] for side in ("first", "second") for m in e["stem"][side].values() if m.get("one_stem")}
    assert hows <= {"ink", "box"} and hows


# ----------------------------------------------------------------------------------------------------------------------------------------
# each never, on a real chord. Where a real chord is stopped by that never alone it is tested as it stands; every never is also tested on
# Sean's lost Viola 231 tie (Litolff p7, a chord the rule reads) with ONE value of the saved record changed so that the never holds -- the
# rule must then refuse with that never, so each test fails if its never is removed.

VIOLA = "viola_231_litolff"
VIOLA_S2, VIOLA_T2 = "glyph/7/1/8/3/1", "glyph/7/1/8/4/3"      # the mate tie the rule adds (D3 into D3)


def _entry_of(case):
    A._ensure_decisions()
    log = _log_of(case)
    v = A.adjudicate_one(log, A.REGISTRY[Q.HELD_CHORD_TIE], Subject.from_key("page/%d" % case["page"]))
    return next(e for e in (v.detail or {}).get("ties") or () if e["witness"]["start"] == case["witness"])


def _viola(change):
    case = copy.deepcopy(CASES[VIOLA])
    change(case)
    return _entry_of(case)


def _binding(case):
    return next(v for v in case["verdicts"] if v["quantity"] == Q.PAGE_ARC_BINDING)


def _witness_run(case):
    return next(r for r in _binding(case)["detail"]["runs"] if str(r.get("start")) == case["witness"])


def test_viola_231_unchanged_is_guessed(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")
    e = _viola(lambda c: None)
    assert e["status"] == H.GUESSED and (e["start"], e["stop"]) == (VIOLA_S2, VIOLA_T2)


@pytest.mark.parametrize("word", ["kind_follows_guessed_head", "open_end_guessed", "ink_judged_guessed", "kind_unread"])
def test_never_from_a_guessed_or_unread_tie(monkeypatch, word):
    monkeypatch.setenv(H.ENV, "1")
    e = _viola(lambda c: _witness_run(c).__setitem__(word, {"why": "test"}))
    assert e["status"] == "witness_tie_not_plain"


def test_never_from_a_slur(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")
    case = copy.deepcopy(CASES[VIOLA])
    _witness_run(case)["kind"] = "slur"
    A._ensure_decisions()
    v = A.adjudicate_one(_log_of(case), A.REGISTRY[Q.HELD_CHORD_TIE], Subject.from_key("page/7"))
    assert not any(t["witness"]["start"] == case["witness"] and t["status"] == H.GUESSED for t in v.detail["ties"])


def test_never_where_the_ink_cannot_tell_the_stem_real(monkeypatch):
    """Litolff p7 (cut as `second_chord_two_stems` when an ink refusal still counted as two stems): the stem-ink reader REFUSES at a head of
    the second chord; that is "cannot tell", so the rule refuses -- and does not take the box's "one stem" instead."""
    monkeypatch.setenv(H.ENV, "1")
    e = _entry_of(CASES["second_chord_two_stems"])
    assert e["fails"] == ["second_chord_stem_not_read"]
    assert any(m.get("why") == "ink_refuses" for m in e["stem"]["second"].values())


def test_never_on_two_stems_viola(monkeypatch):
    """The viola's second chord read on two stems: the mate's stem stroke is another stroke, as the ink would read two stems."""
    monkeypatch.setenv(H.ENV, "1")
    real = HA._Page.one_stem

    def two(self, a, b):
        same, ev_ = real(self, a, b)
        if {a.subject.to_key(), b.subject.to_key()} & {VIOLA_T2}:
            return False, dict(ev_, how="ink")
        return same, ev_
    monkeypatch.setattr(HA._Page, "one_stem", two)
    e = _entry_of(CASES[VIOLA])
    assert e["status"] == "second_chord_two_stems"


def test_never_on_a_stemless_chord(monkeypatch):
    """A whole-note chord has no stem: the mate with no stem (box and ink both) is not on the witness's stem."""
    monkeypatch.setenv(H.ENV, "1")

    def stemless(c):      # the first chord printed as whole notes: no stem by the box, no stroke in the cell's ink
        for v in c["verdicts"]:
            if v["quantity"] == Q.HEAD_STEM and v["subject"].startswith("glyph/7/1/8/3/"):
                v.update(outcome="abstained", value=None, reason="no_stem")
        c["rows"] = [r for r in c["rows"] if not (r["quantity"] == Q.STROKE and r["subject"].startswith("glyph/7/1/8/3/"))]
    e = _viola(stemless)
    assert e["status"] != H.GUESSED and e["status"].startswith("first_chord_")


def test_never_across_a_rest_between(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")

    def rest(c):
        r = copy.deepcopy(next(r for r in c["rows"] if r["quantity"] == Q.GLYPH_BOX and r["detail"].get("category") == "rest"))
        r["id"] = "obs:999999"
        r["subject"] = "glyph/7/1/8/3/99"
        r["detail"]["bbox_page_px"] = [1620.0, 5950.0, 1660.0, 5970.0]      # between the two chords (x 1597 .. 1687)
        c["rows"].append(r)
    e = _viola(rest)
    assert e["status"] == "something_stands_between"
    assert any(b.startswith("rest@") for b in e["between"])


def test_never_across_a_note_between(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")

    def note(c):
        src = [r for r in c["rows"] if r["subject"] == VIOLA_S2 and r["quantity"] == Q.GLYPH_BOX][0]
        r = copy.deepcopy(src)
        r["id"] = "obs:999998"
        r["subject"] = "glyph/7/1/8/3/98"
        r["detail"]["bbox_page_px"] = [1620.0, 6002.0, 1668.0, 6046.0]
        c["rows"].append(r)
    # the gap between these two chords is under two head widths, so the inserted head would also be looked at as a stem mate; keep the
    # mates the real record has so that only "what stands between" sees it
    real = HA._mates
    monkeypatch.setattr(HA, "_mates", lambda P, row: [m for m in real(P, row) if m.subject.to_key() != "glyph/7/1/8/3/98"])
    e = _viola(note)
    assert e["status"] == "something_stands_between"


def test_never_onto_a_note_already_tied_real(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")
    e = _entry_of(CASES["other_note_already_tied"])
    assert e["fails"] == ["the_other_note_already_tied"]


def test_never_onto_a_note_already_tied_viola(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")

    def tied(c):
        c["verdicts"].append({"subject": VIOLA_S2, "quantity": Q.TIE_PAIR, "outcome": "decided", "value": {"start": VIOLA_S2, "stop": "glyph/7/1/8/4/0"},
                              "decider": "test", "reason": "test", "candidates": [], "detail": {}})
    e = _viola(tied)
    assert e["status"] == "the_other_note_already_tied"


def test_never_where_the_second_note_prints_its_own_sign(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")

    def sign(c):
        c["verdicts"].append({"subject": "glyph/7/1/8/4/97", "quantity": Q.ACCIDENTAL_OWNER, "outcome": "decided", "value": VIOLA_T2,
                              "decider": "test", "reason": "test", "candidates": [], "detail": {}})
    e = _viola(sign)
    assert e["status"] == "second_note_prints_its_own_sign"


def test_never_where_the_two_chords_are_not_the_same_lines_or_spaces_real(monkeypatch):
    """Flute 244 (Litolff p7): the first chord's other head is boxed twice and reads two places (-1 and 1), the second chord's reads 0 --
    no one shared line or space, so nothing is written."""
    monkeypatch.setenv(H.ENV, "1")
    e = _entry_of(CASES["flute_244_two_places"])
    assert e["fails"] == ["not_the_same_two_lines_or_spaces"]


def test_never_where_the_two_chords_are_not_the_same_lines_or_spaces_viola(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")
    real = HA._Page.place

    def place(self, row):
        p = real(self, row)
        return (p[0] + 1, p[1]) if row.subject.to_key() == VIOLA_T2 and p[0] is not None else p
    monkeypatch.setattr(HA._Page, "place", place)
    e = _entry_of(CASES[VIOLA])
    assert e["status"] == "not_the_same_two_lines_or_spaces"


def test_never_on_a_unison(monkeypatch):
    """One head with two stems (a unison of two players) is not a two-note chord on one stem."""
    monkeypatch.setenv(H.ENV, "1")
    real = HA._Page.place
    case = CASES[VIOLA]

    def place(self, row):
        p = real(self, row)
        if row.subject.to_key() in (VIOLA_S2, VIOLA_T2):
            return real(self, self.row_of(case["witness"]))
        return p
    monkeypatch.setattr(HA._Page, "place", place)
    monkeypatch.setattr(HA._Page, "same_head", lambda self, a, b: a.subject == b.subject)
    e = _entry_of(case)
    # the mate that reads the witness's own line or space is not taken as a second head at all
    assert e["status"] != H.GUESSED and VIOLA_S2 not in e["stem"]["first"]


def test_never_on_a_place_only_guessed(monkeypatch):
    monkeypatch.setenv(H.ENV, "1")
    from tools.omr.staged.adjudicators import ownership as OW
    real = OW._guessed_steps
    monkeypatch.setattr(OW, "_guessed_steps", lambda ev, row: [1, 2] if row.subject.to_key() == VIOLA_T2 else real(ev, row))
    e = _entry_of(CASES[VIOLA])
    assert e["status"] == "a_place_not_read"


# ----------------------------------------------------------------------------------------------------------------------------------------
# pure pieces

def test_plain_tie_refuses_every_guess_word():
    base = {"status": "written", "kind": "tie", "start": "glyph/0/0/0/1/1", "stop": "glyph/0/0/0/2/1"}
    assert H.plain_tie(base)
    for k in ("kind_follows_guessed_head", "open_end_guessed", "ink_judged_guessed", "kind_unread"):
        assert not H.plain_tie(dict(base, **{k: {"x": 1}}))
    assert not H.plain_tie(dict(base, kind="slur"))
    assert not H.plain_tie(dict(base, status="abstained"))
    assert not H.plain_tie(dict(base, stop=base["start"]))


def test_entry_pair_only_for_a_guessed_entry():
    assert H.entry_pair({"status": H.GUESSED, "start": "a", "stop": "b"}) == ("a", "b")
    assert H.entry_pair({"status": "something_stands_between", "start": "a", "stop": "b"}) is None


# ----------------------------------------------------------------------------------------------------------------------------------------
# EXPORT: the one reader, never a pitch changed

class _Rec:
    def __init__(self, hct, pitches, pairs=True):
        self._v = {Q.HELD_CHORD_TIE: hct, Q.TIE_PAIR: ([{"subject": "glyph/0/0/0/9/9", "outcome": "decided", "value": {}}] if pairs else [])}
        self._p = pitches

    def verdicts_of(self, q):
        return self._v.get(q, [])

    def verdict(self, q, sub):
        return next((v for v in self._v.get(q, []) if v["subject"] == sub), None)

    def value(self, q, sub):
        return self._p.get(sub)


def test_export_writes_only_where_the_two_notes_are_one_pitch(monkeypatch):
    from tools.omr.staged import export as E
    monkeypatch.setenv(H.ENV, "1")
    hct = [{"subject": "page/0", "detail": {"ties": [{"status": H.GUESSED, "start": "a", "stop": "b", "witness": {}},
                                                      {"status": H.GUESSED, "start": "c", "stop": "d", "witness": {}},
                                                      {"status": "two_stems", "start": "e", "stop": "f"}]}}]
    got = E._held_chord_tie_pairs(_Rec(hct, {"a": "C5", "b": "C5", "c": "F#4", "d": "F4"}))
    assert [(k, w) for k, _e, w in got] == [(("a", "b"), ""), (("c", "d"), "held_chord_tie_pitches_differ")]
    got = E._held_chord_tie_pairs(_Rec(hct, {"a": "C5", "b": "C5"}, pairs=False))
    assert got[0][2] == "held_chord_tie_no_record_pairing"
    monkeypatch.setenv(H.ENV, "0")
    assert E._held_chord_tie_pairs(_Rec(hct, {"a": "C5", "b": "C5"})) == []


def test_the_blue_reason_word_is_ours_not_a_word_of_his():
    """The guess's reason word written beside the blue tie is OUR word: the bar-truth scorer counts it as neither right, wrong nor extra
    (the first judged replay scored it six times as an extra word of his, p2 Oboes 44, p9 Flute 251, Bassoon 259, Oboe 270, p10 Flute 292-293)."""
    from tools.omr.staged import bar_truth as BT
    assert H.WORD in BT.OUR_BLUE_REASON_WORDS
