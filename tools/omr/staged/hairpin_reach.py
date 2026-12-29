"""ROADMAP 2.254 -- HAIRPIN REACH. PATH: STAGED (GATHER reads, ADJUDICATE refuses a one-note wedge's kind). Flag `OMR_HAIRPIN_REACH`,
default ON (deny-list; 2.261). Registered in `reach.NOT_A_STAGE` (a flag module, like `hairpin_bind`).

CAUSE (benchmarks/hairpin-reach-2026-11): the CV wedge reader (`hairpin_detection.detect_hairpins`) tests a hairpin as a connected
component of its own -- straight outlines, isolated on the page. On an orchestral page a BARLINE runs through the gap between the
staves of a bracket group, and stems, ledger-lined heads and slurs of the neighbouring staves reach into the band; a hairpin crossing
or touching any of them is one component with it, and is refused 'outline' or 'isolated'. Measured on Brahms p19 (crops): the long
hairpins of bars 352-358 all fail that way; the reader filed 1 of ~20 there.

ON, the reader (`detect_hairpins(..., reach=True)`):
  1. removes every vertical stroke 1.2+ spaces long (barline, stem) and closes the 0.5 sp gap it leaves (`reach_inks`);
  2. keeps only ink along a straight near-horizontal run 1.5+ spaces long (`straight_runs`: a slur's steep ends and every head fall
     away from a hairpin's arms);
  3. accepts an outline that is straight after trimming its worst 15% of columns (`robust_outline_rms`: a long scanned hairpin, a
     dot glued at one end);
  4. and, because a beam stripped of its stems is now as isolated as a hairpin and the rejoin can glue a word's letters, requires
     the arms to CONVERGE (`converges`) and the opening to grow steadily (`extent_trend`).

And in ADJUDICATE (`ownership._wedge_page_binding`): a wedge whose two tips bind to the SAME note and no wider than an accent glyph
(`ACCENT_MAX_W_SP`) is a one-note wedge, which may be an accent or a hairpin (Sean 2026-11-02, page-facts: "Hairpins can be one note in length also but only hairpins can be longer than a
note") -- it abstains `one_note_wedge`, counted, never written as either (CLAUDE s4).

CONVENTION ASSUMED: a hairpin's arms are straight lines that meet at the apex (page-facts: arcs bow, hairpins are straight).
WHAT WOULD FALSIFY IT: a real hairpin refused by the convergence or trend test, or a beam/word filed as a hairpin, on Sean's tiles.
NOT CONFIRMED: every cut-off above was set on Brahms p19/p25; they only narrow what the reader keeps.
"""
from __future__ import annotations

import os

ENV = "OMR_HAIRPIN_REACH"


