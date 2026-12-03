"""Hairpins, read by classical CV in the band below each staff.

THE DETECTOR BARELY SEES THEM ON SCANS. Over eleven scanned pages with
hand-verified windows it finds **1 hairpin against 99** the truth carries — and
over the widened twenty-row gate, **3 against 192** — while
a 600 dpi crop shows them plainly — straight arms, connected apex, sitting in the
gap under the staff. A hairpin is a thin diagonal line, which is the shape
Phase 4f moved stems and beams out of the detector for, on the stated grounds
that YOLO bounding boxes are structurally bad at thin lines. Hairpins are the
member of that family that was left behind.

⚠️ **SEARCHED IN THE BAND, IN PAGE PIXELS, PER STAFF — not per measure cell**,
which is where every other detector here works. Two reasons, both measured:

  * a hairpin SPANS measures, and a per-cell reader sees fragments — which is
    what makes a cell-based export emit one crescendo as two;
  * the band belongs to exactly ONE staff, so attribution is right by
    construction. The detector's own hairpins have to be rescued afterwards by a
    dedup veto: 3 of Mahler 5's 4 are filed under staff 18 while standing in
    staff 17's band.

THREE TESTS, and each was measured alone before being combined
(`benchmarks/omr-hairpin-cv-2026-09/FINDINGS.md`):

  1. **per-column open extent** — one stroke gives its own thickness at every
     column however much it curves; two arms give the distance between them.
     ⚠️ ALONE IT IS USELESS: 302 of 312 band components clear it.
  2. **outline straightness** — a hairpin's arms are straight, a slur is one
     curved stroke so neither of its outlines fits a line.
  3. **isolation** — *a beam is always attached to something, its stems; a
     hairpin is attached to nothing.* Measured on the whole page, not the band:
     component growth is 1.0x at p50 and **3248x** at p75, with nothing between.
     ⚠️ It must be the WHOLE page — the band crop cuts a beam off from its stems
     and makes it look as isolated as a hairpin.

⚠️ **Fill ratio was tried and does NOT reject the beams** (p10 0.375, median
0.437): a long shallow hairpin is dense, because its bbox height is the *opening*
and its arms run a few pixels apart along most of the length.

Gate, constants set on one page then run unchanged across eleven: **59 of 99
hairpins against the detector's 1, and zero false positives on five of the six
pages that carry none.**

⚠️ **THAT GATE WAS RE-RUN BEFORE THE CALL SITE WAS ADDED (2026-09-07) AND IT
REPRODUCES** — a measurement for code nothing imports is exactly the kind this
repo has been bitten by, so it was not taken on trust.
`benchmarks/omr-hairpin-cv-2026-09/probe/reproduce_gate.py`, over the same
eleven rows on the current `graft09` fixtures, truth 99 hairpins:

    ink recipe                           found   FPs on the 6 blank pages
    gray < 180, fresh 600 dpi render        62   3, silent on 5 of 6
    PageImage.binary (Sauvola, deskewed)    57   2, silent on 5 of 6

Same categorical result on both, and the same weak row (Mahler 5 p3, 2 against
17). ⚠️ **The near-miss needs no excuse: 59 lies BETWEEN the two arms measured
here.** 57 and 62 are the same code on the same pages differing only in how the
page was binarized, so the original figure is inside the spread the ink recipe
alone produces. An earlier draft reached for changed weights to explain a gap
that is not outside the noise.

**The pipeline reads the second recipe**, because `PageImage.binary` is already
rendered, already deskewed, and already the frame every `bbox_page_px` on the
page dict is in. It yields five fewer and invents one fewer; on a metric that
charges an invented direction exactly what it charges a missed one, that trade
is close to neutral and the shared frame is not.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

import cv2
import numpy as np

#: The band a hairpin is printed in, in staff spaces below the bottom staff
#: line. ⚠️ Measured, not assumed: every hairpin in the engraved page truth sits
#: below a staff and none inside one (8 of 8), and the dynamic-letter population
#: sharing this band runs +0.0 to +5.6 spaces.
BAND_TOP_SPACES = 0.3
BAND_BOTTOM_SPACES = 6.0

#: The two arms must open by at least this much somewhere — a stroke never does.
MIN_OPEN_SPACES = 0.5
#: ...and both outlines must fit a straight line this closely.
MAX_OUTLINE_RMS_SPACES = 0.10
#: A component whose full-page extent is more than this multiple of its own is
#: attached to something. The population is 1.0x against 3248x; any value in
#: that gap gives the same answer.
MAX_COMPONENT_GROWTH = 2.0

#: A page whose "ink" exceeds this after inversion was handed the wrong
#: polarity. Not a tuned number — a printed orchestral page is a few percent
#: ink, and the ceiling only has to sit below "most of the page".
_INK_FRACTION_CEILING = 0.5

MIN_WIDTH_SPACES = 0.8
MAX_WIDTH_SPACES = 30.0

#: ROADMAP 2.254 (STAGED only, `reach=True`; flag `OMR_HAIRPIN_REACH` in `staged/hairpin_reach.py`). WHY THE READER MISSED MOST BRAHMS
#: HAIRPINS: its three tests treat a hairpin as a connected component of its own, but on an orchestral page a BARLINE runs through the
#: gap between the staves of a bracket group, and a stem or a ledger-line note of the staff below reaches into the band -- a hairpin
#: crossing either is one component with it, so its outline is not straight and it is not isolated (Brahms p19: the ~40 long
#: hairpins of bars 352-358 are refused 'outline' or 'isolated', every one crossed by a barline or touching a stem; crops,
#: benchmarks/hairpin-reach-2026-11). REACH removes every VERTICAL stroke at least this many spaces long (a barline, a stem: a
#: hairpin arm, near-horizontal, has no such run) from the search ink and from the isolation ink, then closes a horizontal gap of
#: `REACH_REJOIN_SPACES` so the two halves of a hairpin a barline crossed are one again.
REACH_VERTICAL_SPACES = 1.2
REACH_REJOIN_SPACES = 0.5
#: ...and, because a beam whose stems were removed is as isolated as a hairpin, a hairpin must CONVERGE: its two arms meet, so the
#: narrowest columns are one arm thick and the mouth opens to several times that. A beam (pair) runs parallel: p10 extent is its full
#: height (Brahms p19: parallel pairs 0.55-0.66 sp closed vs 0.66-0.70 open; real hairpins 0.22-0.37 closed vs 0.55-1.03 open).
#: NOT CONFIRMED: set on Brahms p19, so it only narrows the candidates the other three tests keep.
REACH_MAX_CLOSED_SPACES = 0.45
REACH_MIN_OPEN_OVER_CLOSED = 2.2

#: Detections whose BOX is mostly paper. Blanking them erases whatever stands
#: under them — in this band, the hairpins themselves. Same rule and the same
#: trap as `direction_text.BandConfig.max_blank_width_spaces`.
SPAN_CLASSES = frozenset({"slur", "tie", "beam", "staff", "ledgerLine"})
MAX_BLANK_WIDTH_SPACES = 3.0


@dataclass(frozen=True)
class Hairpin:
    """One hairpin in PAGE pixels, with the staff it was found under."""

    staff_index: int
    kind: str            # "crescendo" | "diminuendo"
    x: int
    y: int
    width: int
    height: int
    open_spaces: float
    outline_rms_spaces: float


def _outlines(mask: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    xs, tops, bots = [], [], []
    for x in range(mask.shape[1]):
        rows = np.flatnonzero(mask[:, x])
        if rows.size:
            xs.append(x)
            tops.append(rows[0])
            bots.append(rows[-1])
    return np.asarray(xs, float), np.asarray(tops, float), np.asarray(bots, float)


def measure_component(mask: np.ndarray, spacing: float) -> dict[str, float] | None:
    """The three shape numbers for one candidate, or None if unmeasurable."""
    xs, tops, bots = _outlines(mask)
    if xs.size < 6:
        return None
    extent = bots - tops + 1
    lo = float(np.percentile(extent, 10))
    hi = float(np.percentile(extent, 90))
    rms = 0.0
    for ys in (tops, bots):
        a, b = np.polyfit(xs, ys, 1)
        rms = max(rms, float(np.sqrt(((ys - (a * xs + b)) ** 2).mean())))
    # Which end is the apex: crescendo opens to the RIGHT.
    n = max(1, xs.size // 4)
    left, right = float(extent[:n].mean()), float(extent[-n:].mean())
    return {
        "open_spaces": hi / spacing,
        "closed_spaces": lo / spacing,
        "outline_rms_spaces": rms / spacing,
        "kind": "crescendo" if right > left else "diminuendo",
    }


#: ROADMAP 2.366 (a) (STAGED only, `two_arms=True`; flag `OMR_HAIRPIN_TWO_ARMS` in `staged/hairpin_reach.py`, default OFF). A hairpin is two
#: thin arms with paper between them at its open end; a beam is one thick stroke. Sean 2026-11-27, asked what tells a hairpin from a beam:
#: "Beams are thicker and are a single stroke ... A hair pin is a specific. Symbol with thinner ink that forms a v shape on its side".
#: CAUSE (Litolff p13 sys1 staff10 bars 1-2, his tiles 19 and 24 "a beam"; reproduced from the reader's own captured GATHER inputs): the
#: staff tilts (`staff_skew` 6 px), so at x 557-797 its bottom line is printed at y 3595-3598 while the band starts 0.3 sp below the
#: staff-WIDE bottom line (3589 + 4.7): the line runs INSIDE the band there (CLAUDE §5, "measure against the staff locally"). The beam of three
#: eighths hangs from that line; with the stems removed, the straight-run pass keeps beam + line as one component, thick at the beam end and
#: one line thick at the other: opening 0.63 sp (the beam's own thickness), outline 0.10, narrowing steadily -- every shape test passed, a
#: "diminuendo" was filed and its trace claimed the beam. No test asked whether the open end is TWO strokes. Here the open QUARTER's columns
#: are counted: a column holding two ink runs with paper between is two arms.
#: MEASURED on marks Sean judged (lane 2.366, the page raster in the mark's box, vertical strokes removed as the reach does): his hairpins
#: (2.254 r1-r3, 2.261 tile 3, 2.365 tiles 15/16; all Brahms) 0.87-1.00; his beams (2.365 tiles 3/4/5/11/19, 2.261 tile 1, and the tile 19/24
#: find itself) 0.00-0.19. The cut sits between. CONVENTION: a hairpin's arms are drawn apart at the open end (a V).
#: NEVER: a hairpin dropped because its arms touch near the apex or a slur runs on past it (only the open quarter is counted; the open HALF
#: took a real Brahms p19 hairpin with a slur glued to its apex to 0.45). NOT CONFIRMED on a Litolff hairpin: none is judged. The lane's look
#: at every filed CV wedge of both 20261127-night movements (564) below the cut: 11, none a hairpin (a slur end, the top of an f, this beam,
#: a flag, a sixteenth beam pair, 'arco', five Brahms system-divider strokes).
TWO_ARMS_MIN_SHARE = 0.5


def mouth_two_arms(mask: np.ndarray, kind: str) -> float:
    """ROADMAP 2.366 (a): the share of the OPEN half's columns (the right half of a crescendo, the left of a diminuendo) of a candidate's
    component `mask` that hold two or more separate ink runs -- two arms with paper between them. One thick stroke gives 0."""
    cols = [mask[:, x] > 0 for x in range(mask.shape[1])]
    cols = [c for c in cols if c.any()]
    if not cols:
        return 0.0
    n = max(1, len(cols) // 4)          # the open QUARTER: `measure_component` names the kind by the same quarters
    half = cols[-n:] if str(kind) == "crescendo" else cols[:n]
    two = sum(1 for c in half if int(np.count_nonzero(np.diff(c.astype(np.int8)) == 1) + int(c[0])) >= 2)
    return two / float(len(half))


def _band_bounds(staves: list[dict], i: int) -> tuple[int, int]:
    s = staves[i]
    sp = s["spacing"]
    top = int(s["bottom"] + BAND_TOP_SPACES * sp)
    floor = s["bottom"] + BAND_BOTTOM_SPACES * sp
    if i + 1 < len(staves):
        floor = min(floor, staves[i + 1]["top"] - 0.3 * sp)
    return top, int(floor)


def detect_hairpins(
    page_ink: np.ndarray,
    staves: list[dict],
    blanked_ink: np.ndarray | None = None,
    *,
    reach: bool = False,
    no_beams: bool = False,
    refused: list | None = None,
    two_arms: bool = False,
    one_stroke: list | None = None,
    arms: bool = False,
) -> list[Hairpin]:
    """Find the hairpins on one page.

    `page_ink` is the RAW binary page — needed whole, because isolation is a
    property of a component's full extent. `blanked_ink` is the same page with
    the point detections erased; pass None to search the raw ink.

    `staves` is `[{"index", "top", "bottom", "spacing"}, ...]` top to bottom.

    `two_arms` (ROADMAP 2.366 (a), STAGED): a candidate whose open end is not two arms (`mouth_two_arms` below `TWO_ARMS_MIN_SHARE`) is
    one stroke, not a hairpin; it is refused in every pass and listed once in `one_stroke` as `(Hairpin, share)`. False: unchanged.
    """
    if not staves:
        return []
    search = page_ink if blanked_ink is None else blanked_ink
    ta = {"two_arms": two_arms, "one_stroke": [] if two_arms else None}
    if not reach:
        out0 = _search_bands(page_ink, search, staves, reach=False, **ta)
        _report_one_stroke(ta["one_stroke"], one_stroke)
        return out0
    # ROADMAP 2.254: pass 1 on the ink with vertical strokes removed; pass 2 on its straight runs only (a slur or head touching an arm
    # falls away), for hairpins at least `REACH_LINE_MIN_W_SP` long -- the straight-run filter also makes a straight-edged shape out of
    # a fermata or an 'ff' (Litolff p16, 3.2-3.4 sp), so a short find there is not trusted. A pass-2 find overlapping a pass-1 find
    # on the same staff is the same hairpin.
    # Pass 0 is the reader as it stands: the reach only ADDS reads (a hairpin the plain reader keeps -- Litolff p10 -- the rejoin can
    # glue to a neighbour).
    out = _search_bands(page_ink, search, staves, reach=False, **ta)
    search, iso_ink = reach_inks(page_ink, search, staves)
    sps = sorted(float(s["spacing"]) for s in staves if s.get("spacing"))
    sp = sps[len(sps) // 2]
    spacing_of = {int(s["index"]): float(s["spacing"]) for s in staves}
    for found in (_search_bands(iso_ink, search, staves, reach=True, min_width_spaces=REACH_MIN_W_SP, **ta),
                  _search_bands(straight_runs(iso_ink, sp), straight_runs(search, sp), staves, reach=True,
                                min_width_spaces=REACH_LINE_MIN_W_SP, **ta)):
        kept = list(out)
        for h in found:
            if no_beams:
                # ROADMAP 2.261 fix 1 (flag OMR_HAIRPIN_NOT_A_BEAM): a find with a stem standing at BOTH ends is a beam between two stems.
                jl, jr = stem_joins(page_ink, h.x, h.y, h.width, h.height, spacing_of[h.staff_index])
                if jl >= STEM_JOIN_MIN_SPACES and jr >= STEM_JOIN_MIN_SPACES:
                    if refused is not None:
                        refused.append((h, jl, jr))
                    continue
            if not any(o.staff_index == h.staff_index and min(o.x + o.width, h.x + h.width) > max(o.x, h.x) for o in kept):
                out.append(h)
    _report_one_stroke(ta["one_stroke"], one_stroke, out)
    if arms:
        # ROADMAP 2.377 (flag OMR_HAIRPIN_ARMS): a hairpin a tie or slur touches, read by its two straight arms (`find_arms`). Only ADDS: a
        # find overlapping a read on the same staff is that read; a find with a stem at both ends is a beam (as above).
        kept = list(out)
        for h in _search_arms(search, staves):
            jl, jr = stem_joins(page_ink, h.x, h.y, h.width, h.height, spacing_of[h.staff_index])
            if jl >= STEM_JOIN_MIN_SPACES and jr >= STEM_JOIN_MIN_SPACES:
                if refused is not None:
                    refused.append((h, jl, jr))
                continue
            if not any(o.staff_index == h.staff_index and min(o.x + o.width, h.x + h.width) > max(o.x, h.x) for o in kept):
                out.append(h)
                kept.append(h)
    return out


#: ROADMAP 2.377 (STAGED only, `arms=True`; flag `OMR_HAIRPIN_ARMS` in `staged/hairpin_reach.py`, default OFF). WHAT A HAIRPIN IS: two thin,
#: straight lines that meet at a point and open steadily, lying under a staff (between staves). CAUSE (Brahms p15 s1 K.-Fag. bar 9, Sean
#: 2026-12-01 "A tie followed by a hairpin"): every pass above takes a hairpin as a connected component of its own; a tie or slur that
#: touches it (Brahms writes the tie into the hairpin that starts on the tied note) makes one component of both -- its outline is bent
#: by the curve, or it does not stand alone on the page -- and the hairpin is refused with no row, so it claims nothing and the arc trace
#: runs on along its arm (p15: 7 of 9 unread hairpins touch a tie or slur; benchmarks/hairpin-claim-2026-12). The arms pass separates a
#: hairpin from what touches it BY ITS INK: inside any band component it looks for a stretch of columns that hold exactly two thin
#: strokes (the arms apart), each straight, opening steadily, whose lines meet just beyond the stretch's narrow end (the apex, where the
#: arms have joined into one stroke). The hairpin is the ink from that point to the mouth; whatever runs on past the apex (the tie) is not
#: its. NEVER: a curve over or under notes is not a hairpin -- an arm must be straight over its whole stretch (a tie's or slur's bowl is
#: not), and two curves leaving one head bend the same way. Numbers, all in spaces, beside the rule: an arm is a stroke at most
#: `ARMS_THIN_SP` thick, straight within `ARMS_MAX_RMS_SP` (trimmed refit, as `robust_outline_rms`) over at least `ARMS_MIN_STRETCH_SP`;
#: the mouth opens at least `MIN_OPEN_SPACES`; the apex lies within `ARMS_APEX_REACH_SP` of the stretch's narrow end, joined in ink (`ARMS_APEX_INK_SHARE`); the whole find is at
#: least `REACH_LINE_MIN_W_SP` long; the two arms open symmetrically about a near-level middle line (`ARMS_MAX_AXIS_DEG`). Set on Brahms
#: p15 -- NOT CONFIRMED on another page or publisher.
ARMS_THIN_SP = 0.45           # Brahms p15 arms are 8-10 px at 27 px a space (0.3-0.37 sp); a beam is thicker AND parallel
ARMS_MAX_RMS_SP = 0.03          # Brahms p15/p19/p26 (2.369 r6): the arms of 18 printed hairpins (and 40 more read by the other passes) 0.006-0.022; the three curve
                                # pieces r5b boxed as hairpins 0.037-0.040; a tie under a slur from one head 0.078. (r5b's 0.04 sat ON the curves.)
ARMS_MAX_BOW_SP = 0.12          # ...and the arm's own bow against its chord (the sagitta of its centreline over the stretch): the same 58 hairpin arms 0.003-0.095, the three
                                # curve pieces 0.155-0.475. A hairpin's arm is a straight line; a slur's or tie's bowl is a curve whatever stretch of it is taken.
ARMS_MIN_STRETCH_SP = 2.5
ARMS_APEX_REACH_SP = 5.0       # a narrow hairpin's arms run joined for 3+ sp before they part (Brahms p15 Viol. I: 3.0 sp)
ARMS_APEX_INK_SHARE = 0.8      # ...and there they are one stroke on their middle line
ARMS_MOUTH_END_SP = 0.6        # past the mouth, an arm that ends shows no ink on its line for this far
ARMS_MAX_AXIS_DEG = 8.0
ARMS_GAP_COLS_SP = 0.3          # a stretch survives this many columns of noise (a third stroke crossing, a broken arm)


def _col_runs(col: np.ndarray) -> list[tuple[int, int]]:
    """(start, end) half-open runs of ink in one column."""
    d = np.diff(np.concatenate(([0], col.astype(np.int8), [0])))
    return list(zip(np.flatnonzero(d == 1).tolist(), np.flatnonzero(d == -1).tolist()))


def _robust_line(xs: np.ndarray, ys: np.ndarray) -> tuple[float, float, float]:
    """(slope, intercept, rms) after one trimmed refit (the worst `REACH_OUTLINE_TRIM` dropped)."""
    a, b = np.polyfit(xs, ys, 1)
    res = np.abs(ys - (a * xs + b))
    keep = res <= np.quantile(res, 1.0 - REACH_OUTLINE_TRIM)
    if keep.sum() >= 6:
        a, b = np.polyfit(xs[keep], ys[keep], 1)
        xs, ys = xs[keep], ys[keep]
    return float(a), float(b), float(np.sqrt(((ys - (a * xs + b)) ** 2).mean()))


def _bow(xs: np.ndarray, ys: np.ndarray) -> float:
    """The sagitta (pixels) of the centreline `ys` over `xs`: the quadratic term's height over the stretch -- 0 for a straight arm, the bowl's depth for a curve."""
    if xs.size < 8:
        return 0.0
    a = np.polyfit(xs - xs.mean(), ys, 2)
    return float(abs(a[0]) * (xs.max() - xs.min()) ** 2 / 4.0)


def find_arms(mask: np.ndarray, spacing: float, why: list | None = None, mouth_must_end: bool = True) -> list[dict[str, Any]]:
    """ROADMAP 2.377: the hairpins inside one component `mask` (bool, band-crop frame) found by their two straight arms (module note above
    `ARMS_THIN_SP`). Returns `[{x0, x1, y0, y1, kind, open_sp, rms_sp, top, bot}]` in the mask's frame (`top`/`bot`: the arms' (slope, intercept)).
    `why`, when given, collects every refused stretch as `(reason, {numbers})` -- a refusal says how close it came.
    `mouth_must_end=False` (fitting the arms of a hairpin already read, `page_arcs.hairpin_arm_ink`) skips the mouth-end test."""
    sp = float(spacing)
    H, W = mask.shape
    thin = max(2, int(round(ARMS_THIN_SP * sp)))
    two = np.zeros(W, bool)
    tops = np.full(W, np.nan)
    bots = np.full(W, np.nan)
    thick = np.full(W, np.nan)
    for x in range(W):
        rs = _col_runs(mask[:, x])
        if len(rs) == 2 and all(e - s <= thin for s, e in rs):
            two[x] = True
            tops[x] = (rs[0][0] + rs[0][1] - 1) / 2.0
            bots[x] = (rs[1][0] + rs[1][1] - 1) / 2.0
            thick[x] = (rs[0][1] - rs[0][0] + rs[1][1] - rs[1][0]) / 2.0
    # stretches of two-stroke columns, bridging short noise
    gap = max(1, int(round(ARMS_GAP_COLS_SP * sp)))
    stretches, s, last = [], None, None
    for x in np.flatnonzero(two):
        if s is None:
            s = last = int(x)
        elif x - last > gap + 1:
            stretches.append((s, last))
            s = last = int(x)
        else:
            last = int(x)
    if s is not None:
        stretches.append((s, last))
    out: list[dict[str, Any]] = []

    def refuse(reason: str, **num: Any) -> None:
        if why is not None:
            why.append((reason, dict(stretch=[int(a0), int(a1)], **{k: (round(float(v), 4) if isinstance(v, (int, float, np.floating)) else v) for k, v in num.items()})))
    for a0, a1 in stretches:
        if a1 - a0 + 1 < ARMS_MIN_STRETCH_SP * sp:
            continue
        xs = np.flatnonzero(two[a0:a1 + 1]) + a0
        if xs.size < 6:
            continue
        xf = xs.astype(float)
        st, bt, rt = _robust_line(xf, tops[xs])
        sb, bb, rb = _robust_line(xf, bots[xs])
        rms = max(rt, rb)
        if rms > ARMS_MAX_RMS_SP * sp:
            refuse("arm_not_straight", rms_sp=rms / sp)
            continue                    # an arm is straight over its whole stretch: a curve's bowl is not
        bow = max(_bow(xf, tops[xs]), _bow(xf, bots[xs])) / sp
        if bow > ARMS_MAX_BOW_SP:
            refuse("arm_bowed", bow_sp=bow, rms_sp=rms / sp)
            continue                    # 2.369 r6: a curve piece whose short stretch happens to fit a line (rms alone passed three) still BOWS against its chord
        opening = sb - st               # the gap between the arms grows by this per column (> 0: opens to the right)
        if abs(opening) < 1e-6:
            continue                    # parallel strokes (a beam pair, two ledger lines) never meet
        axis = (st + sb) / 2.0
        if abs(np.degrees(np.arctan(axis))) > ARMS_MAX_AXIS_DEG:
            refuse("axis_tilted", axis_deg=np.degrees(np.arctan(axis)))
            continue
        if not (np.sign(sb) != np.sign(st) or min(abs(sb), abs(st)) < 0.25 * abs(opening)):
            refuse("arms_bend_one_way", top_slope=st, bottom_slope=sb)
            continue                    # two curves leaving one head bend the same way; a hairpin's arms open to both sides of its middle line
        x_apex = (bt - bb) / opening    # where the two lines meet
        crescendo = opening > 0
        narrow, wide = (a0, a1) if crescendo else (a1, a0)
        reach = (narrow - x_apex) if crescendo else (x_apex - narrow)
        if not (-0.5 * sp <= reach <= ARMS_APEX_REACH_SP * sp):
            refuse("no_point", apex_beyond_sp=reach / sp)
            continue                    # the lines do not meet just beyond the narrow end: not two arms of one point
        arm = float(np.nanmedian(thick[xs]))           # the arms' own thickness
        lo_x, hi_x = sorted((int(round(x_apex)), int(narrow)))
        lo_x, hi_x = max(0, lo_x), min(W - 1, hi_x)
        if hi_x - lo_x >= 2:
            # the arms MEET in ink: from the narrow end to the point, the joined arms are one stroke lying on their middle line
            on = 0
            for x in range(lo_x, hi_x + 1):
                yc = int(round((st + sb) / 2.0 * x + (bt + bb) / 2.0))
                on += bool(0 <= yc < H and mask[max(0, yc - int(arm)):min(H, yc + int(arm) + 1), x].any())
            share = on / float(hi_x - lo_x + 1)
            if share < ARMS_APEX_INK_SHARE:
                refuse("no_point_in_ink", apex_beyond_sp=reach / sp, joined_share=share)
                continue
        # the arms END at the mouth: two lines that run on past it (a staff line and a slur's tail meeting it) are not a hairpin's
        # arms. One arm may run on (a stroke that crosses the mouth); both may not.
        step = 1 if crescendo else -1
        far = [int(wide) + step * k for k in range(int(arm) + 2, int(arm) + 2 + max(3, int(round(ARMS_MOUTH_END_SP * sp))))]
        far = [x for x in far if 0 <= x < W]
        ends = []
        for (sl, ic) in ((st, bt), (sb, bb)):
            if not far:
                ends.append(True)
                continue
            hit = sum(bool(mask[max(0, int(round(sl * x + ic)) - int(arm // 2) - 1):min(H, int(round(sl * x + ic)) + int(arm // 2) + 2), x].any())
                      for x in far)
            ends.append(hit / float(len(far)) < 0.3)
        if mouth_must_end and not any(ends):
            refuse("arms_run_on_past_mouth")
            continue
        mouth = abs((sb * wide + bb) - (st * wide + bt)) + arm
        if mouth < MIN_OPEN_SPACES * sp:
            refuse("mouth_shut", open_sp=mouth / sp)
            continue
        xa = int(round(min(x_apex, wide))) if crescendo else int(round(wide))
        xb = int(round(wide)) if crescendo else int(round(max(x_apex, wide)))
        xa, xb = max(0, xa), min(W - 1, xb)
        if xb - xa + 1 < REACH_LINE_MIN_W_SP * sp:
            refuse("short", width_sp=(xb - xa + 1) / sp)
            continue
        xx = np.array([xa, xb], float)
        ya = float(np.min(st * xx + bt)) - arm / 2.0
        yb = float(np.max(sb * xx + bb)) + arm / 2.0
        out.append(dict(x0=xa, x1=xb, y0=max(0, int(np.floor(ya))), y1=min(H - 1, int(np.ceil(yb))),
                        kind="crescendo" if crescendo else "diminuendo", open_sp=mouth / sp, rms_sp=rms / sp,
                        top=(st, bt), bot=(sb, bb)))
    return out


def _search_arms(search: np.ndarray, staves: list[dict]) -> list[Hairpin]:
    """ROADMAP 2.377: one arms search (`find_arms`) of every staff's band, on every band component at least `ARMS_MIN_STRETCH_SP` wide."""
    out: list[Hairpin] = []
    order = sorted(range(len(staves)), key=lambda i: staves[i]["bottom"])
    ordered = [staves[i] for i in order]
    for i, s in enumerate(ordered):
        sp = float(s["spacing"])
        top, bot = _band_bounds(ordered, i)
        if bot - top < 4 or sp <= 0:
            continue
        band = search[top:bot, :]
        n, lab, stats, _c = cv2.connectedComponentsWithStats(band, 8)
        for k in range(1, n):
            x, y, w, h, _a = stats[k]
            if w < ARMS_MIN_STRETCH_SP * sp:
                continue
            for f in find_arms(lab[y:y + h, x:x + w] == k, sp):
                out.append(Hairpin(staff_index=int(s["index"]), kind=f["kind"], x=int(x + f["x0"]), y=int(top + y + f["y0"]),
                                   width=int(f["x1"] - f["x0"] + 1), height=int(f["y1"] - f["y0"] + 1),
                                   open_spaces=float(f["open_sp"]), outline_rms_spaces=float(f["rms_sp"])))
    return out


