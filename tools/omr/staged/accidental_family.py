"""ROADMAP 2.201 -- ONE ACCIDENTAL FAMILY: the TYPE from the mark's own strokes, its ROLE from position (flag `OMR_ACCIDENTAL_FAMILY`, default ON,
needs `OMR_STROKE_MAP`). STAGED GATHER (the extent and the type, pure, here) + ADJUDICATE (`adjudicate_accidental_owner` reads the row detail).

PURE: no log, no cell. `gather.gather_accidental_family` is its stage; it hands in `stroke_map.Stroke` rows and the box.

THE CAUSE (benchmarks/omr-accidental-family-2026-10/FINDINGS.md, 58 of Sean's answered tiles): a natural read as a flat or a sharp is NOT, as a
first reading of Sean's 2.203 answers had it, a box that stops short of the lower stroke -- the detector's box holds BOTH of the natural's strokes
in most tiles; only a handful are cut. What is wrong is the CLASS, and the ink says the type plainly: a natural is two stems of which the RIGHT one
stands LOWER (its top 0.7-1.7 spaces below the left one's), a sharp is two stems side by side (the right one level or a little higher: -0.2 .. +0.06),
a flat is ONE stem with its bowl at the lower right. The few cut boxes (a natural's lower or upper stroke lost) are grown along the mark's own
strokes so the stagger is still measured.

CONVENTION ASSUMED (page-facts section 3; Sean 2026-10-23 "go with the stroke"): an accidental is drawn in its font's shape: a natural's left stem
rises above the square and its right stem hangs below it; a sharp's two stems stand level; a flat has one stem. WHAT WOULD FALSIFY IT: a plate
whose naturals are drawn with level stems, or whose sharps lean enough to stagger them by half a space. NOT CONFIRMED beyond Litolff and
Breitkopf (the cut-offs are a measurement on those two plates and may only NARROW until another publisher confirms them -- CLAUDE section 4).

WHAT THIS IS NOT: a new class source. It chooses only among flat / natural / sharp (the accidental family); a mark whose strokes do not say stays
`unclear` and the detector's own candidates stand. It never READs: the shape is a second reader of the same raster the detector read (CLAUDE section 5),
so what it picks is written GUESSED (blue) -- `READ_MARGIN` is None until Sean sets a bar on tiles.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np

ENV = "OMR_ACCIDENTAL_FAMILY"
REASON = "accidental_family"


def enabled() -> bool:
    """`OMR_ACCIDENTAL_FAMILY`, default ON (Sean 2026-10-26); an explicit 0/false/no/off disables."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "false", "no", "off")


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.247 -- ACCIDENTALS LABELLED BY THEIR SHAPE (flag `OMR_ACCIDENTAL_KIND`, default ON since 2026-10-31, deny-list; was: only 1/true/yes/on enables)
# ─────────────────────────────────────────────────────────────────────────────
#: CONVENTION ASSUMED (Sean 2026-10-31, engraving): a natural is two offset uprights (left up, right down) joined by two slanted bars; a flat is
#: one upright with a BOWL at its lower end. "Sometimes the line that goes off the bottom of the natural is hard to see": a natural whose right
#: upright is lost below the lower bar leaves ONE stem + a closed SQUARE, which 2.201's flat test ("one stem + any piece to its right, low")
#: called a flat; so did any FRAGMENT of a natural (a box cut by the cell edge or the detector: a 1.2-1.5 sp stub of the left upright and a
#: half-space piece of a bar) -- benchmarks/accidental-kind-2026-10: 9 of 11 detector-'natural' boxes the strokes called flat were such stubs.
#: A FLAT, by the font, is a GLYPH-SIZED stem with a GLYPH-SIZED bowl (SMuFL `accidentalFlat`: 2.46 sp tall, its bowl ~1.2 sp); a one-stem
#: reading smaller than 0.7 of either (2.242's share of the glyph, `ACC_WHOLE_MIN_H_FRAC`) is not a flat's evidence -- `unclear`, written
#: GUESSED with natural AND flat. (A shape test on the bowl's top-right "shoulder" was tried first and FAILED on Sean's 71 hand-box flats:
#: 53 lost; the printed flat's bowl rises to its right, so that cue does not separate it from a natural's square.)
#: WHAT WOULD FALSIFY IT: a plate whose flats print under 0.7 of the font's height. NOT CONFIRMED beyond Litolff and Breitkopf; it only NARROWS
#: (a small one-stem reading stops being a flat; nothing is ever DECIDED a natural here).
KIND_ENV = "OMR_ACCIDENTAL_KIND"
#: SMuFL (Bravura) `accidentalFlat` glyph: bBox height 2.456 sp; its bowl ~1.2 sp. The floor is 0.7 of each (2.242's share).
FLAT_GLYPH_H_SP = 2.456
FLAT_BOWL_H_SP = 1.2
GLYPH_MIN_FRAC = 0.7
FLAT_STEM_MIN_SP = round(GLYPH_MIN_FRAC * FLAT_GLYPH_H_SP, 3)     # 1.719; Sean's 71 hand-box flats: shortest 1.88
FLAT_BOWL_MIN_SP = round(GLYPH_MIN_FRAC * FLAT_BOWL_H_SP, 3)      # 0.84; Sean's 71 hand-box flats: 1 below
#: a two-stem reading whose right stem's TOP is lower (natural-like) but whose BOTTOM ends this far above the left stem's bottom: the right
#: upright's lower stroke is faint/lost -- natural or (a bowl's right side read as a stem) flat; never sharp.
#: Not a new cut: it is 2.201's `STAGGER_REVERSE_MAX_SP` (the bound past which a reading stops being a natural), restated here.
FAINT_LOWER_REVERSE_SP = 0.25


def kind_enabled() -> bool:
    """`OMR_ACCIDENTAL_KIND` (ROADMAP 2.247), default ON since 2026-10-31 (Sean "Fix that one then land"); an explicit 0/false/no/off disables."""
    return os.environ.get(KIND_ENV, "").strip().lower() not in ("0", "false", "no", "off")



