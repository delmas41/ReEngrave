"""ROADMAP 2.372 -- EVERY SYMBOL HAS A SIZE IT NEVER LEAVES. STAGED ADJUDICATE, PURE: imports nothing from the pipeline.

Sean, 2026-11-30: *"Because boxes can be put up randomly, I don't think they can help us identify what something is, but I do think
they can help us tell what something is not."* And: *"something like a rule like that might prevent it from accidentally calling it
something that it's not."*

Two rules, each behind its own switch, both default OFF (Sean approved the build 2026-11-30; he decides any landing):

1. A REST'S VALUE IS TOLD BY HOW TALL ITS INK STANDS (`OMR_REST_VALUE_BY_INK_HEIGHT`). A quarter rest stands about three spaces
   tall, an eighth rest about two, a whole or half rest half a space (SMuFL: 2.99 / 1.70 / 0.58; a sixteenth rest 2.72, so it
   stands with the quarter, not the eighth). The detector's box says where to look; the rest's OWN ink -- every stroke of the
   connected piece the box stands on, read from the shared stroke map (`Q.STROKE`, staff lines erased and measured locally) --
   says how tall it is. Where that height sits clearly in ONE kind's range and the detector class names another kind, the ink
   names the value. NEVER from the box's own height (2026-11-30 rest sheet: box height is the wrong axis -- eleven of Sean's
   quarters are boxed under 2.5 spaces); NEVER where the height sits between two kinds, or where two kinds share it (a quarter
   and a sixteenth both stand about three spaces), or where the rest's ink cannot be told apart from its neighbours' (one piece
   with a stem, a beam, a head): there the rule says nothing and the reading stays as it was, its candidates and margin recorded.

2. A NOTEHEAD BOX TWICE AS TALL AS A HEAD IS NOT ONE HEAD (`OMR_ONE_HEAD_SIZE`). A head stands one space tall; on the plate the
   numbers come from its box is at most 1.52 spaces (396 judged-right heads; p99 1.27). A box two spaces tall or more holds a
   sharp, a flat, a stem, a slash, part of a clef, a rehearsal letter -- or two or three real heads of a chord (Sean's tall-box
   sheet, 2026-11-30: 8 of 24, all Litolff). NOT the judged envelope +10% (1.40): this lane's own crop look (ours, not judged) at
   the 56 Brahms boxes written as heads between 1.40 and 2.0 spaces tall found about half real single heads (a head with a piece
   of staff line, ledger or stem in its box), so that cut would lose real notes.
   So the word is "not ONE head", never "not a note": the box is HELD (unread, the margin recorded), never written as one note --
   and NEVER held where a real head inside it would be lost: where the box's own ink holds a head that no other written head box
   stands on, the rule leaves the box alone (it hands it on to the chord readers that exist today).

Both ranges are MEASURED ON ONE PLATE (Brahms, Breitkopf & Haertel, IMSLP 317803; `out/print/symbol-sizes/`), so by CLAUDE.md §4 a
cut-off tuned on our plates may only narrow or hold, never decide a kind: each rule is SCOPED to that edition (`in_scope`), the
rest's value is written GUESSED (blue) with both candidates, and the head rule only holds. Litolff is untouched (30 judged heads).

CONVENTION ASSUMED: a printed rest's height in staff spaces names its kind (quarter ~3, eighth ~2, whole/half ~0.5); one printed
notehead is never boxed two spaces tall. WHAT WOULD FALSIFY IT: a mark Sean names a quarter rest whose traced ink stands in the
eighth range (or the reverse); a box held by rule 2 that Sean reads as one notehead. NOT CONFIRMED by Sean beyond the two sheets.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

OFF_WORDS = ("", "0", "false", "no", "off")

REST_ENV = "OMR_REST_VALUE_BY_INK_HEIGHT"
HEAD_ENV = "OMR_ONE_HEAD_SIZE"


def rest_enabled() -> bool:
    """`OMR_REST_VALUE_BY_INK_HEIGHT` (ROADMAP 2.372 rule 1), default ON since 2026-12-01 (an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(REST_ENV, "1").strip().lower() not in OFF_WORDS


def head_enabled() -> bool:
    """`OMR_ONE_HEAD_SIZE` (ROADMAP 2.372 rule 2), default ON since 2026-12-01 (an explicit 0/false/no/off/empty disables)."""
    return os.environ.get(HEAD_ENV, "1").strip().lower() not in OFF_WORDS


#: The editions the measured ranges come from (IMSLP id inside `Q.DOCUMENT_IDENTITY.detail.edition_path`): Brahms 1/i, Breitkopf.
SCOPE_EDITIONS = ("imslp317803",)


def in_scope(identity_detail: Optional[Dict[str, Any]]) -> bool:
    """True only for an edition the ranges were measured on. No identity row: out of scope (the rule says nothing)."""
    path = str((identity_detail or {}).get("edition_path") or "")
    return any(e in path for e in SCOPE_EDITIONS)


# ── rule 1: a rest's value from its ink height ──────────────────────────────────────────────────────────────────────────────────────

#: Ink height (staff spaces) of each rest kind's judged marks on the scoped plate (`out/print/symbol-sizes/`, 2.372 step 0 and this
#: lane's own trace of Sean's 2026-11-30 rest sheet). A height inside a band names those kinds; a height between bands names none.
#: The quarter band also holds a sixteenth (SMuFL 2.72 against 2.99), so it names two kinds and settles nothing between them.
REST_HEIGHT_BANDS: Tuple[Tuple[Tuple[str, ...], float, float], ...] = (
    (("whole", "half"), 0.40, 1.00),
    (("eighth",), 1.55, 2.45),
    (("quarter", "16th"), 2.70, 3.60),
)

#: the detector rest classes this rule may re-value, and the kind each names
REST_CLASS_KIND = {"restquarter": "quarter", "rest8th": "eighth", "rest16th": "16th"}
#: the value (quarters) of the kinds the rule may write
REST_KIND_BEATS = {"quarter": 1.0, "eighth": 0.5, "16th": 0.25}

#: the rest's ink, read from the stroke map: the strokes the box covers, and every stroke of the same connected piece. A piece
#: wider or taller than any rest is printed is one with a neighbour (Litolff MERGES): the rest cannot be isolated.
REST_INK_MAX_W_SP = 2.6
REST_INK_MAX_H_SP = 4.2
#: a stroke this long inside the piece is a stem or a barline, never a rest's
REST_STROKE_MAX_LEN_SP = 3.8
#: a piece of the rest cut off by an erased staff line (Breitkopf SHATTERS): its gap to the rest is at most this, a staff line
#: (read locally, at the strokes' own ends) lies inside the gap, and it stands inside the rest's columns
LINE_GAP_MAX_SP = 0.45
LINE_STEP_TOL = 0.35


def _as_float_box(b) -> Optional[Tuple[float, float, float, float]]:
    if not isinstance(b, (list, tuple)) or len(b) < 4:
        return None
    try:
        return tuple(float(v) for v in b[:4])      # type: ignore[return-value]
    except (TypeError, ValueError):
        return None


def _step_at(st: Dict[str, Any], y: float) -> Optional[float]:
    """The staff step (half spaces from the top line, measured locally by the stroke map at the stroke's own end) at height `y`
    (cell canonical px), extrapolated from the stroke's nearer measured end; None without a measured end or a local space."""
    ends, steps, sp = st.get("ends"), st.get("end_steps_from_top"), st.get("staff_space_local_px")
    if not (isinstance(ends, (list, tuple)) and len(ends) >= 4 and isinstance(steps, (list, tuple)) and len(steps) >= 2 and sp):
        return None
    try:
        pts = [(float(ends[1]), float(steps[0])), (float(ends[3]), float(steps[1]))]
        y0, s0 = min(pts, key=lambda p: abs(p[0] - y))
        return s0 + (y - y0) * 2.0 / float(sp)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def rest_ink(strokes: Dict[int, Dict[str, Any]], covered: Sequence[int]) -> Dict[str, Any]:
    """The rest's own ink, from the cell's stroke map: `strokes` {ordinal: Q.STROKE detail + `kind`}, `covered` the ordinals the
    rest box covers (Q.GLYPH_STROKES value). Returns `{"read": True, "height_sp", "width_sp", "members", "bridged"}` or
    `{"read": False, "why": ...}` -- never a height it could not isolate."""
    seeds = [o for o in covered if o in strokes]
    if not seeds:
        return {"read": False, "why": "no_stroke_under_the_box"}
    comps = {strokes[o].get("component") for o in seeds}
    members = set(seeds)
    if None not in comps:
        members |= {o for o, s in strokes.items() if s.get("component") in comps}
    bridged: List[int] = []

    def extent(ms: Iterable[int]):
        bs = [_as_float_box(strokes[o].get("stroke_box")) for o in ms]
        bs = [b for b in bs if b]
        if not bs:
            return None
        return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[0] + b[2] for b in bs), max(b[1] + b[3] for b in bs))

    sps = [float(strokes[o].get("staff_space_local_px") or 0.0) for o in members]
    sps = [s for s in sps if s > 0]
    if not sps:
        return {"read": False, "why": "no_local_staff_space"}
    sp = sum(sps) / len(sps)
    # a piece cut off by an erased staff line joins the rest (repeat: a rest can cross two lines)
    for _ in range(3):
        ext = extent(members)
        if ext is None:
            return {"read": False, "why": "no_stroke_box"}
        x0, y0, x1, y1 = ext
        added = False
        for o, s in strokes.items():
            if o in members:
                continue
            b = _as_float_box(s.get("stroke_box"))
            if b is None or (s.get("kind") not in ("blob", "vertical", "curve", "horizontal")):
                continue
            bx0, by0, bx1, by1 = b[0], b[1], b[0] + b[2], b[1] + b[3]
            ov = min(x1, bx1) - max(x0, bx0)
            if ov <= 0.5 * min(x1 - x0, bx1 - bx0):
                continue
            if by0 >= y1:
                gap, ya, yb = by0 - y1, y1, by0
            elif by1 <= y0:
                gap, ya, yb = y0 - by1, by1, y0
            else:
                continue
            if gap > LINE_GAP_MAX_SP * sp:
                continue
            # a staff line stands in the gap, read at the strokes' own ends (local), never a staff-wide value
            sa = _step_at(s, (ya + yb) / 2.0)
            if sa is None:
                continue
            k = round(sa / 2.0) * 2.0
            if not (0.0 <= k <= 8.0) or abs(sa - k) > LINE_STEP_TOL + 0.5 * gap * 2.0 / sp:
                continue
            members.add(o)
            bridged.append(o)
            added = True
        if not added:
            break
    ext = extent(members)
    if ext is None:
        return {"read": False, "why": "no_stroke_box"}
    w, h = (ext[2] - ext[0]) / sp, (ext[3] - ext[1]) / sp
    longest = max(float(strokes[o].get("length_spaces") or 0.0) for o in members)
    out = {"height_sp": round(h, 3), "width_sp": round(w, 3), "members": sorted(members), "bridged": sorted(bridged),
           "longest_stroke_sp": round(longest, 3), "space_px": round(sp, 2)}
    if w > REST_INK_MAX_W_SP or h > REST_INK_MAX_H_SP or longest > REST_STROKE_MAX_LEN_SP:
        return {"read": False, "why": "one_piece_with_a_neighbour", **out}
    return {"read": True, **out}