def _report_one_stroke(got: list | None, into: list | None, kept: list | None = None) -> None:
    """ROADMAP 2.366 (a): the one-stroke refusals of every pass, once each (a later pass re-finding the same ink on the same staff is the same
    candidate; one overlapping a kept hairpin is not reported -- another pass read a hairpin there)."""
    if got is None or into is None:
        return
    seen: list = list(kept or [])
    for h, share in got:
        if any(o.staff_index == h.staff_index and min(o.x + o.width, h.x + h.width) > max(o.x, h.x) for o in seen):
            continue
        seen.append(h)
        into.append((h, share))


def _search_bands(iso_ink: np.ndarray, search: np.ndarray, staves: list[dict], *, reach: bool,
                  min_width_spaces: float = MIN_WIDTH_SPACES, two_arms: bool = False,
                  one_stroke: list | None = None) -> list[Hairpin]:
    """One search of every staff's band (the reader's three tests, and with `reach` the 2.254 ones)."""
    _n, full_lab, full_stats, _c = cv2.connectedComponentsWithStats(iso_ink, 8)

    out: list[Hairpin] = []
    order = sorted(range(len(staves)), key=lambda i: staves[i]["bottom"])
    ordered = [staves[i] for i in order]
    for i, s in enumerate(ordered):
        sp = float(s["spacing"])
        top, bot = _band_bounds(ordered, i)
        if bot - top < 4 or sp <= 0:
            continue
        band = search[top:bot, :]
        n, lab, stats, _c2 = cv2.connectedComponentsWithStats(band, 8)
        for k in range(1, n):
            x, y, w, h, _area = stats[k]
            if not (min_width_spaces * sp <= w <= MAX_WIDTH_SPACES * sp):
                continue
            mask = ((lab[y:y + h, x:x + w] == k).astype(np.uint8)) * 255
            m = measure_component(mask, sp)
            if m is None:
                continue
            if m["open_spaces"] < MIN_OPEN_SPACES:
                continue
            if m["outline_rms_spaces"] > MAX_OUTLINE_RMS_SPACES:
                if not reach:
                    continue
                r = robust_outline_rms(mask, sp)
                if r is None or r > MAX_OUTLINE_RMS_SPACES:
                    continue
            if reach and not converges(m):
                continue
            if reach and extent_trend(mask) < REACH_MIN_EXTENT_TREND:
                continue
            if not _is_isolated(full_lab, full_stats, x, top + y, w, h):
                continue
            if two_arms:
                share = mouth_two_arms(mask, str(m["kind"]))
                if share < TWO_ARMS_MIN_SHARE:
                    if one_stroke is not None:
                        one_stroke.append((Hairpin(staff_index=int(s["index"]), kind=str(m["kind"]), x=int(x), y=int(top + y),
                                                   width=int(w), height=int(h), open_spaces=float(m["open_spaces"]),
                                                   outline_rms_spaces=float(m["outline_rms_spaces"])), round(share, 3)))
                    continue
            out.append(Hairpin(
                staff_index=int(s["index"]), kind=str(m["kind"]),
                x=int(x), y=int(top + y), width=int(w), height=int(h),
                open_spaces=float(m["open_spaces"]),
                outline_rms_spaces=float(m["outline_rms_spaces"]),
            ))
    return out


