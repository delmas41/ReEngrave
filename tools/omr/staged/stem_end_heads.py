"""ROADMAP 2.179 -- a stem that carries no head is a note we have not seen; look closer at its end. STAGED GATHER (decides nothing).

Sean 2026-10-01 (DECISIONS, the 2.55 rescue): *"if there are stems then there are notes and the note heads will be connected to the
stems."* Sean 2026-10-19 (the detector principle): *"We take a big picture view ... and where it gets really crowded or hard to read.
We look closer."* A reader who sees a stem with nothing at its end does not conclude "no note": he looks again at the end, where the
head must be, and reads the blot that is there as the head. 2.179's census of the red bars (Litolff pp. 1,6,10,13,16) found the
commonest unseen symbol to be exactly that: a black head welded into a thick staff line, boxed by the detector at 0.05-0.25 (under the
production floor) or boxed as a whole/half rest (a black block between two lines), with its stem read by the CV stem finder.

ONE flag, `OMR_STEM_END_HEADS`, default ON (explicit 0/false/no/off disables). Per cell:
  (1) the CV stems of the cell (`line_detection.detect_lines`, the staged stem finder -- the same call the 2.55 rescue makes);
  (2) a stem is ORPHAN when no head box already on the cell (any reader) stands at either of its ends (the 2.55 window);
  (3) for an orphan stem, the SAME detector is re-run on the cell at `FLOOR`; a head-class box is a candidate where its centre sits at
      one END of that stem, on the side the stem convention puts the head (page-facts: stems up -> stem at the head's RIGHT, head at the
      bottom end; stems down -> stem at the head's LEFT, head at the top end). A block rest box (`restWhole` / `restHalf`, production or
      sub-floor) standing there is a candidate too, RE-READ as a black head (a rest never has a stem -- the convention
      `rest_has_a_stem` already refuses the rest by); the box is kept, its class becomes the black head of its staff position, and the
      detector's own class is carried as `read_from`.
  A stem standing inside another mark's box for most of its length (a quarter rest's body, a flat's stem, a clef bar, a dynamic's
      stroke) is that mark's, never an orphan; a whole-class box is never taken (a whole note has no stem); a candidate within about a
      space of a head already seen is never added (the first run's one judged regression: a second box beside a production half note).
  (4) one candidate per stem end (highest score); a candidate standing on a box of another symbol family at least as confident as it
      is dropped (the 2.172 merge rule: never overturn a confident production box); a production box is never changed or removed.
Kept boxes are APPENDED to the cell's `detections` under `READERS.RESCUE_STEM_HEAD` (the 2.53 pattern: every later reader and every
ADJUDICATE gate sees them as any glyph). Refused candidates are abstentions carrying score, class and why.

CONVENTION ASSUMED: every stem carries a head at one end, on the side its direction gives (page-facts "Stems", Sean). WHAT WOULD FALSIFY
IT: Sean's blind tiles on the new boxes (`out/print/2.179-review/`) showing that most are not heads (a stem that is a barline sliver,
a letter's upright, a rest's body). NOT CONFIRMED: `FLOOR` (0.05) and the window sizes are measurements on two plates (Litolff,
Brahms); they may only NARROW (add a candidate behind every gate) until a third publisher confirms them.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .detector_views import _iou          # two boxes' overlap over their union (x0, y0, x1, y1): one copy

STEM_END_HEADS_ENV = "OMR_STEM_END_HEADS"

#: the detector is re-read at this floor on a cell holding an orphan stem (2.172's `READ_FLOOR`; 2.179 census: welded heads 0.05-0.25)
FLOOR = 0.05
#: a head ALREADY at a stem end (makes it not an orphan): staff spaces either side of the stem / along it from the end (a stem is drawn
#: past its head's centre: 2.179 debug cells, heads 0.6-0.75 space from the CV end)
ORPHAN_HALF_WIDTH_SPACES = 0.9
ORPHAN_HALF_HEIGHT_SPACES = 1.0
#: a candidate head's centre at a stem end: across the stem on the convention's side (OWN side up to this far, the other side up to
#: `CROSS_SPACES` for a stem drawn through the head's edge), and this far along the stem from its end
SIDE_SPACES = 1.1
CROSS_SPACES = 0.25
END_SPACES = 1.0
#: a candidate whose centre is this close to a head already seen (across / along, staff spaces) is that head boxed again, or its
#: neighbour in the slot the stacked-head fit gives ONE head: never added (2.179 first run: a second box under a judged half note made
#: `stacked_head_duplicate` refuse the production one -- a confident production box must never be overturned)
BESIDE_ACROSS_SPACES = 0.6
BESIDE_ALONG_SPACES = 1.1
#: a CV stem standing inside another mark's box for at least this share of its length is that mark's own upright (the body of a
#: Breitkopf quarter rest, a flat's stem, a clef's bar, a dynamic's down-stroke), not a note's stem: never an orphan
OWNED_SHARE = 0.5
#: the marks whose box can own an upright stroke
_OWNER_PREFIXES = ("rest", "acc", "clef", "dynamic", "timeSig", "keyFlat", "keySharp", "keyNatural", "brace", "bracket", "repeat")
#: block rest classes that, at a stem end, are a black head boxed in the wrong class
BLOCK_RESTS = ("restWhole", "restHalf")
#: the families a candidate may not stand on when that box is at least as confident (never overturn a confident box)
_OTHER_FAMILY_PREFIXES = ("rest", "acc", "clef", "dynamic", "timeSig", "flag", "keyFlat", "keySharp", "keyNatural", "fermata",
                          "augmentationDot", "articStaccato", "brace", "bracket", "repeat")


def enabled() -> bool:
    """`OMR_STEM_END_HEADS`, default ON (Sean 2026-10-20); an explicit 0/false/no/off disables."""
    return os.environ.get(STEM_END_HEADS_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _box(d: Any) -> Tuple[float, float, float, float]:
    return (float(d.x_canonical), float(d.y_canonical),
            float(d.x_canonical + d.width_canonical), float(d.y_canonical + d.height_canonical))


def _centre(b: Sequence[float]) -> Tuple[float, float]:
    return ((b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0)


def same_ink(a: Sequence[float], b: Sequence[float]) -> bool:
    if _iou(a, b) >= 0.3:
        return True
    ca, cb = _centre(a), _centre(b)
    return (b[0] <= ca[0] <= b[2] and b[1] <= ca[1] <= b[3]) or (a[0] <= cb[0] <= a[2] and a[1] <= cb[1] <= a[3])


def is_head(name: str) -> bool:
    return str(name).startswith("notehead")


def stem_ends(s: Any) -> Tuple[float, float, float]:
    """`(x_centre, y_top, y_bottom)` of a CV stem in the cell's canonical frame."""
    x = float(s.x_canonical) + float(s.width_canonical) / 2.0
    return x, float(s.y_canonical), float(s.y_canonical) + float(s.height_canonical)


