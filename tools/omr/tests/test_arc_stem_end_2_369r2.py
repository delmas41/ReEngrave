"""ROADMAP 2.369 r2 (b) -- a slur that stops at a stem stops at that note (flag `OMR_ARC_END_AT_STEM_INK`, built OFF, now default ON). STAGED ADJUDICATE.

Controls from REAL judged marks (CLAUDE rule 7): Sean's 48 unwitnessed runs of 2026-11-29 (the captured binder inputs of `data/arc_unwitnessed_2_369.json.gz`, the same
file `test_arc_unwitnessed_2_369.py` reads: each tile's heads with ADJUDICATE's `usable`, the unread ink, the facing ends of the staff's other runs, the run's curve).

  * OFF the four slurs (Litolff 1, 4, 10; Brahms 10) stop at `end_far_beyond_head` (the control fails OFF); ON each end binds the note whose stem ink it reaches;
  * the three whole arcs whose ends stop 1.2-3.2 sp from any ink (Brahms 12, Litolff 19, 20) stay refused ON, with how near the ink came;
  * the six marks Sean named not-arcs bind no arc ON (a stem touching one end of a staff line is not an arc);
  * 2.338's other half is NOT in this flag: the two-columns end (Brahms 18 right) and the unread-ink end (Litolff 5 left) stand refused.
"""
from __future__ import annotations

import functools
import gzip
import json
import os
import pathlib
from unittest import mock

from tools.omr.staged import page_arc_bind as PB

DATA = pathlib.Path(__file__).parent / "data" / "arc_unwitnessed_2_369.json.gz"


@functools.lru_cache(maxsize=1)
def _tiles():
    return {(t["plate"][0], t["tile"]): t for t in json.loads(gzip.decompress(DATA.read_bytes()).decode())["tiles"]}


def _bind(c, env):
    us = c["usable"]
    with mock.patch.dict(os.environ, env):
        return PB.closest_binder({k: [tuple(p) for p in v] for k, v in c["others"].items()})(
            [dict(h) for h in c["heads"]], c["sp"], lambda k: us.get(k, True), c["end_pitch"], None, c["d"], c["unread"])


# the sibling arc flags landed ON 2026-12-01; these tests exercise THIS flag alone, so the others are pinned OFF explicitly
_OTHERS_OFF = {PB.ENV_END_AT_ITS_STEM: "0",   # 2.594 landed ON 2026-12-17; pinned OFF here too
               PB.ENV_END_AT_REACHED_COLUMN: "0", PB.ENV_OWN_END_NOT_A_NOTE: "0"}
OFF = {PB.ENV_END_AT_STEM_INK: "0", PB.ENV_END_BY_INK: "0", **_OTHERS_OFF}
ON = {PB.ENV_END_AT_STEM_INK: "1", PB.ENV_END_BY_INK: "0", **_OTHERS_OFF}


def _end(b, s):
    e = b[s]
    return e.get("head") or e.get("unbound") or ("edge" if e.get("edge") else None)


def _call(key, ci=0):
    return _tiles()[key]["calls"][ci]


def test_the_flag_is_on_by_default():
    with mock.patch.dict(os.environ, {}, clear=False):
        os.environ.pop(PB.ENV_END_AT_STEM_INK, None)
        assert PB.end_at_stem_ink_enabled()          # default ON since 2026-12-01
        os.environ[PB.ENV_END_AT_STEM_INK] = "0"
        assert not PB.end_at_stem_ink_enabled()


def test_off_the_four_slurs_are_refused_far_beyond_the_head_and_on_each_end_binds_its_stem():
    for key, ci in ((("l", 1), 0), (("l", 4), 0), (("l", 10), 0), (("b", 10), 1)):
        c = _call(key, ci)
        off, on = _bind(c, OFF), _bind(c, ON)
        assert "end_far_beyond_head" in (_end(off, "left"), _end(off, "right")), key          # the control fails OFF
        for s in ("left", "right"):
            assert str(_end(on, s)).startswith("glyph/"), (key, s, _end(on, s))
        stem_ends = [on[s] for s in ("left", "right") if on[s].get("by_ink")]
        assert stem_ends and all(e["reached"] == "stem" and e["reach_spaces"] <= PB.INK_REACH_SPACES for e in stem_ends), key


