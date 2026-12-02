"""ROADMAP 2.369 r4 (A) -- another arc's line is not a note either (flag `OMR_ARC_OTHER_LINE_IS_NOT_A_NOTE`, default OFF). STAGED ADJUDICATE.

Controls from REAL judged marks (CLAUDE rule 7): Sean's Litolff tiles 5 and 23 (2026-11-29, both ties), the binder's real inputs on a re-adjudication
of Litolff p5 (`data/arc_own_end_2_369r3.json.gz`, r3's fixture) plus the staff's OTHER runs as that replay filed them
(`data/arc_other_line_2_369r4.json.gz`, `benchmarks/arc-unwitnessed-2026-11/r4_fixture.py`).

  * Litolff 5: the "unread note" at the tie's start (page stroke 743) is the tip of the tie coming in from the previous bar (run 030508), lying on that
    run's own line -- OFF refused `unread_ink_at_end`, ON the start binds a note;
  * Litolff 23: the unread blob is a piece of the tied half note itself (shattered by a staff line, never boxed) -- on no arc's line; ON it stays
    refused (the control that fails if the rule were "any blob near an arc").
"""
from __future__ import annotations

import functools
import gzip
import json
import os
import pathlib
from unittest import mock

from tools.omr.staged import page_arc_bind as PB

DATA = pathlib.Path(__file__).parent / "data"


@functools.lru_cache(maxsize=1)
def _tiles():
    base = {(t["plate"], t["tile"]): t for t in json.loads(gzip.decompress((DATA / "arc_own_end_2_369r3.json.gz").read_bytes()).decode())}
    peers = json.loads(gzip.decompress((DATA / "arc_other_line_2_369r4.json.gz").read_bytes()).decode())
    return {k: dict(base[("litolff", k)], peers=peers[str(k)]["peers"]) for k in (5, 23)}


def _bind(t, on: bool):
    env = {PB.ENV_OTHER_ARC_LINE_NOT_A_NOTE: "1" if on else "0", PB.ENV_OWN_END_NOT_A_NOTE: "1", "OMR_ARC_SECOND_IS_NOT_BETWEEN": "1",
           "OMR_ARC_END_AT_STEM_INK": "1", "OMR_ARC_END_AT_REACHED_COLUMN": "1"}
    others = {k: [tuple(p) for p in v] for k, v in t["others"].items()}
    lines = PB.core_lines(t["peers"], -1, t["peers"][0]["staff"])
    with mock.patch.dict(os.environ, env):
        binder = PB.closest_binder(others, {}, ink_ends=t["ink_ends"], lines=lines)
        return binder(t["heads"], t["sp"], lambda k: t["usable"].get(k, False), t["end_pitch"], t["alt"], t["d"], t["unread"])


def _why(e):
    return e.get("unbound") or ("head" if e.get("head") else "edge" if e.get("edge") else None)


def test_off_both_refused_at_unread_ink():
    for k, t in _tiles().items():
        b = _bind(t, on=False)
        assert "unread_ink_at_end" in (_why(b["left"]), _why(b["right"])), k


def test_litolff_5_blob_lies_on_the_incoming_ties_line_only():
    t = _tiles()[5]
    b = _bind(t, on=False)
    x, y = b["left"]["unread_xy"]
    hits = [p["row"] for p in t["peers"] if PB.core_lines([p], -1, p["staff"])
            and PB.on_own_line({"cx": x, "cy": y}, PB.core_lines([p], -1, p["staff"])[0], t["sp"])]
    assert hits == ["obs:030508"]
    assert not PB.on_own_line({"cx": x, "cy": y}, t["d"]["trace"], t["sp"])          # not r3's own-line case


def test_on_litolff_5_start_binds_its_note_and_the_stem_only_end_is_held():
    # the start binds the tie's own note (F3, `glyph/5/1/1/2/6`); the stop note (the right chord's lower head) was never boxed, and the ink reaches only the
    # chord's stem -- held, never the stem's top note (the first build wrote a slur F3->F4 there)
    b = _bind(_tiles()[5], on=True)
    assert b["left"].get("head") == "glyph/5/1/1/2/6"
    assert b["right"].get("unbound") == "stem_only_after_other_line" and b["right"]["candidates"] == ["glyph/5/1/1/3/0"]
    assert b.get("other_line_ink") == 1


def test_on_litolff_23_stays_refused():
    b = _bind(_tiles()[23], on=True)
    assert "unread_ink_at_end" in (_why(b["left"]), _why(b["right"]))
    assert not b.get("other_line_ink")


def test_witnessed_run_untouched():
    t = dict(_tiles()[5], ink_ends=False)
    assert "unread_ink_at_end" in (_why(_bind(t, on=True)["left"]), _why(_bind(t, on=True)["right"]))


def test_a_short_run_names_no_line():
    t = _tiles()[5]
    p = dict(next(p for p in t["peers"] if p["row"] == "obs:030508"))
    sp = float(p["space_page_px"])
    p["core_ends"] = [p["core_ends"][1], [p["core_ends"][1][0] - 0.5 * sp, p["core_ends"][1][1]]]
    assert PB.core_lines([p], -1, p["staff"]) == []
