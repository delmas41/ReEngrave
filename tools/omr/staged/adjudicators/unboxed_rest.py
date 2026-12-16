"""Eighth and quarter rests the detector never boxed -- ROADMAP 2.99.

2.96 (FINDINGS `omr-bar-sum-holdout-2026-09` §2.96) found 448 held bars that
hold rest-shaped ink no box accounts for, and Sean's tiles 7-9 confirmed that
the ink is real: three of three bars hold an eighth rest the detector never
drew -- BUT on tile 7 the first marked piece was a FLAT, not the rest. Shape
alone over-counts; the mark has to be read on its shape AND its place.

## Stage

ADJUDICATE: *what does this ONE thing mean, on what evidence?* The evidence is
the CLUSTER'S OWN, read by GATHER (`Q.UNBOXED_REST_SHAPE`): its width and
height in staff spaces, the local staff step of its centre, how much of it a
standing detector box covers (and of what class), the share of its height one
pixel column fills, and the nearest notehead to its right.

⚠️⚠️ **NO BAR IS CONSULTED, AND THAT IS THE RULE** (CLAUDE.md §2 rule 8, §10:
*"two witnesses off the same raster fall silent together"*). That the bar is
short by exactly an eighth is not a second witness that the ink is a rest: the
bar's sum is made of the same readings the mark was lost from. The registry
declares no meter, event, duration or voice quantity, so none can be read, and
a test asserts it. A short bar may at most RANK between rest candidates the
shape already allows, in INFER, labelled -- there is none, the shape admits
one candidate. If the shape cannot tell, this ABSTAINS and the bar stays held
out (2.8).

## What it decides

* `"eighth"` / `"quarter"` -- the ink has the rest's shape for that value,
  hangs on the middle of the staff, carries no vertical stroke (a flat, a
  sharp and a natural are a stem with a bowl), has no notehead just to its
  right that it could be the accidental of, lies outside the clef/key/meter
  header, and no standing box covers it.
* `False` -- the ink is already read as a standing glyph (a rest box is the
  positive control, an accidental box the negative one), or it carries a
  vertical stroke.
* abstain -- anything else: partial cover, a head beside it, in the header,
  a shape between the windows.

EVALUATE's `size_unboxed_rest` gives a decided rest its length; EXPORT writes
it as a rest.
"""
from __future__ import annotations

from typing import Any, Dict

from .. import margins as M
from ..adjudicate import Evidence, Mode, Ruling, decision
from ..record import Kind, Q

#: Windows, in STAFF SPACES and bins, READ OFF the clusters the detector's OWN
#: standing boxes cover in the same records (FINDINGS 2.99, the controls
#: table): 17 standing `rest8th` (w 1.31-1.46, h 1.81-2.35, step 3.4-4.0,
#: mass_y 0.34-0.48), 81+ standing `restQuarter` (w 1.08-1.34, h 2.7-3.4,
#: step 4.4-5.0) and the flats/sharps beside them (a full-height stroke on
#: the LEFT). Wider than the measured spread, narrower than the neighbours.
EIGHTH_WIDTH_SPACES = (1.1, 1.6)
EIGHTH_HEIGHT_SPACES = (1.5, 2.5)
EIGHTH_STEP = (3.2, 4.4)
#: An eighth rest's ink sits in its UPPER half (the blob, then the tail).
EIGHTH_MAX_MASS_Y = 0.50
QUARTER_WIDTH_SPACES = (1.0, 1.45)
QUARTER_HEIGHT_SPACES = (2.65, 3.5)
QUARTER_STEP = (3.7, 5.3)
REST_MAX_PIECES = 3
#: `Q.UNBOXED_REST_SHAPE.column_profile` is the cluster's tallest ink column in
#: each of six equal-width slices, as a share of its height. A flat or a
#: natural is a stem with a bowl: the LEFT slices are (nearly) full and the
#: rest are not. A sharp is two such strokes. An eighth rest has no slice
#: above this on its left; a quarter rest peaks in the MIDDLE.
STROKE_SHARE = 0.9
EIGHTH_LEFT_BINS_MAX = 0.65     # the two left slices
EIGHTH_MAX_COLUMN_SHARE = 0.92
QUARTER_PEAK_SHARE = 0.85
#: A sharp or a natural is TWO strokes: its right slices fill again. A quarter
#: rest's right side is thin (0.09-0.63 on the 100 standing ones).
QUARTER_RIGHT_BIN_MAX = 0.65
QUARTER_FOURTH_BIN_MAX = 0.85
#: A quarter rest is followed by no notehead this close (0 of 100 standing ones
#: have one within 3 spaces), but an arpeggio line -- the same zigzag -- stands
#: against its chord. A head this near on the right makes the ink the wiggle
#: of a chord, not a rest.
QUARTER_HEAD_BESIDE_SPACES = 1.0
QUARTER_HEAD_BESIDE_DY_SPACES = 2.5
#: Covered by standing boxes by this much or more = already read; between the
#: two bounds = a claim this decision cannot see past.
COVERED_SHARE = 0.5
#: A rest has a body: the tallest ink column of the 140 standing Brahms rests
#: is at least 49% of their height. Ink with no column above this is a thin
#: stroke -- the END OF A SLUR (Sean, tile 10 of 2.99: Brahms p1 s1 staff 3
#: bar 6, 0.395), a tie's tip -- whatever its size and place.
THIN_STROKE_MAX_COLUMN_SHARE = 0.45
TOUCHED_SHARE = 0.1