def is_orphan(stem: Any, head_boxes: Sequence[Sequence[float]], space: float) -> bool:
    """No head box's centre within the 2.55 window of either end of `stem`."""
    x, yt, yb = stem_ends(stem)
    dx, dy = ORPHAN_HALF_WIDTH_SPACES * space, ORPHAN_HALF_HEIGHT_SPACES * space
    for b in head_boxes:
        cx, cy = _centre(b)
        if abs(cx - x) <= dx and (abs(cy - yt) <= dy or abs(cy - yb) <= dy):
            return False
    return True


def owned_by_a_mark(stem: Any, owners: Sequence[Sequence[float]], space: float) -> bool:
    """The stem's x is inside an owner box (with a tenth of a space to spare) and the box covers `OWNED_SHARE` of its length."""
    x, yt, yb = stem_ends(stem)
    pad = 0.1 * space
    length = max(yb - yt, 1.0)
    for b in owners:
        if b[0] - pad <= x <= b[2] + pad:
            if max(0.0, min(yb, b[3]) - max(yt, b[1])) >= OWNED_SHARE * length:
                return True
    return False


def stems_another_mark_owns(stems: Sequence[Any], existing: Sequence[Any], space: float, own_ink: Any) -> List[Tuple[Any, str]]:
    """ROADMAP 2.737: `(stem, the owner box's class)` of every stem with no head at an end that `candidates_for_cell` leaves alone because another mark's
    box owns it (the ones `own_ink` frees are not here)."""
    heads = [_box(d) for d in existing if is_head(d.smufl_name)]
    owners = [d for d in existing if str(d.smufl_name).startswith(_OWNER_PREFIXES) and float(d.confidence) >= 0.25]
    out: List[Tuple[Any, str]] = []
    for s in stems:
        if not is_orphan(s, heads, space):
            continue
        by = next((str(d.smufl_name) for d in owners if owned_by_a_mark(s, [_box(d)], space)), None)
        if by is not None and not own_ink.stem(s):
            out.append((s, by))
    return out


def at_stem_end(b: Sequence[float], stem: Any, space: float) -> Optional[str]:
    """`"bottom"` (stem up: head at the bottom end, LEFT of the stem), `"top"` (stem down: head at the top end, RIGHT of the stem), or
    None. A head's centre is beside the stem by about half a head width, so the own-side band is wide and the far side narrow."""
    x, yt, yb = stem_ends(stem)
    cx, cy = _centre(b)
    own, cross, along = SIDE_SPACES * space, CROSS_SPACES * space, END_SPACES * space
    if abs(cy - yb) <= along and x - own <= cx <= x + cross:
        return "bottom"
    if abs(cy - yt) <= along and x - cross <= cx <= x + own:
        return "top"
    return None


def black_head_class(cy: float, top_y: float, half_step: float) -> str:
    """The black head spelling for a centre at canonical y `cy` (staff position by the cell's own lines)."""
    steps = int(round((cy - top_y) / half_step))
    return "noteheadBlackOnLine" if steps % 2 == 0 else "noteheadBlackInSpace"


def candidates_for_cell(stems: Sequence[Any], existing: Sequence[Any], rerun: Sequence[Any], grid: Tuple[float, float],
                        own_ink: Any = None) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], int]:
    """Pure: `(kept, refused, n_orphans)`. `existing` = the cell's detections so far (any reader), `rerun` = the detector at `FLOOR`.
    Each kept dict: `det` (the detection, class possibly re-read), `stem_index`, `end`, `read_from` (detector class), `score`.
    `own_ink` (ROADMAP 2.737 rule 1; None = today): an object that reads the page's ink -- `stem(s)`: does this stroke end in a solid notehead
    (then no box owns it); `head(box)`: does a solid notehead stand on a stem there (then no box refuses it)."""
    top_y, half_step = grid
    space = 2.0 * half_step
    heads = [_box(d) for d in existing if is_head(d.smufl_name)]
    owners = [_box(d) for d in existing if str(d.smufl_name).startswith(_OWNER_PREFIXES) and float(d.confidence) >= 0.25]
    orphans = [i for i, s in enumerate(stems) if is_orphan(s, heads, space)
               and (not owned_by_a_mark(s, owners, space) or (own_ink is not None and own_ink.stem(s)))]
    if not orphans:
        return [], [], 0
    others = [(_box(d), float(d.confidence)) for d in existing
              if str(d.smufl_name).startswith(_OTHER_FAMILY_PREFIXES) and not str(d.smufl_name).startswith(BLOCK_RESTS)]
    pool: List[Tuple[Any, bool]] = []          # (detection, is a production/earlier box re-read)
    for d in existing:
        if str(d.smufl_name).startswith(BLOCK_RESTS):
            pool.append((d, True))
    for d in rerun:
        n = str(d.smufl_name)
        if n.startswith("noteheadWhole"):
            continue                           # a whole note has no stem (page-facts): a whole-class box at a stem end is not one
        if (is_head(n) and float(d.confidence) < 0.25) or n.startswith(BLOCK_RESTS):
            if any(same_ink(_box(d), _box(e)) and str(e.smufl_name).startswith(BLOCK_RESTS) for e, _ in pool):
                continue                       # the rest the record already holds, boxed again
            pool.append((d, False))
    best: Dict[Tuple[int, str], Dict[str, Any]] = {}
    refused: List[Dict[str, Any]] = []
    for d, from_record in pool:
        b = _box(d)
        if any(same_ink(b, h) for h in heads):
            continue                           # a head already stands on this ink (it is not unseen)
        cx, cy = _centre(b)
        beside = any(abs(cx - hx) <= BESIDE_ACROSS_SPACES * space and abs(cy - hy) <= BESIDE_ALONG_SPACES * space
                     for hx, hy in (_centre(h) for h in heads))
        for si in orphans:
            end = at_stem_end(b, stems[si], space)
            if end is None:
                continue
            conf = float(d.confidence)
            if beside:
                refused.append({"det": d, "why": "beside_a_seen_head", "score": conf, "stem_index": si, "end": end})
                continue
            blocker = next((oc for ob, oc in others if same_ink(b, ob) and oc >= conf), None)
            if blocker is not None and not (own_ink is not None and own_ink.head(b)):
                refused.append({"det": d, "why": "another_mark_stronger", "score": conf, "stem_index": si, "end": end})
                continue
            k = (si, end)
            if k not in best or conf > best[k]["score"]:
                best[k] = {"det": d, "stem_index": si, "end": end, "read_from": str(d.smufl_name), "score": conf,
                           "from_record": from_record}
    kept: List[Dict[str, Any]] = []
    for k in sorted(best):
        cand = best[k]
        if any(same_ink(_box(cand["det"]), _box(o["det"])) for o in kept):
            continue                           # one ink at two stem ends: once
        d = cand["det"]
        if not is_head(d.smufl_name):
            import dataclasses
            cy = _centre(_box(d))[1]
            d = dataclasses.replace(d, smufl_name=black_head_class(cy, top_y, half_step), category="notehead")
        cand["det"] = d
        kept.append(cand)
    return kept, refused, len(orphans)