#: ROADMAP 2.254: a long hairpin on a scan is straight but not ruler-straight, and the rejoin can glue a dot or a letter's serif to
#: one end -- the plain rms over every column refuses it (Brahms p25: 12 long hairpins at rms 0.108-0.156 sp, crops). The robust
#: outline drops the worst `REACH_OUTLINE_TRIM` of each outline's columns and refits; a slur's curvature is in EVERY column, so it
#: stays far above the cut (p25 slurs 0.27-0.88 sp).
REACH_OUTLINE_TRIM = 0.15
#: ...and the rejoin can glue a word's letters into one straight-edged band ('cresc.', 'pizz.', 'arco': Brahms p25, trend 0.05-0.38),
#: while a hairpin opens steadily (p25 long hairpins 0.74-1.0). NOT CONFIRMED: set on Brahms p25.
REACH_MIN_EXTENT_TREND = 0.7


def robust_outline_rms(mask: np.ndarray, spacing: float) -> float | None:
    """The worse outline's rms after one trimmed refit (ROADMAP 2.254), in spaces."""
    xs, tops, bots = _outlines(mask)
    if xs.size < 6:
        return None
    worst = 0.0
    for ys in (tops, bots):
        a, b = np.polyfit(xs, ys, 1)
        res = np.abs(ys - (a * xs + b))
        keep = res <= np.quantile(res, 1.0 - REACH_OUTLINE_TRIM)
        if keep.sum() < 6:
            keep = np.ones_like(res, bool)
        a, b = np.polyfit(xs[keep], ys[keep], 1)
        worst = max(worst, float(np.sqrt(((ys[keep] - (a * xs[keep] + b)) ** 2).mean())))
    return worst / spacing