# ── ROADMAP 2.106: how close each call came (bookkeeping, no decision) ──────
#
# `margin` is in each cut's OWN unit (spaces, a share of the column, a step);
# `margin_axis` names the tightest one. >= 0: the verdict reached cleared its
# cut by that much; < 0: the rule declined, short of the nearer candidate.
# `band` is None where the cut is one line with no declared abstention band.
_MIXED = "mixed (spaces, steps, column share)"
_SHAPE_BAND = {"width_spaces/eighth": EIGHTH_WIDTH_SPACES,
               "height_spaces/eighth": EIGHTH_HEIGHT_SPACES,
               "staff_step/eighth": EIGHTH_STEP,
               "width_spaces/quarter": QUARTER_WIDTH_SPACES,
               "height_spaces/quarter": QUARTER_HEIGHT_SPACES,
               "staff_step/quarter": QUARTER_STEP}


# ── ROADMAP 2.334: an eighth rest the detector boxed as something else ───────
#
# "A box says where to look; the ink says the kind." A mark with an eighth
# rest's shape (a bulb at the top left and a stroke down to the right, the
# windows above) standing alone in the staff is an eighth rest whatever the
# detector called it. NEVER where the ink is an accidental or a clef: a
# sharp, natural or flat carries a full-height stroke on its left (refused
# above as `stem_stroke_not_a_rest`, and outside the eighth's left-bin window),
# a real double sharp is a small x about one space tall (below the eighth's
# height window), and a clef is taller or wider than the window. Measured
# (lane 2.334, whole-movement records 20261122-night): of the clusters an
# accidental box covers by half or more, 0 of 59 Litolff and 0 of 1,045
# Brahms flat/sharp/natural-boxed inks pass the eighth window except 6 Brahms
# whose crops are eighth rests; 42 Litolff and 205 Brahms double-sharp-boxed
# inks and 14 / 3 clefF-boxed inks pass. No real double sharp is known on
# either plate, so its side rests on the SMuFL size convention.
REST_BOXED_AS_OTHER_ENV = "OMR_REST_BOXED_AS_OTHER"
#: The detector classes whose box gives way to an eighth rest's shape.
#: Accidentals lose their reading at ADJUDICATE (`accidental_is_not_an_accidental`,
#: reason `eighth_rest_shaped_ink`); a clef-class detector box is no reader at
#: all (clefs are read page-wide from ink, ROADMAP 2.324), so it stops counting
#: as an account of rest-shaped ink here.
WRONG_KIND_PREFIXES = ("accidental", "clef")
#: Share of the cluster a box must cover to be the box standing on that ink.
WRONG_KIND_BOX_SHARE = 0.5


def rest_boxed_as_other_enabled() -> bool:
    """`OMR_REST_BOXED_AS_OTHER`, default ON (ROADMAP 2.334; Sean 2026-11-23 "Land the rest switch on"); "0"/"false"/"no"/"off" turns it off."""
    import os
    return os.environ.get(REST_BOXED_AS_OTHER_ENV, "").strip().lower() not in ("0", "false", "no", "off")


EIGHTH_REST_TALL_TAIL_ENV = "OMR_EIGHTH_REST_TALL_TAIL"