def rest_kinds_by_height(h: float) -> Dict[str, Any]:
    """The kinds a rest of ink height `h` (staff spaces) can be, with the signed margin to the nearest band edge (positive = inside
    by this much) and the band edges either side. `kinds` is () where the height sits between bands."""
    best = None
    for kinds, lo, hi in REST_HEIGHT_BANDS:
        m = min(h - lo, hi - h)
        if best is None or m > best[1]:
            best = (kinds, m, lo, hi)
    assert best is not None
    kinds, m, lo, hi = best
    return {"kinds": kinds if m >= 0 else (), "margin_sp": round(m, 3), "nearest": list(kinds), "band": [lo, hi]}


def rest_value_by_height(cls: str, ink: Dict[str, Any]) -> Dict[str, Any]:
    """What the ink says of a rest the detector classed `cls`. `{"act": "revalue", "kind", ...}` where the height names ONE kind
    and the class another; `{"act": "agrees"}` where it names the class's kind; otherwise `{"act": "abstain", "why", ...}` with the
    candidates and margin -- the reading stays as it was (rule 8)."""
    cls_kind = REST_CLASS_KIND.get(str(cls or "").lower())
    if cls_kind is None:
        return {"act": "abstain", "why": "class_not_measured"}
    if not ink.get("read"):
        return {"act": "abstain", "why": "ink_not_isolated:" + str(ink.get("why")), "ink": ink}
    k = rest_kinds_by_height(float(ink["height_sp"]))
    detail = {"ink_height_sp": ink["height_sp"], "class_kind": cls_kind, "height_names": list(k["kinds"]),
              "margin_sp": k["margin_sp"], "band": k["band"], "nearest": k["nearest"]}
    if not k["kinds"]:
        return {"act": "abstain", "why": "height_between_kinds", **detail}
    if cls_kind in k["kinds"]:
        return {"act": "agrees", **detail}
    if len(k["kinds"]) != 1 or k["kinds"][0] not in REST_KIND_BEATS:
        return {"act": "abstain", "why": "height_names_two_kinds", **detail}
    return {"act": "revalue", "kind": k["kinds"][0], **detail}


