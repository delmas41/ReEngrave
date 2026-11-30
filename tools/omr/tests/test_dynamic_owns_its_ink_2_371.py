"""ROADMAP 2.371 round 3 -- A DYNAMIC OWNS ALL ITS INK (`OMR_A_DYNAMIC_OWNS_ALL_ITS_INK`, default OFF): the controls from REAL pixels (CLAUDE rule 7).

Fixture `data/dynamic_owns_its_ink_2_371.json.gz`: for each case, the 20261127-night PAGE strokes of the f's ink component (and two touches beyond),
with the page's one settle of them (`adjudicators.stroke_owner._page_ledger`, the round-2 flags on, this flag OFF), cut by the lane's scratch
`fixture.py` from the slice re-run. The rule is `with_letter_ink` on that settle -- exactly the branch `_page_ledger` takes with the flag on.

  * Sean's too-narrow tiles "part of an f" (Litolff 14, 17): ON the head box on the f's hook owns nothing, the hook is the dynamic's; OFF the box owns it.
  * two head boxes WRITTEN as notes on an f's hook (Litolff p4 4/1/5/4/5, Brahms p2 0/0/2/20; the print looked at 2026-11-30: the top hook of fp / ff):
    the same.
  * must not move: the real head under an f (Litolff p10 0/6/13/15) keeps its oval; the key sharp whose stem is fused into its note (Sean's arc tile
    Brahms 17) is taken by nobody; no notehead-thick stroke is ever the dynamic's.
"""
from __future__ import annotations

import functools
import gzip
import json
import pathlib

import pytest

DATA = pathlib.Path(__file__).parent / "data" / "dynamic_owns_its_ink_2_371.json.gz"
FLAG = "OMR_A_DYNAMIC_OWNS_ALL_ITS_INK"


@functools.lru_cache(maxsize=1)
def _cases():
    return {(c["plate"], c["page"]): c for c in json.load(gzip.open(DATA, "rt"))}


def _settle(case, on, monkeypatch):
    from tools.omr.staged import stroke_owner as SO
    from tools.omr.staged.adjudicators import stroke_owner as SOA
    monkeypatch.setenv(FLAG, "1" if on else "0")
    inks = {int(o): SO.Ink(int(o), s["kind"], tuple(s["box"]), s["length"], s["thickness"], 0.0, s["space_px"],
                           tuple((int(a), float(b)) for a, b in s["touches"]), s["row"]) for o, s in case["strokes"].items()}
    owned = {int(o): SO.Ownership(int(o), w["state"], w["family"], tuple(w["owners"]), tuple(w["candidates"]), w["by"], tuple(w["row_ids"]))
             for o, w in case["owned"].items()}
    return inks, SOA.with_letter_ink(owned, inks)


def _box_owns(owned, box):
    return {o for o, w in owned.items() if box in w.owners and w.state in ("decided", "merged")}


HOOKS = [("litolff", 12, 2514), ("litolff", 3, 1166), ("litolff", 4, 1642), ("brahms", 2, 2399)]


@pytest.mark.parametrize("plate,page,hook", HOOKS)
def test_the_fs_hook_is_the_fs(plate, page, hook, monkeypatch):
    case = _cases()[(plate, page)]
    _i, off = _settle(case, False, monkeypatch)
    _i, on = _settle(case, True, monkeypatch)
    assert hook in _box_owns(off, case["box"])                       # the control fails OFF: the head box owns the hook
    assert not _box_owns(on, case["box"])                            # ON the box stands on nothing of its own
    assert on[hook].family == "dynamic" and on[hook].by == "letter_ink"
    head = next(c for c in on[hook].candidates if c["key"] == case["box"])
    assert head["fit"] == "no" and head["why"].startswith("a_dynamic_owns_all_its_ink")


@pytest.mark.parametrize("key", [("litolff", 12), ("litolff", 3), ("litolff", 4), ("brahms", 2), ("litolff", 10), ("brahms", 7)])
def test_CONTROL_never_a_notehead_thick_stroke(key, monkeypatch):
    from tools.omr.staged import stroke_owner as SO
    inks, on = _settle(_cases()[key], True, monkeypatch)
    _i, off = _settle(_cases()[key], False, monkeypatch)
    for o, w in on.items():
        if w.by == "letter_ink":
            assert inks[o].thickness <= SO.LETTER_STROKE_MAX_THICK_SP and inks[o].length <= SO.LETTER_STROKE_MAX_LEN_SP
        if o in off and off[o].family == "head" and inks[o].thickness > SO.LETTER_STROKE_MAX_THICK_SP:
            assert w.family == "head"                                 # an oval stays its head's


def test_CONTROL_a_real_head_under_an_f_keeps_its_oval(monkeypatch):
    case = _cases()[("litolff", 10)]
    _i, on = _settle(case, True, monkeypatch)
    assert _box_owns(on, case["box"])


def test_CONTROL_a_sharp_fused_into_its_note_is_taken_by_nobody(monkeypatch):
    _i, on = _settle(_cases()[("brahms", 7)], True, monkeypatch)
    assert all(w.by != "letter_ink" for w in on.values())


def test_CONTROL_the_page_head_guard_can_fail(monkeypatch):
    """What holds the real head's oval under the f (Litolff p10, page stroke 4408, 0.63 sp thick -- INSIDE the pen-line bound) is the page head pass's
    claim on it, not the thickness: with that claim's mark removed the rule reaches the oval. (So the thickness alone does not separate an f's piece
    from a thin oval: f pieces taken <= 0.58 sp, this oval 0.63 -- ROADMAP 2.371 r3.)"""
    import copy
    case = copy.deepcopy(_cases()[("litolff", 10)])
    _i, on = _settle(case, True, monkeypatch)
    assert on[4408].family == "head"
    for w in case["owned"].values():
        w["candidates"] = [c for c in w["candidates"] if not c.get("members")]
    _i, loose = _settle(case, True, monkeypatch)
    assert loose[4408].family == "dynamic"