def extent_trend(mask: np.ndarray) -> float:
    """|Pearson r| of the per-column open extent against x (ROADMAP 2.254): a hairpin opens steadily from apex to mouth; a word
    the rejoin glued into one component has a flat, ragged extent."""
    xs, tops, bots = _outlines(mask)
    if xs.size < 6:
        return 0.0
    ext = bots - tops + 1
    if float(ext.std()) == 0.0:
        return 0.0
    return abs(float(np.corrcoef(xs, ext)[0, 1]))


def reach_inks(page_ink: np.ndarray, search: np.ndarray, staves: list[dict]) -> tuple[np.ndarray, np.ndarray]:
    """(search ink, isolation ink) with every vertical stroke of at least `REACH_VERTICAL_SPACES` removed and horizontal gaps of
    `REACH_REJOIN_SPACES` closed (ROADMAP 2.254). The spacing is the page's median staff spacing."""
    sps = sorted(float(s["spacing"]) for s in staves if s.get("spacing"))
    sp = sps[len(sps) // 2]
    vk = cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(3, int(round(REACH_VERTICAL_SPACES * sp)))))
    hk = cv2.getStructuringElement(cv2.MORPH_RECT, (max(3, int(round(REACH_REJOIN_SPACES * sp))), 1))
    vert = cv2.morphologyEx(page_ink, cv2.MORPH_OPEN, vk)
    return (cv2.morphologyEx(cv2.subtract(search, vert), cv2.MORPH_CLOSE, hk),
            cv2.morphologyEx(cv2.subtract(page_ink, vert), cv2.MORPH_CLOSE, hk))


