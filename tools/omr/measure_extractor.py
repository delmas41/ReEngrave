"""Phase 1.3 — Barline detection and per-measure cell extraction.

Algorithm:
  1. For each system, search for vertical line segments that span (nearly)
     all staves in the system. Use a vertical-projection-profile approach
     constrained to the system's y-range.
  2. The detected vertical positions are barlines.
  3. For each (staff, measure) cell — bounded by adjacent barlines and the
     staff's vertical band (with some padding) — crop from the original
     page image, then upscale to CANONICAL canonical size.

Public surface:
    detect_barlines(page_with_staves) -> updates PageWithStaves.barlines
    extract_measures(page_with_staves, canonical_staff_span=400, max_cell_width=2048) -> list[MeasureCell]
    resegment_fused_measures(page_with_staves, cells) -> list[MeasureCell]
        Phase 1i: local re-split of cells >2x the staff's median width
        (transcribe.py's phase1_warning outliers) wherever a genuine
        internal barline can be found. Never touches normal-width cells.
"""

from __future__ import annotations

import os
from collections import Counter

import cv2
import numpy as np

from .system_grouping import _choir_grouping_enabled, gap_bridging_counts
from .types import Barline, MeasureCell, PageWithStaves, Staff


# ─── Tuning ──────────────────────────────────────────────────────────────────

# Canonical sizing for extracted measure cells. Plan calls for "as high as
# possible": ~400px staff span, ~2048px max cell width.
CANONICAL_STAFF_SPAN_PX = 400
MAX_CELL_WIDTH_PX = 2048

# Padding around a measure cell (in units of staff line spacing — so it
# scales with score size). Above the staff: ledger lines / dynamics.
# Below the staff: ledger lines / pedal markings.
#
PAD_ABOVE_STAFF_LINES = 4
PAD_BELOW_STAFF_LINES = 4

# THE PAD GROWS WHERE THE PAGE LEAVES ROOM, and never shrinks below the four
# above. Measured inter-staff gaps on the engraved fixtures, in staff spaces:
# Mahler 1.7-1.9, Beethoven 3.2-3.4, Brahms 3.5-8.7. So four already reaches
# through both of Mahler's neighbours — and it must, because a stem is about
# 3.5 spaces and a cell cut to Mahler's 1.7-space gap loses its stems and
# beams: measured, that alone took Mahler's duration rate 0.864 -> 0.455.
#
# What the extra room buys is the case this exists for. Brahms's Violin 1 plays
# up to B6, five spaces above its own top line, and LilyPond opened a 7.8-space
# gap above that staff to fit exactly those notes. At a flat four the cell
# stopped short of them, they fell only into the TIMPANI's cell, and they
# exported as `Ab1` on a timpani while Violin 1's bars 3 and 4 came out empty.
#
# ALL OR NOTHING, never a marginal in-between. Cell height is coupled to
# `OMR_IMGSZ` — a taller cell letterboxes the staff into fewer pixels — so a
# small change in it moves DETECTIONS, not just the crop. Measured: growing the
# authored `ensemble` fixture's pad from 4.0 to 4.6 spaces, because its staves
# happen to sit 5.1 apart, cost it three notes of 45 for no gain. So the pad is
# four, or six where there is unambiguously room for six, and nothing between.
PAD_MAX_STAFF_LINES = 6

# How close a grown cell may come to the NEIGHBOURING staff's nearest line.
# Half a space clears a printed line and its wander at every DPI measured here.
CELL_NEIGHBOUR_CLEARANCE_SPACES = 0.5

# Barline detection — morphological approach. A barline is a vertical
# ink stripe that:
#   - covers at least BARLINE_MIN_HEIGHT_FRAC × staff_span
#   - is thinner than BARLINE_MAX_WIDTH_LINESPACINGS × line spacing
# This filters out note stems (too short), beams (wrong orientation), and
# accidentals/chord clusters (too wide).
BARLINE_MIN_HEIGHT_FRAC = 0.80
# Investigated bumping this 0.80 → 0.85 → 0.95 to fix Beethoven 5
# orchestral over-counting:
#   0.80 (this default): Bach 3.70, Beethoven 98 measures + 18 wide outliers
#   0.85: Bach 3.70 (no change), Beethoven 162 measures (over-segmented)
#   0.95: Bach 3.99 (slight improvement), Beethoven 218 measures (worse over-seg)
# Higher thresholds fragment Beethoven into too many measures because the
# real barlines on the orchestral score don't always span the full staff
# (they sometimes show as section breaks between bracketed groups). A
# proper fix needs cross-staff-system connectivity analysis, not a single
# threshold. Sticking with 0.80 for now and using the `phase1_warning`
# flag on outlier-wide cells (Phase 4i) to identify the problematic
# measures downstream.
BARLINE_MAX_WIDTH_LINESPACINGS = 0.7  # stems are typically ~0.3 line-spacing wide
BARLINE_MIN_DISTANCE_PX = 60      # neighbouring barlines must be ≥60px apart
# ROADMAP 2.47. How close a candidate's own top/bottom must land to the
# staff band's actual top/bottom edge to count as "spans the staff" in
# `_dedup_barline_candidates(prefer="spanning")` — a real barline is drawn
# to the line, not a fraction short of it; a few px covers anti-aliasing
# and line thickness without admitting a stem that merely runs long.
SPAN_TOUCH_TOLERANCE_PX = 6

# How much of the weakest band of a column must be ink before it counts as
# spanning the system (`_spans_system`). Measured over four braced piano systems
# of WTC I: every real interior barline 1.00, every stem 0.52 or below. The gap
# is wide enough that this is a description, not a tuned threshold.
SPAN_MIN_INK = 0.9

# ROADMAP 2.3b. In the "votes are the whole of the evidence" branch
# (`barlines_cross_gaps=False`) NOTHING but the bare vote count guards a
# column, unlike prongs A/B which also require connectivity — an asymmetry,
# since the branch with LESS evidence used the SAME floor as the branch
# with more. Diagnosed on `benchmarks/omr-staged-engraved-2026-09/`
# (ROADMAP 2.3a): a coincidental cross-staff alignment of REST ink (every
# part resting on the same beat, the failure mode this file's own Prong-A
# comment already names for chord STEMS) cleared `min_votes` at 10 of 18
# votes on a system whose nine OTHER accepted columns — the system's own
# real barlines — carry 13-18 votes each (median 18). A candidate whose
# vote count is an outlier against this SAME system's own trusted columns
# is treated as a coincidence, not a barline: floor is
# `ceil(VOTE_REGULARITY_FRACTION * median(votes of this system's OTHER
# vote-passed columns))`, applied ONLY when there are enough columns
# (`VOTE_REGULARITY_MIN_SAMPLE`) to make a median mean anything.
# `0.65` sits strictly between the false column's own ratio to that median
# (10/18 = 0.556) and the weakest REAL barline's (13/18 = 0.722) on the
# fixture this exists to fix — margin on both sides, not a boundary case.
# Self-calibrating per system, not a second global vote-count constant: a
# system whose real barlines are UNIFORMLY sparse (Bolero-style, the reason
# `min_votes` itself tops out at 50%) keeps every one of them near this
# system's own median, so this floor does not re-litigate `min_votes` — it
# only catches a column that disagrees with what THIS system's own strong
# majority already established. Not yet measured against a real scan for
# a false negative (a genuinely sparse system where the median itself is
# thin and one further-thin real barline would be culled) — see
# `benchmarks/omr-staged-engraved-2026-09/FINDINGS.md` §14 (ROADMAP 2.3b).
VOTE_REGULARITY_FRACTION = 0.65
VOTE_REGULARITY_MIN_SAMPLE = 4

# ROADMAP 2.446 (flag `OMR_ONE_SIGN_ONE_BARLINE`, default ON; STAGED only). A double barline or a repeat sign is two strokes side by side with no
# room for a note between them, and it is ONE barline. Measured on both acceptance movements (`benchmarks/a-bar-is-a-printed-bar-2026-12/`):
# the two strokes of every double barline / repeat sign stand 0.38-0.76 staff spaces apart centre to centre; a barline and the stem of the
# note right after it 0.95-1.43 sp (Litolff p9 s0, p13 s0; Brahms p5 s1); the narrowest real bar 4.13 sp (Litolff), 6.87 sp (Brahms). The
# number stands beside the rule: closer together than a barline and the first note after it.
ONE_SIGN_MAX_SP = 0.85
# Paper between the strokes: the clearest column between them (staff lines aside) is mostly paper. Every real sign on both plates: at most
# 0.33 of it ink (scan grain between strokes ~5 px apart). The other side -- a mark printed between two strokes closer than a staff space --
# occurs on neither plate (ours: the half-way point, NOT CONFIRMED by a judged mark).
ONE_SIGN_BLANK_INK_SHARE = 0.5
# Where a staff line meets a barline its ink spreads; the line's rows are widened this far each way (staff spaces).
ONE_SIGN_LINE_SPREAD_SP = 0.15


# ─── Deletion census ─────────────────────────────────────────────────────────
#
# This file discards candidate barlines and measure cells at a dozen places
# and, until 2026-09-06, recorded that at none of them. `_bump` writes into
# `PageWithStaves.deletion_counts`; it is DIAGNOSTIC ONLY — nothing here or
# downstream branches on a count — and `counts=None` (the default on every
# helper that takes it, which is what a direct call from a test or another
# module gets) makes it a no-op, so no behaviour depends on opting in.


def _bump(counts: dict[str, int] | None, key: str, n: int = 1) -> None:
    if counts is not None and n:
        counts[key] = counts.get(key, 0) + n


# ─── Counter ownership ───────────────────────────────────────────────────────
#
# Each of the three entry points below REBUILDS a list on every call —
# `detect_barlines` resets `pws.barlines`, `extract_measures` returns a fresh
# cell list, `resegment_fused_measures` returns a fresh one from the cells it
# was given — so each must reset its own counters with it. Otherwise a second
# call doubles every figure while the list it describes starts over, and **a
# count that disagrees with the list it describes is worse than no count**.
#
# ⚠️ Re-entrancy here is DESIGNED, not hypothetical: `extract_measures` calls
# `detect_barlines` whenever `pws.barlines` is empty, and a caller is free to
# re-extract a page. Measured before this guard existed: two `extract_measures`
# calls on one page took `n_barlines_dropped_at_system_edge` 2 -> 4 while the
# cell list stayed at 147.
#
# ⚠️ The three sets must be DISJOINT, or one owner's reset would erase a figure
# the other had already filled. That is why `_build_measure_cell` takes its key
# from its caller rather than naming one itself: it is shared by two owners.
# `test_phase1_deletion_counters.py` derives every `_bump` key in this module
# from the SOURCE and fails on any key that is in no set, in two sets, or in a
# set but never written — so a counter added below with no owner cannot ship.
_DETECT_BARLINES_COUNTER_KEYS = frozenset({
    "n_one_line_staves_excluded_from_barline_vote",
    "n_barline_components_dropped_too_short",
    "n_barline_components_dropped_too_wide",
    "n_barline_components_dropped_not_skinny",
    "n_barline_candidates_dropped_too_close_on_staff",
    "n_barline_clusters_rejected_no_prong",
    "n_barlines_dropped_close_outlier",
    "n_barline_clusters_rejected_vote_outlier",
    "n_barline_columns_through_ink",
    "n_barline_columns_reinforced_staves",
    "n_barline_columns_added_missed",
    "n_barline_columns_rejected_no_through_ink",
    "n_barline_columns_abstained",
    "n_barline_strokes_joined_one_sign",
    "n_barline_columns_broken_for_a_word",
    "n_barline_columns_broken_near_miss",
    "n_barline_columns_stems_beside_a_barline",
    "n_barline_columns_close_pair_unsettled",
    "n_barline_columns_broken_beside_a_barline",
    "n_barline_columns_broken_unsettled",
})
_EXTRACT_MEASURES_COUNTER_KEYS = frozenset({
    "n_one_line_staves_excluded_from_cells",
    "n_barlines_dropped_at_system_edge",
    "n_measure_tails_absorbed",
    "n_measure_cells_dropped_too_narrow",
    "n_line_starts_moved_to_opening_rule",
})
_RESEGMENT_COUNTER_KEYS = frozenset({
    "n_wide_cells_unsplit_no_barline_ink",
    "n_wide_cells_split_rejected_piece_width",
    "n_steered_splits_rejected_no_barline_ink",
    "n_steered_splits_rejected_would_overshoot",
    "n_steered_splits_rejected_sliver_piece",
    "n_resegment_cells_dropped_too_narrow",
})


def _reset_counters(counts: dict[str, int], owned: frozenset[str]) -> None:
    """Clear this owner's keys before it rebuilds the list they describe."""
    for key in owned & counts.keys():
        del counts[key]


# ─── Barline detection ───────────────────────────────────────────────────────


def _detect_barlines_in_window(
    bin_img: np.ndarray,
    staff: Staff,
    x0: int,
    x1: int,
    min_height_frac: float = BARLINE_MIN_HEIGHT_FRAC,
    *,
    prefer: str = "leftmost",
    counts: dict[str, int] | None = None,
) -> list[int]:
    """Find columns in [x0, x1) where this staff has a vertical barline,
    using morphological vertical opening + connected-component shape
    filtering. Same geometric test as the old `_detect_barlines_per_staff`
    (height / width / aspect ratio), factored out so the x-window and the
    height threshold are both parameters instead of always being the
    staff's full span + the global BARLINE_MIN_HEIGHT_FRAC.

    Two callers:
      - `_detect_barlines_per_staff` (global pass): window = staff's full
        x-span, threshold = BARLINE_MIN_HEIGHT_FRAC. Behavior-identical to
        the pre-refactor implementation.
      - `_find_internal_barline_candidates` (local re-segmentation of
        already-flagged fused cells, see resegment_fused_measures): window
        = one flagged cell, threshold = a more lenient
        RESEGMENT_MIN_HEIGHT_FRAC. Only ever invoked inside a cell
        transcribe.py already flagged as a >2x-median-width outlier, so
        relaxing the threshold there cannot reproduce the global
        over-segmentation regression documented above (raising
        BARLINE_MIN_HEIGHT_FRAC globally 0.80->0.95 blew Beethoven from
        98->218 measures).

    A barline is a vertical ink stripe with these geometric properties:
      - height ≥ min_height_frac × staff span
      - width < ~0.7 × line spacing
      - aspect ratio (h/w) >> 1
    """
    h, w = bin_img.shape
    y0, y1 = staff.top_y, staff.bottom_y + 1
    if y1 <= y0:
        return []
    x0 = max(0, x0)
    x1 = min(w, x1)
    if x1 <= x0:
        return []
    band = bin_img[y0:y1, x0:x1]
    if band.size == 0:
        return []

    staff_span = y1 - y0
    spacing = max(1.0, staff.line_spacing_px)
    min_height = int(staff_span * min_height_frac)
    max_width = max(2, int(spacing * BARLINE_MAX_WIDTH_LINESPACINGS))

    ink = cv2.bitwise_not(band)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, min_height))
    vertical = cv2.morphologyEx(ink, cv2.MORPH_OPEN, kernel)

    n_labels, labels, stats, _ = cv2.connectedComponentsWithStats(vertical, connectivity=8)
    band_height = band.shape[0]
    found: list[tuple[int, int, int, int]] = []  # (x_centre, height, top_gap, bottom_gap)
    for i in range(1, n_labels):
        x_l, y_l, w_l, h_l, area = stats[i]
        # Three independent shape rejections, counted apart because they are
        # three different mistakes: a real barline read as too short means the
        # height gate is wrong for this print, too wide means the ink bled,
        # not skinny means it merged with something.
        if h_l < min_height:
            _bump(counts, "n_barline_components_dropped_too_short")
            continue
        if w_l > max_width:
            _bump(counts, "n_barline_components_dropped_too_wide")
            continue           # too wide — accidental or chord
        if h_l / max(w_l, 1) < 8.0:
            _bump(counts, "n_barline_components_dropped_not_skinny")
            continue           # not skinny enough
        x_center = x0 + x_l + w_l // 2
        top_gap = int(y_l)
        bottom_gap = int(band_height - (y_l + h_l))
        found.append((int(x_center), int(h_l), top_gap, bottom_gap))
    found.sort()
    return _dedup_barline_candidates(found, prefer=prefer, counts=counts)


def _dedup_barline_candidates(
    found: list[tuple[int, int]],
    *,
    prefer: str = "leftmost",
    counts: dict[str, int] | None = None,
) -> list[int]:
    """Thin a staff's barline candidates to one per `BARLINE_MIN_DISTANCE_PX`.

    Two columns closer together than a bar can be are not two barlines, so one
    of them goes. WHICH one matters more than it looks.

    `prefer="leftmost"` is the original rule and is what the whole-page pass
    keeps: it is cheap, and over a full staff the surviving candidates are
    thinned consistently.

    `prefer="tallest"` exists because the leftmost rule loses a real barline to
    a note stem. Measured on Beethoven 5 p.2 system 0: the final beat before
    the barline at x~1710 carries a full-height stem 27-35px to its LEFT on
    four of the six staves that see the barline, and that stem independently
    clears every filter the barline clears (81-100% of staff span against the
    barline's 98-100%). Keeping the leftmost throws the barline away and keeps
    the stem, so only 2 of 6 real votes reach the caller's vote gate, one short
    of its floor. Height is the discriminator the shape test already computes
    and then discards: a barline spans the staff, a stem usually stops short.
    Used only by the LOCAL resegmentation of an already-flagged fused cell
    (`_find_internal_barline_candidates`), where a competing stem is the norm.

    `prefer="spanning"` (ROADMAP 2.47, ⚠️ the global per-staff pass's own
    default since 2026-09-30) is `tallest` narrowed by a control `tallest`
    alone fails: a stem can be the TALLER of two candidates yet not be the
    barline (measured on Litolff p2 system 0, x~870: the real barline is
    59px against a 52px stem only 35px to its left — tallest happens to pick
    right there, but a stem that runs long past its notehead, into ledger
    territory, can exceed a genuine barline's own height while touching
    neither the staff's top line nor its bottom line). A barline is drawn
    FROM the top line TO the bottom line; a stem is anchored at one end only.
    So: among the group, candidates whose `top_gap` and `bottom_gap` (the
    pixels left over before actually reaching the band's own top/bottom edge
    — anti-aliasing and line thickness mean a real barline is not exactly 0,
    not a fixed fraction of a different staff's spacing) are each at most
    `SPAN_TOUCH_TOLERANCE_PX` are "spanning"; among those, the tallest wins,
    ties broken by the smaller total gap then leftmost. **If no candidate in
    the group spans both ends, this falls back to `leftmost` for that group
    only** — spanning is a narrower claim than tallest and must not invent a
    winner tallest wouldn't have needed to.

    The window is ANCHORED on the candidate that opens it rather than sliding
    with each one kept. A sliding anchor lets a dense stem-and-ornament region
    chain transitively into one wide group whose representative is a mean, not
    a barline — measured as x=1697 against a true x~1707-1711, and a silently
    wrong candidate is worse than the empty result it replaces.
    """
    out: list[int] = []
    i = 0
    while i < len(found):
        j = i
        while (j + 1 < len(found)
               and found[j + 1][0] - found[i][0] < BARLINE_MIN_DISTANCE_PX):
            j += 1
        group = found[i:j + 1]
        # ⚠️ The site that loses a real barline to a note stem — the whole
        # reason `prefer="tallest"`/`prefer="spanning"` exist. A high count
        # here on a page whose bar count came out short is the first place
        # to look.
        _bump(counts, "n_barline_candidates_dropped_too_close_on_staff",
              len(group) - 1)
        if prefer == "tallest":
            out.append(max(group, key=lambda c: (c[1], -c[0]))[0])
        elif prefer == "spanning":
            spanning = [c for c in group
                        if c[2] <= SPAN_TOUCH_TOLERANCE_PX
                        and c[3] <= SPAN_TOUCH_TOLERANCE_PX]
            if spanning:
                out.append(min(
                    spanning,
                    key=lambda c: (-c[1], c[2] + c[3], c[0]),
                )[0])
            else:
                out.append(group[0][0])  # no candidate spans — fall back
        else:
            out.append(group[0][0])
        i = j + 1
    return out


