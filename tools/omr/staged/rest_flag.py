"""ROADMAP 2.567 -- a rest stands free: ink that hangs from the free end of a note's stem is its flag, never a rest. STAGED ADJUDICATE; flag
`OMR_REST_NEVER_ON_A_FLAG`, default ON, landed 2026-12-16 (read here and nowhere else; never from LEGACY).

THE RULE, as a musician says it: a rest stands free. A mark whose ink is joined to the FREE END of a stem that carries a notehead (the end
away from the head) is that stem's flag and is never a rest.
NEVER: a rest is not refused for standing NEAR a stem (a quarter rest between two notes), for its own upright stroke, for ink a neighbour's
stem only grazes in the middle, or for a beam it sits under; where the ink cannot tell a flag from a rest touching a stem the rule ABSTAINS
and files how close it came. A rest the owner's bar truth names has never been refused by it (`benchmarks/rest-never-on-a-flag-2567-2026-12`).

Joined BY INK (Sean 2026-11-18: *"when joining things or separating things, we use the ink to distinguish or connect, not the boxes"*): the
rest box says where to look and which page strokes are its own ink (`Q.GLYPH_STROKES`); the join is one of those strokes TOUCHING (the stroke
map's contact: within 2 px, `Q.PAGE_STROKE` `touches`) a vertical stroke that carries a notehead, at its end away from the head. Never box
overlap, box edge or centre.

CONVENTION: *"a flag hook hangs from ONE side of the stem tip, a slash crosses both"* (Sean 2026-10-09, page-facts "Beam, flag, slash");
*"A flat-shaped mark joined by ink to a notehead is that note's stem and flag"* (Sean 2026-12-02, page-facts); *"a rest never has a stem"*
(`family_precision` (c)). NOT CONFIRMED: `FLAG_TIP_MAX_SP`, a measurement on Brahms p1 (ten touching strokes 0.38-0.65 sp from the tip; the
nearest non-touching real rest 0.94) with no mid-stem contact by a blob or curve on either plate, so it may only NARROW what it refuses:
it refuses only a touching stroke inside it and abstains on a touching stroke beyond it.

Pure: no `Log`, no `Evidence`, no env. The adjudicator (`family_precision._rest_is_the_flag_of_a_stem`) reads the facts and calls `measure`.
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Set, Tuple

REST_NEVER_ON_A_FLAG_ENV = "OMR_REST_NEVER_ON_A_FLAG"

#: a stem is a vertical at least this long (staff spaces): the stroke map's own cut (`stroke_map.V_MIN_SPACES`, the one `ink_attachment.attachment` uses)
STEM_MIN_SP = 1.5
#: a flag's ink starts within this far of its stem's free end (staff spaces, from the stroke's nearer end to the stem's far end). Measured Brahms p1: the
#: ten touching blob/curve strokes stand 0.38-0.65; the nearest real rest's stroke (not touching) 0.94. NOT CONFIRMED on another publisher.
FLAG_TIP_MAX_SP = 1.0
#: the stroke kinds a flag can be: a blob or a curved piece (a horizontal is a beam, a vertical a stem or a flat's upright, a head is a head)
FLAG_KINDS = ("blob", "curve")


def enabled() -> bool:
    """`OMR_REST_NEVER_ON_A_FLAG`, default ON, landed 2026-12-16 (OFF only when set to `0/false/no/off/empty`)."""
    return os.environ.get(REST_NEVER_ON_A_FLAG_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _dist(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _ends(s: Mapping[str, Any]) -> Optional[List[Tuple[float, float]]]:
    e = s.get("ends") or ()
    if len(e) < 4:
        return None
    return [(float(e[0]), float(e[1])), (float(e[2]), float(e[3]))]


def _centre(s: Mapping[str, Any]) -> Tuple[float, float]:
    b = s["box"]
    return ((float(b[0]) + float(b[2])) / 2.0, (float(b[1]) + float(b[3])) / 2.0)


def stem_ends(strokes: Mapping[int, Mapping[str, Any]], heads: Set[int], j: int) -> Optional[Dict[str, Any]]:
    """A stem stroke `j` that CARRIES a notehead: its head end and its free end (the end away from the head's ink). None where `j` is no stem, no
    head's ink touches it, or its ends are not filed."""
    t = strokes.get(j)
    if t is None or t.get("kind") != "vertical" or float(t.get("length_sp") or 0.0) < STEM_MIN_SP:
        return None
    ends = _ends(t)
    sp = float(t.get("space_px") or 0.0)
    if ends is None or sp <= 0:
        return None
    carried = [int(k) for k, _c in (t.get("touches") or ()) if int(k) in heads and int(k) in strokes]
    if not carried:
        return None
    hy = sum(_centre(strokes[k])[1] for k in carried) / len(carried)
    head_end = min(ends, key=lambda p: abs(p[1] - hy))
    free_end = max(ends, key=lambda p: abs(p[1] - hy))
    return {"stem": j, "heads": sorted(carried), "head_end": head_end, "free_end": free_end, "space_px": sp, "length_sp": float(t["length_sp"])}


def measure(own: Iterable[int], strokes: Mapping[int, Mapping[str, Any]], heads: Iterable[int]) -> Dict[str, Any]:
    """Is a rest box's own ink the flag of a stem that carries a notehead?

    own      page-stroke ordinals the rest box holds (`Q.GLYPH_STROKES`)
    strokes  ordinal -> {kind, box (x0,y0,x1,y1), ends (x0,y0,x1,y1), length_sp, space_px, touches [(ordinal, contact)]}
    heads    ordinals of the ink of the noteheads the cell reads (decided noteheads' own strokes)

    Returns {"state": "flag" | "free" | "cannot_tell", ...}:
      flag         a blob or curve of the box's own ink touches a head-carrying stem within `FLAG_TIP_MAX_SP` of its free end; filed: the stroke, the stem,
                   `tip_gap_sp`, `margin_sp` (> 0 inside the cut) and `head_gap_sp`.
      free         no stroke of the box touches any stem that carries a head (a rest stands free).
      cannot_tell  the ink touches a stem, but not as a flag does (beyond the tip, a stem no head touches, a beam, a head, the box's own stem); `why` and
                   `closest` say how close it came. NEVER refused.
    """
    own_set = {int(o) for o in own if int(o) in strokes}
    heads_set = {int(h) for h in heads}
    out: Dict[str, Any] = {"state": "free", "own": sorted(own_set)}
    if not own_set:
        out["why"] = "no_own_ink"
        return out
    best: Optional[Dict[str, Any]] = None
    seen: List[Dict[str, Any]] = []
    for s in sorted(own_set):
        S = strokes[s]
        for j, _c in (S.get("touches") or ()):
            j = int(j)
            if j in own_set or j not in strokes:
                continue            # the box's own pieces touching each other are one mark's ink, not a join to another mark
            T = strokes[j]
            if T.get("kind") == "horizontal" and S.get("kind") in ("vertical", "blob", "curve", "horizontal") and j not in heads_set:
                seen.append({"stroke": s, "stem": j, "why": "touches_a_beam_or_a_line"})
                continue
            if T.get("kind") != "vertical" or float(T.get("length_sp") or 0.0) < STEM_MIN_SP:
                if j in heads_set:
                    seen.append({"stroke": s, "stem": j, "why": "touches_a_head"})
                continue
            se = stem_ends(strokes, heads_set, j)
            if se is None:
                seen.append({"stroke": s, "stem": j, "why": "touches_a_stem_no_head_is_seen_on"})
                continue
            if s in heads_set or S.get("kind") not in FLAG_KINDS:
                seen.append({"stroke": s, "stem": j, "why": "touches_the_stem_as_a_head_or_a_%s" % S.get("kind")})
                continue
            ends = _ends(S)
            if ends is None:
                seen.append({"stroke": s, "stem": j, "why": "no_ends_filed"})
                continue
            tip = min(_dist(p, se["free_end"]) for p in ends) / se["space_px"]
            hgap = min(_dist(p, se["head_end"]) for p in ends) / se["space_px"]
            cand = {"stroke": s, "ink_kind": S.get("kind"), "stem": j, "stem_len_sp": round(se["length_sp"], 2), "tip_gap_sp": round(tip, 3),
                    "head_gap_sp": round(hgap, 3), "margin_sp": round(FLAG_TIP_MAX_SP - tip, 3), "heads": se["heads"]}
            if tip <= FLAG_TIP_MAX_SP and tip < hgap:
                if best is None or tip < best["tip_gap_sp"]:
                    best = cand
            else:
                cand["why"] = "touches_the_stem_beyond_its_tip"
                seen.append(cand)
    if best is not None:
        out.update(state="flag", **best)
        return out
    if seen:
        out["state"] = "cannot_tell"
        out["why"] = seen[0].get("why")
        out["closest"] = min(seen, key=lambda c: c.get("tip_gap_sp", 99.0))
        out["touched"] = len(seen)
    return out