#: ROADMAP 2.254, the second cause: a SLUR (or a ledger-lined head) that touches a hairpin arm makes one component of both. Keeping
#: only ink that lies along a straight, near-horizontal run of at least `REACH_LINE_SPACES` (an opening by a line kernel at each angle
#: up to `REACH_LINE_MAX_DEG`) keeps a hairpin's arms whole and cuts a slur's steep ends and every head away from them.
REACH_LINE_SPACES = 1.5
REACH_LINE_MAX_DEG = 15.0
REACH_LINE_STEP_DEG = 3.0
#: ...trusted only for a find at least this long (Litolff p16: a fermata and an 'ff' made straight-edged at 3.2-3.4 sp; the Brahms
#: hairpins only the straight-run pass finds are 5-8 sp).
REACH_LINE_MIN_W_SP = 4.0
#: The reach passes add nothing narrower than a letter (2.245's `box_kind.HAIRPIN_MIN_W_SP`: 9 of 9 narrower CV 'hairpins' were letters).
REACH_MIN_W_SP = 1.6


#: ROADMAP 2.261 fix 1 (flag `OMR_HAIRPIN_NOT_A_BEAM`, STAGED, `no_beams=True`): a stem leaves a beam at each end, a hairpin has none
#: there. `stem_joins` measures, on the RAW page ink, how far a vertical stroke attached at each end column of a find runs beyond the
#: find's own rows (in spaces); a find with a stem at BOTH ends is a beam between two stems (the reach removes every vertical stroke of
#: 1.2+ spaces before the look, which leaves a stem-to-stem beam as an isolated straight bar -- 4 of the 11 Litolff finds, Litolff p3
#: sys0 staff5 bar2 read eighth -> quarter, ROADMAP 2.261). A barline crossing or a stem touching one arm is joined in the MIDDLE or at one
#: end, never at both ends, so the Brahms hairpins the reach was built for stay.
STEM_JOIN_MIN_SPACES = 1.2
STEM_JOIN_END_SPACES = 0.4


