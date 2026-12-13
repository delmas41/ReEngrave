"""ROADMAP 2.458 -- a tremolo slash is bound to the note its stem belongs to and written as `<tremolo type="single">N</tremolo>` (STAGED ADJUDICATE + EXPORT,
flag `OMR_SLASH_TREMOLO_ON_ITS_NOTE`, default ON since 2026-12-12).

Real rows (CLAUDE rule 7): `fixtures/tremolo_note_2_458_litolff_p2.json` is the 20261210-night record's page-2 rows of Litolff 984073 in the window of bars 45-48,
Violin II and Viola -- the seven half-note double stops with one slash on the stem that Sean's 2.448 bar truth names (`data/hand-truth/bars/imslp984073/2.json`, on
`claude/bar-truth-2448-e2cf67`); the page reader claimed six of the seven slashes (Viola 47's was never claimed). `fixtures/tremolo_note_2_458_brahms_p0.json`: Brahms
317803 p0, the slashes Sean labelled `tremolo1` with their owning head, and the one claim on a hollow head with its tie leaving it (no slash on the print).
"""
from __future__ import annotations

import json
import pathlib
import types

import pytest

from tools.omr.staged import tremolo_note as TN

FX = pathlib.Path(__file__).resolve().parent / "fixtures"


def _load(name):
    fx = json.loads((FX / name).read_text())
    return fx["slashes"], {int(k): v for k, v in fx["strokes"].items()}, fx["heads"], fx


def _usable(fx):
    refused = set(fx.get("refused_night") or ())          # the night's own `notehead_is_not_a_notehead` refusals
    return lambda k: k not in refused


def test_flag_is_on_by_default(monkeypatch):
    monkeypatch.delenv(TN.ENV, raising=False)
    assert TN.enabled()
    monkeypatch.setenv(TN.ENV, "0")
    assert not TN.enabled()


def test_litolff_p2_slashed_half_notes_bind_to_their_chord():
    """Sean's bar truth: Vl II 45-47 (Eb4+C5) and Va 45, 46, 48 slashed half notes. Every claimed slash binds to a head ON ITS OWN STEM, below the slash (stem up)."""
    slashes, strokes, heads, fx = _load("tremolo_note_2_458_litolff_p2.json")
    out = TN.bind(slashes, strokes, heads, usable=_usable(fx))
    assert [e["status"] for e in out] == [TN.BOUND] * 6
    assert all(e["strokes"] == 1 for e in out)
    boxes = {k: h["box"] for h in heads for k in h["members"]}
    for e in out:
        area = next(s["area"] for s in slashes if s["id"] in e["slashes"])
        hb = boxes[e["head"]]
        assert hb[1] > area[3]                         # the head stands below the slash: the stem grows up from it
        assert hb[0] - 10 <= (area[0] + area[2]) / 2.0 <= hb[2] + 10      # on the slash's own stem, not a neighbour's
    # the head at the stem's end (the chord's lowest, the stem grows up from it)
    assert {e["head"] for e in out} == {"glyph/2/1/8/11/0", "glyph/2/1/8/12/0", "glyph/2/1/8/13/3", "glyph/2/1/10/11/2", "glyph/2/1/9/14/2",
                                        "glyph/2/1/9/12/0"}


def test_a_refused_head_is_never_a_candidate():
    slashes, strokes, heads, _fx = _load("tremolo_note_2_458_litolff_p2.json")
    out = TN.bind(slashes, strokes, heads, usable=lambda k: False)
    assert {e["status"] for e in out} == {TN.WHY_REFUSED}
    assert all(e["head"] is None for e in out)


def test_two_slashes_on_one_stem_are_two_strokes():
    """Two claims crossing one stem (the second a copy of the first, one space lower) are ONE tremolo of two strokes, never two tremolos."""
    slashes, strokes, heads, _fx = _load("tremolo_note_2_458_litolff_p2.json")
    s0 = slashes[0]
    twin = dict(s0, id="obs:twin", area=[s0["area"][0], s0["area"][1] + 16, s0["area"][2], s0["area"][3] + 16])
    out = TN.bind([s0, twin], strokes, heads)
    assert len(out) == 1 and out[0]["strokes"] == 2 and out[0]["status"] == TN.BOUND


def test_brahms_p0_sean_labelled_slashes_bind_and_the_tie_claim_does_not():
    """Sean's p0 labels: each `tremolo1` names the head it belongs to (`ref`); the claim on the hollow head with its tie leaving it is no slash -- its ink touches the
    head, so it binds nothing (the never-case)."""
    slashes, strokes, heads, fx = _load("tremolo_note_2_458_brahms_p0.json")
    out = TN.bind(slashes, strokes, heads, usable=_usable(fx))
    assert sum(e["status"] == TN.BOUND for e in out) == 16           # Sean's 15 claimed labels + staff 4 bar 1 (a slash by our look he did not box)
    by_id = {s["id"]: s for s in slashes}
    false_ids = set(fx["not_a_slash"])
    truth = fx["truth_heads"]                     # slash claim id -> Sean's head box (page px) on that stem
    boxes = {k: h["box"] for h in heads for k in h["members"]}
    for e in out:
        ids = set(e["slashes"])
        if ids & false_ids:
            assert e["status"] != TN.BOUND, e
            continue
        assert e["status"] == TN.BOUND, (e, [by_id[i]["area"] for i in ids])
        if not ids & set(truth):
            continue
        tb = next(truth[i] for i in ids if i in truth)
        hb = boxes[e["head"]]
        ix = min(hb[2], tb[2]) - max(hb[0], tb[0])
        iy = min(hb[3], tb[3]) - max(hb[1], tb[1])
        assert ix > 0 and iy > 0, (e["head"], hb, tb)          # the bound head IS the head Sean named