def _detect_barlines_per_staff(
    bin_img: np.ndarray, staff: Staff, *, counts: dict[str, int] | None = None,
) -> list[int]:
    """Find columns where this single staff has a vertical barline (global
    pass — full staff x-span, global BARLINE_MIN_HEIGHT_FRAC threshold).

    NOTE: A notehead-attachment rejection step was tried (commit history
    in this file) but it was too easily fooled by ink near barlines that
    isn't actually attached to them. Over-detection on very dense
    orchestral pages is handled at the system level via gap-bipartition
    outlier rejection (see _drop_close_outliers).

    ROADMAP 2.47 (2026-09-30, scoped A/B, Sean's authorization): was
    `prefer="leftmost"` (the implicit default), now `"spanning"` — see
    `_dedup_barline_candidates` for why. Confirmed case: Litolff 984073
    p2 system 0, x~870 — a real barline 0-6px short of each staff's own
    top/bottom line, discarded in favour of a note stem ~35px to its left
    on 9 of 11 staves because the stem is also tall enough to clear the
    shape gate and sits first (leftmost).
    """
    return _detect_barlines_in_window(
        bin_img, staff, staff.x_start, staff.x_end + 1, BARLINE_MIN_HEIGHT_FRAC,
        prefer="spanning", counts=counts,
    )


def _barline_x_at(
    x_by_staff: dict[int, int] | None, staves: list[Staff], y: float, fallback: int
) -> int:
    """Where this barline is expected to cross height `y`.

    A barline is a straight line across the system. On a flat scan it is also a
    VERTICAL one, and everything here used to assume the two are the same thing.
    They are not: on the IMSLP Beethoven 5 the paper is warped, and one barline's
    x drifts monotonically by up to 40 px between the top staff and the bottom —
    more than three times the clustering tolerance. A probe dropped straight down
    from the top of the line lands beside it by the third gap.

    So the line is fitted to the staves that actually observed it and evaluated
    at `y`. Fewer than two observations leaves nothing to fit a slope to, and the
    caller's single column stands.

    The fit is Theil-Sen — the median of the pairwise slopes — and not least
    squares, because some of the observations are not the barline. A note stem
    that happens to sit near the column joins the cluster and votes for it, and
    two such among nine dragged the fitted line far enough off that a real
    barline still scored 0.36 with the slope modelled. The median ignores them.
    """
    if not x_by_staff or len(x_by_staff) < 2:
        return fallback
    centres = {s.staff_index: (s.top_y + s.bottom_y) / 2.0 for s in staves}
    points = [(centres[i], float(x)) for i, x in x_by_staff.items() if i in centres]
    if len(points) < 2:
        return fallback
    slopes = [
        (x_b - x_a) / (y_b - y_a)
        for i, (y_a, x_a) in enumerate(points)
        for (y_b, x_b) in points[i + 1:]
        if abs(y_b - y_a) >= 1.0
    ]
    if not slopes:
        return fallback
    slope = float(np.median(slopes))
    intercept = float(np.median([x - slope * y_i for y_i, x in points]))
    return int(round(slope * y + intercept))


def _spans_system(
    bin_img: np.ndarray,
    staves: list[Staff],
    x_col: int,
    *,
    x_by_staff: dict[int, int] | None = None,
    bands: int = 8,
    half_width: int = 4,
) -> float:
    """Ink fraction of the WEAKEST band of a column drawn down the whole system.

    Stricter than `_intersystem_connectivity`, which asks only whether the gaps
    between staves are inked. A long stem in a fugue can cross a gap — WTC I
    page 6 has one at x=3018 that scores 1.00 connectivity and is not a barline
    — but nothing except a barline is inked from the top of the top staff to the
    bottom of the bottom one. Measured over four braced piano systems of WTC I:
    every real interior barline 1.00, every stem and every false candidate 0.52
    or below. Not a threshold that needs tuning.

    The band-by-band minimum is what makes it a SPAN test rather than a coverage
    one: a column half-inked over its whole length would average the same as a
    barline broken in the middle, and only one of those is a barline. Each band
    is probed at the x the line is expected to cross it, so a leaning barline
    still reads as continuous.
    """
    ordered = sorted(staves, key=lambda s: s.top_y)
    top, bottom = ordered[0].top_y, ordered[-1].bottom_y
    if bottom <= top:
        return 0.0
    height, width = bin_img.shape
    step = (bottom - top) / float(bands)
    weakest = 1.0
    for i in range(bands):
        y0 = max(0, int(round(top + i * step)))
        y1 = min(height, int(round(top + (i + 1) * step)))
        if y1 <= y0:
            continue
        x_here = _barline_x_at(x_by_staff, staves, (y0 + y1) / 2.0, x_col)
        x0 = max(0, x_here - half_width)
        x1 = min(width, x_here + half_width + 1)
        if x1 <= x0:
            return 0.0
        strip = bin_img[y0:y1, x0:x1] < 128
        if strip.size == 0:
            return 0.0
        weakest = min(weakest, float(strip.mean(axis=0).max()))
    return weakest


def _intersystem_connectivity(
    bin_img: np.ndarray,
    staves: list[Staff],
    x_col: int,
    x_tolerance: int = 5,
    *,
    x_by_staff: dict[int, int] | None = None,
    gap_indices: list[int] | None = None,
) -> float:
    """Fraction of inter-staff gaps in this system that have continuous
    ink where this barline runs (within ±`x_tolerance` px).

    `x_by_staff` gives the x each staff observed the line at; with it the probe
    follows the line's slope rather than dropping a vertical column. Without it
    the behaviour is the old vertical probe.

    A real barline is drawn THROUGH the whitespace between staves — it
    connects the top staff to the bottom staff visually. A false-positive
    stem only exists within a single staff and has no ink in the gaps
    between staves. This is a strong discriminator on orchestral pages.

    Diagnostic data from `tools.omr._phase1_diagnostic` on Bach,
    Beethoven 5 p14, and Ravel Boléro p9:
      - On Bach (2-staff piano): perfect separation — accepted barlines
        have connectivity 1.0, rejected have 0.0.
      - On Beethoven multi-staff systems: 2 currently-accepted columns
        with 8-9/11 votes had connectivity 0.1-0.3 (stem-aligned chord
        columns — NOT real barlines). 6 currently-rejected columns had
        votes 3-6 of 5-11 staves but connectivity 0.8-1.0 (real
        barlines that the strict vote rule was missing).
      - On Ravel: 1 rescue (6/8 votes, 0.71 conn); current rule was
        already clean.

    For single-staff systems (no inter-staff gaps) returns 1.0 so the
    connectivity gate never rejects them.

    `gap_indices` (ROADMAP 2.3b) restricts which of the `len(ordered) - 1`
    gaps are examined — passed by `detect_barlines` as
    `_within_group_gap_indices`'s answer, the gaps that lie WITHIN one
    bracket GROUP (`Staff.group_index`) on a system that shows a genuine
    PARTIAL split (some gaps within a group, some between). `None` (the
    default, and the only value any caller outside `detect_barlines` ever
    passes) examines every gap and returns EXACTLY what this function
    always returned — no existing caller's numbers move. With a restriction,
    the denominator is `len(gap_indices)`, not `len(ordered) - 1`, so the
    number answers "of the gaps a real barline in THIS system's engraving
    convention could be expected to bridge, how many did this column
    bridge" rather than "of every gap including the ones between families
    that no real barline here ever bridges either."
    """
    if len(staves) < 2:
        return 1.0
    ordered = sorted(staves, key=lambda s: s.top_y)
    n_gaps = len(ordered) - 1
    considered = range(n_gaps) if gap_indices is None else gap_indices
    denom = n_gaps if gap_indices is None else len(gap_indices)
    if denom <= 0:
        return 1.0
    n_connected = 0
    h, w = bin_img.shape
    for i in considered:
        gap_top = ordered[i].bottom_y + 1
        gap_bot = ordered[i + 1].top_y
        if gap_bot <= gap_top:
            n_connected += 1  # adjacent staves, no actual gap
            continue
        x_here = _barline_x_at(
            x_by_staff, staves, (gap_top + gap_bot) / 2.0, x_col
        )
        x0 = max(0, x_here - x_tolerance)
        x1 = min(w, x_here + x_tolerance + 1)
        gap_top_c = max(0, gap_top)
        gap_bot_c = min(h, gap_bot)
        if gap_top_c >= gap_bot_c or x0 >= x1:
            continue
        gap_strip = bin_img[gap_top_c:gap_bot_c, x0:x1]
        if gap_strip.size == 0:
            continue
        # Binarized convention: 0 = ink, 255 = paper.
        col_ink_fraction = (gap_strip < 128).mean(axis=0)
        if col_ink_fraction.max() > 0.5:
            n_connected += 1
    return n_connected / denom


def _within_group_gap_indices(ordered: list[Staff]) -> list[int] | None:
    """Gap indices (0-based, `ordered[i]`/`ordered[i + 1]`) where the two
    staves share a bracket GROUP (`Staff.group_index`, from
    `system_grouping._assign_groups`) — the gaps a real barline is drawn
    through under the convention this function assumes (see below).

    Returns `None` — "do not restrict; examine every gap, exactly as
    `detect_barlines` always has" — for both cases that must never see a
    different denominator than today's code: every staff its own group (no
    bracket structure detected at all — the true-open-score signature) and
    every staff the SAME group (nothing to exclude, restricting would be a
    no-op that costs a call). Only a genuine PARTIAL split — some gaps
    within a group, some between — returns a proper, non-empty, non-full
    subset.

    ⚠️ CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED WITH SEAN
    (2026-09-29, relayed by the coordinator, not asked directly): *a
    barline in a full score is drawn through each bracket GROUP /
    instrument family, broken between groups; a column of aligned stems or
    rests never bridges the gap between two staves.* FALSIFIED, in part, on
    the very fixture ROADMAP 2.3a diagnosed
    (`benchmarks/omr-staged-engraved-2026-09/`): `_assign_groups` finds NO
    split at all on that 18-staff system (uniform `group_index`, matching
    this repo's own prior finding that engraved/Verovio-and-LilyPond pages
    can make `_assign_groups`' relative-bridging threshold see nothing to
    split on — the same fact `detect_barlines`' cue-C comment names as
    "FALSIFIED on the engraved benchmark... their uniformly-low bridging
    counts"), and — measured directly, not inferred — the two GENUINE
    barlines either side of that fixture's false one score connectivity
    0.0 on literally every one of the system's 17 gaps, INCLUDING the one
    between its own two Flute staves (same bracket, adjacent, no blank
    space between them at all). So this function returns `None` there too,
    correctly declining to manufacture a distinction the ink does not
    support — see `VOTE_REGULARITY_FRACTION` for the mechanism that
    actually repairs that fixture's false barline.

    This function is deliberately NOT `_is_grouped_system` (used by cue C,
    `OMR_CHOIR_GROUPING`) reused, and deliberately does not gate on
    `_window_blind_systems`'s page-wide blind-gap test either — cue C uses
    those two, TOGETHER, to decide whether to trust `group_index` enough to
    FLIP a system's open-score verdict, precisely because `group_index`
    ALONE was measured to manufacture groups out of jitter and cost nine
    engraved works their real barlines (the comment above the cue C call
    site). This function never flips that verdict — `detect_barlines`
    computes the SYSTEM-level `barlines_cross_gaps` test on the unrestricted
    gap set, unchanged, exactly as before this roadmap item; only once that
    untouched test has ALREADY decided a system's connectivity is worth
    trusting does a genuine partial group split get to say which of its
    gaps a real barline could be expected to cross. A jitter-manufactured
    split on a system connectivity already correctly distrusts therefore
    changes nothing: `barlines_cross_gaps` stays False and this function's
    answer is never consulted.
    """
    n_gaps = len(ordered) - 1
    if n_gaps <= 0:
        return None
    gaps = [i for i in range(n_gaps)
            if ordered[i].group_index == ordered[i + 1].group_index]
    if not gaps or len(gaps) == n_gaps:
        return None
    return gaps


def _window_blind_systems(bin_img: np.ndarray, staves: list[Staff]) -> set[int]:
    """System indices containing an internal gap that NO in-window column
    crosses (`gap_bridging_counts` == 0) — cue C's second required condition.

    Such a gap can only be inside a system when something OUTSIDE the wide
    scan window holds the system together (the pair-local left-edge complex
    cue B reads): the choir-barred signature. A true open score never shows
    one — its systemic start barline touches every gap a little, which is
    exactly the ink that grouped its staves as one system in the first place.

    ⚠️ Computed over the WHOLE PAGE's staves, exactly as `assign_systems`
    computed it, and not per system: `gap_bridging_counts` derives its scan
    window from the staves it is given, so a per-system call anchors on the
    system's OWN median x_start — the local window that can see the left-edge
    complex — and the blind gap stops being blind. The question cue C asks is
    about what the GROUPING's window saw, so it must be asked in the
    grouping's frame.
    """
    ordered = sorted(staves, key=lambda s: s.top_y)
    if len(ordered) < 2:
        return set()
    counts = gap_bridging_counts(bin_img, ordered)
    return {
        ordered[i].system_index
        for i, n in enumerate(counts)
        if n == 0 and ordered[i].system_index == ordered[i + 1].system_index
    }


def _is_grouped_system(staves: list[Staff]) -> bool:
    """Does this system carry bracket-group structure — two or more groups,
    with at least half its staves in multi-staff groups?

    `group_index` is set by `system_grouping._assign_groups` from relative
    bridging, so it is non-trivial only where cross-staff ink (bracket,
    barlines) crosses some gaps much more than others; a page grouped by the
    gap-size fallback leaves every staff at the default 0 and reads False
    here. Used by cue C (`OMR_CHOIR_GROUPING`) to keep a grouped ensemble
    system out of open-score mode — see the comment at the call site.
    """
    sizes = Counter(s.group_index for s in staves)
    if len(sizes) < 2:
        return False
    in_multi = sum(n for n in sizes.values() if n >= 2)
    return in_multi * 2 >= len(staves)


