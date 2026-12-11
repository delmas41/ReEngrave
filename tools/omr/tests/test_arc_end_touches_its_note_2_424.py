"""ROADMAP 2.424 -- a tie or slur ends on the note its ink touches, even past the middle of the head (`OMR_ARC_END_TOUCHES_ITS_NOTE`, default OFF).
STAGED ADJUDICATE: `page_arc_bind.closest_binder` / `touches_one_note`, `ownership.adjudicate_page_arc_binding` / `_old_box_arc_written`.

Controls from REAL binder inputs (`data/arc_end_touches_2_424.json.gz`): each page of the 20261210-night record re-adjudicated alone (Litolff p4, p10, p11,
p16, Brahms p19) and the binder's own arguments captured at the ends it refused `end_far_beyond_head`. Each gain fails OFF and passes ON; each keep is a
refusal the rule must not touch: a cup at the stem end of a chord whose lower member nobody read (Litolff p10: it bound the TOP head
before this guard), an end whose ink touches a chord member nobody read, an end whose traced ink stops 2.4 spaces short of any note, an end whose
ink touches two notes (Brahms p19), and a witnessed run whose box the old path already writes as the same tie (Litolff p10). The two runs 2.369 r2 measured
being moved or withdrawn on a witnessed run (Litolff p5 run 58, p9 run 8) are replayed too: unchanged even with the old-path guard off.
"""
from __future__ import annotations

import functools
import gzip
import json
import os
import pathlib
from unittest import mock

from tools.omr.staged import page_arc_bind as PB

DATA = pathlib.Path(__file__).parent / "data" / "arc_end_touches_2_424.json.gz"
ON = {PB.ENV_END_TOUCHES_ITS_NOTE: "1", PB.ENV_END_BY_INK: "0"}
OFF = {PB.ENV_END_TOUCHES_ITS_NOTE: "0", PB.ENV_END_BY_INK: "0"}


@functools.lru_cache(maxsize=1)
def _calls():
    return {c["tag"]: c for c in json.loads(gzip.decompress(DATA.read_bytes()).decode())["calls"]}


def _bind(c, env, **kw):
    us = c["usable"]
    with mock.patch.dict(os.environ, env):
        return PB.closest_binder({k: [tuple(p) for p in v] for k, v in c["others"].items()}, None, ink_ends=False, **kw)(
            [dict(h) for h in c["heads"]], c["sp"], lambda k: us.get(k, True), c["end_pitch"], None, c["d"], c["unread"])


def test_flag_default_off():
    with mock.patch.dict(os.environ, {}, clear=False):
        os.environ.pop(PB.ENV_END_TOUCHES_ITS_NOTE, None)
        assert PB.end_touches_its_note_enabled() is False


def test_an_end_whose_ink_touches_one_note_binds_it_on():
    gains = [c for t, c in _calls().items() if t.startswith("gain_")]
    assert len(gains) == 4
    for c in gains:
        s = c["side"]
        off = _bind(c, OFF, old_arc_written=False)
        on = _bind(c, ON, old_arc_written=False)
        assert off[s].get("unbound") == "end_far_beyond_head", c["tag"]          # the control can fail: OFF it is refused
        assert on[s].get("head") == c["on_end"]["head"] and on[s].get("touches"), c["tag"]
        assert on[s]["reached"] in ("head", "stem") and on[s]["reach_spaces"] <= PB.INK_REACH_SPACES, c["tag"]
        other = "right" if s == "left" else "left"
        # the other end is never moved: unchanged, or (refused far itself) bound by the same rule
        assert on[other] == off[other] or (off[other].get("unbound") == "end_far_beyond_head" and on[other].get("touches")), c["tag"]
        for e in ("left", "right"):
            if off[e].get("head"):
                assert on[e] == off[e], c["tag"]


def test_a_caller_that_does_not_say_the_old_path_writes_nothing_is_never_acted_on():
    c = _calls()["gain_l16_tie_end_at_stem"]
    assert _bind(c, ON)[c["side"]].get("unbound") == "end_far_beyond_head"
    assert _bind(c, ON, old_arc_written=True)[c["side"]].get("unbound") == "end_far_beyond_head"


def test_refusals_the_rule_must_not_touch():
    for t in ("keep_l10_unread_chord_member_on_the_arcs_side", "keep_l11_unread_member", "keep_l10_ink_stops_short", "keep_b19_touches_two_notes",
              "keep_l10_old_path_writes_same_tie"):
        c = _calls()[t]
        s = c["side"]
        # with the old-path guard OFF too: the rule's own test refuses the first three; the fourth is refused by the guard alone
        guard = t == "keep_l10_old_path_writes_same_tie"
        on = _bind(c, ON, old_arc_written=guard or False)
        assert on[s].get("unbound") == "end_far_beyond_head", t
        assert on == _bind(c, OFF, old_arc_written=guard or False), t