#: A STEM IS NOT A REST (rule 1, the "not" half; Sean's judged stems called quarter rests: Brahms rest-height extra sheet tiles 4 and 14,
#: Litolff whole-rest-or-note sheet tile 22 -- *"the stem of an eighth note"*, *"the stem of a couple of eighth notes"*). A rest's own
#: ink never holds a straight stroke longer than 3.5 spaces (the longest in 19 judged Brahms quarter rests is 3.19, +10%); a straight
#: stroke longer is a stem. On the Brahms plate the replayed record's 10 written quarter-rest boxes over 3.37 spaces tall hold such a
#: stroke in 7 (two of the other three are real-looking rests -- a rest's own horizontal stroke, blobs -- the third has no stroke under
#: its box) -- so the bound is the stroke, never the box height (3.37 would have held a rest 3.41 tall).
#: On Litolff the stem of tile 22 stands 3.38 (its scan is shorter), so there the witness is the box: 5.35 = the tallest judged-right
#: quarter-rest box on that plate (4.86) +10%. Both only HOLD the box unread (rule 8) -- never name what it is.
REST_STRAIGHT_STROKE_MAX_SP = 3.5
#: 2.372 r2 (Sean 2026-12-01: tile 4, Brahms p12, *"a quarter note rest"*, held as a stem): the straight stroke is measured where THE BOX
#: stands on it, never by its whole length. That stroke ran 3.69 spaces because the stroke map had joined the rest's slanting body to a
#: neighbouring head's stem above the box (1.13 spaces of it stand outside the box); inside the box it is 2.50. A stem boxed as a "rest"
#: stands in its box: the 8 judged stems and flagged stems hold 3.07 to 3.99 spaces of straight stroke inside the box, the 17 judged
#: quarter rests 1.57 to 2.77. A quarter rest is about three spaces tall (SMuFL 2.99), so a straight stroke longer than three spaces
#: inside its box is a stem. Brahms only; the whole-stroke bound above stays for a box with no position to measure by.
REST_STRAIGHT_INSIDE_BOX_MAX_SP = 3.0
#: 2.372 r3 (Sean's 2.145-review tile 1, Brahms p5: *"4 rest"*; the quarter rest boxed beside it stands 3.04 spaces of straight stroke inside
#: its box -- OFF wrote it a rest, the r2 rule held it and a notehead was then written on a real rest's ink): the judged rests top out at
#: 3.04 and the judged stems start at 3.07, so the length cannot tell them apart there. A quarter rest is drawn as a body with a bar at its
#: top and a hook at its foot -- every one of the 18 judged rests has a blob or a horizontal stroke beside its long stroke; a stem has
#: none (at most the curve of its flag). So a straight stroke longer than three spaces holds the box (it is a stem) only where it is clear
#: of the rests (3.04 +10% = 3.35, never lower) OR nothing of a rest's body stands beside it. In between the rule says nothing.
REST_STRAIGHT_CLEAR_MAX_SP = 3.35
#: the kinds of stroke a rest's own body is made of beside its long stroke (bar, hook, blob); a flag's curve is none of them
REST_BODY_PIECE_KINDS = ("blob", "horizontal")
REST_BOX_MAX_H_SP_BY_EDITION ={"imslp984073": 5.35}
HOLD_EDITIONS = ("imslp317803", "imslp984073")
REASON_REST_TALL = "taller_than_one_rest"