def test_plan_writes_once_per_stem_end_head_first():
    d = {"stems": [{"status": TN.BOUND, "head": "glyph/1/0/0/0/2", "heads": ["glyph/1/0/0/0/1", "glyph/1/0/0/0/2"], "strokes": 2},
                   {"status": TN.WHY_HEAD, "head": None, "heads": [], "strokes": 1}]}
    assert TN.plan_of([d]) == [(["glyph/1/0/0/0/2", "glyph/1/0/0/0/1"], 2)]


class _Rec:
    def __init__(self, verdicts):
        self._v = verdicts

    def verdicts_of(self, q):
        return [v for v in self._v if v["quantity"] == q]

    def verdict(self, q, sub):
        vs = [v for v in self._v if v["quantity"] == q and v["subject"] == sub]
        return vs[-1] if vs else None


def _runs(keys):
    cell = types.SimpleNamespace(detections=[{"category": "notehead", "glyph": k} for k in keys])
    return {"r": types.SimpleNamespace(cells={0: cell})}


def test_export_writes_the_tremolo_on_the_bound_note_only_with_the_flag(monkeypatch):
    """Fails OFF / passes ON: the bound head carries `<tremolo type="single">1</tremolo>`; with the flag off nothing is placed (the file as before)."""
    from tools.omr.staged import export as E
    from tools.omr import export as LEG
    from tools.omr.staged.record import Q
    v = {"quantity": Q.TREMOLO_BINDING, "subject": "page/2", "outcome": "decided", "value": {"stems": 1, "bound": 1},
         "detail": {"stems": [{"status": TN.BOUND, "head": "glyph/2/1/8/11/0", "heads": ["glyph/2/1/8/11/0"], "strokes": 1}]}}
    monkeypatch.setenv(TN.ENV, "0")
    runs = _runs(["glyph/2/1/8/11/0", "glyph/2/1/8/11/1"])
    assert E._place_slash_tremolos(_Rec([v]), runs) == {}
    head = runs["r"].cells[0].detections[0]
    assert LEG._mxl_ornament_elements(E._head_ornaments(head)) == []
    monkeypatch.setenv(TN.ENV, "1")
    got = E._place_slash_tremolos(_Rec([v]), runs)
    assert got == {"bound": 1, "attached": 1}
    assert LEG._mxl_ornament_elements(E._head_ornaments(head)) == ['<tremolo type="single">1</tremolo>']
    assert E._head_ornaments(runs["r"].cells[0].detections[1]) == []          # the chord's other head carries nothing


def test_export_counts_a_bound_note_that_was_never_written(monkeypatch):
    from tools.omr.staged import export as E
    from tools.omr.staged.record import Q
    monkeypatch.setenv(TN.ENV, "1")
    v = {"quantity": Q.TREMOLO_BINDING, "subject": "page/2", "outcome": "decided", "value": {},
         "detail": {"stems": [{"status": TN.BOUND, "head": "glyph/2/1/8/11/0", "heads": ["glyph/2/1/8/11/0"], "strokes": 1}]}}
    assert E._place_slash_tremolos(_Rec([v]), _runs(["glyph/2/1/8/12/0"])) == {"bound": 1, "head_not_written": 1}


def test_brahms_p11_a_count_the_reader_did_not_see_all_of_is_not_written(monkeypatch):
    """THE COUNT (real rows, Brahms p11): the stem at x~3600 prints two slashes and the page reader claimed one; the second's ink is on the stem, unheld. The count
    is not told: nothing is written for it. Without the rule the same rows write ONE (the control fails), and a stem with both slashes claimed binds TWO."""
    slashes, strokes, heads, fx = _load("tremolo_note_2_458_brahms_p11.json")
    out = TN.bind(slashes, strokes, heads, usable=_usable(fx))
    by = {s["id"]: s for s in slashes}

    def at(entries, x):
        return next(e for e in entries if any(abs(by[i]["area"][0] - x) < 20 for i in e["slashes"]))
    assert at(out, 3591)["status"] == TN.WHY_COUNT
    two = at(out, 4133)
    assert two["status"] == TN.BOUND and two["strokes"] == 2
    monkeypatch.setattr(TN, "unclaimed_twins", lambda *a, **k: [])
    blind = TN.bind(slashes, strokes, heads, usable=_usable(fx))
    assert at(blind, 3591)["status"] == TN.BOUND and at(blind, 3591)["strokes"] == 1