def test_two_notes_reached_is_never_chosen():
    c = _calls()["keep_b19_touches_two_notes"]
    us = c["usable"]
    cand = _bind(c, OFF)[c["side"]]["candidates"][0]
    assert PB.touches_one_note(cand, c["heads"], c["d"], c["side"], c["sp"], lambda k: us.get(k, True)) is None
    r = PB.ink_reach(cand, c["heads"], PB._end_points(c["d"], c["side"]), c["sp"], lambda k: us.get(k, True))
    assert r[0] <= PB.INK_REACH_SPACES and r[1] in ("head", "stem")          # its own note IS touched: the refusal is the second note's


def test_the_two_witnessed_runs_2_369_r2_measured_stay_as_the_old_binder_had_them():
    from tools.omr.tests import test_arc_ink_guard_2_369r2 as G
    for tag, c in G._calls().items():
        off = G._bind(c, G.FLAGS_OFF)
        on = G._bind(c, dict(G.FLAGS_OFF, **ON), ink_ends=False, old_arc_written=False)
        assert G._ends(on) == G._ends(off), tag


class _V:
    def __init__(self, value, reason="r", detail=None):
        from tools.omr.staged.record import Outcome
        self.outcome, self.value, self.reason, self.detail = Outcome.DECIDED, value, reason, detail or {}


def test_ownership_tells_the_binder_whether_a_witness_box_is_written_by_the_old_path():
    from tools.omr.staged.adjudicators import ownership as OW
    from tools.omr.tests.test_arc_unwitnessed_2_369 import _Ev, _Row, _tiles
    seen = []
    real = PB.closest_binder

    def spy(others, cells=None, ink_ends=True, **kw):
        seen.append(kw.get("old_arc_written", "absent"))
        return real(others, cells, ink_ends, **kw)

    def fake_binding(ev, sub, page_run=None):
        return {"left": {"unbound": "test"}, "right": {"unbound": "test"}, "why": "test"}

    class Ev(_Ev):
        def __init__(self, row, kinds):
            super().__init__(row)
            self._kinds = kinds

        def verdict(self, q, subject=None):
            if q == OW.Q.ARC_KIND and subject is not None:
                return self._kinds.get(subject.to_key())
            return None

    slur = _V("slur", detail={"page_binding": {"kind": "slur", "start": "glyph/15/0/2/19/1", "stop": "glyph/15/0/2/20/1"}})
    unbound = _V("slur", detail={"page_binding": {"kind": "slur", "start": None, "stop": None}})
    t = [x for x in _tiles() if x["plate"] == "litolff" and x["tile"] == 1][0]
    w = "glyph/15/0/2/19/2"
    for env, kinds, want in ((OFF, {w: slur}, "absent"), (ON, {w: slur}, True), (ON, {w: unbound}, False), (ON, {}, False)):
        row = _Row("obs:1", "run", dict(t["row_detail"], witnesses=[w]))
        with mock.patch.object(PB, "closest_binder", spy), mock.patch.object(OW, "_page_binding", fake_binding), \
                mock.patch.dict(os.environ, dict(env, **{PB.ENV_NO_DETECTOR_BOX: "1"})):
            seen.clear()
            OW.adjudicate_page_arc_binding(Ev(row, kinds))
        assert seen and all(v == want for v in seen), (env, want, seen)


def test_the_unread_member_guard_is_what_refuses_the_p10_chord():
    c = _calls()["keep_l10_unread_chord_member_on_the_arcs_side"]
    us = c["usable"]
    cand = _bind(c, OFF, old_arc_written=False)[c["side"]]["candidates"][0]
    args = (cand, c["heads"], c["d"], c["side"], c["sp"], lambda k: us.get(k, True))
    assert PB.touches_one_note(*args) is not None                                  # the ink does touch the read top head's stem ...
    assert PB.touches_one_note(*args, curve="below", unread=c["unread"]) is None    # ... but the cup's own member, below it, nobody read


def test_2_338s_two_lost_arcs_one_run_through_a_slur_and_a_tie_stay_with_the_old_path():
    """Brahms p4 staff 1/3 bar 1 (2.338's unexplained "tie and slur lost", its run 30; run 22 on 20261210-night): ONE traced run carries a slur into the
    note `4/1/3/1/1` and the tie out of it to `4/1/3/1/3`; its boxes are written by the old path as that slur and that tie. Bound by ink as one arc
    (2.338's flag, or this rule without its guard) it becomes one slur `0/26 -> 1/3` and REPLACES both. The guard (a box the old path writes) keeps them."""
    c = _calls()["keep_b4_two_arcs_in_one_run_old_path_writes_both"]
    assert c["old_written"] is True
    unguarded = _bind(c, ON, old_arc_written=False)
    assert unguarded["left"].get("head") == "glyph/4/1/3/0/26" and unguarded["right"].get("head") == "glyph/4/1/3/1/3"   # the control can fail
    guarded = _bind(c, ON, old_arc_written=True)
    assert guarded["left"].get("unbound") == "end_far_beyond_head" and guarded == _bind(c, OFF, old_arc_written=True)