def stem_joins(page_ink: np.ndarray, x: int, y: int, w: int, h: int, spacing: float) -> tuple[float, float]:
    """(left, right): the longest vertical run, in spaces, that stands on the find's end columns and runs beyond its rows [y, y+h)."""
    H_, W_ = page_ink.shape[:2]
    win = max(2, int(round(STEM_JOIN_END_SPACES * spacing)))
    far = int(round(4.0 * spacing))
    out = []
    for xs in (range(max(0, x - 1), min(W_, x + win)), range(max(0, x + w - win), min(W_, x + w + 1))):
        best = 0
        for cx in xs:
            col = page_ink[:, cx] > 0
            if not col[max(0, y):min(H_, y + h)].any():
                continue
            up = 0
            yy = max(0, y) - 1
            while yy >= 0 and col[yy] and up < far:
                up += 1
                yy -= 1
            dn = 0
            yy = min(H_, y + h)
            while yy < H_ and col[yy] and dn < far:
                dn += 1
                yy += 1
            best = max(best, up + dn)
        out.append(best / float(spacing))
    return out[0], out[1]


def _line_kernel(length: int, deg: float) -> np.ndarray:
    """A one-pixel line `length` long at `deg` from horizontal, as a structuring element (every cell on the line set)."""
    import math
    t = math.radians(deg)
    hx = int(round(math.cos(t) * (length - 1) / 2.0))
    hy = int(round(math.sin(t) * (length - 1) / 2.0))
    k = np.zeros((2 * abs(hy) + 1, 2 * abs(hx) + 1), np.uint8)
    cv2.line(k, (0, abs(hy) - hy), (2 * abs(hx), abs(hy) + hy), 1, 1)
    return k