def detect_barlines(pws: PageWithStaves) -> PageWithStaves:
    """Detect barlines via per-staff scanning + system-level voting.

    A column counts as a system barline if it shows up as a barline on
    AT LEAST half of the staves in the system (with a small x-tolerance
    to handle slight skew). Per-staff detection avoids the orchestral
    failure mode where whitespace between sections dilutes the ink
    fraction over the full system height.

    ⚠️ **Every accepted column carries its evidence onto its `Barline`**
    (2026-09-06) — vote count and threshold, connectivity, span ink, which
    acceptance prong fired, and the system's open-score verdict. It used to
    be computed here and thrown away at the constructor, leaving
    `_drop_close_outliers` and `resegment_fused_measures` to re-decide with a
    bare integer. **Recording only.** No branch in this function or any
    consumer reads the new fields; every number stamped is one the acceptance
    rules had already computed, so this costs no extra image work and can
    change no verdict. See the `Barline` docstring for the per-field
    consumers this makes possible.
    """
    bin_img = pws.page.binary

    # Cue C's second condition, asked once in the page frame (see
    # `_window_blind_systems`): which systems hold a gap the grouping's own
    # window saw nothing cross?
    blind_systems = (_window_blind_systems(bin_img, pws.staves)
                     if _choir_grouping_enabled() else set())

    # Group staves by system. One-line percussion staves are left out of the
    # vote on purpose: the vote is a fraction of the staves in the system, and
    # a staff two spaces tall answers "there is a barline here" for any stem
    # that crosses it, so it would both add noise and move the denominator for
    # every real staff. Their own barlines come from the system they sit in.
    systems: dict[int, list[Staff]] = {}
    n_one_line_excluded = 0
    for s in pws.staves:
        if len(s.line_ys) >= 5:
            systems.setdefault(s.system_index, []).append(s)
        else:
            n_one_line_excluded += 1

    pws.barlines = []
    # This function is re-runnable (`extract_measures` calls it when
    # `pws.barlines` is empty), and it resets `pws.barlines`; its counters are
    # reset with them, or a second call would double every figure. Keys owned
    # by `detect_staves` are left alone.
    counts = pws.deletion_counts
    _reset_counters(counts, _DETECT_BARLINES_COUNTER_KEYS)
    # Deliberate (a two-space staff answers "barline here" for any stem that
    # crosses it, and would move the vote's denominator for every real staff),
    # and counted so "this page has percussion" is legible without re-deriving
    # it from the staff list.
    _bump(counts, "n_one_line_staves_excluded_from_barline_vote",
          n_one_line_excluded)
    x_tolerance = 12  # px: barlines on different staves may not align exactly

    for sys_idx, staves in systems.items():
        # Gather candidate x positions across all staves, keeping WHICH staff
        # saw each one: that is what lets the connectivity probe follow a
        # barline that leans (see `_barline_x_at`).
        observations: list[tuple[int, int]] = []
        for staff in staves:
            for x in _detect_barlines_per_staff(bin_img, staff, counts=counts):
                observations.append((x, staff.staff_index))
        if not observations:
            continue
        observations.sort()

        # Cluster close x's together (within x_tolerance) and count how many
        # staves in the system voted for each cluster.
        clusters: list[list[int]] = []
        cluster_obs: list[list[tuple[int, int]]] = []
        for x, staff_index in observations:
            if clusters and x - clusters[-1][-1] <= x_tolerance:
                clusters[-1].append(x)
                cluster_obs[-1].append((x, staff_index))
            else:
                clusters.append([x])
                cluster_obs.append([(x, staff_index)])

        def _x_by_staff(index: int) -> dict[int, int]:
            """One x per staff for this cluster, nearest the cluster's mean
            where a staff fired twice."""
            members = cluster_obs[index]
            mean = sum(x for x, _ in members) / len(members)
            best: dict[int, int] = {}
            for x, staff_index in members:
                if staff_index not in best or abs(x - mean) < abs(best[staff_index] - mean):
                    best[staff_index] = x
            return best

        n_staves = len(staves)
        # Vote threshold: real barlines are drawn across the SYSTEM but
        # not necessarily detected on every staff (orchestral pages often
        # have sparse staves where the barline is faint or implicit; the
        # snare drum staff in particular has many false-positive stems
        # that fire as barlines on that one staff). Tiered rule:
        #   - ≤2 staves: both must agree
        #   - ≤4 staves: tolerate 1 miss
        #   - ≤8 staves: 75% of staves (still strict)
        #   - >8 staves (large orchestral systems): just 50%
        #                                            (with a min of 4 votes
        #                                            so we don't get noise)
        # The previous rule (max(n_staves-1, 80%)) effectively required
        # ALL-BUT-ONE staves to agree even at 32-staff orchestral systems,
        # which missed real barlines on Bolero where only 10/16 staves
        # had a clear barline at each measure boundary.
        if n_staves <= 2:
            min_votes = n_staves
        elif n_staves <= 4:
            min_votes = n_staves - 1
        elif n_staves <= 8:
            # Strict threshold for small-to-medium systems where stems
            # don't usually align across most staves.
            min_votes = max(n_staves - 1, int(round(0.80 * n_staves)))
        elif n_staves <= 12:
            min_votes = int(round(0.65 * n_staves))
        else:
            # Very large orchestral systems (>12 staves): real barlines
            # often only show on a subset of staves (sparse instruments
            # or doubled lines). 50% catches Bolero-style sparseness.
            min_votes = max(5, int(round(0.50 * n_staves)))

        y_top = min(s.top_y for s in staves)
        y_bot = max(s.bottom_y for s in staves)
        # Acceptance rule. On 1-2 staff systems (piano, duet, lead sheet)
        # the vote rule is enough — the diagnostic showed perfect
        # separation, no false positives or missed barlines.
        # On 3+ staff systems (orchestral) two failure modes appear:
        #   (a) Chord stems align across staves at a non-barline column,
        #       passing the vote threshold despite no ink in the
        #       inter-staff gaps. Filter via `connectivity >= 0.4`.
        #   (b) A real barline is faint or partly obscured and only
        #       fires on 3-6 of 11 staves, below the strict vote
        #       threshold. Rescue when `connectivity >= 0.7` (the line
        #       is clearly drawn through the gaps even though few
        #       staves voted).
        # Thresholds were chosen from the cluster-distribution data
        # captured by `_phase1_diagnostic` on Bach + Beethoven + Ravel.
        # Does this system draw its barlines THROUGH the gaps between staves?
        # An orchestral score does, which is what makes connectivity a good
        # filter there. An open score — one staff per voice, as counterpoint
        # and vocal music are set — does not: each voice's barlines stop at
        # its own staff, so every real barline scores connectivity 0.00 and
        # the filter throws all of them away. (Measured on Nottebohm p.31: 4/4
        # votes and 0.00 connectivity on every barline of every system, versus
        # Mahler 5 p.11 where real barlines run 0.4-1.0 and it is the stem
        # alignments that score 0.00.)
        #
        # So ask the system which kind it is, rather than assuming. If most
        # of the columns the votes already accept are connected, connectivity
        # is meaningful here and gets to filter; if hardly any are, this is an
        # open score and the votes stand alone. Either way the answer comes
        # from the page in hand.
        vote_passed = [
            (int(round(sum(c) / len(c))), i) for i, c in enumerate(clusters)
            if len(c) >= min_votes
        ]
        connectivity_of = {
            x: _intersystem_connectivity(
                bin_img, staves, x, x_by_staff=_x_by_staff(i)
            )
            for x, i in vote_passed
        } if n_staves >= 2 else {}
        # ⚠️ THE SYSTEM-LEVEL VERDICT STAYS ON THE UNRESTRICTED GAPS, ON
        # PURPOSE. `_within_group_gap_indices` only ever NARROWS a
        # candidate's own connectivity test (below, in prongs A/B); it never
        # feeds this classification. Cue C already measured the cost of
        # trusting `group_index` for a SYSTEM-level flip alone (nine engraved
        # works, pooled OMR-NED 0.1306 → 0.8560 — the comment below); reusing
        # that same signal here, for the same kind of decision, would risk
        # the same failure by a different door.
        n_connected = sum(1 for v in connectivity_of.values() if v >= 0.4)
        barlines_cross_gaps = (
            len(vote_passed) < 2 or n_connected * 2 >= len(vote_passed)
        )
        # ROADMAP 2.3b. Restricted to the gaps a real barline in THIS
        # system's own bracket structure could be expected to cross — `None`
        # (examine every gap, identical to today) unless the system shows a
        # genuine PARTIAL split. Computed unconditionally (cheap: a sort and
        # a group-index comparison) but only ever CONSULTED inside prongs
        # A/B below, and only once `barlines_cross_gaps` — untouched by this
        # — has already decided this system's connectivity is worth reading
        # at all. See `_within_group_gap_indices` for the convention this
        # assumes, and where it was measured NOT to hold.
        _ordered_by_y = sorted(staves, key=lambda s: s.top_y)
        group_gap_indices = _within_group_gap_indices(_ordered_by_y)
        group_connectivity_of = ({
            x: _intersystem_connectivity(
                bin_img, staves, x, x_by_staff=_x_by_staff(i),
                gap_indices=group_gap_indices,
            )
            for x, i in vote_passed
        } if group_gap_indices is not None and n_staves >= 2 else {})
        # ROADMAP 2.3b. The "votes are the whole of the evidence" branch's
        # own floor — see `VOTE_REGULARITY_FRACTION`'s comment for why it
        # exists and what it must not do. Computed from THIS system's own
        # vote-passed cluster sizes, never a second global constant.
        _vote_counts_passed = [len(clusters[i]) for _x, i in vote_passed]
        if len(_vote_counts_passed) >= VOTE_REGULARITY_MIN_SAMPLE:
            vote_regularity_floor = int(np.ceil(
                VOTE_REGULARITY_FRACTION * float(np.median(_vote_counts_passed))
            ))
        else:
            vote_regularity_floor = 0
        # Cue C (opt-in, OMR_CHOIR_GROUPING): the open-score question is asked
        # of the COLUMNS — "are the vote-accepted x's mostly connected?" — and
        # a rhythmic-unison tutti answers it wrong: stems align across enough
        # staves to pass the vote, none of them connected, so the unconnected
        # columns outnumber the real barlines and the gate reads a conductor's
        # page as an open score (measured on the Brandenburg 3 merged system:
        # 9 stem columns against 6 true barlines → 14 "bars" where the page
        # prints 5). Two pieces of staff-level evidence override the flip,
        # BOTH required:
        #
        #   1. bracket-group structure — ≥2 groups, at least half the staves
        #      in multi-staff groups (`Staff.group_index`, from
        #      `_assign_groups`). The half-in-multi guard keeps a vocal page
        #      whose only multi-staff group is the keyboard pair in open-score
        #      mode, where its per-staff barlines survive on votes alone.
        #   2. a WINDOW-BLIND internal gap — a gap inside the system that no
        #      in-window column crosses at all. That is the choir-barred
        #      signature (interior barlines stop at the choir edge, and the
        #      left-edge complex that does cross sat outside the scan window —
        #      it is what cue B merges), and it is what a true open score can
        #      never show: an open score's gaps are all crossed a little by
        #      the systemic start barline, or the staves would not be one
        #      system at all.
        #
        # Condition 2 exists because condition 1 alone was FALSIFIED on the
        # engraved benchmark: LilyPond's orchestral fixtures are genuine open
        # scores (per-staff barlines, one SystemStartBar crossing every gap),
        # their uniformly-low bridging counts let `_assign_groups`' relative
        # threshold manufacture "groups" out of jitter, and cue C then
        # deleted the real barlines of NINE works — pooled OMR-NED 0.1306 →
        # 0.8560, entire-staff charges 48% of the pool. With condition 2 the
        # cue cannot reach any system whose gaps are all touched by ink.
        # benchmarks/omr-choir-grouping-2026-09/FINDINGS.md.
        cue_c_override = False
        if (not barlines_cross_gaps and sys_idx in blind_systems
                and _is_grouped_system(staves)):
            barlines_cross_gaps = True
            cue_c_override = True

        accepted: list[int] = []
        # Why each accepted column was accepted, keyed by the x it was
        # accepted AS. Read back after `_drop_close_outliers` has thinned the
        # list, so only survivors are stamped. ⚠️ Two distinct clusters whose
        # means round to the same int would collide here and the later one
        # wins; that is the same collision `accepted` itself already has (it
        # would hold the x twice), so this records no worse than the list it
        # annotates.
        evidence: dict[int, dict[str, object]] = {}

        def _record(x: int, prong: str, n_votes: int,
                    connectivity: float | None = None,
                    span_ink: float | None = None) -> None:
            evidence[x] = {
                "n_votes": n_votes,
                "n_staves_in_system": n_staves,
                "min_votes": min_votes,
                "connectivity": connectivity,
                "span_ink": span_ink,
                "accept_prong": prong,
            }

        for cluster_index, cluster in enumerate(clusters):
            x_mean = int(round(sum(cluster) / len(cluster)))
            n_votes = len(cluster)
            if n_staves < 3:
                # Small systems keep the vote-only acceptance, and gain a
                # rescue on top of it. The vote — both staves must agree — is
                # right when both can see, and on a page where one hand plays
                # continuously the busy staff stops seeing: on WTC I Prelude 1
                # page 4 the left hand reads all four barlines of every system
                # while the right hand, thick with sixteenths, reads none of
                # them and thirty-one of its own stems instead, and five systems
                # of three bars each came out as ONE bar.
                #
                # The rescue tests the span, not the gap. A fugue's long stem
                # can cross the brace gap and score full connectivity (WTC I
                # p.6 has one), but only a barline is inked from the top of the
                # upper staff to the bottom of the lower.
                #
                # Acceptance stays vote-FIRST: a system's opening rule often
                # does not span the brace either (the brace is drawn separately)
                # and letting the span test veto costs every system its first
                # barline — measured, four per system down to three.
                if n_votes >= min_votes:
                    accepted.append(x_mean)
                    _record(x_mean, "vote_small_system", n_votes,
                            connectivity=connectivity_of.get(x_mean))
                    continue
                # The span score is computed here and nowhere else, and the
                # `n_votes >= 1` short-circuit that guards the call is
                # preserved exactly: naming the result does not evaluate it
                # any more often than the original `and` did.
                span = None
                if n_votes >= 1:
                    span = _spans_system(
                        bin_img, staves, x_mean,
                        x_by_staff=_x_by_staff(cluster_index),
                    )
                if span is not None and span >= SPAN_MIN_INK:
                    accepted.append(x_mean)
                    _record(x_mean, "span_rescue_small_system", n_votes,
                            connectivity=connectivity_of.get(x_mean),
                            span_ink=span)
                continue
            if not barlines_cross_gaps:
                # Open score: the votes are the whole of the evidence —
                # ROADMAP 2.3b's `vote_regularity_floor` on top of the bare
                # `min_votes` floor, for exactly the reason its own comment
                # gives: this is the ONE branch with nothing else guarding
                # it, so a coincidental cross-staff alignment that clears
                # `min_votes` by one vote is no longer indistinguishable
                # from this system's own real, repeatedly-corroborated
                # barlines.
                if n_votes >= min_votes and n_votes >= vote_regularity_floor:
                    accepted.append(x_mean)
                    # `connectivity` is deliberately left as whatever was
                    # computed for the open-score TEST (it may be a real
                    # number) — but it filtered nothing here, and
                    # `barlines_cross_gaps=False` on the row is what says so.
                    _record(x_mean, "vote_open_score", n_votes,
                            connectivity=connectivity_of.get(x_mean))
                else:
                    _bump(counts, "n_barline_clusters_rejected_vote_outlier")
                continue
            # ROADMAP 2.3b: a genuine partial bracket-group split narrows the
            # gaps this candidate is judged on to the ones a real barline in
            # THIS system could be expected to cross; `group_connectivity_of`
            # is empty (see above) on every system this changes nothing for.
            connectivity = (
                group_connectivity_of[x_mean] if x_mean in group_connectivity_of
                else connectivity_of.get(x_mean)
            )
            if connectivity is None:
                connectivity = _intersystem_connectivity(
                    bin_img, staves, x_mean, x_by_staff=_x_by_staff(cluster_index),
                    gap_indices=group_gap_indices,
                )
            # Prong A: vote-pass + connectivity sanity check.
            if n_votes >= min_votes and connectivity >= 0.4:
                accepted.append(x_mean)
                _record(x_mean, "vote_and_connectivity", n_votes,
                        connectivity=connectivity)
                continue
            # Prong B: rescue sparse real barlines via strong connectivity.
            #
            # A braced piano system needs its own floor. Requiring both staves
            # to vote is right when both can see, and on a page where one hand
            # plays continuously the busy staff stops seeing: on WTC I Prelude 1
            # page 2 the left hand reads all four barlines of every system and
            # the right hand, thick with sixteenths, reads none of them and
            # thirty-one of its own stems instead — so five systems of three
            # bars each came out as one bar. The brace gap tells those apart
            # exactly: every real barline there scores 1.00 across it and every
            # stem 0.00, because a stem stops at its own staff.
            rescue_min_votes = 1 if n_staves <= 2 else max(3, int(0.3 * n_staves))
            if connectivity >= 0.7 and n_votes >= rescue_min_votes:
                accepted.append(x_mean)
                _record(x_mean, "connectivity_rescue", n_votes,
                        connectivity=connectivity)
        accepted.sort()
        # A cluster of votes that cleared no acceptance prong. On a
        # conductor's page most of these are stem alignments and the count is
        # large and healthy; on a page whose bars came out fused it is where
        # the missing barline went.
        _bump(counts, "n_barline_clusters_rejected_no_prong",
              len(clusters) - len(accepted))
        n_before_outliers = len(accepted)
        # ROADMAP 2.221 m2 (`OMR_BARLINE_SYSTEM_COLUMNS`, default ON): the system's columns read once, through-ink first.
        # ROADMAP 2.612 (both OFF, STAGED page-wide pass only): a barline broken for a word is read; a row of stems beside a barline is not
        # a second one, and `_drop_close_outliers` no longer decides where system columns are read. Unset: the call is the one above it was.
        _may_break = _barline_may_break_for_a_word_enabled(pws)
        _stems_beside = _stems_beside_a_barline_enabled(pws)
        _census: list | None = [] if (_may_break or _stems_beside) else None
        _sys_cols = (_system_barline_columns(bin_img, staves, clusters, cluster_obs, _x_by_staff, _drop_close_outliers(accepted), counts,
                                             may_break=_may_break, stems_beside=_stems_beside,
                                             accepted_raw=list(accepted) if _stems_beside else None, census=_census)
                     if _system_columns_enabled(pws) and n_staves >= 3 else None)
        if _sys_cols is not None:
            accepted = _sys_cols[0]
            for _x, _ev in _sys_cols[1].items():
                evidence[_x] = {**evidence.get(_x, {}), "n_votes": _ev["n_votes"], "n_staves_in_system": n_staves,
                                "min_votes": min_votes, "connectivity": _ev["coverage"], "span_ink": None,
                                "accept_prong": _ev.get("reason", "system_column")}
            n_before_outliers = len(accepted)
        # THE ONE STRUCTURE PASS (Sean 2026-10-29: no new reading pass per symbol): this system's columns and left-edge rules, once, for
        # every claimant to read (`pws.system_structure[system_index]`; 2.221 m1b claims brackets and braces from it).
        if _system_columns_enabled(pws):
            if not hasattr(pws, "system_structure") or pws.system_structure is None:
                pws.system_structure = {}
            pws.system_structure[sys_idx] = {
                "columns": [{"x": x, **{k: v for k, v in e.items() if k in ("span", "staff_indices", "reinforced", "n_votes")}}
                            for x, e in sorted((_sys_cols[1] if _sys_cols is not None else {}).items())],
                "left_edge": _left_edge_read(bin_img, staves, edge_by_left=_left_edge_by_left(pws))}
            if _census is not None:
                # ROADMAP 2.612: one line per column the two switches read or could not settle (only with a switch on)
                pws.system_structure[sys_idx]["barline_census"] = list(_census)
        # Second pass: outlier-small-gap rejection. Real measure widths
        # cluster tightly; false-positive columns produce abnormally small
        # gaps. Remove the smaller member of any adjacent pair whose gap is
        # < 0.5 × median gap.
        if _sys_cols is None:
            accepted = _drop_close_outliers(accepted)
        # ⚠️ The site whose docstring admits it decides blind — it defaults to
        # dropping the LEFT member of an implausibly close pair. Now at least
        # the page records how often it had to.
        _bump(counts, "n_barlines_dropped_close_outlier",
              n_before_outliers - len(accepted))
        # ROADMAP 2.446: the two strokes of one double barline / repeat sign are one barline (STAGED only, flag default ON).
        if _one_sign_enabled(pws):
            accepted = _join_one_sign(bin_img, staves, accepted, evidence, counts)
        for x_mean in accepted:
            ev = evidence.get(x_mean, {})
            pws.barlines.append(Barline(
                page_index=pws.page.page_index,
                x=x_mean,
                y_top=y_top,
                y_bottom=y_bot,
                system_index=sys_idx,
                # Acceptance evidence — see the Barline docstring for who
                # could consume each of these. Nothing does today, on
                # purpose: this commit RECORDS, it does not decide.
                n_votes=ev.get("n_votes"),                     # type: ignore[arg-type]
                n_staves_in_system=ev.get("n_staves_in_system"),  # type: ignore[arg-type]
                min_votes=ev.get("min_votes"),                 # type: ignore[arg-type]
                connectivity=ev.get("connectivity"),           # type: ignore[arg-type]
                span_ink=ev.get("span_ink"),                   # type: ignore[arg-type]
                accept_prong=ev.get("accept_prong"),           # type: ignore[arg-type]
                barlines_cross_gaps=barlines_cross_gaps,
                choir_cue_c_override=cue_c_override,
            ))
    return pws


# ─── 2.221 m2: the system's barline columns, read once (flag OMR_BARLINE_SYSTEM_COLUMNS, default ON) ───────────────────────────────


def _system_columns_enabled(pws=None) -> bool:
    """The flag AND the page being read by the STAGED page-wide pass (`staged/pipeline.prepare_pages` sets `pws.staged_page_wide`).
    LEGACY callers (`transcribe.py:4844`, `run_pipeline.py:73`, `visualize.py:140`, `staff_line_removal.py:317`, the training evals) never
    set it, so their behaviour is unchanged whatever the environment says."""
    if pws is not None and not getattr(pws, "staged_page_wide", False):
        return False
    raw = os.environ.get("OMR_BARLINE_SYSTEM_COLUMNS")
    if raw is None:
        return True            # default ON (Sean 2026-10-29); an explicit 0/false/no/off/empty disables
    return raw.strip().lower() not in ("0", "false", "no", "off", "")


ONE_SIGN_ENV = "OMR_ONE_SIGN_ONE_BARLINE"


