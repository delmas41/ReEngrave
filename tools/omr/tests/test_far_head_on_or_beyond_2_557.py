"""ROADMAP 2.557 (STAGED GATHER): a hollow far head whose hole is cut by the next printed line out is ON that line.

Real-pixel controls (CLAUDE.md rule 7): each case is the page raster around one far head and the exact inputs GATHER's reader gave
`ledger_grid.derive_note_first_step`, cut by `benchmarks/far-head-on-or-beyond-its-ledger-2557-2026-12/build_fixture.py`. With the flag OFF
every case must give today's reading (the control that can fail first); with it ON, Sean's judged heads must read as he placed them and
every head that is right today must not move.
"""
import json
import pathlib

import numpy as np
import pytest

from tools.omr.annotate import ledger_grid as lg

FIX = pathlib.Path(__file__).parent / "fixtures" / "far_head_on_or_beyond_2_557"
META = json.loads((FIX / "cases.json").read_text())
ARR = np.load(FIX / "cases.npz")


def _offset(subject, monkeypatch, on):
    m = META[subject]
    if on:
        monkeypatch.setenv(lg.FAR_HEAD_ON_OR_BEYOND_ENV, "1")
    else:
        monkeypatch.delenv(lg.FAR_HEAD_ON_OR_BEYOND_ENV, raising=False)
    img = np.ascontiguousarray(ARR[m["key"]])
    kw = dict(m["kw"])
    kw.pop("not_ledger", None)
    r = lg.derive_note_first_step(img, tuple(m["head_box"]), m["edge_y"], m["sign"], m["spacing"], list(m["rungs_y"]),
                                  [tuple(b) for b in m["exclude_boxes"]], **kw)
    return r


def _pos(m, r):
    if r["offset"] is None:
        return None
    edge_pos = 0 if m["sign"] < 0 else 8
    return edge_pos + int(m["sign"] * r["offset"])


@pytest.mark.parametrize("subject", sorted(META))
def test_flag_off_reads_as_today(subject, monkeypatch):
    m = META[subject]
    assert _pos(m, _offset(subject, monkeypatch, False)) == m["want_off"], m["name"]


@pytest.mark.parametrize("subject", sorted(META))
def test_flag_on_reads_the_judged_or_unchanged_place(subject, monkeypatch):
    m = META[subject]
    r = _offset(subject, monkeypatch, True)
    assert _pos(m, r) == m["want_on"], (m["name"], r.get("reason"))


def test_default_is_off(monkeypatch):
    monkeypatch.delenv(lg.FAR_HEAD_ON_OR_BEYOND_ENV, raising=False)
    assert not lg.far_head_on_or_beyond_enabled()