def orphan_indices(stems: Sequence[Any], existing: Sequence[Any], space: float, own_ink: Any = None) -> List[int]:
    """The orphan stems `candidates_for_cell` looks at (no head at an end, not another mark's upright; `own_ink` as there)."""
    heads = [_box(d) for d in existing if is_head(d.smufl_name)]
    owners = [_box(d) for d in existing if str(d.smufl_name).startswith(_OWNER_PREFIXES) and float(d.confidence) >= 0.25]
    return [i for i, s in enumerate(stems) if is_orphan(s, heads, space)
            and (not owned_by_a_mark(s, owners, space) or (own_ink is not None and own_ink.stem(s)))]


# ---------------------------------------------------------------------------------------------------------------------------------------
# lane-stem-end-head (Sean approved 2026-10-29): the head at an orphan stem's end READ from the page's own ink, beside the detector re-run.
#
# CAUSE (lane-barlines-1029, DECISIONS 2026-10-29): Litolff p9's real quarter at page px (1734, 2385) was found only by the 0.05 re-run;
# OFF it gave a 0.074 box, and with the corrected barline the cell crop starts at 1470 instead of 1526 and the re-run finds nothing. A
# 0.07 detector guess flips with any crop change: it is not reading. So the head is read where the convention puts it, on the PAGE
# raster GATHER already holds (`pws.page.binary`, no new image pass), with the head reader landed for fill (`head_ink.read_head_ink`:
# line-only trim, 1.6 sp cap), and the re-run kept only as a second witness.
#
# Flag `OMR_STEM_END_HEAD_INK`, default ON (Sean 2026-10-29; an explicit 0/false/no/off disables). Per orphan stem end:
#   * a head-sized SEED box (`HEAD_WIDTH_SPACES` x `HEAD_HEIGHT_SPACES`, the convention's head, from the staff space) on the side the
#     stem's direction gives (up-stem: head at the BOTTOM end, LEFT of the stem; down-stem: at the TOP end, RIGHT of it), centred on
#     the tip; `head_ink.read_head_ink` trims it to the head's own ink;
#   * it is a head only where the trimmed ink is ONE head (`not_one_head` None), OVAL (wider than tall, head-tall across at least a
#     head's minimum, `head_ink.MIN_SPACES`), ATTACHED (its stem-side edge within `CROSS_SPACES` of the stem, its centre at the end by
#     `at_stem_end`) and its fill read ('hollow' / 'filled');
#   * ink and re-run AGREE (same ink) -> the re-run's box is kept (as before); ink alone -> a box built on the trimmed ink; re-run alone
#     where the ink reads no head, or the two on different ink, or one head read at BOTH ends of one stem -> ABSTAIN with the
#     candidates (nothing appended);
#   * ink another mark of the cell already holds (an `_OTHER_FAMILY_PREFIXES` box at the production floor, or a head already seen) is
#     never taken.
# CONVENTION ASSUMED: a head stands at its stem's end on the side the stem's direction gives, an oval ~1.3 x 1.0 sp (page-facts "Stems";
# benchmarks/omr-notehead-width-2026-09). WHAT WOULD FALSIFY IT: Sean's blind tiles on ink-only heads showing beam ends, clef bodies,
# dynamics or tremolo slashes read as one head (2.210's list). NOT CONFIRMED beyond Litolff + Brahms.

STEM_END_HEAD_INK_ENV = "OMR_STEM_END_HEAD_INK"
#: the convention's head (benchmarks/omr-notehead-width-2026-09: 1.3-1.4 sp wide, one space tall); the seed only -- the ink trims it
HEAD_WIDTH_SPACES = 1.3
HEAD_HEIGHT_SPACES = 1.0
#: the production floor: another mark's box below it is not a claim on the ink
CLAIM_FLOOR = 0.25


