"""ROADMAP 2.369 -- a tie or slur traced on the page needs no detector box to be written (flag `OMR_ARC_NEEDS_NO_DETECTOR_BOX`, default OFF). STAGED ADJUDICATE.

Controls from REAL judged marks (CLAUDE rule 7): Sean's 48 unwitnessed runs of 2026-11-29 (`out/print/arc-ledger/answers_not_witnessed_{brahms,litolff}.json`,
the two manifests). `data/arc_unwitnessed_2_369.json.gz` holds, per tile, the run's own `Q.PAGE_ARC` row of the 20261127-night record and the binder's
inputs at that run (the staff's heads with ADJUDICATE's `usable`, the unread ink, the facing ends of the staff's other runs, the run's curve detail) and
the page-arc binding entry, all captured from a re-adjudication of the tile's page with the flag ON on this tree (`benchmarks/arc-unwitnessed-2026-11`).

  * the gate: OFF, every one of the 48 is `no_detector_box` (nothing written: the control fails OFF); ON, it reaches the binder;
  * the binder, live, on each tile's real inputs, reproduces the ends captured ON (so the written arcs are this code's, not a copy);
  * Sean's whole arcs the binder writes are written with his kind where the binder decides it (scored in FINDINGS, a wrong kind is a finding);
  * the five not-arcs: listed with what the binder does with them ON (Sean decides; nothing is hidden in blue).
"""
from __future__ import annotations

import functools
import gzip
import json
import os
import pathlib
from unittest import mock

import pytest

from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged.adjudicators import ownership as OW

DATA = pathlib.Path(__file__).parent / "data" / "arc_unwitnessed_2_369.json.gz"


@functools.lru_cache(maxsize=1)
def _fx():
    return json.loads(gzip.decompress(DATA.read_bytes()).decode())


def _tiles():
    return _fx()["tiles"]


class _Row:
    def __init__(self, rid, value, detail):
        self.id, self.value, self.detail = rid, value, detail


class _Sub:
    page = 0

    def to_key(self):
        return "page/0"


class _Ev:
    """The decision's evidence holding ONE real run row and nothing else (no detector arc box, no head): the gate alone is under test."""

    def __init__(self, row):
        self._row = row
        self.subject = _Sub()

    def rows(self, q, scope=None, subject=None):
        return [self._row] if q == OW.Q.PAGE_ARC else []

    def verdict(self, q, subject=None):
        return None


def _entry(t, on):
    row = _Row(t["record_row"], "run", t["row_detail"])
    env = {PB.ENV_NO_DETECTOR_BOX: "1" if on else "0"}
    seen = []

    def fake_binding(ev, sub, page_run=None):
        seen.append(page_run[2])
        return {"left": {"unbound": "test"}, "right": {"unbound": "test"}, "why": "test_binder_reached"}

    with mock.patch.dict(os.environ, env), mock.patch.object(OW, "_page_binding", fake_binding):
        ruling = OW.adjudicate_page_arc_binding.__wrapped__(_Ev(row)) if hasattr(OW.adjudicate_page_arc_binding, "__wrapped__") \
            else OW.adjudicate_page_arc_binding(_Ev(row))
    runs = (getattr(ruling, "detail", None) or {}).get("runs") or []
    return runs, seen


def test_off_every_unwitnessed_tile_is_thrown_away_for_want_of_a_box():
    for t in _tiles():
        runs, seen = _entry(t, on=False)
        assert not seen, t["tile"]
        assert all(r.get("why") in ("no_detector_box", "no_usable_witness", "no_stretch_of_ink") for r in runs), (t["plate"], t["tile"], runs)


def test_on_every_unwitnessed_tile_reaches_the_binder():
    for t in _tiles():
        runs, seen = _entry(t, on=True)
        if t["on_entries"] and all(e.get("why") == "no_stretch_of_ink" for e in t["on_entries"]):
            continue
        assert seen, (t["plate"], t["tile"])
        assert all(r.get("unwitnessed") for r in runs if r.get("why") != "no_stretch_of_ink"), (t["plate"], t["tile"])


def _bind(c):
    us = c["usable"]
    # the 2.369 arc-end flags landed ON 2026-12-01; this test is about the older behaviour, so they are pinned OFF explicitly
    with mock.patch.dict(os.environ, {PB.ENV_END_AT_STEM_INK: "0", PB.ENV_END_AT_REACHED_COLUMN: "0", PB.ENV_OWN_END_NOT_A_NOTE: "0",
                                       PB.ENV_PIECE_AT_SYSTEM_EDGE: "0",
                                       PB.ENV_END_AT_ITS_STEM: "0"}):  # 2.422 (2026-12-11) and 2.594 (2026-12-17) landed ON; pinned OFF here
        return _bind_pinned(c, us)


def _bind_pinned(c, us):
    return PB.closest_binder({k: [tuple(p) for p in v] for k, v in c["others"].items()})(
        [dict(h) for h in c["heads"]], c["sp"], lambda k: us.get(k, True), c["end_pitch"], None, c["d"], c["unread"])


def _ends(b):
    return tuple((b.get(s) or {}).get("head") or (b.get(s) or {}).get("unbound") or ("edge" if (b.get(s) or {}).get("edge") else None)
                 for s in ("left", "right"))


def test_the_binder_live_reproduces_the_ends_captured_on():
    n = 0
    for t in _tiles():
        for c in t["calls"]:
            assert _ends(_bind(c)) == _ends(c["out"]), (t["plate"], t["tile"])
            n += 1
    assert n >= 40


def test_sean_whole_arcs_the_binder_writes_carry_his_kind_where_it_decides():
    """Scored against his answers; the wrong kinds are named in FINDINGS and pinned here so a change shows."""
    got = {}
    for t in _tiles():
        if t["sean_kind"] not in ("tie", "slur"):
            continue
        w = [e for e in t["on_entries"] if e.get("status") == PB.WRITTEN]
        got[(t["plate"], t["tile"])] = w[0]["kind"] if w else None
        if w:
            assert w[0]["kind"] == t["sean_kind"], (t["plate"], t["tile"], w[0]["kind"], t["sean"])          # every written whole arc has Sean's kind
            assert w[0]["start"] != w[0]["stop"]
    assert sum(1 for v in got.values() if v) >= 14
    assert got =={tuple(k.split(":")[0:1]) + (int(k.split(":")[1]),): v for k, v in _fx()["expected_kinds"].items()}


def test_the_five_not_arcs_as_the_binder_leaves_them_on():
    """Sean's not-arcs (Brahms 2, 15, 17; Litolff 2, 6, 9): what the binder does ON is pinned, never hidden; those written are listed in FINDINGS for Sean."""
    for t in _tiles():
        if t["sean_kind"] != "not_an_arc":
            continue
        st = [(e.get("status"), e.get("why") or e.get("kind")) for e in t["on_entries"]]
        assert all(s != PB.WRITTEN for s, _w in st), (t["plate"], t["tile"], st)          # none of the six is written ON: the binder's own rules refuse each
        assert st == [tuple(x) for x in t["expected_on"]], (t["plate"], t["tile"], st)