#: A stroke is a stem of the mark at or above this length (staff spaces). A natural's hanging stem can be cropped to ~0.8 and still read.
STEM_MIN_SP = 0.5
#: ... and a stem the mark OWNS is at most this long: an accidental's longest stroke is a sharp's 3.5; the strokes the map found 4.1-7.4 long were an
#: accidental's stem fused to a note stem or a bar, which is not the accidental's to measure.
STEM_MAX_SP = 3.7
#: the mark is at most this tall after growing (a sharp is 3.0-3.5 spaces)
MAX_MARK_H_SP = 3.9
#: a vertical stroke with at least this share of its ink in the box is the mark's (the register's cut, `stroke_map.COVER_SHARE_MIN`, is 0.5);
#: a PARTLY covered stroke (grown) needs at least this share.
COVER_SHARE_MIN = 0.5
GROW_SHARE_MIN = 0.15
#: the two stems of a natural / sharp stand this far apart (x centre to centre, spaces): measured 0.44-0.63.
STEM_GAP_MIN_SP = 0.3
#: NATURAL: the right stem's top (or bottom) is at least this much LOWER than the left's; measured 0.69-1.69 on the naturals (one at 0.37 had a cropped
#: top, its bottom stagger was 0.81, hence the larger of the two ends).
NATURAL_STAGGER_MIN_SP = 0.45
#: SHARP: neither end staggers by more than this; measured -0.19 .. 0.06. Between the two cut-offs the stems are `unclear`.
SHARP_STAGGER_MAX_SP = 0.2
#: ... and neither end of a sharp has its right stem HIGHER than the left's by more than this (measured -0.19 at the most; tile 11 read -1.2 and -1.4: two
#: neighbouring marks, not one sharp).
SHARP_STAGGER_REVERSE_MAX_SP = 0.45
#: ... and a natural's other end is never HIGHER than the left's by more than this (a mirrored natural is not a natural).
STAGGER_REVERSE_MAX_SP = 0.25
#: FLAT: the one stem stands in the left part of the mark and its bowl (a piece to its right) lies in its lower part.
FLAT_STEM_X_FRACTION_MAX = 0.45
FLAT_BOWL_MIN_FRACTION = 0.40
#: The general READ bar for ANY type: None -- nothing the strokes say is READ by margin alone (a flat, a sharp, an `unclear` row never is).
READ_MARGIN: Optional[float] = None
#: ROADMAP 2.263b (flag `OMR_NATURAL_READ`, default ON, deny-list: "0"/"false"/"no"/"off" turns it off; Sean 2026-11-04 12/12 tiles "All 12 are naturals"): a NATURAL read
#: from its two staggered stems is READ at or above this stagger margin. A NATURAL-ONLY bar: flats and sharps are not covered by the ruling.
#: CONVENTION: the natural sign's two staggered stems (page-facts section 1). The 0.25 CUT-OFF is a measurement on two plates (Brahms,
#: Litolff; 2.263: 969/998 Brahms and 166/166 Litolff naturals clear it; 12/12 judged right on both sides) and may only NARROW elsewhere (CLAUDE 4).
NATURAL_READ_MARGIN = 0.25
NATURAL_READ_ENV = "OMR_NATURAL_READ"


#: ROADMAP 2.266b (flag `OMR_ACCIDENTAL_READ_ONCE`, default ON, deny-list: "0"/"false"/"no"/"off" turns it off; Sean 2026-11-04 12/12 tiles): an accidental whose family reading names a kind (flat / natural /
#: sharp) is read ONCE -- the family reading alone decides READ / GUESSED; the 2.186 one-ink guess is never consulted for its ink (Sean 2026-11-04:
#: "once they're read, the ink is claimed once and ... not read again"). CONVENTION: CLAUDE section 4, two readings of one ink count once.
ACCIDENTAL_READ_ONCE_ENV = "OMR_ACCIDENTAL_READ_ONCE"


