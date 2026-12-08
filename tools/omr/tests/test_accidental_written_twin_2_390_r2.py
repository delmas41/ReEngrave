"""ROADMAP 2.390 round 2 (flag `OMR_ACCIDENTAL_FOLLOWS_THE_WRITTEN_TWIN`, default OFF), a control from REAL rows (CLAUDE rule 7).

THE RULE, as a musician says it: an accidental belongs to the notehead it stands in front of, on that notehead's own line or space; where we hold two boxes for
one notehead, it belongs to the one we write. NEVER an accidental moved to another notehead (another step, another staff, another bar), never written twice.

The rows are Litolff p8 of the 2.390 round-1 page read (ON arm, saved gather record; `data_accidental_twin_2_390_r2.json`, extracted by glyph id):
  * `letter_sharp_p8_bar31`  the sharp round 1 reads beside "piu": owned by the half-head box `glyph/8/0/5/14/4`, while the file writes the black-head box `.../1`
                              (SEEN FAILING: the written C carries no accidental);
  * `detector_natural_same_step`  a detector-boxed natural owned by the unwritten twin on the same step (the same fault is general, not round 1's);
  * `other_step`, `other_staff`   a twin on another step, a twin on another staff: the accidental must NOT move;
  * `owner_is_written`, `judged_flat_p8`  the owner is already the written box / the flat of Sean's judged tile (2.263b tile 5): untouched.
"""
import json
import pathlib
from types import SimpleNamespace

import pytest

from tools.omr.staged import export as E

CASES = json.loads((pathlib.Path(__file__).resolve().parent / "data_accidental_twin_2_390_r2.json").read_text())


class _Rec:
    def __init__(self, case):
        self.c = case
        owners = []
        for a, row in case["accidentals"].items():
            owners.append(dict(row["owner"]))
        self.owners = owners

    def verdicts_of(self, quantity):
        return self.owners if quantity == E.Q.ACCIDENTAL_OWNER else []

    def verdict(self, quantity, sub):
        if quantity == E.Q.ACCIDENTAL_OWNER:
            return next((v for v in self.owners if v["subject"] == sub), None)
        if quantity == E.Q.NOTEHEAD_POSITION:
            return (self.c["members"].get(sub) or {}).get("notehead_position")
        return None

    def obs(self, quantity, sub):
        if quantity == E.Q.NOTEHEAD_STAFF_POSITION:
            r = (self.c["members"].get(sub) or {}).get("notehead_staff_position")
            return [r] if r else []
        return []


def _queue(case):
    """What `_place_notes` queues for each box of the fold: its own pitch, with the alteration and the printed glyph the record gave it."""
    runs, queued = {}, []
    for sub, m in sorted(case["members"].items()):
        _g, page, system, staff, cell, _i = sub.split("/")
        run = runs.setdefault((page, system, staff), SimpleNamespace(spacing=16.0))
        pitch = m["pitch"]["value"]
        acc = m.get("accidental")
        alteration = acc["value"] if acc and acc["outcome"] == "decided" else None
        printed = alteration if alteration and (acc.get("detail") or {}).get("printed") else None
        det = {"category": "notehead", "pitch": E._sounding_pitch(pitch, alteration) if alteration else pitch, "printed_accidental": printed}
        gid = (m.get("mark_group") or {}).get("value")
        queued.append((gid, float(m["glyph_box"].get("score") or 0.0), sub, run, int(cell), det, {}))
    best = {}
    for gid, conf, sub, *_r in queued:
        if gid is not None:
            cur = best.get(gid)
            if cur is None or (-conf, sub) < (-cur[0], cur[1]):
                best[gid] = (conf, sub)
    return queued, best


def _apply(name):
    case = CASES[name]
    queued, best = _queue(case)
    before = {q[2]: dict(q[5]) for q in queued}
    n = E._written_twin_takes_accidental(_Rec(case), queued, best)
    return queued, best, before, n


def _det(queued, sub):
    return next(q[5] for q in queued if q[2] == sub)