def eighth_rest_tall_tail_enabled() -> bool:
    """`OMR_EIGHTH_REST_TALL_TAIL` (ROADMAP 2.405), default ON (Sean 2026-12-08 "land on"; unset = ON, 0/false/no/off/empty disables).

    An eighth rest whose ONE tail stroke stands nearly the mark's whole height (a thick scan: a bulb at the top left, a stroke
    down to the right) is still an eighth rest -- every other window holds, no vertical stroke stands on its left. With this
    on, the 0.92 cap on the tallest column no longer refuses it; it is decided `eighth` and written GUESSED (blue), because
    the cap was fitted on our two plates and so may only narrow (CLAUDE.md §4)."""
    import os
    return os.environ.get(EIGHTH_REST_TALL_TAIL_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def eighth_rest_shaped(d: Dict[str, Any]) -> bool:
    """Does this `Q.UNBOXED_REST_SHAPE` row (coverage aside) read as an eighth
    rest on its own shape and place? The same windows and refusals the 2.99
    decision applies, in the same order; any missing measure is False."""
    w, h, step = d.get("width_spaces"), d.get("height_spaces"), d.get("staff_step")
    col, prof, mass_y = d.get("max_column_share"), d.get("column_profile"), d.get("mass_y")
    if None in (w, h, step, col, mass_y) or not prof or len(prof) < 6 or not d.get("n_pieces"):
        return False
    if col < THIN_STROKE_MAX_COLUMN_SHARE:
        return False
    if (prof[0] >= 0.6 and prof[1] >= STROKE_SHARE and max(prof[2:]) < STROKE_SHARE
            and prof[1] >= max(prof[2:])):
        return False
    if d.get("left_of_header") or (d.get("first_cell") and not d.get("header_known")):
        return False
    if d.get("touches_cell_edge") or (d.get("n_pieces") or 0) > REST_MAX_PIECES:
        return False
    return all(v >= 0 for _k, v in _eighth_slacks(w, h, step, mass_y, col, prof))


# ── ROADMAP 2.339: a quarter rest hidden under another box ──────────────────
#
# The same rule for the quarter rest's shape (a zigzag hanging in the middle
# of the staff: the quarter windows above). NEVER a real arpeggio (a wavy line
# standing immediately left of a chord: `head_beside_it`, the 2.99 guard), a
# stem or a stem with its flag (a full-height stroke on the left: the flat's
# `stem_stroke` test; a flag box is never stepped aside), or ledger lines (a
# ledger box steps aside only where its own decision refused it). Boxes that
# step aside for a quarter: an `arpeggiato` box refused `quarter_rest_shaped_ink`,
# a clef-class box, a refused ledger box, and two rest boxes of DIFFERENT
# classes refused against each other (`rest_is_a_duplicate_box`, 2.15: the
# boxes could not tell the value; the ink can).
QUARTER_REST_BOXED_AS_OTHER_ENV = "OMR_QUARTER_REST_BOXED_AS_OTHER"


def quarter_rest_boxed_as_other_enabled() -> bool:
    """`OMR_QUARTER_REST_BOXED_AS_OTHER`, default ON (ROADMAP 2.339; Sean 2026-11-23); "0"/"false"/"no"/"off" turns it off; acts only with `OMR_REST_BOXED_AS_OTHER` on."""
    import os
    return rest_boxed_as_other_enabled() and os.environ.get(QUARTER_REST_BOXED_AS_OTHER_ENV, "").strip().lower() not in (
        "0", "false", "no", "off")


# ── ROADMAP 2.585: a printed rest under a box of the wrong kind ─────────────
#
# Flag `OMR_REST_UNDER_A_WRONG_BOX`, default OFF; STAGED ADJUDICATE only (no LEGACY read). Two of 2.561's connects:
# (a) A REST BOX REFUSED FOR WHAT ITS BOX GOT WRONG LEAVES THE INK UNREAD, AND THE RESTS' OWN READER READS IT. A whole-rest box
#     refused because an upright stroke stands in it (`rest_has_a_stem`: the upright of a quarter rest), or a rest box refused because
#     its stroke seemed to run into a head (`rest_stroke_into_a_head`), says the BOX was wrong, not that the ink is another mark's; the
#     unboxed-rest cluster on that ink, standing alone and rest-shaped, is then read. NEVER where the refusal names the ink as another
#     mark's: a stem's flag (2.567), an accidental, an arc, a dynamic letter, a slashed stem, a page claim, a barline (`RELEASED_REST_REFUSALS`
#     lists the only two that release).
# (b) A FLAG BOX THAT TOUCHES NO STEM, OR AN ARPEGGIO BOX ON AN EIGHTH REST'S SHAPE, GIVES WAY TO THE REST. A flag hangs from a stem's tip
#     (Sean 2026-10-09); a flag box whose own ink touches no stem, no head and no beam (by the stroke map's ink contact, `rest_flag.measure`
#     state `free`) over ink with a rest's shape is not a flag: `adjudicate_flag_is_not_a_flag` refuses it `rest_shaped_ink_on_no_stem`.
#     An arpeggio is a wavy upright line; the eighth rest's shape (a bulb at the top, a stroke down to the right, 2.334's windows, which
#     no flat, sharp or natural on our plates passes) is not one: `adjudicate_arpeggiato_is_not_an_arpeggiato` refuses it
#     `eighth_rest_shaped_ink` (the quarter shape was already 2.339's). NEVER a flag whose ink touches a stem (even a stem with no head
#     read: that is cannot-tell, kept), and the arpeggio's quarter-shape guard (a head immediately right) is left as 2.339 has it: a sharp
#     beside its head passes the quarter windows (Litolff p6 6/1/8/8, measured 2.585).
# Every rest read this way is written GUESSED (blue), like 2.339's: the windows are measured on our two plates.
REST_UNDER_A_WRONG_BOX_ENV = "OMR_REST_UNDER_A_WRONG_BOX"
RELEASED_REST_REFUSALS = ("rest_has_a_stem", "rest_stroke_into_a_head")
FLAG_ON_NO_STEM_REASON = "rest_shaped_ink_on_no_stem"
ARPEGGIO_ON_EIGHTH_REASON = "eighth_rest_shaped_ink"


def rest_under_a_wrong_box_enabled() -> bool:
    """`OMR_REST_UNDER_A_WRONG_BOX` (ROADMAP 2.585), default OFF; `1/true/yes/on` turns it on. Read at ADJUDICATE only."""
    import os
    return os.environ.get(REST_UNDER_A_WRONG_BOX_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def quarter_rest_shaped(d: Dict[str, Any]) -> bool:
    """Does this `Q.UNBOXED_REST_SHAPE` row (coverage aside) read as a quarter rest on its own shape and place? The 2.99 decision's
    refusals in its order, its quarter windows, and its arpeggio guard (no head immediately right at its height)."""
    w, h, step = d.get("width_spaces"), d.get("height_spaces"), d.get("staff_step")
    col, prof, mass_y = d.get("max_column_share"), d.get("column_profile"), d.get("mass_y")
    if None in (w, h, step, col, mass_y) or not prof or len(prof) < 6 or not d.get("n_pieces"):
        return False
    if col < THIN_STROKE_MAX_COLUMN_SHARE:
        return False
    if (prof[0] >= 0.6 and prof[1] >= STROKE_SHARE and max(prof[2:]) < STROKE_SHARE
            and prof[1] >= max(prof[2:])):
        return False
    if d.get("left_of_header") or (d.get("first_cell") and not d.get("header_known")):
        return False
    if d.get("touches_cell_edge") or (d.get("n_pieces") or 0) > REST_MAX_PIECES:
        return False
    if not all(v >= 0 for _k, v in _quarter_slacks(w, h, step, prof)):
        return False
    head = d.get("right_head")
    if head and head.get("dx_spaces") is not None and head["dx_spaces"] <= QUARTER_HEAD_BESIDE_SPACES \
            and abs(head.get("dy_spaces") or 0.0) <= QUARTER_HEAD_BESIDE_DY_SPACES:
        return False
    return True


def rest_shaped(d: Dict[str, Any], quarter: bool = False) -> bool:
    """Eighth-rest shaped, or (with `quarter`) quarter-rest shaped."""
    return eighth_rest_shaped(d) or (quarter and quarter_rest_shaped(d))


def _box_share(cluster_bb, box_bb) -> float:
    ix = min(cluster_bb[2], box_bb[2]) - max(cluster_bb[0], box_bb[0])
    iy = min(cluster_bb[3], box_bb[3]) - max(cluster_bb[1], box_bb[1])
    a = (cluster_bb[2] - cluster_bb[0]) * (cluster_bb[3] - cluster_bb[1])
    return max(0.0, ix) * max(0.0, iy) / a if ix > 0 and iy > 0 and a > 0 else 0.0


_HEADER_PREFIXES = ("gclef", "fclef", "cclef", "clef", "keysig", "timesig")   # = gather.UNBOXED_REST_HEADER_PREFIXES


def header_not_from_this_ink(ev: Evidence, d: Dict[str, Any]) -> Dict[str, Any]:
    """GATHER's `left_of_header` is measured from every clef/key/meter-class BOX in the cell -- including a clef-class box standing on
    this very ink (the motif rest boxed `clefF`: the box makes the rest its own header). Re-measured from the header boxes that are NOT
    on this ink (`WRONG_KIND_BOX_SHARE`); every other measure is GATHER's as filed. Only the header fields change."""
    from ..adjudicate import Scope
    bb = d.get("bbox_page_px")
    if not bb or not d.get("left_of_header"):
        return d
    right, on_ink = 0.0, False
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=ev.subject.at(Kind.CELL)):
        if not isinstance(r.value, (list, tuple)) or not r.value:
            continue
        b = (r.detail or {}).get("bbox_page_px")
        if not b or not str(r.value[0]).lower().startswith(_HEADER_PREFIXES):
            continue
        if str(r.value[0]).lower().startswith("clef") and _box_share(bb, b) >= WRONG_KIND_BOX_SHARE:
            on_ink = True
            continue
        right = max(right, float(b[2]))
    if not on_ink:
        return d
    return {**d, "left_of_header": bool(right and bb[0] < right), "header_known": bool(right) or not d.get("first_cell")}


# ── ROADMAP 2.389 (c): a double sharp with no head beside it ─────────────────
#
# Flag `OMR_DOUBLE_SHARP_NEEDS_A_HEAD`, default ON since 2026-12-06 (Sean: "Land with both on"); 0/false/no/off disables. RULE (as a musician says it): a double sharp is a small x standing just left of a notehead, at that
# head's height. NEVER a mark alone in its bar with no head to its right, and never part of a rest's stroke. CAUSE (Brahms p23 glyph/23/1/2/4/19, Sean's
# 24-tile sheet tile 2 "part of an eighth note rest"): the detector's `accidentalDoubleSharp` box (score 0.30) and a `noteheadBlackInSpace` box (0.38)
# both stand on one eighth rest's ink; the unboxed-rest reader then abstains `claimed_by_another_class`. Nobody asked the double sharp's one
# question -- is there a head for it? -- its nearest head (a flat between) lies 2.0 spaces to its right. The cut `DOUBLE_SHARP_HEAD_GAP_SP` is ours,
# NOT CONFIRMED on a real double sharp page; a printed one stands well inside it (a flat's gap to its head on the same page: 0.25 spaces).
DOUBLE_SHARP_ENV = "OMR_DOUBLE_SHARP_NEEDS_A_HEAD"
DOUBLE_SHARP_HEAD_GAP_SP = 1.2
DOUBLE_SHARP_HEAD_DY_SP = 1.0
DOUBLE_SHARP_REASON = "double_sharp_has_no_head_beside"


def double_sharp_needs_a_head_enabled() -> bool:
    import os
    return os.environ.get(DOUBLE_SHARP_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def accidental_has_no_head_beside(box, head_boxes, sp: float) -> bool:
    """True where no box of `head_boxes` (`(x0, y0, x1, y1)`, page px) has its left edge between the accidental `box`'s right edge (less 0.3 sp) and
    `DOUBLE_SHARP_HEAD_GAP_SP` spaces beyond it, with its vertical centre within `DOUBLE_SHARP_HEAD_DY_SP` of the box's. A head box lying mostly
    inside the accidental's own box is the same ink, not a head beside it. Pure."""
    x0, y0, x1, y1 = (float(v) for v in box)
    cy = (y0 + y1) / 2.0
    area = max(1e-9, (x1 - x0) * (y1 - y0))
    for h in head_boxes:
        hx0, hy0, hx1, hy1 = (float(v) for v in h)
        ix, iy = min(x1, hx1) - max(x0, hx0), min(y1, hy1) - max(y0, hy0)
        if ix > 0 and iy > 0 and ix * iy / area >= 0.3:
            continue
        if x1 - 0.3 * sp <= hx0 <= x1 + DOUBLE_SHARP_HEAD_GAP_SP * sp and abs((hy0 + hy1) / 2.0 - cy) <= DOUBLE_SHARP_HEAD_DY_SP * sp:
            return False
    return True


def eighth_rest_under_box(ev: Evidence, box_bb, shaped=eighth_rest_shaped) -> Any:
    """The rest-shaped `Q.UNBOXED_REST_SHAPE` row in this glyph's own cell
    that this box stands on (covers by `WRONG_KIND_BOX_SHARE`), or None.
    `shaped` is the shape test (2.334 eighth; 2.339 `quarter_rest_shaped`)."""
    from ..adjudicate import Scope
    cell = ev.subject.at(Kind.CELL)
    for r in ev.rows(Q.UNBOXED_REST_SHAPE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        d = r.detail or {}
        bb = d.get("bbox_page_px")
        if bb and _box_share(bb, box_bb) >= WRONG_KIND_BOX_SHARE and shaped(header_not_from_this_ink(ev, d)):
            return r
    return None


def refused_as_a_rest_piece(v: Any) -> bool:
    """ROADMAP 2.383 r3: a `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` verdict that is DECIDED True by the ink gate with the owner `rest` (`ink_owner.rest_ink_claims`): the box was a piece of a rest's
    stroke. Pure."""
    from ..record import Outcome
    return bool(v is not None and v.outcome is Outcome.DECIDED and v.value is True and ((v.detail or {}).get("ink_owner") or {}).get("owner") == "rest")


def _head_is_a_rest_piece(ev: Evidence, subject) -> bool:
    """Flag `OMR_INK_GATE_MORE_DECIDERS` (OFF: False, nothing read): is this notehead box refused as a piece of a rest's stroke?"""
    from .. import ink_owner as _IO
    return _IO.more_asked() and refused_as_a_rest_piece(ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=subject))


def _gate_refused(v: Any) -> bool:
    """ROADMAP 2.383 r6 (flag `OMR_INK_GATE_MORE_DECIDERS`; OFF: False): a refusal the ink gate made because another mark's ink holds the box (`claimed_by:*`). Pure."""
    from .. import ink_owner as _IO
    return _IO.more_asked() and str(getattr(v, "reason", "") or "").startswith("claimed_by:")


def _head_box_is_the_rest(ev: Evidence, subject) -> bool:
    """ROADMAP 2.383 r6: this refused notehead box is itself read as an eighth rest (`Q.NOTEHEAD_IS_AN_EIGHTH_REST` decided True): the ink has its rest, boxed."""
    from ..record import Outcome
    v = ev.verdict(Q.NOTEHEAD_IS_AN_EIGHTH_REST, subject=subject)
    return bool(v is not None and v.outcome is Outcome.DECIDED and v.value is True)


def _cover_left(ev: Evidence, d: Dict[str, Any], quarter: bool = False, wrong_box_gave: Any = None):
    """ROADMAP 2.334: the cluster's cover once every wrong-kind box on it has
    given way -- an accidental box refused as `eighth_rest_shaped_ink`, a
    clef-class detector box (no clef reader), a ledger box refused as not a
    ledger. `(cover, gave_way)`; None where the boxes cannot be measured.
    ROADMAP 2.339 (`quarter`): also an arpeggiato box refused as
    `quarter_rest_shaped_ink`, and rest boxes of different classes refused
    against each other (`rest_is_a_duplicate_box` with `duplicate_disagrees_with`)."""
    from ..adjudicate import Scope
    from ..record import Outcome
    bb = d.get("bbox_page_px")
    names = set(d.get("covered_by") or ())
    if not bb or not names:
        return None
    cell = ev.subject.at(Kind.CELL)
    wrong_box = rest_under_a_wrong_box_enabled()           # ROADMAP 2.585 (OFF: nothing below changes)
    stand, gave = [], []
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if r.subject == ev.subject or not isinstance(r.value, (list, tuple)) or not r.value:
            continue
        cls = str(r.value[0])
        b = (r.detail or {}).get("bbox_page_px")
        if cls not in names or not b or _box_share(bb, b) <= 0.0:
            continue
        low = cls.lower()
        if low.startswith("rest"):
            # a rest box on this ink already reads the rest (or was refused by its own family): never a second rest here --
            # except (2.339) twins of two classes refused against each other: the boxes could not tell the value, the ink can
            v = ev.verdict(Q.REST_IS_NOT_A_REST, subject=r.subject) if (quarter or wrong_box) else None
            if (quarter and v is not None and v.outcome is Outcome.DECIDED and v.value is True
                    and v.reason == "rest_is_a_duplicate_box" and (v.detail or {}).get("duplicate_disagrees_with")):
                gave.append(r.subject.to_key())
                continue
            # ROADMAP 2.585 (a): a rest box refused for what its BOX got wrong leaves its ink to the rest's own reader
            if (wrong_box and v is not None and v.outcome is Outcome.DECIDED and v.value is True
                    and v.reason in RELEASED_REST_REFUSALS):
                gave.append(r.subject.to_key())
                if wrong_box_gave is not None:
                    wrong_box_gave.append(r.subject.to_key())
                continue
            return None
        if (quarter or wrong_box) and low.startswith("arpeggi"):
            v = ev.verdict(Q.ARPEGGIATO_IS_NOT_AN_ARPEGGIATO, subject=r.subject)
            if (v is not None and v.outcome is Outcome.DECIDED and v.value is True
                    and ((quarter and (v.reason == "quarter_rest_shaped_ink" or _gate_refused(v)))           # ROADMAP 2.383 r6: an arpeggiato box the ink gate refused as another mark's ink has given way too
                         or (wrong_box and v.reason == ARPEGGIO_ON_EIGHTH_REASON))):                       # ROADMAP 2.585 (b)
                gave.append(r.subject.to_key())
                if wrong_box_gave is not None and v.reason == ARPEGGIO_ON_EIGHTH_REASON:
                    wrong_box_gave.append(r.subject.to_key())
                continue
        if wrong_box and low.startswith("flag"):
            v = ev.verdict(Q.FLAG_IS_NOT_A_FLAG, subject=r.subject)
            if v is not None and v.outcome is Outcome.DECIDED and v.value is True and v.reason == FLAG_ON_NO_STEM_REASON:
                gave.append(r.subject.to_key())          # ROADMAP 2.585 (b): a flag box on no stem, over a rest's shape, gave way
                if wrong_box_gave is not None:
                    wrong_box_gave.append(r.subject.to_key())
                continue
        if low.startswith("clef"):
            gave.append(r.subject.to_key())
            continue
        q = (Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL if low.startswith("accidental")
             else Q.LEDGER_IS_NOT_A_LEDGER if low.startswith("ledger") else None)
        if q is not None:
            v = ev.verdict(q, subject=r.subject)
            if (v is not None and v.outcome is Outcome.DECIDED and v.value is True
                    and (q != Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL or v.reason in ("eighth_rest_shaped_ink", DOUBLE_SHARP_REASON))):
                gave.append(r.subject.to_key())
                continue
        if low.startswith("notehead") and _head_is_a_rest_piece(ev, r.subject):
            if _head_box_is_the_rest(ev, r.subject):
                return None                       # ROADMAP 2.383 r6: a box of this ink is itself read as the eighth rest -- one mark, one rest: the unboxed cluster writes no second
            gave.append(r.subject.to_key())          # ROADMAP 2.383 r3: a notehead box the ink gate refused as a piece of this very rest
            continue
        stand.append(b)
    if not gave:
        return None
    import numpy as np
    x0, y0, x1, y1 = bb
    W, H = max(1, int(round(x1 - x0))), max(1, int(round(y1 - y0)))
    mask = np.zeros((H, W), dtype=bool)
    for b in stand:
        ix0, iy0 = int(max(0, b[0] - x0)), int(max(0, b[1] - y0))
        ix1, iy1 = int(min(W, b[2] - x0)), int(min(H, b[3] - y0))
        if ix1 > ix0 and iy1 > iy0:
            mask[iy0:iy1, ix0:ix1] = True
    return float(mask.sum()) / float(W * H), gave


def _eighth_slacks(w, h, step, mass_y, col, prof):
    return (("width_spaces", M.slack(w, *EIGHTH_WIDTH_SPACES)),
            ("height_spaces", M.slack(h, *EIGHTH_HEIGHT_SPACES)),
            ("staff_step", M.slack(step, *EIGHTH_STEP)),
            ("mass_y", M.slack(mass_y, hi=EIGHTH_MAX_MASS_Y)),
            ("max_column_share", M.slack(col, hi=EIGHTH_MAX_COLUMN_SHARE)),
            ("left_bins", M.slack(max(prof[:2]), hi=EIGHTH_LEFT_BINS_MAX)))


def _quarter_slacks(w, h, step, prof):
    return (("width_spaces", M.slack(w, *QUARTER_WIDTH_SPACES)),
            ("height_spaces", M.slack(h, *QUARTER_HEIGHT_SPACES)),
            ("staff_step", M.slack(step, *QUARTER_STEP)),
            ("middle_peak", M.slack(max(prof[2], prof[3]),
                                    lo=QUARTER_PEAK_SHARE)),
            ("fourth_bin", M.slack(prof[4], hi=QUARTER_FOURTH_BIN_MAX)),
            ("right_bin", M.slack(prof[5], hi=QUARTER_RIGHT_BIN_MAX)))


def _margin(ruling: Ruling, axis, margin, unit, band, would=(), **extra):
    return M.attach(ruling, margin=margin, axis=axis, unit=unit, band=band,
                    would_choose=would, **extra)


def _shape_refusal(ruling: Ruling, w, h, step, mass_y, col, prof,
                   blocked_by=None) -> Ruling:
    """`shape_cannot_tell`: the margin is the NEARER candidate's tightest
    slack (negative: short of its window by that much) and `would_choose`
    names it. `blocked_by` is set where the shape may even fit but a place
    rule (a cell edge, too many pieces) stood the rule down."""
    eight = M.tightest(_eighth_slacks(w, h, step, mass_y, col, prof))
    quart = M.tightest(_quarter_slacks(w, h, step, prof))
    (axis, m), name = ((eight, "eighth")
                       if (eight[1] or -1e9) >= (quart[1] or -1e9)
                       else (quart, "quarter"))
    extra = {"blocked_by": blocked_by} if blocked_by else {}
    return _margin(ruling, axis, m, _MIXED, _SHAPE_BAND,
                   (name,) if m is not None else (), **extra)


@decision(
    quantity=Q.UNBOXED_INK_IS_A_REST,
    composed_from=(Q.UNBOXED_REST_SHAPE,),
    scope=Kind.GLYPH,
    # ROADMAP 2.334 (OMR_REST_BOXED_AS_OTHER, read only while it is ON): the
    # boxes on the ink and the refusals that say a box was the wrong kind.
    wants=(Q.UNBOXED_REST_SHAPE, Q.GLYPH_BOX, Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL,
           Q.LEDGER_IS_NOT_A_LEDGER, Q.REST_IS_NOT_A_REST, Q.ARPEGGIATO_IS_NOT_AN_ARPEGGIATO,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.NOTEHEAD_IS_AN_EIGHTH_REST,      # ROADMAP 2.383 r3 / r6 (OMR_INK_GATE_MORE_DECIDERS): a notehead box refused as a piece of this rest gives way
           Q.FLAG_IS_NOT_A_FLAG),                                            # ROADMAP 2.585 (OMR_REST_UNDER_A_WRONG_BOX): a flag box refused as on no stem gives way
    subjects_from=Q.UNBOXED_REST_SHAPE,
    reasons=("rest8th_shape", "restQuarter_shape", "already_read_as_a_glyph",
             "stem_stroke_not_a_rest", "thin_stroke_not_a_rest",
             "claimed_by_another_class",
             "in_the_header", "head_beside_it", "shape_cannot_tell",
             "no_ink_reading", "no_shape_reading"),
    mode=Mode.ADDITIVE,
)
def adjudicate_unboxed_ink_is_a_rest(ev: Evidence) -> Ruling:
    """Is this rest-sized cluster of unboxed ink an eighth or a quarter rest?

    See the module docstring: the mark's own shape and place, never the bar.
    """
    rows = ev.rows(Q.UNBOXED_REST_SHAPE)
    if not rows:
        return Ruling.abstain("no_shape_reading")
    row = rows[-1]
    d: Dict[str, Any] = row.detail or {}
    w, h = d.get("width_spaces"), d.get("height_spaces")
    step = d.get("staff_step")
    if w is None or h is None or step is None:
        return Ruling.abstain("no_shape_reading")
    detail = {k: d.get(k) for k in (
        "width_spaces", "height_spaces", "staff_step", "n_pieces", "fill",
        "max_column_share", "mass_y", "column_profile", "coverage",
        "covered_by", "right_head")}
    used = (row.id,)

    cover = d.get("coverage") or 0.0
    if cover >= TOUCHED_SHARE and rest_boxed_as_other_enabled():
        d2 = header_not_from_this_ink(ev, d)
        eighth = eighth_rest_shaped(d2)
        # ROADMAP 2.339: the quarter shape too, behind its own switch. Written GUESSED (blue): on our plates one real
        # sharp's ink passes the quarter windows (Brahms p19, boxed as a flag), so the shape alone does not settle it.
        quarter = (not eighth) and quarter_rest_boxed_as_other_enabled() and quarter_rest_shaped(d2)
        wrong_box_gave: list = []
        left = _cover_left(ev, d2, quarter=quarter, wrong_box_gave=wrong_box_gave) if (eighth or quarter) else None
        if left is not None:
            detail = {**detail, "boxed_as_other": {"gave_way": left[1],
                                                   "coverage_was": cover,
                                                   "coverage_left": round(left[0], 3),
                                                   "header_was_this_ink": d2 is not d,
                                                   "guessed": bool(quarter) or bool(wrong_box_gave)}}
            if wrong_box_gave:                       # ROADMAP 2.585: which boxes gave way under OMR_REST_UNDER_A_WRONG_BOX
                detail["boxed_as_other"]["wrong_box_2585"] = list(wrong_box_gave)
            cover, d = left[0], d2
    if cover >= COVERED_SHARE:
        return _margin(
            Ruling(value=False, reason="already_read_as_a_glyph",
                   used=used, detail=detail),
            "coverage", cover - COVERED_SHARE, "share of the cluster covered",
            {"coverage": (TOUCHED_SHARE, COVERED_SHARE)}, (False,))
    if cover >= TOUCHED_SHARE:
        nearer_read = (COVERED_SHARE - cover) <= (cover - TOUCHED_SHARE)
        return _margin(
            Ruling.abstain("claimed_by_another_class", **detail),
            "coverage", -min(cover - TOUCHED_SHARE, COVERED_SHARE - cover),
            "share of the cluster covered",
            {"coverage": (TOUCHED_SHARE, COVERED_SHARE)},
            (False,) if nearer_read else ())

    col, prof, mass_y = (d.get("max_column_share"), d.get("column_profile"),
                         d.get("mass_y"))
    if (col is None or not prof or len(prof) < 6 or mass_y is None
            or not d.get("n_pieces")):
        return Ruling.abstain("no_ink_reading", **detail)

    if col < THIN_STROKE_MAX_COLUMN_SHARE:
        return _margin(
            Ruling(value=False, reason="thin_stroke_not_a_rest",
                   used=used, detail=detail),
            "max_column_share", THIN_STROKE_MAX_COLUMN_SHARE - col,
            "share of the cluster height (tallest ink column)", None, (False,))

    # A flat / natural: a full-height stroke on the LEFT and little else. (A
    # quarter rest peaks in the middle; an eighth rest has no full slice.)
    if (prof[0] >= 0.6 and prof[1] >= STROKE_SHARE
            and max(prof[2:]) < STROKE_SHARE
            and prof[1] >= max(prof[2:])):
        return _margin(
            Ruling(value=False, reason="stem_stroke_not_a_rest",
                   used=used, detail=detail),
            *M.tightest((("left_bin_0", M.slack(prof[0], lo=0.6)),
                         ("left_bin_1", M.slack(prof[1], lo=STROKE_SHARE)),
                         ("right_bins", M.slack(max(prof[2:]), hi=STROKE_SHARE)),
                         ("left_over_right", prof[1] - max(prof[2:])))),
            "share of the cluster height (column profile)", None, (False,))

    # The header (clef, key signature, meter) is ink nobody boxed: abstain
    # inside it, and where the first cell has no header box to measure from.
    if d.get("left_of_header") or (d.get("first_cell")
                                   and not d.get("header_known")):
        return Ruling.abstain("in_the_header", **detail)
    if d.get("touches_cell_edge") or (d.get("n_pieces") or 0) > REST_MAX_PIECES:
        return _shape_refusal(
            Ruling.abstain("shape_cannot_tell", **detail), w, h, step,
            mass_y, col, prof,
            blocked_by=("touches_cell_edge" if d.get("touches_cell_edge")
                        else "too_many_pieces"))

    eighth = (EIGHTH_WIDTH_SPACES[0] <= w <= EIGHTH_WIDTH_SPACES[1]
              and EIGHTH_HEIGHT_SPACES[0] <= h <= EIGHTH_HEIGHT_SPACES[1]
              and EIGHTH_STEP[0] <= step <= EIGHTH_STEP[1]
              and mass_y <= EIGHTH_MAX_MASS_Y
              and col <= EIGHTH_MAX_COLUMN_SHARE
              and max(prof[:2]) <= EIGHTH_LEFT_BINS_MAX)
    quarter = (QUARTER_WIDTH_SPACES[0] <= w <= QUARTER_WIDTH_SPACES[1]
               and QUARTER_HEIGHT_SPACES[0] <= h <= QUARTER_HEIGHT_SPACES[1]
               and QUARTER_STEP[0] <= step <= QUARTER_STEP[1]
               and max(prof[2], prof[3]) >= QUARTER_PEAK_SHARE
               and prof[4] <= QUARTER_FOURTH_BIN_MAX
               and prof[5] <= QUARTER_RIGHT_BIN_MAX)
    if eighth:
        return _margin(
            Ruling(value="eighth", reason="rest8th_shape", used=used,
                   detail=detail),
            *M.tightest(_eighth_slacks(w, h, step, mass_y, col, prof)),
            _MIXED, _SHAPE_BAND, ("eighth",))
    # ROADMAP 2.405: the tall tail. Every other eighth window holds; only the cap on the tallest column (0.92) refuses. The cap
    # is no boundary of the mark: 6.6% of the detector's own standing rest8th boxes in these windows stand above it.
    if (eighth_rest_tall_tail_enabled() and col > EIGHTH_MAX_COLUMN_SHARE
            and EIGHTH_WIDTH_SPACES[0] <= w <= EIGHTH_WIDTH_SPACES[1]
            and EIGHTH_HEIGHT_SPACES[0] <= h <= EIGHTH_HEIGHT_SPACES[1]
            and EIGHTH_STEP[0] <= step <= EIGHTH_STEP[1]
            and mass_y <= EIGHTH_MAX_MASS_Y
            and max(prof[:2]) <= EIGHTH_LEFT_BINS_MAX):
        rest = [s for s in _eighth_slacks(w, h, step, mass_y, col, prof) if s[0] != "max_column_share"]
        return _margin(
            Ruling(value="eighth", reason="rest8th_shape", used=used,
                   detail={**detail, "tall_tail": {"guessed": True, "max_column_share": col,
                                                   "cap": EIGHTH_MAX_COLUMN_SHARE}}),
            *M.tightest(rest), _MIXED, _SHAPE_BAND, ("eighth",))
    head = d.get("right_head")
    if quarter and head and head.get("dx_spaces") is not None \
            and head["dx_spaces"] <= QUARTER_HEAD_BESIDE_SPACES \
            and abs(head.get("dy_spaces") or 0.0) <= QUARTER_HEAD_BESIDE_DY_SPACES:
        return _margin(
            Ruling.abstain("head_beside_it", **detail), "head_beside_it",
            -min(QUARTER_HEAD_BESIDE_SPACES - head["dx_spaces"],
                 QUARTER_HEAD_BESIDE_DY_SPACES
                 - abs(head.get("dy_spaces") or 0.0)),
            "staff spaces to the head on the right",
            {"dx_spaces": (0.0, QUARTER_HEAD_BESIDE_SPACES),
             "dy_spaces": (-QUARTER_HEAD_BESIDE_DY_SPACES,
                           QUARTER_HEAD_BESIDE_DY_SPACES)}, ("quarter",))
    if quarter:
        return _margin(
            Ruling(value="quarter", reason="restQuarter_shape", used=used,
                   detail=detail),
            *M.tightest(_quarter_slacks(w, h, step, prof)),
            _MIXED, _SHAPE_BAND, ("quarter",))
    return _shape_refusal(Ruling.abstain("shape_cannot_tell", **detail),
                          w, h, step, mass_y, col, prof)