def hold_edition(identity_detail: Optional[Dict[str, Any]]) -> Optional[str]:
    """The measured edition (IMSLP id) a hold bound belongs to, or None: no identity row / another edition = the rule says nothing."""
    path = str((identity_detail or {}).get("edition_path") or "")
    for e in HOLD_EDITIONS:
        if e in path:
            return e
    return None


def rest_box_is_not_one_rest(cls: object, box_h_sp: Optional[float], strokes: Dict[int, Dict[str, Any]], covered: Sequence[int],
                             edition: Optional[str], box_y: Optional[float] = None,
                             box_h: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """Whether a quarter-rest-class box holds a STEM, not a rest: its own covered ink holds a straight stroke longer than any rest's
    own where the box stands on it (Brahms; `box_y`/`box_h` = the box's top and height in the stroke map's own pixels, whole stroke
    where none is given), or the box stands taller than any rest box judged right on the plate (Litolff). `{"why", "margin"}` with the
    margin past the bound (staff spaces, positive), else None. Never from a box in a plate whose bound is the stroke; never a value."""
    if str(cls or "").lower() != "restquarter" or edition is None:
        return None
    if edition == "imslp317803":
        best, bound, best_o = None, REST_STRAIGHT_STROKE_MAX_SP, None
        in_box = False
        for o in covered:
            s = strokes.get(o)
            if s and s.get("kind") == "vertical":
                ln = float(s.get("length_spaces") or 0.0)
                b, sp = _as_float_box(s.get("stroke_box")), float(s.get("staff_space_local_px") or 0.0)
                if box_y is not None and box_h is not None and b is not None and sp > 0:
                    ln, bound, in_box = max(0.0, min(b[1] + b[3], box_y + box_h) - max(b[1], box_y)) / sp, REST_STRAIGHT_INSIDE_BOX_MAX_SP, True
                if ln > bound and (best is None or ln > best):
                    best, best_o = ln, o
        if best is not None and in_box:
            # 2.372 r3: between a rest's tallest straight stroke and a stem's shortest the two kinds meet (3.04 vs 3.07 spaces), so the
            # length alone decides only where it is clear; in between a stem is told by what ELSE stands in its box.
            if best <= REST_STRAIGHT_CLEAR_MAX_SP and any(
                    (strokes.get(o) or {}).get("kind") in REST_BODY_PIECE_KINDS for o in covered if o != best_o):
                return None     # cannot tell: a rest's own pieces stand beside the long stroke -- the reading stays as it was
        if best is not None:
            return {"why": "a_straight_stroke_longer_than_any_rest", "margin": round(best - bound, 3),
                    "longest_stroke_sp": round(best, 3), "bound_sp": bound}
        return None
    bound = REST_BOX_MAX_H_SP_BY_EDITION.get(edition)
    if bound is not None and box_h_sp and box_h_sp > bound:
        return {"why": "box_taller_than_any_judged_rest", "margin": round(float(box_h_sp) - bound, 3),
                "box_height_sp": round(float(box_h_sp), 3), "bound_sp": bound}
    return None


# ── rule 2: a notehead box taller than one head ─────────────────────────────────────────────────────────────────────────────────────

#: a box this tall (staff spaces) is twice a head's height: no single head is boxed so tall on the scoped plate (judged-right
#: heads max 1.52); the judged envelope +10% (1.40) was measured against real heads and loses them (see the module docstring)
HEAD_BOX_MAX_H_SP = 2.0
REASON_TALL_NOT_ONE = "taller_than_one_head"


def head_box_taller_than_one_head(cls: object, h_sp: Optional[float]) -> Optional[float]:
    """The margin (staff spaces past the bound, positive) when a notehead-class box is taller than any one head is printed, else
    None. Says nothing of what the box holds."""
    if not str(cls or "").lower().startswith("notehead") or not h_sp or h_sp <= 0:
        return None
    if h_sp > HEAD_BOX_MAX_H_SP:
        return round(float(h_sp) - HEAD_BOX_MAX_H_SP, 3)
    return None


#: a head's own ink in the stroke map: one blob the size and fill of a printed head (the numbers `box_kind` reads a head's blob by,
#: `HEAD_BLOB_W_SP` / `HEAD_BLOB_H_SP` / `HEAD_FILL_MIN`, read from there so the two never disagree)
from .box_kind import HEAD_BLOB_W_SP, HEAD_BLOB_H_SP, HEAD_FILL_MIN  # noqa: E402


def head_blobs(strokes: Dict[int, Dict[str, Any]], ordinals: Iterable[int]) -> List[int]:
    """The strokes among `ordinals` whose ink is one head's: a blob a printed head's size, filled as a head is (a hollow head's
    ring counts by its outline: the hole is part of the head)."""
    out = []
    for o in ordinals:
        s = strokes.get(o)
        if not s or s.get("kind") != "blob":
            continue
        b, sp = _as_float_box(s.get("stroke_box")), float(s.get("staff_space_local_px") or 0.0)
        if b is None or sp <= 0:
            continue
        w, h = b[2] / sp, b[3] / sp
        fill = float(s.get("fill") or 0.0) + float(s.get("hole_share") or 0.0)
        if HEAD_BLOB_W_SP[0] <= w <= HEAD_BLOB_W_SP[1] and HEAD_BLOB_H_SP[0] <= h <= HEAD_BLOB_H_SP[1] and fill >= HEAD_FILL_MIN:
            out.append(o)
    return out


def tall_box_hold(strokes: Dict[int, Dict[str, Any]], covered: Sequence[int],
                  other_head_boxes: Sequence[Tuple[float, float, float, float]], on_a_stem: bool = False,
                  space: Optional[float] = None) -> Dict[str, Any]:
    """Rule 2's hand-on test for a box already known taller than one head. `covered` = the strokes the box covers
    (Q.GLYPH_STROKES); `other_head_boxes` = the cell's OTHER notehead-class boxes (x, y, w, h, canonical px). The box is HELD
    only where no head-shaped ink inside it is left without another head box standing on it: holding it then loses no head.
    Where such a head is inside, the box is LEFT ALONE (the chord and second-head readers of today keep it) -- `hold` False, the
    heads named. A box GATHER's stacked-head fit already stands on a stem (`on_a_stem`: Q.STACKED_HEAD_FIT filed for it) is handed on
    to that reader and never held -- a real head with its flag boxed together is that (Sean's tall-box tile 8, Brahms p3). No stroke
    map: `hold` False (rule 8: cannot tell is not "no head here").
    2.372 r2 (Sean 2026-12-01, tile 9: *"most of an eighth note, the head and stem, and most of the flag"*): the held box is not "no
    note" -- the head inside it is a real head, and the hold is right only because ANOTHER box stands on that head and writes it
    (`carried_by`: indices into `other_head_boxes`, filed on every hold). A box that is itself taller than one head (`space` given)
    writes nothing, so it never carries a head: two tall boxes over one head would otherwise hold each other and lose it."""
    if on_a_stem:
        return {"hold": False, "why": "on_a_stem_the_chord_readers_hold"}
    if not strokes or not covered:
        return {"hold": False, "why": "no_stroke_map"}
    heads = head_blobs(strokes, covered)
    carriers = [i for i, (x, y, w, h) in enumerate(other_head_boxes)
                if not (space and space > 0 and h / space > HEAD_BOX_MAX_H_SP)]
    alone, carried_by = [], set()
    for o in heads:
        b = _as_float_box(strokes[o].get("stroke_box"))
        cx, cy = b[0] + b[2] / 2.0, b[1] + b[3] / 2.0
        on = [i for i in carriers if other_head_boxes[i][0] <= cx <= other_head_boxes[i][0] + other_head_boxes[i][2]
              and other_head_boxes[i][1] <= cy <= other_head_boxes[i][1] + other_head_boxes[i][3]]
        if on:
            carried_by.update(on)
        else:
            alone.append(o)
    if alone:
        return {"hold": False, "why": "a_head_inside_no_other_box_holds", "heads": heads, "alone": alone}
    return {"hold": True, "heads": heads, "alone": [], "carried_by": sorted(carried_by)}
