"""ROADMAP 2.369 r2 -- the guard on the ink-end flags (`OMR_ARC_END_AT_STEM_INK`, `OMR_ARC_END_AT_REACHED_COLUMN`, both built OFF, now default ON): they act only on a page-arc run that NO detector box
witnesses (`closest_binder(..., ink_ends=)`, passed by `ownership.adjudicate_page_arc_binding`). STAGED ADJUDICATE.

THE CAUSE (the lane's own measure, 20261127-night replay, flags ON without the guard): a witnessed run's arc is the OLD path's, and a run the new rule bound REPLACES it ("one mark, one
arc") or, with its kind unread, WITHDRAWS it (rule 8). Litolff p5 run 58 (a printed tie, A-flat4 chain): the end bound by ink to a chord member nobody read, kind held unread -> the middle tie
of three disappeared. Litolff p9 run 8 (a printed D5 tie): the end bound by the stem of the chord's other note G5 -> the tie became a slur to another note. Neither run is in Sean's 48 (all of
which are unwitnessed): the flags have judged marks only for unwitnessed runs, and nothing to gain on a witnessed one.

Controls from those two REAL runs (`data/arc_witnessed_2_369r2.json.gz`: the binder's own inputs and outputs captured from the replay).
"""
from __future__ import annotations

import functools
import gzip
import json
import os
import pathlib
from unittest import mock

from tools.omr.staged import page_arc_bind as PB

DATA = pathlib.Path(__file__).parent / "data" / "arc_witnessed_2_369r2.json.gz"
FLAGS_ON = {PB.ENV_END_AT_STEM_INK: "1", PB.ENV_END_AT_REACHED_COLUMN: "1", PB.ENV_END_BY_INK: "0"}
FLAGS_OFF = {PB.ENV_END_AT_STEM_INK: "0", PB.ENV_END_AT_REACHED_COLUMN: "0", PB.ENV_END_BY_INK: "0"}


@functools.lru_cache(maxsize=1)
def _calls():
    return {c["tag"]: c for c in json.loads(gzip.decompress(DATA.read_bytes()).decode())["calls"]}


def _bind(c, env, **kw):
    us = c["usable"]
    with mock.patch.dict(os.environ, env):
        return PB.closest_binder({k: [tuple(p) for p in v] for k, v in c["others"].items()}, None, **kw)(
            [dict(h) for h in c["heads"]], c["sp"], lambda k: us.get(k, True), c["end_pitch"], None, c["d"], c["unread"])


def _ends(b):
    return tuple((b[s].get("head") or b[s].get("unbound") or ("edge" if b[s].get("edge") else None)) for s in ("left", "right"))


def test_without_the_guard_the_flags_move_a_witnessed_runs_ends_and_with_it_they_do_not():
    assert len(_calls()) == 2
    for tag, c in _calls().items():
        off = _bind(c, FLAGS_OFF)
        free = _bind(c, FLAGS_ON, ink_ends=True)
        guarded = _bind(c, FLAGS_ON, ink_ends=False)
        assert _ends(free) != _ends(off), tag                       # the control that can fail: unguarded, the flag changes what the binder says about this printed tie
        assert _ends(guarded) == _ends(off), tag                    # guarded, it is exactly the OFF binder's
        assert not any(guarded[s].get("by_ink") for s in ("left", "right")), tag


def test_ownership_passes_ink_ends_only_for_a_run_no_detector_box_witnesses():
    from tools.omr.staged.adjudicators import ownership as OW
    from tools.omr.tests.test_arc_unwitnessed_2_369 import _Ev, _Row, _tiles
    seen = []
    real = PB.closest_binder

    def spy(others, cells=None, ink_ends=True):
        seen.append(ink_ends)
        return real(others, cells, ink_ends)

    def fake_binding(ev, sub, page_run=None):
        return {"left": {"unbound": "test"}, "right": {"unbound": "test"}, "why": "test"}
    t = [x for x in _tiles() if x["plate"] == "litolff" and x["tile"] == 1][0]
    for witnesses, want in (([], True), (["glyph/15/0/2/19/2"], False)):
        row = _Row("obs:1", "run", dict(t["row_detail"], witnesses=witnesses))
        with mock.patch.object(PB, "closest_binder", spy), mock.patch.object(OW, "_page_binding", fake_binding), mock.patch.dict(os.environ, {PB.ENV_NO_DETECTOR_BOX: "1"}):
            seen.clear()
            OW.adjudicate_page_arc_binding(_Ev(row))
        assert seen and all(v is want for v in seen), (witnesses, seen)