def _one_sign_enabled(pws=None) -> bool:
    """ROADMAP 2.446: `OMR_ONE_SIGN_ONE_BARLINE`, default ON (0/false/no/off disables). STAGED only, like `_system_columns_enabled`: the page
    must be read by the STAGED page-wide pass (`pws.staged_page_wide`); a LEGACY caller never sees it."""
    if pws is not None and not getattr(pws, "staged_page_wide", False):
        return False
    return os.environ.get(ONE_SIGN_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


# ─── ROADMAP 2.612: a barline the printer breaks for a word is still a barline; a row of stems beside a barline is never a second one ───
#
# THE RULE (wording ours, Sean 2026-12-21, shown Sheet B: "Yes, build it"; page-facts, DECISIONS): "A barline runs from the top line to the
# bottom line of every staff in the system, whether the staff holds notes or rests. Between the staves the printer may break it for a word. A
# row of stems stands only where there are notes, and each stem ends at a notehead. A row of stems right beside a real barline is never a
# second barline." NEVER a barline from stems alone, however many staves they stand on; never a barline refused only because a word breaks it
# between the staves; never a silent choice where the rule cannot tell (counted). Both switches STAGED page-wide pass only, both default ON (deny-list; landed 2026-12-21, Sean: "Land it").
BREAK_FOR_A_WORD_ENV = "OMR_BARLINE_MAY_BREAK_FOR_A_WORD"
STEMS_BESIDE_ENV = "OMR_STEMS_BESIDE_A_BARLINE_ARE_NOT_A_BARLINE"

#: "Runs through, broken": in a gap the system's own barlines run through, the rule's line is inked on at least this share of the rows the
#: system's SURE barlines (through-ink columns) ink in that same gap -- in EVERY such gap. The number beside the rule, never the rule:
#: measured 2026-12-21 by the page-wide pass itself (no detector) on every system of the truth pages (full-size Litolff pp 1-3, 5, 7-9;
#: Brahms pp 1, 4; pocket Litolff pp 2-4, 6, 8-10), the whole full-size movement (pp 0-15) and Brahms mvt 1 (pp 0-26): every column a
#: majority of staves see that this reads fills its worst usual gap at 0.64-0.75 of the sure barlines' fill (full size 0.64, pocket 0.64,
#: Brahms 0.71; full-size p7 s0 x=3155, the missed one, 0.75); every majority column it leaves fills its worst usual gap at 0.33 or less
#: (full size 0.33 at p3 s0 x=3948, pocket 0.17, Brahms 0.11; the chord stems at full-size p8 s1 x=2854, 0.25). "Most gaps" instead of
#: every gap would read that chord (6 of its 7 gaps at 0.5 or more): it is counted as a near miss instead.
BROKEN_RULE_SHARE_OF_SURE = 0.5

#: ROADMAP 2.612 r2: the never of switch 1 -- "a row of stems right beside a real barline is never a second barline" -- held. A module
#: constant only so the control can show the never doing the work (Eulenburg p17 s1 x=1083, read with the share lowered to 0.45 and
#: this False); never a switch.
BROKEN_NEVER_BESIDE_A_BARLINE = True


def _staged_deny(env: str, pws=None) -> bool:
    """Deny-list switch, default ON (unset = ON; 0/false/no/off and the empty string turn it off), landed 2026-12-21 (Sean: "Land it").
    Read only for a page the STAGED page-wide pass reads (`pws.staged_page_wide`): a LEGACY caller never sees it, whatever the
    environment says (LEGACY is frozen)."""
    if pws is None or not getattr(pws, "staged_page_wide", False):
        return False
    return os.environ.get(env, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _barline_may_break_for_a_word_enabled(pws=None) -> bool:
    """ROADMAP 2.612: `OMR_BARLINE_MAY_BREAK_FOR_A_WORD`, default ON (deny-list), landed 2026-12-21 (Sean: "Land it"). STAGED page-wide pass only."""
    return _staged_deny(BREAK_FOR_A_WORD_ENV, pws)


def _stems_beside_a_barline_enabled(pws=None) -> bool:
    """ROADMAP 2.612: `OMR_STEMS_BESIDE_A_BARLINE_ARE_NOT_A_BARLINE`, default ON (deny-list), landed 2026-12-21 (Sean: "Land it"). STAGED page-wide pass only."""
    return _staged_deny(STEMS_BESIDE_ENV, pws)


def _gap_rule_fill(bin_img: np.ndarray, upper: Staff, lower: Staff, x_up: float, x_low: float) -> float | None:
    """ROADMAP 2.612. How much of the gap between two staves the rule's own line inks: the share of the gap's rows inked on the ONE best
    column within +-8 px of the line (the same window `_gap_has_rule` reads; one column, never a window, so a stem beside a slur does not
    add up). Read from the INK; None where the gap is too narrow to read."""
    top, bot = upper.bottom_y + 1, lower.top_y
    if bot - top < 3:
        return None
    w = bin_img.shape[1]
    c = int(round((x_up + x_low) / 2.0))
    lo, hi = max(0, c - 8), min(w, c + 9)
    if lo >= hi:
        return None
    return float((bin_img[top:bot, lo:hi] < 128).mean(axis=0).max())


def _stroke_runs(share: np.ndarray, floor: float = 0.9) -> list[tuple[int, int]]:
    out, start = [], None
    for i, f in enumerate(list(share >= floor) + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            out.append((start, i - 1))
            start = None
    return out


def strokes_are_one_sign(bin_img: np.ndarray, staves: list[Staff], xa: float, xb: float) -> bool:
    """ROADMAP 2.446. Are the barline columns at `xa` < `xb` the two strokes of ONE sign (a double barline, a repeat sign)?

    The rule, as a musician says it: two barline strokes side by side with no room for a note between them -- only paper and the staff
    lines between -- are one sign, and one barline. Closer together than a barline and the first note after it (`ONE_SIGN_MAX_SP`); each staff's two strokes found by their
    own ink (two full-height strokes as far apart as the two columns, wherever the staff's lean puts them); and on the staves that show
    both, a majority show paper between them (the clearest column between, staff lines aside, at most `ONE_SIGN_BLANK_INK_SHARE` ink).
    The repeat dots stand OUTSIDE the two strokes and are not looked at here. NEVER two barlines with a note, a rest or any other mark
    between them, however narrow the bar: that ink says two (and no bar of music is narrower than a notehead). NEVER a barline and a stem: only
    columns the barline pass accepted are joined, and a note's stem after a barline stands farther off (0.95-1.43 sp on both plates). Pure; reads the page raster (ink dark, < 128)."""
    five = [s for s in staves if len(s.line_ys) >= 5]
    if not five or xb <= xa:
        return False
    sp = float(np.median([s.line_spacing_px for s in five]))
    if sp <= 0 or xb - xa >= ONE_SIGN_MAX_SP * sp:
        return False
    h, w = bin_img.shape[:2]
    gap, mid = xb - xa, (xa + xb) / 2.0
    n_seen = n_blank = 0
    for s in five:
        y0, y1 = max(0, int(s.line_ys[0])), min(h, int(s.line_ys[-1]) + 1)
        x0, x1 = max(0, int(round(xa - 1.0 * sp))), min(w, int(round(xb + 1.0 * sp)) + 1)
        if y1 - y0 < 3 or x1 - x0 < 3:
            continue
        ink = bin_img[y0:y1, x0:x1] < 128
        share = ink.mean(axis=0)
        runs = []
        for r0, r1 in _stroke_runs(share):
            while r0 > 0 and share[r0 - 1] >= 0.5:          # the stroke's own blurred edge
                r0 -= 1
            while r1 + 1 < share.size and share[r1 + 1] >= 0.5:
                r1 += 1
            runs.append((r0, r1))
        # THE SCAN TILTS (CLAUDE.md s5, measure locally): a barline leans up to a staff space or more over a system (Litolff p1 s0: 22 px), so
        # each staff's two strokes are found by their own spacing -- the pair of full-height strokes as far apart as the two columns, nearest
        # their middle -- never at the columns' system x
        pairs = [(abs((a[0] + a[1] + b[0] + b[1]) / 4.0 + x0 - mid), a, b) for i, a in enumerate(runs) for b in runs[i + 1:]
                 if abs((b[0] + b[1]) / 2.0 - (a[0] + a[1]) / 2.0 - gap) <= 0.3 * sp]
        pairs = [q for q in pairs if q[0] <= 1.0 * sp]
        if not pairs:
            continue                    # this staff does not show both strokes: it says nothing either way
        _d, ra, rb = min(pairs)
        n_seen += 1
        lo, hi = ra[1] + 1, rb[0]
        if hi <= lo:
            n_blank += 1                # the two strokes touch: one piece of ink
            continue
        # a staff line's rows, read locally: the rows the paper beside the sign (left of its first stroke, or right of its last -- a
        # system's final barline has no staff right of it) crosses wall to wall; where a line meets a barline its ink spreads (Brahms p3:
        # up to 3 px), so its rows are widened by `ONE_SIGN_LINE_SPREAD_SP` each way
        first, last = ra[0], rb[1]
        line_rows = np.zeros(ink.shape[0], dtype=bool)
        if first > 0:
            line_rows |= ink[:, :first].mean(axis=1) >= 0.9
        if last + 1 < ink.shape[1]:
            line_rows |= ink[:, last + 1:].mean(axis=1) >= 0.9
        k = max(1, int(round(ONE_SIGN_LINE_SPREAD_SP * sp)))
        spread = line_rows.copy()
        for d in range(1, k + 1):
            spread[d:] |= line_rows[:-d]
            spread[:-d] |= line_rows[d:]
        free = ink[~spread, lo:hi]
        # the space between two strokes is blurred by both; its clearest column (staff lines aside) is the paper between them
        if free.size == 0 or float(free.mean(axis=0).min()) <= ONE_SIGN_BLANK_INK_SHARE:
            n_blank += 1
    return n_seen >= 1 and 2 * n_blank > n_seen


def _join_one_sign(bin_img: np.ndarray, staves: list[Staff], accepted: list[int], evidence: dict, counts: dict | None) -> list[int]:
    """ROADMAP 2.446: neighbouring accepted columns that are the two strokes of one sign (`strokes_are_one_sign`) become ONE barline, at
    the vote-weighted middle of the two -- where a single cluster of both strokes' votes stands (the Litolff plate, whose strokes stand
    within the 12 px clustering tolerance, is cut that way today). The joined column keeps the stronger column's evidence."""
    xs = sorted(accepted)
    i = 0
    while i + 1 < len(xs):
        a, b = xs[i], xs[i + 1]
        if strokes_are_one_sign(bin_img, staves, float(a), float(b)):
            ea, eb = evidence.get(a, {}), evidence.get(b, {})
            va, vb = int(ea.get("n_votes") or 0), int(eb.get("n_votes") or 0)
            x = int(round((a * va + b * vb) / (va + vb))) if va + vb > 0 else int(round((a + b) / 2.0))
            evidence[x] = dict(eb if vb > va else ea)
            xs[i:i + 2] = [x]
            _bump(counts, "n_barline_strokes_joined_one_sign")
            continue
        i += 1
    return xs


def _left_edge_by_left(pws=None) -> bool:
    """ROADMAP 2.239 (`OMR_SPLIT_JOINS`): the ONE left-edge pass tests a stroke's LEFT side against the staves' start (a bracket fused to the
    opening line, Brahms p0 s0). Read here, in the one pass, never by a second scan (Sean 2026-10-29). STAGED only: the page must be read by
    the STAGED page-wide pass (`pws.staged_page_wide`, set only by `staged/pipeline.prepare_pages`) -- a LEGACY caller sees the old reading
    whatever the flag says. A master cell map stores the pass's reading: a master built before this change keeps the old one until rebuilt."""
    if pws is None or not getattr(pws, "staged_page_wide", False):
        return False
    from .staged.stroke_map import split_joins_enabled
    return split_joins_enabled()


def _left_edge_read(bin_img: np.ndarray, staves: list[Staff], edge_by_left: bool = False) -> dict:
    """The system's left edge (systemic barline, brackets, braces), read ONCE by the existing stroke reader `bracket_reader.read_brackets`
    (measured on five publishers, benchmarks/omr-bracket-reading-2026-09; it names strokes and levels, picks bracket vs brace by REACH,
    not by a width cut-off). Chosen over the m2 draft `left_edge_rules`, which labelled kinds from three numbers tuned on two plates and
    called a bracket+systemic-barline pair a `brace` (Litolff p6 s0) and a whole Brahms group a `brace` (p5 s0). Pass `.levels` /
    `.blocks` to the 2.221 m1b claimant.

    `edge_by_left` (ROADMAP 2.239, STAGED only, read under `OMR_SPLIT_JOINS`; the default keeps every master cell map as cut): a stroke stands
    at the left edge when its LEFT side is within 0.5 sp of the staves' start, not its centre -- a bracket fused by the closing to the system's
    opening line is one stroke whose centre lies right of the edge (Brahms p0 s0, staves 0-8: x 1220-1254, centre 0.55 sp right, the whole
    woodwind/brass bracket missed)."""
    from .bracket_reader import read_brackets, strokes_at_left_edge, covered_staves, is_rule
    out = dict(read_brackets(bin_img, staves))
    # WHOLE MARKS with a KIND, by SHAPE measured along the mark (Sean 2026-10-29, tiles 3/6 braces, 7/11 pieces of a bracket): a BRACKET is a
    # constant-width straight rule with a hook turning RIGHT at its top and bottom; a BRACE bends and has no right hook. Per stroke, on rows
    # off the staff lines: `hook_sp` = how far the ink at the top/bottom 6% reaches right of the middle's right edge; `bend_sp` = how far the
    # middle's left edge lies left of the ends'; `width_sp` = median width of the middle third. Measured on Brahms p5 and Litolff p4 (14
    # strokes): braces hook 0.00-0.09 sp, brackets 0.70-1.27 sp (nothing between); width 0.33-0.44 sp for braces/systemic barlines,
    # 0.58-0.83 for brackets. Kind: hook >= 0.5 and width >= 0.5 -> bracket; hook <= 0.3 over exactly 2 staves -> brace; the rightmost thin
    # (< 0.5 sp) stroke over >= 3 staves -> systemic_barline; anything else -> kind None (ABSTAIN, shape given). The claimant's second
    # witness is the detector's `brace` box: agree -> decide, disagree -> abstain. The mark's box runs top hook to bottom hook.
    ordered = sorted(staves, key=lambda s: s.top_y)
    sp = float(np.median([s.line_spacing_px for s in ordered]))
    anchor = float(np.median([s.x_start for s in ordered]))
    strokes, _geom = strokes_at_left_edge(bin_img, ordered)
    line_rows = {int(y) + d for s_ in ordered for y in s_.line_ys for d in range(-3, 4)}
    marks: list[dict] = []
    for st in strokes:
        if not is_rule(st) or ((st.x_left if edge_by_left else st.x_centre) - anchor) / sp > 0.5:
            continue
        cov = covered_staves(st, ordered)
        if len(cov) < 2:
            continue
        c, pad = int(round(st.x_centre)), int(1.6 * sp)
        x_off = max(0, c - pad)
        rows = []
        for y in range(st.y_top, st.y_bot + 1):
            if y in line_rows:
                continue
            row = bin_img[y, x_off:c + pad + 1] < 128
            m0 = c - x_off
            seg = np.where(row[max(0, m0 - 4):m0 + 5])[0]
            if seg.size == 0:
                continue
            m = max(0, m0 - 4) + int(seg[len(seg) // 2])
            l = m
            while l > 0 and row[l - 1]:
                l -= 1
            r = m
            while r < len(row) - 1 and row[r + 1]:
                r += 1
            rows.append((y, l + x_off, r + x_off))
        if len(rows) < 20:
            continue
        ys = np.array([r_[0] for r_ in rows], float)
        lf = np.array([r_[1] for r_ in rows], float)
        rt = np.array([r_[2] for r_ in rows], float)
        t = (ys - st.y_top) / max(1, st.y_bot - st.y_top)
        mid, end, top, bot = (t > 0.35) & (t < 0.65), (t < 0.15) | (t > 0.85), t < 0.06, t > 0.94
        if not (mid.any() and end.any()):
            continue
        reach = max(rt[top].max() if top.any() else 0.0, rt[bot].max() if bot.any() else 0.0)
        hook = (reach - float(np.median(rt[mid]))) / sp
        bend = (float(np.median(lf[end])) - float(np.median(lf[mid]))) / sp
        width = float(np.median(rt[mid] - lf[mid] + 1)) / sp
        kind = None
        if hook >= 0.5 and width >= 0.5 and len(cov) >= 3:
            kind = "bracket"
        elif hook <= 0.3 and len(cov) == 2 and width < 0.5:
            kind = "brace"
        elif width < 0.5 and len(cov) >= 3:
            kind = "systemic_barline"
        x1 = max(int(st.x_right), int(min(reach, st.x_right + 1.2 * sp))) if kind == "bracket" else int(st.x_right)
        marks.append({"kind": kind, "box": [int(min(st.x_left, lf.min())), int(st.y_top), x1, int(st.y_bot)],
                      "staff_indices": [ordered[i].staff_index for i in cov], "hook_sp": round(hook, 2), "bend_sp": round(bend, 2),
                      "width_sp": round(width, 2), "height_sp": st.height_spacings})
    # the systemic barline is the RIGHTMOST thin stroke only; collinear thin pieces of a tilted rule are joined
    thin = [m for m in marks if m["kind"] == "systemic_barline"]
    if thin:
        xr = max(m["box"][2] for m in thin)
        keep = [m for m in thin if m["box"][2] >= xr - sp]
        for m in thin:
            if m not in keep:
                m["kind"] = None
        for m in keep[1:]:
            keep[0]["box"] = [min(keep[0]["box"][0], m["box"][0]), min(keep[0]["box"][1], m["box"][1]),
                              max(keep[0]["box"][2], m["box"][2]), max(keep[0]["box"][3], m["box"][3])]
            keep[0]["staff_indices"] = sorted(set(keep[0]["staff_indices"]) | set(m["staff_indices"]))
            marks.remove(m)
    out["marks"] = marks
    return out


def _gap_has_rule(bin_img: np.ndarray, upper: Staff, lower: Staff, x_up: float, x_low: float) -> bool:
    """Is there ink on the rule's own line (x interpolated from the upper staff's x to the lower's, +-2 px) on 90% of the rows between
    the two staves? A barline drawn through the gap leaves it; a stem ends at its note, a slur curves off the line."""
    top, bot = upper.bottom_y + 1, lower.top_y
    if bot - top < 3:
        return False
    w = bin_img.shape[1]
    # the rule's own column in THIS gap: a leaning scan moves it a few px from the staves' x, so look +-8 px of their mean for ONE column
    # inked on 90% of the gap's rows (one column, not a window: a window would let a stem plus a slur pass), the run thin like a rule.
    c = int(round((x_up + x_low) / 2.0))
    lo, hi = max(0, c - 8), min(w, c + 9)
    if lo >= hi:
        return False
    frac = (bin_img[top:bot, lo:hi] < 128).mean(axis=0)
    sp = max(1.0, (upper.line_spacing_px + lower.line_spacing_px) / 2.0)
    good = np.where(frac >= 0.9)[0]
    if good.size == 0:
        return False
    runs, start = [], good[0]
    for a, b in zip(good[:-1], good[1:]):
        if b != a + 1:
            runs.append((start, a))
            start = b
    runs.append((start, good[-1]))
    return any((b - a + 1) <= 0.7 * sp for a, b in runs)


def _system_barline_columns(bin_img, staves, clusters, cluster_obs, x_by_staff_of, accepted_old, counts, *,
                            may_break: bool = False, stems_beside: bool = False, accepted_raw=None, census=None):
    """Read the system's barline columns ONCE, on the page raster, through-ink first (Sean 2026-10-29: "sometimes the barlines extend
    the length of the whole system"). Returns (accepted xs, {x: evidence}) or None = leave the old columns alone.

    PATH: STAGED GATHER (via `staged/pipeline.py`); also reached by LEGACY `transcribe.py`'s call of `detect_barlines`, which stays
    unchanged while the flag is OFF.

    A candidate column is a cluster of per-staff full-height rules. Its CROSSED GAPS are the inter-staff gaps holding the rule's ink
    (`_gap_has_rule`). The system's CONSENSUS G = the gaps crossed by at least half of its columns that show a rule on >= 75% of the
    staves. No such column -> None (an open score; the old rule stands, nothing is guessed).
      * through-ink column (crosses >= 75% of G, rule seen on >= 2 staves; ink through < 3 gaps also needs the rule on half the staves it joins): a barline for
        every staff it joins; staves of the joined run with no rule of their own are REINFORCED (counted); added if the old rule missed it.
      * no through-ink, a MINORITY of staves show a rule: not a barline; REJECTED if the old rule cut it.
      * no through-ink, a MAJORITY show a rule and NO gap holds it: a stem alignment in a system whose barlines run through the gaps;
        REJECTED if cut.
      * anything else (half-and-half; a majority with some through-ink): ABSTAIN, the old decision stands (counted).

    ROADMAP 2.612 (both OFF; STAGED only; the caller reads the switches). The rule, as a musician says it: "A barline runs from the top line
    to the bottom line of every staff in the system, whether the staff holds notes or rests. Between the staves the printer may break it for
    a word. A row of stems stands only where there are notes, and each stem ends at a notehead. A row of stems right beside a real barline is
    never a second barline."
      * `may_break` (`OMR_BARLINE_MAY_BREAK_FOR_A_WORD`): a column a MAJORITY of the staves see as a rule, which is no through-ink column, is
        a barline where it RUNS THROUGH, BROKEN, every gap the system's other barlines run through: in each, its line is inked on at least
        `BROKEN_RULE_SHARE_OF_SURE` of the rows this system's sure (through-ink) barlines ink there (`_gap_rule_fill`). Whether the break IS
        a word is not known here: the words are read later on the page (GATHER, after `extract_measures`), so the ink test alone decides.
        Never from stems alone: a column that leaves any usual gap less than that share filled is not read by this rule; one that fills
        most (75%) but not all is a near miss, kept as today and COUNTED. And never beside a real barline (r2, the rule's own second
        sentence): a candidate nearer a sure barline than this system's narrowest bar between sure barlines is a row of stems, left as today
        and counted; where that nearness cannot be read (fewer than two sure barlines) or two candidates stand nearer each other than a bar
        can be, the rule does not pick: both left as today, counted.
      * `stems_beside` (`OMR_STEMS_BESIDE_A_BARLINE_ARE_NOT_A_BARLINE`): `_drop_close_outliers` no longer decides here (`accepted_raw`, the
        columns before it, is the old decision read). A column kept only on the old rule's word (ABSTAIN) that does not run through the
        usual gaps even broken, standing nearer a barline that does than this system's narrowest bar between SURE barlines, is not a second
        barline (counted). A column that does not fill the gaps but has no such neighbour, or a pair where neither runs through: kept as
        today (the old rule's choice), COUNTED as unsettled.
    `census`, when given, receives one line per column these switches read or could not settle.
    """
    ordered = sorted(staves, key=lambda s: s.top_y)
    n = len(ordered)
    pos = {s.staff_index: i for i, s in enumerate(ordered)}
    reads_fill = may_break or stems_beside
    cands = []
    fills_of: list[list[float | None]] = []
    for ci, cl in enumerate(clusters):
        x = int(round(sum(cl) / len(cl)))
        votes = {pos[si] for _x, si in cluster_obs[ci] if si in pos}
        xb = x_by_staff_of(ci)
        # THE SCAN TILTS (CLAUDE.md section 5: measure against the staff LOCALLY): a rule on Litolff p6 sys 1 drifts 21 px over the system
        # (2487 -> 2508), more than the +-8 px window. So the rule's x in each gap is the line through the staves that DID see it
        # (Theil-Sen: median of pairwise slopes, immune to a stem alignment that one staff reported), read at that gap's own y; a staff
        # with no vote of its own gets the line's x, never the cluster's mean x. Fewer than 2 voters -> the staves' own x, else the mean.
        pts = sorted(((ordered[pos[si]].top_y + ordered[pos[si]].bottom_y) / 2.0, float(xv)) for si, xv in xb.items() if si in pos)
        slope = 0.0
        if len(pts) >= 2:
            sl = [(b[1] - a[1]) / (b[0] - a[0]) for i, a in enumerate(pts) for b in pts[i + 1:] if b[0] != a[0]]
            slope = float(np.median(sl)) if sl else 0.0
        icpt = float(np.median([px - slope * py for py, px in pts])) if pts else float(x)

        def _x_at(y: float, _s=slope, _i=icpt, _have=bool(pts), _x=x) -> float:
            return _s * y + _i if _have else float(_x)
        crossed = set()
        fills: list[float | None] = []
        for g in range(n - 1):
            xu = _x_at(float(ordered[g].bottom_y))
            xl = _x_at(float(ordered[g + 1].top_y))
            if _gap_has_rule(bin_img, ordered[g], ordered[g + 1], xu, xl):
                crossed.add(g)
            if reads_fill:
                fills.append(_gap_rule_fill(bin_img, ordered[g], ordered[g + 1], xu, xl))
        cands.append((x, votes, crossed))
        fills_of.append(fills)
    core = [c for c in cands if c[2] and len(c[1]) >= 0.75 * n]
    if not core:
        return None
    gcount = Counter(g for c in core for g in c[2])
    consensus = {g for g, k in gcount.items() if k * 2 >= len(core)}
    if not consensus:
        return None
    old = list(accepted_raw) if (stems_beside and accepted_raw is not None) else list(accepted_old)
    today = list(accepted_old)

    def was_cut(x: int, _old=old) -> bool:
        return any(abs(a - x) <= 12 for a in _old)

    def was_cut_today(x: int) -> bool:
        return any(abs(a - x) <= 12 for a in today)

    out: list[int] = []
    ev: dict[int, dict[str, object]] = {}
    x_lo = float(np.median([s.x_start for s in ordered]))
    sp_sys = float(np.median([s.line_spacing_px for s in ordered]))
    edge = 4.0 * sp_sys

    def _through(votes, crossed):
        coverage = len(crossed & consensus) / len(consensus)
        joined: set[int] = set()
        for g in crossed:
            joined.update((g, g + 1))
        # Ink through three or more gaps in a row on the rule's own line is a rule, not a stem: the staves that show no rule of their own
        # (clipped, faint) are reinforced. A rule through only one or two gaps must ALSO be seen on half the staves it joins.
        ok = (coverage >= 0.75 and len(votes) >= 2 and joined
              and (len(crossed) >= 3 or len(votes & joined) * 2 >= len(joined)))
        return bool(ok), coverage, joined

    # ROADMAP 2.612: this system's own measure of "runs through" -- how its SURE barlines fill each usual gap (read only with a switch on)
    broken_share: list[float | None] = [None] * len(cands)
    broken_frac: list[float] = [0.0] * len(cands)
    if reads_fill:
        sure = [i for i, (x, votes, crossed) in enumerate(cands) if x - x_lo >= edge and _through(votes, crossed)[0]]
        sure_fill = {}
        for g in consensus:
            vals = [fills_of[i][g] for i in sure if fills_of[i][g] is not None]
            sure_fill[g] = float(np.median(vals)) if vals else None
        if sure and all(v for v in sure_fill.values()):
            for i in range(len(cands)):
                r = [(fills_of[i][g] or 0.0) / sure_fill[g] for g in sorted(consensus)]
                broken_share[i] = min(r)
                broken_frac[i] = sum(1 for v in r if v >= BROKEN_RULE_SHARE_OF_SURE) / len(r)

    def _runs_through_broken(i: int) -> bool:
        return broken_share[i] is not None and broken_share[i] >= BROKEN_RULE_SHARE_OF_SURE

    def _line(i: int, x: int, votes, what: str, **kw) -> None:
        if census is not None:
            census.append({"x": int(x), "n_votes": len(votes), "n_staves": n, "what": what,
                           "worst_gap_share_of_sure": None if broken_share[i] is None else round(broken_share[i], 3),
                           "gaps_at_share": round(broken_frac[i], 3), **kw})

    # "Nearer than a bar can be" (ROADMAP 2.612 r2), read the same way for both switches: nearer a SURE barline (a through-ink column) than
    # this system's narrowest bar between two sure barlines. Sized from the system's own sure barlines only, so a broken-read candidate
    # never narrows it.
    sure_x = sorted(x for x, votes, crossed in cands if x - x_lo >= edge and _through(votes, crossed)[0]) if reads_fill else []
    narrowest = min((b - a for a, b in zip(sure_x, sure_x[1:])), default=None)

    def _nearest_sure(x: int):
        return min((abs(x - r) for r in sure_x), default=None)

    # switch 1's candidates and what the never says of each: "read", "beside" (a row of stems right beside a real barline is never a
    # second barline -- switch 1 obeys it too), "unsettled" (the nearness cannot be read: fewer than two sure barlines, or two broken
    # candidates nearer each other than a bar can be -- the rule does not pick; both left as today, counted)
    broken_fate: dict[int, str] = {}
    if may_break:
        bc = [i for i, (x, votes, crossed) in enumerate(cands)
              if x - x_lo >= edge and not _through(votes, crossed)[0] and len(votes) / n > 0.5 and _runs_through_broken(i)]
        for i in bc:
            x = cands[i][0]
            near = _nearest_sure(x)
            if narrowest is None or near is None:
                broken_fate[i] = "unsettled"
            elif near < narrowest and BROKEN_NEVER_BESIDE_A_BARLINE:
                broken_fate[i] = "beside"
            else:
                broken_fate[i] = "read"
        for i in bc:
            for j in bc:
                if i != j and broken_fate[i] != "beside" and broken_fate[j] != "beside" and narrowest is not None \
                        and abs(cands[i][0] - cands[j][0]) < narrowest and BROKEN_NEVER_BESIDE_A_BARLINE:
                    broken_fate[i] = "unsettled"

    # the barlines that run through (sure, and -- with `may_break` -- broken for a word, read): the neighbours a row of stems is measured against
    running: list[int] = []
    if stems_beside:
        running = sorted(set(sure_x) | {cands[i][0] for i, f in broken_fate.items() if f == "read"})

    for i, (x, votes, crossed) in enumerate(cands):
        if x - x_lo < edge:
            # the system's header column (brace, bracket, opening rule, clef): no bar stands here, `_measure_x_boundaries` drops it
            # whatever; this reader leaves what the old rule did.
            continue
        ok, coverage, joined = _through(votes, crossed)
        if ok:
            out.append(x)
            ev[x] = {"n_votes": len(votes), "coverage": round(coverage, 3),
                     "span": "through_system" if len(crossed) == n - 1 else "through_group",
                     "staff_indices": [ordered[i_].staff_index for i_ in sorted(joined)],
                     "reinforced": [ordered[i_].staff_index for i_ in sorted(joined - votes)]}
            _bump(counts, "n_barline_columns_through_ink")
            _bump(counts, "n_barline_columns_reinforced_staves", len(joined - votes))
            if not was_cut(x):
                _bump(counts, "n_barline_columns_added_missed")
            continue
        frac = len(votes) / n
        if may_break and frac > 0.5:
            fate = broken_fate.get(i)
            if fate == "beside":
                # a row of stems right beside a real barline is never a second barline: left as today, counted
                _bump(counts, "n_barline_columns_broken_beside_a_barline")
                near = _nearest_sure(x)
                _line(i, x, votes, "broken_beside_a_barline", was_cut=was_cut(x), beside_sp=round(near / sp_sys, 2),
                      narrowest_bar_sp=round(narrowest / sp_sys, 2))
            elif fate == "unsettled":
                _bump(counts, "n_barline_columns_broken_unsettled")
                _line(i, x, votes, "broken_unsettled", was_cut=was_cut(x))
            elif fate == "read":
                # a barline the printer breaks for a word: it runs top line to bottom line on the staves and through every usual gap
                span_staves: set[int] = set(votes)
                for g in consensus:
                    span_staves.update((g, g + 1))
                out.append(x)
                ev[x] = {"n_votes": len(votes), "coverage": round(coverage, 3),
                         "span": "through_system" if len(consensus) == n - 1 else "through_group",
                         "staff_indices": [ordered[i_].staff_index for i_ in sorted(span_staves)],
                         "reinforced": [ordered[i_].staff_index for i_ in sorted(span_staves - votes)],
                         "reason": "system_column_broken_for_a_word"}
                _bump(counts, "n_barline_columns_broken_for_a_word")
                if not was_cut(x):
                    _bump(counts, "n_barline_columns_added_missed")
                near = _nearest_sure(x)
                _line(i, x, votes, "broken_for_a_word", was_cut=was_cut(x),
                      nearest_sure_in_narrowest_bars=None if (near is None or not narrowest) else round(near / narrowest, 3))
                continue
            elif broken_frac[i] >= 0.75:
                # fills most of the usual gaps but leaves one under the share: the rule cannot tell -- kept as today, counted
                _bump(counts, "n_barline_columns_broken_near_miss")
                _line(i, x, votes, "broken_near_miss", was_cut=was_cut(x))
        if frac < 0.5 or (frac > 0.5 and not crossed):
            if was_cut(x):
                _bump(counts, "n_barline_columns_rejected_no_through_ink")
            if frac > 0.5:
                _line(i, x, votes, "refused_no_gap_holds_it", was_cut=was_cut(x))
            continue
        if was_cut(x):
            if stems_beside and not _runs_through_broken(i):
                near = min((abs(x - r) for r in running), default=None)
                if near is not None and narrowest is not None and near < narrowest:
                    # a row of stems right beside a real barline is never a second barline
                    _bump(counts, "n_barline_columns_stems_beside_a_barline")
                    _line(i, x, votes, "stems_beside_a_barline", beside_sp=round(near / sp_sys, 2),
                          narrowest_bar_sp=round(narrowest / sp_sys, 2),
                          nearest_sure_in_narrowest_bars=round(near / narrowest, 3))
                    continue
            if stems_beside and not was_cut_today(x):
                # the old rule's blind tie-break dropped it today; neither the ink nor a neighbour settles it -- kept as today, counted
                _bump(counts, "n_barline_columns_close_pair_unsettled")
                _line(i, x, votes, "close_pair_unsettled")
                continue
            out.append(x)
            ev[x] = {"n_votes": len(votes), "coverage": round(coverage, 3), "span": "per_staff",
                     "staff_indices": [ordered[i_].staff_index for i_ in sorted(votes)], "reinforced": []}
            _bump(counts, "n_barline_columns_abstained")
            _line(i, x, votes, "abstained_kept")
        elif frac > 0.5:
            _line(i, x, votes, "refused_old_rule_did_not_cut")
    for a in today:
        if a - x_lo < edge:
            out.append(a)
            ev[a] = {"n_votes": 0, "coverage": 0.0}
    out.sort()
    return out, ev


def _drop_close_outliers(xs: list[int]) -> list[int]:
    """Given a sorted list of barline x's on a system, drop entries that
    create gaps much smaller than the median gap (likely false positives).

    Conservative: only applies when there are ≥6 barlines (enough samples
    for median to be meaningful) AND the gap is < 0.35 × median. In real
    music, the shortest legitimate measure is rarely less than ~40% of the
    median. The 0.35 threshold leaves a small margin.

    On WTC and other simple piano scores this filter is a no-op. On dense
    orchestral pages where false positives cluster between real barlines,
    it removes the spurious entries.
    """
    if len(xs) < 6:
        return list(xs)
    arr = list(xs)
    # Iterate until stable, but cap iterations to avoid pathological loops.
    for _ in range(20):
        if len(arr) < 6:
            break
        gaps = [arr[i + 1] - arr[i] for i in range(len(arr) - 1)]
        median_gap = float(np.median(gaps))
        if median_gap <= 0:
            break
        too_small = [(i, gaps[i]) for i in range(len(gaps)) if gaps[i] < 0.35 * median_gap]
        if not too_small:
            break
        i, _ = min(too_small, key=lambda t: t[1])
        # Drop the member whose OTHER neighbor gap is also abnormally small
        # (likely the spurious entry). Default: drop the left entry.
        left_neighbor_gap = gaps[i - 1] if i - 1 >= 0 else median_gap
        right_neighbor_gap = gaps[i + 1] if i + 1 < len(gaps) else median_gap
        if right_neighbor_gap < left_neighbor_gap:
            arr.pop(i + 1)
        else:
            arr.pop(i)
    return arr


# ─── Per-measure cell extraction ─────────────────────────────────────────────


FIRST_BAR_AT_OPENING_RULE_ENV = "OMR_FIRST_BAR_AT_OPENING_RULE"

#: How far the opening rule may stand from where the staff lines begin: less than the room a first bar needs for its clef, key and
#: meter. The number beside the rule, never the rule: measured 2026-12-13 (ROADMAP 2.479 step 0) the opening rule stands 0.3-1.35
#: spaces right of the staff-line ends on Brahms (53 system starts), 0.9-1.3 on Litolff (31), -0.35-0.41 on Jurgenson (4), 1.1-2.2 on
#: Simrock (10) and 2.0-2.2 on Novello (4); the nearest real first barline stands 14.9 (Litolff), 19.7 (Brahms), 19.3 (Jurgenson),
#: 18.5 (Simrock), 26.7 (Novello) spaces from them. It is the page-wide pass's own header column (`_system_barline_columns`: `edge`).
OPENING_RULE_REACH_SPACES = 4.0


def _first_bar_at_opening_rule_enabled() -> bool:
    """ROADMAP 2.479: `OMR_FIRST_BAR_AT_OPENING_RULE`, default ON (landed 2026-12-14; deny-list: unset = ON, 0/false/no/off/empty disables). SHARED extraction, a bug fix under both readers
    (LEGACY frozen: no new mechanism there)."""
    return os.environ.get(FIRST_BAR_AT_OPENING_RULE_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")


def _first_bar_at_opening_rule(
    x_lo: int, xs: list[int], staves: list[Staff], spacing: float, counts: dict[str, int] | None = None,
) -> tuple[int, int | None]:
    """ROADMAP 2.479 (flag `OMR_FIRST_BAR_AT_OPENING_RULE`, default OFF): THE FIRST BAR OF A LINE BEGINS AT THE LINE'S OPENING RULE.

    The rule, as a musician says it: a line of score opens with one rule joining all its staves at the left (beside the bracket and
    braces), and the staff lines begin at that rule. The first bar is everything from there to the first barline. NEVER a bar made of the
    sliver of staff lines between their tips and the opening rule; NEVER a first bar that begins in its own middle because some staves'
    lines came out broken; where no opening rule is read (a staff alone, or no rule in the system's columns) nothing changes.

    THE MARK: the system's LEFTMOST barline column as the page-wide pass read it (`detect_barlines`), counted as the opening rule only where
    the staff lines begin at it -- at least two staves' lines start at or left of it, their median start less than
    `OPENING_RULE_REACH_SPACES` before it (no clef, key and meter fit there, so no barline that ends a bar can stand there). Then:
      * the opening rule divides no two bars: it is returned so the caller removes it from the boundaries, counted with the system-edge
        rules it is (on Litolff and Brahms the 2.0-space edge cut already removes it; on Simrock and Novello it stands 2.0-2.2 spaces in
        and was made the end of a stub "bar 1");
      * where the staves' median line start lies more than that reach RIGHT of the opening rule (Simrock p7 s0, p8 s1: thin broken staff
        lines put it 20-25 spaces into the first bar), the line starts where the staves that reach the rule begin -- the first bar is kept
        whole instead of lying in no cell. Otherwise the line's start stays the median line start, exactly as before.
    Boundary named: an opening rule against a real first barline a short bar later (a pickup) -- that barline stands after the clef, key
    and meter, beyond the reach, and is kept; only the leftmost column, the one the staff lines begin at, is the opening rule."""
    if not xs:
        return x_lo, None
    rule = min(xs)
    reach = OPENING_RULE_REACH_SPACES * spacing
    begin = [int(s.x_start) for s in staves if s.x_start <= rule]
    if len(begin) < 2:
        return x_lo, None
    line_start = int(round(float(np.median(begin))))
    if rule - line_start >= reach:
        return x_lo, None
    if x_lo - rule > reach:
        _bump(counts, "n_line_starts_moved_to_opening_rule")
        x_lo = line_start
    return x_lo, rule


def _measure_x_boundaries(
    barlines: list[Barline], staves: list[Staff],
    *, counts: dict[str, int] | None = None,
) -> list[tuple[int, int]]:
    """Given barlines for a system and that system's staves, produce the
    list of (x_start, x_end) per measure.

    The first measure starts at the system's leftmost staff content (the
    staff's x_start, which is the left end of the staff lines) and runs to the
    first barline. Subsequent measures run between barlines. The last measure
    runs from the final barline to the rightmost staff edge.
    """
    if not staves:
        return []
    # The staves of a system are engraved flush — bracketed together and
    # starting at the same x — so the system's edges are a CONSENSUS across its
    # staves, not the extreme. Taking min/max lets a single staff whose line
    # extent came out long (a brace stroke picked up, a margin mark bridged)
    # drag the whole system's left edge out with it, and everything between the
    # false edge and the real one becomes a sliver "measure" holding the clef.
    # Observed on Boléro p.31: one staff of seventeen read 4.5 staff spaces
    # wider than its neighbours and cost that system its clefs.
    x_lo = int(round(float(np.median([s.x_start for s in staves]))))
    x_hi = max(s.x_end for s in staves)
    xs = sorted({bl.x for bl in barlines})
    # Drop barlines that coincide with the system edges: the rule closing the
    # system, and the one opening it as part of the bracket. Neither divides
    # two measures, and treating the opening one as a boundary manufactures a
    # sliver "measure" a couple of staff spaces wide in front of the real
    # first measure — which then swallows the clef, since the clef sits in
    # exactly that strip.
    #
    # The margin scales with the staff because that is what it is really
    # measuring: engravers set the opening rule a small fraction of a staff
    # space from the line start, but "small" in pixels depends on the print
    # size and the DPI (observed at 1.5 staff spaces on Boléro, where a fixed
    # 10px margin missed it). Two staff spaces is far wider than any opening
    # rule's offset and far narrower than the narrowest real measure.
    spacing = float(np.median([s.line_spacing_px for s in staves]))
    opening_rule = None
    if _first_bar_at_opening_rule_enabled():
        x_lo, opening_rule = _first_bar_at_opening_rule(x_lo, xs, staves, spacing, counts)
    edge_margin = max(10, int(round(2.0 * spacing)))
    n_before_edge_filter = len(xs)
    xs = [x for x in xs if x != opening_rule and x > x_lo + edge_margin and x < x_hi - edge_margin]
    # The system's opening and closing rules, which divide no two measures.
    # Expected to be 0-2 per system; more than that means the system's edges
    # were measured wrong and real barlines are being eaten.
    _bump(counts, "n_barlines_dropped_at_system_edge",
          n_before_edge_filter - len(xs))
    boundaries: list[tuple[int, int]] = []
    prev = x_lo
    for x in xs:
        boundaries.append((prev, x))
        prev = x
    # Trailing tail: from the final barline to x_hi. A tail much narrower than
    # a real measure is usually the strip between the score's final barline and
    # the end of the staff lines, which holds nothing and is not a measure.
    #
    # It is not, however, safe to DISCARD it. Doing so assumes the last
    # detected barline is the last real one, and when a spurious barline is
    # detected near the end of a system — two stems that happen to align across
    # the staves will do it — everything after it is silently deleted from the
    # page. Measured on WTC p.6 system 2: a false barline at x=4476 (no ink
    # crosses the staves there; the notes on either side merely line up) made
    # the last 340px its tail, and the notes standing in it never reached the
    # detector. The measure COUNT was right, so nothing downstream could tell.
    #
    # So absorb the tail into the last measure instead. When the assumption
    # holds, the cost is a sliver of blank paper on one cell; when it does not,
    # the music is still there.
    widths = [x1 - x0 for (x0, x1) in boundaries]
    tail_width = x_hi - prev
    if boundaries and widths:
        median_w = sorted(widths)[len(widths) // 2]
        if tail_width >= median_w * 0.20:
            boundaries.append((prev, x_hi))
        else:
            last_start, _ = boundaries[-1]
            boundaries[-1] = (last_start, x_hi)
            # Not a deletion of music — the tail is ABSORBED, deliberately, so
            # notes standing past a spurious final barline still reach the
            # detector (WTC p.6 system 2). Counted because it is still a
            # boundary removed, and a page with many of them has a barline
            # problem at its right edge.
            _bump(counts, "n_measure_tails_absorbed")
    else:
        boundaries.append((prev, x_hi))
    return boundaries


def _upscale_to_canonical(
    cell: np.ndarray, staff_span_px: int, staff_line_ys_local: list[int],
    max_width: int,
) -> tuple[np.ndarray, float, list[int]]:
    """Upscale a measure cell so its staff span equals CANONICAL_STAFF_SPAN_PX.
    If the resulting width would exceed `max_width`, scale by width instead
    (so the staff stays smaller than canonical but the cell fits the budget).
    Returns (image, scale_factor, new_staff_line_ys)."""
    if staff_span_px <= 0:
        return cell, 1.0, staff_line_ys_local

    h, w = cell.shape[:2]
    scale_by_height = CANONICAL_STAFF_SPAN_PX / staff_span_px
    new_w = int(w * scale_by_height)
    if new_w > max_width:
        scale = max_width / w
    else:
        scale = scale_by_height

    new_w = int(w * scale)
    new_h = int(h * scale)
    interp = cv2.INTER_CUBIC if scale >= 1.0 else cv2.INTER_AREA
    out = cv2.resize(cell, (new_w, new_h), interpolation=interp)
    new_line_ys = [int(round(y * scale)) for y in staff_line_ys_local]
    return out, scale, new_line_ys


def _neighbour_room(pws: PageWithStaves, staff: Staff) -> tuple[float, float]:
    """Px from this staff's top and bottom lines to the nearest neighbouring
    staff line, above and below. `inf` where there is no neighbour that side,
    which the caller clamps to the ceiling.

    Page order rather than system order on purpose: a staff at the foot of one
    system and one at the head of the next are far apart, so the gap is large
    and the ceiling applies anyway — while a page whose systems interleave
    badly still gets a cell that stays off its neighbour's lines.
    """
    above = below = float("inf")
    for other in pws.staves:
        if other is staff or len(other.line_ys) < 5:
            continue
        if other.bottom_y <= staff.top_y:
            above = min(above, float(staff.top_y - other.bottom_y))
        elif other.top_y >= staff.bottom_y:
            below = min(below, float(other.top_y - staff.bottom_y))
    return above, below


# ─── Localizing a cell's staff-line grid to the ink under it ─────────────────
#
# `Staff.line_ys` is five ideal horizontal rows fitted across the staff's whole
# width (`types.Staff`), and `_build_measure_cell` copies those five constants
# into every one of the staff's cells. On a SCAN the printed staff tilts or
# bows: measured over 7 staves of 5 editions, the residual (printed − modeled)
# is a smooth ramp, near zero mid-staff and 8–17 page px at the ends — 0.3–0.65
# staff spaces (`benchmarks/omr-cell-grid-tilt-2026-09/FINDINGS.md`). Half a
# space is the distance from a line to the space beside it, so an end-of-staff
# cell's stored grid can name the wrong slot for every note in the bar, and
# `pitch_resolver` reads exactly these per-cell rows.
#
# So the staff-level model stays as it is — five ideal rows, one description of
# the whole staff — and only the PER-CELL copy is moved onto the ink beneath
# that cell. `header_ink.refine_staff_lines_in_cell` does exactly this for
# HEADER cells already, and measured the fault's shape there: the staff is
# DISPLACED, not distorted, so one rigid offset for all five rows is the right
# correction — and it is also all the canonical cell frame can express without
# changing the span every cell is normalised by.
#
# ⚠️ THE FIVE ROWS ARE SLID AS ONE COMB, NOT MEASURED ONE AT A TIME, and the
# reason is the largest case in the corpus. Following each line to its own
# nearest ink (`header_ink.trace_staff_line`, re-seeded to extend its reach)
# agrees with the hand-traced residual to within 0.08 spaces on six of the
# seven flagged cells — and on the seventh, Dvořák 9 p.8 staff 4 at −0.55
# spaces, it ALIASES: past half a space the nearest printed line to a modeled
# row is the row BELOW it, some of the five lock onto their neighbours and some
# do not, and the five offsets it returns spread 20.5 px against 0.5–2.0 px on
# every coherent case. It answered +0.32 where the truth is −0.55 — a
# correction 0.87 spaces the wrong way, worse than leaving the grid alone.
# Sliding the whole comb cannot alias inside a bound smaller than one spacing,
# because moving a five-line comb by a spacing leaves only four of its rows on
# a printed line.
#
# Measured cost, and why this is behind a flag rather than shipped:
# `benchmarks/omr-cell-grid-tilt-2026-09/RESULTS_TILT_COST.md`. It recovers
# every displacement traced by hand and moves the scan e2e benchmark by 4 edits
# of 7894 — because 0.4% of that benchmark's cells are affected against 8–16%
# of pages sampled deeper into the same editions. A null result on a corpus
# without the defect is not evidence either way.
ENV_CELL_LINE_TRACE = "OMR_CELL_LINE_TRACE"

# ─── One-line percussion staves ──────────────────────────────────────────────
#
# `staff_detector._single_line_staff_rows` finds the single printed rule a
# percussion part is written on; `extract_measures` then drops it, so the staff
# reaches no cell, no detection, no export. That filter is documented and it is
# not free to remove: three of its four stated reasons are still live (see
# `_admit_one_line_staves`).
#
# OFF by default. With it on, a one-line staff gets a measure cell whose
# canonical frame is sized from the PAGE's staff spacing rather than from its
# own (absent) five-line span — `_cell_span_px` — so its cell enters the
# detector at the same scale as its neighbours' and nothing downstream has to
# know it is short. Its `staff_line_ys_canonical` still carries exactly ONE
# row, which is what makes every geometric reader that needs five abstain
# rather than guess: `pitch_resolver.pitch_for_notehead` returns None,
# `clef_geometry.line_named_by` returns None, `transcribe._staff_geometry`
# returns None.
#
# What it does NOT do: read the percussion. An unpitched notehead never
# survives into an event (`voicing._is_pitched_notehead`), so the staff exports
# as measures of rest. See benchmarks/omr-one-line-staves-2026-09/FINDINGS.md.
ENV_ONE_LINE_STAVES = "OMR_ONE_LINE_STAVES"

# How far the comb may slide. Bounded BELOW one spacing on purpose — that is
# what makes aliasing unreachable rather than merely unlikely — and above the
# 0.65 spaces of the largest displacement measured.
CELL_LINE_MAX_SHIFT_SPACES = 0.75

# At the winning shift, this much of the cell's width must be inked at
# `CELL_LINE_MIN_ROWS_COVERED` of the five rows. This is the coherence test
# that replaces per-line matching's missing one: it asserts that printed staff
# lines really are there, so a cell whose profile is dominated by a beam or a
# chord — one strong row, not a comb — abstains instead of dragging its grid
# onto the glyph.
CELL_LINE_MIN_ROW_COVERAGE = 0.45

# ⚠️ FOUR OF FIVE, NOT ALL FIVE, and requiring all five threw away a correct
# answer on one of the two labels this whole thread exists to have prevented.
# `brahms1-p2-sys1-s20-m6` (FINDINGS §3's second silent wrong label) fits at
# −0.436 spaces against a hand-measured −0.40, with row coverage
# [1.00, 1.00, 0.374, 1.00, 1.00] — because the staff's own modeled rows are
# unevenly spaced (gaps 27, 22, 33, 28 px at spacing 27.5), so one comb row
# cannot sit on the print at ANY shift. The staff is not merely displaced
# there; phase 1's fit is itself distorted, and a rigid comb inherits that.
# Four rows agreeing at 1.00 is overwhelming evidence of a staff either way.
# This does not reopen the narrow-cell alias, which passes coverage on all
# five rows and is refused by width instead.
CELL_LINE_MIN_ROWS_COVERED = 4

# Below this, the fit has measured nothing — the comb is scored at integer
# page rows, so a one-pixel "displacement" is its own quantization. Measured on
# the engraved Beethoven fixture, a LilyPond page whose staves are straight by
# construction: 32 of its 144 cells answer a non-zero shift and the largest is
# 0.024 spaces, which is exactly 1 px at that spacing. Refusing those is what
# makes the engraved control a no-op that can be PROVED rather than hoped for,
# and it forfeits nothing on the scan side, where every displacement measured
# by hand is 8–17 px.
CELL_LINE_MIN_SHIFT_SPACES = 0.05

# A cell this narrow has too little horizontal evidence to fit a comb to, and
# it aliases rather than failing quietly. Measured on the scan corpus with the
# shift bound deliberately raised past a spacing: every cell that then answered
# beyond half a space is 2.2–3.7 staff spaces wide, they cluster within a few
# percent of ±1.0 SPACING, and their row coverage is 1.00 — so the coherence
# test cannot see it. It is the comb sliding a whole line: four of its five
# rows still land on a printed line, and in a narrow cell nothing else votes.
# Six of them are Dvořák's brace cells, the system furniture that
# `benchmarks/omr-scan-e2e-2026-09/RESULTS.md` §1 measures at 2.2 spaces.
# The shift bound already refuses a full-spacing alias; this refuses the
# partial ones it would let through, and every displacement measured by hand
# lives in a cell 9 spaces wide or wider.
CELL_LINE_MIN_WIDTH_SPACES = 4.0

# ─── ROADMAP 2.57: find the five lines IN the cell, do not shift the comb ─────
#
# `OMR_CELL_LINE_FIND` (default ON since 2026-10-06, Sean; deny-list). The staff-wide
# `line_ys` are one y per line from a whole-page profile after one deskew
# angle; at the far end of a tilted staff they can sit a whole spacing off the
# ink. A capped SHIFT of the recorded comb cannot fix that: a comb one spacing
# over still has four of its five rows on printed lines, so it locks one line
# over (verify-staff-line-offsets 2026-10-06: 21 Litolff bars, 1 Brahms, every
# head in them two steps wrong).
#
# THE RULE (stated before it was run). The cell is cropped with a 4 sp pad, so
# the printed staff is inside it however far the recorded lines are off.
#   1. Row profile across the cell's whole width, columns that hold a stem or
#      barline (more than `FIND_TALL_COLUMN_SPACES` of ink inside the search
#      band) left out: coverage(y) = fraction of the remaining columns inked.
#   2. Choose the SET of exactly five rows, evenly spaced at the staff's own
#      spacing (+-`FIND_SPACING_TOLERANCE`), every one with coverage
#      >= `FIND_LINE_COVERAGE` (0.70: a printed line is solid across the cell;
#      a slur or beam smears to 0.4-0.6), maximising the summed coverage.
#   3. WHITE one spacing above the top and one below the bottom (coverage under
#      `FIND_LINE_COVERAGE` there), so an extra line cannot pass for an end
#      line. A comb one line over fails this, which is the point.
#   4. The shift is the mean of (found row - recorded row), rigid as before.
#   5. A cell whose existing (capped) comb already has all five rows on ink
#      keeps it -- a comb one line over never does --, an answer within
#      `FIND_KEEP_PX` (1 px, the grid's own quantisation) of the capped one is
#      not a move, and the found rows must
#      sit on a straight line to within 0.1 sp (they are the printed lines).
#   Not found (cell too narrow, a beam or text where a line should be): the
#   existing capped shift answers and the cell says so (`line_grid_found`:
#   False in its provenance).
ENV_CELL_LINE_FIND = "OMR_CELL_LINE_FIND"
CELL_LINE_FIND_TALL_COLUMN_SPACES = 4.5
CELL_LINE_FIND_SPACING_TOLERANCE = 0.08
CELL_LINE_FIND_LINE_COVERAGE = 0.70
CELL_LINE_FIND_SEARCH_SPACES = 2.0
CELL_LINE_FIND_KEEP_PX = 1


def _cell_line_find_enabled() -> bool:
    """`OMR_CELL_LINE_FIND` env; ON by default since 2026-10-06 (ROADMAP 2.57,
    Sean on the sheet: "working perfectly"). Deny-list, so a typo leaves the
    default in force."""
    raw = os.environ.get(ENV_CELL_LINE_FIND, "1").strip().lower()
    return raw not in {"0", "", "false", "no", "off"}


def _row_profile(binary, ys, spacing, lo, hi):
    """(coverage per row, band_lo): the fraction of the cell's columns inked at
    each row, columns holding a stem or barline left out. None if too little
    is left to say anything."""
    height = binary.shape[0]
    search = int(round(CELL_LINE_FIND_SEARCH_SPACES * spacing))
    band_lo = max(0, min(ys) - search - int(round(spacing)) - 3)
    band_hi = min(height, max(ys) + search + int(round(spacing)) + 4)
    if band_hi - band_lo < 6 * spacing:
        return None
    ink = (binary[band_lo:band_hi, lo:hi] == 0)
    keep = ~(ink.sum(axis=0) > CELL_LINE_FIND_TALL_COLUMN_SPACES * spacing)
    if keep.sum() < max(10, 0.4 * (hi - lo)):
        return None
    return ink[:, keep].mean(axis=1), band_lo


def _comb_inked(binary, ys, spacing, lo, hi) -> bool:
    """True if every one of the five rows `ys` is a printed line across the
    cell (coverage >= `FIND_LINE_COVERAGE`). A comb one line over is not."""
    prof = _row_profile(binary, ys, spacing, lo, hi)
    if prof is None:
        return False
    cov, band_lo = prof
    n = cov.shape[0]
    for y in ys:
        r = int(round(y)) - band_lo
        a, b = max(0, r - 1), min(n, r + 2)
        if a >= b or float(cov[a:b].max()) < CELL_LINE_FIND_LINE_COVERAGE:
            return False
    return True


def _find_five_lines(binary, ys, spacing, lo, hi):
    """The five printed line rows in columns lo:hi as a list of page rows, or
    None -- see the rule above."""
    prof = _row_profile(binary, ys, spacing, lo, hi)
    if prof is None:
        return None
    cov, band_lo = prof
    n = cov.shape[0]

    def line_cov(r: int) -> float:
        a, b = max(0, r - 1), min(n, r + 2)
        return float(cov[a:b].max()) if a < b else 0.0

    best = None  # (score, -|shift|, rows)
    d_lo = int(round(spacing * (1 - CELL_LINE_FIND_SPACING_TOLERANCE)))
    d_hi = int(round(spacing * (1 + CELL_LINE_FIND_SPACING_TOLERANCE)))
    raw_mid = (ys[0] + ys[-1]) / 2.0
    for d in range(d_lo, d_hi + 1):
        for r0 in range(int(round(spacing)) + 2, n - 5 * d - 2):
            rows = [r0 + k * d for k in range(5)]
            covs = [line_cov(r) for r in rows]
            if min(covs) < CELL_LINE_FIND_LINE_COVERAGE:
                continue
            if (line_cov(r0 - d) >= CELL_LINE_FIND_LINE_COVERAGE
                    or line_cov(rows[-1] + d) >= CELL_LINE_FIND_LINE_COVERAGE):
                continue
            # refine each row to the local coverage peak (line centre)
            score = sum(covs)
            mid = band_lo + (rows[0] + rows[-1]) / 2.0
            key = (round(score, 4), -abs(mid - raw_mid))
            if best is None or key > best[0]:
                best = (key, rows)
    if best is None:
        return None
    out = []
    half = max(2, int(round(0.4 * spacing)))
    for r in best[1]:
        a, b = max(0, r - half), min(n, r + half + 1)
        seg = cov[a:b] >= 0.5          # the line's own run (its centre = (first+last)/2)
        idx = np.flatnonzero(seg)
        centre = a + (r - a if not len(idx) else (idx.min() + idx.max()) / 2.0)
        out.append(band_lo + float(centre))
    # the rows must be the printed lines themselves: evenly spaced to within
    # a tenth of a spacing of their own straight-line fit
    k = np.arange(5)
    fit = np.polyval(np.polyfit(k, out, 1), k)
    if np.max(np.abs(np.array(out) - fit)) > 0.1 * spacing:
        return None
    return out


def _cell_line_trace_enabled() -> bool:
    """`OMR_CELL_LINE_TRACE` env; ON by default since 2026-09-04. Priced on
    the widened scan gate the day it became possible: pooled 0.8387 -> 0.8345
    (-233 edits, -217 on exactly the three tilted rows, 8.6% of pooled cells
    past the parity-flip line vs the old corpus's 0.4%); engraved is a no-op
    by construction, byte-identical A/B. Set 0/false/no/off to disable.
    benchmarks/omr-cell-grid-tilt-2026-09/WIDENED_PRICING_2026-09-04.md."""
    raw = os.environ.get(ENV_CELL_LINE_TRACE, "").strip().lower()
    return raw not in {"0", "false", "no", "off"}


def _admit_one_line_staves() -> bool:
    """`OMR_ONE_LINE_STAVES` env; OFF by default. See ENV_ONE_LINE_STAVES.

    The `len(line_ys) >= 5` filter this flag relaxes guards four things, and
    only ONE of them is relaxed here:

    1. `detect_barlines`' vote — a staff two spaces tall answers "barline" for
       any stem that crosses it, and it moves the denominator of a fraction.
       STILL FILTERED, unconditionally: a percussion rule's barlines come from
       the system it sits in.
    2. `_measure_x_boundaries`' system edges — a median over `x_start` and a
       max over `x_end`. A percussion rule is set to the page margins, not to
       the staves' own content edge, so admitting it moves every five-line
       staff's measure boundaries. STILL FILTERED, unconditionally.
    3. `_find_internal_barline_candidates`' kernel, sized from the staff span:
       span 0 makes it 1x0 and OpenCV raises. STILL FILTERED, unconditionally.
    4. The CELL, which is canonicalised by the staff's five-line span. This is
       the one the flag opens, and `_cell_span_px` is what makes it safe.
    """
    raw = os.environ.get(ENV_ONE_LINE_STAVES, "").strip().lower()
    return raw in {"1", "true", "yes", "on"}


def _cell_span_px(staff: Staff) -> int:
    """The span a cell is canonicalised by — `CANONICAL_STAFF_SPAN_PX / this`
    is the scale every downstream reader sees.

    A five-line staff answers with its own printed span. A one-line percussion
    rule has none, and `_upscale_to_canonical` reads a span of 0 as "do not
    scale" — which would hand the detector a cell at page resolution while
    every other cell on the page arrives at 400px span. That is precisely the
    inference-scale fault `benchmarks/omr-detector-scale` measured, so the
    scale is reconstructed instead: four spaces of the page's own staff
    spacing is what a five-line staff on this page spans, and
    `Staff.line_spacing_px` already answers a one-line staff with exactly that
    number (`nominal_line_spacing_px`, set at detection time).

    Returns 0 where there is no spacing to reconstruct from, which
    `_upscale_to_canonical` and the callers treat as "abstain".
    """
    if len(staff.line_ys) >= 2:
        return staff.span_px
    return int(round(4.0 * staff.line_spacing_px))


def _cell_line_offset(
    pws: PageWithStaves, staff: Staff, x0: int, x1: int
) -> tuple[int, dict] | None:
    """The cell's grid shift: the capped comb shift (below), and, with
    `OMR_CELL_LINE_FIND` on, the five lines FOUND in the cell where they can
    be (ROADMAP 2.57). A cell whose capped comb already
    has all five rows on ink keeps it; where nothing is found the capped answer stands and says so."""
    capped = _cell_line_offset_capped(pws, staff, x0, x1)
    if not _cell_line_find_enabled():
        return capped
    ys = [int(y) for y in staff.line_ys]
    spacing = float(staff.line_spacing_px)
    height, width = pws.page.binary.shape[:2]
    lo, hi = max(0, int(x0)), min(width, int(x1))
    if len(ys) < 5 or spacing <= 0 or (hi - lo) < max(2.0, CELL_LINE_MIN_WIDTH_SPACES * spacing):
        return capped
    old_shift = capped[0] if capped else 0
    if _comb_inked(pws.page.binary, [y + old_shift for y in ys], spacing, lo, hi):
        return capped          # all five lines already on ink: nothing to find
    found = _find_five_lines(pws.page.binary, ys, spacing, lo, hi)
    if found is None:
        prov = dict(capped[1]) if capped else {}
        prov["line_grid_found"] = False
        return (capped[0], prov) if capped else None
    shift = int(round(sum(f - y for f, y in zip(found, ys)) / 5.0))
    if abs(shift - old_shift) <= CELL_LINE_FIND_KEEP_PX:
        return capped          # one pixel is the grid's own quantisation
    if abs(shift) < CELL_LINE_MIN_SHIFT_SPACES * spacing:
        return None
    return shift, {
        "offset_px": shift,
        "offset_spaces": round(shift / spacing, 3),
        "rows_covered": 5,
        "min_row_coverage": CELL_LINE_FIND_LINE_COVERAGE,
        "line_grid_found": True,
    }


def _cell_line_offset_capped(
    pws: PageWithStaves, staff: Staff, x0: int, x1: int
) -> tuple[int, dict] | None:
    """How far this cell's printed staff sits from the rows the page-wide fit
    assigned it, in page pixels — `(offset, provenance)`, or None to abstain.

    Positive means the print sits BELOW the model. One number for all five
    rows; see the section comment above for why rigid, and why a comb.
    """
    binary = pws.page.binary
    ys = [int(y) for y in staff.line_ys]
    spacing = float(staff.line_spacing_px)
    if len(ys) < 5 or spacing <= 0:
        return None
    height, width = binary.shape[:2]
    lo, hi = max(0, int(x0)), min(width, int(x1))
    if (hi - lo) < max(2.0, CELL_LINE_MIN_WIDTH_SPACES * spacing):
        return None

    limit = int(round(CELL_LINE_MAX_SHIFT_SPACES * spacing))
    band_lo = max(0, min(ys) - limit - 2)
    band_hi = min(height, max(ys) + limit + 3)
    if band_hi - band_lo < 5:
        return None
    # Phase 1's binary is 0=ink. Per-row ink counts over the cell's own columns
    # — a printed line spans the cell's whole width, so it is a peak here
    # however much glyph ink sits on top of it.
    row_ink = (binary[band_lo:band_hi, lo:hi] == 0).sum(axis=1).astype(float)
    n_rows = row_ink.shape[0]
    cell_width = float(hi - lo)

    def rows_at(shift: int) -> list[int]:
        return [y + shift - band_lo for y in ys]

    def bands_at(shift: int) -> list[tuple[int, int]]:
        return [(max(0, r - 1), min(n_rows, r + 2)) for r in rows_at(shift)]

    def score(shift: int) -> float:
        return sum(float(row_ink[a:b].sum()) for a, b in bands_at(shift) if a < b)

    # Ties go to the SMALLER move: "do not move without a reason" is the whole
    # posture here, and on a cell whose grid is already right the modeled rows
    # and a neighbouring shift can score identically.
    best_shift = max(range(-limit, limit + 1), key=lambda s: (score(s), -abs(s)))
    if score(best_shift) <= 0:
        return None
    if abs(best_shift) < CELL_LINE_MIN_SHIFT_SPACES * spacing:
        return None  # nothing measured — see the constant

    coverage = [float(row_ink[a:b].max()) / cell_width if a < b else 0.0
                for a, b in bands_at(best_shift)]
    covered = sum(1 for c in coverage if c >= CELL_LINE_MIN_ROW_COVERAGE)
    if covered < CELL_LINE_MIN_ROWS_COVERED:
        return None  # no staff-line comb under this cell — see the constants

    prov = {
        "offset_px": best_shift,
        "offset_spaces": round(best_shift / spacing, 3),
        "rows_covered": covered,
        "min_row_coverage": round(min(coverage), 3),
    }
    return best_shift, prov


def _build_measure_cell(
    pws: PageWithStaves,
    staff: Staff,
    system_index: int,
    x0: int,
    x1: int,
    measure_index: int,
    max_cell_width: int = MAX_CELL_WIDTH_PX,
    *,
    dropped_counter_key: str = "n_measure_cells_dropped_too_narrow",
) -> MeasureCell | None:
    """Crop + canonically-upscale one (staff, x0:x1) cell from the page.

    Shared by `extract_measures` (the initial page-wide scan) and
    `resegment_fused_measures` (local re-split of a single already-flagged
    fused cell) so both paths produce identically-shaped MeasureCell
    objects. Returns None if the x-range is degenerate (<10px wide after
    clamping to the page) — mirrors the "too narrow, skip" guard that used
    to live inline in extract_measures.
    """
    rgb = pws.page.rgb
    binary = pws.page.binary
    spacing = max(1.0, staff.line_spacing_px)
    clearance = CELL_NEIGHBOUR_CLEARANCE_SPACES * spacing
    room_above, room_below = _neighbour_room(pws, staff)
    ceiling = PAD_MAX_STAFF_LINES * spacing

    def grown(default_spaces: float, room: float) -> tuple[float, int]:
        """One side's pad, as (staff spaces, page px).

        The SPACES half is returned rather than divided back out of the pixel
        half downstream: the pixel pad is truncated to an int, so `px/spacing`
        answers 3.998 for a four-space pad and could not be compared to the
        constant it came from. See `MeasureCell.pad_above_staff_lines` for why
        the per-cell value is the one worth keeping.
        """
        if room - clearance >= ceiling:
            return float(PAD_MAX_STAFF_LINES), int(ceiling)
        return float(default_spaces), int(default_spaces * spacing)

    pad_above_spaces, pad_above = grown(PAD_ABOVE_STAFF_LINES, room_above)
    pad_below_spaces, pad_below = grown(PAD_BELOW_STAFF_LINES, room_below)
    y0 = max(0, staff.top_y - pad_above)
    y1 = min(rgb.shape[0], staff.bottom_y + pad_below)
    x0 = max(0, x0)
    x1 = min(rgb.shape[1], x1)
    if x1 - x0 < 10:
        # ⚠️ A dropped cell is a measure that never reaches the detector at
        # all, so this is the highest-consequence deletion in the file and it
        # recorded nothing. `pws` is in hand, so the count goes on the page.
        #
        # The KEY is the caller's, because both entry points reset their own
        # counters on re-entry and a key written by two owners could be reset
        # by one of them after the other had filled it. It is also the better
        # reading: a cell too narrow in the initial page scan is a
        # segmentation fault, one too narrow during re-segmentation is a split
        # that should not have been proposed.
        _bump(pws.deletion_counts, dropped_counter_key)
        return None  # too narrow, skip
    cell_rgb = rgb[y0:y1, x0:x1].copy()
    # Staff line ys in the cell's local coordinate frame.
    #
    # The CROP is deliberately left where the staff-level model put it — only
    # the stored grid localizes. A cell is normalised by its staff's span and
    # padded in staff spaces, so moving the crop would move the canonical frame
    # that every saved box in the labeling batches lives in, for a shift that
    # is a small fraction of a four-space pad.
    line_offset = (
        _cell_line_offset(pws, staff, x0, x1)
        if _cell_line_trace_enabled() else None
    )
    if line_offset is not None:
        shift, line_prov = line_offset
        local_ys = [int(round(y + shift)) - y0 for y in staff.line_ys]
    else:
        line_prov = None
        local_ys = [y - y0 for y in staff.line_ys]
    # `_cell_span_px`, not `staff.span_px`: identical for every five-line
    # staff, and the reconstructed four-space span for a one-line rule.
    page_span = _cell_span_px(staff)
    up_rgb, scale, up_ys = _upscale_to_canonical(
        cell_rgb, page_span, local_ys, max_cell_width,
    )
    # Convert binary slice too, with the same scale, for later use
    cell_bin = binary[y0:y1, x0:x1]
    up_bin = cv2.resize(
        cell_bin,
        (up_rgb.shape[1], up_rgb.shape[0]),
        interpolation=cv2.INTER_NEAREST,
    )

    cell = MeasureCell(
        page_index=pws.page.page_index,
        system_index=system_index,
        staff_index=staff.staff_index,
        measure_index=measure_index,
        image=up_rgb,
        image_no_staff=None,  # filled in by staff_line_removal
        bbox_page_px=(x0, y0, x1, y1),
        staff_line_ys_canonical=up_ys,
        upscale_factor=scale,
        staff_line_thickness_canonical=(
            round(staff.median_line_thickness_px * scale, 3)
            if staff.median_line_thickness_px is not None
            else None
        ),
        # What this cell was actually cut with — `grown()`'s answer for THIS
        # staff's room, never the module constant. See MeasureCell.
        pad_above_staff_lines=pad_above_spaces,
        pad_below_staff_lines=pad_below_spaces,
    )
    # Stash binary on the cell as a side-channel attribute for the
    # staff-line-removal step. (Not part of MeasureCell's formal schema —
    # kept dynamic for now.)
    cell.__dict__["binary"] = up_bin
    # A ONE-LINE staff's cell carries one row, so every consumer that derives
    # the staff-space unit from the GAPS between rows gets nothing and falls
    # back to a constant that was written for a different frame
    # (`line_detection._staff_line_spacing` answers 24.0; a canonical cell's
    # spacing is CANONICAL_STAFF_SPAN_PX / 4 = 100). The unit is known here —
    # it is the page spacing times this cell's own scale — so it is written
    # down rather than guessed at downstream. Absent on every five-line cell,
    # which keeps those consumers byte-identical.
    if len(up_ys) < 2:
        cell.__dict__["staff_line_spacing_canonical"] = float(
            staff.line_spacing_px * scale)
    if line_prov is not None:
        cell.__dict__["line_grid_localized"] = line_prov
        # The frame's own grid — what this exact cell stores with the flag
        # off, by the same arithmetic (`local_ys` then `_upscale_to_canonical`'s
        # ys transform). Localization moves only the stored rows, never the
        # crop, the scale or a pixel of the image (measured 360/360 in
        # benchmarks/omr-cell-grid-tilt-2026-09/RESULTS_TILT_COST.md), so this
        # is what identifies the FRAME across flag states —
        # `recut_cells.frame_mismatch` compares it.
        unlocal = [y - y0 for y in staff.line_ys]
        cell.__dict__["staff_line_ys_canonical_unlocalized"] = (
            unlocal if page_span <= 0
            else [int(round(y * scale)) for y in unlocal]
        )
    return cell


def extract_measures(
    pws: PageWithStaves,
    canonical_staff_span: int = CANONICAL_STAFF_SPAN_PX,
    max_cell_width: int = MAX_CELL_WIDTH_PX,
) -> list[MeasureCell]:
    """Crop one MeasureCell per (staff × measure) on the page, upscaled to
    canonical size for downstream symbol detection."""
    # This call rebuilds the whole cell list, so the census describing that
    # list is rebuilt with it. See "Counter ownership" above.
    _reset_counters(pws.deletion_counts, _EXTRACT_MEASURES_COUNTER_KEYS)
    if not pws.barlines:
        detect_barlines(pws)
    cells: list[MeasureCell] = []

    # Group staves & barlines by system
    # As in `detect_barlines`, one-line percussion staves are skipped. They are
    # detected so that the staves below them keep their slots (see
    # `staff_detector._single_line_staff_rows`); reading their CONTENT is a
    # separate piece of work, because a cell is canonicalised by its staff's
    # five-line span and a single rule has none.
    sys_staves: dict[int, list[Staff]] = {}
    sys_one_line: dict[int, list[Staff]] = {}
    admit_one_line = _admit_one_line_staves()
    for s in pws.staves:
        if len(s.line_ys) >= 5:
            sys_staves.setdefault(s.system_index, []).append(s)
        elif not (admit_one_line and _cell_span_px(s) > 0):
            # A one-line staff refused a cell: either `OMR_ONE_LINE_STAVES` is
            # off, or the rule has no reconstructable four-space span. It keeps
            # its slot (that is why it was detected at all) but contributes no
            # music, and nothing said so.
            _bump(pws.deletion_counts, "n_one_line_staves_excluded_from_cells")
        else:
            # Admitted to the CELL loop only. Deliberately kept out of
            # `sys_staves`, which is also what `_measure_x_boundaries` reads:
            # a percussion rule runs to the page margins, so letting it vote on
            # the system's edges moves every five-line staff's measures.
            sys_one_line.setdefault(s.system_index, []).append(s)
    sys_barlines: dict[int, list[Barline]] = {}
    for bl in pws.barlines:
        sys_barlines.setdefault(bl.system_index, []).append(bl)

    for sys_idx, staves in sys_staves.items():
        bls = sys_barlines.get(sys_idx, [])
        xb = _measure_x_boundaries(bls, staves, counts=pws.deletion_counts)
        for staff in staves + sys_one_line.get(sys_idx, []):
            for m_idx, (x0, x1) in enumerate(xb):
                cell = _build_measure_cell(
                    pws, staff, sys_idx, x0, x1, m_idx,
                    max_cell_width=max_cell_width,
                )
                if cell is not None:
                    cells.append(cell)
    return cells


# ─── Local re-segmentation of fused measures (Phase 1i) ──────────────────────
#
# Problem: on dense orchestral pages, the system-level barline vote in
# `detect_barlines` sometimes misses a real internal barline (faint ink,
# partial staff occlusion, a column that only a minority of staves voted
# for). The result is one over-wide MeasureCell that actually contains 2+
# real measures fused together. transcribe.py already detects this after
# the fact — any cell wider than 2x its staff's median measure width gets
# `phase1_warning` set (see the width check in transcribe.py's per-staff
# loop). Beethoven 5 p15: 18 of 98 measures were such outliers.
#
# Fix: re-run barline detection *inside* each already-flagged wide cell,
# with a lower height threshold (real barlines are sometimes exactly what
# got missed at the global threshold) and a lower cross-staff vote
# requirement (justified because the search window is now narrow — far
# fewer candidate columns, so false positives are much less likely to slip
# through). A candidate is only trusted if the resulting sub-measures all
# land within a plausible width band of the staff's median; otherwise the
# whole split is rejected and the cell is left exactly as Phase 1 produced
# it (still carrying its width outlier, still eligible for phase1_warning
# downstream).
#
# This pass is intentionally narrow in scope:
#   - It NEVER touches a normal-width cell — only cells already flagged as
#     >2x-median outliers are examined at all.
#   - It NEVER changes the global BARLINE_MIN_HEIGHT_FRAC or the global
#     per-system vote thresholds in detect_barlines/_detect_barlines_per_staff.
#   - It is MULTI-STAFF ONLY: a candidate must be voted for by ≥2 staves
#     AND drawn through the inter-staff gap ink (connectivity). Single-staff
#     "systems" (isolated instrument lines, or staff-detector mis-groupings)
#     get no cross-staff corroboration, and the relaxed height test alone is
#     fooled by dense tremolo/beam ink — so they are skipped. (On the
#     Debussy validation set the single-staff path produced the one
#     unverifiable split; every multi-staff split landed on a real barline.)
#   - Barline x-positions are shared by every staff in a system (see
#     `_measure_x_boundaries` — one `xb` list is reused for all staves), so
#     a flagged measure_index is a SYSTEM-level event: candidates are
#     searched using every staff in the system for corroboration, and an
#     accepted split is applied identically to every staff in that system,
#     then measure_index is renumbered sequentially so downstream code
#     (transcribe.py) sees an ordinary 0..N-1 run per staff.
# Together these make it categorically different from (and much safer
# than) globally raising BARLINE_MIN_HEIGHT_FRAC, which over-segmented
# Beethoven 98->162->218 measures (see the tuning note at the top of this
# file) because it fires on *every* cell, not just already-fused ones.

# Height threshold used when searching INSIDE an already-flagged cell.
# Deliberately more lenient than the global BARLINE_MIN_HEIGHT_FRAC (0.80)
# because a faint/partially-obscured barline is a plausible reason Phase 1
# missed it in the first place. Safe to relax here because this function is
# never called on a normal-width cell.
RESEGMENT_MIN_HEIGHT_FRAC = 0.60
# Minimum fraction of staves in the system that must vote for a candidate
# column (vs. up to 0.80 for the global per-system vote in detect_barlines).
# Safe to relax because the search window is a single narrow cell, not the
# whole page, so there are far fewer candidate columns to false-positive on.
RESEGMENT_MIN_VOTE_FRAC = 0.30
# Minimum inter-staff-gap ink continuity (see _intersystem_connectivity) a
# candidate column must show. A genuine barline is drawn through the
# whitespace between staves; a stem or chord-column coincidence is not.
RESEGMENT_MIN_CONNECTIVITY = 0.5
# Matches the >2x-median check transcribe.py uses to set phase1_warning —
# a cell is only a re-segmentation CANDIDATE if it's already flagged there.
RESEGMENT_WIDTH_WARN_FACTOR = 2.0
# Acceptance band (guardrail c): every resulting sub-measure's width must
# land within [MIN_PIECE_FRAC, MAX_PIECE_FRAC] x the staff's median measure
# width, or the whole split is rejected — never emit a sliver, and never
# emit a piece that's still an implausible-width outlier.
RESEGMENT_MIN_PIECE_FRAC = 0.5
RESEGMENT_MAX_PIECE_FRAC = 1.75
# STEERED mode only (a system's true bar count is known and the conservative pass
# left it SHORT): a lower width threshold, so a fused pair of narrowish bars
# (below the 2x flag) is still reconsidered. The upper-width
# guard (MAX_PIECE_FRAC) is dropped under steering — the known count overrides
# the "still an outlier" heuristic — but the sliver floor (MIN_PIECE_FRAC) is
# always kept, and a genuine internal barline (ink) is still required. Bounded:
# never split past the known count.
RESEGMENT_STEER_WIDTH_FACTOR = 1.5


def _find_internal_barline_candidates(
    bin_img: np.ndarray, staves: list[Staff], x0: int, x1: int,
) -> list[int]:
    """Search the narrow window [x0, x1) — a cell transcribe.py already
    flagged as a fused-measure outlier — for internal barlines.

    Uses relaxed per-staff height thresholds (RESEGMENT_MIN_HEIGHT_FRAC)
    plus the same inter-staff connectivity check the global pass uses
    (`_intersystem_connectivity`), scaled down (RESEGMENT_MIN_VOTE_FRAC /
    RESEGMENT_MIN_CONNECTIVITY) to reflect that a narrow, already-suspect
    window has far less room for false positives than a whole page.

    MULTI-STAFF ONLY. A candidate must be corroborated by ≥2 staves of the
    system AND drawn through the inter-staff whitespace (connectivity). A
    single-staff "system" (an isolated instrument line, or a staff-detector
    mis-grouping) has no cross-staff corroboration available, so the only
    discriminator left is the relaxed height test — which dense
    tremolo/beam ink on orchestral pages readily fools. Empirically, the
    single-staff path produced the one unverifiable Debussy split (p9 sys0,
    a dense tremolo staff) while every multi-staff split landed on a real
    barline (e.g. p10 sys4, 7 staves). So we skip single-staff systems
    entirely and lean on connectivity for the rest — that's exactly the
    "consistent across staves of the system" signal a real barline gives.

    Returns accepted x positions, sorted, strictly inside (x0, x1) —
    candidates within BARLINE_MIN_DISTANCE_PX of either edge are dropped
    because those are almost always the cell's OWN bounding barlines
    getting re-detected, not a genuine internal split point.
    """
    n_staves = len(staves)
    if n_staves < 2 or x1 - x0 < 2 * BARLINE_MIN_DISTANCE_PX:
        return []  # single-staff (no corroboration) or too narrow

    all_xs: list[int] = []
    for staff in staves:
        all_xs.extend(
            _detect_barlines_in_window(
                bin_img, staff, x0, x1, RESEGMENT_MIN_HEIGHT_FRAC,
                # Inside a fused cell a competing note stem is the norm, not the
                # exception, so height decides — see _dedup_barline_candidates.
                # The whole-page pass keeps the leftmost rule unchanged.
                prefer="tallest",
            )
        )
    if not all_xs:
        return []
    all_xs.sort()

    # Cluster close x's together (same tolerance the global pass uses).
    x_tolerance = 12
    clusters: list[list[int]] = []
    for x in all_xs:
        if clusters and x - clusters[-1][-1] <= x_tolerance:
            clusters[-1].append(x)
        else:
            clusters.append([x])

    # ≥2 votes always required (a lone staff firing can never carry a
    # split); scale up with system size but keep the floor at 2.
    min_votes = max(2, int(round(RESEGMENT_MIN_VOTE_FRAC * n_staves)))

    accepted: list[int] = []
    for cluster in clusters:
        x_mean = int(round(sum(cluster) / len(cluster)))
        if x_mean <= x0 + BARLINE_MIN_DISTANCE_PX or x_mean >= x1 - BARLINE_MIN_DISTANCE_PX:
            continue  # too close to the cell's own edges
        n_votes = len(cluster)
        # Connectivity is meaningful for ≥2 staves (≥1 inter-staff gap): a
        # real barline is drawn through the gap ink, a coincidental stem
        # column is not.
        connectivity = _intersystem_connectivity(bin_img, staves, x_mean)
        if n_votes >= min_votes and connectivity >= RESEGMENT_MIN_CONNECTIVITY:
            accepted.append(x_mean)
    accepted.sort()
    deduped: list[int] = []
    for x in accepted:
        if not deduped or x - deduped[-1] >= BARLINE_MIN_DISTANCE_PX:
            deduped.append(x)
    return deduped


def majority_bars_by_system(
    cells: list[MeasureCell],
    *,
    min_staves: int = 2,
) -> dict[int, int]:
    """Per system, the bar count held by a strict majority of its staves.

    Every staff in a system is printed against the same barlines, so its staves
    should agree on how many bars the system has. When they do not, the majority
    is the count and a short staff has a fused pair somewhere. That is the same
    reasoning `transcribe._flag_measure_count_inconsistency` uses to FLAG the
    disagreement after detection; computing it here, straight off the cells, is
    what lets `resegment_fused_measures` ACT on it instead — and it needs nothing
    but cell counts, so it runs before a single symbol has been detected.

    Deliberately narrow, because the output steers a split:

    - **Strict majority required.** `mode_k * 2 > total` means the modal group
      holds MORE than half the staves, so the modal count is the unique mode and
      the deviating staves are unambiguously the minority. A 2-2 or 3-3 split
      abstains — there is no basis to call either side wrong.
    - **Systems below `min_staves` abstain.** One staff has no sibling to be
      checked against, and asserting a count from it is circular.
    - **Only the majority is reported**, never a per-staff target, so the caller
      cannot be steered toward a count no staff actually read.

    A system that abstains is simply absent from the result, which
    `resegment_fused_measures` reads as "no expectation here".
    """
    per_staff: Counter[tuple[int, int]] = Counter()
    for c in cells:
        per_staff[(c.system_index, c.staff_index)] += 1

    by_system: dict[int, list[int]] = {}
    for (sys_idx, _staff_idx), n in per_staff.items():
        by_system.setdefault(sys_idx, []).append(n)

    out: dict[int, int] = {}
    for sys_idx, counts in by_system.items():
        total = len(counts)
        if total < min_staves:
            continue
        mode_value, mode_k = Counter(counts).most_common(1)[0]
        if mode_k * 2 <= total:
            continue  # no strict majority -> abstain
        out[sys_idx] = mode_value
    return out


def _select_steered_splits(
    candidate_cells: list[tuple[int, int, int, list[int]]],
    shortfall: int,
    median_w: float,
    *,
    min_piece_frac: float = RESEGMENT_MIN_PIECE_FRAC,
    counts: dict[str, int] | None = None,
) -> dict[int, list[int]]:
    """Pick steered splits to fill a `shortfall` of bars in a system.

    `candidate_cells` are the un-split, wide-enough cells
    `(measure_index, x0, x1, barline_candidates)` in WIDEST-first order. A cell's
    split adds `len(candidates)` bars. A split is accepted only when it is backed
    by genuine barline candidates, no resulting piece is a sliver
    (< `min_piece_frac` x median — the false-barline guard, always kept), and it
    does NOT overshoot the shortfall. The upper-width guard is deliberately
    absent: the known count overrides "this piece is still an outlier". Pure (no
    image) so it's unit-testable. Returns `{measure_index: [x0, ...cands, x1]}`.
    """
    out: dict[int, list[int]] = {}
    remaining = shortfall
    for measure_index, x0, x1, candidates in candidate_cells:
        if remaining <= 0:
            break
        if not candidates:
            _bump(counts, "n_steered_splits_rejected_no_barline_ink")
            continue
        added = len(candidates)
        if added > remaining:
            # Never overshoot the known count. A non-zero count here says the
            # steer was RIGHT that bars are missing and this cell was not the
            # place — the shortfall is elsewhere.
            _bump(counts, "n_steered_splits_rejected_would_overshoot")
            continue  # would split past the known count -> skip (never overshoot)
        boundaries = [x0] + list(candidates) + [x1]
        pieces = [boundaries[i + 1] - boundaries[i] for i in range(len(boundaries) - 1)]
        if any(p < median_w * min_piece_frac for p in pieces):
            _bump(counts, "n_steered_splits_rejected_sliver_piece")
            continue  # a resulting piece would be a sliver -> reject (false barline)
        out[measure_index] = boundaries
        remaining -= added
    return out


def resegment_fused_measures(
    pws: PageWithStaves,
    cells: list[MeasureCell],
    max_cell_width: int = MAX_CELL_WIDTH_PX,
    *,
    expected_bars_by_system: dict[int, int] | None = None,
) -> list[MeasureCell]:
    """Local re-segmentation pass over cells `extract_measures` already
    produced: split cells that are >2x-median-width outliers back into
    their real sub-measures wherever a genuine internal barline can be
    found, WITHOUT ever touching normal-width cells or global thresholds.
    See the module-level comment above for the full rationale.

    Cells that aren't split are returned unchanged (same object identity).
    Cells that ARE split are replaced by 2+ new cells built via
    `_build_measure_cell`, and every staff in the affected system has its
    measure_index renumbered 0..N-1 afterward (barline x-positions are
    shared across a system's staves, so a flagged cell at measure_index m
    implies every staff in that system needs the same split at m).

    `expected_bars_by_system` (steered mode) maps system_index -> the known bar
    count; a system the conservative pass left SHORT is re-examined with relaxed
    width gates (`_select_steered_splits`), still requiring genuine barline ink
    and rejecting slivers, bounded so it never over-splits. Omitted (the default)
    ⇒ conservative behaviour, byte-identical to today.

    `majority_bars_by_system` is the intended source of that mapping: the count
    the system's own staves agree on. An external count (a dossier, a human)
    fits the same parameter, but note that a dossier generated from MusicXML
    describes the engraver's page breaks, not the scan being read.
    """
    # Rebuilds the cell list it was handed, so its census is rebuilt too. See
    # "Counter ownership" above; the early `return` below is deliberately
    # AFTER this, so a page with no cells reports an empty census rather than
    # the previous call's.
    _reset_counters(pws.deletion_counts, _RESEGMENT_COUNTER_KEYS)
    if not cells:
        return cells

    bin_img = pws.page.binary

    # Group cells by system, then by staff, sorted by measure_index.
    by_system: dict[int, dict[int, list[MeasureCell]]] = {}
    for c in cells:
        by_system.setdefault(c.system_index, {}).setdefault(c.staff_index, []).append(c)
    for sys_idx in by_system:
        for staff_idx in by_system[sys_idx]:
            by_system[sys_idx][staff_idx].sort(key=lambda c: c.measure_index)

    result: list[MeasureCell] = []
    for sys_idx, staff_groups in by_system.items():
        # One-line percussion staves are excluded here for the same reason
        # `detect_barlines` and `extract_measures` exclude them: a staff with no
        # five-line span answers "there is a barline here" for any stem that
        # crosses it. It is also a hard error rather than merely noise —
        # `_detect_barlines_in_window` sizes its morphological kernel from the
        # staff span, and a span of 0 makes that kernel 1x0, which OpenCV
        # rejects outright. Before this filter, transcribing La Mer p.25 —
        # the very page the one-line-staff support was validated on — raised
        # cv2.error from Phase 1.
        staves = sorted(
            (s for s in pws.staves_in_system(sys_idx) if len(s.line_ys) >= 5),
            key=lambda s: s.staff_index,
        )
        # ...but a split ACCEPTED on the five-line staves has to be applied to
        # every staff that produced cells, including an admitted one-line rule.
        # Re-cropping is what renumbers `measure_index`, and a staff skipped
        # here keeps the OLD numbering while its neighbours are renumbered — so
        # the system silently disagrees with itself about which bar is which.
        # Empty unless `OMR_ONE_LINE_STAVES` is on, so this is inert by default.
        splittable = {s.staff_index: s for s in staves}
        for s in pws.staves_in_system(sys_idx):
            splittable.setdefault(s.staff_index, s)
        if not staves:
            for staff_cells in staff_groups.values():
                result.extend(staff_cells)
            continue

        # Representative per-measure-index widths: pick the staff with the
        # most cells (guards against a staff that dropped a trailing
        # sliver cell in extract_measures) to compute the staff's median
        # measure width and to decide which measure_index values are
        # flagged. Barline x-positions — and therefore widths — are shared
        # across every staff in the system by construction
        # (_measure_x_boundaries), so any staff's cells give the same
        # answer in the normal case.
        rep_staff_idx = max(staff_groups, key=lambda k: len(staff_groups[k]))
        rep_cells = staff_groups[rep_staff_idx]
        widths = [c.bbox_page_px[2] - c.bbox_page_px[0] for c in rep_cells]
        median_w = sorted(widths)[len(widths) // 2] if widths else 0

        # measure_index -> accepted split boundaries [x0, x_mid.., x1].
        split_boundaries: dict[int, list[int]] = {}
        if median_w > 0:
            for c in rep_cells:
                x0, _, x1, _ = c.bbox_page_px
                w = x1 - x0
                if w <= median_w * RESEGMENT_WIDTH_WARN_FACTOR:
                    continue  # not a flagged outlier -- leave untouched
                candidates = _find_internal_barline_candidates(bin_img, staves, x0, x1)
                if not candidates:
                    # A cell flagged as >2x median that holds no internal
                    # barline ink. This is the residue the width warning
                    # reports and nothing could ever split.
                    _bump(pws.deletion_counts,
                          "n_wide_cells_unsplit_no_barline_ink")
                    continue  # no genuine internal barline found -- stays fused
                boundaries = [x0] + candidates + [x1]
                piece_widths = [boundaries[i + 1] - boundaries[i] for i in range(len(boundaries) - 1)]
                lo = median_w * RESEGMENT_MIN_PIECE_FRAC
                hi = median_w * RESEGMENT_MAX_PIECE_FRAC
                _bump(pws.deletion_counts, "n_wide_cells_split_rejected_piece_width",
                      0 if all(lo <= pw <= hi for pw in piece_widths) else 1)
                if all(lo <= pw <= hi for pw in piece_widths):
                    split_boundaries[c.measure_index] = boundaries
                # else: at least one resulting piece would be a sliver (or
                # still an implausible-width outlier) -- reject the WHOLE
                # split and keep the cell as Phase 1 produced it. Never
                # emit a partial/best-effort split.

        # Steered relaxation: if this system's bar count is known and the
        # conservative pass left it SHORT, reconsider the
        # wide-ish un-split cells with relaxed gates — lower width threshold, the
        # upper-width guard dropped — but still requiring a genuine internal
        # barline (ink) and rejecting slivers, bounded so we never split past the
        # known count. Inert when `expected_bars_by_system` is None or has no
        # entry for this system, so an abstaining system is byte-identical.
        if expected_bars_by_system is not None and median_w > 0:
            expected = expected_bars_by_system.get(sys_idx)
            if expected is not None:
                conservative_bars = len(rep_cells) + sum(
                    len(b) - 2 for b in split_boundaries.values()
                )
                shortfall = expected - conservative_bars
                if shortfall > 0:
                    steer_min_w = median_w * RESEGMENT_STEER_WIDTH_FACTOR
                    wide_unsplit = sorted(
                        (c for c in rep_cells
                         if c.measure_index not in split_boundaries
                         and (c.bbox_page_px[2] - c.bbox_page_px[0]) > steer_min_w),
                        key=lambda c: c.bbox_page_px[2] - c.bbox_page_px[0],
                        reverse=True,
                    )
                    candidate_cells = []
                    for c in wide_unsplit:
                        x0, _, x1, _ = c.bbox_page_px
                        cand = _find_internal_barline_candidates(bin_img, staves, x0, x1)
                        candidate_cells.append((c.measure_index, x0, x1, cand))
                    split_boundaries.update(
                        _select_steered_splits(candidate_cells, shortfall, median_w,
                                              counts=pws.deletion_counts)
                    )

        if not split_boundaries:
            # Nothing splittable in this system -- pass every cell through
            # unchanged.
            for staff_cells in staff_groups.values():
                result.extend(staff_cells)
            continue

        # Apply the accepted splits identically to every staff in the
        # system, then renumber measure_index sequentially.
        for staff_idx, staff_cells in staff_groups.items():
            staff = splittable.get(staff_idx)
            new_cells: list[MeasureCell] = []
            for c in staff_cells:
                boundaries = split_boundaries.get(c.measure_index)
                if boundaries is None or staff is None:
                    new_cells.append(c)
                    continue
                for i in range(len(boundaries) - 1):
                    sub = _build_measure_cell(
                        pws, staff, sys_idx, boundaries[i], boundaries[i + 1],
                        measure_index=-1,  # placeholder -- renumbered below
                        max_cell_width=max_cell_width,
                        dropped_counter_key="n_resegment_cells_dropped_too_narrow",
                    )
                    if sub is not None:
                        new_cells.append(sub)
            for new_idx, c in enumerate(new_cells):
                c.measure_index = new_idx
            result.extend(new_cells)

    return result


# ─── CLI ─────────────────────────────────────────────────────────────────────


if __name__ == "__main__":
    import argparse
    from .preprocessing import render_page
    from .staff_detector import detect_staves

    ap = argparse.ArgumentParser(description="Detect barlines and extract measure cells")
    ap.add_argument("pdf")
    ap.add_argument("--page", type=int, default=0)
    ap.add_argument("--dpi", type=int, default=600)
    args = ap.parse_args()

    pi = render_page(args.pdf, args.page, dpi=args.dpi)
    pws = detect_staves(pi)
    pws = detect_barlines(pws)
    print(f"page {args.page}: {len(pws.staves)} staves, {len(pws.barlines)} barlines")
    by_sys = {}
    for bl in pws.barlines:
        by_sys.setdefault(bl.system_index, []).append(bl.x)
    for sys, xs in sorted(by_sys.items()):
        print(f"  system {sys}: {len(xs)} barlines at x={sorted(xs)}")

    cells = extract_measures(pws)
    print(f"extracted {len(cells)} measure cells")
    if cells:
        c = cells[0]
        print(f"  first cell: {c.width}x{c.height}, scale={c.upscale_factor:.2f}, staff_ys={c.staff_line_ys_canonical}")