def enabled() -> bool:
    """`OMR_HAIRPIN_REACH`, default ON (ROADMAP 2.254, Sean 2026-11-02 "Land on as is"); 0/false/no/off disables."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


STAFF_ABOVE_ENV = "OMR_HAIRPIN_STAFF_ABOVE"


def staff_above_enabled() -> bool:
    """`OMR_HAIRPIN_STAFF_ABOVE` (ROADMAP 2.378 stage 6n), default ON since 2026-12-07 (Sean: "On"; 0/false/no/off/empty disables): a hairpin met by two staves' cell crops is filed ONCE, on the staff above it
    (page-facts: a hairpin sits under its staff and is owned by the staff above); the strokes the staff BELOW's crop cut from it ride on that one row (`also`)."""
    return enabled() and os.environ.get(STAFF_ABOVE_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


NOT_A_BEAM_ENV = "OMR_HAIRPIN_NOT_A_BEAM"
#: the abstention's `why` for a reach find with a stem at both ends (ROADMAP 2.261 fix 1).
REASON_BEAM_BETWEEN_STEMS = "beam_between_two_stems"


def not_a_beam_enabled() -> bool:
    """`OMR_HAIRPIN_NOT_A_BEAM`, default ON, deny-list (ROADMAP 2.261 fix 1): a reach find standing on a stem at each end is a beam, not a hairpin.
    CAUSE: the reach strips every vertical stroke of 1.2+ spaces before it looks, which leaves a beam between two stems as an isolated
    straight bar; `converges` / `extent_trend` cannot tell 29 columns of a beam from a short hairpin (Litolff p3 sys0 staff5 bar2: the
    beam of two eighths was filed a crescendo, claimed, and the beam stroke refused `owned_by_another_mark` -> a quarter).
    CONVENTION ASSUMED: a hairpin has no stem at both of its ends. WHAT WOULD FALSIFY IT: a real hairpin the flag drops on Sean's
    tiles (Brahms p8/p19 gained hairpins). NOT CONFIRMED."""
    return os.environ.get(NOT_A_BEAM_ENV, "").strip().lower() not in ("0", "false", "no", "off")


TWO_ARMS_ENV = "OMR_HAIRPIN_TWO_ARMS"
#: the abstention's `why` for a candidate whose open end is one stroke (ROADMAP 2.366 (a))
REASON_ONE_STROKE = "one_stroke_not_two_arms"


def two_arms_enabled() -> bool:
    """`OMR_HAIRPIN_TWO_ARMS` (ROADMAP 2.366 (a)), default ON (landed 2026-11-29; an explicit 0/false/no/off/empty disables): a hairpin is two thin arms apart at its open end; a candidate
    whose open end is one stroke (a beam the band cut glued to a sliver of staff line: Litolff p13, Sean's tiles 19/24 "a beam") is not
    filed, so its trace claims no ink. Cause, rule and both sides measured: `hairpin_detection.TWO_ARMS_MIN_SHARE`."""
    return os.environ.get(TWO_ARMS_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


#: ADJUDICATE abstains a one-note wedge only when it is no longer than this: an accent is a printed glyph of one size (Brahms p5: the
#: accents the reach reads are 1.6-2.1 sp), while a hairpin held under one long note is as long as the note's room (Brahms p8: 17
#: one-note wedges, 3.9-6.7 sp; Sean 2026-11-02 read the ~5.5 sp one-note wedges of Brahms p19 bars 358-361 as hairpins).
#: CONVENTION ASSUMED: an accent is never wider than 3 spaces. WHAT WOULD FALSIFY IT: a one-note wedge 3+ sp that Sean reads as an
#: accent. NOT CONFIRMED beyond the p19 crop.
ACCENT_MAX_W_SP = 3.0

#: A component this many spaces wide is past any letter (2.245's `HAIRPIN_MIN_W_SP`, the same cut the wedge reader refuses letters by).
WEDGE_IN_WORD_MIN_W_SP = 1.6


def word_area_without_wedges(binary, box, spacing):
    """A READ word's claim area, less any hairpin-shaped ink component inside its box (ROADMAP 2.254; plan 2026-10-28 s5: a clearly read
    word takes ITS OWN ink; 2.253: on Brahms p8 the OCR box of 'dim.'/'espr.' held a real hairpin, read as a letter 'a').

    A component inside the box is a wedge when it is at least `WEDGE_IN_WORD_MIN_W_SP` wide and passes the reach reader's own shape
    tests (opens, straight outline, converges, opens steadily). Returns `(areas, dropped_boxes)`: one area round the ink left of the
    wedge(s) and one round the ink right of them (ink overlapping the wedges' x span is not the word's), or `[box]` unchanged when no
    wedge is inside it or no ink would be left. Page px corners in and out."""
    import cv2
    import numpy as np
    from .. import hairpin_detection as H
    x0, y0, x1, y1 = (int(round(float(v))) for v in box)
    x0, y0 = max(0, x0), max(0, y0)
    crop = binary[y0:y1, x0:x1]
    if crop.size == 0 or not spacing:
        return [float(v) for v in box], []
    ink = (crop == 0).astype(np.uint8) * 255
    n, lab, stats, _c = cv2.connectedComponentsWithStats(ink, 8)
    keep, dropped = [], []
    for k in range(1, n):
        x, y, w, h, _a = stats[k]
        if w >= WEDGE_IN_WORD_MIN_W_SP * spacing:
            mask = ((lab[y:y + h, x:x + w] == k).astype(np.uint8)) * 255
            m = H.measure_component(mask, float(spacing))
            if m is not None and m["open_spaces"] >= H.MIN_OPEN_SPACES and H.converges(m) \
                    and H.extent_trend(mask) >= H.REACH_MIN_EXTENT_TREND \
                    and (m["outline_rms_spaces"] <= H.MAX_OUTLINE_RMS_SPACES
                         or (H.robust_outline_rms(mask, float(spacing)) or 9.0) <= H.MAX_OUTLINE_RMS_SPACES):
                dropped.append([float(x0 + x), float(y0 + y), float(x0 + x + w), float(y0 + y + h)])
                continue
        keep.append((x, y, x + w, y + h))
    if not dropped or not keep:
        return [[float(v) for v in box]], []
    # The word's ink left and right of the wedge(s): a rectangle round all of it would hold the wedge again ('p espr', 'a dim' on p8).
    wx0 = min(d[0] for d in dropped) - x0
    wx1 = max(d[2] for d in dropped) - x0
    sides = [[k for k in keep if k[2] <= wx0], [k for k in keep if k[0] >= wx1]]
    areas = [[float(x0 + min(k[0] for k in g)), float(y0 + min(k[1] for k in g)),
              float(x0 + max(k[2] for k in g)), float(y0 + max(k[3] for k in g))] for g in sides if g]
    if not areas:
        return [[float(v) for v in box]], []
    return areas, dropped


# ── round 2: the hairpin read CLAIMS its own strokes, and the word reader does not read them ────────────────────────────────────────────────
# CAUSE (round 2, measured on Brahms p8 from the round-1 slices): of the 13,790 px the round-1 claim readout put in `word_dynamic ->
# stem_beam_flag`, 13,677 px stand under BOTH a detector `beam` box (scores 0.27-0.93, two to five boxes on each arm) and a cv_lines
# `beam_stroke` read: the detector and the line reader take a hairpin's thin straight arm for a beam. The CV hairpin read filed a
# `Q.WEDGE_BOX` row and claimed no ink, so once round 1 shrank the word's claim the stroke owner found no claimant before the consumers and
# the beam took the arm; and the OCR box that had read the wedge as a letter ('a dim') still counted as a word read of it.

#: the register's owner name for a hairpin read's ink claim (`unit: ink`, one row per (hairpin, staff whose cells it crosses))
OWNER = "hairpin"
#: `stroke_owner` family of the claim (tier 0, beside `arc_trace`: a page-wide mark claims its ink before the heads, plan 2026-10-28 s9)
FAMILY = "hairpin_trace"
#: a pixel lies ON an arm when it is within this many spaces of the arm's centre line (an arm is ~0.1-0.15 sp thick; a scan wanders ~1 px).
#: CONVENTION ASSUMED: a hairpin's arms are straight lines from the apex (mid-height of the narrow end) to the open end's corners of the
#: read box. WHAT WOULD FALSIFY IT: a head, stem or beam Sean values losing its stroke to the claim. NOT CONFIRMED: set on Brahms p8.
ARM_BAND_SPACES = 0.2
ARM_BAND_MIN_PX = 2.0
#: a stroke is the hairpin's when at least this share of its ink lies on the arms (the register's one cut, `arc_claim.ON_TRACE_SHARE_MIN`):
#: a stem or barline crossing an arm has a few pixels there and keeps its ink
ON_ARMS_SHARE_MIN = 0.5


def arms(kind: str, bbox, detail=None) -> list:
    """The two arms of a hairpin as page-px segments `[[xa, ya, xb, yb], [...]]`, from its read box and kind: a crescendo's apex is the
    middle of the LEFT edge and it opens to the right corners; a diminuendo the mirror. The reader fits the box to the arms' ink.

    ROADMAP 2.698: a read by its two strokes (`detail["arms_page"]`, the two arm lines its reader fitted to their ink) gives its arms from
    those lines, from its point to its mouth (CLAUDE.md [4.9]: the ink, not the box's corners). A row without them is read as before."""
    x0, y0, x1, y1 = (float(v) for v in bbox)
    lines = (detail or {}).get("arms_page") if isinstance(detail, dict) else None
    if lines and len(lines) == 2:
        return [[x0, a * x0 + b, x1, a * x1 + b] for a, b in ((float(l[0]), float(l[1])) for l in lines)]
    ym = (y0 + y1) / 2.0
    if str(kind) == "crescendo":
        return [[x0, ym, x1, y0], [x0, ym, x1, y1]]
    return [[x1, ym, x0, y0], [x1, ym, x0, y1]]


def dist_to_segments(px, py, segs):
    """Distance (page px) of each point to the nearest of `segs`."""
    import numpy as np
    best = np.full(np.shape(px), np.inf)
    for xa, ya, xb, yb in segs:
        dx, dy = xb - xa, yb - ya
        L2 = dx * dx + dy * dy
        t = np.clip(((px - xa) * dx + (py - ya) * dy) / L2, 0.0, 1.0) if L2 > 0 else np.zeros(np.shape(px))
        best = np.minimum(best, np.hypot(px - (xa + t * dx), py - (ya + t * dy)))
    return best


def band_px(spacing: float) -> float:
    return max(ARM_BAND_MIN_PX, ARM_BAND_SPACES * float(spacing or 0.0))


def on_arms_share(mask, x0: int, y0: int, scale: float, cell_box, up: float, segs, bbox, band: float) -> float:
    """The share of one stroke's ink (`stroke_map` mask, REDUCED px, origin `x0, y0` in the cell's reduced frame) that lies on the arms --
    inside the hairpin's box (+ `band`) and within `band` page px of an arm (the frame conversion is `arc_claim.on_trace_share`'s)."""
    import numpy as np
    ys, xs = np.nonzero(mask)
    if ys.size == 0 or scale <= 0 or up <= 0:
        return 0.0
    px = float(cell_box[0]) + ((x0 + xs + 0.5) / scale) / up
    py = float(cell_box[1]) + ((y0 + ys + 0.5) / scale) / up
    bx0, by0, bx1, by1 = (float(v) for v in bbox)
    inside = (px >= bx0 - band) & (px <= bx1 + band) & (py >= by0 - band) & (py <= by1 + band)
    if not inside.any():
        return 0.0
    on = np.zeros(px.shape, bool)
    on[inside] = dist_to_segments(px[inside], py[inside], segs) <= band
    return float(on.sum()) / float(ys.size)


def on_arms_fn(segs, bbox, band: float):
    """ROADMAP 2.284b: the `on` test of `arc_claim.claim_pixels_on` for a hairpin -- page px inside the box (+ `band`) and within `band` of an arm."""
    import numpy as np
    bx0, by0, bx1, by1 = (float(v) for v in bbox)

    def on(px, py):
        inside = (px >= bx0 - band) & (px <= bx1 + band) & (py >= by0 - band) & (py <= by1 + band)
        out = np.zeros(px.shape, bool)
        if inside.any():
            out[inside] = dist_to_segments(px[inside], py[inside], segs) <= band
        return out
    return on


def claim_strokes(res, cell_box, up: float, segs, bbox, band: float) -> list:
    """`[(stroke ordinal, share)]` for every stroke of a cell (`stroke_map.CellStrokes`) that lies `ON_ARMS_SHARE_MIN` on the arms."""
    out = []
    for i, (m, x0, y0) in enumerate(getattr(res, "masks", None) or []):
        if getattr(m, "size", 0) == 0:
            continue
        sh = on_arms_share(m, x0, y0, res.scale, cell_box, up, segs, bbox, band)
        if sh >= ON_ARMS_SHARE_MIN:
            out.append((i, round(sh, 3)))
    return out


def erase_entries(log, page: int) -> list:
    """The hairpins the CV reach reader read on `page`, as `direction_text` erase entries (`{"bbox_page_px", "segments", "band_px"}`): the
    word reader must not read a hairpin's arms as letters ('a dim', 'p espr' on Brahms p8). The flag is the caller's to read."""
    from .record import Q
    from . import record as R
    out = []
    for r in log.rows(Q.WEDGE_BOX, R.page(page), scope=R.Scope.SELF_AND_DESCENDANTS):
        d = r.detail or {}
        bb = d.get("bbox_page_px")
        if not d.get("reach") or not (isinstance(bb, (list, tuple)) and len(bb) == 4):
            continue
        out.append({"bbox_page_px": [float(v) for v in bb], "segments": arms(r.value, bb, d),
                    "band_px": band_px(d.get("staff_spacing_px") or 0.0)})
    return out


# ── round 3: a READ word's box is cut to its OWN ink where a hairpin runs through it ──────────────────────────────────────────────────────
# CAUSE (round 3, Brahms p8 'p espr', 'P dolce', 'pp cresc. molto'): the hairpin is engraved just ABOVE the word, over its x-height, and the
# OCR box is one rectangle from the tallest letter ('p', 'd', 'l') to the lowest, so it holds the hairpin's arms; the reach read claims those
# arms first, and the word's box still READ them (claim readout `word_dynamic -> arc_hairpin`). Round 2's cut only removed an ink component
# that passed the wedge shape tests by itself, which a hairpin cut by the box edge or touching a letter does not; and where it did fire it
# dropped every letter under the hairpin's x span ('espr' of 'p espr'). The word's own ink is its box's ink less the arm pixels.

#: a word pixel within this many spaces of a hairpin arm is the hairpin's (wider than `ARM_BAND_SPACES`: the arms' soft edge and the
#: scan's wander must not be left as a sliver of 'word' ink between them)
WORD_ARM_BAND_SPACES = 0.35
#: an ink piece left after the arms are cut this small (in sp^2) and this near an arm is the arm's debris, not a letter (a period is ~0.09)
ARM_DEBRIS_MAX_SP2 = 0.04
ARM_DEBRIS_NEAR_SPACES = 0.6


def word_ink_boxes(binary, box, entries, spacing):
    """The READ word's own ink as rectangles (page px), none holding a hairpin's arm, or None when no hairpin read (`erase_entries`) meets
    `box` (the word is left as it was). Letters are grouped left to right while their joint rectangle holds no arm pixel."""
    import cv2
    import numpy as np
    if not entries or not spacing:
        return None
    x0, y0, x1, y1 = (int(round(float(v))) for v in box)
    x0, y0 = max(0, x0), max(0, y0)
    pad = WORD_ARM_BAND_SPACES * float(spacing)
    segs = []
    for e in entries:
        bb = e.get("bbox_page_px")
        if bb and bb[0] - pad < x1 and bb[2] + pad > x0 and bb[1] - pad < y1 and bb[3] + pad > y0:
            segs.extend(e.get("segments") or ())
    if not segs:
        return None
    crop = binary[y0:y1, x0:x1]
    if crop.size == 0:
        return None
    ink = crop == 0
    yy, xx = np.mgrid[y0:y0 + crop.shape[0], x0:x0 + crop.shape[1]]
    dist = dist_to_segments(xx + 0.5, yy + 0.5, segs)
    arm = ink & (dist <= pad)
    if not arm.any():
        return None
    rest = (ink & ~arm).astype(np.uint8) * 255
    n, lab, st, _c = cv2.connectedComponentsWithStats(rest, 8)
    sp2 = float(spacing) ** 2
    comps = []
    for k in range(1, n):
        x, y, w, h, a = (int(v) for v in st[k])
        if a < ARM_DEBRIS_MAX_SP2 * sp2 and float(dist[lab == k].min()) <= ARM_DEBRIS_NEAR_SPACES * float(spacing):
            continue
        comps.append((x, y, x + w, y + h))
    if not comps:
        return []
    arm_i = arm.astype(np.int32).cumsum(0).cumsum(1)

    def holds_arm(r):
        a, b, c, d = r
        tot = arm_i[d - 1, c - 1]
        if a > 0:
            tot -= arm_i[d - 1, a - 1]
        if b > 0:
            tot -= arm_i[b - 1, c - 1]
        if a > 0 and b > 0:
            tot += arm_i[b - 1, a - 1]
        return tot > 0

    groups = []
    for c in sorted(comps):
        if groups:
            g = groups[-1]
            m = (min(g[0], c[0]), min(g[1], c[1]), max(g[2], c[2]), max(g[3], c[3]))
            if not holds_arm(m):
                groups[-1] = m
                continue
        groups.append(c)
    return [[float(x0 + g[0]), float(y0 + g[1]), float(x0 + g[2]), float(y0 + g[3])] for g in groups]


# ---------------------------------------------------------------------------------------------------------------------------------
# ROADMAP 2.261 fix 2 -- a word read ONLY on the 2.254 r3 through-line retry may not claim ink inside detector notehead boxes.
# Flag `OMR_WORD_RETRY_SPARES_HEADS`, default ON (deny-list; 2.261 landed 2026-11-04). STAGED GATHER (`gather_page_claims`, the direction_word claim).
# CAUSE: the retry cleans the crop and reads it again with a candidate the plain crops gave nothing for; where the candidate's box holds
# an `f` and four beamed heads (Litolff p6 sys1 staff9 bar10) Tesseract on the tight cleaned crop read 'faster' (library term); as a TEMPO word
# it then claimed the first head as its METRONOME note plus the ink right of it (`claims.metronome_mark`), i.e. the whole row -- the head the page-wide pass had boxed was refused `claimed_by:word` (Sean: an eighth). The word was
# the `f` (a dynamic) beside heads; the retry had no plain-crop witness. LESSON: a second look that REPLACES a refusal is a weaker witness
# than the first look; where its box holds ink another reader has boxed as something else it claims none of that ink.
# CONVENTION ASSUMED: a direction word is never printed over a notehead. WHAT WOULD FALSIFY IT: a retry-read word (Brahms p8/p19
# 'dim.', 'pesante', Litolff p9 'pizz.') that loses claimed letters on Sean's tiles. NOT CONFIRMED.
# ---------------------------------------------------------------------------------------------------------------------------------
HEADS_ENV = "OMR_WORD_RETRY_SPARES_HEADS"
RETRY_SOURCE_SUFFIX = "-lines-tight"
HEAD_BOX_GROW_SPACES = 0.15


def word_retry_spares_heads_enabled() -> bool:
    """`OMR_WORD_RETRY_SPARES_HEADS`, default ON, deny-list (ROADMAP 2.261 fix 2)."""
    return os.environ.get(HEADS_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def is_retry_only_reading(winning_reader) -> bool:
    """True for a word whose accepted reading came from the through-line retry crop (`direction_text` run(..., '-lines-tight'))."""
    return str(winning_reader or "").endswith(RETRY_SOURCE_SUFFIX)


def word_area_sparing_heads(binary, box, head_boxes, spacing):
    """A retry-read word's claim area less detector notehead boxes: `(areas, spared)`. `areas` are rectangles (page px) round the word's
    ink components that neither lie inside nor touch a head box (a stem or beam stub left on a head goes with it); `spared` is the list of
    head boxes met inside `box`. `[box], []` unchanged when no head box meets `box`. `areas` is [] when nothing is left."""
    import cv2
    import numpy as np
    x0, y0, x1, y1 = (int(round(float(v))) for v in box)
    x0, y0 = max(0, x0), max(0, y0)
    pad = int(round(HEAD_BOX_GROW_SPACES * float(spacing or 0)))
    hit = [[float(v) for v in hb] for hb in head_boxes
           if hb[0] < x1 and hb[2] > x0 and hb[1] < y1 and hb[3] > y0]
    if not hit:
        return [[float(v) for v in box]], []
    crop = binary[y0:y1, x0:x1]
    if crop.size == 0:
        return [[float(v) for v in box]], []
    ink = (crop == 0).astype(np.uint8)
    cover = np.zeros(ink.shape, np.uint8)
    for hb in hit:
        a, b = max(0, int(hb[0]) - pad - x0), max(0, int(hb[1]) - pad - y0)
        c, d = min(ink.shape[1], int(hb[2]) + pad - x0), min(ink.shape[0], int(hb[3]) + pad - y0)
        if c > a and d > b:
            cover[b:d, a:c] = 1
    near = cv2.dilate(cover, np.ones((3, 3), np.uint8)) > 0
    n, lab, st, _c = cv2.connectedComponentsWithStats((ink > 0).astype(np.uint8) * 255, 8)
    keep = []
    for k in range(1, n):
        if near[lab == k].any():
            continue
        x, y, w, h, _a = (int(v) for v in st[k])
        keep.append([x0 + x, y0 + y, x0 + x + w, y0 + y + h])
    keep.sort()
    out = []
    for r in keep:
        if out:
            m = [min(out[-1][0], r[0]), min(out[-1][1], r[1]), max(out[-1][2], r[2]), max(out[-1][3], r[3])]
            if not any(hb[0] < m[2] and hb[2] > m[0] and hb[1] < m[3] and hb[3] > m[1] for hb in hit) \
                    and r[0] - out[-1][2] <= 0.6 * float(spacing or 0):
                out[-1] = m
                continue
        out.append(r)
    return [[float(v) for v in r] for r in out], hit


STRAIGHT_ARMS_ENV = "OMR_HAIRPIN_STRAIGHT_ARMS"


def straight_arms_enabled() -> bool:
    """`OMR_HAIRPIN_STRAIGHT_ARMS` (ROADMAP 2.483), default ON (only 0/false/no/off/empty disables): the plain pass accepts a hairpin whose
    arms are straight once the worst 15% of columns are set aside, as the reach passes already do. Rule, never, what would falsify it:
    `hairpin_detection.STRAIGHT_ARMS_MIN_W_SP`."""
    return os.environ.get(STRAIGHT_ARMS_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")


#: ROADMAP 2.589 (flag `OMR_HAIRPIN_REACH_ISOLATED_WITHOUT_POINT_MARKS`, STAGED GATHER, default ON). A hairpin stands alone on the page;
#: a letter, a notehead or an accidental printed against its arm does not make it part of something else. On the REACH passes only, a
#: candidate's isolation is judged on the ink with the detector's point marks (letters, heads, accidentals, flags: what
#: `blank_point_detections` already erases from the search) set aside. CAUSE (Brahms p1, lane 2.589): a diminuendo printed against its
#: `f` (Flute bar 18) and Litolff p3 Horns 62's diminuendo between `sf` and `p` pass every shape test and are refused only as 'not
#: isolated', joined to the letter. NEVER a piece of a word, never an accent, never a slur piece: the reach passes still demand two
#: converging arms that open steadily (`converges`, `extent_trend`) and a find wider than a letter; the PLAIN pass keeps the raw-ink
#: isolation, because there the same change read the 'res' of 'cresc.' (Brahms p5) and an accent glued to a slur (Brahms p19).
#: CONVENTION ASSUMED: a hairpin is drawn free of other marks; where another mark touches it, the other mark is the intruder.
#: WHAT WOULD FALSIFY IT: a find this adds that is not a hairpin on the print. NOT CONFIRMED beyond 8 pages (Brahms p0/1/5/8/19/25,
#: Litolff p2/3: +4 real, 0 false, 0 lost by the lane's look).
REACH_ISOLATED_WITHOUT_POINT_MARKS_ENV = "OMR_HAIRPIN_REACH_ISOLATED_WITHOUT_POINT_MARKS"


def reach_isolated_without_point_marks_enabled() -> bool:
    """`OMR_HAIRPIN_REACH_ISOLATED_WITHOUT_POINT_MARKS` (ROADMAP 2.589, landed 2026-12-18), default ON; 0/false/no/off/empty disables."""
    return os.environ.get(REACH_ISOLATED_WITHOUT_POINT_MARKS_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")