def ink_enabled() -> bool:
    """`OMR_STEM_END_HEAD_INK`, default ON (Sean 2026-10-29); an explicit 0/false/no/off disables."""
    return os.environ.get(STEM_END_HEAD_INK_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def seed_box(stem_x: float, tip_y: float, end: str, space: float) -> Tuple[float, float, float, float]:
    """Page px seed for the head at `end` of a stem at x `stem_x`: bottom end -> LEFT of the stem, top end -> RIGHT of it."""
    w, h = HEAD_WIDTH_SPACES * space, HEAD_HEIGHT_SPACES * space
    if end == "bottom":
        return (stem_x - w, tip_y - h / 2.0, stem_x, tip_y + h / 2.0)
    return (stem_x, tip_y - h / 2.0, stem_x + w, tip_y + h / 2.0)


class _PageStem:
    """A stem in PAGE px, shaped like a detection, so `at_stem_end` reads it unchanged."""
    def __init__(self, x: float, yt: float, yb: float):
        self.x_canonical, self.y_canonical, self.width_canonical, self.height_canonical = x, yt, 0.0, yb - yt


def ink_head_at_end(page_binary: Any, stem_page: Tuple[float, float, float], end: str, space_px: float,
                    foreign_boxes: Sequence[Sequence[float]], slit_fn: Any, window_fn: Any = None) -> Dict[str, Any]:
    """Pure: the head read from the page ink at `end` ('bottom' | 'top') of a stem `(x, y_top, y_bottom)` in page px.
    Returns `{"head": bool, "why": None | reason, "trimmed", "value", "extent_sp", "oval_width_sp", "seed"}`."""
    from . import head_ink
    x, yt, yb = stem_page
    sp = float(space_px)
    seed = seed_box(x, yb if end == "bottom" else yt, end, sp)
    out: Dict[str, Any] = {"head": False, "why": None, "trimmed": None, "value": None, "extent_sp": None,
                           "oval_width_sp": None, "seed": [round(v, 1) for v in seed]}
    got = head_ink.read_head_ink(page_binary, seed, sp, foreign_boxes, slit_fn, window_fn)
    if got is None:
        out["why"] = "no_raster"
        return out
    out.update(trimmed=got.get("trimmed"), value=got.get("value"), extent_sp=got.get("extent_sp"),
               oval_width_sp=got.get("oval_width_sp"), rim_box=got.get("rim_trimmed") or got.get("trimmed"),
               rim_extent_sp=got.get("rim_extent_sp"))
    if got.get("trimmed") is None:
        out["why"] = "no_head_ink"
        return out
    if got.get("not_one_head") == "too_small" and _rim_head_sized(got):
        # Round 3 (Sean's r2 tile 7, "too rectangular to capture the full bite whose ink overlaps the staff lines"): the line-only trim
        # takes a black head in a space down to ~0.6 sp (its rim lies on both lines); with that rim it is head-sized, so it is one head
        out["rim_rescued"] = True
        got = dict(got, not_one_head=None)
        got["value"], got["margin"], _w = head_ink.fill_from_slit(got.get("slit"))
        out["value"] = got["value"]
    if got.get("not_one_head"):
        out["why"] = "not_one_head:" + str(got["not_one_head"])
        return out
    w_sp, h_sp = got["extent_sp"]
    if out.get("rim_rescued"):
        h_sp = float(got["rim_extent_sp"][1])
    if w_sp < h_sp or (got.get("oval_width_sp") or 0.0) < head_ink.MIN_SPACES:
        out["why"] = "not_oval"
        return out
    tx0, _ty0, tx1, _ty1 = got["trimmed"]
    cross = CROSS_SPACES * sp
    attached = (tx1 >= x - cross) if end == "bottom" else (tx0 <= x + cross)
    if not attached or at_stem_end(got["trimmed"], _PageStem(x, yt, yb), sp) != end:
        out["why"] = "not_at_stem_end"
        return out
    # Round 2 (Sean's tiles 8 and 11: part of a flat, a flag): a head's stem stands at its EDGE on the convention side (up-stem: the head's
    # right edge; down-stem: its left edge), so the head's ink never runs on past the stem by more than a stem drawn through its edge
    # (`CROSS_SPACES`, the band `at_stem_end` already allows). A flat's bowl hangs on the far side of its own stem (stem LEFT, bowl right),
    # and a flag leaves the stem tip on the far side -- the "stem" then stands INSIDE the ink. Measured, not tuned: Litolff p4 real quarter
    # 0.16 sp past, the flat 0.50, the flag 0.28 (narrow margin; the far-side reach is filed on every read for the next look).
    far = ((tx1 - x) if end == "bottom" else (x - tx0)) / sp
    out["far_side_sp"] = round(far, 3)
    if far > CROSS_SPACES:
        out["why"] = "stem_inside_the_ink"
        return out
    if got.get("value") is None:
        out["why"] = "fill_unread"
        return out
    out["head"] = True
    return out


def _rim_head_sized(got: Dict[str, Any]) -> bool:
    """The trimmed head with its rim rows back (`head_ink.trim_head`'s `rim_extent_sp`) is at least a head's minimum both ways and no
    taller than the cap: only the line-only trim made it 'too_small'."""
    from . import head_ink
    rim = got.get("rim_extent_sp")
    if not rim:
        return False
    w, h = float(rim[0]), float(rim[1])
    cap = head_ink.MAX_HEIGHT_SPACES_V2 if head_ink.trim_line_only_v2() else head_ink.MAX_HEIGHT_SPACES
    return w >= head_ink.MIN_SPACES and head_ink.MIN_SPACES <= h <= cap


def combine(det_box_page: Optional[Sequence[float]], ink: Optional[Dict[str, Any]]) -> Tuple[str, str]:
    """Pure: `(verdict, why)` for one stem end -- `agree` (keep the re-run box), `ink_only` (a box on the ink), `abstain`, or `none`."""
    ink_head = bool(ink and ink.get("head"))
    if det_box_page is not None and ink_head:
        if same_ink(det_box_page, ink["trimmed"]):
            return "agree", "ink_and_rerun_same_ink"
        return "abstain", "ink_and_rerun_on_different_ink"
    if det_box_page is not None:
        return "abstain", "rerun_only_ink_reads:" + str((ink or {}).get("why"))
    if ink_head:
        return "ink_only", "ink_only"
    return "none", str((ink or {}).get("why"))


def ink_head_class(value: str, cy: float, top_y: float, half_step: float) -> str:
    """The head class for an ink-read head: its fill ('filled' black, 'hollow' half -- it has a stem) at its staff position."""
    black = black_head_class(cy, top_y, half_step)
    return black if value == "filled" else black.replace("noteheadBlack", "noteheadHalf")


# ---------------------------------------------------------------------------------------------------------------------------------------
# lane-stem-end-head ROUND 2 (Sean 2026-10-29 tiles, out/print/stem-end-head/answers.json): ink-only heads were 4/7 real; the junk was a
# bar number (Brahms p14 "263"), key-signature flats in a system's first bar (Litolff p4) and a flag.
#
# CAUSE: the ink read runs EARLY in GATHER (beside the 0.05 re-run, before every per-box reader, which must measure its box), while the
# key/clef/meter claims, the arc claim and the whole-rest tier are filed or settled LATER (the register's claims at the end of GATHER, the
# stroke owner in ADJUDICATE). The read cannot move after them without its box missing every per-box GATHER reader (positions, ink,
# ownership: the gather order rule), so the DECISION moved instead: an ink-only head is a CANDIDATE in GATHER, and ADJUDICATE
# (`notehead_precision`) refuses it where any `Q.CLAIMED_AREA` row (any owner -- so a word claim counts the day it lands) or a claiming
# tier of the stroke owner holds its ink, and writes the rest GUESSED (blue) with candidates.

#: the stroke owner's claiming families (its tier 0, and the whole rest that claims before heads, Sean 2026-10-29)
CLAIM_FAMILIES = ("clef", "meter", "key_signature", "leading_column", "arc_trace", "barline", "whole_rest")
#: share of the box held by a claim (`claims.INSIDE_SHARE_MIN`, the register's one cut, restated: this module imports nothing)
CLAIM_SHARE_MIN = 0.5


def is_ink_only(detail: Optional[Dict[str, Any]]) -> bool:
    """A `Q.GLYPH_BOX` detail of a head the page ink alone read: at a stem end (`OMR_STEM_END_HEAD_INK`, verdict `ink_only`), or a
    chord's other hollow head on a boxed head's stem (ROADMAP 2.444, `CHORD_RING_SOURCE`), or a hollow head found by its likeness to the
    page's own half-note heads (ROADMAP 2.603, `PAGE_OWN_HOLLOW_SOURCE`). ADJUDICATE holds each as GUESSED (blue)."""
    d = detail or {}
    return ((d.get("source") == "stem_end_head" and d.get("ink_verdict") == "ink_only")
            or d.get("source") in (CHORD_RING_SOURCE, PAGE_OWN_HOLLOW_SOURCE))


def _share_inside(box: Sequence[float], area: Sequence[float]) -> float:
    w, h = float(box[2]) - float(box[0]), float(box[3]) - float(box[1])
    if w <= 0 or h <= 0:
        return 0.0
    iw = min(float(box[2]), float(area[2])) - max(float(box[0]), float(area[0]))
    ih = min(float(box[3]), float(area[3])) - max(float(box[1]), float(area[1]))
    return max(0.0, iw) * max(0.0, ih) / (w * h)


def claims_holding(rows: Sequence[Any], key: str, box_page: Optional[Sequence[float]], box_strokes: Optional[Sequence[int]],
                   cell: Optional[int]) -> List[Tuple[Any, Dict[str, Any]]]:
    """Pure: every `Q.CLAIMED_AREA` row, ANY owner, that holds the box `key` -- `unit: area`: the register measured at least
    `CLAIM_SHARE_MIN` of the box's ink inside it (or named it); where it measured nothing for the box (a claim filed before the box
    existed, e.g. the barline column), the share of the box's page area inside it. `unit: ink`: at least `CLAIM_SHARE_MIN` of the
    box's strokes (`Q.GLYPH_STROKES`, ordinals of its own `cell`) are the claim's (values `[ord, ...]` of the row's cell, or the arc
    claim's `[[cell, ord], ...]`). Decides nothing."""
    out: List[Tuple[Any, Dict[str, Any]]] = []
    mine = set(int(o) for o in (box_strokes or ()))
    for r in rows or ():
        d = getattr(r, "detail", None) or {}
        v = getattr(r, "value", None)
        if not isinstance(v, (list, tuple)) or (key and d.get("owner_glyph") == key):
            continue
        if d.get("unit") == "ink":
            if not mine:
                continue
            got = set()
            for it in v:
                if isinstance(it, (list, tuple)) and len(it) == 2:
                    if cell is not None and int(it[0]) == int(cell):
                        got.add(int(it[1]))
                elif isinstance(it, (int, float)) and d.get("cell") == cell:
                    got.add(int(it))
            share = len(got & mine) / float(len(mine))
            if share >= CLAIM_SHARE_MIN:
                out.append((r, {"unit": "ink", "owner": d.get("owner"), "share": round(share, 3)}))
            continue
        if d.get("unit") != "area":
            continue
        e = (d.get("boxes_inside") or {}).get(key)
        if e:
            share, how = (1.0 if e.get("named") else float(e.get("ink_share_inside", 0.0))), "ink_share"
        elif box_page is not None and len(v) == 4:
            share, how = _share_inside(box_page, v), "box_share"
        else:
            continue
        if share >= CLAIM_SHARE_MIN:
            out.append((r, {"unit": "area", "owner": d.get("owner"), "share": round(share, 3), "how": how}))
    return out


def stroke_claim(entry: Optional[Sequence[Any]]) -> Optional[str]:
    """Pure: the stroke owner's box entry `(verdict, lost)` -> the claiming family that took the box's ink, or None: the box owns nothing
    (`refused` / `contested`) and a stroke it covers was DECIDED to a claiming family (`CLAIM_FAMILIES`)."""
    if not entry or len(entry) < 2 or entry[0] not in ("refused", "contested"):
        return None
    for x in entry[1] or ():
        if len(x) >= 3 and x[1] == "decided" and x[2] in CLAIM_FAMILIES:
            return str(x[2])
    return None


# ---------------------------------------------------------------------------------------------------------------------------------------
# ROADMAP 2.438 -- A HOLLOW HEAD IS A HEAD: found by its ring of ink at its stem's end; the box (or the stem finder) only says where to look.
#
# Sean 2026-12-11 ("Themes 1 and 2", after the 2.435 scoreboard): ~72 of Litolff's 102 unread bars are hollow half notes, filed under
# three refusal names (too_narrow / owned by another staff / narrowed). Traced from GATHER to the file on the 20261210-night record
# (benchmarks/hollow-head-is-a-head-2026-12/FINDINGS.md), the detector drew no hollow box for them and the one reader that looks for a
# head the detector missed -- this module's stem-end ink read -- lost them in two places, both built for a BLACK head:
#   (1) THE STEM IS NEVER SEEN. A slanted Litolff half has thick walls; on the staff-erased cell its wall is a vertical run ~2 sp tall
#       standing ~0.8 sp from the real stem, so the stem finder's accidental pair rule (`line_detection._drop_paired_strokes`) drops
#       BOTH as a sharp's two strokes. 2.169 exempts a stroke that ends in a detected head -- and there is no head box, so nothing
#       exempts it. The same for 2.155's cell-edge repair (a half against the barline of a narrow bar). No stem -> no orphan -> no look.
#   (2) THE SEED SITS PAST THE HEAD. The seed is centred on the CV tip, where a black head is read; a hollow head's stem runs through
#       its thick wall to the far rim (or into the line under it), so the seed lands half a space past the head, the trim's row window
#       cuts the head's near half off, and the piece left reads FILLED and 0.8 x 0.4 sp. The box built on it is a black head a space
#       too narrow, refused `too_narrow` at ADJUDICATE while the duration reader already reads it a half (`hollow_head_bare_stem`).
#
# THE RULE (flag `OMR_HOLLOW_HEAD_AT_STEM_END`, default ON): at a stem end a hollow head is its RING OF INK -- one head-sized oval with
# white inside, on the side the stem's direction gives (page-facts "Stems") -- wherever along the stem's last space it sits; and a
# stroke the stem finder refused ONLY for want of a head box (the pair rule, the cell edge) is a stem where such a ring stands at its
# end. Both take a HOLLOW read only: a filled blob at a refused stroke's end is what the pair rule exists for (a flat's filled bowl),
# and a black head's tip read is left exactly as it was.
# NEVER: a ring a whole rest, a letter (o, a, d, e), a tie end, a natural's box or the inside of a clef makes -- the read must be ONE
# head (head_ink's size gates), wider than tall (`not_oval`), its stem-side edge at the stem (`stem_inside_the_ink`), and every
# later claim (words, dynamics, clef/key, arcs, whole rests) still refuses the box at ADJUDICATE (`stem_end_ink_claimed`).
# CONVENTION ASSUMED: a half note's head stands at its stem's end and its stem touches it (page-facts "Stems"; Sean 2026-10-09 "a
# hollow note with nothing on the stem is always a half note"). WHAT WOULD FALSIFY IT: a ring read here that the print shows is a
# natural's box, a letter or a clef's loop, or a head written a step off its staff step. NOT CONFIRMED beyond Litolff + Brahms.

HOLLOW_AT_STEM_END_ENV = "OMR_HOLLOW_HEAD_AT_STEM_END"
#: the stem finder's refusals a head box would have lifted (2.169's pair exemption, 2.155's `edge_head`): `line_detection.RUN_*` spellings
REFUSED_FOR_WANT_OF_A_HEAD = ("PAIRED with a neighbour (the accidental rule)", "at a CELL EDGE (0.8 spaces)")
#: how far back along the stem from its CV tip the seed is moved (staff spaces): a hollow head's centre is up to ~3/4 space inside the
#: tip (its stem runs through the wall to the far rim and on into a line); never past one space, where `at_stem_end` stops
RESEED_STEPS_SP = (0.25, 0.5, 0.75)


def hollow_enabled() -> bool:
    """`OMR_HOLLOW_HEAD_AT_STEM_END`, DEFAULT ON (ROADMAP 2.438, landed 2026-12-12); unset = ON, 0/false/no/off/empty disables."""
    return os.environ.get(HOLLOW_AT_STEM_END_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


class RefusedStroke:
    """A stroke the stem finder refused for want of a head box, shaped like a stem detection (canonical cell frame, `x/y/w/h`)."""
    refused_for_want_of_a_head = True

    def __init__(self, x: float, y: float, w: float, h: float, outcome: str):
        self.x_canonical, self.y_canonical, self.width_canonical, self.height_canonical = float(x), float(y), float(w), float(h)
        self.outcome = outcome


def strokes_refused_for_want_of_a_head(candidates: Sequence[Any]) -> List[RefusedStroke]:
    """Pure: the stem finder's candidates (`line_detection.VerticalRunCandidate`) refused only by the pair rule or the cell edge."""
    return [RefusedStroke(c.x, c.y, c.w, c.h, c.outcome) for c in candidates or ()
            if getattr(c, "outcome", None) in REFUSED_FOR_WANT_OF_A_HEAD]


def _is_hollow_head(read: Optional[Dict[str, Any]]) -> bool:
    return bool(read and read.get("head") and read.get("value") == "hollow")


def _area(b: Optional[Sequence[float]]) -> float:
    return 0.0 if not b else max(0.0, float(b[2]) - float(b[0])) * max(0.0, float(b[3]) - float(b[1]))


#: a half note's white inside leans with its head (engraved heads tilt up to the right): an enclosed white whose long axis stands
#: between these angles above the horizontal and is at least this much longer than wide. A natural's or sharp's enclosed white is an
#: upright box (~90 or 0 degrees), a digit's or a letter's round (~1:1). Measured on 100 rings read in Litolff pp1-16 and judged on
#: the print (benchmarks/hollow-head-is-a-head-2026-12): 57/64 real heads lean, 2/36 non-heads do. CONVENTION ASSUMED, NOT CONFIRMED.
HOLE_LEAN_DEG = (10.0, 60.0)
HOLE_ELONGATION = 1.6
HOLE_MIN_WIDTH_SP = 0.25


def enclosed_whites(page_binary: Any, box: Sequence[float], space_px: float) -> List[Dict[str, float]]:
    """Pure: every white region enclosed by ink inside `box` (page px, 1 px margin) on the page raster -- never the line-erased
    one, where a line through the head opens its inside to the paper. Each: area px, width/height sp, the long axis's angle above
    the horizontal (degrees) and its elongation (long/short axis, second moments)."""
    import math
    import numpy as np
    from scipy import ndimage
    x0, y0, x1, y1 = (int(round(float(v))) for v in box)
    x0, y0, x1, y1 = max(0, x0 - 1), max(0, y0 - 1), x1 + 1, y1 + 1
    sub = np.asarray(page_binary)[y0:y1, x0:x1] != 0
    if sub.size == 0:
        return []
    lab, n = ndimage.label(sub)                              # 4-connected white
    H, W = sub.shape
    sp = float(space_px)
    out: List[Dict[str, float]] = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None or sl[0].start == 0 or sl[1].start == 0 or sl[0].stop >= H or sl[1].stop >= W:
            continue                                         # touches the margin: open to the paper
        ys, xs = np.nonzero(lab[sl] == i)
        if len(xs) < 4:
            continue
        mx, my = xs.mean(), ys.mean()
        mu20, mu02, mu11 = ((xs - mx) ** 2).mean(), ((ys - my) ** 2).mean(), ((xs - mx) * (ys - my)).mean()
        ang = -0.5 * math.degrees(math.atan2(2 * mu11, mu20 - mu02))
        d = math.sqrt(4 * mu11 ** 2 + (mu20 - mu02) ** 2)
        l1, l2 = (mu20 + mu02) / 2 + d / 2, max((mu20 + mu02) / 2 - d / 2, 1e-6)
        out.append(dict(area=float(len(xs)), width_sp=(sl[1].stop - sl[1].start) / sp,
                        height_sp=(sl[0].stop - sl[0].start) / sp, angle_deg=ang, elongation=math.sqrt(l1 / l2)))
    return sorted(out, key=lambda h: -h["area"])


#: a half note's ring is a head's width: the narrowest new ring judged a head on the print was 1.16 sp wide, the widest not-a-head
#: refused by it 0.95 sp (Litolff census, 92 rings; ours)
RING_MIN_WIDTH_SP = 1.1


def new_ring_holds(page_binary: Any, read: Dict[str, Any], space_px: float) -> bool:
    """Pure: a ring this reader adds (re-seeded, or at a refused stroke) is a head's width and its inside leans."""
    w = float((read.get("extent_sp") or (0.0, 0.0))[0])
    return w >= RING_MIN_WIDTH_SP and inside_leans(page_binary, _ring_box(read), space_px)


def inside_leans(page_binary: Any, box: Sequence[float], space_px: float) -> bool:
    """Pure: the ring's white inside leans like a half note's head (`HOLE_*`); never true of an upright box or a round hole."""
    lo, hi = HOLE_LEAN_DEG
    return any(lo <= h["angle_deg"] <= hi and h["elongation"] >= HOLE_ELONGATION and h["width_sp"] >= HOLE_MIN_WIDTH_SP
               for h in enclosed_whites(page_binary, box, space_px))


#: a re-run box holds one ring only where it is no more than this much (staff spaces) wider or taller than the ring's own ink (ours)
ONE_RING_SLACK_SP = 0.75


def box_is_one_ring(box: Sequence[float], read: Dict[str, Any], space_px: float) -> bool:
    """Pure: the box (page px) is the ring's own head box -- not more than `ONE_RING_SLACK_SP` wider or taller than the ring's ink.
    Never true of a box over two heads on one stem or over a head and its stem."""
    r = _ring_box(read)
    slack = ONE_RING_SLACK_SP * float(space_px)
    return ((float(box[2]) - float(box[0])) <= (float(r[2]) - float(r[0])) + slack
            and (float(box[3]) - float(box[1])) <= (float(r[3]) - float(r[1])) + slack)


def _ring_box(read: Dict[str, Any]) -> Sequence[float]:
    return read.get("rim_box") or read["trimmed"]


def hollow_head_at_end(page_binary: Any, stem_page: Tuple[float, float, float], end: str, space_px: float,
                       foreign_boxes: Sequence[Sequence[float]], slit_fn: Any, window_fn: Any = None,
                       tip: Optional[Dict[str, Any]] = None, tip_must_lean: bool = False) -> Dict[str, Any]:
    """Pure: the head at `end` of a stem read for a hollow RING (ROADMAP 2.438). `tip` is `ink_head_at_end`'s read at the CV tip
    (computed when None). A hollow head read at the tip is returned as it is. Otherwise the seed is moved back along the stem
    (`RESEED_STEPS_SP`) and the largest HOLLOW one-head read whose centre still stands at this end of the REAL stem is returned, with
    `reseeded_sp` and `tip_why` / `tip_value` on it -- where the tip read a head, only a ring holding that head's ink (the same head,
    seen whole). Every re-seeded ring, and the tip's ring when `tip_must_lean` (a stroke the stem finder refused), must show a
    white inside that LEANS like a half note's head (`inside_leans`). Anything else returns the tip read unchanged: a black head is
    never re-read here."""
    if tip is None:
        tip = ink_head_at_end(page_binary, stem_page, end, space_px, foreign_boxes, slit_fn, window_fn)
    if _is_hollow_head(tip) and (not tip_must_lean or new_ring_holds(page_binary, tip, space_px)):
        return tip
    x, yt, yb = stem_page
    sp = float(space_px)
    real = _PageStem(x, yt, yb)
    best: Optional[Dict[str, Any]] = None
    for k in RESEED_STEPS_SP:
        d = k * sp
        if yb - yt - d < 1.0 * sp:
            break                                          # never walk a short stroke's whole length
        shifted = (x, yt, yb - d) if end == "bottom" else (x, yt + d, yb)
        r = ink_head_at_end(page_binary, shifted, end, sp, foreign_boxes, slit_fn, window_fn)
        if not _is_hollow_head(r) or at_stem_end(r["trimmed"], real, sp) != end:
            continue
        if not new_ring_holds(page_binary, r, sp):
            continue                                       # a natural's box, a digit's round, a sliver: never a head's ring
        if tip.get("head") and tip.get("trimmed"):
            tcx, tcy = _centre(tip["trimmed"])
            rb = r["trimmed"]
            if not (rb[0] <= tcx <= rb[2] and rb[1] <= tcy <= rb[3]):
                continue                                   # another ring than the head the tip read
        if best is None or _area(r.get("rim_box") or r["trimmed"]) > _area(best.get("rim_box") or best["trimmed"]):
            best = dict(r, reseeded_sp=k)
    if best is None:
        if _is_hollow_head(tip) and tip_must_lean:
            return dict(tip, head=False, why="not_a_head_ring")
        return tip
    best.update(tip_why=tip.get("why"), tip_value=tip.get("value"), tip_head=bool(tip.get("head")))
    return best


# ───────────────────── ROADMAP 2.444: a chord's other half notes, on the stem a boxed head stands on ─────────────────────
#
# CAUSE (Litolff p8/12/13 on main c57f15857, every hollow head on the print against the written file; the counts are in
# `benchmarks/half-notes-the-rest-2026-12/FINDINGS.md`): the largest share of real half notes not written as halves is a CHORD'S OTHER
# HEAD the detector never boxed -- a second, third or octave head on the stem of a boxed head (two wind players on one staff). No
# GATHER reader looked for it: the stem-end reader (2.179/2.438) looks only at a stem that carries NO head, and the dyad rescue (2.268)
# only at a sub-cut detector candidate, which most of them lack. The record never names them: a box the detector never drew files no
# row (CLAUDE s7), so a census built from the record's boxes (2.441's split) could not see them.
#
# THE RULE, as a musician says it (ours, CONVENTION ASSUMED): the heads of a chord stand on one stem; a half note's head is an oval ring
# whose white inside leans with the head. So beside a boxed head, along the stem its ink runs on, every further ring whose white leans
# like a half note's, a staff step or more from the boxed head, on that same stem by ink, is a head. The box only says where to look.
# NEVER: a natural's or sharp's box (its white stands upright), a letter or a digit (round white, no stem through a boxed head), a clef's
# inside, a whole rest (no white), a head already boxed (any reader, any staff), the gap a head leaves against a staff line (a white
# closed on one side by the line alone, open paper beyond it: `closed_by_a_line_alone`). The ink alone read it: ADJUDICATE holds it GUESSED.
# WHAT WOULD FALSIFY IT: Sean judging the blue heads it adds as not heads (the page read's look found 5 of 40 rings on p8/12/13 to be
# the white between a stem, a beam or tie and a staff line; those are the cost of the rule as built).

CHORD_RINGS_ENV = "OMR_CHORD_HEAD_RINGS"
CHORD_RING_SOURCE = "chord_head_ring"
#: ROADMAP 2.603: `page_own_hollow_heads.SOURCE`, restated here (this module imports nothing of the pipeline)
PAGE_OWN_HOLLOW_SOURCE = "page_own_hollow_head"
#: how far along the stem from the boxed head's centre a chord's other head is looked for (staff spaces): an octave and a third
CHORD_REACH_SP = 4.0
#: a chord's heads stand in one column: the ring's white centre within this of the boxed head's centre, across (staff spaces)
CHORD_COLUMN_SP = 0.6
#: and a staff step or more from it along the stem (a second's displaced head is not this rule's)
CHORD_STEP_MIN_SP = 0.6
#: a half note's white inside: at most this wide / tall (staff spaces); a wider white is the paper between marks, not a head's inside
CHORD_WHITE_MAX_W_SP = 0.9
CHORD_WHITE_MAX_H_SP = 0.7
#: the stem by ink: a vertical run at least this long (staff spaces) through the ring's row at its left or right edge, that also
#: reaches the boxed head's row (a stem is about 3.5 spaces; the shortest chord stem judged on the print here 2.9)
CHORD_STEM_MIN_SP = 2.5
#: a ring is a head already boxed when this share of its head-sized box lies inside a seen head's box
CHORD_SEEN_SHARE = 0.35


def chord_rings_enabled() -> bool:
    """`OMR_CHORD_HEAD_RINGS`, DEFAULT ON (ROADMAP 2.444); 0/false/no/off disables."""
    return os.environ.get(CHORD_RINGS_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def leaning_whites(page_binary: Any, box: Sequence[float], space_px: float) -> List[Dict[str, Any]]:
    """Pure: `enclosed_whites` inside `box` (page px) that lean like a half note's white inside (`HOLE_*`) and are no larger than one
    (`CHORD_WHITE_MAX_*`), each with its centre and box in page px. Never an upright box (a natural's, a sharp's) or a round hole."""
    import math
    import numpy as np
    from scipy import ndimage
    x0, y0, x1, y1 = (int(round(float(v))) for v in box)
    x0, y0, x1, y1 = max(0, x0 - 1), max(0, y0 - 1), x1 + 1, y1 + 1
    sub = np.asarray(page_binary)[y0:y1, x0:x1] != 0
    if sub.size == 0:
        return []
    lab, _n = ndimage.label(sub)
    H, W = sub.shape
    sp = float(space_px)
    lo, hi = HOLE_LEAN_DEG
    out: List[Dict[str, Any]] = []
    for i, sl in enumerate(ndimage.find_objects(lab), start=1):
        if sl is None or sl[0].start == 0 or sl[1].start == 0 or sl[0].stop >= H or sl[1].stop >= W:
            continue
        ys, xs = np.nonzero(lab[sl] == i)
        if len(xs) < 4:
            continue
        mx, my = xs.mean(), ys.mean()
        mu20, mu02, mu11 = ((xs - mx) ** 2).mean(), ((ys - my) ** 2).mean(), ((xs - mx) * (ys - my)).mean()
        ang = -0.5 * math.degrees(math.atan2(2 * mu11, mu20 - mu02))
        d = math.sqrt(4 * mu11 ** 2 + (mu20 - mu02) ** 2)
        l1, l2 = (mu20 + mu02) / 2 + d / 2, max((mu20 + mu02) / 2 - d / 2, 1e-6)
        w_sp, h_sp = (sl[1].stop - sl[1].start) / sp, (sl[0].stop - sl[0].start) / sp
        if not (lo <= ang <= hi and math.sqrt(l1 / l2) >= HOLE_ELONGATION and HOLE_MIN_WIDTH_SP <= w_sp <= CHORD_WHITE_MAX_W_SP
                and h_sp <= CHORD_WHITE_MAX_H_SP):
            continue
        out.append(dict(cx=x0 + sl[1].start + float(mx), cy=y0 + sl[0].start + float(my), width_sp=w_sp, height_sp=h_sp,
                        angle_deg=ang, elongation=math.sqrt(l1 / l2),
                        box=[x0 + sl[1].start, y0 + sl[0].start, x0 + sl[1].stop, y0 + sl[0].stop]))
    return out


def vertical_run(page_binary: Any, x: int, y: int) -> Tuple[int, int, int]:
    """Pure: `(length, top, bottom)` in px of the vertical ink run through page pixel (x, y); (0, y, y) on paper."""
    import numpy as np
    b = np.asarray(page_binary)
    H, W = b.shape[:2]
    if not (0 <= y < H and 0 <= x < W) or b[y, x] != 0:
        return 0, y, y
    col = b[:, x] == 0
    a = y
    while a > 0 and col[a - 1]:
        a -= 1
    z = y
    while z < H - 1 and col[z + 1]:
        z += 1
    return z - a + 1, a, z


def stem_through(page_binary: Any, ring: Sequence[float], ring_y: float, head_y: float, space_px: float, hair: int = 0) -> Optional[Dict[str, Any]]:
    """Pure: the stem the ring and the boxed head share BY INK -- a vertical run of `CHORD_STEM_MIN_SP` or more through the ring's row,
    at its left or right edge, whose span also holds the boxed head's row. None where no one stroke joins them.
    `hair` (ROADMAP 2.737 rule 3a; 0 = none): the stroke may be broken by that many rows of paper (`box_own_ink.run_over_a_hair`)."""
    from .box_own_ink import run_over_a_hair
    sp = float(space_px)
    for side, xs in (("left", range(int(ring[0] - 0.15 * sp), int(ring[0] + 0.35 * sp) + 1)),
                     ("right", range(int(ring[2] - 0.35 * sp), int(ring[2] + 0.15 * sp) + 1))):
        best = (0, 0, 0, None)
        for x in xs:
            n, a, z = run_over_a_hair(page_binary, x, int(round(ring_y)), hair)
            if n > best[0]:
                best = (n, a, z, x)
        n, a, z, x = best
        if (n >= CHORD_STEM_MIN_SP * sp and a - 0.3 * sp <= head_y <= z + 0.3 * sp and a - 0.3 * sp <= ring_y <= z + 0.3 * sp):
            return {"side": side, "x": x, "top": a, "bottom": z, "length_sp": round(n / sp, 2)}
    return None


#: a staff line between a white and the paper beyond: at most this thick (staff spaces) ...
CHORD_LINE_ALONE_SP = 0.4
#: ... and a row of ink at least this long (staff spaces) is a staff or ledger line, never a head's outline
CHORD_LINE_RUN_SP = 2.0


def closed_by_a_line_alone(page_binary: Any, white: Dict[str, Any], space_px: float) -> Optional[str]:
    """Pure (ROADMAP 2.444): 'up' / 'down' where the white is closed on that side ONLY by a staff (or ledger) line with open paper
    beyond it -- the gap a head leaves against a line (between the line, the stem and the head's own edge), never a head's inside;
    None where the white is closed by a head's outline both ways (a ring a line crosses has the ring's other half beyond the line,
    small and closed, never open paper). Measured at the white's centre column."""
    import numpy as np
    from scipy import ndimage
    b = np.asarray(page_binary)
    H, W = b.shape[:2]
    sp = float(space_px)
    x0, y0, x1, y1 = (int(v) for v in white["box"])
    cx = int(round(float(white["cx"])))
    if not (0 <= cx < W):
        return None
    ys = [y for y in range(max(0, y0), min(H, y1)) if b[y, cx] != 0]
    if not ys:
        return None
    r = int(round(0.8 * sp))
    for name, d, edge in (("up", -1, min(ys) - 1), ("down", 1, max(ys) + 1)):
        y, n = edge, 0
        while 0 <= y < H and b[y, cx] == 0:
            n += 1
            y += d
        if not (0 <= y < H) or n == 0 or n > CHORD_LINE_ALONE_SP * sp:
            continue
        row = b[edge] == 0
        a = z = cx
        while a > 0 and row[a - 1]:
            a -= 1
        while z < W - 1 and row[z + 1]:
            z += 1
        if z - a + 1 < CHORD_LINE_RUN_SP * sp:
            continue
        wy0, wx0 = max(0, y - r), max(0, cx - r)
        win = b[wy0:y + r + 1, wx0:cx + r + 1] != 0
        lab, _n = ndimage.label(win)
        i = lab[y - wy0, cx - wx0]
        if i == 0:
            continue
        yy, xx = np.nonzero(lab == i)
        if yy.min() == 0 or xx.min() == 0 or yy.max() == win.shape[0] - 1 or xx.max() == win.shape[1] - 1:
            return name
    return None


def chord_rings_beside_head(page_binary: Any, head_box: Sequence[float], space_px: float, seen: Sequence[Sequence[float]],
                            foreign_boxes: Sequence[Sequence[float]], slit_fn: Any, window_fn: Any = None) -> List[Dict[str, Any]]:
    """Pure (ROADMAP 2.444): the hollow heads of `head_box`'s chord that no box in `seen` (page px, every head already boxed on the
    page) holds. Each: a leaning white (`leaning_whites`) in the boxed head's column (`CHORD_COLUMN_SP`), a step or more along
    (`CHORD_STEP_MIN_SP`, within `CHORD_REACH_SP`), on one stem with the boxed head by ink (`stem_through`), whose ink reads as one
    HOLLOW head of a head's width with its inside leaning (`head_ink.read_head_ink`, 2.438's `new_ring_holds`). Returns the reads,
    `trimmed` / `rim_box` / `value` / `extent_sp` as `ink_head_at_end` gives them, plus `white` and `stem`."""
    from . import head_ink
    sp = float(space_px)
    hx, hy = _centre(head_box)
    win = (hx - 1.0 * sp, hy - CHORD_REACH_SP * sp, hx + 1.0 * sp, hy + CHORD_REACH_SP * sp)
    out: List[Dict[str, Any]] = []
    for w in leaning_whites(page_binary, win, sp):
        if abs(w["cx"] - hx) > CHORD_COLUMN_SP * sp or abs(w["cy"] - hy) < CHORD_STEP_MIN_SP * sp:
            continue
        ring = (w["cx"] - 0.5 * HEAD_WIDTH_SPACES * sp, w["cy"] - 0.5 * HEAD_HEIGHT_SPACES * sp,
                w["cx"] + 0.5 * HEAD_WIDTH_SPACES * sp, w["cy"] + 0.5 * HEAD_HEIGHT_SPACES * sp)
        if any(_share_inside(ring, h) >= CHORD_SEEN_SHARE for h in list(seen) + [r["rim_box"] for r in out]):
            continue
        if closed_by_a_line_alone(page_binary, w, sp) is not None:
            continue
        stem = stem_through(page_binary, ring, w["cy"], hy, sp)
        if stem is None:
            continue
        got = head_ink.read_head_ink(page_binary, ring, sp, foreign_boxes, slit_fn, window_fn)
        if got is None or got.get("trimmed") is None:
            continue
        if got.get("not_one_head") == "too_small" and _rim_head_sized(got):
            got = dict(got, not_one_head=None)
            got["value"], got["margin"], _w = head_ink.fill_from_slit(got.get("slit"))
        if got.get("not_one_head") or got.get("value") != "hollow":
            continue
        read = {"head": True, "why": None, "value": "hollow", "trimmed": got["trimmed"],
                "rim_box": got.get("rim_trimmed") or got["trimmed"], "extent_sp": got.get("extent_sp"),
                "oval_width_sp": got.get("oval_width_sp"), "slit": got.get("slit"), "white": w, "stem": stem}
        if not new_ring_holds(page_binary, read, sp):
            continue
        out.append(read)
    return out