def accidental_read_once_enabled() -> bool:
    """`OMR_ACCIDENTAL_READ_ONCE` (ROADMAP 2.266b), default ON (deny-list): "0"/"false"/"no"/"off" turns it off."""
    return os.environ.get(ACCIDENTAL_READ_ONCE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def natural_read_enabled() -> bool:
    """`OMR_NATURAL_READ` (ROADMAP 2.263b), default ON (deny-list): "0"/"false"/"no"/"off" turns it off."""
    return os.environ.get(NATURAL_READ_ENV, "").strip().lower() not in ("0", "false", "no", "off")

TYPES = ("flat", "natural", "sharp")
#: the detector class names the family files under (SMuFL spelling, lower-case compare); a double sign is the detector's candidate only
_TYPE_OF_CLASS = {"accidentalflat": "flat", "accidentaldoubleflat": "flat", "accidentalnatural": "natural", "accidentalsharp": "sharp",
                  "accidentaldoublesharp": "sharp", "keyflat": "flat", "keynatural": "natural", "keysharp": "sharp"}
_CLASS_OF_TYPE = {"flat": "accidentalFlat", "natural": "accidentalNatural", "sharp": "accidentalSharp"}
#: the key-series class for each type (the key marker run's shape names)
KEY_SHAPE_OF_TYPE = {"flat": "keyFlat", "natural": "keyNatural", "sharp": "keySharp"}


def is_family_class(name: str) -> bool:
    """Every accidental-family detector class, BOTH series: `accidental*` and `key*` (Sean 2026-10-22: one family, role by position)."""
    n = str(name or "").lower()
    return n.startswith("accidental") or n in _TYPE_OF_CLASS


def type_of_class(name: str) -> Optional[str]:
    """The detector's own type for a class (flat/natural/sharp), or None (anything else)."""
    return _TYPE_OF_CLASS.get(str(name or "").lower())


def class_of_type(t: str) -> Optional[str]:
    return _CLASS_OF_TYPE.get(t)


def reads(margin: Optional[float], type_: Optional[str] = None) -> bool:
    """Is a family reading of this TYPE at this margin READ? Only a read TYPE can pass (`unclear`, None never do -- 2.263 side finding).
    `READ_MARGIN` (unset) is the general bar; with `OMR_NATURAL_READ` on a natural clears `NATURAL_READ_MARGIN` (flats and sharps never)."""
    if margin is None or type_ not in TYPES:
        return False
    if READ_MARGIN is not None and margin >= READ_MARGIN:
        return True
    return type_ == "natural" and natural_read_enabled() and margin >= NATURAL_READ_MARGIN


def _union(boxes: Sequence[Sequence[float]]) -> List[float]:
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def _sbox(s: Any) -> Tuple[float, float, float, float]:
    x, y, w, h = s.box
    return float(x), float(y), float(x + w), float(y + h)


#: ROADMAP 2.247 r2 (Sean 2026-10-31 on the r1 tiles 2-4, "just a little bit high ... we might need to do the same thing with accidentals that
#: we're doing with notes"): the detector's box can sit OFF its mark (half a natural inside it), so the kind is read from the mark's OWN INK --
#: the strokes the box touches, grown along the strokes they touch, within ONE accidental's size -- never from the box. The size bounds are the
#: font's (SMuFL: the widest single sign is the sharp, 0.996 sp; the tallest the sharp, 2.79 sp) with 2.242's tolerance; not tuned.
INK_MAX_W_SP = 0.996 * 1.1 + 0.2
INK_MAX_H_SP = MAX_MARK_H_SP


def _expanded(strokes: Sequence[Any], members: Sequence[int]) -> Tuple[List[Any], List[int]]:
    """2.247 r2: a whole-accidental stroke (2.242 `OMR_ACCIDENTAL_WHOLE` merges the pieces the openings cut into ONE blob, keeping them as
    `parts`) is read by its PARTS (its stems and bars). Returns (stroke list with the parts appended, member ordinals into it)."""
    out = list(strokes)
    mem: List[int] = []
    for i in members:
        parts = getattr(strokes[i], "parts", None) or []
        if parts:
            for p in parts:
                mem.append(len(out))
                out.append(p)
        else:
            mem.append(i)
    return out, mem


def ink_members_and_extent(box: Sequence[float], strokes: Sequence[Any], shares: Sequence[Tuple[int, float]], sp: float,
                           blocked: Sequence[int] = ()) -> Dict[str, Any]:
    """ROADMAP 2.247 r2 (flag `OMR_ACCIDENTAL_KIND`): the mark's members from its own INK, the box only the seed.

    SEED: every stroke with any `GROW_SHARE_MIN` share of its ink in the box (a box sitting half off its mark still touches it), unless blocked
    (a head's), longer than `STEM_MAX_SP` (a note stem, a beam), or touching a blocked stroke (a stem joined to a head).
    GROW: every stroke TOUCHING a member (the stroke map's `touches`, contact <= 2 px) under the same three refusals, while the union stays
    within one accidental's size (`INK_MAX_W_SP` x `INK_MAX_H_SP`). The box returned is the INK's union (the anchor then sits on the ink).
    Same dict as `members_and_extent` plus `box_offset_sp` (ink top/bottom minus box top/bottom, spaces)."""
    blocked_set = set(int(b) for b in blocked)
    share_of = {int(i): float(s) for i, s in shares}

    def ok(i: int) -> bool:
        st = strokes[i]
        return (i not in blocked_set and float(st.length_sp) <= STEM_MAX_SP
                and not any(int(j) in blocked_set for j, _c in (getattr(st, "touches", None) or ())))
    # a stroke mostly inside the box is the mark's as in 2.201 (a head contact the touch cut left does not take it away); a stroke only partly
    # inside (the box sits off it) must also pass the guards
    members = [i for i, s in sorted(share_of.items())
               if (s >= COVER_SHARE_MIN and i not in blocked_set) or (s >= GROW_SHARE_MIN and ok(i))]
    refused = sorted(i for i, s in share_of.items() if strokes[i].kind == "vertical" and s >= GROW_SHARE_MIN
                     and (i not in members or float(strokes[i].length_sp) > STEM_MAX_SP))      # as 2.201: a stem fused to a note stem = unclear
    if not members:
        return {"members": [], "refused_vertical": refused, "box": [round(float(v), 1) for v in box], "grown": False, "grown_by": [],
                "grown_sp": {"up": 0.0, "down": 0.0}, "box_offset_sp": None}
    ext = _union([_sbox(strokes[i]) for i in members])
    grown_by: List[int] = []
    frontier = [m for m in members if ok(m)]
    while frontier:
        nxt = []
        for m in frontier:
            for j, _c in (getattr(strokes[m], "touches", None) or ()):
                j = int(j)
                if j in members or not ok(j):
                    continue
                trial = _union([ext, _sbox(strokes[j])])
                if (trial[2] - trial[0]) / sp > INK_MAX_W_SP or (trial[3] - trial[1]) / sp > INK_MAX_H_SP:
                    continue
                ext = trial
                members.append(j)
                grown_by.append(j)
                nxt.append(j)
        frontier = nxt
    x0, y0, x1, y1 = [float(v) for v in box]
    return {"members": sorted(members), "refused_vertical": refused, "box": [round(v, 1) for v in ext], "grown": bool(grown_by), "grown_by": sorted(grown_by),
            "grown_sp": {"up": round(max(0.0, y0 - ext[1]) / sp, 2), "down": round(max(0.0, ext[3] - y1) / sp, 2)},
            "box_offset_sp": {"top": round((ext[1] - y0) / sp, 2), "bottom": round((ext[3] - y1) / sp, 2),
                              "left": round((ext[0] - x0) / sp, 2), "right": round((ext[2] - x1) / sp, 2)}}


def class_sign_stands(fam: Dict[str, Any], box: Sequence[float], sp: float) -> bool:
    """ROADMAP 2.247 r2 (Sean's r1 tiles 5 and 6: a tremolo slash written '#', a sharp written '##' -- the CLASS's sign where the strokes were
    unclear): with `OMR_ACCIDENTAL_KIND` on, where the strokes cannot name the kind the class's sign is written (GUESSED) only when (a) the shape
    did not EXCLUDE it (its `shape_candidates`, if any, hold the class's type) and (b) the detector's box is the size of that class's glyph
    (at most 1.5 x its SMuFL height; 2.245: an over-tall double-sharp box sits on a rest). Otherwise nothing is written from the class (rule 8).
    Always True with the flag off."""
    if not kind_enabled() or fam.get("type") in TYPES:
        return True
    ct = fam.get("detector_type")
    sc = (fam.get("features") or {}).get("shape_candidates")
    if sc and ct not in sc:
        return False
    g = _GLYPH_H_SP.get(str(fam.get("detector_class") or "").lower())
    if g is None:
        return True
    h = (float(box[3]) - float(box[1])) / sp
    return h <= 1.5 * g              # an UPPER bound only: a small box with unclear strokes keeps its class (the r2 control: a lower bound dropped 34 written flats)


#: ROADMAP 2.247 r3 (Sean's r2 tiles): a flat's bowl side starts this far (spaces) below its stem's top, a natural's right upright less (it
#: starts at the upper bar). Measured on Brahms at the right-stem-bowl-sized places: Sean's flats (r2 tiles 8-11) 1.19 / 1.31 / 1.31 / 1.31,
#: his natural (r2 tile 12) 0.82. A cut-off measured on two plates: it only takes places BACK to 2.201's natural reading (narrows r2's rule).
BOWL_SIDE_TOP_MIN_SP = 1.0


#: SMuFL (Bravura) glyph heights, spaces (as `stroke_map.ACCIDENTAL_SIZE_SPACES`)
_GLYPH_H_SP = {"accidentalsharp": 2.792, "accidentalflat": 2.456, "accidentalnatural": 2.704, "accidentaldoublesharp": 1.008,
               "accidentaldoubleflat": 2.448}


def members_and_extent(box: Sequence[float], strokes: Sequence[Any], shares: Sequence[Tuple[int, float]], sp: float,
                       blocked: Sequence[int] = ()) -> Dict[str, Any]:
    """The strokes that ARE this mark and the box that holds all of them.

    `box` = the detector's (x0, y0, x1, y1) in the cell's canonical px; `strokes` = the cell's `stroke_map.Stroke` list; `shares` =
    `stroke_map.strokes_in_box(res, box)` = `[(ordinal, share)]`; `sp` = canonical px per staff space; `blocked` = ordinals a notehead / stem
    owns (never the mark's).

    1. MEMBERS: every stroke with at least `COVER_SHARE_MIN` of its ink in the box, unless blocked.
    2. GROWN: a VERTICAL stroke with at least `GROW_SHARE_MIN` in the box, whose own length is `STEM_MIN_SP`..`STEM_MAX_SP` (an accidental's
       own stroke, not one fused to a note stem), that touches no blocked stroke and whose x centre lies inside the box (+-0.2 space), is the
       mark's: the box grows along it to its end -- and only while the mark stays under `MAX_MARK_H_SP`.
    3. The grown box then takes every other non-blocked stroke at least `COVER_SHARE_MIN` inside it (a bar, a bowl).
    Returns `{"members": [ordinal...], "box": [x0,y0,x1,y1], "grown": bool, "grown_by": [ordinal...], "grown_sp": {"up","down"}}`."""
    blocked_set = set(int(b) for b in blocked)
    share_of = {int(i): float(s) for i, s in shares}
    members = [i for i, s in sorted(share_of.items()) if s >= COVER_SHARE_MIN and i not in blocked_set]
    x0, y0, x1, y1 = [float(v) for v in box]
    grown_by: List[int] = []
    cand: List[int] = []
    refused: List[int] = []         # vertical strokes through the box the mark may NOT claim (fused to a note stem, or a head's own): the type is then unclear
    for i, s in sorted(share_of.items()):
        if i in members or s < GROW_SHARE_MIN:
            continue
        st = strokes[i]
        if st.kind != "vertical":
            continue
        bx0, _by0, bx1, _by1 = _sbox(st)
        cx = (bx0 + bx1) / 2.0
        if not (x0 - 0.2 * sp <= cx <= x1 + 0.2 * sp):
            continue
        if i in blocked_set or not (STEM_MIN_SP <= st.length_sp <= STEM_MAX_SP) or any(int(j) in blocked_set for j, _c in st.touches):
            refused.append(i)
            continue
        cand.append(i)
    # a COVERED vertical stroke longer than any accidental stem (a sharp's stem fused to a note stem or to the mark above it: tile 9 of the 2.201 tiles) is
    # not the mark's to measure, and it must not simply vanish -- the type is then unclear, not whatever the remaining stem and bars look like
    for i in members:
        st = strokes[i]
        if st.kind == "vertical" and st.length_sp > STEM_MAX_SP:
            refused.append(i)
    ext = [x0, y0, x1, y1]
    # a covered stroke that runs past the box (a share of 0.5-0.95) also grows it
    for i in list(members):
        st = strokes[i]
        if st.kind == "vertical" and STEM_MIN_SP <= st.length_sp <= STEM_MAX_SP:
            bx0, by0, bx1, by1 = _sbox(st)
            trial = [min(ext[0], bx0), min(ext[1], by0), max(ext[2], bx1), max(ext[3], by1)]
            if trial != ext and (trial[3] - trial[1]) / sp <= MAX_MARK_H_SP:
                ext = trial
                grown_by.append(i)
    for i in cand:
        bx0, by0, bx1, by1 = _sbox(strokes[i])
        trial = [min(ext[0], bx0), min(ext[1], by0), max(ext[2], bx1), max(ext[3], by1)]
        if (trial[3] - trial[1]) / sp > MAX_MARK_H_SP:
            refused.append(i)
            continue
        ext = trial
        members.append(i)
        grown_by.append(i)
    # a stem that ends only a few pixels outside the box is rounding, not growth
    tol = 0.1 * sp
    if ext[0] >= x0 - tol and ext[1] >= y0 - tol and ext[2] <= x1 + tol and ext[3] <= y1 + tol:
        grown_by = []
    if grown_by:
        have = set(members)
        for j, st in enumerate(strokes):
            if j in have or j in blocked_set:
                continue
            bx0, by0, bx1, by1 = _sbox(st)
            iw, ih = min(bx1, ext[2]) - max(bx0, ext[0]), min(by1, ext[3]) - max(by0, ext[1])
            area = max(1e-9, (bx1 - bx0) * (by1 - by0))
            if iw > 0 and ih > 0 and iw * ih / area >= COVER_SHARE_MIN and st.length_sp <= STEM_MAX_SP:
                members.append(j)
    members = sorted(set(members))
    return {"members": members, "refused_vertical": sorted(set(refused)), "box": [round(v, 1) for v in ext], "grown": bool(grown_by), "grown_by": sorted(set(grown_by)),
            "grown_sp": {"up": round(max(0.0, y0 - ext[1]) / sp, 2), "down": round(max(0.0, ext[3] - y1) / sp, 2)}}


def read_type(strokes: Sequence[Any], members: Sequence[int], sp: float, refused_vertical: Sequence[int] = ()) -> Dict[str, Any]:
    """`flat | natural | sharp | unclear | unread` from the mark's own strokes, with the measured features and a signed margin.

    STEMS = member strokes that are vertical and at least `STEM_MIN_SP` long, not longer than `STEM_MAX_SP`, left to right by x centre.
      two stems at least `STEM_GAP_MIN_SP` apart: the right stem's LOWERNESS, top and bottom, against the left (`stagger_top_sp`, `stagger_bottom_sp`)
        natural   the larger of the two >= `NATURAL_STAGGER_MIN_SP` and the smaller not below `-STAGGER_REVERSE_MAX_SP`
        sharp     the larger of the two <= `SHARP_STAGGER_MAX_SP`
        else      unclear (the band between the cut-offs, or a mirrored natural)
      one stem: a FLAT when it stands in the left `FLAT_STEM_X_FRACTION_MAX` of the mark and a non-vertical piece lies to its right with its centre in the
        stem's lower part (the bowl); else unclear
      none or more than two: unread / unclear (a double sign, a merged pair, a stroke that is not an accidental's)
    ROADMAP 2.247 (flag `OMR_ACCIDENTAL_KIND`): the one-stem FLAT also needs a flat's size -- stem >= `FLAT_STEM_MIN_SP`, bowl pieces spanning
      >= `FLAT_BOWL_MIN_SP` -- else `unclear` (`flat_too_small`); two stems with the right one's top LOWER but its bottom well
      ABOVE the left's (a natural's faint lower stroke) are `unclear` (`right_stem_lower_bottom_short`). Each such reading carries
      `shape_candidates` (natural + flat), which `guess_of` writes beside the detector's.
    `margin`: natural = larger stagger - cut-off, sharp = cut-off - larger stagger (positive = inside the clear zone), flat = None (structural)."""
    st = [strokes[i] for i in members]
    stems = sorted([s for s in st if s.kind == "vertical" and STEM_MIN_SP <= s.length_sp <= STEM_MAX_SP],
                   key=lambda s: _sbox(s)[0] + _sbox(s)[2])
    base: Dict[str, Any] = {"n_stems": len(stems), "n_members": len(st)}
    if not st:
        return {**base, "type": "unread", "why": "no_strokes", "margin": None}
    if not stems:
        return {**base, "type": "unclear", "why": "no_stem", "margin": None}
    if len(stems) == 1 and refused_vertical:
        # one stem and a SECOND vertical stroke through the box that the mark may not claim (fused to a note stem, a head's own): the second stem of a
        # natural or a sharp may be that one, so a lone stem is NOT a flat here (rule 8: cannot tell is not "flat")
        return {**base, "type": "unclear", "why": "second_stem_fused_or_owned", "margin": None, "refused_vertical": list(refused_vertical)}
    if len(stems) == 1:
        s = stems[0]
        sx0, sy0, sx1, sy1 = _sbox(s)
        ext = _union([_sbox(m) for m in st])
        width = max(1e-9, ext[2] - ext[0])
        xfrac = ((sx0 + sx1) / 2.0 - ext[0]) / width
        h = max(1e-9, sy1 - sy0)
        bowl = [m for m in st if m is not s and m.kind != "vertical" and (_sbox(m)[0] + _sbox(m)[2]) / 2.0 > (sx0 + sx1) / 2.0
                and ((_sbox(m)[1] + _sbox(m)[3]) / 2.0 - sy0) / h >= FLAT_BOWL_MIN_FRACTION]
        feat = {**base, "stem_x_fraction": round(xfrac, 3), "stem_len_sp": round(float(s.length_sp), 2), "bowl_pieces": len(bowl)}
        if xfrac <= FLAT_STEM_X_FRACTION_MAX and bowl and kind_enabled():
            # ROADMAP 2.247: "one stem + a piece low to its right" is a flat only at a flat's SIZE (a glyph-sized stem and bowl); a stub of a
            # natural (its lower-left corner, its right upright faint or cut away) is not evidence of a flat (rule 8: cannot tell is not "flat").
            bowl_h = (max(_sbox(m)[3] for m in bowl) - min(_sbox(m)[1] for m in bowl)) / sp
            feat = {**feat, "bowl_h_sp": round(bowl_h, 2)}
            short = round(min(float(s.length_sp) - FLAT_STEM_MIN_SP, bowl_h - FLAT_BOWL_MIN_SP), 3)
            if short < 0:
                return {**feat, "type": "unclear", "why": "flat_too_small", "margin": short, "shape_candidates": ["natural", "flat"]}
            return {**feat, "type": "flat", "why": "one_stem_with_a_bowl", "margin": None}
        if xfrac <= FLAT_STEM_X_FRACTION_MAX and bowl:
            return {**feat, "type": "flat", "why": "one_stem_with_a_bowl", "margin": None}
        return {**feat, "type": "unclear", "why": "one_stem_no_bowl", "margin": None}
    if len(stems) > 2:
        return {**base, "type": "unclear", "why": "more_than_two_stems", "margin": None}
    left, right = stems
    lx0, ly0, lx1, ly1 = _sbox(left)
    rx0, ry0, rx1, ry1 = _sbox(right)
    gap = ((rx0 + rx1) - (lx0 + lx1)) / 2.0 / sp
    top, bot = (ry0 - ly0) / sp, (ry1 - ly1) / sp
    hi, lo = max(top, bot), min(top, bot)
    feat = {**base, "stagger_top_sp": round(top, 2), "stagger_bottom_sp": round(bot, 2), "stem_gap_sp": round(gap, 2),
            "stem_len_sp": [round(float(left.length_sp), 2), round(float(right.length_sp), 2)],
            "n_bars": sum(1 for m in st if m.kind == "horizontal")}
    if gap < STEM_GAP_MIN_SP:
        return {**feat, "type": "unclear", "why": "stems_too_close", "margin": None}
    if (hi >= NATURAL_STAGGER_MIN_SP and lo >= -STAGGER_REVERSE_MAX_SP and kind_enabled() and bot < NATURAL_STAGGER_MIN_SP
            and float(right.length_sp) <= FLAT_BOWL_H_SP and top >= BOWL_SIDE_TOP_MIN_SP):
        # ROADMAP 2.247 r2 (Sean's r1 tile 8, Brahms p12: a flat read natural -- right "stem" 1.06 sp, its bottom level with the left's): a
        # natural's right upright HANGS below the left (its bottom lower) or, where that lower stroke is faint, still runs from the upper bar
        # past the lower one (~2 sp); a right stroke no taller than a flat's bowl (SMuFL ~1.2 sp) ending level with the stem is a bowl's side
        # -- r3 (Sean's r2 tile 12, Brahms p4: a natural whose lower stroke is lost ALSO leaves a ~1 sp right upright ending level): only where
        # that right stroke starts as low as a bowl does (`BOWL_SIDE_TOP_MIN_SP` below the stem's top); a natural's starts at its upper bar
        return {**feat, "type": "unclear", "why": "right_stem_bowl_sized", "margin": round(float(right.length_sp) - FLAT_BOWL_H_SP, 3),
                "shape_candidates": ["natural", "flat"]}
    if hi >= NATURAL_STAGGER_MIN_SP and lo >= -STAGGER_REVERSE_MAX_SP:
        return {**feat, "type": "natural", "why": "right_stem_lower", "margin": round(hi - NATURAL_STAGGER_MIN_SP, 3)}
    if kind_enabled() and top >= NATURAL_STAGGER_MIN_SP and bot < -FAINT_LOWER_REVERSE_SP:
        # ROADMAP 2.247: the natural's offset at the TOP, but the right upright stops short at the bottom (its lower stroke faint) -- a natural, or
        # a flat whose bowl side read as a stem; never a sharp. Not decided (the cut-offs are 2.201's, measured on two plates).
        return {**feat, "type": "unclear", "why": "right_stem_lower_bottom_short", "margin": round(bot + FAINT_LOWER_REVERSE_SP, 3),
                "shape_candidates": ["natural", "flat"]}
    if hi <= SHARP_STAGGER_MAX_SP and lo >= -SHARP_STAGGER_REVERSE_MAX_SP:
        return {**feat, "type": "sharp", "why": "stems_level", "margin": round(SHARP_STAGGER_MAX_SP - hi, 3)}
    if hi <= SHARP_STAGGER_MAX_SP:
        return {**feat, "type": "unclear", "why": "right_stem_much_higher", "margin": round(lo + SHARP_STAGGER_REVERSE_MAX_SP, 3)}
    return {**feat, "type": "unclear", "why": "stagger_between_cutoffs",
            "margin": round(-min(abs(hi - NATURAL_STAGGER_MIN_SP), abs(hi - SHARP_STAGGER_MAX_SP)), 3)}


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.652 -- THE LOWER FLAT OF TWO STACKED SIGNS IS READ FROM ITS OWN UPRIGHT (flag `OMR_STACKED_FLAT_READ_FROM_ITS_OWN_UPRIGHT`, LANDED ON 2026-12-25)
# ─────────────────────────────────────────────────────────────────────────────
#: CAUSE (Probe CK, benchmarks/loss-ledger-2601-2026-12/FINDINGS.md; Sean 2026-12-24 shown the eight blue flats and this rule: "Add once it has
#: landed"): in a chord with a sign on each of two notes printed one above the other, the LOWER flat's box holds the foot of the upper sign's upright
#: (a share of 0.13-0.43 of that stroke, above `GROW_SHARE_MIN`), so `ink_members_and_extent` takes it into the lower flat's mark; `read_type` then
#: sees two uprights, the right one standing wholly higher, says `right_stem_much_higher`, and the right flat is written blue.
#: THE RULE (ours, in a musician's words): where two signs stand one above the other, each sign is read from its own upright and bowl; an upright
#: that reaches up into the sign above -- it stands higher than this flat's upright and its foot stops above the middle of this flat's own bowl --
#: belongs to that sign, and is set aside with every stroke above the bowl. NEVER a natural or a sharp (their second upright reaches the foot of the
#: sign: level with it, or hanging below); never a sign whose own upright and bowl do not read as a flat at a flat's size (`read_type`'s one-stem
#: branch, its 2.247 size floor); it only CONFIRMS a box the detector labelled a flat -- what is left must read "flat", else the sign stays unclear.
#: SIZES: none of its own. "Stands higher" and "stops above the middle of the bowl" are read on the sign's OWN ink (its upright's top, its bowl's
#: top and foot); the flat's size floor is `read_type`'s (the font's, `FLAT_STEM_MIN_SP` / `FLAT_BOWL_MIN_SP`) and the bowl's place is 2.201's
#: `FLAT_BOWL_MIN_FRACTION` -- fixed, not tuned here.
STACKED_FLAT_ENV = "OMR_STACKED_FLAT_READ_FROM_ITS_OWN_UPRIGHT"
STACKED_FLAT_WHY = "flat_read_from_its_own_upright"


def stacked_flat_enabled() -> bool:
    """`OMR_STACKED_FLAT_READ_FROM_ITS_OWN_UPRIGHT` (ROADMAP 2.652). LANDED ON 2026-12-25 (Sean 12-14: land anything
    finished that meets the general criteria). Deny-list: unset and empty are ON; only 0, false, no or off disable it."""
    return os.environ.get(STACKED_FLAT_ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: the rule's guards, by name; `read_from_its_own_upright(..., without=...)` drops one for the controls that show each guard can fail (tests only)
#: (no own bowl is not a guard of its own: without a bowl what is left never reads a flat, so `reads_flat` refuses it)
STACKED_FLAT_GUARDS = ("reaches_up", "foot_above_bowl", "reads_flat")


def read_from_its_own_upright(strokes: Sequence[Any], members: Sequence[int], sp: float, refused_vertical: Sequence[int] = (),
                              without: Sequence[str] = ()) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.652: the lower flat of two stacked signs, read from its own upright and bowl (rule above). `strokes`/`members` as `read_type` takes
    them (a 2.242 whole stroke already expanded into its parts). Returns `{"members": [...], "reading": read_type dict, "set_aside": [...],
    "margin_sp": ...}` where the rule reads a flat, else None (the caller keeps today's reading). Pure. Called only on a box the detector labelled a
    flat whose reading is `right_stem_much_higher`."""
    st = {i: strokes[i] for i in members}
    stems = sorted([i for i, s in st.items() if s.kind == "vertical" and STEM_MIN_SP <= s.length_sp <= STEM_MAX_SP],
                   key=lambda i: _sbox(st[i])[0] + _sbox(st[i])[2])
    if len(stems) != 2:
        return None
    left, right = stems
    lx0, ly0, lx1, ly1 = _sbox(st[left])
    rx0, ry0, rx1, ry1 = _sbox(st[right])
    lcx = (lx0 + lx1) / 2.0
    h = max(1e-9, ly1 - ly0)
    # this flat's own bowl: the ink to the right of its upright, in its lower part (2.201's flat test, unchanged)
    bowl = [i for i, s in st.items() if i not in (left, right) and s.kind != "vertical" and (_sbox(s)[0] + _sbox(s)[2]) / 2.0 > lcx
            and ((_sbox(s)[1] + _sbox(s)[3]) / 2.0 - ly0) / h >= FLAT_BOWL_MIN_FRACTION]
    if not bowl:
        return None                                    # its own bowl was not found: not this rule's to read
    b_mid = (min(_sbox(st[i])[1] for i in bowl) + max(_sbox(st[i])[3] for i in bowl)) / 2.0
    # the right upright reaches UP into the sign above: it starts higher than this flat's upright and its foot stops above the middle of the bowl
    # (a natural's or a sharp's second upright reaches the sign's foot: level with it or hanging below -- never this)
    if not (ry0 < ly0 or "reaches_up" in without) or not (ry1 < b_mid or "foot_above_bowl" in without):
        return None
    keep = sorted([left] + bowl)
    t = read_type(strokes, keep, sp, refused_vertical)
    if t.get("type") != "flat" and "reads_flat" not in without:
        return None                                    # what is left must read a flat at a flat's size, or the sign stays unclear
    return {"members": keep, "reading": t, "set_aside": sorted(i for i in members if i not in keep), "margin_sp": round((b_mid - ry1) / sp, 2)}


def _ext_of_kept(ext: Dict[str, Any], box: Sequence[float], strokes: Sequence[Any], all_st: Sequence[Any], keep: Sequence[int],
                 sp: float) -> Dict[str, Any]:
    """2.652: `ink_members_and_extent`'s dict for the strokes KEPT (indices into `all_st`, the `_expanded` list): the members as ordinals of
    `strokes` (a part answers for its whole stroke) and the box as the kept INK's union -- so the sign's place is measured on its own ink."""
    n = len(strokes)
    owner: Dict[int, int] = {}
    k = n
    for i in ext["members"]:                                            # `_expanded`'s order: each member's parts appended in turn
        parts = getattr(strokes[i], "parts", None) or []
        for _p in parts:
            owner[k] = i
            k += 1
    mem = sorted({owner.get(j, j) for j in keep})
    u = _union([_sbox(all_st[j]) for j in keep])
    x0, y0, x1, y1 = [float(v) for v in box]
    grown_by = [i for i in ext.get("grown_by", []) if i in mem]
    return {**ext, "members": mem, "box": [round(v, 1) for v in u], "grown": bool(grown_by), "grown_by": grown_by,
            "grown_sp": {"up": round(max(0.0, y0 - u[1]) / sp, 2), "down": round(max(0.0, u[3] - y1) / sp, 2)},
            "box_offset_sp": {"top": round((u[1] - y0) / sp, 2), "bottom": round((u[3] - y1) / sp, 2),
                              "left": round((u[0] - x0) / sp, 2), "right": round((u[2] - x1) / sp, 2)}}


def family_row(detector_class: str, box: Sequence[float], strokes: Sequence[Any], shares: Sequence[Tuple[int, float]], sp: float,
               blocked: Sequence[int] = (), rivals: Sequence[str] = ()) -> Dict[str, Any]:
    """The whole family measurement of ONE accidental-family box: extent + type + the detector's label KEPT as a recorded fact (never the filter) and
    its candidate types (the winner's and every merged rival's, in the family only). Plain JSON-able dict."""
    if kind_enabled() and str(detector_class).lower().startswith("accidental"):
        # 2.247 r2: the mark's own ink, the box only the seed (accidental* boxes; a key signature's key* boxes stand in a fixed run and keep the
        # 2.201 extent -- the r2 control lost 4 printed keys on Litolff when they were grown)
        ext = ink_members_and_extent(box, strokes, shares, sp, blocked)
        all_st, mem = _expanded(strokes, ext["members"])                            # a 2.242 whole stroke read by its parts
        t = read_type(all_st, mem, sp, ext["refused_vertical"])
        if (t.get("why") == "right_stem_much_higher" and type_of_class(detector_class) == "flat" and stacked_flat_enabled()):
            # ROADMAP 2.652: the lower flat of two stacked signs is read from its own upright; the upright of the sign above is set aside
            own = read_from_its_own_upright(all_st, mem, sp, ext["refused_vertical"])
            if own is not None:
                ext = _ext_of_kept(ext, box, strokes, all_st, own["members"], sp)
                t = {**own["reading"], "why": STACKED_FLAT_WHY, "set_aside_upright_margin_sp": own["margin_sp"],
                     "set_aside": len(own["set_aside"])}
        t["box_offset_sp"] = ext.get("box_offset_sp")
    else:
        ext = members_and_extent(box, strokes, shares, sp, blocked)
        t = read_type(strokes, ext["members"], sp, ext["refused_vertical"])
    cands: List[str] = []
    for c in [detector_class] + [str(r) for r in rivals]:
        ty = type_of_class(c)
        if ty and ty not in cands:
            cands.append(ty)
    out = {"type": t["type"], "why": t.get("why"), "margin": t.get("margin"),
            "features": {k: v for k, v in t.items() if k not in ("type", "why", "margin")},
            "box": ext["box"], "grown": ext["grown"], "grown_by": ext["grown_by"], "grown_sp": ext["grown_sp"], "members": ext["members"],
            "detector_class": str(detector_class), "detector_type": type_of_class(detector_class), "candidates": cands,
            "agrees_with_detector": (t["type"] == type_of_class(detector_class)) if t["type"] in TYPES else None}
    if kind_enabled():
        out["features"]["class_sign_stands"] = class_sign_stands(out, box, sp)      # 2.247 r2: read by gather_accidental_positions
    return out


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.767 -- A SHARP WITH ONE UPRIGHT BROKEN IS NEVER CALLED A FLAT (flag `OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT`, default ON 2027-01-01)
# ─────────────────────────────────────────────────────────────────────────────
#: CAUSE (Litolff p1 Clarinets bar 18): a printed sharp whose right upright is missing between its two bars. `read_type` counts only an upright of
#: `STEM_MIN_SP` or more, so one is left; the two bars and what remains of the other upright are the "bowl"; it answers flat, over the detector.
#: THE RULE (ours, in a musician's words): a flat is one upright with a closed bowl at its foot and nothing crossing it. Where two bars run out of
#: the upright's LEFT side, and a thin piece of a second upright stands where a sharp's would -- at the upright's top, or down at its foot -- the
#: sign is not called a flat: it is not named (`unclear`), and the note is blue with the detector's sign and `flat` / `sharp` on the record.
#: NEVERS: never where only one of the two marks is there (a staff or ledger line's leftover crosses a real flat; a neighbouring sign's upright
#: stands beside one); never names a sharp from the shape; never a sharp where no sign was boxed; never a key signature's box; changes only a
#: "flat" -- never a natural, a sharp or an unclear reading.
#: INK / BOX ([4.9]): both marks are read from the sign's OWN INK (the union of its strokes' pixels), sized in staff spaces; the box only seeds the
#: strokes, as before.
#: SIZES: the second upright stands `STEM_GAP_MIN_SP` or more from the first and no farther than the sharp is wide; its ends within the sharp's own
#: stagger (`SHARP_STAGGER_MAX_SP` at the top, `SHARP_STAGGER_REVERSE_MAX_SP` at the foot). The other four below are measured on two publishers
#: (Litolff, Breitkopf) and may only NARROW elsewhere (CLAUDE 4).
BROKEN_SHARP_ENV = "OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT"
BROKEN_SHARP_WHY = "a_sharps_two_bars_and_a_piece_of_its_second_upright"
#: a piece of a second upright: no wider than this, and at least this long
UPRIGHT_STUB_MAX_W_SP = 0.32
UPRIGHT_STUB_MIN_H_SP = 0.25
#: the farthest a second upright stands from the first, centre to centre (measured 0.44-0.63)
UPRIGHT_STUB_MAX_GAP_SP = 0.8
#: a bar crossing the upright: ink running at least this far out of its left side, over at least this height
BAR_OUT_LEFT_MIN_SP = 0.2
BAR_MIN_H_SP = 0.15


def broken_sharp_enabled() -> bool:
    """`OMR_SHARP_WITH_A_BROKEN_UPRIGHT_IS_NO_FLAT` (ROADMAP 2.767), ON by default since 2027-01-01; 0, false, no or off turn it OFF."""
    return os.environ.get(BROKEN_SHARP_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _runs(flags: Any) -> List[Tuple[int, int]]:
    """[(start, end_exclusive)] of the True runs of a 1-d boolean array."""
    idx = np.flatnonzero(flags)
    if not idx.size:
        return []
    cut = np.flatnonzero(np.diff(idx) > 1)
    return [(int(a), int(b) + 1) for a, b in zip(np.r_[idx[0], idx[cut + 1]], np.r_[idx[cut], idx[-1]])]


def a_sharps_marks(ink: Any, upright: Sequence[float], sp: float) -> Dict[str, Any]:
    """The two marks of a sharp around the ONE upright a flat was read from. `ink` = the sign's own ink as a boolean array; `upright` = its
    (x0, y0, x1, y1) and `sp` the staff space, both in the array's pixels. Returns `{"bars_out_left": n, "upright_pieces": [(top, bottom)]}`
    (heights in spaces below the upright's top). Pure."""
    x0, y0, x1, y1 = [float(v) for v in upright]
    h = (y1 - y0) / sp
    left: List[bool] = []
    right: List[bool] = []
    for row in ink:
        out = stub = False
        for a, b in _runs(row):
            if a <= x1 and b >= x0:                                     # the run through the upright: what runs out of its left side
                out = out or (x0 - a) / sp >= BAR_OUT_LEFT_MIN_SP
            elif a >= x1 and (b - a) / sp <= UPRIGHT_STUB_MAX_W_SP:     # a thin run apart from it, where a second upright stands
                stub = stub or STEM_GAP_MIN_SP <= ((a + b) / 2.0 - (x0 + x1) / 2.0) / sp <= UPRIGHT_STUB_MAX_GAP_SP
        left.append(out)
        right.append(stub)
    bars = [r for r in _runs(np.array(left, dtype=bool)) if (r[1] - r[0]) / sp >= BAR_MIN_H_SP]
    pieces = []
    for a, b in _runs(np.array(right, dtype=bool)):
        top, bot = (a - y0) / sp, (b - y0) / sp
        if (b - a) / sp >= UPRIGHT_STUB_MIN_H_SP and (top <= SHARP_STAGGER_MAX_SP or bot >= h - SHARP_STAGGER_REVERSE_MAX_SP):
            pieces.append((round(top, 2), round(bot, 2)))
    return {"bars_out_left": len(bars), "upright_pieces": pieces}


def never_a_flat_from_a_sharp(fam: Dict[str, Any], strokes: Sequence[Any], image: Any, box: Sequence[float], sp: float) -> Dict[str, Any]:
    """ROADMAP 2.767 (rule above): `fam` is `family_row`'s dict for an `accidental*` box; `strokes` the cell's strokes; `image` the cell's
    staff-erased raster (`image_no_staff`, ink = 0, canonical px -- the stroke map's own masks are reduced too far to keep a broken upright apart
    from a bar); `sp` canonical px. Returns `fam` unchanged unless its flat shows both marks of a sharp."""
    if (not broken_sharp_enabled() or fam.get("why") != "one_stem_with_a_bowl" or image is None
            or not str(fam.get("detector_class", "")).lower().startswith("accidental")):
        return fam
    parts = [p for i in fam.get("members") or () if 0 <= i < len(strokes) for p in (getattr(strokes[i], "parts", None) or [strokes[i]])]
    stems = [p for p in parts if p.kind == "vertical" and STEM_MIN_SP <= p.length_sp <= STEM_MAX_SP]
    if len(stems) != 1:
        return fam
    sx0, sy0, sx1, sy1 = _sbox(stems[0])
    img = np.asarray(image)
    # the sign's rows, and across only as far as a bar or a second upright can reach
    top = max(0, int(min(fam["box"][1], sy0) - 0.3 * sp))
    bottom = min(img.shape[0], int(max(fam["box"][3], sy1) + 0.3 * sp) + 1)
    left = max(0, int(sx0 - sp))
    right = min(img.shape[1], int(sx1 + UPRIGHT_STUB_MAX_GAP_SP * sp + UPRIGHT_STUB_MAX_W_SP * sp) + 1)
    marks = a_sharps_marks(img[top:bottom, left:right] == 0, (sx0 - left, sy0 - top, sx1 - left, sy1 - top), sp)
    if marks["bars_out_left"] < 2 or not marks["upright_pieces"]:
        return fam
    det = fam.get("detector_type")
    could = ["sharp", "flat"] + ([det] if det in TYPES and det not in ("sharp", "flat") else [])
    out = dict(fam, type="unclear", why=BROKEN_SHARP_WHY, margin=None, agrees_with_detector=None)
    out["features"] = dict(fam.get("features") or {}, shape_candidates=could, **marks)
    if kind_enabled():
        out["features"]["class_sign_stands"] = class_sign_stands(out, box, sp)
    return out


def anchor_fraction(t: str) -> Optional[float]:
    """The staff-position anchor of each TYPE on the mark's own (grown) box: the font's, as `gather._ANCHOR_FRACTION` states for the classes
    (flat 0.715 -- its stem rises above the bowl; natural and sharp 0.5). A type the strokes did not name has none."""
    return {"flat": 0.715, "natural": 0.504, "sharp": 0.501}.get(t)


def guess_of(fam: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The GUESSED flag an accidental written through its family reading carries, or None where the reading only AGREES with a lone detector class.

    Nothing the strokes say is READ (`READ_MARGIN` is None): they are a second reader of the raster the detector read, so they count once, not twice
    (CLAUDE section 4). Agreement with ONE detector class is not new evidence and changes nothing (the accidental stays as it was: READ). A guess is
    written where (a) the strokes name a type the detector's box did not carry, (b) the detector offered more than one type for the ink, (c) the box
    was labelled `key*` (a role claim the position, not the label, now settles), or (d) the strokes cannot tell (`unclear`), whatever alteration
    the row then carries is the detector's candidate. Candidates: the chosen type first, then the rest, each with a support."""
    if not fam:
        return None
    t = fam.get("type")
    det_class = str(fam.get("detector_class") or "")
    cands = [str(c) for c in (fam.get("candidates") or ())]
    clear = t in TYPES
    chosen = t if clear else (fam.get("detector_type") or (cands[0] if cands else None))
    lone_agree = clear and cands == [t] and not det_class.lower().startswith("key")
    if lone_agree:
        return None
    order = [chosen] + [c for c in cands if c != chosen] if chosen else list(cands)
    if clear and t not in order:
        order = [t] + order
    # ROADMAP 2.247 (flag `OMR_ACCIDENTAL_KIND`; only its readings carry `shape_candidates`): the kinds the SHAPE could not tell apart join the
    # candidates, so a written guess shows both (never the class alone where the shape says "natural or flat").
    for c in ((fam.get("features") or {}).get("shape_candidates") or ()):
        if c not in order:
            order.append(c)
    out = []
    for i, c in enumerate(order):
        if c is None:
            continue
        out.append({"value": c, "support": (fam.get("margin") if (i == 0 and clear and fam.get("margin") is not None) else 1.0)})
    return {"candidates": out, "chosen": {"value": chosen}, "margin": fam.get("margin"), "why": fam.get("why")}