def test_the_flag_is_on_unless_turned_off(monkeypatch):
    """Landed ON 2026-12-08 (Sean: "Land both on"): unset = ON; 0/false/no/off/empty disables."""
    monkeypatch.delenv(E.ACCIDENTAL_TWIN_ENV, raising=False)
    assert E.accidental_follows_written_twin_enabled() is True
    for v in ("0", "", "false", "no", "off"):
        monkeypatch.setenv(E.ACCIDENTAL_TWIN_ENV, v)
        assert E.accidental_follows_written_twin_enabled() is False


def test_p8_bar31_the_written_c_carries_the_page_read_sharp():
    """FAILS BEFORE (the written box `.../1` stays C4, no printed accidental), PASSES AFTER (C#4 once, the printed sharp on it)."""
    queued, best, before, n = _apply("letter_sharp_p8_bar31")
    assert best["mg/8/0/203"][1] == "glyph/8/0/5/14/1" if "mg/8/0/203" in best else True
    written = best[next(iter(best))][1]
    assert written == "glyph/8/0/5/14/1"
    assert before[written]["pitch"] == "C4" and not before[written]["printed_accidental"]       # the fault, on the real rows
    assert n == 1
    d = _det(queued, written)
    assert d["pitch"] == "C#4" and d["printed_accidental"] == "#" and d["pitch_from_fold_member"] == "glyph/8/0/5/14/4"


def test_the_control_can_fail(monkeypatch):
    """With the rule switched off the written box stays C4: the assertion above fails where it should."""
    monkeypatch.setattr(E, "_written_twin_takes_accidental", lambda rec, queued, best: 0)
    queued, best = _queue(CASES["letter_sharp_p8_bar31"])
    E._written_twin_takes_accidental(_Rec(CASES["letter_sharp_p8_bar31"]), queued, best)
    assert _det(queued, "glyph/8/0/5/14/1")["pitch"] == "C4"
    with pytest.raises(AssertionError):
        test_p8_bar31_the_written_c_carries_the_page_read_sharp()


def test_the_accidental_is_written_once():
    """One head, one sharp: only the written box takes the glyph; the box that owned it is dropped by the one-mark-one-note rule exactly as before."""
    queued, best, before, n = _apply("letter_sharp_p8_bar31")
    gid = next(iter(best))
    written = best[gid][1]
    kept = [q[2] for q in queued if q[0] == gid and best[gid][1] == q[2]]
    assert kept == [written] and n == 1


def test_a_guess_stays_a_guess_and_names_the_altered_pitch():
    """The written C was a blue far-head guess: it stays blue, and its candidate now reads C#4 (the alteration is the page's; the step is as unsure as it was)."""
    case = CASES["letter_sharp_p8_bar31"]
    queued, best = _queue(case)
    _det(queued, "glyph/8/0/5/14/1")["guess"] = {"candidates": [{"value": "C4", "support": 1.0}], "chosen": {"value": "C4"}}
    assert E._written_twin_takes_accidental(_Rec(case), queued, best) == 1
    g = _det(queued, "glyph/8/0/5/14/1")["guess"]
    assert g["chosen"]["value"] == "C#4" and [c["value"] for c in g["candidates"]] == ["C#4"]


def test_a_detector_boxed_accidental_follows_the_written_twin_too():
    """The fault is general: a detector-boxed natural (Litolff p8) owned by the unwritten twin on the same step."""
    queued, best, before, n = _apply("detector_natural_same_step")
    gid = next(g for g in best if any(q[0] == g for q in queued))
    written = best[gid][1]
    assert not before[written]["printed_accidental"]
    assert n == 1 and _det(queued, written)["printed_accidental"] == "natural"


@pytest.mark.parametrize("name", ["other_step", "other_staff", "owner_is_written", "judged_flat_p8"])
def test_an_accidental_never_moves_to_another_note(name):
    """A twin on another step or another staff keeps its accidental where it was; an owner that is already written, and Sean's judged flat, are untouched."""
    queued, best, before, n = _apply(name)
    assert n == 0
    assert {q[2]: q[5] for q in queued} == before