def straight_runs(ink: np.ndarray, spacing: float) -> np.ndarray:
    """The ink lying along a straight run of at least `REACH_LINE_SPACES` within `REACH_LINE_MAX_DEG` of horizontal (ROADMAP 2.254)."""
    n = max(3, int(round(REACH_LINE_SPACES * spacing)))
    out = np.zeros_like(ink)
    deg = -REACH_LINE_MAX_DEG
    while deg <= REACH_LINE_MAX_DEG + 1e-9:
        out = cv2.bitwise_or(out, cv2.morphologyEx(ink, cv2.MORPH_OPEN, _line_kernel(n, deg)))
        deg += REACH_LINE_STEP_DEG
    return out


def converges(m: dict[str, float]) -> bool:
    """A hairpin's arms meet: narrowest columns about one arm thick, the mouth several times wider (ROADMAP 2.254)."""
    return (m["closed_spaces"] <= REACH_MAX_CLOSED_SPACES
            and m["open_spaces"] >= REACH_MIN_OPEN_OVER_CLOSED * max(m["closed_spaces"], 0.05))


def _is_isolated(full_lab, full_stats, x: int, y: int, w: int, h: int) -> bool:
    """Is this candidate's FULL-PAGE component only itself?

    ⚠️ A beam is always connected to something — its stems — and a hairpin is
    connected to nothing. Measured on the whole page rather than the band,
    because the band crop severs a beam from its stems and makes it look as
    isolated as a hairpin.
    """
    label = 0
    for yy in range(y, min(y + h, full_lab.shape[0])):
        for xx in range(x, min(x + w, full_lab.shape[1]), 3):
            if full_lab[yy, xx]:
                label = int(full_lab[yy, xx])
                break
        if label:
            break
    if not label:
        return False
    _x, _y, cw, ch, _a = full_stats[label]
    return (cw * ch) / max(1.0, float(w * h)) < MAX_COMPONENT_GROWTH


def blank_point_detections(
    ink: np.ndarray, boxes: Iterable[tuple[float, float, float, float, str]],
    spacing: float,
) -> np.ndarray:
    """Erase the detections, but NOT the spans.

    ⚠️ A slur, tie or beam box is mostly the PAPER its arc crosses, so blanking
    it erases whatever stands under it — in this band, exactly the hairpins.
    `direction_text` documents the same rule and avoids the same trap.
    """
    out = ink.copy()
    for x, y, w, h, cls in boxes:
        if cls in SPAN_CLASSES or w > MAX_BLANK_WIDTH_SPACES * spacing:
            continue
        out[max(0, int(y)):int(y + h) + 1, max(0, int(x)):int(x + w) + 1] = 0
    return out


def staves_from_result(result: dict[str, Any], page_index: int = 0) -> list[dict]:
    """`staves` in this module's shape, from a transcription result."""
    out = []
    for system in result["pages"][page_index].get("systems", []):
        for staff in system.get("staves", []):
            g = staff.get("staff_geometry") or {}
            ys = g.get("line_ys_page") or []
            if len(ys) >= 5 and g.get("line_spacing_px"):
                out.append({"index": staff.get("staff_index"),
                            "top": float(min(ys)), "bottom": float(max(ys)),
                            "spacing": float(g["line_spacing_px"])})
    return sorted(out, key=lambda s: s["bottom"])


# ---------------------------------------------------------------------------
# Wiring: hairpins found on the page, attached to the cells that carry them
# ---------------------------------------------------------------------------

#: What a CV hairpin is called downstream. The same two classes the detector
#: uses, so the exporter needs no new case — `export.measure_wedges` already
#: reads them.
CLASS_FOR_KIND = {
    "crescendo": "dynamicCrescendoHairpin",
    "diminuendo": "dynamicDiminuendoHairpin",
}

#: A CV reading is not a probability, and pretending otherwise would let a
#: confidence filter somewhere downstream silently drop it. Stated once, high
#: enough to survive every threshold in the pipeline, and flagged as synthetic
#: by `detector: "cv"` on the detection itself.
CV_CONFIDENCE = 0.99


def _measure_for(staff: dict[str, Any], page_x: float) -> dict[str, Any] | None:
    """The measure of this staff whose x-range contains `page_x`.

    ⚠️ `bbox_page_px` is `(x0, y0, x1, y1)` — CORNERS, not `(x, y, w, h)`
    (`types.MeasureCell`, and every consumer in `transcribe` takes the width as
    `[2] - [0]`). This read it as a width and tested `x0 <= x <= x0 + x1`, which
    inflates every measure's right edge past the page and hands the hairpin to
    the first measure in iteration order rather than the containing one.
    Measured over the eleven scored scan pages: **41 of 59 hairpins landed in
    the wrong measure**, and on Dvorak 9 p5 all four went to m2 — a bar that
    genuinely rests — when they belong in m6 and m7, which carry 5 and 9
    noteheads.

    That is where FINDINGS.md's "the residue is the same bug a fourth time"
    came from: half of the eight hairpins that never became wedges were not lost
    by the export at all, they were filed under a resting bar by this line. The
    fixture that should have caught it could not — it put the first measure at
    x0 = 0, where `x0 + x1 == x1` and the two conventions agree.
    """
    best = None
    for meas in staff.get("measures", []):
        box = meas.get("bbox_page_px") or [0, 0, 0, 0]
        if box[0] <= page_x <= box[2]:
            return meas
        if best is None or abs(box[0] - page_x) < abs(
                (best.get("bbox_page_px") or [0])[0] - page_x):
            best = meas
    return best


def attach_to_page(page: dict[str, Any], page_ink: np.ndarray,
                   blanked_ink: np.ndarray | None = None) -> int:
    """Find the hairpins on one built page dict and add them as detections.

    Returns how many were added. A hairpin already read by the detector at the
    same place is not added twice.

    ⚠️ The hairpin is attributed to the staff whose BAND it stands in, which is
    the whole point of searching per staff — `_dedupe_cross_staff_detections`
    never sees a contest to resolve. On the engraved corpus that arbitration has
    to rescue 3 of Mahler 5's 4 hairpins from the staff below their own.
    """
    staves_meta = []
    by_index: dict[int, dict[str, Any]] = {}
    for system in page.get("systems", []):
        for staff in system.get("staves", []):
            g = staff.get("staff_geometry") or {}
            ys = g.get("line_ys_page") or []
            if len(ys) >= 5 and g.get("line_spacing_px"):
                staves_meta.append({"index": staff.get("staff_index"),
                                    "top": float(min(ys)), "bottom": float(max(ys)),
                                    "spacing": float(g["line_spacing_px"])})
                by_index[staff.get("staff_index")] = staff
    if not staves_meta:
        return 0

    added = 0
    for hp in detect_hairpins(page_ink, staves_meta, blanked_ink):
        staff = by_index.get(hp.staff_index)
        if staff is None:
            continue
        meas = _measure_for(staff, hp.x)
        if meas is None:
            continue
        box = meas.get("bbox_page_px") or [0, 0, 0, 0]
        up = float(meas.get("upscale_factor") or 1.0) or 1.0
        cls = CLASS_FOR_KIND[hp.kind]
        # Already read by the detector here? Do not double it.
        if any((d.get("class") or "") == cls
               and abs((d.get("bbox_page") or [1e9])[0] - hp.x) < hp.width
               for d in meas.get("detections", [])):
            continue
        meas.setdefault("detections", []).append({
            "class": cls,
            "category": "dynamic",
            "bbox": [int(round((hp.x - box[0]) * up)),
                     int(round((hp.y - box[1]) * up)),
                     int(round(hp.width * up)), int(round(hp.height * up))],
            "bbox_page": [hp.x, hp.y, hp.width, hp.height],
            "confidence": CV_CONFIDENCE,
            "pitch": None,
            "detector": "cv",
        })
        meas["n_detections"] = len(meas["detections"])
        added += 1
    return added


