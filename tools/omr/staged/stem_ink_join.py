"""ROADMAP 2.375 -- A CHORD IS THE HEADS ON ONE STEM (flag `OMR_CHORD_BY_STEM_INK`, default ON since 2026-12-01). PATH: STAGED.

TWO READERS OF ONE INK DISAGREED (the cause, from Sean's chord-value sheets of 2026-11-30, trace branch `trace-chord-value-undecided`).
`adjudicate_head_stem` (ADJUDICATE) joins a head to a cell `Q.STEM` row whose BOX overlaps the head's BOX; the one beam count
(`beam_strokes.stems_by_ink`, inside `adjudicate_duration`, earlier in ADJUDICATE) finds the same head's stem by INK on the stroke map. Where
the box test found nothing (`no_stem`) the head stood on no stem, and EXPORT's 2.89 refusal (`_chords_whose_value_would_be_voted`), which groups
heads by x when it knows no stem, saw one "chord" of heads with different values and dropped every one of them.

THE RULE, as a musician says it (CLAUDE section 4, Sean 2026-11-18 "when joining things ... we use the ink"):

  a head's stem is the stem whose ink touches the head's ink. Where the bar-level reader found none and the page's stem ink touches the head,
  that is its stem.

NEVER: a stem taken across blank paper (a stroke that only comes near the head -- the map's hair-gap bridge -- is a candidate, not a join); a
barline or another head's stem that merely passes near (it does not touch this head's ink); two different stems at one head (a unison, two
voices: ROADMAP 2.368 / 2.175 keep that answer, this abstains). A refusal records its candidates and how close it came (the gap, in spaces).

THE FACT IT CONNECTS. The stroke map (`Q.STROKE`, GATHER) and the one owner per stroke (`Q.STROKE_OWNER`, ADJUDICATE, decided before
`Q.HEAD_STEM`) are both on the record when the head's stem is decided, so the join is made there (CLAUDE section 6: apply a ruling in the stage
where its fact exists). The stem's identity is the cell `Q.STEM` row that IS that stroke where the finder filed one (so heads joined by box and
heads joined by ink name ONE stem), else the stroke's own row id.

The second half (one stem -> one chord in EXPORT) is `export._chords_whose_value_would_be_voted`'s, read through `enabled()` here.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_CHORD_BY_STEM_INK"

#: The reason word of a head joined to its stem by ink (`Q.HEAD_STEM`).
JOIN_REASON = "stem_by_head_ink"
#: Refusals (abstentions of `Q.HEAD_STEM`, each with candidates and margin).
REFUSE_ONLY_NEAR = "stem_ink_only_near_the_head"
REFUSE_TWO_STEMS = "stem_ink_two_stems"
REFUSE_NONE = "no_stem"

#: A cell `Q.STEM` row is the same stroke when its box and the stroke's box share this much of the narrower one's width and the shorter one's
#: height (the finder and the map draw one ink; their boxes differ by a pixel or two). Structural, not tuned.
SAME_STROKE_MIN_SHARE = 0.5


def enabled() -> bool:
    """`OMR_CHORD_BY_STEM_INK`, default ON since 2026-12-01 (an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


def _share(a0: float, a1: float, b0: float, b1: float) -> float:
    inter = min(a1, b1) - max(a0, b0)
    short = min(a1 - a0, b1 - b0)
    return inter / short if short > 0 and inter > 0 else 0.0


def own_reach(strokes: Sequence[Any], head_box: Sequence[float], other_heads: Sequence[Sequence[float]] = ()) -> set:
    """THIS head's ink and the blobs it runs into (`beam_strokes._head_reach`'s road), never through ANOTHER head's own ink: a stem reached only
    by way of a neighbouring head is the neighbour's (Litolff p8 0/2/5: a whole rest under a half note, their ink run together, took the half
    note's stem)."""
    from . import beam_strokes as BS
    hx, hy, hw, hh = (float(v) for v in head_box[:4])
    theirs = set()
    for hb in other_heads:
        cx, cy = hb[0] + hb[2] / 2.0, hb[1] + hb[3] / 2.0
        if hx <= cx <= hx + hw and hy <= cy <= hy + hh:
            continue                    # the same head boxed twice (Litolff p15 0/1/9: a black and a half box on one head) is not a neighbour
        theirs |= BS._head_ink_ordinals(strokes, hb)
    by = {s.ordinal: s for s in strokes}
    reach = set(BS._head_ink_ordinals(strokes, head_box)) - theirs
    frontier = set(reach)
    for _ in range(BS.ONE_STEM_REACH_HOPS):
        nxt = set()
        for o in frontier:
            for j, _c in by[o].touches:
                t = by.get(j)
                if t is None or j in reach or j in theirs or t.kind not in ("blob", "owned", "contested"):
                    continue
                nxt.add(j)
        reach |= nxt
        frontier = nxt
    return reach


def touches_head_ink(strokes: Sequence[Any], stem: Any, head_box: Sequence[float], other_heads: Sequence[Sequence[float]] = ()) -> bool:
    """The stem stroke (or a piece of its chain) holds the head or touches the head's own ink (`own_reach`: the head's strokes and the blobs
    they run into, never through another head's ink). A bridge across paper is not a touch."""
    from . import beam_strokes as BS
    ink = own_reach(strokes, head_box, other_heads)
    pieces = [stem]
    # the chain's pieces stand in one x-column with the found stroke: a crossing (beam, ledger rung) cut the stem; any piece may be the one at the head
    own_ink = BS._head_ink_ordinals(strokes, head_box)
    for s in strokes:
        if s is stem or s.kind not in ("vertical", "owned", "contested") or s.ordinal in own_ink:
            continue
        if s.box[3] < 4.0 * s.box[2]:
            continue                    # a piece of a stem is upright (never the head's own blob, a beam, a word's letter body)
        if _share(s.box[0], s.box[0] + s.box[2], stem.box[0], stem.box[0] + stem.box[2]) >= SAME_STROKE_MIN_SHARE:
            pieces.append(s)
    for p in pieces:
        if BS._covers_head(p, head_box) or any(j in ink for j, _c in p.touches):
            return True
    return False


def gap_spaces(stem: Any, head_box: Sequence[float]) -> float:
    """Paper between the stroke's box and the head's box, in staff spaces (0 where they meet). For a refusal's margin only."""
    hx, hy, hw, hh = (float(v) for v in head_box[:4])
    bx, by, bw, bh = stem.box
    gx = max(0.0, max(bx, hx) - min(bx + bw, hx + hw))
    gy = max(0.0, max(by, hy) - min(by + bh, hy + hh))
    sp = stem.space_px if getattr(stem, "space_px", 0) > 0 else 1.0
    return round(max(gx, gy) / sp, 3)


def stem_row_of(stroke: Any, stem_rows: Sequence[Tuple[Any, Tuple[float, float, float, float]]]) -> Optional[Any]:
    """The cell `Q.STEM` row that is this stroke (box shares >= `SAME_STROKE_MIN_SHARE` both ways), the tallest (lowest id on a tie); None."""
    sx, sy, sw, sh = stroke.box
    hits = [(r, b) for r, b in stem_rows
            if _share(b[0], b[0] + b[2], sx, sx + sw) >= SAME_STROKE_MIN_SHARE and _share(b[1], b[1] + b[3], sy, sy + sh) >= SAME_STROKE_MIN_SHARE]
    if not hits:
        return None
    return min(hits, key=lambda t: (-t[1][3], t[0].id))


def chord_stem(strokes: Sequence[Any], head_box: Sequence[float], other_heads: Sequence[Sequence[float]]) -> List[Any]:
    """The long stem of a tall chord: an UNCLAIMED vertical stroke longer than one note's stem (`beam_strokes.ONE_STEM_MAX_SPACES`) that
    touches this head's ink AND the ink of at least one other head of the bar. A stem through a four-note chord spanning ten spaces (Brahms p2
    1/10/0, Sean's eighths, tiles 1/3/14) is longer than any single stem; a barline is as long but the barline reader claims it first (claim
    order), it never runs through heads, and a stroke touching only one head is not told from a barline fused to it -- never taken."""
    from . import beam_strokes as BS
    out = []
    for v in strokes:
        if v.kind != "vertical" or v.length <= BS.ONE_STEM_MAX_SPACES:
            continue
        # each head's OWN ink, never the long stroke itself (its centre may fall inside a middle head's box)
        mine = BS._head_ink_ordinals(strokes, head_box) - {v.ordinal}
        t = {j for j, _c in v.touches}
        if not (t & mine):
            continue
        others = [BS._head_ink_ordinals(strokes, hb) - {v.ordinal} - mine for hb in other_heads]
        if any(o and (t & o) for o in others):
            out.append(v)
    return out


def facing_heads(strokes: Sequence[Any], stem: Any, side: Optional[str], other_heads: Sequence[Sequence[float]],
                 head_box: Optional[Sequence[float]] = None, ends: bool = False) -> List[str]:
    """A stem leaves its heads toward ONE free end (the tip). Where the heads on one stroke leave it in OPPOSITE directions -- a head whose stem
    runs down to a head whose stem runs up -- it is two stems of two voices drawn in one line (Litolff merges; p12 0/2/5: two quarters with a
    stem down meeting a half note's stem up), never one chord. Returns the sides read ("up"/"down") when both are present, else []. With
    `ends` (a tall chord's stroke, which the one-stem reader does not read for the other heads either): BOTH ends of the stroke standing in a
    head (within half a head's height) is the same -- a stem with no free end. Not asked of a single stem's stroke: the map cuts a stem at the
    heads it passes (a piece between two heads of one chord has a head at each end, Litolff p16 1/10/1)."""
    from . import beam_strokes as BS
    y0, y1 = stem.box[1], stem.box[1] + stem.box[3]
    boxes = list(other_heads) + ([head_box] if head_box is not None else [])

    def holds(y: float) -> bool:
        return any(hb[1] - 0.5 * hb[3] <= y <= hb[1] + 1.5 * hb[3] and _share(hb[0], hb[0] + hb[2], stem.box[0] - 0.5 * hb[2],
                                                                                stem.box[0] + stem.box[2] + 0.5 * hb[2]) > 0 for hb in boxes)
    if ends and holds(y0) and holds(y1):
        return ["both_ends_in_heads"]
    seen = {side} if side in ("up", "down") else set()
    for hb in other_heads:
        got = BS.stems_by_ink(strokes, hb, None)
        for s, sd in got.get("stems") or ():
            if s.ordinal == stem.ordinal and len(got["stems"]) == 1:
                seen.add(sd)
    return sorted(seen) if len(seen) > 1 else []


def join(strokes: Sequence[Any], head_box: Sequence[float], side: Optional[str],
         other_heads: Sequence[Sequence[float]] = ()) -> Dict[str, Any]:
    """PURE. `{"state": "joined", "stroke": StrokeView, "side", "how"}` or `{"state": "refused", "why", "candidates", "margin"}`.

    `side` is the head's decided stem direction where there is one (it names which end is the tip), else None. The stem is found by
    `beam_strokes.stems_by_ink` (the reader the one beam count already uses), then held to the rule: its ink must touch the head's ink.
    Where that reader finds none, a tall chord's stem (`chord_stem`, `other_heads`: the bar's other head boxes) is the head's stem when it
    is the only one."""
    from . import beam_strokes as BS
    found = BS.stems_by_ink(strokes, head_box, side)
    stems = list(found.get("stems") or ())
    if not stems:
        tall = chord_stem(strokes, head_box, other_heads) if other_heads else []
        if len(tall) == 1:
            facing = facing_heads(strokes, tall[0], None, other_heads, head_box, ends=True)
            if facing:
                return {"state": "refused", "why": REFUSE_TWO_STEMS, "candidates": [tall[0].ordinal], "margin": None, "facing": facing}
            return {"state": "joined", "stroke": tall[0], "side": None, "sides": [], "how": "chord_stem_touches"}
        if len(tall) > 1:
            return {"state": "refused", "why": REFUSE_TWO_STEMS, "candidates": sorted(v.ordinal for v in tall), "margin": None}
        return {"state": "refused", "why": REFUSE_NONE, "candidates": [], "margin": None, "reader": str(found.get("why") or "")}
    ords = {s.ordinal for s, _sd in stems}
    if len(ords) > 1:
        # two different strokes, one each way: one head with a stem up and one down -- two voices (2.368 / 2.175 own it); never forced to one
        return {"state": "refused", "why": REFUSE_TWO_STEMS, "candidates": sorted(ords), "margin": None,
                "sides": sorted(sd for _s, sd in stems)}
    stem, sd = stems[0]
    sides = sorted({sd2 for _s, sd2 in stems})
    if not touches_head_ink(strokes, stem, head_box, other_heads):
        return {"state": "refused", "why": REFUSE_ONLY_NEAR, "candidates": [stem.ordinal], "margin": -gap_spaces(stem, head_box)}
    facing = facing_heads(strokes, stem, sd if len(sides) == 1 else None, other_heads, head_box)
    if facing:
        return {"state": "refused", "why": REFUSE_TWO_STEMS, "candidates": [stem.ordinal], "margin": None, "facing": facing}
    return {"state": "joined", "stroke": stem, "side": sd if len(sides) == 1 else None, "sides": sides,
            "how": "covers" if BS._covers_head(stem, head_box) else "touches"}
