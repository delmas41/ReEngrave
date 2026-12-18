"""ROADMAP 2.599 (switch `OMR_ACCIDENTAL_FILLED_NATURAL`, default ON; `staged/page_accidental_ink.filled_naturals`). Sean 2026-12-17: a natural is a
squared box with ink standing up on its left and hanging down on its right; its window may be open or filled; it is never rounded like a notehead. Read
where no reader has it and given to the note it stands before, at its own height. The cases here are filled in (the stroke map cuts the block into a top
stub, a body and a bottom stub); round 2 found no open-window natural on the six pages that this rule reads and no reader has.

Every control is the REAL page strokes and ink masks around a mark Sean's bar truth names (CLAUDE rule 7), cut from the 2026-12-16 night record's
pages (`data_accidental_filled_natural.npz`, cut by benchmarks/accidental-reaches-its-note-2599-2026-12/scripts/replay_filled.py): three naturals
he prints that today's reader loses (Litolff p6 Bassoon bar 153, Viola bar 162, Cello bar 152: 'An3'), two filled naturals the detector boxed that
are kept today (Cello bar 162, Bassoon bar 163: the read must not change), and the nevers -- a quarter rest, a stem and its flag, a stem between
heads, a block of fused signs with no note at its height, and the Oboes bar 21 natural whose piece the barline claim holds (never taken). Each
reading control fails with the switch off. The page's own natural size comes from the detector's naturals on that page (stored with the cut).
"""
import json
import os
import pathlib
from types import SimpleNamespace

import numpy as np
import pytest

from tools.omr.staged import page_accidental_ink as PAI

DATA = pathlib.Path(__file__).with_name("data_accidental_filled_natural.npz")


def region(name):
    z = np.load(DATA)
    meta = json.loads(str(z["meta"]))[name]
    strokes, masks, staff = [], [], []
    for n, s in enumerate(meta["strokes"]):
        strokes.append(SimpleNamespace(kind=s["kind"], box=tuple(s["box"]), length_sp=s["length_sp"], area_sp2=s["area_sp2"], fill=s["fill"],
                                       thickness_sp=s["thickness_sp"], hole_share=s["hole_share"], staff_space_local=s["staff_space_local"],
                                       touches=[(int(j), float(c)) for j, c in s["touches"]], joined_to=[(int(j), w) for j, w in s["joined_to"]],
                                       parts=[], page_ordinal=s["page_ordinal"]))
        masks.append((z["%s__mask%d" % (name, n)], s["mask_xy"][0], s["mask_xy"][1]))
        staff.append(tuple(s["staff"]) if s.get("staff") else None)
    heads = [PAI.Head(tuple(b), c, k) for b, c, k in meta["heads"]]
    return meta, strokes, masks, heads, staff


def read(name, on):
    meta, strokes, masks, heads, staff = region(name)
    found, why = PAI.read_page(strokes, meta["sp"], heads, meta["boxed"], meta["rects"], meta["reads"], meta["held_ids"], meta["header"],
                               {int(k): v for k, v in meta["owners"].items()}, fused=True, masks=masks, scale=meta["scale"],
                               barlines=meta["barlines"], stroke_staff=staff, filled_natural=on,
                               natural_sizes=[tuple(x) for x in meta["natural_sizes"]])
    return meta, heads, found, why


def filled(found):
    return [c for c in found if c.get("how") == "filled_natural"]


def head_near(heads, box, tol=2.0):
    return [h for h in heads if all(abs(a - b) <= tol for a, b in zip(h.box, box))]


def test_switch_default_on():
    os.environ.pop(PAI.FILLED_ENV, None)
    assert PAI.filled_natural_enabled() is True
    try:
        for v in ("1", "true", "on"):
            os.environ[PAI.FILLED_ENV] = v
            assert PAI.filled_natural_enabled() is True
        for v in ("0", "false", "no", "off"):
            os.environ[PAI.FILLED_ENV] = v
            assert PAI.filled_natural_enabled() is False
    finally:
        os.environ.pop(PAI.FILLED_ENV, None)


@pytest.mark.parametrize("name,head", [
    ("lit_p6_bassoon153_filled_natural", (1769.1, 851.4, 1793.2, 874.4)),
    ("lit_p6_viola162_filled_natural", (1263.2, 3339.6, 1285.9, 3360.7)),
    ("lit_p6_cello152_filled_natural", (1628.5, 1613.8, 1652.1, 1636.9)),
    # Sean 2026-12-17, asked of this very mark: "a Nat" (his bar file for Viola bar 152 still says Ab3, a slip until the truth session rebuilds it)
    ("lit_p6_viola152_filled_natural", (1629.0, 1481.0, 1652.0, 1505.0)),
])
def test_squared_box_ink_up_left_down_right_is_a_natural_given_to_its_note(name, head):
    *_, off, _ = read(name, False)
    assert not filled(off)                                                     # fails with the switch off
    meta, heads, on, why = read(name, True)
    got = filled(on)
    assert len(got) == 1 and got[0]["type"] == "natural"
    assert got[0]["standing"] == "GUESSED" and got[0]["margin"] is None       # written blue: no measured margin
    assert all(abs(a - b) <= 2.0 for a, b in zip(got[0]["head"], head))      # the note it stands before, at its own height
    assert got[0]["box"][2] <= got[0]["head"][0] + 1                          # the sign stands LEFT of its note
    assert why.get("filled_natural") == 1


@pytest.mark.parametrize("name", ["lit_p6_cello162_kept_boxed_natural", "lit_p6_bassoon163_kept_boxed_natural"])
def test_kept_natural_unchanged(name):
    key = lambda c: (tuple(c["members"]), c["type"], c.get("how"))
    *_, off, _ = read(name, False)
    *_, on, _ = read(name, True)
    assert {key(c) for c in off} == {key(c) for c in on}


@pytest.mark.parametrize("name,why", [
    ("lit_p6_never_0_quarter_rest", "filled_natural:ink_above_not_left_of_ink_below"),
    ("lit_p6_never_24_stem_and_flag", None),
    ("lit_p6_never_5_stem_between_heads", None),
    ("lit_p6_never_37_fused_signs_no_note_at_its_height", None),
    ("lit_p2_oboes21_natural_held_by_barline", "filled_natural:held"),
])
def test_never_a_natural(name, why):
    *_, off, _ = read(name, False)
    meta, heads, on, reasons = read(name, True)
    assert not filled(on)
    key = lambda c: (tuple(c["members"]), c["type"], c.get("how"))
    assert {key(c) for c in off} == {key(c) for c in on}
    if why:
        assert reasons.get(why, 0) >= 1


def test_no_page_size_no_reading():
    # fewer than FILLED_REF_MIN naturals measured on the page: nothing to size a filled block by, the finder abstains (counted)
    meta, strokes, masks, heads, staff = region("lit_p6_bassoon153_filled_natural")
    found, why = PAI.read_page(strokes, meta["sp"], heads, meta["boxed"], meta["rects"], meta["reads"], meta["held_ids"], meta["header"],
                               {int(k): v for k, v in meta["owners"].items()}, fused=True, masks=masks, scale=meta["scale"],
                               barlines=meta["barlines"], stroke_staff=staff, filled_natural=True,
                               natural_sizes=[tuple(x) for x in meta["natural_sizes"][:PAI.FILLED_REF_MIN - 1]])
    assert not filled(found)
    assert why.get("filled_natural:no_page_natural_to_size_by", 0) >= 1
