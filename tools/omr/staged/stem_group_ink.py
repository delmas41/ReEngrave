"""ROADMAP 2.386 (flag `OMR_STEM_GROUP_BY_INK`, default OFF): THE HEADS A STEM CARRIES ARE THE HEADS ITS INK TOUCHES, NOT THE HEADS ITS BOX OVERLAPS.
STAGED ADJUDICATE (`Q.STEM_DIRECTION`, `rhythm.adjudicate_stem_direction`). LEGACY is untouched.

THE CAUSE (step 0 of 2.386, 22 heads of the 142 that got no stem): the direction verdict says one way and the head's only stem by ink runs the other,
so the beam count (which looks only the verdict's way) finds no stem. The verdict is worked out from the stem group by `_project`: the CV finder's
stem BOX against every notehead BOX it overlaps. A box the detector drew wider than any head (456 px against a head's 148: Litolff p6 0/7/0, glyph 18,
which a down stem's foot grazes) or a neighbour's head the box merely overlaps joins the group, the group's extent runs past the stem's foot, and a
stem hanging from its head's left reads "up". The rule "stems join heads by ink, never by box" (CLAUDE section 4, Sean 2026-11-18) was not applied
to the group.

THE RULE, as a musician says it: a stem carries the heads its ink touches -- the head it hangs from or rises from, and the chord mates it runs through.
A head only the stem's BOX overlaps is not on it, so it does not tell which way the stem runs. The stem's direction is where it runs past the heads
on it.
NEVER: a head whose ink the stem touches is never dropped (a chord keeps every head on its stem); a head whose stem cannot be told (two stems fit,
several_stems) is kept, not dropped; this head is never dropped, and where its own ink holds no stem the group is left as the boxes made it; and
nothing here writes a value -- it can only move a direction, and only where the box group and the ink group disagree.

Pure functions; the wiring and the flag are in `rhythm.adjudicate_stem_direction`.
"""
from __future__ import annotations

import os
from typing import Dict, List, Optional, Sequence, Set, Tuple

from . import beam_strokes as BS

ENV = "OMR_STEM_GROUP_BY_INK"


def enabled() -> bool:
    """`OMR_STEM_GROUP_BY_INK` (ROADMAP 2.386), default OFF (1/true/yes/on switches it on). ADJUDICATE (`Q.STEM_DIRECTION`)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _stems_of(strokes: Sequence[BS.StrokeView], head_box: Sequence[float]) -> Tuple[Set[int], str]:
    """(ordinals of the strokes `stems_by_ink` finds for this head with no direction given, why-none). `why` is "" where one was found."""
    got = BS.stems_by_ink(strokes, head_box, None)
    return {st.ordinal for st, _sd in got["stems"]}, str(got.get("why") or "")


def _claimed_upright_touches(strokes: Sequence[BS.StrokeView], head_box: Sequence[float]) -> bool:
    """An upright another mark has claimed (an accidental's box over a chord mate's stem) touches this head's ink: its stem is held, not absent, so
    the head is not shown to be off this stem (rule 8: cannot tell is not 'not on it')."""
    reach = BS._head_reach(strokes, head_box)
    return any(v.kind in ("owned", "contested") and v.length >= BS.SHORT_STEM_SPACES and any(j in reach for j, _c in v.touches) for v in strokes)


def heads_on_this_stem(strokes: Sequence[BS.StrokeView], head_box: Sequence[float],
                       group: Sequence[Tuple[object, Sequence[float]]]) -> Optional[List[object]]:
    """Of `group` ([(key, head box)], the heads the finder's stem box overlaps, this head among them), the keys of those whose ink holds THIS head's
    stem; None where nothing can be said (this head's own ink holds no stem, or nobody would be dropped).

    A head is dropped only on a positive answer: its ink holds a stem of its own and not this one, or no upright touches its ink at all. A head whose
    stems the ink search cannot tell apart (`several_stems`) stays."""
    mine, why = _stems_of(strokes, head_box)
    if not mine:
        return None
    keep: List[object] = []
    dropped = False
    for key, box in group:
        if tuple(float(v) for v in box[:4]) == tuple(float(v) for v in head_box[:4]):
            keep.append(key)
            continue
        theirs, why_g = _stems_of(strokes, box)
        if theirs & mine or (not theirs and why_g == "several_stems") or (not theirs and _claimed_upright_touches(strokes, box)):
            keep.append(key)
        else:
            dropped = True
    return keep if dropped else None


def direction_by_ink(stem_box: Sequence[float], boxes: Sequence[Sequence[float]]) -> str:
    """The stem's direction from the heads on it: up where it runs further above them than below (the same comparison `transcribe._stem_direction`
    makes -- never a second rule for direction). `stem_box` and `boxes` are (x, y, w, h)."""
    sy, sh = float(stem_box[1]), float(stem_box[3])
    top = min(float(b[1]) for b in boxes)
    bottom = max(float(b[1]) + float(b[3]) for b in boxes)
    return "up" if (top - sy) > ((sy + sh) - bottom) else "down"