def _detection_boxes(page: dict[str, Any]) -> list[tuple[float, float, float, float, str]]:
    """Every detection on a built page dict, as a PAGE-pixel box.

    ⚠️ A DETECTION's `bbox` is canonical-cell `[x, y, w, h]` and its cell's
    `bbox_page_px` is `(x0, y0, x1, y1)` — CORNERS. Only the corner ORIGIN is
    used here, which is the half both conventions agree on; `_measure_for`
    documents what reading the far corner as a width cost.
    """
    out: list[tuple[float, float, float, float, str]] = []
    for system in page.get("systems", []):
        for staff in system.get("staves", []):
            for meas in staff.get("measures", []):
                box = meas.get("bbox_page_px") or [0, 0, 0, 0]
                up = float(meas.get("upscale_factor") or 1.0) or 1.0
                for det in meas.get("detections", []):
                    b = det.get("bbox")
                    if not b or len(b) != 4:
                        continue
                    out.append((float(box[0]) + b[0] / up,
                                float(box[1]) + b[1] / up,
                                b[2] / up, b[3] / up, det.get("class") or ""))
    return out


def read_hairpins_for_page(page: dict[str, Any], page_binary: np.ndarray) -> int:
    """The whole rung, on one built page dict: blank, search, attach.

    ⚠️ `page_binary` is the pipeline's own `types.PageImage.binary` — **0 = ink,
    255 = paper** — and the inversion to this module's ink-non-zero convention
    happens HERE rather than at the call site. Both polarities live in this
    repo, and getting one wrong does not crash: it searches the PAPER, finds
    nothing, and reports a clean zero. A silent null is the one result this
    project treats as worse than a loud failure, so the polarity is asserted
    (`_INK_FRACTION_CEILING`) instead of trusted.

    The image is the WHOLE page — not a band, not a cell, and not the
    staff-line-erased variant the other CV rungs take. All three are deliberate
    and each is measured:

      * whole page, because ISOLATION is a property of a component's full
        extent and a crop severs a beam from the stems that betray it;
      * staff lines INTACT — and this one is an exception to the rule the rest
        of the CV rungs follow, so it is argued rather than asserted.
        `remove_staff_lines` erases per CELL because for `line_detection` and
        `staff_header` the lines are NOISE. Here they are SIGNAL: they are a
        large part of what makes an attached component big, which is the whole
        content of the isolation test. Two reasons, both narrower than the
        first draft of this docstring claimed:

          1. **Calibration.** The 1.0x-against-3248x growth gap, and
             `MAX_COMPONENT_GROWTH` read off it, were measured on lines-intact
             ink. A constant keeps its meaning on the substrate it was fitted
             to and loses it on any other, whether or not the other still
             works.
          2. **Erased ink is unpredictable in exactly the way this gate is
             sensitive to.** Measured elsewhere in this repo, erasing staff
             lines before YOLO took `beam` detections 46 -> 105 on staff-line
             RESIDUE. A gate keyed on connectivity is precisely what residue
             perturbs — it manufactures the bridges the test reads.

        ⚠️ **What is NOT claimed: that erasure breaks the test.** An earlier
        draft here said the constant "no longer separates anything", and that
        overclaims. Measured on a synthetic page (a beam with two stems
        crossing a staff, an isolated hairpin below, this module's own
        `_is_isolated` arithmetic): erasure cuts the beam's growth from
        **130.7x to 13.75x** — a 9.5x collapse of the margin that still leaves
        it far above the 2.0 threshold, because the STEMS alone keep the beam
        attached. So the direction is real and the categorical claim is not
        demonstrated. ⚠️ That case is n=1 and hand-built, so it does not show
        erasure is SAFE either: **nobody has run the erased arm on a real
        page.** `probe/reproduce_gate.py` compares two ink RECIPES and both are
        lines-intact.

    Returns how many hairpins were added as detections.

    ⚠️ **A hairpin added here is not a `<wedge>` exported.** Measured end to end
    over the eleven scan rows, 2026-09-07: 56 added, 112 wedge tags exported —
    but one of those 55 pairs is DEGENERATE, a crescendo and its stop emitted
    back to back with no note between them, on Mahler 5 p3. That is export-side
    (an eventless bar taking the directions-only path while the anchor pair
    lands in the next bar), not this module's, and it is recorded here because
    this is where anyone reading a wedge count will start.
    """
    spacings = sorted(s["spacing"] for s in _staff_meta(page))
    if not spacings:
        return 0
    page_ink = (page_binary == 0).astype(np.uint8) * 255
    ink_fraction = float(np.count_nonzero(page_ink)) / max(1, page_ink.size)
    if ink_fraction > _INK_FRACTION_CEILING:
        raise ValueError(
            f"page_binary looks inverted: {ink_fraction:.2f} of the page is ink "
            f"after 0=ink inversion. Pass `PageImage.binary` (0=ink), not an "
            f"ink-non-zero mask. The densest page measured here is far under "
            f"{_INK_FRACTION_CEILING}.")
    sp_med = spacings[len(spacings) // 2]
    blanked = blank_point_detections(page_ink, _detection_boxes(page), sp_med)
    return attach_to_page(page, page_ink, blanked)


def _staff_meta(page: dict[str, Any]) -> list[dict[str, Any]]:
    """`{"index", "top", "bottom", "spacing"}` per staff of a built page dict."""
    out = []
    for system in page.get("systems", []):
        for staff in system.get("staves", []):
            g = staff.get("staff_geometry") or {}
            ys = g.get("line_ys_page") or []
            if len(ys) >= 5 and g.get("line_spacing_px"):
                out.append({"index": staff.get("staff_index"),
                            "top": float(min(ys)), "bottom": float(max(ys)),
                            "spacing": float(g["line_spacing_px"])})
    return sorted(out, key=lambda s: s["bottom"])