def test_ends_the_ink_does_not_reach_stay_refused_and_say_how_near_it_came():
    for key in (("b", 12), ("l", 19), ("l", 20)):
        c = _call(key)
        on = _bind(c, ON)
        far = [on[s] for s in ("left", "right") if on[s].get("unbound") == "end_far_beyond_head"]
        assert far, key
        assert all(e.get("reach_spaces") is None or e["reach_spaces"] > PB.INK_REACH_SPACES for e in far), key          # a refused end records the ink's distance
        assert any(e.get("reach_spaces") is not None for e in far), key


def test_the_six_not_arcs_bind_no_arc_on():
    for key, t in _tiles().items():
        if t["sean_kind"] != "not_an_arc":
            continue
        for c in t["calls"]:
            def both(b):
                return all(str(_end(b, s)).startswith("glyph/") for s in ("left", "right"))
            # the flag binds no not-arc's SECOND end: a mark whose two ends were not both bound OFF is not both bound ON (Brahms 15 binds one end by a stem, 0.27 sp,
            # and its other stays refused); the marks the OLD binder bound at both ends (Litolff 2) are refused later, by the kind rules (2.369's own control)
            assert both(_bind(c, ON)) == both(_bind(c, OFF)), key


def test_the_two_columns_and_unread_ink_refusals_are_not_part_of_this_flag():
    assert _end(_bind(_call(("b", 18)), ON), "right") == "two_columns_at_end"
    assert _end(_bind(_call(("l", 5)), ON), "left") == "unread_ink_at_end"
    # ... and 2.338's flag, which does ask them again, still does (the control that can fail)
    both = {PB.ENV_END_AT_STEM_INK: "0", PB.ENV_END_BY_INK: "1", **_OTHERS_OFF}
    assert str(_end(_bind(_call(("b", 18)), both), "right")).startswith("glyph/")


def test_a_run_with_no_ink_flag_changes_nothing_on_the_48():
    for key, t in _tiles().items():
        for c in t["calls"]:
            a, b = _bind(c, OFF), _bind(c, ON)
            for s in ("left", "right"):
                if not b[s].get("by_ink"):
                    assert _end(a, s) == _end(b, s), (key, s)          # an end the old binder bound or the ink does not reach is never moved


def test_the_two_columns_end_of_brahms_18_binds_by_its_reached_column_alone_and_the_other_three_stay_refused():
    col = {PB.ENV_END_AT_ITS_STEM: "0", PB.ENV_END_AT_STEM_INK: "0", PB.ENV_END_BY_INK: "0", PB.ENV_END_AT_REACHED_COLUMN: "1", PB.ENV_OWN_END_NOT_A_NOTE: "0"}
    both = {PB.ENV_END_AT_ITS_STEM: "0", PB.ENV_END_AT_STEM_INK: "1", PB.ENV_END_BY_INK: "0", PB.ENV_END_AT_REACHED_COLUMN: "1", PB.ENV_OWN_END_NOT_A_NOTE: "0"}
    for key in (("l", 14), ("l", 15), ("l", 16)):                       # the control that can fail: three judged whole arcs whose end stays two columns
        c = _call(key)
        assert _end(_bind(c, OFF), "left") == _end(_bind(c, col), "left") and _end(_bind(c, OFF), "right") == _end(_bind(c, col), "right"), key
    c = _call(("b", 18))
    assert _end(_bind(c, OFF), "right") == "two_columns_at_end"
    b = _bind(c, col)
    assert str(_end(b, "right")).startswith("glyph/") and b["right"]["reached"] == "head" and b["right"]["reach_spaces"] <= PB.INK_REACH_SPACES
    assert _end(b, "left") == "end_far_beyond_head"                        # alone it writes no arc: the left end is the other flag's
    b2 = _bind(c, both)
    assert all(str(_end(b2, s)).startswith("glyph/") for s in ("left", "right"))
