"""ROADMAP 2.730 rule 2 -- A STACCATO WEDGE IS NEVER A REST (switch `OMR_STACCATO_WEDGE_IS_NEVER_A_REST`, default ON 2026-12-31 (Sean)). STAGED ADJUDICATE
(`family_precision.adjudicate_rest_is_not_a_rest`) and EXPORT (`export._place_wedge_staccatos`).

THE RULE is owned by the page fact "A rest is never as small as a staccato wedge" (`docs/page-facts.md`; Sean 2026-12-29, shown Brahms p5
Contrabass bar 88: *"A stacato! A rest could never be that small."*): a small tailless mark standing at a note is that note's staccato, on
either side of the stem; never a rest. The NUMBER beside it is ours, measured on two plates (wedges 0.61-0.98 of a staff space, the smallest real
eighth rest 1.75), so the staccato it adds is still written GUESSED (blue).

NEVER judged by the box (nine real rests are boxed only at their knob): the height is the mark's own stroke ink, the tail included wherever the
detector's box stopped. NEVER where no stroke ink is read. NEVER a mark standing on no note: the note must stand in its column, the mark clear
of the head, and at the note's end (head or stem tip).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_STACCATO_WEDGE_IS_NEVER_A_REST"
REASON = "rest_is_a_staccato_wedge"

#: between the two measured groups (wedges to 0.98, real rests from 1.75), in the page's own staff spaces
NO_TAIL_UNDER_SP = 4.0 / 3.0
#: the note's head stands in the mark's column: centres within this of each other (a head is about 1.3 spaces wide)
COLUMN_SP = 0.8
#: the mark stands at the note's end: from a little overlapping it to two spaces past it
GAP_MIN_SP, GAP_MAX_SP = -0.75, 2.0


def enabled() -> bool:
    """`OMR_STACCATO_WEDGE_IS_NEVER_A_REST`, ON by default since 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def ink_box(page_ink: Sequence[Sequence[Any]]) -> Optional[Tuple[float, float, float, float]]:
    """Pure. The union of the page strokes under a mark (`Q.GLYPH_STROKES` `page_ink` rows [id, px, flag, x0, y0, x1, y1]), else None."""
    rows = [r for r in page_ink or () if len(r) >= 7]
    if not rows:
        return None
    return (min(r[3] for r in rows), min(r[4] for r in rows), max(r[5] for r in rows), max(r[6] for r in rows))


def has_no_tail(box: Tuple[float, float, float, float], sp: float) -> bool:
    return (box[3] - box[1]) < NO_TAIL_UNDER_SP * sp


def note_at(mark: Tuple[float, float, float, float], heads: Sequence[Dict[str, Any]], sp: float) -> List[Tuple[str, str]]:
    """Pure. `heads`: {key, cx, cy (the head's own INK centre), ends: [(\"up\"|\"down\", tip_y)] from the stem's ink}. The notes the mark stands
    over or under, nearest first, as (head key, \"over_the_head_side\"|\"over_the_stem_end\")."""
    mx, my = (mark[0] + mark[2]) / 2.0, (mark[1] + mark[3]) / 2.0
    out: List[Tuple[float, str, str]] = []
    for h in heads:
        if abs(mx - h["cx"]) > COLUMN_SP * sp:
            continue
        top, bottom = h["cy"] - 0.5 * sp, h["cy"] + 0.5 * sp
        over, under = my < top, my > bottom
        if not (over or under):
            continue
        for d, tip in h.get("ends") or ():
            if d == "up":
                top = min(top, tip)
            else:
                bottom = max(bottom, tip)
        gap = (top - mark[3]) if over else (mark[1] - bottom)
        if not (GAP_MIN_SP * sp <= gap <= GAP_MAX_SP * sp):
            continue
        stem_side = any((d == "up") == over for d, _t in h.get("ends") or ())
        out.append((abs(gap), h["key"], "over_the_stem_end" if stem_side else "over_the_head_side"))
    return [(k, w) for _g, k, w in sorted(out)]
