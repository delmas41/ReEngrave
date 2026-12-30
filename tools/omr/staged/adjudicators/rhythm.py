"""Duration, tuplets, and the meter.

⚠️ THIS FILE HOLDS THE THIRD HARD EDGE, THE ONE THE DESIGN'S INPUT DOCUMENT
SAID DID NOT EXIST.

`rhythm.measure_length_beats` (`:382-390`) sums `ev["duration_beats"]`;
`_page_column_lengths` (`:453`) calls it per measure; `infer_page_time_
signature` (`:467`) votes those lengths. `duration_beats` is WRITTEN at
`transcribe.py:2335`. So the meter vote's input is the rhythm pass's OUTPUT
FIELD, not its conclusion -- a genuine data dependency.

It is not fatal, because the meter is a DECISION, so under the split it
consumes the DURATION VERDICT and adjudication-order constraints are free.
But it forces a classification the design did not make: `Q.DURATION` is a
VERDICT, not a measurement. The measurements are `Q.BEAM_STROKE`, `Q.FLAG`,
`Q.AUG_DOT` and `Q.NOTEHEAD_CLASS`.

⚠️ AND IT IS A GENUINE LOOP, broken today only by ordering:
`transcribe.py:5382` votes the meter out of committed durations, then `:5410`
REWRITES `duration_beats` from the settled meter. Vote once, repair once. The
repair is a bounded EVALUATE consequence, not a second adjudication.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from ..adjudicate import (Candidate, Checkable, Evidence, Mode, Ruling,
                          Term, decision, is_relocated_copy, tally)
from collections import Counter

from ... import transcribe as _legacy_stems
from ... import voicing as _legacy_voicing

from .. import margins as _margins
from .. import one_chord as _one_chord
from .. import small_rules as _small_rules                # ROADMAP 2.721 (switch OMR_SMALL_PRINT_RULES, default ON)
from .. import second_on_one_stem as _second_on_one_stem
from .. import movements as _movements
from ..record import (ABSTAIN, DOCUMENT, Kind, Outcome, Q, READERS, Scope,
                      State, Subject, meter_at)
# ⚠️ ROADMAP 2.12l: ONLY the module-level threshold `METER_DIGIT_X_MAX_SPACES`
# is read from here (`_meter_digit_witness_cells`'s own pre-filter, below) --
# never `notehead_precision`'s VERDICT itself at this import site. Aliased
# `_NP`, the same shape `notehead_precision.py` already uses for its own
# sibling import (`from . import ownership as _ledger`); no circular import
# (`notehead_precision.py` does not import `rhythm`).
from . import notehead_precision as _NP
# ⚠️ ROADMAP 2.27d: `grand_staff_partner_staff` is the ONE query "is this
# staff one half of a decided brace pair, and which staff is the other
# half" -- shared with `adjudicators/text.py` and `adjudicators/ownership.py`
# rather than re-derived here a third time (same shape as the `_NP` import
# just above).
# ⚠️ ROADMAP 2.27c: the SAME sibling-import shape, for `_owned_by_a_
# different_staff` -- `ownership.py` imports neither `rhythm` nor
# `notehead_precision`, so this is not a new circular-import risk.
from . import ownership as _own
from . import aug_dot_join as _aug_join
from .. import bar_length as _BL
from .. import beam_strokes as _BS
from .. import beam_ink as _BI
from .. import stem_group_ink as _SGI
from .. import note_mark_ink as _NMI                     # ROADMAP 2.719 (switch OMR_NOTE_MARKS_BY_INK, default ON)
from .. import note_stems as _NST


#: Notehead class -> written value in beats, before dots and beams.
#: ⚠️ A notehead class is a MEASUREMENT of the glyph; the duration it composes
#: into is a VERDICT, and this table is the composition's first step.
_HEAD_BEATS = {
    "noteheadWhole": 4.0, "noteheadHalf": 2.0, "noteheadBlack": 1.0,
    "noteheadDoubleWhole": 8.0,
}

#: A dot goes ABOVE its note or level with it, NEVER under. (A-DUR-2)
#:
#: ⚠️ ASYMMETRIC ON PURPOSE, and the asymmetry is paid for: Brahms's Viola
#: plays double stops -- two noteheads a space apart, each with its own dot --
#: so the lower dot is equidistant from both noteheads. A SYMMETRIC window
#: TIES, and the upper note comes out double-dotted while the lower loses its
#: dot entirely.
#:
#: ⚠️ And the unit is STAFF SPACES, not the dot's own bounding box. The old
#: gate was `max(dot.height, 12) * 1.2` -- a length derived from a small, noisy
#: box -- and the on-a-line case landed within a few pixels of it and went
#: either way: one horn's dotted half read as a half in bars 1 and 5 and as a
#: dotted half in bars 2, 3, 4 and 6. Measured over 116 dots the signed
#: offsets are BIMODAL and nothing else: 52 at 0.00 spaces, 52 at +0.50,
#: nothing between +0.57 and +3.75.
DOT_ABOVE_NOTE_MAX_SPACES = 0.75
DOT_BELOW_NOTE_MAX_SPACES = 0.25

#: ROADMAP 2.23 -- `Q.NOTEHEAD_INK`'s `center` window must read at or below
#: this to admit "hollow". Measured on the engraved fixture's own truth
#: (`benchmarks/omr-head-fill-2026-09/FINDINGS.md` §1, 372 heads via the
#: detector's own `noteheadHalf`/`noteheadBlack`/`noteheadWhole` class,
#: which agrees with the truth at F1 0.951 on this fixture): every
#: confirmed BLACK head reads `center == 1.0` (532/532); every confirmed
#: HOLLOW HALF head reads `center <= 0.4486` (206/206) -- a clean gap with
#: no overlap.
#:
#: ⚠️ ROADMAP 2.73 RAISED THIS FROM 0.5 TO 0.75, ON SCANS, BY MEASUREMENT AND
#: NOT BY FITTING THE TILES THAT PROMPTED IT. The engraved gap is wide; a scan
#: is not engraved: Litolff's half-note hole is a thin slanted sliver, so its
#: centre window reads mostly ink (Sean's 8 judged Litolff half notes read
#: 0.51-0.72 and every one missed the 0.5 cut). The cut now sits where the
#: FILLED heads stop: Sean's 222 hand-labelled black heads on Brahms 317803
#: pdf 0 read `center >= 0.85` (5th percentile 1.0; his 23 half heads read
#: 0.08-0.84), and on Litolff p3 207 of 228 black-class kept heads read
#: >= 0.95 (`benchmarks/omr-head-fill-2026-09/FINDINGS.md` §8). 0.75 is under
#: both floors; the engraved control still reads 0 of 262 black heads
#: hollow. Together with the ring gap below, which a filled head cannot meet.
HEAD_FILL_HOLLOW_CENTER_MAX = 0.75

#: ROADMAP 2.23 -- the `ring` window must clear `center` by at least this
#: much (same source, same 372 heads): every confirmed HOLLOW HALF head
#: clears by >= 0.1294; every confirmed BLACK head's `ring` reads BELOW its
#: own `center` (gap negative, since a filled head is dense everywhere).
#: A head whose ring and centre read close together is not this rule's
#: population either way -- DECLINED, not defaulted.
#:
#: ⚠️ KNOWN GAP, NOT A DEFECT OF THIS THRESHOLD: confirmed WHOLE heads on
#: the same fixture also read `center == 1.0` (6/6, n small) -- a wide,
#: short box's 30%-shrunk interior lands back on the ellipse's own ink
#: rather than its hole. This test therefore CANNOT separate a genuine
#: WHOLE head from BLACK by ink alone; it catches the HALF-read-as-BLACK
#: population (which is what §17b's crops show) and abstains on the rest,
#: never guessing (rule 6).
HEAD_FILL_HOLLOW_RING_GAP_MIN = 0.1

#: ⚠️ ROADMAP 2.83 FIX ROUND (Sean, 2026-10-11, blind tile 10: Litolff pdf 15 `glyph/15/1/3/17/5`, a FILLED QUARTER read as a half). The
#: ink windows `Q.NOTEHEAD_INK` lays inside a head's detector box (`center`, `ring`) assume the box holds ONE notehead. A notehead is
#: ~1.0-1.4 staff spaces tall (CLAUDE.md 10; the detector's own boxes on the Litolff count page: p10 1.05, median 1.30, p90 1.54). On a
#: merging plate the detector sometimes boxes a whole cluster -- a head, its stem, a staff line and a neighbour -- in one `noteheadBlack*`
#: box 2.4-4.1 spaces tall, and the windows then read half paper: centre 0.28-0.59 against a filled head's 1.0, "decisively hollow".
#: MEASURED: every decided half this rule made on such a box that was looked at on the print was a filled head (tile 10; the four
#: black-blob halves of the v5 arm on Litolff pdf 3; the two tall halves the BASE already decided on pdf 3, `glyph/2/0/5/2/5` 2.63 spaces
#: and `glyph/3/0/8/7/8` 2.37), and the genuine hollow heads looked at are 0.8-1.5 spaces. 2.70 DECIDES a half only on a box this tall or
#: less; taller, the ink is not about one head and the head keeps 2.23's NARROWING (the detector's black, half, whole: Sean's answer inside).
#: CONVENTION ASSUMED / WHAT WOULD FALSIFY IT: 1.8 sits above the p90 of detector head boxes (1.54) and under the smallest wrong box seen
#: (2.37); falsified by a print-confirmed hollow head whose detector box is taller than 1.8 spaces.
HEAD_BOX_MAX_SPACES = 1.8


#: ROADMAP 2.88 -- a hollow head whose stem tip the tip reader CANNOT TELL (not "clean", not "a flag"). A hollow head cannot carry a flag or
#: a beam (engraving: only a filled head does), so for a head the ink reads hollow the tip is a GUARD against a false hollow reading, never
#: evidence of the value; Sean 2026-10-09: *"a hollow note with nothing on the stem is always a half note"*. 2.83 narrowed 18 of main's 41
#: decided Litolff halves because its shape reader cannot tell at the tip (`crosses_both_sides`, `no_room`, ...) where the old window said clean;
#: trusting the old window made Brahms pdf 11 `glyph/11/1/10/3/10` (a fragment, not a head) a half. The head's OWN reading replaces the guard:
#: the hollow reading must hold on at least `HEAD_HOLLOW_MIN_READINGS` of the three rasters, the box must be head-shaped (not a sliver, not a
#: cluster), and the tip must be a cannot-tell the reader FILED (`TIP_UNREAD_REASONS`; no row at all is not a cannot-tell). A tip that reads a flag, or is disputed, still stands down.
#: CONVENTION ASSUMED / WHAT WOULD FALSIFY IT: a print-confirmed filled head or a non-head on a head-shaped box that reads hollow on two
#: rasters with its tip unread (FINDINGS `omr-missing-notes-2026-09` 21).
HEAD_HOLLOW_MIN_READINGS = 2
#: ... and the RAW raster (the one that sees the head with its lines, nothing erased) must itself read firmly hollow: centre in
#: [`HEAD_RAW_CENTER_FLOOR`, 2.23's 0.75] and ring - centre >= `HEAD_RAW_RING_GAP_MIN`. MEASURED on Sean's 2.88 tiles (2026-10-11): the first
#: draft (ring - centre >= 0.2 on two rasters) lost three real halves (tiles 1, 13, 14: raw gaps 0.19-0.24 but only ONE raster at 0.2) and
#: admitted an alto clef (tile 5: raw centre 0.76 -- thirteen thousandths over the cut -- net 0.56 / off-line 0.52 hollow) and a ledger-line patch
#: (tile 10: centre 0.07 / 0.00, an EMPTY box, not a hollow head: a head's hole is never blank, Sean's halves read 0.35-0.65). The 2.83 round-1
#: fragment (Brahms pdf 11 `glyph/11/1/10/3/10`, raw gap 0.137) stays narrowed by the gap. THIN MARGIN, stated: the clef is out by 0.013 on one raster
#: and by nothing else this rule reads (FINDINGS `omr-missing-notes-2026-09` 21); no other reading in the record separates it from tiles 1 / 13 / 14.
HEAD_RAW_CENTER_FLOOR = 0.2
HEAD_RAW_RING_GAP_MIN = 0.15



#: ROADMAP 2.603 r2: `page_own_hollow_heads.SOURCE` (a head found by its likeness to the page's own half-note heads), restated (no import cycle)
_PAGE_OWN_HOLLOW_SOURCE = "page_own_hollow_head"

def _raw_reads_firmly_hollow(ink_detail: Dict[str, Any]) -> bool:
    """The `ink_raw` window pair: centre not blank (>= `HEAD_RAW_CENTER_FLOOR`), at most 2.23's `HEAD_FILL_HOLLOW_CENTER_MAX`, ring above it by
    `HEAD_RAW_RING_GAP_MIN`. ROADMAP 2.88."""
    reading = ink_detail.get("ink_raw")
    windows = (reading.get("windows") if isinstance(reading, dict) else None) or {}
    center, ring = windows.get("center"), windows.get("ring")
    if center is None or ring is None:
        return False
    return HEAD_RAW_CENTER_FLOOR <= center <= HEAD_FILL_HOLLOW_CENTER_MAX and (ring - center) >= HEAD_RAW_RING_GAP_MIN
def _hollow_margin(ink_detail: Dict[str, Any], head_box=None, space=None,
                   *, raw_gate: bool = True) -> Tuple[Optional[str], Optional[float]]:
    """ROADMAP 2.106 (bookkeeping, decides nothing): the tightest slack of the
    2.88 hollow-head gate, `(axis, margin)`, in the gate's own units (window
    shares, a reading count, staff spaces). `raw_gate=False` measures the older
    2.70 cut instead (any raster decisively hollow: the best raster's tightest
    slack). >= 0 passes; < 0 is short by that much."""
    def win(key):
        reading = ink_detail.get(key)
        w = (reading.get("windows") if isinstance(reading, dict) else None) or {}
        return w.get("center"), w.get("ring")
    if not raw_gate:
        best = (None, None)
        for key in ("ink_raw", "ink_net", "ink_off_line"):
            c, r = win(key)
            if c is None or r is None:
                continue
            got = _margins.tightest((
                (f"{key}.center", _margins.slack(c, hi=HEAD_FILL_HOLLOW_CENTER_MAX)),
                (f"{key}.ring_gap", _margins.slack(r - c, lo=HEAD_FILL_HOLLOW_RING_GAP_MIN))))
            if best[1] is None or (got[1] is not None and got[1] > best[1]):
                best = got
        return best
    c, r = win("ink_raw")
    items = [("raw.center", _margins.slack(c, HEAD_RAW_CENTER_FLOOR, HEAD_FILL_HOLLOW_CENTER_MAX)),
             ("raw.ring_gap", None if c is None or r is None
              else _margins.slack(r - c, lo=HEAD_RAW_RING_GAP_MIN)),
             ("readings", _hollow_readings(ink_detail) - HEAD_HOLLOW_MIN_READINGS)]
    if head_box is not None and space:
        items += [("box_height_spaces", _margins.slack(head_box[3] / space, HEAD_BOX_MIN_SPACES, HEAD_BOX_MAX_SPACES)),
                  ("box_width_spaces", _margins.slack(head_box[2] / space, hi=HEAD_BOX_MAX_WIDTH_SPACES))]
    return _margins.tightest(items)


def _with_hollow_margin(ruling: Ruling, ink_detail, head_box=None, space=None, *, raw_gate=True) -> Ruling:
    """`ruling` with the hollow gate's margin filed (ROADMAP 2.106); value, reason, candidates untouched."""
    axis, m = _hollow_margin(ink_detail, head_box, space, raw_gate=raw_gate)
    return _margins.attach(ruling, margin=m, axis=axis, unit=_HOLLOW_UNIT,
                           band=_HOLLOW_BAND if raw_gate else None, would_choose=("half",))


# ⚠️⚠️ ROADMAP 2.114 (flag `OMR_SECOND_HOLLOW_DETECTOR`, default OFF, allow-list -- landed OFF, Sean 2026-10-14; `second_hollow.py`). With it off
# no `Q.SECOND_HOLLOW` row exists, `_second_hollow_row` is None and both blocks below are skipped: no witness, no default. A second detector's hollow-head box is a WITNESS
# (`Q.SECOND_HOLLOW`), never a verdict. Where it and production's box DISAGREE (production a black head, the second a hollow one) or production
# boxed NOTHING (`second_only`), the head's OWN ink decides, on Sean's rule (2026-10-13): *"It can't be as simple as a clear middle because many
# hollow noteheads have lines through the middle of them. It needs to be a certain amount of white on the inside of the notehead."* -- the
# 2.88 reading, reused as is (`_raw_reads_firmly_hollow`, `_hollow_readings`, `_hollow_margin`; the RAW raster, never staff-erased alone).
# CONVENTION CONFIRMED (Sean): the interior-white rule. NOT CONFIRMED: its cut-offs on any publisher but Litolff (tuned on two plates), so the
# only DECIDED outcome is the one the landed 2.88 rule already admits (production saw a head, the second agrees it is hollow, the interior is
# firm, one bare stem, nothing on it); a head production never saw stays NARROWED however firm, and one the ink reads filled is refused.
SECOND_ONLY_READER = "yolo_second_hollow"


def _second_hollow_row(ev: Evidence):
    """The latest `Q.SECOND_HOLLOW` row on this glyph, or None."""
    rows = ev.rows(Q.SECOND_HOLLOW)
    return rows[-1] if rows else None


def _is_second_only(ev: Evidence) -> bool:
    """Every `Q.NOTEHEAD_CLASS` row on this glyph is the second detector's: production boxed nothing here."""
    rows = ev.rows(Q.NOTEHEAD_CLASS)
    return bool(rows) and all(r.reader == SECOND_ONLY_READER for r in rows)


def _second_hollow_interior(ink_detail: Dict[str, Any], head_box, space) -> Tuple[str, Optional[str], Optional[float]]:
    """`(reading, margin axis, signed margin)` of the head's own interior. `firm`: the 2.88 gate (raw centre / ring gap, two rasters, a
    head-shaped box). `unclear`: some raster still has the middle at or under `HEAD_FILL_HOLLOW_CENTER_MAX` but not firmly (a line through the
    middle, a thin ring, a cluster box). `filled`: every raster reads the middle as ink. `unread`: no raster could be read at all."""
    seen = False
    any_light = False
    for key in ("ink_raw", "ink_net", "ink_off_line"):
        reading = ink_detail.get(key)
        windows = (reading.get("windows") if isinstance(reading, dict) else None) or {}
        center = windows.get("center")
        if center is None:
            continue
        seen = True
        if center <= HEAD_FILL_HOLLOW_CENTER_MAX:
            any_light = True
    axis, margin = _hollow_margin(ink_detail, head_box, space)
    if not seen:
        return "unread", axis, margin
    shaped = (head_box is not None and space and HEAD_BOX_MIN_SPACES <= head_box[3] / space <= HEAD_BOX_MAX_SPACES
              and head_box[2] / space <= HEAD_BOX_MAX_WIDTH_SPACES)
    if shaped and _raw_reads_firmly_hollow(ink_detail) and _hollow_readings(ink_detail) >= HEAD_HOLLOW_MIN_READINGS:
        return "firm", axis, margin
    return ("unclear" if any_light else "filled"), axis, margin


def _second_only_evidence(ev: Evidence, own_stems, n_dots: int) -> List[str]:
    """ROADMAP 2.114 round 2 (Sean's tile 5, 2026-10-14: a tie fragment the second detector alone boxed became a blue invented note). What,
    OTHER THAN THE SECOND DETECTOR'S OWN BOX, says a note stands where only it saw a head. Three witnesses, each from a different source than
    the box: a stem the stem reader attached to the head (`stem_box`), the CV ruler's vertical run beside it going up or down
    (`stem_reach`, `Q.HEAD_STEM_REACH`, not `both`: that is a barline), an augmentation dot beside it (`aug_dot`). Ledger rungs are NOT
    read: `Q.GLYPH_LADDER` is filed only for contested heads. Empty = nothing says a note is there."""
    out: List[str] = []
    if own_stems:
        out.append("stem_box")
    # ROADMAP 2.204 (flag ON): the ruler is retired -- the stroke stem is already in `own_stems` (`stem_box`).
    reach = () if stems_from_strokes_enabled() else ev.rows(Q.HEAD_STEM_REACH)
    if reach and str(reach[-1].value) in ("up", "down"):
        out.append("stem_reach")
    if n_dots:
        out.append("aug_dot")
    return out


def _fill_candidates(order, n_dots, ratio, ev, supports):
    """Candidates for `order` = names among black / half / whole, each with its support."""
    beats = {"black": 1.0, "half": 2.0, "whole": 4.0}
    cands = []
    for name in order:
        t, add = beats[name], beats[name]
        for _ in range(n_dots):
            add /= 2.0
            t += add
        cands.append(Candidate(value={"beats": _scale(t, ratio, ev), "written": t, "dots": n_dots, "beam_levels": 0, "head_fill": name},
                               support=supports[name]))
    return cands


_HOLLOW_UNIT = "mixed (window share, readings, staff spaces)"
_HOLLOW_BAND = {"raw.center": (HEAD_RAW_CENTER_FLOOR, HEAD_FILL_HOLLOW_CENTER_MAX),
                "raw.ring_gap": (HEAD_RAW_RING_GAP_MIN, 1.0),
                "readings": (HEAD_HOLLOW_MIN_READINGS, 3)}

HEAD_BOX_MIN_SPACES = 0.9
HEAD_BOX_MAX_WIDTH_SPACES = 1.9
TIP_UNREAD_REASONS = ("crosses_both_sides", "no_room", "ink_not_flag_shaped", "runs_on", "ink_past_the_tip", "occupied", "head_at_this_end",
                      "starts_past_the_tip", "tip_at_the_edge_of_the_picture")      # the last two: ROADMAP 2.714, `flag_strokes`


def _hollow_readings(ink_detail: Dict[str, Any], gap_min: float = HEAD_FILL_HOLLOW_RING_GAP_MIN) -> int:
    """How many of the three `Q.NOTEHEAD_INK` readings (raw, staff-erased, line rows left out) are decisively hollow -- the same cut as
    `_ink_reads_decisively_hollow` (ring - centre >= `gap_min`), counted instead of any-one."""
    n = 0
    for key in ("ink_raw", "ink_net", "ink_off_line"):
        reading = ink_detail.get(key)
        windows = (reading.get("windows") if isinstance(reading, dict) else None) or {}
        center, ring = windows.get("center"), windows.get("ring")
        if center is None or ring is None:
            continue
        if center <= HEAD_FILL_HOLLOW_CENTER_MAX and (ring - center) >= gap_min:
            n += 1
    return n


def _ink_reads_decisively_hollow(ink_detail: Dict[str, Any]) -> bool:
    """`Q.NOTEHEAD_INK.detail` says the ink disagrees with a BLACK class --
    ROADMAP 2.23. Either raster (`ink_raw`, off the UNERASED canonical
    image; `ink_net`, off the staff-erased one) may carry the reading; a
    real head is witnessed by whichever raster still shows it (the same
    two-raster design `gather_notehead_ink`'s own docstring states), so
    ONE of them reading decisively hollow is enough -- this function does
    not require both to agree, only that at least one is decisive and
    neither one's own `center`/`ring` pair is missing where it reads.
    """
    # ⚠️ ROADMAP 2.73: `ink_off_line` is the same reading with the line rows
    # left out, so a staff or ledger line through the hole (which reads as
    # fill on the other two) cannot hide a hollow head. Any ONE decisive
    # reading is enough; none is required to agree.
    for key in ("ink_raw", "ink_net", "ink_off_line"):
        reading = ink_detail.get(key)
        if not isinstance(reading, dict):
            continue
        windows = reading.get("windows") or {}
        center, ring = windows.get("center"), windows.get("ring")
        if center is None or ring is None:
            continue
        if (center <= HEAD_FILL_HOLLOW_CENTER_MAX
                and (ring - center) >= HEAD_FILL_HOLLOW_RING_GAP_MIN):
            return True
    return False


def _live_beam_rows(ev: Evidence, cell, rows):
    """ROADMAP 2.260c M4b (`OMR_PAGE_BEAMS_RETIRE_A`): the `Q.BEAM_STROKE` rows (or refusals) the beam consumers read. With the flag off and a record gathered
    without page views this returns `rows` unchanged (the page views are dropped, cell reader A's stay); with it on, A's are dropped and the page views read."""
    from .. import page_beams as _PB
    return _PB.live_rows(ev, cell, list(rows))


def _beam_state(ev: Evidence, cell):
    """`ev.state(Q.BEAM_STROKE, ...)` over the rows `_live_beam_rows` keeps. Unchanged when no page view is filed on the record."""
    from .. import page_beams as _PB
    if not (_PB.retired_for(ev, cell) or any(r.reader == READERS.CV_PAGE_BEAMS for r in ev.rows(Q.BEAM_STROKE, scope=Scope.SELF_AND_ANCESTORS, subject=cell))):
        return ev.state(Q.BEAM_STROKE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    if _live_beam_rows(ev, cell, ev.rows(Q.BEAM_STROKE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)):
        return State.READ
    if _live_beam_rows(ev, cell, ev.refusals(Q.BEAM_STROKE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)):
        return State.DECLINED
    return ev.state(Q.BEAM_STROKE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)


def _boxes_overlap(a, b) -> bool:
    """Do two (x, y, w, h) boxes share any area? No tolerance, and none needed.

    ⚠️ MEASURED RATHER THAN CHOSEN. Over the 707 stem/beam pairs of the
    engraved Beethoven 5 iv fixture that overlap in x, 685 also overlap in y
    and the 22 that do not are separated by **35 px or more** -- nothing sits
    in 1-34, so a tolerance would be decoration. Notehead/stem attachment
    separates the same way: 819 heads take exactly one stem, and where none
    overlaps the nearest is 94 px away but for three pairs at 1-2 px.
    """
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return (ax <= bx + bw and ax + aw >= bx
            and ay <= by + bh and ay + ah >= by)


#: How far a FLAG may stand from a head's read stem and still hang from it,
#: and how far past that stem's tip a stroke must lie before it is out of the
#: stem's reach -- in the cell's own staff spaces. (ROADMAP 2.18b)
#:
#: CONVENTION ASSUMED: a flag and a beam are drawn FROM the stem (CLAUDE.md
#: §10, [C12]), so on the print they touch; a gap between their boxes is the
#: READERS' error, not the engraving's. WHAT WOULD FALSIFY IT: a crop where a
#: flag joined through this tolerance hangs from a different stem, or where a
#: stroke dropped as beyond the tip is the note's own beam. NOT CONFIRMED with
#: Sean.
#:
#: ⚠️⚠️ MEASURED, AND THE ENGRAVED ZERO ABOVE DOES NOT TRANSFER. On Breitkopf
#: 317803 p1 (`benchmarks/omr-missing-notes-2026-09/FINDINGS.md` §11):
#:   * every detected flag's nearest read stem is 0.00 (106), 0.01-0.32 (13)
#:     or 1.31+ (15) spaces away -- **nothing between 0.33 and 1.30**;
#:   * the strokes that stand over a head's own column on its stem side, which
#:     this rule never judges, are **0.00-0.80** spaces from its read stem
#:     (n = 101, max 0.80) -- so a stroke further than that past the tip is
#:     further than any of this plate's own beams stand from their stems.
#: 0.8 is the second population's maximum and lies inside the first's empty
#: interval. In units of THIS cell's `Q.CELL_STAFF_SPACE`; a cell without one
#: gets zero (flags back to overlap, and no beyond-the-tip rule at all).
#:
#: ⚠️ IT DOES NOT WIDEN THE STEM->BEAM JOIN -- measured and refused, see
#: `_stem_joined`.
STEM_JOIN_TOLERANCE_SPACES = 0.8


def _box_gap(a, b) -> float:
    """The gap between two (x, y, w, h) boxes: 0 where they overlap or touch,
    else the LARGER of the x and y separations (so `<= tol` means both are).
    `_box_gap(a, b) <= 0` is exactly `_boxes_overlap(a, b)`."""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    gx = max(0.0, max(ax, bx) - min(ax + aw, bx + bw))
    gy = max(0.0, max(ay, by) - min(ay + ah, by + bh))
    return max(gx, gy)


def _join_tolerance(ev: Evidence, cell) -> float:
    """`STEM_JOIN_TOLERANCE_SPACES` in this cell's canonical pixels, or 0."""
    rows = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS,
                   subject=cell)
    if not rows:
        return 0.0
    try:
        space = float(rows[-1].value)
    except (TypeError, ValueError):
        return 0.0
    return STEM_JOIN_TOLERANCE_SPACES * space if space > 0 else 0.0


def _xywh(row) -> Optional[Tuple[float, float, float, float]]:
    v = row.value
    if not isinstance(v, (list, tuple)) or len(v) < 4:
        return None
    return (float(v[0]), float(v[1]), float(v[2]), float(v[3]))


def _xywh_head(value) -> Optional[Tuple[float, float, float, float]]:
    """`Q.GLYPH_BOX` is `(smufl_name, x, y, w, h)` -- the name comes FIRST.

    ⚠️ Its own consumers already index past it (`x_center = v[1] + v[3]/2`),
    so the offset is not new; it is spelled once here so a second reader of
    the same row cannot get it wrong.
    """
    if not isinstance(value, (list, tuple)) or len(value) < 5:
        return None
    return (float(value[1]), float(value[2]),
            float(value[3]), float(value[4]))


def _cell_boxes(ev: Evidence, cell):
    """`{glyph key: box row}` for every detection in a cell.

    ⚠️ DELIBERATELY NOT MEMOISED, AND TWO CACHES WERE WRITTEN AND DELETED
    FIRST. The decision is per GLYPH and this map is per CELL, so it is built
    once per notehead — on a dense scan cell, ~100 noteheads over ~300
    detections. A module dict keyed on `id(log)` went red inside a minute
    (CPython recycles an id the moment an object is collected, so two `Log`s
    made in sequence share one and the second reads the first's rows); hanging
    it on the log is impossible, because `Log` has `__slots__`. Both were
    reverted rather than propped up: a cache needs a rule for when to forget,
    and a rule that has to be right for a measurement to be right does not
    belong in the measurement.

    ⚠️ The cost is REAL and is recorded rather than hidden: one adjudication of
    four Litolff scan pages takes ~5 minutes. If it ever needs fixing, the fix
    is `Evidence` caching its own row queries — one place, for every decision —
    not a bolt-on here.
    """
    return {r.subject.to_key(): r for r in ev.rows(
        Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)}


def _stem_joined(beams, stems, head_box):
    """The beams THIS notehead's stem reaches: (rows, the stems used).

    ⚠️⚠️ A NOTE IS JOINED TO A BEAM BY ITS STEM, AND TESTING THE NOTEHEAD'S
    CENTRE INSTEAD IS WHY BAR SUMS WERE WRONG ON PERFECT INK. A beam stroke
    runs from the FIRST stem it joins to the LAST, and a stem stands at the
    SIDE of its notehead -- so the outer note of every beamed group has its
    centre roughly half a notehead width PAST the stroke's end. Measured on
    the engraved fixture: 114 narrowed durations have a stem that meets a
    beam while the centre test reads `none_over_this_note`, and the overshoot
    clusters at **0.35-0.47 notehead widths**, which is the stem offset and
    nothing else. `BEAM_EDGE_TOLERANCE_WIDTHS` then caught them as POSSIBLE,
    so the reading came out as a RANGE that a consumer had to collapse -- and
    `_bar_lengths_for` collapsed it to the longest.

    ⚠️ ADDITIVE, NEVER SUBTRACTIVE. This is a second tier beside the centre
    test, in the shape `_dedupe_cross_staff_detections`'s ledger ladder
    already has: it can only turn a POSSIBLE into a CERTAIN, so a page whose
    stems are not read behaves exactly as before. Stem-ONLY was measured and
    refused -- same bars, but 60 narrowed against 16, because a head whose
    stem the CV missed then loses its beam entirely.

    ⚠️⚠️ ROADMAP 2.18b MEASURED A TOLERANCE HERE AND REFUSED IT. On Breitkopf
    p1 a head's stem misses strokes that stand over its own column by
    0.00-0.80 spaces, continuously, and the 25 class-E strokes (stem side,
    within reach, not touched) sit in the same band -- no empty interval to
    put a tolerance in. Built anyway at 0.8 and priced, it turned narrowed
    eighths into SIXTEENTHS and a 32nd: many of those strokes are a SECOND
    READING of a beam the head already counts (two CV components 0.5 spaces
    apart, one print beam), and joining them adds a level. So the join stays
    at overlap and E stays NARROWED (FINDINGS §11).

    ⚠️ THE Y HALF OF THE OVERLAP IS UNEXERCISED BY THAT FIXTURE and is tested
    directly instead: on a clean engraving every beam sits at its stems' ends,
    so sweeping a y tolerance 0-64 px moves one row and no bar. It is kept
    because a stem in another octave crossing a beam's column is real ink and
    the x test alone would join them.
    """
    if head_box is None:
        return [], []
    from ..geometry import stem_touches_head
    attached = [s for s in stems
                if _xywh(s) and stem_touches_head(_xywh(s), head_box)]
    if not attached:
        return [], []
    joined = []
    for b in beams:
        box = _xywh(b)
        if box and any(_boxes_overlap(_xywh(s), box) for s in attached):
            joined.append(b)
    return joined, attached


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.71 -- a TREMOLO SLASH is not a beam level (Sean, 2026-10-09:
# *"The trem slash is very different from a beam. Beams have to be connected to
# other notes - slashes never are. ... The slash crosses both sides of the stem
# with a thick line at an angle."*). `gather.stem_slashes` names it ONCE
# (`Q.STEM_SLASH`: a thick angled stroke crossing both sides of one stem and
# joined to no other stem); a beam stroke that IS that ink is dropped from the
# count here, by the same fact the hook reader blanked it by.
# ─────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.25b -- the three larger classes 2.25 named and did not build:
# a stroke that belongs to the NEIGHBOUR staff through the cell's own pad, a
# stroke that is a decided SLUR/TIE's own ink, and a stroke inside a hairpin.
# All three need a page<->canonical conversion `Q.BEAM_STROKE` itself never
# carries -- this is that ONE helper, used by all three, round-trip tested.
# ─────────────────────────────────────────────────────────────────────────────


def _cell_frame(ev: Evidence, cell) -> Optional[Tuple[float, float, float]]:
    """`(origin_x, origin_y, up)` solving `page = origin + canonical / up`
    for THIS cell -- the SAME affine `gather._page_box` computes forward
    (`gather.py`: *"canonical cell coordinates -> page pixels"*), solved
    backward from any ONE `Q.GLYPH_BOX` row in the cell that already
    carries BOTH frames (its own `value` is canonical, its own
    `detail.bbox_page_px` is page).

    ⚠️ NOT A NEW QUANTITY. There is no persisted `upscale_factor` on a saved
    record -- it is a runtime attribute of the GATHER-time cell object, not
    written down -- so this recovers it from data the record already
    carries twice over (the same box, in both frames), rather than
    inventing one. `Q.CELL_BOX` is not needed either: ONE dual-frame box
    fully determines the transform (two points fix an affine map with a
    known, uniform scale -- `_upscale_to_canonical` resizes a cell by ONE
    factor, never separate x/y ones).

    ⚠️ DECLINED, NEVER GUESSED, where no such row exists in this cell
    (CLAUDE.md rule 6; the same discipline `adjudicate_wedge_anchor`
    states: *"a row without them abstains"*) -- every one of this item's
    three new connections falls through to KEEPING the stroke where this
    returns `None`, exactly as `_beyond_own_stem` does with no staff-space
    unit.
    """
    for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                       subject=cell):
        v = row.value
        d = row.detail or {}
        page = d.get("bbox_page_px")
        if not isinstance(v, (list, tuple)) or len(v) < 5 \
                or not page or len(page) != 4:
            continue
        cx, cy, cw, ch = float(v[1]), float(v[2]), float(v[3]), float(v[4])
        px0, py0, px1, py1 = (float(x) for x in page)
        up = None
        if px1 - px0 > 0:
            up = cw / (px1 - px0)
        elif py1 - py0 > 0:
            up = ch / (py1 - py0)
        if not up:
            continue
        return (px0 - cx / up, py0 - cy / up, up)
    return None


def _stems_connected_to_a_head(ev: Evidence, cell, stems):
    """ROADMAP 2.87 (`OMR_STEM_FINDER=head_contact`), Sean 2026-10-11: *"All stems
    should be connected to a notehead"*. The tests below that count STEMS (a beam
    joins N of them; a neighbour's stem claims a stroke) do not start from a notehead,
    so they read only the strokes `Q.STEM_HEAD_CONTACT` did not DECIDE touch none.
    Flag unset, or the verdict absent/abstained: every stroke, exactly as before."""
    from .stem_value import stems_connected_to_a_head
    return stems_connected_to_a_head(
        ev.verdict(Q.STEM_HEAD_CONTACT, subject=cell), stems)


def _page_view_only_for_copies(ev: Evidence, ncell, row) -> bool:
    """ROADMAP 2.306 r7 (Sean 2026-11-13, "Yes": a stem is filed only with the staff its note belongs to; flag `OMR_PAGE_STEMS`, default OFF):
    a page stem view (reader CV_PAGE_STEMS) filed in this cell ONLY for heads whose decided owner is another staff -- copies in the padded crop
    -- is not this cell's staff's stem. GATHER files the view on every staff the head was seen from where the owner is not yet known there (the
    page owner's ledger reading is deferred on most pages); here the owner IS known (`Q.GLYPH_OWNER`, the verdict EXPORT drops the copy by), so
    the ruling is applied where the fact lives. r6: such views were 519 of 623 (Litolff) / 669 of 748 (Brahms), and this rule then threw the
    home staff's own beam away (his r4 tiles 3, 5, 11). With the flag off, or a view no head reading names, or any naming head owned here: False."""
    from .. import page_stems as _PS
    if not _PS.enabled() or getattr(row, "reader", None) != READERS.CV_PAGE_STEMS:
        return False
    naming = [r for r in ev.rows(Q.PAGE_STEM, scope=Scope.SELF_AND_DESCENDANTS, subject=ncell) if r.value == row.id]
    return bool(naming) and all(owned_by_another_staff(ev, r.subject) for r in naming)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.74 -- a BEAM is thick, straight, and stands on two stems.
#
# Sean, 2026-10-09 (DECISIONS), on 2.65 tiles 1, 4, 15 and 21, where a slur, a
# tie or a hairpin boxed as a beam made an eighth read a sixteenth or a
# 128th: *"A beam must not only connect to its note but also to another
# note."* / *"A beam never has an arc."* / *"The thickness on a beam is
# always more than a hairpin."* Each is a test a stroke must PASS to count as
# this note's beam, and each is READ OFF THE INK (`Q.BEAM_STROKE_INK`, GATHER):
# a test that could not be read ABSTAINS -- the stroke stays and the existing
# rules judge it -- it never passes or fails by default (rule 8).
#
# CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED beyond Sean's
# three lines: the numbers below. A beam is `BEAM_THICKNESS_RATIO_MIN` times
# the staff line's own thickness, measured at the stroke's own columns on the
# plate (a hairpin's line is about one). Falsified by a print-confirmed beam
# under it, a slur over it, or a real beam this drops (`FINDINGS.md` §15
# crops).
# ─────────────────────────────────────────────────────────────────────────────

#: A beam's median thickness, in multiples of the staff line's thickness AT its
#: own columns. Local on purpose (CLAUDE.md §10: a scan's weight changes
#: across a system), a ratio and never a pixel count (two plates, two
#: resolutions).
#:
#: ⚠️ MEASURED ON BOTH PLATES (`FINDINGS.md` §15, the CV strokes with a stem
#: read at BOTH ends -- the strokes most surely beams): Brahms p0-1 172 of 174
#: read 2.5 or more; Litolff p1-3 130 of 131 read 2.0 or more; the thin strokes
#: (hairpin lines, slur and tie arcs, staff-line residue) read 1.75 or less on
#: both. 1.75 sits in the empty interval of both plates (it is the midpoint of
#: the thin population's top, ~1.5, and the thinnest beam, 2.0), and is far
#: from the hairpin line's own ~1.0-1.3.
BEAM_THICKNESS_RATIO_MIN = 1.75


#: ROADMAP 2.82: a stem the ink read at an end of a core must lead to a HEAD the detector
#: boxed -- the head's near edge within this many staff spaces of the beam, on the side
#: the stem runs to, and its box reaching the stem's column within `BEAM_CORE_HEAD_X_SPACES`.
#: Stems run ~3.5 spaces (a chord's outer head sits a space or two farther); 5.5 is the
#: slack. ⚠️ MEASURED, `FINDINGS.md` 2.82: on Litolff's merging plate a thick staff line
#: between a bar's barlines or lattice verticals "stands on a stem at each end" by the ink
#: alone (3 of the first 15 strokes the ink-only rule rescued were exactly that); a vertical
#: run that leads to no detected head is not a stem of a beam.
BEAM_CORE_HEAD_REACH_SPACES = 5.5
BEAM_CORE_HEAD_X_SPACES = 0.4


def _head_at_the_far_end(end: Dict[str, Any], band, heads, space: float) -> bool:
    """Is a detector-boxed head standing at the far end of the stem the ink read at
    `end` (`gather._stem_at_end`: `x`, `side`)? `heads` are canonical `(x, y, w, h)`
    boxes; `band` the core's `(top, bottom)`. False where `side`/`x` are unread, or
    there is no unit (rule 8: not placed, not a stem to a head)."""
    x, side = end.get("x"), end.get("side")
    if x is None or side not in ("up", "down") or not space or space <= 0 \
            or not band or len(band) < 2:
        return False
    top, bot = float(band[0]), float(band[1])
    reach = BEAM_CORE_HEAD_REACH_SPACES * space
    pad = BEAM_CORE_HEAD_X_SPACES * space
    for hx, hy, hw, hh in heads or ():
        if not (hx - pad <= float(x) <= hx + hw + pad):
            continue
        if side == "up" and top - reach <= hy + hh <= top + 0.5 * space:
            return True
        if side == "down" and bot - 0.5 * space <= hy <= bot + reach:
            return True
    return False


def _core_beam_on_two_stems(detail: Dict[str, Any], heads=(), space: float = 0.0):
    """The stroke's CORE (`gather.beam_stroke_ink`, ROADMAP 2.82) where it is
    beam-thick (`BEAM_THICKNESS_RATIO_MIN`) and the ink read a stem at BOTH of its
    ends that leads to a detector-boxed head, else `None`. `found: None` (the ink could
    not say) is not a stem (rule 8), and a record from before 2.82 has no `core` key at
    all: both give `None`, so such a stroke is judged by its median exactly as it was.
    `heads` empty -> no stem leads to one -> never rescued."""
    core = (detail or {}).get("core")
    if not isinstance(core, dict):
        return None
    ratio = core.get("thickness_ratio")
    if ratio is None or ratio < BEAM_THICKNESS_RATIO_MIN:
        return None
    ends = core.get("end_stems") or []
    # ⚠️ A STEM, NOT A BARLINE: a run that leaves the band on BOTH sides (`through`) is
    # a barline or merged staff-line ink; a stem hangs from its beam on one side.
    # `through` unread (`None`/absent) is not "no" (rule 8).
    if not (len(ends) == 2 and all(isinstance(e, dict) and e.get("found") is True
                                   and e.get("through") is False for e in ends)):
        return None
    if not all(_head_at_the_far_end(e, core.get("band"), heads, space) for e in ends):
        return None
    return core


def stroke_thin_by_ink(detail: Dict[str, Any], heads=(), space: float = 0.0) -> bool:
    """`too_thin`: the stroke's median thickness is under `BEAM_THICKNESS_RATIO_MIN`
    staff lines AND no beam-thick core of it stands on a stem at each end. An unread
    thickness is not thin. ONE spelling, read by `_not_a_beam_by_ink`,
    `_beam_anchor_ids` and `notehead_precision._beam_piece_refusal`. ROADMAP 2.82.

    ⚠️ WHY THE CORE: the median is taken over every column of the stroke's box, and a
    detector box that runs past its beam reads a bare staff line in those columns
    (Brahms 317803 pdf 0, q82: a beam 3.2 lines thick in a box 58% staff line, median
    1.3). A beam is thick where it IS and stands on stems at both ends of THAT --
    Sean's own test ("a beam must not only connect to its note but also to another
    note"), applied at the ends of the thick ink. A hairpin's thick end stands on
    nothing."""
    ratio = (detail or {}).get("thickness_ratio")
    if ratio is None or ratio >= BEAM_THICKNESS_RATIO_MIN:
        return False
    return _core_beam_on_two_stems(detail, heads, space) is None


def stroke_end_stems(detail: Dict[str, Any], heads=(), space: float = 0.0):
    """The two ends' stem readings of a stroke: its CORE's where the median is thin
    and the core stands on two stems (`stroke_thin_by_ink` said no for that reason),
    else the box's own. ROADMAP 2.82."""
    ratio = (detail or {}).get("thickness_ratio")
    if ratio is not None and ratio < BEAM_THICKNESS_RATIO_MIN:
        core = _core_beam_on_two_stems(detail, heads, space)
        if core is not None:
            return core.get("end_stems") or []
    return (detail or {}).get("end_stems") or []


#: How far a beam may bow from straight, in staff spaces (the sagitta of a
#: parabola fitted to its straightest edge or centre line). "A beam never has
#: an arc."
#:
#: ⚠️ MEASURED, AND IT IS THE LOOSER OF THE TWO RULERS. Brahms p0-1 and
#: Litolff p1-3: every CV stroke at or over the thickness cut reads 0.00-0.23
#: spaces but one (a real Brahms beam FUSED to a slur's tail, 0.30); the thin
#: slur strokes read 0.18-0.26. The populations overlap, so a cut that keeps the
#: fused beam cannot refuse a slur by its bow alone -- the thickness rule does
#: that work. What this cut refuses is a THICK stroke bowed past it: on both
#: plates, detector boxes over a whole cluster of ink (0.4-1.4 spaces).
BEAM_SAGITTA_MAX_SPACES = 0.40

#: A detector box wider than this (staff spaces) is not ONE notehead: a head is
#: ~1.3 spaces wide and a whole note ~1.8 (CLAUDE.md §10). Measured on Brahms p1
#: (`FINDINGS.md` §16): a `noteheadWholeOnLine` box 3.2 spaces wide stood over a
#: real stem-down beam (cell 1/0/0/4) and would have refused it as "the heads'
#: ink" -- so a box this wide is a cluster the detector drew, never evidence of
#: where a head's ink is.
BEAM_HEAD_BOX_MAX_SPACES = 2.2


def _notehead_glyph_boxes(ev: Evidence, cell, space: float):
    """Canonical `(x, y, w, h)` of every DETECTOR-boxed notehead in THIS
    cell -- the same `Q.GLYPH_BOX` family `_ledger_line_glyph_boxes` reads, at
    the same canonical frame `Q.BEAM_STROKE` is in -- that is head-SIZED
    (`BEAM_HEAD_BOX_MAX_SPACES`). `[]` where the cell has no staff-space unit:
    without it a box cannot be judged a head, and the rule then does not run.
    ROADMAP 2.75."""
    out = []
    if not space or space <= 0:
        return out
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell):
        v = r.value
        if (isinstance(v, (list, tuple)) and len(v) >= 5
                and str(v[0]).startswith("notehead")):
            b = _xywh_head(v)
            if b is not None and b[2] <= BEAM_HEAD_BOX_MAX_SPACES * space:
                out.append(b)
    return out


def _covered_fraction(box, others) -> float:
    """The fraction of `box`'s area (`x, y, w, h`) that lies inside the UNION
    of `others` -- exact (a sweep over the y breakpoints), because a row of
    heads overlaps itself and summing the intersections would count a shared
    corner twice."""
    x, y, w, h = box
    if w <= 0 or h <= 0:
        return 0.0
    clipped = []
    for ox, oy, ow, oh in others:
        x0, x1 = max(x, ox), min(x + w, ox + ow)
        y0, y1 = max(y, oy), min(y + h, oy + oh)
        if x1 > x0 and y1 > y0:
            clipped.append((x0, y0, x1, y1))
    if not clipped:
        return 0.0
    ys = sorted({c[1] for c in clipped} | {c[3] for c in clipped})
    area = 0.0
    for ya, yb in zip(ys, ys[1:]):
        spans = sorted((c[0], c[2]) for c in clipped if c[1] <= ya and c[3] >= yb)
        covered, last = 0.0, None
        for a, b in spans:
            if last is None or a > last:
                covered += b - a
                last = b
            elif b > last:
                covered += b - last
                last = b
        area += covered * (yb - ya)
    return area / float(w * h)


def _voice_stems(own_stems, head_box):
    """`{"up": [stems], "down": [stems]}` -- this head's own stems split by
    which way they run from the head's centre. A head with a stem each way is
    one printed head shared by TWO voices (a unison): each voice's stem has its
    OWN beam. ROADMAP 2.75."""
    if head_box is None:
        return {"up": [], "down": []}
    hyc = head_box[1] + head_box[3] / 2.0
    out = {"up": [], "down": []}
    for s in own_stems:
        b = _xywh(s)
        if b is None:
            continue
        out["up" if (b[1] + b[3] / 2.0) < hyc else "down"].append(s)
    return out


#: A stroke stands on stems where at least this many DIFFERENT read stems END
#: inside its box. ROADMAP 2.77b (Sean, 2.74: *"A beam must not only connect to
#: its note but also to another note."*) -- the same two stems, counted off the
#: CV stem rows instead of the ink reader's end window.
#:
#: ⚠️ MEASURED, `FINDINGS.md` §16.7. Over the 109 strokes the ink reader read
#: at BOTH ends with a stem found at NEITHER (thick and straight: the population
#: 2.77's `no_stem_at_ends` refuses) on Litolff p0-3 and Brahms p0-1, 5 have two
#: or more read stems ending inside their box, and all 5 are printed beams on
#: the page crops (a sloped beam's end window misses its stem; 4 of the 5 are
#: detector boxes); the dynamic letter's foot bar 2.77 was built to refuse has
#: none (its stems end 24-36 px above it); 5 have exactly one and 99 none (not
#: eye-checked: they stay refused, as before).
BEAM_STEMS_ENDING_MIN = 2

#: Two read stems closer than this (staff spaces, centre to centre) are one
#: stem read twice (a stem fused to a head and cut in two), not two stems.
BEAM_STEMS_ENDING_SEPARATION_SPACES = 0.4


def _stems_ending_in(box, stems, separation: float) -> int:
    """How many DIFFERENT read `Q.STEM` stems END inside this stroke's box: the
    stem overlaps the box in x and its top or bottom edge lies within the box's
    y range. A stem that merely passes beside or through a stroke (a bar under
    a beam, a secondary beam across stems) ends elsewhere and is not counted.
    ROADMAP 2.77b.

    ⚠️ INSIDE THE BOX, NOT WITHIN A TOLERANCE OF IT, and measured: the stems
    that stand on a dynamic letter's foot bar (Litolff p3) end 24-36 px above
    it and a tolerance of the join's size (80 px) would credit them."""
    bx, by, bw, bh = box
    xs = []
    for s in stems:
        sb = _xywh(s)
        if sb is None:
            continue
        sx, sy, sw, sh = sb
        if sx + sw < bx or sx > bx + bw:
            continue
        if by <= sy <= by + bh or by <= sy + sh <= by + bh:
            xs.append(sx + sw / 2.0)
    xs.sort()
    distinct, last = 0, None
    for x in xs:
        if last is None or x - last > separation:
            distinct += 1
            last = x
    return distinct


BEAM_STEM_LEVELS_ENV = "OMR_BEAM_STEM_LEVELS"


#: `wedge_box` (class 3, the hairpin) is NAMED, NOT BUILT -- ROADMAP 2.25b.
#: An exploratory pass priced it on real Brahms/Litolff gathers and eye-
#: checked crops before this decision was reverted: the `>= 2 stems`
#: override (borrowed from the arc class, below) did not reliably
#: separate a real down-stem beam from a hairpin's own ink, because
#: CLAUDE.md §10's own convention -- "a hairpin sits UNDER its staff" --
#: puts a hairpin in the SAME territory a down-stem's beam legitimately
#: occupies; 2 of 2 wedge-tagged crops looked like a real beam wrongly
#: discounted. A wrongly dropped beam WRITES A WRONG VALUE, which is worse
#: than the narrowing this class would have prevented, so it stays out of
#: `adjudicate_duration` (Sean, before merge). `Q.WEDGE_ANCHOR` also
#: cannot gate it -- it runs AFTER `duration` in `adjudicate.ORDER` -- so
#: there is no stronger fact to build this on without a bigger change.
#: `benchmarks/omr-missing-notes-2026-09/FINDINGS.md` SS13h.


#: `flag8thUp` -> 1 level, `flag16thDown` -> 2, and so on. DERIVED from
#: `rhythm._FLAG_DURATIONS` rather than restated, so the two cannot drift.
#:
#: ⚠️⚠️ A FLAG CLASS NAMES A VALUE, IT IS NOT A TALLY. `adjudicate_duration`
#: did `levels = len(flags)`, so a single `flag16thUp` -- one glyph, two
#: levels -- read as an EIGHTH. Counting glyphs is right for beam strokes,
#: which are drawn one per level, and wrong for flags, which are drawn as one
#: glyph however many hooks it has.
def _flag_levels_table() -> Dict[str, int]:
    from ...rhythm import _FLAG_DURATIONS
    out: Dict[str, int] = {}
    for name, (beats, _type) in _FLAG_DURATIONS.items():
        levels = 0
        v = 1.0
        while v > beats + 1e-9:
            v /= 2.0
            levels += 1
        out[name] = levels
    return out


_FLAG_LEVELS = _flag_levels_table()


def _flag_levels_for(value) -> Optional[int]:
    return _FLAG_LEVELS.get(str(value).lower())


#: The ROLE-half of a flag class: `flag8thUp` -> `up`, `flag16thDown` ->
#: `down`. ⚠️ THE SUFFIX AND NOTHING ELSE. The SHAPE-half -- how many hooks --
#: is `_FLAG_LEVELS`' business and is read there; these two functions read one
#: name for two different claims ON PURPOSE, which is the whole of ROADMAP
#: 2.12's methodology said in two lookups.
_FLAG_ROLE_SUFFIX = {"up": "up", "down": "down"}


def _flag_class_direction(value) -> Optional[str]:
    """Which way the DETECTOR says this flag's stem points -- one witness.

    ⚠️ IT IS A GUESS FROM A CROP AND IS TREATED AS ONE. A flag is drawn from
    the far end of a stem, so a reader with the stem in hand knows the
    direction and a reader with only the flag's own 40 px is inferring it from
    the hook's curl. `adjudicate_stem_direction` has the stem
    (`gather_cv_lines` reads 916 of them on a three-page record) and decides
    the same fact from it; this value exists so the two can DISAGREE on the
    record instead of one of them silently standing in for the other.
    """
    s = str(value).lower()
    for suffix, direction in _FLAG_ROLE_SUFFIX.items():
        if s.endswith(suffix):
            return direction
    return None


def _flag_direction(ev: Evidence, flags) -> Dict[str, Any]:
    """ROADMAP 2.12e — a flag's stem direction is the STEM's, not its name.

    ⚠️ THE FLAG IS STILL A FLAG WHATEVER WAY IT POINTS. Its SHAPE claim -- *a
    flag of N hooks stands on this stem* -- is what `_flag_levels_for` reads
    and what sets the duration, and it is untouched here. Only the ROLE-half
    is reassigned, and a disagreement never drops the flag: a detector that
    curled the hook the wrong way has still seen a flag.

    ⚠️ IT DECIDES NOTHING AND CHANGES NO DURATION, DELIBERATELY. Nothing on
    this path reads a flag's `Up`/`Down` suffix today -- the audit's row 9 is
    *"THE VALUE EXISTS AND NOTHING READS IT"* -- so the whole of this line is
    a CONNECT (CLAUDE.md §2 rule 6): it puts the comparison on the record,
    where none was, so a later stage can weigh it and so the disagreement rate
    can be measured at all. A rule that ACTED on the disagreement would be a
    new mechanism and needs its own roadmap item and its own print check.

    ⚠️ AND THE UNJOINABLE COUNT IS WHY THE LINE EXISTS. `source` says which of
    three things happened -- the stem answered, the stem ABSTAINED, or no
    `stem_direction` verdict reached this head at all -- because *no reader
    ran* and *the reader could not say* are the distinction the record exists
    for (CLAUDE.md §4b) and folding them would hide the join's real reach.
    """
    claims = [c for c in (_flag_class_direction(f.value) for f in flags)
              if c is not None]
    if not flags:
        return {}
    out: Dict[str, Any] = {"flag_class_says": sorted(set(claims)) or None}

    v = ev.verdict(Q.STEM_DIRECTION)
    if v is None:
        out["flag_direction"] = None
        out["flag_direction_source"] = "no_stem_direction_verdict"
        return out
    if v.outcome is not Outcome.DECIDED:
        out["flag_direction"] = None
        out["flag_direction_source"] = "stem_direction_" + v.outcome.value
        out["stem_direction_reason"] = v.reason
        return out

    stem_says = str(v.value)
    out["flag_direction"] = stem_says
    out["flag_direction_source"] = "stem_direction"
    # ⚠️ RECORDED, NEVER DROPPED. The flag keeps counting as a flag and the
    # detector's opinion keeps its place beside the stem's answer; what is
    # written down is that the two do not agree about this one piece of ink.
    if claims and any(c != stem_says for c in claims):
        out["detector_role_disagrees"] = True
    return out


def flag_levels_by_hooks(class_levels: int, counted: Optional[int]) -> int:
    """ROADMAP 2.306 r14 (Sean on r14 tile 8: "It was definitely just an 8th note, not a 16th note"): a stem carries as many flags as hooks hang
    from its tip; the detector's class name never adds one. `counted`: the stem-tip reader's single hook count (`_stem_tip_hook_count`), None where
    it saw no hook or could not count. Returns the flag level to read. Never raises the class's level, never goes below one flag, and with no
    count returns the class's level unchanged (today's reading). Pure."""
    if counted is None or isinstance(counted, bool) or not 1 <= int(counted) < int(class_levels):
        return int(class_levels)
    return int(counted)


def flag_hangs_right_of(stem, flag) -> bool:
    """ROADMAP 2.306 r14 (default ON, Sean 2026-11-16 landing the flag fixes alone; Sean's r14 tile 2, Brahms p0 glyph/0/0/9/3/5, "quarter note": the flag of the note before it was
    read on its stem). A flag hangs from its own stem's tip to the RIGHT, whichever way the stem points. A flag whose ink lies wholly LEFT of a
    stem's centre line is the flag of the note before -- never this stem's. Never refuses a flag that reaches the stem's right. `stem`, `flag`:
    (x, y, w, h) in one frame. Pure."""
    return flag[0] + flag[2] > stem[0] + stem[2] / 2.0


def _attached_flags(ev: Evidence, cell, attached_stems, tol: float = 0.0):
    """The flags on THIS notehead's stem: (rows, levels).

    ⚠️⚠️ `Q.FLAG` IS GATHERED ON THE FLAG'S OWN GLYPH SUBJECT AND WAS READ ON
    THE NOTEHEAD'S, so not one of 134 rows on a three-page record ever reached
    a duration -- `beam_evidence == "flag"` fired ZERO times. `ev.rows(Q.FLAG)`
    asks the subject under adjudication, and a flag is a different detection
    with its own glyph index. The mark had to be ATTACHED and nothing attached
    it.

    ⚠️ THE ATTACHMENT IS THE STEM, AND HERE THAT IS STRICTLY BETTER THAN THE
    LEGACY RULE. `rhythm._flag_for_notehead` matches on x-centre proximity and
    says in its own docstring that it cannot enforce stem direction because
    "the notehead's stem direction isn't reliably available from a 0-stem
    detector". On this path the stems ARE available -- `gather_cv_lines`
    reads them -- so a flag is claimed only where it touches a stem that
    touches this head. A flag is drawn FROM the stem's far end, so the two
    boxes meet.

    Measured on the engraved Beethoven 5 iv fixture: m211 prints 100 eighths
    and 80 eighth rests, and every one of those eighths was read as a QUARTER
    -- four `quarter + 8th-rest` pairs summing to 6.0 in a 4/4 bar, on 20 of
    23 staves.

    ⚠️ ROADMAP 3.4g-4: A REFUSED FLAG IS SKIPPED BEFORE THE STEM TEST, not
    after. `Q.FLAG_IS_NOT_A_FLAG` is decided on the flag's own glyph subject
    (`f.subject`), the same one `Q.FLAG` is gathered on, so no join is needed
    -- unlike the key-signature marker, this family's quantity already names
    its glyph.
    """
    # ⚠️ NO `if not attached_stems: return` FAST PATH. One was written and a
    # mutation arm SURVIVED it -- `any()` over an empty list is already False,
    # so the early return was a second spelling of a rule that lives one line
    # below, and a rule a mutation cannot break is a protection that is not
    # there. Deleted rather than propped up with a test.
    boxes = _cell_boxes(ev, cell)
    out = []
    for f in ev.rows(Q.FLAG, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        refusal = ev.verdict(Q.FLAG_IS_NOT_A_FLAG, subject=f.subject)
        if refusal is not None and refusal.outcome is Outcome.DECIDED \
                and refusal.value is True:
            continue
        box_row = boxes.get(f.subject.to_key())
        box = _xywh_head(box_row.value) if box_row else None
        if box is None:
            continue
        # ⚠️ ROADMAP 2.18b: within `tol` (`STEM_JOIN_TOLERANCE_SPACES`), not
        # overlap. 13 of 134 detected flags on Breitkopf p1 stood 0.01-0.32
        # spaces off their stem and were never attached, so the note was
        # written a QUARTER with the flag's own box on the record.
        # ROADMAP 2.306 r14: and on its RIGHT -- a flag wholly left of the stem is the note before's (`flag_hangs_right_of`)
        if any(_box_gap(_xywh(st), box) <= tol and flag_hangs_right_of(_xywh(st), box)
               for st in attached_stems if _xywh(st)):
            out.append(f)
    # ⚠️ THE MAX, NOT THE SUM. Two flag detections on one stem are two
    # readings of one glyph, not two glyphs; a 16th flag alone already says
    # two levels.
    levels = 0
    for f in out:
        lv = _flag_levels_for(f.value)
        if lv:
            levels = max(levels, lv)
    return out, levels


def _flags_on_reach_stem(ev: Evidence, cell, head_box, side: str, reach_row, tol: float):
    """The detector's flag boxes standing at the tip of the stem `Q.HEAD_STEM_REACH` read: (rows, levels). ROADMAP 2.83.

    ⚠️⚠️ `_attached_flags` joins a flag to the CV stem that touches the head, so a head whose stem the CV rung never found
    (two stacked heads fuse into one too-wide component) could not carry a flag the detector HAD boxed at its stem's tip --
    `flags_attached` 0 and a quarter written (Sean's page, `q129`/`q132`). The ruler (`Q.HEAD_STEM_REACH`, a ruler on the page
    raster beside THIS head, never a stroke) says which way the stem runs and where it ENDS (`down_tip_y` / `up_tip_y`, page
    px); the stem stands on the head's side edge CLAUDE.md 10 fixes (down -> left, up -> right). That stands in for the CV stem,
    and a flag box attaches only where it hangs off THAT tip by the CV path's own test (`gather._flag_box_hangs_off_stem`: its
    left edge within `STEM_TIP_OWN_FLAG_X_SPACES` of the stem, its tip-side edge within `STEM_TIP_OWN_FLAG_TIP_SPACES` of the
    tip) AND its class direction agrees with the ruler's. A refused flag is skipped, as in `_attached_flags`. No ruler row, no
    tip, no cell unit: nothing attaches (no tip to hang a flag from is not a licence to guess one onto the head).
    """
    from .. import gather as _gather
    d = reach_row.detail or {}
    page_head = d.get("head_box_page")
    tip_page = d.get("down_tip_y" if side == "down" else "up_tip_y")
    if not page_head or len(page_head) < 4 or tip_page is None or tol <= 0:
        return [], 0
    hx, hy, hw, hh = head_box
    px0, py0, px1, py1 = (float(v) for v in page_head[:4])
    if px1 <= px0 or hw <= 0:
        return [], 0
    scale = hw / (px1 - px0)                       # canonical px per page px: one scale, both axes
    tip = hy + (float(tip_page) - py0) * scale     # the ruler's tip, in this cell's frame
    space = tol / STEM_JOIN_TOLERANCE_SPACES
    if side == "down":
        sx0, sx1 = hx - 0.1 * space, hx + 0.25 * space
        top, bottom = hy + hh / 2.0, tip
    else:
        sx0, sx1 = hx + hw - 0.25 * space, hx + hw + 0.1 * space
        top, bottom = tip, hy + hh / 2.0
    x_slack = _gather.STEM_TIP_OWN_FLAG_X_SPACES * space
    reach = _gather.STEM_TIP_OWN_FLAG_TIP_SPACES * space
    boxes = _cell_boxes(ev, cell)
    out = []
    for f in ev.rows(Q.FLAG, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if _flag_class_direction(f.value) != side:
            continue
        refusal = ev.verdict(Q.FLAG_IS_NOT_A_FLAG, subject=f.subject)
        if refusal is not None and refusal.outcome is Outcome.DECIDED \
                and refusal.value is True:
            continue
        box_row = boxes.get(f.subject.to_key())
        box = _xywh_head(box_row.value) if box_row else None
        if box is None:
            continue
        bx0, by0, bw, bh = box
        by1 = by0 + bh
        if not (sx0 - x_slack <= bx0 <= sx1 + x_slack):
            continue
        if (side == "up" and abs(by0 - top) <= reach and by1 > top) \
                or (side == "down" and abs(by1 - bottom) <= reach and by0 < bottom):
            out.append(f)
    levels = 0
    for f in out:
        lv = _flag_levels_for(f.value)
        if lv:
            levels = max(levels, lv)
    return out, levels


#: ROADMAP 2.319 r2: A FLAG HANGS ON THE STEM ITS INK MEETS (Sean 2026-11-18: "We use the boxes to identify something, but then claim only the
#: ink. And when joining things or separating things, we use the ink to distinguish or connect, not the boxes"). `_attached_flags` joins a flag box
#: to the stem FINDER's stems; where the finder joined no stem to the head (Brahms p25 0/3/1/3: a false `clefF` box over the note, the finder's stem
#: refused under it) the flag the detector boxed was never asked, and with the bar-crop beam reader retired nothing else gave the note its value: a
#: printed flagged eighth written a quarter. The one beam count HAS the stem, found by its ink (`beam_strokes.beam_count`, `stem_touches`). A flag
#: box identifies the flag; its ink (`Q.GLYPH_STROKES`, the strokes it covers) is joined to that stem where one of those strokes touches the stem's
#: ink, on the stem's right (`flag_hangs_right_of`), pointing the stem's way where its class names a way. Structural, no number. Never through ink
#: another mark claimed (the head's own body touches its stem), never a box whose ink does not touch the stem, never where the count found no stem.
FLAG_ON_THE_INK_STEM = True


def flag_ink_meets_stem(way: Optional[str], flag_box: Sequence[float], covered: Sequence[int], views_by_ord: Dict[int, Any],
                        stems: Sequence[Dict[str, Any]]) -> bool:
    """2.319 r2 (`FLAG_ON_THE_INK_STEM`): the flag box `flag_box` (class direction `way`, None if it names none), whose ink is the strokes `covered`
    (`Q.GLYPH_STROKES`), hangs on one of the one beam count's `stems` (`stem_box`, `stem_touches`, `side`): a stroke of its ink that no other mark
    claimed touches the stem's ink, the flag reaches right of the stem, and it points the stem's way. Pure."""
    ink = {int(o) for o in covered if int(o) in views_by_ord and views_by_ord[int(o)].kind not in ("owned", "contested")}
    for st in stems:
        if not st.get("stem_box") or st.get("side") not in ("up", "down"):
            continue
        if way is not None and way != st["side"]:
            continue
        if ink & set(st.get("stem_touches") or ()) and flag_hangs_right_of(tuple(st["stem_box"]), tuple(flag_box)):
            return True
    return False


def _flags_on_ink_stem(ev: Evidence, cell, one_beam: Optional[Dict[str, Any]]):
    """The detector's flags whose INK touches the stem the one beam count found by ink: (rows, levels, glyph-stroke rows). ROADMAP 2.319 r2."""
    if not FLAG_ON_THE_INK_STEM or one_beam is None or one_beam.get("state") == "silent":
        return [], 0, []
    stems = [st for st in one_beam.get("stems") or () if st.get("stem_box") and st.get("side") in ("up", "down")]
    if not stems:
        return [], 0, []
    views = {v.ordinal: v for v in _stroke_views(ev, cell)}
    boxes = _cell_boxes(ev, cell)
    out, used = [], []
    for f in ev.rows(Q.FLAG, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        refusal = ev.verdict(Q.FLAG_IS_NOT_A_FLAG, subject=f.subject)
        if refusal is not None and refusal.outcome is Outcome.DECIDED and refusal.value is True:
            continue
        box_row = boxes.get(f.subject.to_key())
        box = _xywh_head(box_row.value) if box_row else None
        gs = ev.rows(Q.GLYPH_STROKES, subject=f.subject)
        if box is None or not gs or not isinstance(gs[-1].value, (list, tuple)):
            continue
        if flag_ink_meets_stem(_flag_class_direction(f.value), box, gs[-1].value, views, stems):
            out.append(f)
            used.append(gs[-1])
    levels = 0
    for f in out:
        lv = _flag_levels_for(f.value)
        if lv:
            levels = max(levels, lv)
    return out, levels, used


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# ROADMAP 2.615 (`OMR_FLAG_READ_FROM_ITS_INK_AT_A_JOINED_STEM`, default ON). AN EIGHTH STANDING ALONE WHOSE FLAG THE DETECTOR NEVER BOXED: the flag is
# read from its OWN INK at the tip of the stem the head's ink touches (the one beam count's stem, joined by ink: Sean 2026-11-18, "when joining things
# or separating things, we use the ink to distinguish or connect, not the boxes"). STAGED ADJUDICATE, in the flag join of `adjudicate_duration`.
#
# THE RULE, as a musician would say it: a flag is ink that leaves the free tip of the stem on its RIGHT, hangs back toward the head, and reaches out
# past the stem's own width. It touches the stem (directly, or through the pieces of its own stroke: Litolff SHATTERS a flag into a blob that
# touches the stem and a curve that does not). The pieces are read from the stroke map, where every other mark's ink is already claimed.
# (round 5) A flag IS: ink that hangs from the free tip of a stem a stem long, ends in open paper and joins nothing but stems. NEVER off a stem shorter than a stem
# (`beam_strokes.SHORT_STEM_SPACES`), never ink that is also joined to a head, barline, ledger line or any other mark's stroke.
# THE NEVER: never a beam, thick or thin (a stem that touches a stroke running across several stems is a beamed note's: the beam count's), never ink another mark owns (a head, a word, a ledger
# line, a slur), never ink on the stem's left as well (a ledger line, a slash crosses both sides), never a piece that rises AWAY from the head (a
# hairpin's end touching the tip), never a sliver that hugs the stem, never where the old tip reader already saw a hook (it COUNTS the hooks; this
# reader says only "a flag is there"). Where any of these holds the answer is "cannot tell" and NOTHING changes; a plain quarter stays a quarter.
# WRITTEN: an eighth GUESSED (blue), the sixteenth and the quarter beside it -- not READ, because no judged mark of Sean's holds it yet.
#
# Where each value is read from: place on the staff and size of every piece, the stem's tip and the side it hangs on -- INK (the stroke map's strokes
# and their `touches`, the one beam count's stem stroke). The detector's boxes say only where the head is. Nothing is read from a box's centre or edge.
# What was tried and dropped on this symbol: 2.83 (the ruler's stem), 2.146, 2.319 r2 (`_flags_on_ink_stem`: a flag BOX whose ink touches the stem),
# 2.318 r5 / 2.437 (the stem-tip window read a ledger line and the word `Vcl.` as hooks; 549 unread Litolff tips, mostly real quarters).
# CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: the cuts below are in staff spaces of the page's own ink, measured on 20 lost lone
# eighths (10 with a flag, 10 beamed) and 1,179 quarters of Sean's on two plates (Litolff full size, Breitkopf); a third publisher has not been read.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
FLAG_READ_FROM_ITS_INK_ENV = "OMR_FLAG_READ_FROM_ITS_INK_AT_A_JOINED_STEM"
FLAG_INK_RULE = "flag_ink_at_joined_stem"
#: the flag leaves the stem AT its tip: the ink chain starts within this many staff spaces of the stem stroke's end (toward the head)
FLAG_INK_START_SPACES = 1.3
#: and hangs on the stem's RIGHT only: no piece of the chain reaches left of the stem's centre by more than this
FLAG_INK_LEFT_SPACES = 0.30
#: it reaches out past the stem's own edge by at least a stem's thickness on these plates, and is at least this tall along the stem
FLAG_INK_REACH_SPACES = 0.25
FLAG_INK_MIN_HEIGHT_SPACES = 0.8
#: the flag's farthest point to the right stands on the head's side of the tip (it curls back toward the head), never beyond it
FLAG_INK_FAR_END_SPACES = 0.0
#: the window the pieces are looked for in, staff spaces from the stem's tip (outward -OUT, inward IN) and from the stem's centre line
FLAG_INK_WINDOW_OUT = 1.5
FLAG_INK_WINDOW_IN = 4.0
FLAG_INK_WINDOW_X = 3.0
_FLAG_INK_BEAMS = ("beam", "beam_stub", "beam_doubt")


def _flag_ink_beamish(v: Any, role: Dict[int, Dict[str, object]]) -> bool:
    """A stroke that is a beam's, never a flag's: a beam role, or a THIN stroke running across stems (`span_thin`) that is flat (`horizontal`) or crosses three
    or more stems. A short curve that touches this stem and the next note's (a flag curling toward its neighbour) is not."""
    r = role.get(v.ordinal, {})
    if r.get("role") in _FLAG_INK_BEAMS:
        return True
    return r.get("role") == "span_thin" and (v.kind == "horizontal" or int(r.get("stems") or 0) >= 3)


def flag_read_from_its_ink_enabled() -> bool:
    """`OMR_FLAG_READ_FROM_ITS_INK_AT_A_JOINED_STEM` (ROADMAP 2.615), default ON since 2026-12-22; deny-list: unset = ON,
    0/false/no/off and the empty string turn it off."""
    return os.environ.get(FLAG_READ_FROM_ITS_INK_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


#: ROADMAP 2.714: the reason word of a flag the ink shows and could not count (INFER `write_fewest_flags_seen` reads it)
FLAG_NOT_COUNTED_REASON = "flag_seen_not_counted"


def _flag_seen_not_counted(ink_flags: Dict[str, Any], base: float, n_dots: int, ratio, ev: Evidence, used, shared) -> Ruling:
    """2.714: the ruling of a flag seen and not counted: NARROWED to the counts its ink leaves open, every one at least one flag -- never the head's own
    value. A decided note on the same stem settles it in EVALUATE (`reconcile_chord_duration`); left open, INFER writes the fewest flags blue
    (`write_fewest_flags_seen`)."""
    cands = []
    for lv in range(ink_flags["lo"], ink_flags["hi"] + 1):
        t = _at_level_value(base, lv, n_dots)
        cands.append(Candidate(value={"beats": _scale(t, ratio, ev), "written": t, "dots": n_dots, "beam_levels": lv},
                               support=2.0 if lv == ink_flags["lo"] else 1.0))
    return Ruling.narrow(cands, "flag_seen_not_counted", used=tuple(used), **shared, hooks_min=ink_flags["lo"], hooks_max=ink_flags["hi"])


#: ROADMAP 2.714: two stems filed on one head end at the same free tip within this many spaces
SAME_TIP_SPACES = 0.3


def _at_the_free_tip(ev: Evidence, cell, stems, rows):
    """ROADMAP 2.714. `rows` (tip readings) without those taken at an end that is not the free tip: where two stems are filed on one head, only the end that
    runs furthest is free; the other ends inside a head or part way down the same stem. Every other row is returned as it is."""
    far = {s.id: b for s in stems for b in (_xywh(s),) if b is not None}
    if len(far) < 2:
        return rows
    sr = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    if not sr or not sr[-1].value:
        return rows
    out = {"top": lambda b: -b[1], "bottom": lambda b: b[1] + b[3]}
    furthest = {end: max(f(b) for b in far.values()) for end, f in out.items()}
    return tuple(r for r in rows if (r.detail or {}).get("stem_row_id") not in far or r.detail.get("end") not in out
                 or furthest[r.detail["end"]] - out[r.detail["end"]](far[r.detail["stem_row_id"]]) <= SAME_TIP_SPACES * float(sr[-1].value))


def flags_by_ink(ev: Evidence, cell, own_stems, attached, side: Optional[str], boxes: Sequence[Any],
                 page_read: Optional[tuple] = None) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.714 (`OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK`). How many flags this head's own stem carries, from the flag strokes counted at its free tip
    (`Q.STEM_TIP_INK`, reader `flag_strokes`) and from nothing else. `boxes` (the flag marks on this stem) say only that a flag was seen here: where to look. It
    never gives, bounds or votes on the count. None where neither the ink nor a box says a flag is there; else `{"counted": int or None, "lo", "hi",
    "why", "rows"}`: `counted` None is a flag seen and not counted (never fewer than one, `why` the reader's own reason word)."""
    ids, boxed = {s.id for s in own_stems} or {s.id for s in attached}, bool(boxes)
    marks = {b.subject.to_key() for b in boxes}
    # ROADMAP 2.687 with 2.714: where the page decided the head's stem from its ink, that stem and its free end are where the strokes are counted
    page_ends, another = _page_free_ends(ev, page_read)
    if side in ("up", "down"):       # one head of two voices: only the stem that runs this way
        page_ends = {i: e for i, e in page_ends.items() if e == ("top" if side == "up" else "bottom")}
    if another and not boxed:
        return None            # a claimed slur's or slash's ink at this end: a later reader may mark it, never take it ([3.4])
    if side not in ("up", "down") and not boxed and not page_ends:
        return None
    ends = {"up": ("top",), "down": ("bottom",)}.get(str(side), ("top", "bottom"))

    def mine(rows):         # at this head's stem; where no stem was filed, at the stem's ink found beside its flag mark
        if page_ends:
            at_stem = [r for r in rows if page_ends.get((r.detail or {}).get("stem_row_id")) == (r.detail or {}).get("end")]
        else:
            at_stem = [r for r in rows if ids and (r.detail or {}).get("stem_row_id") in ids and (r.detail or {}).get("end") in ends]
        return at_stem or [r for r in rows if (r.detail or {}).get("flag_glyph") in marks and (r.detail or {}).get("end") in (ends if not page_ends else set(page_ends.values()))]
    read = ev.rows(Q.STEM_TIP_INK, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    read = mine(read if page_ends else _at_the_free_tip(ev, cell, own_stems or attached, read))
    seen = [r for r in read if r.value]
    if seen:
        counted, lo, hi = _stem_tip_hook_count(seen)
        why = "counted" if counted is not None else next((str(r.detail.get("why")) for r in seen if r.detail.get("hooks") is None), "stems_disagree")
        return {"counted": counted, "lo": lo, "hi": hi, "why": why, "rows": [r.id for r in seen]}
    if not boxed:
        return None
    # a box where to look, and no stroke counted there: the flag is seen and not counted -- one flag or two, never the box's own number
    whys = sorted({str((r.detail or {}).get("why")) for r in
                   read + mine(ev.refusals(Q.STEM_TIP_INK, scope=Scope.SELF_AND_ANCESTORS, subject=cell))})
    return {"counted": None, "lo": 1, "hi": 2, "why": "+".join(whys) if whys else "no_stem_row_to_count_at", "rows": [r.id for r in read]}


def flag_ink_at_stem_tip(views: Sequence[Any], role: Dict[int, Dict[str, object]], stem: Any, side: str) -> Dict[str, Any]:
    """ROADMAP 2.615. Is there a flag's ink at the tip of this stem? `stem` is the stem's `StrokeView` (the one beam count's stem, joined by ink), `side`
    its direction ("up": the tip is the top). Returns `{"read": bool, "why": reason word, "margins": {...}}`; `"read"` only where EVERY condition holds, and
    `why`/`margins` always say how close a refusal came. Pure: reads only the stroke views and their roles; decides nothing.
    `why`: `no_ink_at_the_tip` (nothing attached to the stem in the tip window: the ordinary quarter), `a_beam_on_the_stem`, `ink_left_of_the_stem`,
    `starts_too_far_from_the_tip`, `a_sliver_hugging_the_stem`, `too_short_along_the_stem`, `rises_away_from_the_head`, or `read`."""
    sp = stem.space_px if stem.space_px > 0 else 1.0
    sx, sy, sw, sh = stem.box
    tip_y = sy if side == "up" else sy + sh
    cx = sx + sw / 2.0
    stem_w = sw / sp
    by_o = {v.ordinal: v for v in views}
    # a stem that touches a beam anywhere is a beamed note's stem: the beam count's, never a flag's
    for j, _c in stem.touches:
        v = by_o.get(j)
        if v is not None and _flag_ink_beamish(v, role):
            # a beam stands at the stem's TIP; a flat thin stroke touching the stem far from the tip (a ledger line at the head's end of a long stem: full-size
            # p9 Violin b289 C6) is not this stem's beam. Same ink, same tip reach as the flag's own start.
            x0_, y0_, w_, h_ = v.box
            inward = (y0_ - tip_y) / sp if side == "up" else (tip_y - (y0_ + h_)) / sp
            if inward <= FLAG_INK_START_SPACES:
                return {"read": False, "why": "a_beam_on_the_stem", "margins": {}}
    # ROADMAP 2.615 r5: a flag hangs from a STEM. A vertical stroke shorter than the tree's own short-stem figure (`beam_strokes.SHORT_STEM_SPACES`, 2.5 staff
    # spaces: an octave is 3.5) is a piece of a stem or a blot, not a stem; its tip is not a free end (pocket Litolff p1 1/0/9/0/10: a 1.8-space stem beside a
    # head the ink says is smaller than one head; p4 4/1/3/3/6: 1.7 spaces beside an ornament). Every real read stands on a stem of 4.1 spaces or more.
    if stem.length < _BS.SHORT_STEM_SPACES:
        return {"read": False, "why": "stem_shorter_than_a_stem", "margins": {"stem_length": round(stem.length - _BS.SHORT_STEM_SPACES, 3)}}
    near: Dict[int, Dict[str, Any]] = {}
    for v in views:
        if v.ordinal == stem.ordinal:
            continue
        x0, y0, w, h = v.box
        if side == "up":
            i0, i1 = (y0 - tip_y) / sp, (y0 + h - tip_y) / sp
        else:
            i0, i1 = (tip_y - (y0 + h)) / sp, (tip_y - y0) / sp
        if i1 < -FLAG_INK_WINDOW_OUT or i0 > FLAG_INK_WINDOW_IN:
            continue
        dx0, dx1 = (x0 - cx) / sp, (x0 + w - cx) / sp
        if dx1 < -FLAG_INK_WINDOW_X or dx0 > FLAG_INK_WINDOW_X:
            continue
        if v.kind not in ("blob", "curve", "horizontal", "other") or _flag_ink_beamish(v, role):
            continue                        # a head / word / ledger line / slur another mark owns, a vertical (a stem), a beam: not a flag's ink
        near[v.ordinal] = {"i0": i0, "i1": i1, "dx0": dx0, "dx1": dx1, "v": v}
    frontier = [o for o, n in near.items() if any(j == stem.ordinal for j, _c in n["v"].touches)]
    chain = set(frontier)
    while frontier:
        o = frontier.pop()
        for j, _c in near[o]["v"].touches:
            if j in near and j not in chain:
                chain.add(j)
                frontier.append(j)
    if not chain:
        return {"read": False, "why": "no_ink_at_the_tip", "margins": {}}
    nodes = [near[o] for o in chain]
    i0 = min(n["i0"] for n in nodes)
    i1 = max(n["i1"] for n in nodes)
    dx0 = min(n["dx0"] for n in nodes)
    dx1 = max(n["dx1"] for n in nodes)
    far_x, far_in = None, None
    for n in nodes:
        e = n["v"].ends or ()
        for k in (0, 2):
            if len(e) >= k + 2 and (far_x is None or e[k] > far_x):
                far_x = e[k]
                far_in = (e[k + 1] - tip_y) / sp if side == "up" else (tip_y - e[k + 1]) / sp
    margins = {"starts_within": round(FLAG_INK_START_SPACES - i0, 3), "left": round(dx0 + FLAG_INK_LEFT_SPACES, 3),
               "reach": round(dx1 - stem_w / 2.0 - FLAG_INK_REACH_SPACES, 3), "height": round((i1 - i0) - FLAG_INK_MIN_HEIGHT_SPACES, 3),
               "far_end_inward": None if far_in is None else round(far_in - FLAG_INK_FAR_END_SPACES, 3), "pieces": len(chain)}
    if dx0 < -FLAG_INK_LEFT_SPACES:
        return {"read": False, "why": "ink_left_of_the_stem", "margins": margins}
    if i0 > FLAG_INK_START_SPACES:
        return {"read": False, "why": "starts_too_far_from_the_tip", "margins": margins}
    if dx1 - stem_w / 2.0 < FLAG_INK_REACH_SPACES:
        return {"read": False, "why": "a_sliver_hugging_the_stem", "margins": margins}
    if (i1 - i0) < FLAG_INK_MIN_HEIGHT_SPACES:
        return {"read": False, "why": "too_short_along_the_stem", "margins": margins}
    if far_in is None or far_in < FLAG_INK_FAR_END_SPACES:
        return {"read": False, "why": "rises_away_from_the_head", "margins": margins}
    # ROADMAP 2.615 r5: the flag ends in paper. Its ink joins nothing but its own stem (and, where it curls toward the next note, that note's STEM: a vertical
    # stroke): ink that is also joined to a head, a barline, a ledger line or any other mark's stroke is that mark's, not a flag (pocket p4 4/1/3/3/6: a piece
    # joined to two heads and a barline).
    for o in chain:
        for j, _c in near[o]["v"].touches:
            u = by_o.get(j)
            if j != stem.ordinal and j not in chain and u is not None and u.kind != "vertical":
                return {"read": False, "why": "flag_ink_joined_to_another_mark", "margins": {}}
    return {"read": True, "why": "read", "margins": margins, "chain": sorted(chain), "stem_ordinal": stem.ordinal}


def _flag_from_its_ink_at_joined_stem(ev: Evidence, cell, one_beam: Optional[Dict[str, Any]], head_beams_clear: bool) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.615 (`OMR_FLAG_READ_FROM_ITS_INK_AT_A_JOINED_STEM`). The ink flag read at the tip of the stem the one beam count joined to this head by
    ink (`one_beam["stems"]`, the stem stroke and its side), via `flag_ink_at_stem_tip`. None where there is no ink stem or the count is not a clean "no
    beam" (`head_beams_clear`); a head with two ink stems reads only where both stems' tips read (one stem's tip is not the other's). The dict carries
    `read`, the reason word, the margins, and `rows` (the `Q.STROKE` row ids the reading stands on)."""
    if one_beam is None or one_beam.get("state") != "read" or not head_beams_clear:
        return None
    stems = [st for st in one_beam.get("stems") or () if st.get("stem") is not None and st.get("side") in ("up", "down")]
    if not stems:
        return None
    views = _stroke_views(ev, cell)
    if not views:
        return None
    role = _BS.roles(views, face_join=True, trough=True, one_count=True)
    by_o = {v.ordinal: v for v in views}
    reads = []
    for st in stems:
        sv = by_o.get(st["stem"])
        if sv is None:
            return None
        reads.append((sv, flag_ink_at_stem_tip(views, role, sv, st["side"])))
    if not reads:
        return None
    worst = next((r for _sv, r in reads if not r["read"]), None)
    pick = worst if worst is not None else reads[0][1]
    rows: List[str] = []
    if worst is None:
        for sv, r in reads:
            rows.append(sv.row_id)
            rows.extend(by_o[o].row_id for o in r.get("chain", ()) if by_o.get(o) is not None and by_o[o].row_id)
    return {"read": worst is None, "why": pick["why"], "margins": pick["margins"], "stems": len(reads), "rows": [r for r in rows if r]}


def _right_of_within_reach(dot_box, head_box):
    """The horizontal half of `_in_augmentation_window` alone: the head lies
    wholly LEFT of the dot and no more than five dot-widths away. A staccato
    stands over the head's column, so it is never 'right of' it."""
    dot_x_left, _y0, dot_w, _h = dot_box
    hx, _hy0, hw, _hh = head_box
    if hx + hw > dot_x_left:
        return False
    return dot_x_left - (hx + hw) <= max(dot_w, 12) * 5



def _dots_boxed_as_heads(ev: Evidence, cell, mine, head_box, heads, space,
                         foreign_keys, marks, max_above, max_below, refused=None, note=False):
    """ROADMAP 2.151: the dot-shaped boxes the notehead gate refused that are
    THIS head's augmentation dots (their `Q.GLYPH_BOX` rows).

    A mark counts only where ALL of: it stands in this head's augmentation
    window (right of it, 0.75 sp above .. 0.25 sp below its centre) or, at its
    dot step, right of it within reach; its staff position is THIS head's dot
    step (`mark_head_compatible` True -- unknown is never enough to lengthen
    a note; `reconcile_unjoined_dots` narrows those instead); and this head is
    the best of the cell's KEPT heads for it (reciprocal, as for a dot box).
    """
    if head_box is None:
        return []
    pos = {r.subject.to_key(): r.value for r in ev.rows(
        Q.NOTEHEAD_STAFF_POSITION, scope=Scope.SELF_AND_DESCENDANTS,
        subject=cell)}
    # the dot-class boxes of the cell: a mark on the SAME ink as one of them is
    # that dot boxed twice (Brahms p0 `0/0/6/1/18` under dot `/19`), and the
    # dot box's own role verdict speaks for it -- one source counts once
    boxes = _cell_boxes(ev, cell)
    dot_boxes = []
    for d in ev.rows(Q.AUG_DOT, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        br = boxes.get(d.subject.to_key())
        db = _xywh_head(br.value) if br else None
        if db is not None:
            dot_boxes.append(db)
    out = []
    for key, mb, box_row in marks:
        mcx, mcy = mb[0] + mb[2] / 2.0, mb[1] + mb[3] / 2.0
        if any(abs(mcx - (db[0] + db[2] / 2.0)) <= DOT_TWIN_MAX_SPACES * space
               and abs(mcy - (db[1] + db[3] / 2.0)) <= DOT_TWIN_MAX_SPACES * space
               for db in dot_boxes):
            continue
        if _aug_join.mark_head_compatible(pos.get(key), pos.get(mine)) is not True:
            continue
        best, best_score = None, float("inf")
        for hk, hb in heads:
            if hk in foreign_keys:
                continue
            # the same admission for every head: the box window, or right of
            # it within reach AT ITS DOT STEP (a below-line dot, 2.128)
            if not (_in_augmentation_window(mb, hb, max_above, max_below)
                    or (_right_of_within_reach(mb, hb)
                        and _aug_join.mark_head_compatible(
                            pos.get(key), pos.get(hk)) is True)):
                continue
            if hk != mine and _aug_join.mark_head_compatible(
                    pos.get(key), pos.get(hk)) is False:
                continue
            sc = (mb[0] - (hb[0] + hb[2])
                  + abs(hb[1] + hb[3] / 2.0 - (mb[1] + mb[3] / 2.0)) * 2)
            if sc < best_score:
                best_score, best = sc, hk
        if best == mine:
            # ROADMAP 2.598 r2 (`OMR_DOT_NEVER_ANOTHER_MARKS_INK`, ON since 2026-12-18): ink already read as another mark -- a rest, a tie or slur, a word or
            # letter, a notehead -- is never also a note's dot. Never refuse a dot because a box lies over it: the ink itself must be the other mark's.
            other = _aug_join.dot_is_another_marks_ink(ev, box_row, ev.subject) if note else None
            if other is not None:
                if refused is not None:
                    refused.append({**other, "reason_word": _aug_join.DOT_OTHER_MARKS_INK_REASON})
                continue
            out.append(box_row)
    return out

def _pos_verdicts(ev: Evidence, cell, home: str, head_keys):
    """`pos_of(head_key) -> True | False | None` for THE DOT `ev` is about
    (`None` = cannot tell). ROADMAP 2.128. A callable that is `None`-valued
    for every head when the dot has no position row, so a flag-ON run on a
    record gathered before 2.128 changes nothing.
    """
    dot_rows = ev.rows(Q.DOT_STAFF_POSITION)
    if not dot_rows:
        return lambda _key: None
    dot_row = dot_rows[-1]
    heads = {r.subject.to_key(): r for r in ev.rows(
        Q.NOTEHEAD_STAFF_POSITION, scope=Scope.SELF_AND_DESCENDANTS,
        subject=cell)}

    classes = {}
    if _aug_join.head_step_by_class_enabled():
        classes = {r.subject.to_key(): r.value for r in ev.rows(
            Q.NOTEHEAD_CLASS, scope=Scope.SELF_AND_DESCENDANTS, subject=cell) if isinstance(r.value, str)}

    def pos_of(key):
        return _aug_join.dot_head_compatible(dot_row, heads.get(key), home, classes.get(key))
    return pos_of


def _head_oval(ev: Evidence, subject, box_row, b, space, cell_heads=None):
    """lane-dot-by-ink (`OMR_DOT_BY_HEAD_INK`, default ON): the box a dot is
    measured against for the notehead `subject` -- its own oval of ink where
    the detector box `b` holds only part of the head (`aug_dot_join.
    head_oval_from_ink`, read off the head's `Q.HEAD_INK` filed at GATHER),
    else `b` itself. `cell_heads` = `{key: box}` of every notehead box of the
    cell (refused ones too): ink grown into another of them is not this
    head's. Flag off, or nothing filed: `b`, unchanged."""
    if b is None or box_row is None or not _aug_join.dot_by_head_ink_enabled():
        return b
    ink = ev.rows(Q.HEAD_INK, subject=subject)
    me = subject.to_key()
    oval = _aug_join.head_oval_from_ink(
        b, (box_row.detail or {}).get("bbox_page_px"), ink[-1] if ink else None,
        space, [ob for k, ob in (cell_heads or {}).items() if k != me])
    return oval if oval is not None else b


def _cell_head_boxes(ev: Evidence, cell, boxes):
    """`{key: cell-frame box}` of every notehead-classed box of `cell`, refused or not (lane-dot-by-ink); `{}` with the flag off."""
    if not _aug_join.dot_by_head_ink_enabled():
        return {}
    out = {}
    for r in ev.rows(Q.NOTEHEAD_CLASS, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        row_ = boxes.get(r.subject.to_key())
        b = _xywh_head(row_.value) if row_ else None
        if b is not None:
            out[r.subject.to_key()] = b
    return out


def _in_augmentation_window(dot_box, head_box, max_above, max_below):
    """Does `dot_box` sit in `head_box`'s augmentation-dot window?

    ⚠️ PULLED OUT OF `_attached_dots`'S OWN LOOP, ROADMAP 2.12c, so
    `adjudicate_dot_role` can ask the identical per-candidate question
    without re-deriving it -- a second spelling of "is this box right of and
    level with that head" would be free to drift from the one this project
    already paid to measure. The three tests and their order are unchanged
    from the loop this replaced.
    """
    dot_x_left, _dot_y0, dot_w, dot_h = dot_box
    dot_y = _dot_y0 + dot_h / 2.0
    hx, hy0, hw, hh = head_box
    hx_right = hx + hw
    if hx_right > dot_x_left:
        return False                          # the note must be to the LEFT
    hy = hy0 + hh / 2.0
    above = hy - dot_y                        # positive: the dot sits HIGHER
    if above > max_above or above < -max_below:
        return False
    dx = dot_x_left - hx_right
    if dx > max(dot_w, 12) * 5:
        return False
    return True


#: A staccato sits ABOVE or BELOW its head, centred on the head's x -- the
#: mirror shape of the augmentation-dot window above. ROADMAP 2.12c.
#:
#: ⚠️ MEASURED, PER CLAUDE.md RULE 5/"measure before fixing any cut, and cut
#: in the gap": `benchmarks/omr-shape-role-2026-09/probe/dot_role_offsets.py`
#: over every `augmentationDot` and `articStaccato*` box on the three
#: acceptance records, offset from its NEAREST notehead centre, in staff
#: spaces. The Breitkopf record (6,816 dots, 2,818 staccati -- the larger,
#: cleaner population; Litolff's MERGING plate agrees qualitatively and is
#: noisier) shows two separated clusters:
#:   * augmentation dots: dx +1.00..+1.75 (peak 1.25-1.50, 5,049 of 6,816 --
#:     a notehead is ~1.3 staff spaces wide, so a dot just past its right
#:     edge lands there) and dy in [-0.25, +0.75] -- an INDEPENDENT
#:     confirmation of `DOT_ABOVE_NOTE_MAX_SPACES` / `DOT_BELOW_NOTE_MAX_SPACES`
#:     above, measured from the opposite side;
#:   * staccati: dx in [-0.25, +0.25] (2,378 of 2,818) and |dy| with a VALLEY
#:     at [0.50, 0.75) -- 19 of 2,818 -- then a ramp to a peak at
#:     [1.00, 1.25) -- 970. The cut below is taken in that valley.
#: CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: Sean has not
#: adjudicated a print crop of this family; ask before trusting a borderline
#: case, and see `benchmarks/omr-shape-role-2026-09/FINDINGS.md` Sec.2.12c.
STACCATO_CENTRED_MAX_SPACES = 0.5
#: ROADMAP 2.59: widest gap, head edge to dot, at which a dot may follow a note
#: owned by ANOTHER staff (`OMR_DOT_FOLLOWS_NOTE`).
FOREIGN_DOT_MAX_GAP_SPACES = 0.75
STACCATO_OFFSET_MIN_SPACES = 0.75


def _in_staccato_window(dot_box, head_box, space,
                        centred_max_spaces=STACCATO_CENTRED_MAX_SPACES,
                        offset_min_spaces=STACCATO_OFFSET_MIN_SPACES):
    """Does `dot_box` sit in `head_box`'s staccato window -- centred on its
    x, at least `offset_min_spaces` staff spaces above or below it?"""
    if not space:
        return False
    dx0, dy0, dw, dh = dot_box
    hx, hy0, hw, hh = head_box
    dot_cx, dot_cy = dx0 + dw / 2.0, dy0 + dh / 2.0
    head_cx, head_cy = hx + hw / 2.0, hy0 + hh / 2.0
    if abs(dot_cx - head_cx) > centred_max_spaces * space:
        return False
    if abs(head_cy - dot_cy) < offset_min_spaces * space:
        return False
    return True


#: ROADMAP 2.59 follow-up (lane-staccato-unread, Sean 2026-10-07, Litolff
#: `12/1/6/2/9`: "not sure why it can't see that the first cell is a staccato
#: note"). THE TEST, stated before any count: a staccato's note is read from
#: EVERY real head on the page, not only the heads this staff's strip owns --
#: a note is often filed in (or owned by) the staff just below/above the strip
#: that boxed its staccato dot, exactly like an augmentation dot's (2.59).
#: Window and offset are the home window's own (`STACCATO_CENTRED_MAX_SPACES`,
#: `STACCATO_OFFSET_MIN_SPACES`), plus a REACH the home window never had: the
#: dot lies no farther than `STACCATO_MAX_GAP_SPACES` from the head's nearest
#: edge (= `ownership.DOT_STACK_MAX_SPACES`, the reader's own stacked test).
#: It answers STACCATO ONLY -- a mark above/below a head is never lengthening.
STACCATO_MAX_GAP_SPACES = 2.0


def _foreign_staccato_owner(dot_box, foreign_targets, space):
    """The nearest head, of ANY other staff's strip or owner, whose staccato
    window holds `dot_box` and that is within `STACCATO_MAX_GAP_SPACES` of
    it. -> its key, or None (never a guess: no head in the window abstains)."""
    best, best_dist = None, float("inf")
    dcx = dot_box[0] + dot_box[2] / 2.0
    dcy = dot_box[1] + dot_box[3] / 2.0
    for key, hb in foreign_targets:
        if not _in_staccato_window(dot_box, hb, space):
            continue
        hcy = hb[1] + hb[3] / 2.0
        if abs(hcy - dcy) - hb[3] / 2.0 > STACCATO_MAX_GAP_SPACES * space:
            continue
        dist = (hb[0] + hb[2] / 2.0 - dcx) ** 2 + (hcy - dcy) ** 2
        if dist < best_dist:
            best_dist, best = dist, key
    return best


#: Refusal reasons that name a mark which is never a note (ROADMAP 2.102).
#: ROADMAP 2.277: a box refused BY a later layer's claimed ink (a tremolo slash) is that mark's ink, never a note: no duration. A box refused by the BARLINE claim
#: is treated exactly as its `too_narrow` was (`claim_final.SHAPE_EQUIVALENT_REASONS`, below): its duration verdict feeds the same readers as before.
NOT_A_NOTE_REFUSALS = ("tremolo_slash_crosses_stem", "on_a_dynamic_letter", "claimed_by:page_claim")


REFUSED_HEAD_NO_DURATION_ENV = "OMR_REFUSED_HEAD_NO_DURATION"


def refused_head_no_duration_enabled() -> bool:
    """ROADMAP 2.143, default ON: a head refused as not-a-notehead decides no duration. Only an explicit on-word is ON."""
    import os
    return os.environ.get(REFUSED_HEAD_NO_DURATION_ENV, "").strip().lower() in ("1", "true", "yes", "on")


BAR_SUM_SKIPS_REFUSED_ENV = "OMR_BAR_SUM_SKIPS_REFUSED"


def bar_sum_skips_refused_enabled() -> bool:
    """ROADMAP 2.346, default ON (Sean 2026-11-24 "Start it"; unset = ON, an explicit `0/false/no/off` disables): the meter witnesses'
    bar sum (`_bar_lengths_for`) leaves out a glyph with a DECIDED not-a-note refusal."""
    import os
    return os.environ.get(BAR_SUM_SKIPS_REFUSED_ENV, "").strip().lower() not in ("0", "false", "no", "off")


BAR_AGAINST_NEEDS_MAJORITY_ENV = "OMR_BAR_AGAINST_NEEDS_MAJORITY"


def bar_against_needs_majority_enabled() -> bool:
    """ROADMAP 2.348 (c), default OFF (built, not proposed: only an explicit `1/true/yes/on` enables): a bar speaks AGAINST a candidate meter
    only when the staves that read it are most of the system's staves (`_score_bars`)."""
    import os
    return os.environ.get(BAR_AGAINST_NEEDS_MAJORITY_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _not_a_note_mark(ev: Evidence, refusal) -> Optional[str]:
    """Why a head `adjudicate_notehead_is_not_a_notehead` refused is NOT A NOTE
    AT ALL (and so has no duration), else None.

    Two cases, each from the mark's own evidence: the refusal's reason names a
    non-note mark (`NOT_A_NOTE_REFUSALS`), or a `too_narrow` box stands in the
    COLUMN of a meter sign that a `timeSig*` box on ANOTHER staff of the same
    system prints (a printed meter is on every staff of its system at one x --
    CLAUDE.md §10). The column test is `|dx| < 0.5 * max(w, h)` of the head's
    page box. CONVENTION ASSUMED / FALSIFIED BY a refused-narrow box in a meter
    column that is a real eighth rest or a note / NOT CONFIRMED by Sean.
    """
    if refusal.reason in NOT_A_NOTE_REFUSALS:
        return str(refusal.reason)
    from .. import claim_final as _CF
    if refusal.reason != "too_narrow" and refusal.reason not in _CF.SHAPE_EQUIVALENT_REASONS:
        return None
    own = ev.rows(Q.GLYPH_BOX)
    if not own:
        return None
    d = own[-1].detail or {}
    bb, xc = d.get("bbox_page_px"), d.get("x_center_page")
    if not bb or xc is None:
        return None
    tol = 0.5 * max(bb[2] - bb[0], bb[3] - bb[1])
    system = ev.subject.at(Kind.SYSTEM)
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=system):
        sub = r.subject
        if sub.staff == ev.subject.staff or not isinstance(
                r.value, (list, tuple)) or not str(r.value[0]).startswith(
                    "timeSig"):
            continue
        sx = (r.detail or {}).get("x_center_page")
        if sx is not None and abs(float(sx) - float(xc)) < tol:
            return "meter_sign_column"
    return None


def _refused_as_a_notehead(ev: Evidence, subject) -> bool:
    v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=subject)
    return (v is not None and v.outcome is Outcome.DECIDED
            and v.value is True)


def _dot_page_context(ev: Evidence, cell, dot_box_row, dot_box, space, boxes):
    """ROADMAP 2.59 round 2 (`OMR_DOT_FOLLOWS_NOTE`): the dot against the PAGE.

    -> None where the dot has no page box (DECLINED, not defaulted), else
    `{"on_a_barline", "stacked", "neighbour_heads"}`. `stacked` is
    `ownership.dot_stacked_under_a_note` over every NON-REFUSED notehead of
    this cell and of the cells of the staves just above and below it in the
    same bar -- the padded cell reaches into them, and a staccato's note is
    often the neighbour's. `neighbour_heads` are those neighbours' heads in
    THIS dot's canonical frame, for the foreign augmentation window.
    """
    pb = (dot_box_row.detail or {}).get("bbox_page_px")
    if not pb or len(pb) != 4 or not dot_box[2]:
        return None
    k = (pb[2] - pb[0]) / float(dot_box[2])        # page px per canonical px
    if k <= 0:
        return None
    sp_page = space * k
    cell_rows = ev.rows(Q.CELL_BOX, scope=Scope.SELF_AND_ANCESTORS,
                        subject=cell)
    cell_page = (list(cell_rows[-1].value)
                 if cell_rows and len(cell_rows[-1].value) == 4 else None)
    notes_page, neighbour = [], []
    cells = [(cell, boxes, False)]
    for ds in (-1, 1):
        if cell.staff + ds < 0:
            continue
        nc = Subject(Kind.CELL, page=cell.page, system=cell.system,
                     staff=cell.staff + ds, cell=cell.cell)
        cells.append((nc, _cell_boxes(ev, nc), True))
    for c, cb, is_nb in cells:
        for r in ev.rows(Q.NOTEHEAD_CLASS, scope=Scope.SELF_AND_DESCENDANTS,
                         subject=c):
            if _refused_as_a_notehead(ev, r.subject):
                continue
            row_ = cb.get(r.subject.to_key())
            hp = (row_.detail or {}).get("bbox_page_px") if row_ else None
            if not hp or len(hp) != 4:
                continue
            notes_page.append(tuple(hp))
            if is_nb:
                neighbour.append((r.subject.to_key(), (
                    dot_box[0] + (hp[0] - pb[0]) / k,
                    dot_box[1] + (hp[1] - pb[1]) / k,
                    (hp[2] - hp[0]) / k, (hp[3] - hp[1]) / k)))
    return {"on_a_barline": _own.mark_on_a_barline(pb, cell_page, sp_page),
            "stacked": _own.dot_stacked_under_a_note(pb, notes_page, sp_page),
            "neighbour_heads": neighbour}


def _speck_head_height(ev: Evidence, box_row) -> Tuple[Optional[float], str]:
    """2.663 rule C: the page's own black notehead height (`Q.PAGE_SIZE`: the page's, then the document's), else the note's own trimmed head height
    (`Q.HEAD_INK` extent, one head), in staff spaces -- the size a speck is measured against. (None, "cannot_tell") where neither is read."""
    from .. import record as _rec
    for sub, src in ((_rec.page(int(box_row.subject.page)), "page"), (DOCUMENT, "document")):
        for row in ev.rows(Q.PAGE_SIZE, subject=sub):
            d = row.detail or {}
            if row.value == "black" and d.get("kind") == "black" and (d.get("height_sp") or {}).get("median"):
                return float(d["height_sp"]["median"]), src
    hi = ev.rows(Q.HEAD_INK)
    if hi and hi[-1].value in ("filled", "hollow"):
        d = hi[-1].detail or {}
        ext = d.get("extent_sp")
        if ext and len(ext) > 1 and ext[1] and not d.get("not_one_head"):
            return float(ext[1]), "own_head"
    return None, "cannot_tell"


def _attached_dots(ev: Evidence, cell, head_box, space, raw=False, refused=None, note=False):
    """The augmentation dots belonging to THIS notehead.

    ⚠️ `Q.AUG_DOT` had the same fault as `Q.FLAG` -- 157 rows on a three-page
    record, ZERO durations carrying a dot -- and the two constants written for
    exactly this decision, `DOT_ABOVE_NOTE_MAX_SPACES` and
    `DOT_BELOW_NOTE_MAX_SPACES`, sat here with a paragraph of measured
    justification and were **used by nothing in this module**.

    ⚠️ THE GEOMETRY IS THE PAID-FOR ONE, in its own units. A dot is printed to
    the RIGHT of its note, and NOT at its note's height: a note in a space
    takes its dot in the same space, a note ON A LINE takes it in the space
    ABOVE. Over 116 dots the signed offsets are bimodal -- 52 at 0.00 spaces,
    52 at +0.50, nothing between +0.57 and +3.75 -- so the window is
    asymmetric, and the asymmetry is what decides a double stop, where the
    lower dot is equidistant from both noteheads and a symmetric window ties.

    ⚠️ AND THE CLAIM IS RECIPROCAL, WHICH IS WHAT MAKES A PER-GLYPH DECISION
    SAFE. The legacy rule assigns each dot to its own nearest target, globally;
    this decision sees one notehead. So a dot is claimed only where THIS head
    is the best target the dot has in the cell -- the same assignment, asked
    from the other end, so two heads can never both take one dot.

    ⚠️⚠️ THE POOL IS EVENTS, NOT NOTEHEADS -- `Q.NOTEHEAD_CLASS` *AND*
    `Q.REST` -- AND IT HAS TO BE, TWICE OVER. `_pair_dots_to_targets` builds
    exactly this pool (`dot_targets = noteheads + rests`, "dots after rests
    are rarer but real") under the same two constants, so a rest reading no
    dot here was a divergence from the paid-for rule and not a narrower
    reading of it. And the reciprocity above is only sound over the WHOLE
    pool: scored against noteheads alone, a dot printed after a rest is
    awarded to some notehead further off, because the rule asks which target
    is best among those it can see. Widening the pool can therefore TAKE a
    dot from a notehead, which is the rule working, not a regression.

    ⚠️ ROADMAP 2.12c. `Q.AUG_DOT` now also holds every `articStaccato*` box
    (tagged `detail.detector_role`), because the class only guesses the role
    and this decision must not. Each row is admitted here ONLY where
    `adjudicate_dot_role` DECIDED it augmentation -- a staccato-positioned
    row is excluded whatever class the detector gave it, and a dot-classed
    row that `adjudicate_dot_role` could not place (or placed as a
    staccato) is excluded the same way. That decision runs the identical
    `_in_augmentation_window` test this function always ran, so no
    previously-dotted note stops being dotted; it only adds the reciprocal
    of the 2.12c gate -- a staccato-classed box sitting where a dot sits now
    reaches this pool too.
    """
    if head_box is None or not space:
        return []
    boxes = _cell_boxes(ev, cell)
    # ⚠️ ROADMAP 2.27c, the SAME shape 2.27 fixed for articulation/fermata/
    # ornament owners: `cell`'s own `Q.NOTEHEAD_CLASS`/`Q.REST` rows can hold
    # a head that is really the NEIGHBOUR staff's, filed here only because
    # the padded cell's crop reached into its ink. A candidate `glyph_owner`
    # has already DECIDED belongs elsewhere is dropped before it can win the
    # dot -- except `mine`'s OWN row, which is never dropped for THIS test:
    # `mine` may itself be such a ghost (duration is read for every note
    # regardless of ownership, per the 2.27 map's own note that EXPORT, not
    # this decision, is where a ghost is finally held out), and dropping it
    # here would silently take away its ability to claim its own dot.
    mine_key = ev.subject.to_key()
    home = cell.at(Kind.STAFF).to_key()
    heads = []
    # ⚠️ OMR_DOT_FOLLOWS_NOTE (lane-dot-not-a-note, Sean 2026-10-07): a dot
    # belongs to the note immediately to its LEFT, whichever staff owns that
    # note. A head owned by another staff is therefore kept in the pool, but
    # flagged: it may take a dot ONLY when `adjudicate_dot_role` named it as
    # that dot's note (checked per dot below), so a ghost can still never
    # steal a dot from a home head (the 2.27c fault) and a distant ghost can
    # never turn a staccato into an augmentation.
    keep_foreign = _own.dot_follows_note_enabled()
    foreign_keys = set()
    cell_heads = _cell_head_boxes(ev, cell, boxes)      # lane-dot-by-ink
    # ⚠️ ROADMAP 2.151 (`OMR_DOT_BOXED_AS_A_HEAD`, default ON since 2026-10-16): a box the
    # notehead gate REFUSED is not a head -- it never owns a dot (a refused
    # `head_cut_piece` twin took Brahms p0 `0/0/4/3/0` from the real half) --
    # and one it refused as dot-shaped ink may BE a dot (`marks`, below).
    as_head = _aug_join.dot_boxed_as_a_head_enabled()
    marks = []                      # (key, box, GLYPH_BOX row): dot-shaped refused boxes
    for q in (Q.NOTEHEAD_CLASS, Q.REST):
        for r in ev.rows(q, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
            foreign = (r.subject.to_key() != mine_key
                       and _own._owned_by_a_different_staff(ev, r, home))
            if foreign and not keep_foreign:
                continue
            box_row = boxes.get(r.subject.to_key())
            b = _xywh_head(box_row.value) if box_row else None
            if as_head and q == Q.NOTEHEAD_CLASS \
                    and r.subject.to_key() != mine_key \
                    and _refused_as_a_notehead(ev, r.subject):
                if b is not None and not foreign and _aug_join.head_box_is_dot_shaped(
                        ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject),
                        b[2], b[3], space):
                    marks.append((r.subject.to_key(), b, box_row))
                continue
            if q == Q.NOTEHEAD_CLASS:       # lane-dot-by-ink: the head's own oval
                b = _head_oval(ev, r.subject, box_row, b, space, cell_heads)
            if b is not None:
                heads.append((r.subject.to_key(), b))
                if foreign:
                    foreign_keys.add(r.subject.to_key())
    mine = None
    for key, b in heads:
        if b == head_box and key == ev.subject.to_key():
            mine = key
    if mine is None:
        mine = ev.subject.to_key()
    # ROADMAP 2.437 (`OMR_DOT_JOINS_BY_INK`, default ON): the boxes standing on THIS head's own ink (a second head box, a rest box
    # drawn over the head) are this note to a dot -- whichever of them wins the contest below, the dot is this head's too. Never a
    # box of another staff, never when this head is itself refused (it is then not a note to dot).
    twins_of_mine = set()
    if _aug_join.dot_joins_by_ink_enabled() and mine not in foreign_keys \
            and not _refused_as_a_notehead(ev, ev.subject):
        own = next((b for k, b in heads if k == mine), head_box)
        twins_of_mine = {k for k, b in heads
                         if k != mine and k not in foreign_keys and _aug_join.stands_on_the_head(own, b)}

    max_above = max(1.0, space * DOT_ABOVE_NOTE_MAX_SPACES)
    max_below = max(1.0, space * DOT_BELOW_NOTE_MAX_SPACES)
    out = []
    # ROADMAP 2.128 (`OMR_DOT_POSITION_JOIN`): the heads' staff positions, once
    # per call, fetched only when the flag is on.
    pos_join = _aug_join.dot_position_join_enabled()
    head_pos = {r.subject.to_key(): r for r in ev.rows(
        Q.NOTEHEAD_STAFF_POSITION, scope=Scope.SELF_AND_DESCENDANTS,
        subject=cell)} if pos_join else {}
    for d in ev.rows(Q.AUG_DOT, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell):
        role = ev.verdict(Q.DOT_ROLE, subject=d.subject)
        if (role is None or role.outcome is not Outcome.DECIDED
                or role.value != "augmentation"):
            continue
        box_row = boxes.get(d.subject.to_key())
        db = _xywh_head(box_row.value) if box_row else None
        if db is None:
            continue
        dot_x_left = db[0]
        dot_y = db[1] + db[3] / 2.0
        best, best_score = None, float("inf")
        named = ((role.detail or {}).get("head")
                 if foreign_keys else None)
        # ROADMAP 2.128: a dot the role decision placed BY ITS STAFF POSITION
        # belongs to the head it named, whatever the box window says; and
        # (flag on) a dot on the wrong step is not any head's.
        pos_named = ((role.detail or {}).get("head")
                     if pos_join and (role.detail or {}).get(
                         "position_admitted") else None)
        dot_pos = (ev.rows(Q.DOT_STAFF_POSITION, subject=d.subject)
                   if pos_join else ())
        for key, hb in heads:
            if key in foreign_keys and key != named:
                continue
            if pos_join and dot_pos and key not in foreign_keys \
                    and _aug_join.dot_head_compatible(
                        dot_pos[-1], head_pos.get(key), home) is False:
                continue
            if key == pos_named and _right_of_within_reach(db, hb):
                pass
            elif not _in_augmentation_window(db, hb, max_above, max_below):
                continue
            hx_right = hb[0] + hb[2]
            hy = hb[1] + hb[3] / 2.0
            dx = dot_x_left - hx_right
            score = dx + abs(hy - dot_y) * 2
            if score < best_score:
                best_score, best = score, key
        if best == mine or (best is not None and best in twins_of_mine):
            # ROADMAP 2.598 r2 (`OMR_DOT_NEVER_ANOTHER_MARKS_INK`, ON since 2026-12-18): ink already read as another mark -- a rest, a tie or slur, a word or
            # letter, a notehead -- is never also a note's dot. Never refuse a dot because a box lies over it: the ink itself must be the other mark's.
            # ROADMAP 2.663 rule C (`OMR_SPECK_IS_NOT_A_DOT`): a speck a fifth of a notehead across or less, by both readings of its own ink, is
            # not a dot -- for a note and for a rest alike
            speck = _aug_join.dot_is_a_speck(ev, box_row, ev.subject, head_height=_speck_head_height(ev, box_row)) \
                if _aug_join.speck_is_not_a_dot_enabled() else None
            if speck is not None:
                if refused is not None:
                    refused.append(speck)
                continue
            other = _aug_join.dot_is_another_marks_ink(ev, box_row, ev.subject) if (note or refused is not None) else None     # a NOTE's dots only
            if other is not None:
                if refused is not None:
                    refused.append({**other, "reason_word": _aug_join.DOT_OTHER_MARKS_INK_REASON})
                continue
            out.append(d)
    if marks:
        out.extend(_dots_boxed_as_heads(ev, cell, mine, head_box, heads, space,
                                        foreign_keys, marks, max_above,
                                        max_below, refused, note or refused is not None))
    # ⚠️ ROADMAP 2.127 (`OMR_AUG_DOT_JOIN`): ONE PHYSICAL DOT BOXED TWICE IS
    # ONE DOT. Brahms 317803 `0/0/11/0/15` and `0/0/11/0/24` are two detector
    # boxes on the same upper dot of a chord of seconds (page boxes 2 px
    # apart); both joined `0/0/11/0/10`, which went out double-dotted (1.75)
    # where Sean reads a single dot. Two attached boxes whose centres lie
    # within `DOT_TWIN_MAX_SPACES` of each other are one mark; the more
    # confident box stands for it.
    if len(out) > 1 and _aug_join.aug_dot_join_enabled():
        kept = []
        for d in sorted(out, key=lambda r: -(r.score or 0.0)):
            db = _xywh_head(boxes[d.subject.to_key()].value)
            cx, cy = db[0] + db[2] / 2.0, db[1] + db[3] / 2.0
            if any(abs(cx - kx) <= DOT_TWIN_MAX_SPACES * space
                   and abs(cy - ky) <= DOT_TWIN_MAX_SPACES * space
                   for _k, kx, ky in kept):
                continue
            kept.append((d, cx, cy))
        keep_ids = {k.id for k, _x, _y in kept}
        out = [d for d in out if d.id in keep_ids]
    # ⚠️ ROADMAP 2.180: a mark admitted only by its POSITION over a wedge
    # shape (`beside_a_head_in_its_dot_space`) may give a note its dot; it
    # never makes a second one -- beside a note already dotted it is that
    # dot's twin or a neighbour's mark (measured: 5 Brahms notes went out
    # double-dotted before this guard).
    if len(out) > 1:
        def _pos_only(d):
            role = ev.verdict(Q.DOT_ROLE, subject=d.subject)
            return role is not None and role.reason == "beside_a_head_in_its_dot_space"
        others = [d for d in out if not _pos_only(d)]
        if others:
            out = others
        else:
            out = out[:1]
    if len(out) > 1 and dot_tail_is_not_a_dot_enabled():
        out = _dot_tails_set_aside(ev, cell, boxes, out, refused)
    if len(out) > 1 and dot_side_by_side_enabled() and not raw:
        out = _dots_side_by_side(ev, boxes, out, head_box, space)
    return out


#: ROADMAP 2.686 (b) (`OMR_ONE_FLAG_ONE_STROKE`, ON since landing run 11, 2026-12-27). STAGED ADJUDICATE, `adjudicate_duration`'s `flags_disagree` branch, after the
#: stem-tip count (2.74 / 2.69) could not count. THE RULE, as a musician says it: two flag boxes whose ink is one stroke are one flag; its hooks are
#: counted at the stem's own tip; where the tip cannot be counted, a flag no longer along its stem than the page's own one-hook flags is one hook,
#: written BLUE with the sixteenth kept beside it. NEVER a level from a box's class name; never a sixteenth from length alone; never where the two
#: boxes hold two strokes; never plain (READ): no two-hook flag was found on the saved pages to measure the other side (every flag16th-class box the
#: tip reader counted held one hook). Values, all ink: which cell strokes each box claims (`Q.GLYPH_STROKES`), each stroke's own ink (`Q.STROKE`
#: stroke box w*h*fill), the flag's length along its stem (the vertical extent of its claimed strokes, the stem itself -- a vertical stroke over
#: `EITHER_STEM_MIN_SPACES` -- left out), and the page's own one-hook flags (`Q.STEM_TIP_INK` counted ONE hook at a tip window holding the box).
#: Measured (2.686, saved gathers): one-flag pairs share 0.88-1.0 of the smaller box's stroke ink, two-flag pairs 0.0-0.22; one-hook flags run
#: 2.6-2.9 spaces (median), tenth-from-top 3.44-3.49 on Brahms pages 0/1/4. Brahms p1 Oboe 9 G5 (3.06/3.19, the f below fills its tip) and
#: Violin II 12 F4 (2.68, no stem joined) are one hook.
#: OWNER: Sean 2026-10-09, "Count the hooks and if you can't count use the fact that there is a hook to help later deduction" -- the tip count
#: comes first (the branch above); where it cannot count, the hook seen is used, and the length so deduced is written GUESSED (blue), never READ.
#: CONVENTION ASSUMED: a sixteenth's flag carries a second hook below the first and runs about a space further down the stem than the page's
#: eighth flags. WHAT WOULD FALSIFY IT: a printed sixteenth flag on our plates no longer than the page's eighth flags. NOT CONFIRMED (no two-hook
#: flag measured).
ONE_FLAG_ONE_STROKE_ENV = "OMR_ONE_FLAG_ONE_STROKE"
ONE_FLAG_ONE_STROKE_RULE = "one_flag_one_stroke"
ONE_FLAG_SHARE_MIN = 0.8            # one stroke: at least this share of the smaller box's stroke ink is claimed by both (measured 0.88-1.0 vs 0.0-0.22)
ONE_HOOK_PAGE_FLAGS_MIN = 8         # the page's one-hook flags must be at least this many, else no length test (silent)
ONE_HOOK_PAGE_QUANTILE = 0.90       # "no longer than the page's own one-hook flags": within their tenth-from-top
FLAG_STEM_MIN_SPACES = 2.5          # a vertical stroke this long in a flag box is the stem, not the flag


def one_flag_one_stroke_enabled() -> bool:
    """ROADMAP 2.686 (b), `OMR_ONE_FLAG_ONE_STROKE`, default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off. Owner: Sean 2026-10-09 ("Count the hooks and if
    you can't count use the fact that there is a hook to help later deduction")."""
    return os.environ.get(ONE_FLAG_ONE_STROKE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _cell_stroke_rows(ev: Evidence, cell) -> Dict[int, Any]:
    from ..record import STROKE_GLYPH_BASE
    out: Dict[int, Any] = {}
    for r in ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell.at(Kind.CELL)):
        g = r.subject.glyph
        if g is not None and g >= STROKE_GLYPH_BASE:
            out[int(g) - STROKE_GLYPH_BASE] = r
    return out


def _flag_length_along_stem(strokes: Dict[int, Any], own: Sequence[int], space: float) -> Optional[float]:
    """The vertical extent (spaces) of a flag box's claimed strokes, the stem left out. Ink (the strokes' own boxes)."""
    rows = [strokes[k] for k in own if k in strokes]
    rows = [r for r in rows if not (r.value == "vertical" and float((r.detail or {}).get("length_spaces") or 0.0) > FLAG_STEM_MIN_SPACES)]
    boxes = [(r.detail or {}).get("stroke_box") for r in rows]
    boxes = [b for b in boxes if b and len(b) == 4]
    if not boxes or not space:
        return None
    return (max(b[1] + b[3] for b in boxes) - min(b[1] for b in boxes)) / space


def _page_one_hook_flag_length(ev: Evidence, cell) -> Optional[float]:
    """The page's own one-hook flags' length along the stem (spaces): the `ONE_HOOK_PAGE_QUANTILE` of every flag box whose centre lies in a
    stem-tip window where the tip reader counted exactly ONE hook. None under `ONE_HOOK_PAGE_FLAGS_MIN` of them."""
    page = cell.at(Kind.PAGE)
    tips: Dict[str, List[Any]] = {}
    for t in ev.rows(Q.STEM_TIP_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        d = t.detail or {}
        if t.value and d.get("hooks") == 1 and d.get("window_canonical"):
            tips.setdefault(t.subject.at(Kind.CELL).to_key(), []).append(d["window_canonical"])
    if not tips:
        return None
    lengths = []
    per_cell: Dict[str, Tuple[Dict[int, Any], Optional[float]]] = {}
    for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        v = b.value
        if not (isinstance(v, (list, tuple)) and len(v) == 5 and str(v[0]).startswith("flag")):
            continue
        ck = b.subject.at(Kind.CELL).to_key()
        wins = tips.get(ck)
        if not wins:
            continue
        cx, cy = v[1] + v[3] / 2.0, v[2] + v[4] / 2.0
        if not any(w[0] <= cx <= w[2] and w[1] <= cy <= w[3] for w in wins):
            continue
        if ck not in per_cell:
            c = b.subject.at(Kind.CELL)
            sp = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS, subject=c)
            per_cell[ck] = (_cell_stroke_rows(ev, c), float(sp[-1].value) if sp else None)
        strokes, space = per_cell[ck]
        g = ev.rows(Q.GLYPH_STROKES, subject=b.subject)
        L = _flag_length_along_stem(strokes, [int(k) for k in (g[-1].value or ())], space) if (g and space) else None
        if L is not None:
            lengths.append(L)
    if len(lengths) < ONE_HOOK_PAGE_FLAGS_MIN:
        return None
    lengths.sort()
    return lengths[min(len(lengths) - 1, int(len(lengths) * ONE_HOOK_PAGE_QUANTILE))]


def _one_flag_one_stroke(ev: Evidence, cell, flags) -> Optional[Dict[str, Any]]:
    """2.686 (b): None unless every two attached flag boxes of different levels lie on ONE stroke of ink (`ONE_FLAG_SHARE_MIN`); else the facts,
    with `one_hook` True where the flag is no longer along its stem than the page's own one-hook flags."""
    strokes = _cell_stroke_rows(ev, cell)
    own: Dict[str, Set[int]] = {}
    rows_used: List[str] = []
    for f in flags:
        g = ev.rows(Q.GLYPH_STROKES, subject=f.subject)
        if not g or not g[-1].value:
            return None
        own[f.subject.to_key()] = {int(k) for k in g[-1].value}
        rows_used.append(g[-1].id)

    def ink(S):
        tot = 0.0
        for k in S:
            r = strokes.get(k)
            sb = (r.detail or {}).get("stroke_box") if r is not None else None
            if sb and len(sb) == 4:
                tot += float(sb[2]) * float(sb[3]) * float((r.detail or {}).get("fill") or 1.0)
        return tot
    shares = []
    fl = list(flags)
    for i in range(len(fl)):
        for j in range(i + 1, len(fl)):
            if _flag_levels_for(fl[i].value) == _flag_levels_for(fl[j].value):
                continue
            a, b = own[fl[i].subject.to_key()], own[fl[j].subject.to_key()]
            small = min(ink(a), ink(b))
            sh = ink(a & b) / small if small else 0.0
            shares.append(round(sh, 3))
            if sh < ONE_FLAG_SHARE_MIN:
                return None
    if not shares:
        return None
    sp = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    space = float(sp[-1].value) if sp else None
    union: Set[int] = set().union(*own.values())
    length = _flag_length_along_stem(strokes, sorted(union), space) if space else None
    page_len = _page_one_hook_flag_length(ev, cell) if length is not None else None
    one_hook = length is not None and page_len is not None and length <= page_len
    return {"shares": shares, "length_spaces": round(length, 3) if length is not None else None,
            "page_one_hook_spaces": round(page_len, 3) if page_len is not None else None, "one_hook": bool(one_hook), "rows": rows_used}


#: ROADMAP 2.686 (c) (`OMR_DOT_TAIL_IS_NOT_A_DOT`, ON since landing run 11, 2026-12-27). STAGED ADJUDICATE, `_attached_dots`. THE RULE, as a musician says it: one
#: round of dot ink is one dot, however many boxes the detector drew on it; a second dot is a second round, as tall as the page's own dots, with white
#: (or a pinch) between. NEVER count a tail joined to a dot as a dot; NEVER merge two rounds each as tall as the page's dot (Sean 2026-12-08: a double
#: dot is two dots side by side). Brahms p4 Viola 63: two boxes on one ink component, the second claiming no stroke of its own (a third of the
#: first's one stroke) and 0.33 spaces tall where the page's own dots stand 0.40 and taller -- written double-dotted, his dotted quarter.
#: Every value is ink: the strokes each box claims (`Q.GLYPH_STROKES`, the box's own ink shares), the one ink component they lie on (its
#: `page_ink` labels), and each box's own ink height (`Q.MARK_SHAPE` `h_spaces`); the box only says where to look.
#: CONVENTION ASSUMED: a printed dot is a round at least as tall as the page's own dots' shortest tenth; a shorter piece of ink joined to a dot's own
#: stroke is the dot's tail or a smudge. WHAT WOULD FALSIFY IT: a real second dot, printed small and touching the first (a worn plate), read on our
#: plates. NOT CONFIRMED beyond the one bar.
DOT_TAIL_ENV = "OMR_DOT_TAIL_IS_NOT_A_DOT"
DOT_TAIL_REASON = "dot_tail_not_a_dot"
DOT_TAIL_PAGE_DOTS_MIN = 8          # the page's own dots must be at least this many, else the rule is silent (no measure of the page's dot)
DOT_TAIL_PAGE_QUANTILE = 0.10       # "as tall as the page's own dot": at least the shortest tenth of them


def dot_tail_is_not_a_dot_enabled() -> bool:
    """ROADMAP 2.686 (c), `OMR_DOT_TAIL_IS_NOT_A_DOT`, default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off."""
    return os.environ.get(DOT_TAIL_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _box_ink(ev: Evidence, sub) -> Tuple[Set[int], Set[int], Set[Any]]:
    """(strokes the box claims, strokes it holds a part of, page-ink labels) -- `Q.GLYPH_STROKES`, the box's own ink."""
    rows = ev.rows(Q.GLYPH_STROKES, subject=sub)
    if not rows:
        return set(), set(), set()
    r = rows[-1]
    d = r.detail or {}
    own = {int(k) for k in (r.value or ())}
    part = {int(p[0]) for p in (d.get("partial") or ()) if isinstance(p, (list, tuple)) and p}
    labs = {c[0] for c in (d.get("page_ink") or ()) if isinstance(c, (list, tuple)) and c}
    return own, part, labs


def _ink_height(ev: Evidence, sub) -> Optional[float]:
    rows = ev.rows(Q.MARK_SHAPE, subject=sub)
    h = (rows[-1].detail or {}).get("h_spaces") if rows else None
    return float(h) if h is not None else None


def _page_dot_height(ev: Evidence, cell) -> Optional[float]:
    """The page's own dot height (spaces): the `DOT_TAIL_PAGE_QUANTILE` of the ink heights of the page's augmentation-dot boxes that claim a stroke
    of their own. None under `DOT_TAIL_PAGE_DOTS_MIN` of them. Measured (2.686, saved gathers): Brahms p4 300 dots, median 0.46, tenth 0.40; p1 43,
    0.48 / 0.37; Litolff pages 2-13 dots (silent on most)."""
    page = cell.at(Kind.PAGE)
    hs = []
    for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        v = b.value
        if not (isinstance(v, (list, tuple)) and v and v[0] == "augmentationDot"):
            continue
        g = ev.rows(Q.GLYPH_STROKES, subject=b.subject)
        if not g or not g[-1].value:
            continue
        h = _ink_height(ev, b.subject)
        if h:
            hs.append(h)
    if len(hs) < DOT_TAIL_PAGE_DOTS_MIN:
        return None
    hs.sort()
    return hs[int(len(hs) * DOT_TAIL_PAGE_QUANTILE)]


def _dot_tails_set_aside(ev: Evidence, cell, boxes, out, refused=None):
    """2.686 (c): of the dots joined to this head, drop each that is another dot's TAIL -- on the same ink component as a kept dot, claiming no
    stroke the kept dot does not claim (every stroke it holds any of is the kept dot's), its own ink shorter than the page's dot, the kept dot's
    as tall. A dropped tail is filed in `refused` (reason `dot_tail_not_a_dot`). Silent where the page's dot cannot be measured."""
    def height(sub):            # each box's own ink height (`Q.MARK_SHAPE` `h_spaces`), read here so the read sits in this rule's own body
        rows = ev.rows(Q.MARK_SHAPE, subject=sub)
        h = (rows[-1].detail or {}).get("h_spaces") if rows else None
        return float(h) if h is not None else None

    ink = {d.id: _box_ink(ev, d.subject) for d in out}
    if not any(own or part for own, part, _l in ink.values()):
        return out
    page_h = None
    kept = list(out)
    for d in sorted(out, key=lambda r: (height(r.subject) or 0.0)):
        own, part, labs = ink[d.id]
        if not (own or part) or not labs:
            continue
        h = height(d.subject)
        if h is None:
            continue
        for k in kept:
            if k.id == d.id:
                continue
            kown, _kp, klabs = ink[k.id]
            if not kown or not (labs & klabs) or not (own | part) <= kown:
                continue
            kh = height(k.subject)
            if page_h is None:
                page_h = _page_dot_height(ev, cell)
                if page_h is None:
                    return out
            if kh is None or kh < page_h or h >= page_h:
                continue
            kept = [x for x in kept if x.id != d.id]
            if refused is not None:
                refused.append({"dot": d.subject.to_key(), "tail_of": k.subject.to_key(), "h_spaces": round(h, 3),
                                "kept_h_spaces": round(kh, 3), "page_dot_h_spaces": round(page_h, 3), "reason_word": DOT_TAIL_REASON})
            break
    return kept


#: ROADMAP 2.406 (`OMR_DOT_SIDE_BY_SIDE`, default ON, Sean 2026-12-08). STAGED ADJUDICATE. THE RULE, as a musician says it: a double dot is two dots side by side on one
#: line, the second just after the first; dots one above the other are two notes' dots (a chord's), and a note takes the one at its own place.
#: NEVER: a second dot that stands above or below the first, or far to its right, lengthens the same note; a lone dot is never dropped. CAUSE (lane
#: 2.406, Brahms 20261208-night, crop of every double-dotted note: 17 in the movement, 14 or more with ONE dot printed or two stacked on a chord):
#: `_attached_dots` joins every dot that names this head as its best head and counts them; each stacked dot of a chord of seconds names the same
#: head (the score is nearer-in-x first), so the chord went out double-dotted, and the stem shared the double dot to its other members.
DOT_SIDE_BY_SIDE_ENV = "OMR_DOT_SIDE_BY_SIDE"
DOT_NEXT_MAX_GAP_SPACES = 1.5       # the second dot's left edge is within this of the first dot's right edge
DOT_SAME_LINE_MAX_SPACES = 0.35     # and level with it: centres within this vertically


def dot_side_by_side_enabled() -> bool:
    """ROADMAP 2.406, `OMR_DOT_SIDE_BY_SIDE`, default ON (Sean 2026-12-08; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(DOT_SIDE_BY_SIDE_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def dots_side_by_side(boxes, head_box, space) -> list:
    """Pure rule. `boxes` = [(key, (x, y, w, h))] dots that named one head. The dots that make up THIS head's run: the one nearest its place, then
    each next dot level with the last and just after it. Returns the kept keys, in order."""
    if len(boxes) < 2:
        return [k for k, _b in boxes]
    hx = (head_box[0] + head_box[2]) if head_box is not None else min(b[0] for _k, b in boxes)
    hy = (head_box[1] + head_box[3] / 2.0) if head_box is not None else None

    def score(item):
        b = item[1]
        dy = abs((b[1] + b[3] / 2.0) - hy) if hy is not None else 0.0
        return (b[0] - hx) + dy * 2
    first = min(boxes, key=score)
    kept = [first]
    rest = [i for i in boxes if i is not first]
    while rest:
        last = kept[-1][1]
        lcy = last[1] + last[3] / 2.0
        nxt = [i for i in rest
               if 0 <= i[1][0] - (last[0] + last[2]) <= DOT_NEXT_MAX_GAP_SPACES * space
               and abs((i[1][1] + i[1][3] / 2.0) - lcy) <= DOT_SAME_LINE_MAX_SPACES * space]
        if not nxt:
            break
        step = min(nxt, key=lambda i: i[1][0])
        kept.append(step)
        rest.remove(step)
    return [k for k, _b in kept]


def _dots_side_by_side(ev: Evidence, boxes, out, head_box, space):
    """The attached dots `out` (rows) cut to the run `dots_side_by_side` keeps; a dot with no box of its own is never dropped."""
    items, boxed = [], set()
    for d in out:
        br = boxes.get(d.subject.to_key())
        b = _xywh_head(br.value) if br else None
        if b is not None:
            items.append((d.id, b))
            boxed.add(d.id)
    if len(items) < 2 or not space:
        return out
    keep = set(dots_side_by_side(items, head_box, space))
    return [d for d in out if d.id in keep or d.id not in boxed]


#: Two dot boxes this close (cell frame, in staff spaces) are one dot.
DOT_TWIN_MAX_SPACES = 0.3


#: A dot box whose ink is at least this share elongated stroke is not a dot
#: (Sean 2026-10-09: "mostly overlap"). Real dots read 0.0 on Brahms p1.
DOT_ON_STROKE_MIN = 0.5

# ROADMAP 2.131 (`OMR_STACCATISSIMO_SHAPE`, default ON, landed 2026-10-14).
# A wedge is the staccatissimo and is never an augmentation dot. MEASURED on
# Brahms 317803 (`benchmarks/omr-staccatissimo-2026-10/FINDINGS.md`): the
# detector's own staccatissimo boxes read h/w 1.45 (5th pct 1.2), taper
# (point end / base end) 0.58 (95th pct 0.9); its staccato boxes 1.0 and 0.91.
# A cut on one score: it NARROWS to "wedge" (staccatissimo, with the staccato
# as the named alternative) and never decides past what the ink says.
WEDGE_MIN_HW = 1.3
WEDGE_MAX_TAPER = 0.8
WEDGE_MIN_HEIGHT_SPACES = 0.40
WEDGE_MAX_HEIGHT_SPACES = 0.85


def _wedge_beside_a_head(ev: Evidence, cell, home, dot_box, space, all_keys,
                         all_targets, ctx, keep_foreign) -> Optional[str]:
    """ROADMAP 2.180: the ONE head of this staff a wedge-shaped mark with no
    head above/below is the augmentation dot of -- the head wholly to its left,
    in the augmentation box window (or within reach, the 2.128 near-miss), and
    the mark at THAT head's dot step by the 2.128 staff positions (`True`,
    never merely "cannot tell"). Two heads placed alike (a second's shared
    space) or none -> `None`: the wedge abstains as before (rule 8)."""
    if keep_foreign and ctx is not None and ctx.get("stacked"):
        return None
    if not _aug_join.dot_position_join_enabled():
        return None
    pos_of = _pos_verdicts(ev, cell, home, all_keys)
    max_above = max(1.0, space * DOT_ABOVE_NOTE_MAX_SPACES)
    max_below = max(1.0, space * DOT_BELOW_NOTE_MAX_SPACES)
    fits = []
    for key, hb in zip(all_keys, all_targets):
        if pos_of(key) is not True:
            continue
        if _in_augmentation_window(dot_box, hb, max_above, max_below) \
                or _right_of_within_reach(dot_box, hb):
            sc = (dot_box[0] - (hb[0] + hb[2])
                  + abs(hb[1] + hb[3] / 2.0
                        - (dot_box[1] + dot_box[3] / 2.0)) * 2)
            fits.append((sc, key))
    if not fits:
        return None
    fits.sort()
    if len(fits) > 1 and fits[1][0] - fits[0][0] < 0.25 * space:
        return None
    return fits[0][1]


def staccatissimo_shape_enabled() -> bool:
    """Default ON (landed 2026-10-14, Sean: "1"); `0/false/no/off` disables."""
    return os.environ.get("OMR_STACCATISSIMO_SHAPE", "1").strip().lower() \
        not in ("0", "false", "no", "off")


def _wedge_reading(shape_row):
    """-> (is_wedge, detail). A wedge: taller than wide, one end clearly
    narrower than the other, and tall enough to be more than a speck.
    `tip` is the narrow end (`"top"` / `"bottom"`)."""
    if shape_row is None:
        return False, {}
    v = shape_row.value
    d = shape_row.detail or {}
    try:
        hw, top, bot = float(v), float(d["top"]), float(d["bot"])
        hs = float(d.get("h_spaces", 0.0))
    except (TypeError, ValueError, KeyError):
        return False, {}
    base = max(top, bot)
    taper = (min(top, bot) / base) if base else 1.0
    tip = "bottom" if bot < top else "top"
    det = {"mark_hw": round(hw, 3), "mark_taper": round(taper, 3),
           "mark_tip": tip, "mark_h_spaces": round(hs, 3)}
    return (hw >= WEDGE_MIN_HW and taper <= WEDGE_MAX_TAPER
            and WEDGE_MIN_HEIGHT_SPACES <= hs <= WEDGE_MAX_HEIGHT_SPACES), det


@decision(
    quantity=Q.DOT_ROLE,
    checkable=Checkable.UNCHECKABLE,
    # ⚠️ ROADMAP 2.27c ADDS `Q.GLYPH_OWNER`: a candidate notehead/rest already
    # DECIDED to belong to another staff must not win this dot. `Q.GLYPH_
    # OWNER` is decided well before `Q.DOT_ROLE` in `adjudicate.ORDER`
    # (beside `Q.ARC_OWNER`, long before the rhythm block), so this reads a
    # settled verdict, never a hole -- `test_staged_dot_role.py`'s
    # `TestGlyphOwnerPrecedesDotRoleInORDER` asserts the order directly.
    # ⚠️ ROADMAP 2.128 ADDS `Q.DOT_STAFF_POSITION` and the heads'
    # `Q.NOTEHEAD_STAFF_POSITION` -- read only under `OMR_DOT_POSITION_JOIN`
    # (default ON): an augmentation dot stands in a SPACE, in its note's own
    # space or in the space above/below a line note's line.
    composed_from=(Q.AUG_DOT, Q.GLYPH_BOX, Q.NOTEHEAD_CLASS, Q.REST,
                   Q.CELL_STAFF_SPACE, Q.GLYPH_OWNER, Q.CELL_BOX,
                   Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.DOT_STROKE_INK,
                   Q.DOT_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION,
                   Q.MARK_SHAPE, Q.GLYPH_STROKES, Q.STROKE_OWNER,
                   # lane-dot-by-ink (`OMR_DOT_BY_HEAD_INK`): where a dot
                   # stands is judged from the head's own oval of ink
                   Q.HEAD_INK, Q.CLAIMED_AREA,      # 2.373 r2: the one gate
                   Q.NOTE_MARK),                    # 2.719 (default ON): a dot the staccato reader holds is no lengthening dot
    scope=Kind.GLYPH,
    wants=(Q.NOTE_MARK, Q.AUG_DOT, Q.GLYPH_BOX, Q.NOTEHEAD_CLASS, Q.REST,
           Q.CELL_STAFF_SPACE, Q.GLYPH_OWNER, Q.CELL_BOX,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.DOT_STROKE_INK,
           Q.DOT_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION, Q.MARK_SHAPE,
           Q.GLYPH_STROKES, Q.STROKE_OWNER, Q.HEAD_INK, Q.CLAIMED_AREA),
    reasons=("right_of_and_level_with_a_head", "centred_and_offset_from_a_head",
             "right_of_a_head_at_its_dot_step", "wedge_pointing_at_a_head",
             "no_glyph_box", "no_cell_staff_space",
             "no_notehead_or_rest_in_cell", "dot_role_ambiguous",
             "owned_by_another_staff", "on_a_barline", "on_a_stroke",
             "wedge_without_a_head", "wedge_points_away",
             "beside_a_head_in_its_dot_space", "ink_owned_by_another_mark",
             # ROADMAP 2.629 (`OMR_STACCATO_DOT_ON_ITS_OWN`, LANDED ON 2026-12-23, default ON): `staccato_ink.REASONS`
             "one_piece_with_another_mark", "a_words_full_stop", "ink_of_a_read_dynamic",
             # ROADMAP 2.719 (switch OMR_NOTE_MARKS_BY_INK, default ON): the staccatos are `Q.NOTE_MARK`'s; this decision then only says "lengthens" or not
             "ink_of_a_read_staccato", "not_a_staccato_by_its_ink"),
    mode=Mode.ADDITIVE,
    subjects_from=Q.AUG_DOT,
)
def adjudicate_dot_role(ev: Evidence) -> Ruling:
    """A small filled dot's ROLE -- does it lengthen the note (augmentation)
    or mark it short (staccato) -- ROADMAP 2.12c.

    CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED (CLAUDE.md
    Sec.2 rule 3 -- ask first, and nobody has been asked yet): an
    augmentation dot sits to the RIGHT of its notehead and level with it (a
    space higher on a line note); a staccato sits directly ABOVE or BELOW,
    centred on the head's x, on the side opposite the stem. It would be
    falsified by a Sean-adjudicated print crop reading a decided role the
    other way; none has been adjudicated yet
    (`benchmarks/omr-shape-role-2026-09/FINDINGS.md` Sec.2.12c).

    DECISIONS 2026-09-23 "SHAPE FROM THE CLASS, ROLE FROM THE GEOMETRY":
    `Q.AUG_DOT` pools two detector classes now (`augmentationDot` and
    `articStaccato*`, `detail.detector_role` remembers which) because both
    name the SAME shape -- one small filled dot -- and the class is only a
    guess about which role it plays. This is the decision that reads the
    role from the ink's POSITION instead. `_attached_dots` (the
    augmentation window's own owner, this file, above) reads this verdict
    back rather than re-deriving the same test twice; `export.py` reads it
    to route a staccato-role mark to the file, since `gather_glyph_families`
    no longer files these classes into `Q.ARTICULATION_MARK` at all.

    The augmentation window is tried FIRST, against every notehead OR rest
    in the cell -- the identical pool `_attached_dots` scores against, and
    for the identical reason: a dot after a rest is rarer but real. Only
    where NOTHING in that pool admits it is the staccato window tried,
    against noteheads alone (a staccato marks a NOTE, never a rest), taking
    the nearest qualifying head as the mark's owner. Neither window fitting
    is an ABSTENTION and never a default: CLAUDE.md rule 8, "a fallback
    never converts cannot-tell into an answer".
    """
    rows = ev.rows(Q.AUG_DOT)
    if not rows:
        return Ruling.abstain("no_notehead_or_rest_in_cell")
    if _NMI.enabled():
        # ROADMAP 2.719 (default ON): the staccato reader looked at the page's ink first; a dot it holds is a staccato and lengthens nothing
        held = _NMI.mark_on(ev.rows(Q.NOTE_MARK, scope=Scope.SELF_AND_ANCESTORS), ev.subject.to_key())
        if held is not None:
            return Ruling(value=None, reason="ink_of_a_read_staccato", used=(held.id,), detail={"note_mark": held.value})
    row = rows[-1]
    v = row.value
    if not (isinstance(v, (list, tuple)) and len(v) >= 2):
        return Ruling.abstain("dot_role_ambiguous")

    box_rows = ev.rows(Q.GLYPH_BOX)
    dot_box = _xywh_head(box_rows[-1].value) if box_rows else None
    if dot_box is None:
        return Ruling.abstain("no_glyph_box")

    # ⚠️⚠️ ROADMAP 2.69 FOLLOW-UP (Sean, 2026-10-09, DECISIONS): *"a dot can
    # not fully or mostly overlap a flag but it can touch it"*. A box whose
    # own ink mostly lies on an elongated stroke (the curled tip of a flag,
    # a stem, a beam) is part of that mark and never a lengthening dot --
    # overlap, not contact, is the test, so a round dot touching a flag
    # (`Q.DOT_STROKE_INK` near 0) is untouched. ABSTAINS, never defaults: the
    # box is not a dot, and nothing here says what it is.
    stroke = ev.rows(Q.DOT_STROKE_INK)
    if stroke and isinstance(stroke[-1].value, (int, float)) \
            and float(stroke[-1].value) >= DOT_ON_STROKE_MIN:
        return Ruling(value=None, reason="on_a_stroke",
                      used=(stroke[-1].id,),
                      detail={"dot_stroke_fraction": float(stroke[-1].value),
                              "detector_class": (row.detail or {}).get(
                                  "detector_class")})

    cell = ev.subject.at(Kind.CELL)
    space_row = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS,
                        subject=cell)
    space = float(space_row[-1].value) if space_row else None
    if not space:
        return Ruling.abstain("no_cell_staff_space")

    boxes = _cell_boxes(ev, cell)
    keep_foreign = _own.dot_follows_note_enabled()
    ctx = None
    if keep_foreign:
        ctx = _dot_page_context(ev, cell, box_rows[-1], dot_box, space, boxes)
        if ctx is not None and ctx["on_a_barline"]:
            return Ruling.abstain("on_a_barline", **{
                "detector_class": (row.detail or {}).get("detector_class")})
    cell_heads = _cell_head_boxes(ev, cell, boxes)      # lane-dot-by-ink
    # ⚠️ ROADMAP 2.27c: the dot itself has no staff of its own to defend (it
    # is `ev.subject`, not a candidate), so unlike `_attached_dots` above
    # there is no self-reference to protect -- every candidate that
    # `glyph_owner` has already DECIDED belongs to another staff is simply
    # excluded, the same filter 2.27 built for articulation/fermata/ornament
    # owners.
    home = cell.at(Kind.STAFF).to_key()
    all_targets = []                    # heads AND rests, for the aug window
    note_targets = []                   # noteheads only, for the staccato one
    n_raw = n_excluded = 0
    foreign_targets = []                # (key, box): owned by another staff
    refused_targets = []                # (key, box): refused as a notehead
    all_keys = []                       # parallel to all_targets
    for q in (Q.NOTEHEAD_CLASS, Q.REST):
        for r in ev.rows(q, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
            n_raw += 1
            box_row = boxes.get(r.subject.to_key())
            if q == Q.NOTEHEAD_CLASS and box_row is not None \
                    and (box_row.detail or {}).get("source") == _PAGE_OWN_HOLLOW_SOURCE:
                # ROADMAP 2.603 r2: a head found by the page's own picture is a GUESS (written blue); a guess decides nothing its absence
                # would not (rule 8). The dot's role is read as if that head were not there -- never a dot DECIDED by a guessed head and
                # handed plain to its read stem-mate (Litolff p10 Bassoon bar 289: the found Eb3 made a stray dot "augmentation" and the
                # read C3 beside it was written a dotted half, plain). Only with `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` on: OFF files no such head.
                continue
            if keep_foreign and q == Q.NOTEHEAD_CLASS \
                    and _refused_as_a_notehead(ev, r.subject):
                # a refused fragment is not a note: it is the LAST resort for
                # a dot, after every real note (Brahms `16/1/10/4/3`)
                rb_ = _xywh_head(box_row.value) if box_row else None
                if rb_ is not None:
                    refused_targets.append((r.subject.to_key(), rb_))
                continue
            b = _xywh_head(box_row.value) if box_row else None
            if q == Q.NOTEHEAD_CLASS:       # lane-dot-by-ink: the head's own oval
                b = _head_oval(ev, r.subject, box_row, b, space, cell_heads)
            if _own._owned_by_a_different_staff(ev, r, home):
                n_excluded += 1
                if b is not None:
                    foreign_targets.append((r.subject.to_key(), b))
                continue
            if b is None:
                continue
            all_targets.append(b)
            all_keys.append(r.subject.to_key())
            if q == Q.NOTEHEAD_CLASS:
                note_targets.append((r.subject.to_key(), b))
    if keep_foreign and ctx is not None:
        foreign_targets += ctx["neighbour_heads"]
    if not all_targets and not (keep_foreign and (foreign_targets
                                                  or refused_targets)):
        # ⚠️ Apart from a genuinely empty cell, so a stray dot with nothing
        # of its own to attach to can be told from one whose only candidates
        # were the neighbour's ink.
        if n_excluded and n_excluded == n_raw:
            return Ruling.abstain("owned_by_another_staff", n_candidates=n_raw)
        return Ruling.abstain("no_notehead_or_rest_in_cell")

    used = (row.id, box_rows[-1].id) + ((space_row[-1].id,) if space_row
                                        else ())
    detail = {"detector_role": (row.detail or {}).get("detector_role"),
              "detector_class": (row.detail or {}).get("detector_class")}

    # ⚠️ ROADMAP 2.131 (`OMR_STACCATISSIMO_SHAPE`): a WEDGE is the
    # staccatissimo, never a lengthening dot (Sean 2026-10-14). Tried before
    # the augmentation window because a wedge standing over a head's column
    # must not be offered to it. It needs a head in the STACCATO window (above
    # or below, centred) and the narrow end toward that head; otherwise it
    # abstains -- never augmentation, never a default staccato.
    if staccatissimo_shape_enabled():
        shape = ev.rows(Q.MARK_SHAPE)
        is_wedge, wdet = _wedge_reading(shape[-1] if shape else None)
        if is_wedge:
            wused = used + (shape[-1].id,)
            wdetail = {**detail, **wdet,
                       "candidates": ["staccatissimo", "staccato"]}
            # The narrow end points AT the owner, so the owner is the nearest
            # head in the staccato window on the tip's side: tip at the
            # bottom -> the head is below the mark.
            tip_below = wdet["mark_tip"] == "bottom"
            mcy = dot_box[1] + dot_box[3] / 2.0
            mcx = dot_box[0] + dot_box[2] / 2.0

            def _nearest(cands):
                best, best_d, n_any = None, float("inf"), 0
                for key, hb in cands:
                    if not _in_staccato_window(dot_box, hb, space):
                        continue
                    n_any += 1
                    hcy = hb[1] + hb[3] / 2.0
                    if (hcy > mcy) != tip_below:
                        continue
                    d_ = (hb[0] + hb[2] / 2.0 - mcx) ** 2 + (hcy - mcy) ** 2
                    if d_ < best_d:
                        best_d, best = d_, key
                return best, n_any

            owner, n_any = _nearest(note_targets)
            foreign = False
            if owner is None and keep_foreign:
                owner, n_f = _nearest([
                    (k, hb) for k, hb in foreign_targets
                    if abs((hb[1] + hb[3] / 2.0) - mcy)
                    - hb[3] / 2.0 <= STACCATO_MAX_GAP_SPACES * space])
                n_any += n_f
                foreign = owner is not None
            if owner is None and n_any:
                return Ruling(value=None, reason="wedge_points_away",
                              used=wused, detail=wdetail)
            if owner is None:
                # ⚠️ ROADMAP 2.180 (`OMR_DOT_POSITION_OVER_WEDGE`, LANDED ON
                # 2026-10-20, default ON): no head stands above or below for the wedge to point
                # at, but one stands immediately LEFT with the mark at its own
                # dot step -- the engraving rule (a dot stands in a space right
                # of its note) outranks a shape cut that a touching staff line
                # stretches. See `aug_dot_join` for the measurement.
                beside = _wedge_beside_a_head(
                    ev, cell, home, dot_box, space, all_keys, all_targets,
                    ctx, keep_foreign) \
                    if _aug_join.dot_position_over_wedge_enabled() else None
                if beside is not None:
                    return Ruling(value="augmentation",
                                  reason="beside_a_head_in_its_dot_space",
                                  used=wused,
                                  detail={**wdetail, "head": beside,
                                          "position_admitted": True,
                                          "shape_read_as": "wedge",
                                          "candidates": None})
                return Ruling(value=None, reason="wedge_without_a_head",
                              used=wused, detail=wdetail)
            out = {**wdetail, "owner": owner, "articulation": "staccatissimo"}
            if foreign:
                out["head_owned_elsewhere"] = True
            if _NMI.enabled():      # ROADMAP 2.719 (default ON): the wedges are read by `note_mark_ink`; one it did not take is no wedge
                return Ruling(value=None, reason="not_a_staccato_by_its_ink", used=wused, detail=wdetail)
            return Ruling(value="staccatissimo",
                          reason="wedge_pointing_at_a_head", used=wused,
                          detail=out)

    max_above = max(1.0, space * DOT_ABOVE_NOTE_MAX_SPACES)
    max_below = max(1.0, space * DOT_BELOW_NOTE_MAX_SPACES)
    home_best, home_score = None, float("inf")
    stacked = bool(keep_foreign and ctx is not None and ctx["stacked"])
    # ⚠️ ROADMAP 2.128 (`OMR_DOT_POSITION_JOIN`, default ON): the dot's and
    # each head's STAFF POSITION, where both are known. See `_pos_verdicts`.
    pos_of = _pos_verdicts(ev, cell, home, all_keys) \
        if _aug_join.dot_position_join_enabled() else None
    for key, hb in ([] if stacked else zip(all_keys, all_targets)):
        if pos_of is not None and pos_of(key) is False:
            continue            # a dot on the wrong step is not THIS head's
        if _in_augmentation_window(dot_box, hb, max_above, max_below):
            if not keep_foreign:
                return Ruling(value="augmentation",
                              reason="right_of_and_level_with_a_head",
                              used=used, detail=detail)
            sc = (dot_box[0] - (hb[0] + hb[2])
                  + abs(hb[1] + hb[3] / 2.0
                        - (dot_box[1] + dot_box[3] / 2.0)) * 2)
            if sc < home_score:
                home_score, home_best = sc, key
    if home_best is not None:
        # same best-head score `_attached_dots` uses; names the note so the
        # dot's owner can follow it (`ownership.reconcile_dot_owners`)
        return Ruling(value="augmentation",
                      reason="right_of_and_level_with_a_head",
                      used=used, detail={**detail, "head": home_best})

    if home_best is None and pos_of is not None and not stacked:
        # ⚠️ ROADMAP 2.128. Nothing fits the box window, but ONE head of this
        # cell sits immediately left of the dot and the dot stands exactly
        # where its augmentation dot stands (its own space, or the space
        # above/below its line): the near-misses 2.127 measured -- a dot 0.5
        # sp BELOW a line note, outside the 0.25 sp window. Two such heads
        # (a chord of seconds shares its space) leave the dot unplaced.
        fits = [key for key, hb in zip(all_keys, all_targets)
                if pos_of(key) is True and _right_of_within_reach(dot_box, hb)]
        if len(fits) == 1:
            return Ruling(value="augmentation",
                          reason="right_of_a_head_at_its_dot_step",
                          used=used,
                          detail={**detail, "head": fits[0],
                                  "position_admitted": True})

    dot_cx = dot_box[0] + dot_box[2] / 2.0
    dot_cy = dot_box[1] + dot_box[3] / 2.0
    best_owner, best_dist = None, float("inf")
    for key, hb in note_targets:
        if not _in_staccato_window(dot_box, hb, space):
            continue
        hx, hy0, hw, hh = hb
        dist = ((hx + hw / 2.0 - dot_cx) ** 2
                + (hy0 + hh / 2.0 - dot_cy) ** 2)
        if dist < best_dist:
            best_dist, best_owner = dist, key
    if best_owner is not None:
        # ROADMAP 2.629 (`OMR_STACCATO_DOT_ON_ITS_OWN`, LANDED ON 2026-12-23, default ON): a decided staccato is asked whether it is a dot at all and which head stands nearest
        return _staccato_on_its_own_if_on(ev, Ruling(value="staccato",
                      reason="centred_and_offset_from_a_head", used=used,
                      detail={**detail, "owner": best_owner,
                              "articulation": "staccato"}))

    if keep_foreign:
        # ⚠️ lane-staccato-unread: nothing of THIS staff's holds the dot, but a
        # note filed in (or owned by) the next strip does -- the dot is its
        # staccato. Tried BEFORE the foreign augmentation below so a mark
        # standing over a note's column can never become lengthening.
        fowner = _foreign_staccato_owner(dot_box, foreign_targets, space)
        if fowner is not None:
            return _staccato_on_its_own_if_on(ev, Ruling(value="staccato",           # ROADMAP 2.629, as above
                          reason="centred_and_offset_from_a_head", used=used,
                          detail={**detail, "owner": fowner,
                                  "articulation": "staccato",
                                  "head_owned_elsewhere": True}))
    if keep_foreign:
        # ⚠️ LAST, and only where nothing of THIS staff's fits either window:
        # the dot trails the note immediately to its left even though another
        # staff owns that note (Brahms `18/1/12/6/18`, `5/0/1/5/32`). Tried
        # after the staccato window so a distant neighbour's note can never
        # turn a staccato into an augmentation (measured: 8 of 14 Litolff
        # role changes were exactly that when it came first).
        dot_x_left, dot_y = dot_box[0], dot_box[1] + dot_box[3] / 2.0
        best, best_score = None, float("inf")
        for key, hb in ([] if stacked else foreign_targets):
            if not _in_augmentation_window(dot_box, hb, max_above, max_below):
                continue
            # a dot sits right beside its note: the gap from the head's right
            # edge, in staff spaces, is capped far tighter than the window's
            # own 5-dot-widths (measured in the three crops this rule was cut
            # from: 0.2-0.3 sp for the real ones, 1.1+ sp for the two that
            # were another note's staccato)
            if dot_x_left - (hb[0] + hb[2]) > FOREIGN_DOT_MAX_GAP_SPACES * space:
                continue
            score = (dot_x_left - (hb[0] + hb[2])
                     + abs(hb[1] + hb[3] / 2.0 - dot_y) * 2)
            if score < best_score:
                best_score, best = score, key
        if best is not None:
            return Ruling(value="augmentation",
                          reason="right_of_and_level_with_a_head",
                          used=used, detail={**detail, "head": best,
                                             "head_owned_elsewhere": True})
    if keep_foreign and not stacked:
        # LAST: no real note takes the dot, so the refused fragment the old
        # reading used still does (it is where the note's ink is) -- never
        # converting "cannot tell" into more than the old reading said.
        dot_x_left, dot_y = dot_box[0], dot_box[1] + dot_box[3] / 2.0
        best, best_score = None, float("inf")
        for key, hb in refused_targets:
            if not _in_augmentation_window(dot_box, hb, max_above, max_below):
                continue
            score = (dot_x_left - (hb[0] + hb[2])
                     + abs(hb[1] + hb[3] / 2.0 - dot_y) * 2)
            if score < best_score:
                best_score, best = score, key
        if best is not None:
            return Ruling(value="augmentation",
                          reason="right_of_and_level_with_a_head",
                          used=used, detail={**detail, "head": best,
                                             "head_refused": True})
    # ROADMAP 2.243 (`OMR_DOTS_HONOUR_CLAIMS`, default ON): the role reader found no head for this box. If the ink it stands on was DECIDED
    # to another mark (a slur's tip, a hairpin's end, a word's full stop, a clef's piece) it is not a dot: an abstention with its own reason,
    # never `dot_role_ambiguous` (which 2.127 reads as "a dot was SEEN beside this note" and narrows the note to). Only this last abstention:
    # a role already DECIDED above is never overturned by the owner (Litolff: 3 staccatos the arc trace claimed are real; rule 8).
    if dots_honour_claims_enabled():
        owned = _dot_ink_owned_elsewhere(ev, cell)
        from . import ink_consult as _ink_consult
        if owned is None and _ink_consult.enabled():
            # ROADMAP 2.284 r5 (`OMR_PAGE_LEDGER_OWNS`): the ONE consult -- the page ledger gave most of this box's own ink to an EARLIER claim (2.205
            # tiers) and the box owns none of it. Beside 2.243's all-strokes rule above (its own shape rule, kept), at the same place: never a role
            # already decided above (rule 8).
            ic = _ink_consult.consult(ev, box_rows[-1], "dot", verdict=ev.verdict(Q.STROKE_OWNER, subject=cell))
            if ic.ledger is not None:
                owned = {"rows": list(ic.ledger.used), "families": [ic.ledger.by], "strokes": list(ic.entry.get("strokes") or ())}
        if owned is None:
            # ROADMAP 2.373 r2 (`OMR_INK_OWNER_ASKED`, default ON since 2026-12-02): the ONE gate, by ink. A dot never yields to a head's, a stem's or a rest's claim (a dot touching
            # its note shares that note's page stroke: a dot beside a real note stays); it yields to a slash, an accidental's ink, a clef, a word, a barline.
            from .. import ink_owner as _IO
            got = _IO.ask(ev, box_rows[-1], "dot", ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=box_rows[-1].subject),
                          strokes_of=lambda s: ev.rows(Q.GLYPH_STROKES, subject=s))
            if got and got.get("refuse"):
                owned = {"rows": list(got.get("claims") or ()), "families": [got["owner"]], "strokes": list(got.get("glyph_strokes") or ()),
                         "ink_owner": {k: got[k] for k in ("owner", "share", "held_px", "own_px", "margin")}}
        if owned is not None:
            return Ruling(value=None, reason="ink_owned_by_another_mark", used=tuple(owned["rows"]),
                          detail={**detail, "owner_families": owned["families"], "strokes": owned["strokes"]})
    return Ruling.abstain("dot_role_ambiguous", **detail)


#: The shortest run of ink (staff spaces) beside a head the ruler's direction is
#: believed for. ROADMAP 2.77b. It is the CV stem finder's own floor
#: (`line_detection.detect_stems`, `min_height_lines=2.0`: nothing shorter is a
#: stem anywhere in the pipeline), and it is MEASURED: over the 366 heads of
#: Litolff p0-3 and Brahms p0-1 whose own CV stem decided a direction
#: (`stem_projection`) and whose ruler read up or down, the ruler agrees with
#: that direction on **306 of 307 at 2.0 spaces or more** (100% at 2.0-2.5, 100%
#: at 2.5-3.0, 208 of 209 over 3.0) and on 27 of 29 at 1.5-2.0 and 23 of 30
#: under 1.5 -- the short runs are a neighbouring head of a stack, not a stem.
REACH_STEM_MIN_SPACES = 2.0


# ════════════════════════════════════════════════════════════════════════════
# ROADMAP 2.629 (`OMR_STACCATO_DOT_ON_ITS_OWN`, LANDED ON 2026-12-23, default ON, deny-list) -- A STACCATO IS A SMALL ROUND DOT STANDING ON ITS OWN, AND IT BELONGS TO THE
# NOTE WHOSE HEAD STANDS NEAREST IT, ON EITHER STAFF. The rules, their nevers and their evidence: `staccato_ink.py`'s module docstring. These helpers
# read the record for them; they run only on a dot `adjudicate_dot_role` already DECIDED "staccato" (never an augmentation dot, never an abstention:
# 2.243's guard -- a dot is never refused on an arc's claim -- is untouched, since rule A asks no claim but its own note's, a read word's and a read
# dynamic's).
# ════════════════════════════════════════════════════════════════════════════
def _staccato_page_ink(ev: Evidence, sub) -> Optional[list]:
    gs = ev.rows(Q.GLYPH_STROKES, subject=sub)
    return next((((g.detail or {}).get("page_ink")) for g in reversed(gs) if (g.detail or {}).get("page_ink") is not None), None)


def _staccato_note_strokes(ev: Evidence, sub) -> set:
    """The page strokes its note's own head / stem / rest claims name: a dot touching its note shares that ink, which is set aside, never read as
    another mark's."""
    from .. import staccato_ink as _SI
    out = set()
    for c in ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=sub):
        d = c.detail or {}
        if str(d.get("owner") or "") in _SI.NOTE_OWNERS:
            for x in d.get("page_strokes") or ():
                out.add(int(x[0] if isinstance(x, (list, tuple)) else x))
    return out


def _staccato_claims(ev: Evidence, sub) -> tuple:
    """(read words, read dynamics) on this dot's page, system and staff, as `staccato_ink` reads them."""
    words, dyns = [], []
    for c in ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=sub):
        d = c.detail or {}
        if d.get("source") == "direction_word":
            words.append({"source": "direction_word", "text": d.get("text"), "word_box": d.get("word_box"), "row": c.id})
        elif d.get("source") == "dynamic_letters":
            v = c.value
            rect = v if isinstance(v, (list, tuple)) and len(v) == 4 else d.get("area")
            dyns.append({"source": "dynamic_letters", "text": d.get("text"), "standing": d.get("standing", "READ"), "rect": rect, "row": c.id})
    return words, dyns


def _staccato_heads(ev: Evidence, cell) -> list:
    """Every real head of this staff's bar and of the staves just above and below in the same bar, each with its own ink (`Q.HEAD_INK` `trimmed`; its
    box where none was filed, said `box`): `(key, extent page px, "ink"|"box", staff offset)`. Never a head refused as a head, owned by another staff,
    or a page-own guess."""
    from . import ownership as _OWN
    out = []
    for ds in (0, -1, 1):
        if cell.staff + ds < 0:
            continue
        c = cell if ds == 0 else Subject(Kind.CELL, page=cell.page, system=cell.system, staff=cell.staff + ds, cell=cell.cell)
        boxes = _cell_boxes(ev, c)
        home = c.at(Kind.STAFF).to_key()
        for r in ev.rows(Q.NOTEHEAD_CLASS, scope=Scope.SELF_AND_DESCENDANTS, subject=c):
            br = boxes.get(r.subject.to_key())
            if br is None or (br.detail or {}).get("source") == _PAGE_OWN_HOLLOW_SOURCE:
                continue
            if _refused_as_a_notehead(ev, r.subject) or _OWN._owned_by_a_different_staff(ev, r, home):
                continue
            hi = ev.rows(Q.HEAD_INK, subject=r.subject)
            t = (hi[-1].detail or {}).get("trimmed") if hi else None
            if t and len(t) == 4:
                out.append((r.subject.to_key(), [float(v) for v in t], "ink", ds))
            else:
                b = (br.detail or {}).get("bbox_page_px")
                if b and len(b) >= 4:
                    out.append((r.subject.to_key(), [float(v) for v in b[:4]], "box", ds))
    return out


def _staccato_on_its_own_if_on(ev: Evidence, r: Ruling) -> Ruling:
    """ROADMAP 2.629's switch at `adjudicate_dot_role`'s two staccato returns: unset, the ruling as it was built."""
    from .. import staccato_ink as _SI
    if _NMI.enabled():      # ROADMAP 2.719 (default ON): the staccatos are read by `note_mark_ink`; a box it did not take is no staccato
        return Ruling(value=None, reason="not_a_staccato_by_its_ink", used=r.used, detail=r.detail)
    return _staccato_on_its_own(ev, r) if _SI.enabled() else r


def _staccato_on_its_own(ev: Evidence, r: Ruling) -> Ruling:
    """ROADMAP 2.629 rules A and B on a dot `adjudicate_dot_role` decided "staccato" (module section above; `staccato_ink.py`). Anything else, and any
    dot whose ink cannot be read, is returned unchanged."""
    from .. import staccato_ink as _SI
    if r is None or r.value != "staccato":
        return r
    box_rows = ev.rows(Q.GLYPH_BOX)
    box_row = box_rows[-1] if box_rows else None
    bb = (box_row.detail or {}).get("bbox_page_px") if box_row is not None else None
    if not bb:
        return r
    sub = box_row.subject
    how, det = _SI.dot_on_its_own(_staccato_page_ink(ev, sub), bb, _staccato_note_strokes(ev, sub))
    if how == "unseen":
        return r
    words, dyns = _staccato_claims(ev, sub)
    if how == "one_piece":
        return Ruling(value=None, reason="one_piece_with_another_mark", used=r.used, detail={**(r.detail or {}), "dot_ink": det})
    ink = det["ink"]
    stop = _SI.words_full_stop(ink, words)
    if stop is not None:
        return Ruling(value=None, reason="a_words_full_stop", used=r.used, detail={**(r.detail or {}), "dot_ink": det, "word": stop})
    dyn = _SI.dynamic_read(ink, dyns)
    if dyn is not None:
        return Ruling(value=None, reason="ink_of_a_read_dynamic", used=r.used, detail={**(r.detail or {}), "dot_ink": det, "dynamic": dyn})
    # RULE B: the dot's place on the page from its ink, against each head's ink; the staff space at page scale from the box's own two sizes
    cb, cell = box_row.value, ev.subject.at(Kind.CELL)
    sr = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    try:
        k = (float(bb[2]) - float(bb[0])) / float(_xywh_head(cb)[2])          # page px per cell px, from the box's two widths
    except (TypeError, ValueError, ZeroDivisionError, IndexError):
        k = None
    if not k or not sr:
        return r
    cands = _SI.nearest_head(ink, _staccato_heads(ev, cell), float(sr[-1].value) * k)
    own0 = (r.detail or {}).get("owner")
    g0 = next((c[0] for c in cands if c[1] == own0), None)
    if not cands or cands[0][1] == own0 or (g0 is not None and cands[0][0] >= g0):
        return r
    d = dict(r.detail or {})
    d["owner"] = cands[0][1]
    d["owner_by_ink"] = {"gap_spaces": round(cands[0][0], 3), "how": cands[0][2], "was": own0,
                         "was_gap_spaces": None if g0 is None else round(g0, 3)}
    if cands[0][3] != 0:
        d["head_owned_elsewhere"] = True
    else:
        d.pop("head_owned_elsewhere", None)
    return Ruling(value="staccato", reason=r.reason, used=r.used, detail=d)


UNISON_BOTH_STEMS_ENV = "OMR_OWN_STEM_UNISON_BOTH"


def unison_both_stems_enabled() -> bool:
    """ROADMAP 2.141h fix 2, default ON (Sean 2026-10-16; only an explicit off-word disables): a head the CV `head_stem` verdict reads as a unison of two voices (a stem each way) does
    not take the reach ruler's single direction; its beam levels are counted on BOTH stems (2.75's per-voice path)."""
    import os
    return os.environ.get(UNISON_BOTH_STEMS_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _unison_two_voices(ev: Evidence, own_stems, head_box):
    """The CV head-to-stem ruling that says THIS head carries a stem each way (`unison_two_voices`), when the head's own stems
    really stand on both sides (so the per-voice count has two stems to count on); else None. ROADMAP 2.141h fix 2.

    ⚠️ THE RULING, NOT THE STORED VERDICT: `Q.HEAD_STEM` stands AFTER `Q.DURATION` in `adjudicate.ORDER` (its value reads every
    duration; test_staged_stem_value pins it), so the verdict does not exist yet when a duration is decided. The ruling is a pure
    function of GATHER rows and two earlier verdicts, all declared by this decision, so calling it here returns exactly what
    `adjudicate_head_stem` will file."""
    if head_box is None:
        return None
    from .stem_value import adjudicate_head_stem
    try:
        ruling = adjudicate_head_stem(ev)
    except Exception:           # an unread input keeps today's behaviour (rule 8)
        return None
    if getattr(ruling, "reason", None) != "unison_two_voices":
        return None
    vs = _unison_voice_stems(ruling, own_stems, head_box)
    return ruling if (vs["up"] and vs["down"]) else None


def _unison_voice_stems(unison: Any, own_stems, head_box):
    """Each voice's own stems of a unison head: the page's two filed stems by the direction the page read them (ROADMAP 2.306 two-voice piece,
    `stem_value.page_voice_stems`), else the old split by the head's centre (`_voice_stems`)."""
    from .stem_value import page_voice_stems
    vs = page_voice_stems(getattr(unison, "detail", None), own_stems) if unison is not None else None
    return vs if vs is not None else _voice_stems(own_stems, head_box)


def _own_stem_side(ev: Evidence, unison: Any = None) -> Tuple[Optional[str], Any]:
    """The way THIS head's own stem points, or `(None, None)`.

    ⚠️ ONLY `stem_projection` -- the direction read off a stem attached to
    THIS head. `beam_mate` is borrowed from a neighbour on a stroke over this
    head (BEST, not forced -- its own docstring says so), and using it to
    choose among those same strokes would let the strokes vouch for
    themselves. An abstained or absent direction gives no side, and the
    column test then stands exactly as it was before 2.18.
    """
    v = ev.verdict(Q.STEM_DIRECTION)
    if (v is not None and v.outcome is Outcome.DECIDED
            and v.reason in ("stem_projection", "page_stem") and v.value in ("up", "down")):
        return str(v.value), v
    # ⚠️ ROADMAP 2.77b (Sean, 2026-10-09, rhythm-leftovers-2 crop 9): WHERE NO
    # CV STEM IS ATTACHED THE HEAD'S OWN INK STILL SAYS WHICH WAY ITS STEM
    # RUNS. `Q.HEAD_STEM_REACH` is a ruler on the page raster beside THIS
    # head (never a stroke, so the strokes cannot vouch for themselves, which
    # is why `beam_mate` stays excluded above): `up` or `down` is the one
    # direction a vertical run of ink leaves the head. The crop-9 head had its
    # stem read `up` 4.45 spaces and no CV stem at all (two stacked heads fuse
    # into one too-WIDE component, `RUN_TOO_WIDE`), so its direction came from
    # `beam_mate` (`down`, from the NEXT staff's beam below it) and the beam
    # across the head's own bottom counted as its own. `both` and `none`
    # claim nothing and leave the column test exactly as it was.
    # ROADMAP 2.204 (flag ON): the ruler is retired. A head the finder missed but the stroke map shows a stem for is in `own_stems` and
    # its direction comes from `Q.STEM_DIRECTION` above; so the ruler's branch below is unreachable.
    reach = () if stems_from_strokes_enabled() else ev.rows(Q.HEAD_STEM_REACH)
    if unison is not None:
        # ⚠️ ROADMAP 2.141h fix 2: the CV stem finder found a stem EACH WAY; the ruler's single direction (it reads the longer
        # run, or the right-hand one) is one voice's stem, and taking it called the OTHER voice's beam "far side" (Litolff p5
        # tile 6 g0: a quarter and a sixteenth, never the eighth). No single side: the per-voice count takes over.
        return None, None
    if reach and reach[-1].value in ("up", "down"):
        d = reach[-1].detail or {}
        ext = d.get("up_ext" if reach[-1].value == "up" else "down_ext")
        if isinstance(ext, (int, float)) and ext >= REACH_STEM_MIN_SPACES:
            return str(reach[-1].value), reach[-1]
    return None, None


def _head_class(ev: Evidence) -> Optional[str]:
    rows = ev.rows(Q.NOTEHEAD_CLASS)
    if not rows:
        return None
    return max(rows, key=lambda r: (r.score or 0.0)).value


#: ROADMAP 2.148 (Sean 2026-10-16: "The notehead should be determined first as either black or hollow (containing white)
#: THEN determine if it has a stem and then if there is anything on the stem"; "The rule should be applied at the first
#: step"). Default ON since 2026-10-16 (Sean: "Land 2.148 ON."); an explicit off-word disables.
HEAD_FILL_FIRST_ENV = "OMR_HEAD_FILL_FIRST"
#: A BLACK-classed head whose middle rows hold white between ink on at least this share is HOLLOW. ⚠️ MEASURED on ONE plate
#: (Sean's Brahms pdf 0 hand truth): filled <= 0.06, hollow >= 0.18 -- the cut is the hollow population's own minimum, so a
#: head between the two populations is NOT decided (rule 8; a cut-off measured on our plates only narrows).
HEAD_INTERIOR_WHITE_HOLLOW_MIN = 0.18
HEAD_INTERIOR_WHITE_FILLED_MAX = 0.06
#: The narrowest box read as ONE head at the first step (staff spaces). Sean's 2.148 tiles: a key flat (1.06) and a C-clef
#: piece (1.01) were boxed as heads; Litolff halves measure 1.43-1.99 wide, Brahms heads ~1.3.
HEAD_FIRST_MIN_WIDTH_SPACES = 1.1


def head_fill_first_enabled() -> bool:
    """ROADMAP 2.148, default ON since 2026-10-16 (Sean: "Land 2.148 ON."); only an explicit off-word disables."""
    return os.environ.get(HEAD_FILL_FIRST_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


#: ROADMAP 2.159 (Sean 2026-10-17: "I'm not sure why it doesn't see simple half notes"). Default OFF.
#: MEASURED on the 20261016-night records: of the heads left narrowed by `head_fill_from_ink`, 95/114 (Litolff) and 223/231
#: (Brahms) sat in a detector box that is NOT one head's size, so 2.148's first step never read them -- most often a box
#: holding only PART of its head (under 0.9 sp tall: 45 and 176), whose own slit reading is of a rim, not of the head.
#: Where an earlier GATHER reader LOCATED the head (2.39b re-centre, 2.73 line cut, 2.115 part-boxed re-centre), GATHER
#: now also reads the slit on that standard head box (`interior_white_located`). With this flag, a not-head-sized box
#: whose located reading holds white (the SAME 2.148 cut, not re-fitted) on the head's own stem is a half at the first
#: step. Only the HOLLOW answer is taken from the located box (it may add a half on seen white; it never settles a head
#: black, so it can never overrule the 2.23 window), and only where the located box still holds the detector box's own
#: centre (it moved within one head, not onto a neighbour: Brahms `glyph/11/1/10/3/10`, a dotted quarter whose
#: re-centre jumped 0.75 sp onto the head above).
HEAD_FILL_LOCATED_ENV = "OMR_HEAD_FILL_LOCATED_BOX"


def head_fill_located_enabled() -> bool:
    """ROADMAP 2.159, default ON (Sean 2026-10-17, "Yes to both"); an explicit 0/false/no/off (or empty) disables."""
    raw = os.environ.get(HEAD_FILL_LOCATED_ENV)
    if raw is None:
        return True
    return raw.strip().lower() not in ("0", "false", "no", "off", "")


def _head_reads_hollow_on_located_box(ev: Evidence, head_box, refusal=None) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.159: the 2.148 slit reading on the box an earlier GATHER reader LOCATED the head in
    (`Q.NOTEHEAD_INK.detail.interior_white_located`). `{"fill": "hollow", ...}` only where it holds white at the 2.148 cut
    AND the located box still holds the detector box's own centre; None otherwise (no reading, a black or between reading,
    or a box that moved onto another head) -- the first step then stands as 2.148 left it."""
    rows = ev.rows(Q.NOTEHEAD_INK)
    if not rows or head_box is None:
        return None
    loc = (rows[-1].detail or {}).get("interior_white_located")
    if not isinstance(loc, dict) or not loc.get("rows_read") or not loc.get("box_cell"):
        return None
    lx, ly, lw, lh = (float(v) for v in loc["box_cell"])
    cx, cy = head_box[0] + head_box[2] / 2.0, head_box[1] + head_box[3] / 2.0
    same_head = lx <= cx <= lx + lw and ly <= cy <= ly + lh
    share = float(loc.get("rows_share") or 0.0)
    if not same_head or share < HEAD_INTERIOR_WHITE_HOLLOW_MIN:
        return None
    # The 2.23 window on the same located box must ALSO read the head hollow (its own, unchanged cut): the first
    # Litolff replay without this took white specks in a beamed cluster (an eighth, `glyph/16/0/0/4/8`) and in an `ff`
    # boxed as a head (`glyph/16/1/2/3/7`) for halves -- both DECIDED values the 2.23 window had read solid. With it the
    # rule only settles heads the reader already narrowed as possibly hollow (`head_fill_from_ink` and its kin).
    if not _ink_reads_decisively_hollow(rows[-1].detail or {}):
        return None
    # Sean's 2.159 tiles (2026-10-17): tile 1 "Ff" (Brahms `glyph/18/1/9/6/15`, the hook of an `f` poking above the
    # detector's `dynamicF` box) and tile 4 "trem slashes" (`glyph/16/1/10/0/7`, a Brahms slash at 8.8 degrees) were
    # decided halves. The existing readers SAW both and only fell short of REFUSING the box: the dynamic-letter reader
    # (`notehead_precision._on_a_dynamic_letter_refusal`, GATHER `Q.NOTEHEAD_LETTER_INK`)
    # filed the head ON a dynamic letter (head_in_letter 0.26, under its 0.4 refusal cut) and 2.49/2.137's slash test
    # read the ink CROSSING the stem on both sides (failing only the 10-degree angle floor). A refusal needs those
    # cuts; a half decided from a substitute box does not get to ignore the readings: a head lying on a dynamic letter,
    # or whose ink straddles a stem (a head's ink stands to ONE side of its stem), is not read here.
    if ev.rows(Q.NOTEHEAD_LETTER_INK):
        return None
    sig = ((refusal.detail or {}).get("tremolo_slash_signal") or {}) if refusal is not None else {}
    if sig.get("crossing_ok") or sig.get("read_by") == "stem_slash":
        return None
    return {"fill": "hollow", "rows_share": share, "hole_share": loc.get("hole_share"), "row": rows[-1].id,
            "margin": round(share - HEAD_INTERIOR_WHITE_HOLLOW_MIN, 4), "located_by": loc.get("located_by"),
            "located_box": True}


#: ROADMAP 2.161 (Sean 2026-10-17, "Yes to both": go after the box and stem readers). Default OFF. MEASURED on the
#: 20261016-night records (2.159's real-note `head_fill_from_ink` heads, Litolff 47): 32 have no stem touching the detector
#: box; the biggest single cause (9, + 1 Brahms) is a stem the stem finder FOUND standing 0.13-0.27 sp beside a box that
#: stops short of the head's stem side -- the slanted Litolff half's thin tip. GATHER now reads whether the head's own ink
#: bridges that gap (`Q.NOTEHEAD_INK.detail.stem_bridge`, `gather.head_stem_bridge`). With this flag, at 2.148's first step
#: only, a bridged stem standing on the convention side (left -> it runs below the head, right -> above: stems up -> right,
#: down -> left) is the head's own stem; and a box too NARROW to be one head whose box extended to that stem is head-sized
#: is read on the extended box (the slit at 2.148's own cut, hollow only, with 2.159's guards).
HEAD_STEM_BRIDGE_ENV = "OMR_HEAD_STEM_BRIDGE"


def head_stem_bridge_enabled() -> bool:
    """ROADMAP 2.161, default ON (Sean 2026-10-17); an explicit `0/false/no/off` (or empty) disables."""
    raw = os.environ.get(HEAD_STEM_BRIDGE_ENV)
    if raw is None:
        return True
    return raw.strip().lower() not in ("0", "false", "no", "off", "")


def _bridged_stem(ev: Evidence, stems, head_box) -> Optional[Tuple[Any, Dict[str, Any]]]:
    """ROADMAP 2.161: `(stem row, reading)` where GATHER read this head's ink running into a stem beside its box
    (`Q.NOTEHEAD_INK.detail.stem_bridge`) and that stem stands on the convention side (a stem LEFT of the head runs below it,
    one RIGHT of it runs above it); None otherwise (no reading, older records, a stem no longer on the record, the wrong
    side)."""
    rows = ev.rows(Q.NOTEHEAD_INK)
    if not rows or head_box is None:
        return None
    sb = (rows[-1].detail or {}).get("stem_bridge")
    if not isinstance(sb, dict) or not sb.get("bridge_rows") or not sb.get("stem_box"):
        return None
    if not ((sb.get("side") == "left" and sb.get("stem_below")) or (sb.get("side") == "right" and sb.get("stem_above"))):
        return None
    want = [float(v) for v in sb["stem_box"]]
    for s in stems:
        b = _xywh(s)
        if b is not None and all(abs(a - w) <= 0.5 for a, w in zip(b, want)):
            return s, sb
    return None


def _head_reads_hollow_on_bridged_box(ev: Evidence, sb: Dict[str, Any], space: float, refusal=None
                                      ) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.161: a box not one head's size whose box EXTENDED to its bridged stem is (2.148's own gates): the slit on
    the extended box at 2.148's cut, hollow only, the 2.23 window also hollow, and 2.159's two guards (a head on a dynamic
    letter, ink straddling a stem). None otherwise."""
    bb, iw = sb.get("bridged_box"), sb.get("interior_white_bridged")
    if not bb or not isinstance(iw, dict) or not iw.get("rows_read") or not space or space <= 0:
        return None
    w, h = float(bb[2]) / space, float(bb[3]) / space
    if not (HEAD_BOX_MIN_SPACES <= h <= HEAD_BOX_MAX_SPACES and HEAD_FIRST_MIN_WIDTH_SPACES <= w <= HEAD_BOX_MAX_WIDTH_SPACES):
        return None
    share = float(iw.get("rows_share") or 0.0)
    rows = ev.rows(Q.NOTEHEAD_INK)
    if share < HEAD_INTERIOR_WHITE_HOLLOW_MIN or not rows or not _ink_reads_decisively_hollow(rows[-1].detail or {}):
        return None
    if ev.rows(Q.NOTEHEAD_LETTER_INK):
        return None
    sig = ((refusal.detail or {}).get("tremolo_slash_signal") or {}) if refusal is not None else {}
    if sig.get("crossing_ok") or sig.get("read_by") == "stem_slash":
        return None
    return {"fill": "hollow", "rows_share": share, "hole_share": iw.get("hole_share"), "row": rows[-1].id,
            "margin": round(share - HEAD_INTERIOR_WHITE_HOLLOW_MIN, 4), "bridged_box": True}


def _head_reads_hollow_first(ev: Evidence) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.148: the head's own interior-white reading (`Q.NOTEHEAD_INK.detail.interior_white`, GATHER
    `head_interior_white`), asked FIRST. `{"fill": "hollow"|"black"|None, ...}`; None where no reading (older records)."""
    rows = ev.rows(Q.NOTEHEAD_INK)
    if not rows:
        return None
    iw = (rows[-1].detail or {}).get("interior_white")
    if not isinstance(iw, dict) or not iw.get("rows_read"):
        return None
    share = float(iw.get("rows_share") or 0.0)
    fill = ("hollow" if share >= HEAD_INTERIOR_WHITE_HOLLOW_MIN
            else "black" if share <= HEAD_INTERIOR_WHITE_FILLED_MAX else None)
    return {"fill": fill, "rows_share": share, "hole_share": iw.get("hole_share"), "row": rows[-1].id,
            "margin": round(share - HEAD_INTERIOR_WHITE_HOLLOW_MIN, 4)}


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.220 milestone 2: the CONSUMER of `Q.HEAD_INK` (flag `OMR_FILL_FROM_STROKES`, default ON since 2026-10-29). STAGED ADJUDICATE.
# Read ONCE, at 2.148's first step, for every head class. Sean 2026-10-28 (DECISIONS):
#   * a black-classed box 2.148 could not read (`not_head_sized`, fill None, no located / bridged hollow) whose trimmed head is ONE head
#     and reads HOLLOW is written GUESSED (blue), candidates half and quarter -- the half chosen on its own stem (notehead first), the
#     black value kept where no stem stands (fix F: a hollow never writes a whole here);
#   * a black head 2.148's own fill reader READ is never overturned (fix B) -- this branch is reached only where it read nothing;
#   * `not_one_head` is RECORDED on the verdict (`head_ink_guess`, filed under the head's identity, `notehead_is_not_a_notehead`,
#     never under duration) and marks NOTHING blue (`marks_blue` False): Sean's m2 tiles 1 of 2, and ~216 Litolff blue marks on 2 pages.
#   * DROPPED (Sean 2026-10-28, m2 tiles 0 of 2: both were real halves): the old `head_ink_half_not_hollow` rule (a written half whose
#     trimmed head does not read hollow) -- a slur or line through a half's hole reads "not hollow"; it marks nothing.
# The guess rides on the verdict's detail (`head_ink_guess`); EXPORT's `head_ink_guess_of` draws only `marks_blue` guesses blue.
# ─────────────────────────────────────────────────────────────────────────────
HEAD_INK_GUESS_KEY = "head_ink_guess"
HEAD_INK_RULE_HOLLOW = "head_ink_hollow_over_black"
HEAD_INK_RULE_NOT_ONE_HEAD = "head_ink_not_one_head"


def head_ink_consumer_enabled() -> bool:
    """ROADMAP 2.220 m2: the same flag as the producer (`head_ink.ENV`, default OFF)."""
    from .. import head_ink as _HI
    return _HI.enabled()


def _head_ink(ev: Evidence) -> Optional[Dict[str, Any]]:
    """The head's one `Q.HEAD_INK` reading (an observation, else the abstention): value, why, margin, extent. None with no row."""
    obs = ev.rows(Q.HEAD_INK)
    if obs:
        r = obs[-1]
        d = r.detail or {}
        return {"value": r.value, "why": None, "row": r.id, "margin": d.get("margin"), "slit": d.get("slit"),
                "extent_sp": d.get("extent_sp"), "not_one_head": d.get("not_one_head")}
    ab = ev.refusals(Q.HEAD_INK)
    if ab:
        a = ab[-1]
        d = a.detail or {}
        return {"value": None, "why": str(a.reason), "row": a.id, "margin": None, "slit": d.get("slit"),
                "extent_sp": d.get("extent_sp"), "not_one_head": d.get("not_one_head")}
    return None


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.450 (flag `OMR_TWIN_FILL_FROM_INK`, default ON since 2026-12-12). ONE PRINTED HEAD, ONE FILL: two boxes the detector drew on the same printed
# head (one page head, 2.290's identity read from the ink, in one cell) whose CLASSES disagree -- one black, one hollow -- are one head,
# and its fill comes from the head's own ink, never from either box's class.
#
# THE CAUSE (2.450 census, whole movements, night records re-adjudicated on main 231fb5892): each box of one head was decided on its own.
# A hollow-classed box is a half from its class alone (its own ink is not asked), a black-classed box goes through the ink readers; so two
# boxes on one black head decide 1.0 and 2.0. Every later reader then sees two heads on one stem that disagree: the stem's value takes the
# half from the twin and EVALUATE writes the black head as a half (Brahms 4/0/11/5, 7/1/1/6; Litolff 4/0/6/0), or the chord is held as
# undecided and two printed halves are written as nothing (Litolff 9/0/0/5), or EXPORT writes the more confident box's value.
#
# The rule: every twin of the head reads as the class of the twins whose fill the head's ink (`Q.HEAD_INK`, the trimmed head, 2.220) reads.
# Never: where the head's ink is unread or its readings disagree; where a black box's own first-step fill read (2.148, `Q.NOTEHEAD_INK`
# interior white) reads the other way (2.220 fix B: a black head 2.148 read is never overturned -- Brahms 3/0/7/0, a flagged black head whose
# trimmed ink reads a slit); where the agreeing twins name different lengths (a half and a whole box); where the hollow twin is a whole box
# (half or whole is the stem's question, not the fill's: Litolff 6/1/0/10 made a black box on a stem a whole); never by box class or confidence.
# CONVENTION ASSUMED (ours): a head is black or hollow by its ink alone. WHAT WOULD FALSIFY IT: a head this writes with the other fill.
# ─────────────────────────────────────────────────────────────────────────────
TWIN_FILL_ENV = "OMR_TWIN_FILL_FROM_INK"
TWIN_FILL_RULE = "twin_fill_from_ink"


def twin_fill_from_ink_enabled() -> bool:
    """`OMR_TWIN_FILL_FROM_INK` (ROADMAP 2.450), default ON (landed 2026-12-12); unset = ON, 0/false/no/off/empty disables."""
    return os.environ.get(TWIN_FILL_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _fill_of_class(cls: Any) -> Optional[str]:
    c = str(cls or "")
    if c.startswith("noteheadBlack"):
        return "filled"
    if c.startswith(("noteheadHalf", "noteheadWhole", "noteheadDoubleWhole")):
        return "hollow"
    return None


def _beats_of_class(cls: Any) -> Optional[float]:
    for name, beats in _HEAD_BEATS.items():
        if str(cls or "").startswith(name):
            return beats
    return None


def _twin_class_from_ink(ev: Evidence) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.450: `{"class", "fill", "same_head_boxes", "ink", "used"}` -- the class every box of this head reads as, its twins (same page head,
    same cell) and the ink readings that settled it -- or None where the rule does not speak (no twin of the other class, the head's ink
    unread or divided, a 2.148 black read against a hollow ink or a hollow read against a filled one, agreeing twins of two lengths)."""
    mg = ev.rows(Q.MARK_GROUP)
    if not mg:
        return None
    d = mg[-1].detail or {}
    if d.get("identity") != "page_head" or d.get("family", "notehead") != "notehead":
        return None
    members = d.get("members") or ()
    if len(members) < 2:
        return None
    cell = ev.subject.at(Kind.CELL)
    twins: List[Tuple[Any, str, float]] = []
    for m in members:
        try:
            s = Subject.from_key(m)
        except (ValueError, TypeError, AttributeError):
            continue
        if s.at(Kind.CELL) != cell:
            continue
        rows = ev.rows(Q.NOTEHEAD_CLASS, subject=s)
        if not rows:
            continue
        top = max(rows, key=lambda r: (r.score or 0.0))
        twins.append((s, str(top.value), float(top.score or 0.0)))
    if len(twins) < 2 or {_fill_of_class(c) for _s, c, _sc in twins} != {"filled", "hollow"}:
        return None
    ink: Dict[str, str] = {}
    used: List[str] = []
    against = False
    for s, c, _sc in twins:
        hi = ev.rows(Q.HEAD_INK, subject=s)
        if hi and hi[-1].value in ("filled", "hollow"):
            ink[s.to_key()] = str(hi[-1].value)
            used.append(hi[-1].id)
    fills = set(ink.values())
    if len(fills) != 1:
        return None
    fill = fills.pop()
    for s, c, _sc in twins:
        if _fill_of_class(c) != "filled":
            continue
        nr = ev.rows(Q.NOTEHEAD_INK, subject=s)
        iw = ((nr[-1].detail or {}).get("interior_white") if nr else None) or {}
        if not isinstance(iw, dict) or not iw.get("rows_read"):
            continue
        share = float(iw.get("rows_share") or 0.0)
        first = ("hollow" if share >= HEAD_INTERIOR_WHITE_HOLLOW_MIN
                 else "filled" if share <= HEAD_INTERIOR_WHITE_FILLED_MAX else None)
        if first is not None and first != fill:
            against = True
    if against:
        return None
    agree = [(s, c, sc) for s, c, sc in twins if _fill_of_class(c) == fill]
    if len({_beats_of_class(c) for _s, c, _sc in agree}) != 1:
        return None
    if fill == "hollow" and not str(agree[0][1]).startswith("noteheadHalf"):
        return None     # a whole box: half or whole is its stem's question, never the fill's (Litolff 6/1/0/10, a black box made a whole)
    best = max(agree, key=lambda t: (t[2], -(t[0].glyph or 0)))
    return {"class": best[1], "fill": fill, "same_head_boxes": sorted(s.to_key() for s, _c, _sc in twins), "ink": ink, "used": used,
            "rule": TWIN_FILL_RULE}


def _head_ink_reads_hollow_unread_black(ev: Evidence, hi: Optional[Dict[str, Any]], head_first: Optional[Dict[str, Any]],
                                        refused: bool, refusal=None) -> bool:
    """2.220 m2: the one case the ink may speak for a BLACK class -- 2.148 read nothing (`not_head_sized`, fill None), the trimmed head
    is ONE head (fix A: `not_one_head` files no value) and reads hollow, and 2.159's two guards hold (not on a dynamic letter, no
    slash ink straddling the stem)."""
    if hi is None or hi.get("value") != "hollow" or refused or head_first is None:
        return False
    if head_first.get("fill") is not None or not head_first.get("not_head_sized"):
        return False
    return _own_ink_hollow_guards_hold(ev, refusal)


def _own_ink_hollow_guards_hold(ev: Evidence, refusal=None) -> bool:
    """The guards the head's own hollow ink must pass before it may speak (2.159 / 2.327): not on a dynamic letter, no slash on the stem."""
    if ev.rows(Q.NOTEHEAD_LETTER_INK):
        return False
    # ROADMAP 2.327: the slash guard asks the head's OWN ink, never its box. 2.159's guard (a head's ink stands to one side of its
    # stem) took the slash test's "ink crosses the stem on both sides" alone, and that test reads the DETECTOR BOX's ink -- here a box
    # wider than one head, whose ledger-line stubs cross the stem (Litolff p2 `glyph/2/1/0/11/2`, a half Sean judged, written a quarter).
    # The head this branch reads is the trimmed one, lines and ledgers out, ONE head and hollow. But a slash's own ink can read as one
    # hollow head too (Sean's 2.159 tile 4, Brahms `glyph/16/1/10/0/7` "trem slashes": own ink 1.53 x 1.17 sp, slit 0.21), and its slash
    # signal is the half's to a degree (8.8 vs 8.7 degrees, both crossing the stem). The boundary, both sides judged: the slash STANDS ON
    # the stem's shaft, away from both ends (`position_ok`); the half's ledgered box does not. So what stands against the head is a slash
    # the stem's own stroke reader READ (`read_by` stem_slash), all three slash tests (`would_fire`), or ink that crosses the stem AND
    # stands on its shaft -- never the crossing alone.
    sig = ((refusal.detail or {}).get("tremolo_slash_signal") or {}) if refusal is not None else {}
    if not slash_guard_own_ink_enabled():
        return not (sig.get("crossing_ok") or sig.get("read_by") == "stem_slash")
    return not (sig.get("would_fire") or sig.get("read_by") == "stem_slash"
                or (sig.get("crossing_ok") and sig.get("position_ok")))


def _head_reads_disagree(ev: Evidence, hi: Optional[Dict[str, Any]], head_first: Optional[Dict[str, Any]],
                         refused: bool, refusal=None) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.341 (`OMR_HOLLOW_HEAD_WINS`): a head-sized box where the two readings of ONE head disagree -- 2.148 read the
    detector BOX's middle rows black or between (fill black / None), while the head's OWN trimmed ink (`Q.HEAD_INK`, one head, the
    2.159 / 2.327 guards holding) reads hollow. CAUSE (FINDINGS why-red-bars 2.341): on Litolff the detector box sits on the head's
    upper rim (the ink's centre 0.1-0.4 sp below the box's), so the box's middle rows miss a half's slit, which runs diagonally
    through the head's lower half -- on the page raster as on the cell raster (box share 0.00 on 12 of 12 halves looked at). The
    box read answers for ink it never covered. Neither read is sure: the own-ink read also finds "openings" that are the paper
    between a black head and a beam, a line or a fused head (9 of 12 such heads looked at carry a beam). So this never decides:
    the caller NARROWS quarter-or-half (blue) where nothing stands on the stem. None where the reads agree or the guards fail."""
    if hi is None or hi.get("value") != "hollow" or refused or head_first is None:
        return None
    if head_first.get("fill") == "hollow" or head_first.get("not_head_sized"):
        return None
    if not _own_ink_hollow_guards_hold(ev, refusal):
        return None
    return {"box_fill": head_first.get("fill"), "box_rows_share": head_first.get("rows_share"),
            "own_ink": "hollow", "own_slit": hi.get("slit"), "own_extent_sp": hi.get("extent_sp"), "head_ink_row": hi.get("row")}


#: ROADMAP 2.400 (`OMR_WHITE_INSIDE_THE_HEAD`, default ON). STAGED ADJUDICATE. THE RULE, as a musician says it: a head with white paper
#: inside its oval, standing on a stem, is a half note -- held, written blue with the quarter beside it, never plain. NEVER a head the box
#: read BLACK (a READ black is never overturned, Sean 2026-10-28), never a head fused to a beam, a ledger line or a neighbouring head (the
#: paper between two fused heads is not the inside of an oval), never a head with no stem (that is a whole note's question), never white
#: that a staff line alone makes. CAUSE (lane report 2.400; the readings are the fixture `fixtures/white_inside_head_2_400.json`): the box fill's 0.18 cut is
#: the hollow population's own minimum on ONE plate (Brahms: filled <= 0.06, hollow >= 0.18, nothing between); on Litolff the detector box
#: sits on the head's upper rim, so a half's diagonal slit lands between the cuts (Litolff p5 `glyph/5/0/3/15/5`, Sean "a half note": box
#: 0.1733). The box fill, the head's own ink and the class are three readings of ONE raster, not three witnesses. WHAT SEPARATES (both
#: sides, Sean's judged marks on the 20261202 records: 58 halves read hollow by their own ink, 3 black heads, all on Brahms, all fused
#: pairs or a dot's neighbour): the slit the head's OWN ink holds -- halves 0.36 and up, those 3 black heads 0.19-0.26 -- and the oval's
#: width -- halves 1.46 sp and up, the 3 black heads 1.28-1.32. A CUT-OFF MEASURED ON TWO PLATES with 3 black counter-examples: it may
#: only NARROW (GUESSED, blue), never decide.
WHITE_INSIDE_THE_HEAD_ENV = "OMR_WHITE_INSIDE_THE_HEAD"
WHITE_INSIDE_THE_HEAD_RULE = "white_inside_the_head"
WHITE_INSIDE_SLIT_MIN = 0.30
WHITE_INSIDE_WIDTH_MIN_SPACES = 1.4


def white_inside_the_head_enabled() -> bool:
    """ROADMAP 2.400, `OMR_WHITE_INSIDE_THE_HEAD`, default ON (Sean 2026-12-08; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(WHITE_INSIDE_THE_HEAD_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _white_inside_the_head(ev: Evidence, hi: Optional[Dict[str, Any]], head_first: Optional[Dict[str, Any]],
                           refused: bool, refusal=None, has_stem: bool = False) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.400: the box read of a head-sized box said NOTHING (between its two populations: neither hollow nor black) while the
    head's OWN trimmed ink (`Q.HEAD_INK`: one head, no foreign ink touching it, the 2.159 / 2.327 guards holding) holds white inside a
    head-wide oval. Returns the same record `_head_reads_disagree` does (the caller holds the note, half chosen, blue), with `rule`.
    None where the box read a black or a hollow (a READ black is never overturned), the box is not head-sized, the head has no stem of
    its own, or the white is a sliver (a staff line's gap, the paper between fused heads: a narrow or faint opening)."""
    if not has_stem or hi is None or hi.get("value") != "hollow" or refused or head_first is None:
        return None
    if head_first.get("fill") is not None or head_first.get("not_head_sized"):
        return None
    if not _own_ink_hollow_guards_hold(ev, refusal):
        return None
    rows = ev.rows(Q.HEAD_INK)
    detail = (rows[-1].detail or {}) if rows else {}
    ext = hi.get("extent_sp")
    if hi.get("slit") is None or float(hi["slit"]) < WHITE_INSIDE_SLIT_MIN or detail.get("foreign_share"):
        return None
    if not ext or float(ext[0]) < WHITE_INSIDE_WIDTH_MIN_SPACES:
        return None
    return {"box_fill": None, "box_rows_share": head_first.get("rows_share"), "own_ink": "hollow", "own_slit": hi.get("slit"),
            "own_extent_sp": ext, "head_ink_row": hi.get("row"), "has_stem": True, "rule": WHITE_INSIDE_THE_HEAD_RULE}


#: ROADMAP 2.418 (`OMR_HOLLOW_HEAD_NEVER_A_QUARTER`, default ON, Sean 2026-12-10 "Land both on"). STAGED ADJUDICATE. THE RULE, as a musician says it: a head with white
#: paper inside its oval, standing on a stem, is a half note -- never a plain quarter. NEVER a head with a beam or a flag read on its stem
#: (that says black, 2.43), never a head with no stem, never a slit as thin as the paper between two fused heads, never a head whose box
#: and own ink both say hollow but whose stem is joined only later (see below: that is joined here by ink, as 2.375 does, never by box).
#: CAUSE (census 2.403 bars 11/20/21/28 on the 20261208-night record; the readings are `fixtures/hollow_head_never_a_quarter_2_418.json`):
#: (a) the box read BLACK on a head whose own ink holds a slit -- on Litolff the detector box stands on the head's upper rim (it covers
#: 0.6-0.9 of the head's own ink height) and a half's slit runs through the lower half; 2.400 left a READ black alone (Sean 2026-10-28), but
#: Sean judged two halves the box read black (Litolff 4/0/1/5/5, 8/0/1/2/1: own-ink slit 0.50 and 0.60) and four blacks whose own ink
#: reads hollow have slit 0.21-0.33 (the fourth, 2/1/10/0/14, slit 0.62, carries a beam: the rule never reaches it) -- so a slit of
#: 0.45 and up on a head-wide oval narrows, written GUESSED (blue, half chosen, the quarter beside it), never decides. A CUT-OFF MEASURED
#: ON ONE PLATE, two halves against four blacks: it may only narrow. (b) the box and the own ink BOTH read hollow, the head's stem is
#: joined by ink (`stem_by_head_ink`, 2.375) AFTER the duration is decided, so the duration saw no stem and wrote the class's quarter
#: (Litolff p8 `glyph/8/1/7/2/0`): the stem the ink joins is the head's stem here too.
HOLLOW_HEAD_NEVER_A_QUARTER_ENV = "OMR_HOLLOW_HEAD_NEVER_A_QUARTER"
HOLLOW_HEAD_NEVER_A_QUARTER_RULE = "hollow_head_never_a_quarter"
HOLLOW_NEVER_QUARTER_SLIT_MIN = 0.45
HOLLOW_NEVER_QUARTER_WIDTH_MIN_SPACES = 1.5


def hollow_head_never_a_quarter_enabled() -> bool:
    """ROADMAP 2.418, `OMR_HOLLOW_HEAD_NEVER_A_QUARTER`, default ON (Sean 2026-12-10 "Land both on"; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(HOLLOW_HEAD_NEVER_A_QUARTER_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _slit_in_a_head_wide_oval(ev: Evidence, hi: Dict[str, Any]) -> bool:
    """2.418: the head's own trimmed ink holds a slit of `HOLLOW_NEVER_QUARTER_SLIT_MIN` and up in an oval `HOLLOW_NEVER_QUARTER_WIDTH_MIN_SPACES`
    wide, with no foreign ink touching it (a thin slit is the paper between fused heads; an oval narrower than a head is no head's)."""
    rows = ev.rows(Q.HEAD_INK)
    detail = (rows[-1].detail or {}) if rows else {}
    ext = hi.get("extent_sp")
    if hi.get("slit") is None or float(hi["slit"]) < HOLLOW_NEVER_QUARTER_SLIT_MIN or detail.get("foreign_share"):
        return False
    return bool(ext) and float(ext[0]) >= HOLLOW_NEVER_QUARTER_WIDTH_MIN_SPACES


def _hollow_head_never_a_quarter(ev: Evidence, hi: Optional[Dict[str, Any]], head_first: Optional[Dict[str, Any]],
                                 refused: bool, refusal=None, has_stem: bool = False) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.418 (a): the box read this head BLACK (a head-sized box on the head's upper rim) while the head's OWN trimmed ink -- one
    head, no foreign ink, the 2.159 / 2.327 guards holding -- holds a slit of 0.45 and up in a head-wide oval, on a stem of its own.
    Returns `_white_inside_the_head`'s record with `half_chosen` (the caller holds the note, half chosen, blue, the quarter beside it).
    None where the box read hollow or nothing, the box is not head-sized, there is no stem, or the white is a thin slit or a narrow oval."""
    if not has_stem or hi is None or hi.get("value") != "hollow" or refused or head_first is None:
        return None
    if head_first.get("fill") != "black" or head_first.get("not_head_sized"):
        return None
    if not _own_ink_hollow_guards_hold(ev, refusal):
        return None
    if not _slit_in_a_head_wide_oval(ev, hi):
        return None
    ext = hi.get("extent_sp")
    return {"box_fill": "black", "box_rows_share": head_first.get("rows_share"), "own_ink": "hollow", "own_slit": hi.get("slit"),
            "own_extent_sp": ext, "head_ink_row": hi.get("row"), "has_stem": True, "rule": HOLLOW_HEAD_NEVER_A_QUARTER_RULE,
            "half_chosen": True}


#: ROADMAP 2.414 (`OMR_FILLED_HEAD_NEVER_A_HALF`, default ON, Sean 2026-12-10 "Land on"; deny-list). STAGED ADJUDICATE. THE RULE, as a musician says it: a head filled with ink is
#: a quarter or shorter, never a half. Two places a black head was written a half (census 2.403, Litolff red bars 31 and 33; the night
#: record 20261208, our look, not Sean's):
#: (a) PAPER BESIDE A HEAD IS NOT ITS WHITE -- 2.70's bare-stem half reads the late centre window of the detector box; a box wider than
#: any head (a stem-end rescue box from a barline to the head, a box across two heads and the staff lines between them) puts that window on
#: paper and a black head is written a half. NEVER a head whose OWN ink reads hollow (a half in a wide box stays a half); never a box a
#: head fills. BOTH SIDES, the 20261208 Litolff record: black-class heads written a half by that window with own ink not hollow sit in
#: boxes 2.0-3.0 sp wide (31-47 px at 15.75 px/sp: 2/0/10/2/13 -- Sean 2026-11-25 "was a quarter" --, 2/0/1/4/7, 4/1/4/5/7, 5/0/2/5/5,
#: 7/0/3/7/12, 13/0/8/4/4, 15/1/2/6/3, 15/1/3/6/5, 15/1/9/6/5); Sean's judged halves' boxes reach 1.94 sp (2.220 tiles), so the cut sits
#: above them (2.351 cut at 1.9 and lost his judged 9/0/4/2/8, 1.91 sp).
#: (b) A GUESS NEVER OUTVOTES A FILLED HEAD ON ITS STEM -- a stem shared by a DECIDED filled head and a head whose hollow is only a blue
#: own-ink guess (`head_ink_hollow_over_black`): the stem's value is the filled head's. NEVER a hollow head that is DECIDED.
FILLED_HEAD_NEVER_A_HALF_ENV = "OMR_FILLED_HEAD_NEVER_A_HALF"
WIDE_BOX_PAPER_MIN_SPACES = 2.2


def filled_head_never_a_half_enabled() -> bool:
    """ROADMAP 2.414, `OMR_FILLED_HEAD_NEVER_A_HALF`, default ON (Sean 2026-12-10 "Land on"; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(FILLED_HEAD_NEVER_A_HALF_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _paper_beside_the_head(ev: Evidence, head_box, space) -> bool:
    """2.414 (a): True where the detector box is wider than any head (`WIDE_BOX_PAPER_MIN_SPACES`) and the head's own ink does not read
    hollow -- the late centre window then reads paper, not this head. False on an unknown box or space, a box no wider, or own ink hollow."""
    if head_box is None or not space or space <= 0 or head_box[2] / space < WIDE_BOX_PAPER_MIN_SPACES:
        return False
    hi = _head_ink(ev)
    return not (hi is not None and hi.get("value") == "hollow")


#: ROADMAP 2.663 rule B (`OMR_HAIR_OF_WHITE_IS_NOT_A_HALF`, default ON, landed 2026-12-25 on landing run 9). STAGED ADJUDICATE, the head's fill. THE RULE, as a musician says it: a half
#: note's head is open -- an oval of paper inside a ring. A white streak or speck in a black head is wear. Where the white in a black-classed head is
#: only a hair over what makes a head open, the head is NOT read as a half from that alone: it is quarter-or-half, written GUESSED (blue) with both
#: values as candidates and the quarter chosen (the box names a black head and the white does not plainly say otherwise). NEVER: a head is made a
#: half on a hair's margin, by either fill reader; a head whose white is plainly a hole (the head's own ink holds an opening of a half's size,
#: `WHITE_INSIDE_SLIT_MIN`) is never made black by this; never a head a beam or flag is read on (that says black already, 2.43); never a box the
#: detector classed half or whole (its class, not its white, made it hollow). CAUSE (2.660 study, holdouts 3, 9, 22; Litolff full size, worn plate):
#: the first fill reader's `rows_share >= 0.18` settled a half on a stem by 0.0006-0.055, before any beam or flag was read; the black stem-mate was
#: then overwritten from it (10, 23). A CUT-OFF MEASURED ON OUR PLATES (black-classed heads read hollow by under 0.06: 3 wrong, 0 right; on the
#: second reader, black-classed heads hollow by under 0.06: the same holdouts, no right half), so it only NARROWS (written blue), never decides
#: (CLAUDE.md 4.7; DECISIONS 2026-10-28: a black head the fill reader READ is never overturned). Values: both margins are read from the head's own ink
#: (`Q.NOTEHEAD_INK` interior white; `Q.HEAD_INK`'s trimmed head).
HAIR_OF_WHITE_ENV = "OMR_HAIR_OF_WHITE_IS_NOT_A_HALF"
HAIR_OF_WHITE_RULE = "hair_of_white_is_not_a_half"
HAIR_OF_WHITE_MARGIN_MAX = 0.06      # over the first reader's cut (`HEAD_INTERIOR_WHITE_HOLLOW_MIN`), and the second reader's own margin


def hair_of_white_enabled() -> bool:
    """`OMR_HAIR_OF_WHITE_IS_NOT_A_HALF` (ROADMAP 2.663 rule B), default ON, landed 2026-12-25 (landing run 9): ON unless set to 0, false, no or off; unset and empty are ON. ADJUDICATE only."""
    return os.environ.get(HAIR_OF_WHITE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _plainly_a_hole(hi: Optional[Dict[str, Any]]) -> bool:
    """2.663 rule B's never: the head's own trimmed ink reads hollow with an opening of a half's size (2.400's own bound) -- the white is a hole."""
    return bool(hi is not None and hi.get("value") == "hollow" and hi.get("slit") is not None and float(hi["slit"]) >= WHITE_INSIDE_SLIT_MIN)


def white_is_a_hair(head_first: Optional[Dict[str, Any]], hi: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """PURE. 2.663 rule B: `{"reader", "margin", ...}` where the head's hollow reading rests on a hair of white -- the first reader's hollow
    (`head_first`, 2.148's own read, not a located or bridged box) by under `HAIR_OF_WHITE_MARGIN_MAX` over its cut, or, where the first reader read
    nothing, the second reader's (`hi`, `Q.HEAD_INK`) hollow by under the same margin -- and the white is not plainly a hole. None otherwise."""
    if _plainly_a_hole(hi):
        return None
    if head_first is not None and head_first.get("fill") == "hollow" and not head_first.get("not_head_sized") \
            and not head_first.get("head_ink_hollow") and head_first.get("margin") is not None \
            and float(head_first["margin"]) < HAIR_OF_WHITE_MARGIN_MAX:
        return {"reader": "first", "margin": head_first.get("margin"), "rows_share": head_first.get("rows_share"),
                "own_ink": (hi or {}).get("value"), "own_margin": (hi or {}).get("margin"), "own_slit": (hi or {}).get("slit")}
    if hi is not None and hi.get("value") == "hollow" and hi.get("margin") is not None and float(hi["margin"]) < HAIR_OF_WHITE_MARGIN_MAX \
            and (head_first is None or head_first.get("fill") != "black"):
        return {"reader": "second", "margin": hi.get("margin"), "own_slit": hi.get("slit"),
                "first_fill": (head_first or {}).get("fill"), "first_margin": (head_first or {}).get("margin")}
    return None


#: ROADMAP 2.663 rule H (`OMR_HOOK_COUNT_ALONE_IS_GUESSED`, default OFF). STAGED ADJUDICATE, the flag. THE RULE, as a musician says it: a flag's hooks
#: counted off the ink at the stem's tip where the detector drew no flag box are a reading below the bar for plain -- the count is written as it
#: is, GUESSED (blue), with the reading one hook fewer beside it. NEVER changes a value; never where a flag box read the flag (its count is then the
#: box's or the box's tie broken by the hooks). CAUSE (2.660 study, group D): the hook count with no flag box is right 21 of 23 on his truth pages
#: (Litolff carried, Brahms) -- a slur or tie starting at the stem's end is counted as a hook (holdouts 30, 40). The value is the ink's count.
HOOK_COUNT_ALONE_ENV = "OMR_HOOK_COUNT_ALONE_IS_GUESSED"
HOOK_COUNT_ALONE_RULE = "hook_count_alone_is_guessed"


def hook_count_alone_enabled() -> bool:
    """`OMR_HOOK_COUNT_ALONE_IS_GUESSED` (ROADMAP 2.663 rule H), default OFF (allow-list: 1/true/yes/on). ADJUDICATE only."""
    return os.environ.get(HOOK_COUNT_ALONE_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def hook_count_alone_guess(value: Dict[str, Any], fewer_written: Optional[float], fewer_beats: Optional[float]) -> Dict[str, Any]:
    """PURE. 2.663 rule H: the blue guess a counted hook carries -- `value` chosen, the reading one hook fewer beside it (none below no hooks)."""
    plain = {k: value[k] for k in ("beats", "written", "dots", "beam_levels")}
    cands = [dict(plain, support=2.0)]
    if fewer_written is not None:
        cands.append(dict(beats=fewer_beats, written=fewer_written, dots=plain["dots"], beam_levels=int(plain["beam_levels"]) - 1, support=1.0))
    return {"rule": HOOK_COUNT_ALONE_RULE, "chosen": plain, "marks_blue": True, "files_under": str(Q.DURATION), "candidates": cands}


HOLLOW_HEAD_WINS_ENV = "OMR_HOLLOW_HEAD_WINS"
HEAD_READS_DISAGREE_RULE = "head_reads_disagree"


def hollow_head_wins_enabled() -> bool:
    """ROADMAP 2.341, `OMR_HOLLOW_HEAD_WINS`, default OFF (allow-list 1/true/yes/on)."""
    return os.environ.get(HOLLOW_HEAD_WINS_ENV, "").strip().lower() in ("1", "true", "yes", "on")


STEM_TIP_FLAG_WHEN_DECLINED_ENV = "OMR_STEM_TIP_FLAG_WHEN_DECLINED"


def stem_tip_flag_when_declined_enabled() -> bool:
    """ROADMAP 2.341, `OMR_STEM_TIP_FLAG_WHEN_DECLINED`, default ON (Sean 2026-11-23); off with 0/false/no/off."""
    return os.environ.get(STEM_TIP_FLAG_WHEN_DECLINED_ENV, "1").strip().lower() not in ("0", "false", "no", "off")


SLASH_GUARD_OWN_INK_ENV = "OMR_SLASH_GUARD_OWN_INK"


def slash_guard_own_ink_enabled() -> bool:
    """ROADMAP 2.327, `OMR_SLASH_GUARD_OWN_INK`, ON by default since 2026-11-20 (Sean: "Yes all half notes"; deny-list: 0/false/no/off turns it
    off). ON: the 2.220 branch's slash guard no longer reads the slash test's box-measured "crosses the stem" alone."""
    return os.environ.get(SLASH_GUARD_OWN_INK_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _value_at(value: Dict[str, Any], head_written: float, support: float) -> Dict[str, Any]:
    """The same note at another HEAD value (level 0, the same dots, the same tuplet scale), as an export candidate row."""
    dots = int(value.get("dots") or 0)
    written = float(value.get("written") or 0.0)
    scale = (float(value.get("beats")) / written) if written and value.get("beats") is not None else 1.0
    t = head_written * (2.0 - 0.5 ** dots)
    return {"beats": t * scale, "written": t, "dots": dots, "beam_levels": 0, "support": support}


def _with_head_ink_guess(ruling: Ruling) -> Ruling:
    """2.220 m2: a DECIDED duration the head's own ink disputes is written GUESSED (`detail.head_ink_guess`); every other ruling unchanged.
    Never changes the value (the half over an unread black is chosen at 2.148's step, before any stroke is read)."""
    import dataclasses
    v = ruling.value
    if not isinstance(v, dict) or not head_ink_consumer_enabled() or v.get("is_rest"):
        return ruling
    d = ruling.detail or {}
    if (d.get(HEAD_INK_GUESS_KEY) or {}).get("rule") in (FLAG_INK_RULE, HAIR_OF_WHITE_RULE, HOOK_COUNT_ALONE_RULE):
        return ruling         # ROADMAP 2.615: the flag read from its own ink is already written GUESSED (blue); `head_ink_not_one_head` marks nothing and must not take its place (pocket Litolff p4 4/1/3/12/5); 2.663 rules B and H likewise carry their own guess
    if (d.get(BEAM_KEEPS_HEAD_BLACK_KEY) or {}).get("acted") and ruling.reason == BEAM_KEEPS_HEAD_BLACK_REASON:
        return ruling         # ROADMAP 2.634: the beam joined to its stem kept the head black; the hollow fill reading it overrode is on the detail
    hi, hf = d.get("head_ink"), d.get("head_fill_first") or {}
    written, dots = float(v.get("written") or 0.0), int(v.get("dots") or 0)
    head_w = written / (2.0 - 0.5 ** dots) if written else None
    plain = {k: v[k] for k in ("beats", "written", "dots", "beam_levels") if k in v}
    rule = cands = None
    if hf.get("head_ink_hollow"):
        rule = HEAD_INK_RULE_HOLLOW
        if head_w == 2.0:
            cands = [dict(plain, support=2.0), _value_at(v, 1.0, 1.0)]
        else:                                   # no stem of its own: the black value stands, the half beside it (never a whole)
            cands = [dict(plain, support=1.0), _value_at(v, 2.0, 1.0)]
    elif ((d.get("twin_fill_from_ink") or {}).get("fill") == "hollow"
          and (d.get("twin_fill_from_ink") or {}).get("own_first_read") != "hollow"):
        # ROADMAP 2.450: a black-classed box read hollow only because the head's trimmed ink reads hollow (2.148 read nothing on it):
        # the same single witness as 2.220's own hollow guess, so written GUESSED the same way -- never promoted to plain by the twin.
        # Where 2.148 itself read the box hollow, main already writes it a plain half; so does this.
        rule = TWIN_FILL_RULE
        cands = [dict(plain, support=1.0), _value_at(v, 1.0, 1.0)] if head_w is not None and head_w >= 2.0 else None
        if cands is None:
            return ruling
    elif hi is not None and hi.get("why") == ABSTAIN.NOT_ONE_HEAD:
        rule, cands = HEAD_INK_RULE_NOT_ONE_HEAD, [dict(plain, support=1.0), {"value": "not_one_head", "support": 1.0}]
    if rule is None:
        return ruling
    g = {"rule": rule, "candidates": cands, "chosen": plain, "head_ink": hi,
         "files_under": str(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD if rule == HEAD_INK_RULE_NOT_ONE_HEAD else Q.DURATION),
         "marks_blue": rule != HEAD_INK_RULE_NOT_ONE_HEAD}
    return dataclasses.replace(ruling, detail={**d, HEAD_INK_GUESS_KEY: g})


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.359 -- a dot the detector never boxed (flag `OMR_MISSED_DOT_TWO_WITNESSES`, default ON)
# ─────────────────────────────────────────────────────────────────────────────
#: The rule, as a musician says it: where a small round mark stands just right of a note, in that note's own space, as ink of its
#: own (not joined to the head, a ledger line, a stem or anything else) and nothing else has read it, the note may be dotted. This
#: ADJUDICATE step only says so: a note read plain beside such a mark is held between its two values (NARROWED {plain, dotted});
#: the bar alone never chooses -- INFER `missed_dot_fills_bar` writes the dot, GUESSED (blue), only where the rest of the bar is
#: read and is short by exactly the dots of the marked notes (two witnesses: the ink, the bar). NEVER: a dot from the mark alone, a
#: mark joined to other ink, a mark a detector box or a claim already reads, a mark over or under another notehead (a staccato), a mark two
#: heads could own. THE SEPARATION IS A CONVENTION (docs/page-facts.md "A dot does not touch its note", Sean 2026-11-26: "I can't
#: think of a time where it would. It would become very hard to distinguish from the note if it touched it."): a dot is ink of its
#: own; ink that is one piece with the head or its ledger line is part of the note, never its dot. Tested on the page's own ink
#: components (`Q.PAGE_STROKE` detail `component`: the page raster, staff lines erased), never on stroke-map pieces (the map files
#: joined ledger ink as separate blobs). A real dot fused to its head by a print flaw (a rarity) is refused `dot_touches_its_note`:
#: it stays unread and its bar red, never guessed. The look window and size are where-to-look numbers, measured below.
#: ROUND 2 (Sean, 2026-11-26, on the Litolff p4 mark glyph/4/0/6/14/1: "Those dots are Stacatto markings and belong to the note
#: underneath it"). WHAT THE MARK IS: a staccato dot stands directly above or below the notehead it belongs to, and belongs to that
#: note; a lengthening dot stands just right of its notehead, in that note's own space, as ink of its own. NEVER: a mark that stands
#: over or under ANOTHER notehead taken as the dot of the note on its left (refused `over_another_head`: it stays unread, its bar red,
#: never guessed). Whether the mark touches a staff line says nothing and is not asked (Sean: "I don't think this is reliable").
MISSED_DOT_ENV = "OMR_MISSED_DOT_TWO_WITNESSES"
MISSED_DOT_REASON = "dot_ink_no_box"
#: Where to look (the head's BOX is only where to look; the mark's own ink decides). Measured on the 2,156 boxed dots bound to
#: their head on the 8 Brahms sample pages (20261123-night): gap from the head box p1 0.14 / p99 0.73 sp; Sean's 22 unboxed dots
#: 0.24..0.49. The mark's size: bound dots width p1 0.36 / p99 0.64, height 0.29 / 0.70; Sean's unboxed dots up to 0.76 / 0.80.
MISSED_DOT_GAP_SPACES = (0.1, 0.8)
MISSED_DOT_SIZE_SPACES = (0.3, 0.85)
#: Its own space, in staff steps from the head's own position, on the staff's lines at the mark's own x (the stroke map's local
#: steps): a note in a space keeps its dot level (bound dots p1 -0.66 / p99 +0.35; Sean's -0.21..+0.51); a note on a line has it
#: in the space above (bound p2 -1.43, median -1.02; Sean's -1.50..-0.86). A mark on the line beside a line note (a ledger stub)
#: or a step off a space note is outside both.
MISSED_DOT_SPACE_STEPS = 0.6
#: Over or under another notehead (a where-to-look number, measured on marks): the mark's centre is inside that head's column and the
#: mark lies wholly above or below the head's box, no further than this from it. The Litolff staccato lies 0.30 sp from its head;
#: the nearest real lengthening dot (the 2,156 boxed dots bound to a head on the 8 Brahms sample pages, 7 stand in another read
#: head's column at all, every one below it) lies 0.95 sp from it. A box the page claims as not a notehead is not a head.
MISSED_DOT_OVER_HEAD_SPACES = 0.6
MISSED_DOT_LINE_STEPS = (-1.6, -0.4)
_MISSED_DOT_MEMO: Dict[str, Any] = {"log": None, "pages": {}}


def missed_dot_enabled() -> bool:
    """ROADMAP 2.359, default ON (unset = ON; an explicit 0/false/no/off disables)."""
    return os.environ.get(MISSED_DOT_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _missed_dot_page(log, page: int) -> Dict[str, Any]:
    """The page's unread round marks, once per page: `Q.PAGE_STROKE` blobs (GATHER, saved in the record), each with how many
    strokes share its ink component, the strokes a `Q.CLAIMED_AREA` names (and the claim rows that name them), every detector box and
    every notehead box with its staff position. ROADMAP 2.363: read through an `Evidence` of this decision's OWN spec on the page's
    subject (the page's rows are not the glyph's, so the glyph's `ev` cannot reach them; the arc binder's `_unread_head_ink` does the
    same), memoised per log and page. That frame's own reads are not this verdict's basis; the rows a ruling actually used enter
    `considered` through `ev.considered_from_another_frame` (`_with_missed_dot`): the mark's stroke row and the claim rows that
    named a mark in the dot place."""
    from ..adjudicate import Evidence as _Ev, REGISTRY
    if _MISSED_DOT_MEMO["log"] is not log:
        _MISSED_DOT_MEMO["log"], _MISSED_DOT_MEMO["pages"] = log, {}
    memo = _MISSED_DOT_MEMO["pages"]
    if page in memo:
        return memo[page]
    psub = Subject(Kind.PAGE, page=page)
    pev = _Ev(log, psub, REGISTRY[Q.DURATION])
    strokes, comp = [], Counter()
    for r in pev.rows(Q.PAGE_STROKE, subject=psub):
        d = dict(r.detail or {})
        comp[d.get("component")] += 1
        if r.value == "blob":
            strokes.append((r.id, d))
    claimed, claim_rows = set(), {}
    for r in pev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
        for o in (r.detail or {}).get("page_strokes") or ():
            n = int(o[0] if isinstance(o, (list, tuple)) else o)
            claimed.add(n)
            claim_rows.setdefault(n, []).append(r.id)
    boxes, heads, box_classes = [], [], []
    for r in pev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
        b = (r.detail or {}).get("bbox_page_px")
        cls = r.value[0] if isinstance(r.value, (list, tuple)) and r.value else r.value
        if not b or len(b) != 4 or str(cls) == "staff":
            continue
        boxes.append(tuple(float(v) for v in b))
        box_classes.append(str(cls))        # ROADMAP 2.437: what each box is (a spanning outline reads no dot under it)
        if (r.detail or {}).get("category") == "notehead":
            pos = pev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=r.subject)
            if pos:
                heads.append((r.subject.to_key(), tuple(float(v) for v in b), float(pos[-1].value), [r.subject.system, r.subject.staff]))
    memo[page] = {"strokes": strokes, "comp": comp, "claimed": claimed, "claim_rows": claim_rows, "boxes": boxes, "heads": heads,
                  "box_classes": box_classes}
    return memo[page]


def _in_dot_place(head_box, head_step: float, staff, d: Dict[str, Any]) -> bool:
    """Is this mark in the dot place of a head at `head_box` / `head_step` on `staff` (module comment above)?"""
    b = d.get("bbox_page_px")
    sp = float(d.get("staff_space_local_px") or 0.0)
    steps = d.get("end_steps_from_top")
    if not b or sp <= 0 or not steps or list(d.get("staff") or ()) != list(staff):
        return False
    gap = (b[0] - head_box[2]) / sp
    if not (MISSED_DOT_GAP_SPACES[0] <= gap <= MISSED_DOT_GAP_SPACES[1]):
        return False
    dstep = sum(float(s) for s in steps) / len(steps) - head_step
    if abs(head_step - 2 * round(head_step / 2.0)) < 0.5:          # a note on a line: the space above
        return MISSED_DOT_LINE_STEPS[0] <= dstep <= MISSED_DOT_LINE_STEPS[1]
    return abs(dstep) <= MISSED_DOT_SPACE_STEPS


def _stands_over_another_head(log, page, me: str, hb, staff, b, sp: float) -> bool:
    """Does this mark stand directly above or below some OTHER read notehead on its staff (ROUND 2, module comment above)? Its centre
    is inside that head's column and it lies wholly above or below the head's box within `MISSED_DOT_OVER_HEAD_SPACES`."""
    from ..head_extent import refused_as_head
    cx = (b[0] + b[2]) / 2.0
    for key, ob, _ostep, ostaff in page["heads"]:
        if key == me or list(ostaff) != list(staff) or _box_overlap_share(ob, hb) > 0.5:
            continue
        if not (ob[0] <= cx <= ob[2]):
            continue
        gap = max(ob[1] - b[3], b[1] - ob[3])      # > 0 only where the mark is wholly above or below the box
        if not (0.0 < gap <= MISSED_DOT_OVER_HEAD_SPACES * sp):
            continue
        if refused_as_head(log, Subject.from_key(key)):
            continue
        return True
    return False


def missed_dot_mark(log, glyph: Subject) -> Tuple[Optional[str], Optional[Dict[str, Any]]]:
    """`(row id, facts)` of the one unread round mark standing in this head's dot place as ink of its own, else `(None, why)`."""
    me = glyph.to_key()
    page = _missed_dot_page(log, glyph.page)
    mine = [h for h in page["heads"] if h[0] == me]
    if not mine:
        return None, {"why": "no_head_position"}
    _, hb, hstep, staff = mine[0]
    found, near, claims = [], [], []
    for rid, d in page["strokes"]:
        if not _in_dot_place(hb, hstep, staff, d):
            continue
        b = d["bbox_page_px"]
        sp = float(d["staff_space_local_px"])
        w, h = (b[2] - b[0]) / sp, (b[3] - b[1]) / sp
        lo, hi = MISSED_DOT_SIZE_SPACES
        why = None
        if not (lo <= w <= hi and lo <= h <= hi):
            why = "not_dot_sized"
        elif page["comp"].get(d.get("component")) != 1:
            why = "dot_touches_its_note"     # page-facts "A dot does not touch its note": joined ink is the note's, never its dot
        elif int(d.get("ordinal", -1)) in page["claimed"]:
            why = "claimed"
            claims.extend(c for c in page["claim_rows"].get(int(d["ordinal"]), ()) if c not in claims)    # the rows that decided it
        else:
            cx, cy = (b[0] + b[2]) / 2.0, (b[1] + b[3]) / 2.0
            # ROADMAP 2.437 (`OMR_DOT_JOINS_BY_INK`, default ON): a slur, tie, beam or hairpin box is the outline of its line, not ink it
            # reads; the page claim (`claimed`, above) already says which strokes that line owns.
            by_ink = _aug_join.dot_joins_by_ink_enabled()
            if any(bb[0] - 1 <= cx <= bb[2] + 1 and bb[1] - 1 <= cy <= bb[3] + 1
                   for bb, bc in zip(page["boxes"], page.get("box_classes") or [""] * len(page["boxes"]))
                   if not (by_ink and _aug_join.is_spanning_class(bc))):
                why = "read_by_a_box"
            else:
                for key, ob, ostep, ostaff in page["heads"]:
                    if key == me or _box_overlap_share(ob, hb) > 0.5:
                        continue        # this head, or a twin box over its ink
                    if _in_dot_place(ob, ostep, ostaff, d):
                        why = "another_head_could_own_it"
                        break
                if why is None and _stands_over_another_head(log, page, me, hb, staff, b, sp):
                    why = "over_another_head"      # a staccato of that note, never the dot of the note on its left
        if why:
            near.append(why)
        else:
            found.append((rid, {"blob": [round(float(v), 1) for v in b], "w_spaces": round(w, 2), "h_spaces": round(h, 2),
                                "gap_spaces": round((b[0] - hb[2]) / sp, 2)}))
    if len(found) != 1:
        return None, {"why": "two_marks" if found else (near[0] if near else "no_mark"), "near": near, "claim_rows": claims}
    return found[0][0], {**found[0][1], "claim_rows": claims}


def _box_overlap_share(a, b) -> float:
    w = min(a[2], b[2]) - max(a[0], b[0])
    h = min(a[3], b[3]) - max(a[1], b[1])
    if w <= 0 or h <= 0:
        return 0.0
    small = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
    return (w * h) / small if small > 0 else 0.0


def _with_missed_dot(ev: Evidence, ruling: Ruling) -> Ruling:
    """2.359: a head DECIDED plain, with no dot and no tuplet, beside an unread round mark of its own ink in its dot place, is held
    between its two values: NARROWED {plain, dotted}, plain first. Every other ruling unchanged (flag OFF: all unchanged)."""
    v = ruling.value
    if not missed_dot_enabled() or not isinstance(v, dict) or ruling.candidates or v.get("is_rest"):
        return ruling
    if int(v.get("dots") or 0) or v.get("written") is None or v.get("beats") is None \
            or abs(float(v["beats"]) - float(v["written"])) > 1e-9:
        return ruling
    rid, facts = missed_dot_mark(ev.log, ev.subject)
    claims = list((facts or {}).get("claim_rows") or ())
    facts = {k: x for k, x in (facts or {}).items() if k != "claim_rows"}
    ev.considered_from_another_frame(claims + ([rid] if rid else []))      # ROADMAP 2.363: the rows this ruling stood on, never the page
    if rid is None:
        return ruling
    plain = dict(v)
    dotted = {**v, "beats": float(v["beats"]) * 1.5, "written": float(v["written"]) * 1.5, "dots": 1}
    return Ruling.narrow([Candidate(value=plain, support=1.0), Candidate(value=dotted, support=0.5)], "dot_ink_no_box",     # == MISSED_DOT_REASON, spelled out so `brakes` finds it
                         used=tuple(ruling.used) + (rid,),
                         **{**dict(ruling.detail or {}), "missed_dot": {**facts, "mark_row": rid, "read_plain_as": ruling.reason}})


def _missed_dot_marks(fn):
    """2.359: `adjudicate_duration`'s ruling, then `_with_missed_dot` (flag OFF: the ruling unchanged). `functools.wraps`."""
    import functools

    @functools.wraps(fn)
    def wrapped(ev: Evidence) -> Ruling:
        return _with_missed_dot(ev, fn(ev))
    return wrapped


#: ROADMAP 2.381 (flag `OMR_UNSEEN_STEM_IS_A_GUESS`, default ON since 2026-12-02). STAGED ADJUDICATE. THE RULE, as a musician says it: a filled head's length is
#: read off its stem -- the flags or beams on it; where no stem was seen at all, the length was not read, so the note is written as a GUESS (blue),
#: never plain. CAUSE (lane 2.381 step 0): the one beam count reads a head it finds no stem for as STEMLESS (zero beams), and `adjudicate_duration`
#: then DECIDES a quarter from it (CLAUDE section 4; rule 8: cannot tell is never an answer). On the 23 pages of Sean's chord-value sheets 116 kept
#: heads are written so; in a seeded 24 (our look) 2 are eighths (a chord with a flag, a beamed group), about 8 are no note at all (rest pieces,
#: letters, a slur) and the rest quarters or halves whose stem the count never saw (a stem the cell crop cut, one an accidental claimed, ...).
#: NEVER: a value changed (only its colour: the quarter stays the chosen candidate, an eighth beside it); a head with a flag or a beam read, or a
#: stem found by either reader, touched; a value other than a filled head's quarter (with its dots) touched.
UNSEEN_STEM_GUESS_ENV = "OMR_UNSEEN_STEM_IS_A_GUESS"
UNSEEN_STEM_RULE = "length_read_without_a_stem"


def unseen_stem_guess_enabled() -> bool:
    """ROADMAP 2.381, `OMR_UNSEEN_STEM_IS_A_GUESS`, default ON since 2026-12-02 (`0`/false/no/off switches it off)."""
    return os.environ.get(UNSEEN_STEM_GUESS_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _with_unseen_stem_guess(ruling: Ruling) -> Ruling:
    """2.381: a DECIDED black-head value read where the one beam count saw NO stem (`stemless`) and nothing else spoke (no flag, no beam, no stem
    the finder joined) is written GUESSED -- the value unchanged, an eighth beside it (`detail.head_ink_guess`, the channel EXPORT already draws
    blue). Every other ruling unchanged."""
    import dataclasses
    v = ruling.value
    if not unseen_stem_guess_enabled() or not isinstance(v, dict) or v.get("is_rest"):
        return ruling
    d = ruling.detail or {}
    ob = d.get("one_beam_count") or {}
    prior = d.get(HEAD_INK_GUESS_KEY)
    if (not ob.get("stemless") or (prior and prior.get("marks_blue", True)) or d.get("flags_attached") or d.get("flag_levels")
            or d.get("stems_attached") or int(v.get("beam_levels") or 0)):
        return ruling
    written, dots = float(v.get("written") or 0.0), int(v.get("dots") or 0)
    if not written or abs(written / (2.0 - 0.5 ** dots) - 1.0) > 1e-9:
        return ruling                                   # a filled head read a quarter (with its dots) only
    plain = {k: v[k] for k in ("beats", "written", "dots", "beam_levels") if k in v}
    eighth = _value_at(v, 0.5, 1.0)
    eighth["beam_levels"] = 1
    g = {"rule": UNSEEN_STEM_RULE, "candidates": [dict(plain, support=1.0), eighth], "chosen": plain, "head_ink": None,
         "files_under": str(Q.DURATION), "marks_blue": True}
    # a guess that marks nothing (2.220 m2 `head_ink_not_one_head`, Sean 2026-10-28) stays on the record beside this one, under its own key
    return dataclasses.replace(ruling, detail={**d, HEAD_INK_GUESS_KEY: g, **({"head_ink_guess_unmarked": prior} if prior else {})})


#: ROADMAP 2.399 (flag `OMR_NO_STEM_SEEN_IS_NOT_READ`, default ON). STAGED, written by EXPORT (`export.no_stem_guess_of`); the pure rule lives here. THE RULE, as a
#: musician says it: a black head whose stem could not be found has no length read off a stem, so a quarter written for it is a guess (blue, the eighth
#: beside it), never plain. CAUSE (lane 2.399, Litolff 20261202-night record, Sean's tile glyph/8/1/1/0/5, "an eighth note from a lower staff", written a
#: plain READ quarter): 2.381's `_with_unseen_stem_guess` asks the ONE BEAM COUNT whether it saw no stem (`stemless`); the count had seen a stroke beside
#: this head (a stem standing near it, a stub, another note's), so it was not stemless, while the stem reader (`head_stem`) abstained
#: (`stem_ink_only_near_the_head`, `stem_ink_two_stems`) and no stem was attached. Two readers of one question (is there a stem on this head?) and the
#: guess listened to the one that did not abstain. It is applied at EXPORT because the stem reader's verdict is filed AFTER the duration (`adjudicate.ORDER`;
#: asking it from inside `adjudicate_duration` reads the duration's own verdict, an undeclared read): the stage where both facts exist (CLAUDE section 6).
#: NEVER: a value changed (only its colour; the quarter stays the chosen candidate); a whole note, a hollow head or a head whose own ink reads hollow
#: touched (a whole note has no stem); a head the stem reader DID find a stem for, a flag or a beam read, an eighth read off its flag, a rest, a note
#: that is another staff's (ownership is `glyph_owner` / `far_head_owner_ledger`, not this rule) touched; the note never deleted and never made red.
NO_STEM_SEEN_ENV = "OMR_NO_STEM_SEEN_IS_NOT_READ"
NO_STEM_SEEN_RULE = "length_of_a_black_head_with_no_stem_found"
#: the stem reader's abstentions that mean "no stem was found for this head" (not "no head": `no_evidence`)
_NO_STEM_FOUND_REASONS = ("no_stem", "page_no_stem", "page_stem_ambiguous", "stem_ink_only_near_the_head", "stem_ink_two_stems")


def no_stem_seen_enabled() -> bool:
    """ROADMAP 2.399, `OMR_NO_STEM_SEEN_IS_NOT_READ`, default ON (Sean 2026-12-08; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(NO_STEM_SEEN_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def no_stem_found_guess(duration: Optional[Dict[str, Any]], head_stem: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """2.399: the guess a STANDING duration verdict carries when it is a DECIDED quarter (with its dots) of a BLACK head, with no flag, no beam and no stem
    attached by the duration's own join, AND the stem reader's verdict is an abstention that says no stem was found (`_NO_STEM_FOUND_REASONS`). The value
    is unchanged, an eighth beside it. None otherwise (and with the flag OFF). `duration` / `head_stem` are verdicts as mappings (`outcome`, `value`,
    `reason`, `decider`, `detail`)."""
    if not no_stem_seen_enabled() or not duration or not head_stem:
        return None
    v = duration.get("value")
    if duration.get("outcome") != "decided" or not isinstance(v, dict) or v.get("is_rest") or duration.get("supersedes"):
        return None
    if head_stem.get("outcome") != "abstained" or head_stem.get("reason") not in _NO_STEM_FOUND_REASONS:
        return None                                     # a stem was found (or the reader was silent): not this rule's
    d = duration.get("detail") or {}
    prior = d.get(HEAD_INK_GUESS_KEY)
    cls = str(d.get("head") or "")
    fill = (d.get("head_fill_first") or {}).get("fill")
    ink = (d.get("head_ink") or {}).get("value")
    if (d.get("stems_attached") or d.get("flags_attached") or d.get("flag_levels") or int(v.get("beam_levels") or 0)
            or (prior and prior.get("marks_blue", prior.get("rule") != HEAD_INK_RULE_NOT_ONE_HEAD))     # as EXPORT reads it
            or "Black" not in cls or d.get("head_is_open") or fill == "hollow" or ink == "hollow"):
        return None
    written, dots = float(v.get("written") or 0.0), int(v.get("dots") or 0)
    if not written or abs(written / (2.0 - 0.5 ** dots) - 1.0) > 1e-9:
        return None                                     # a filled head read a quarter (with its dots) only
    plain = {k: v[k] for k in ("beats", "written", "dots", "beam_levels") if k in v}
    eighth = _value_at(v, 0.5, 1.0)
    eighth["beam_levels"] = 1
    return {"rule": NO_STEM_SEEN_RULE, "candidates": [dict(plain, support=1.0), eighth], "chosen": plain}


def _head_ink_marks(fn):
    """2.220 m2: `adjudicate_duration`'s ruling, then `_with_head_ink_guess` (flag OFF: the ruling unchanged); 2.381 `_with_unseen_stem_guess`
    (flag OFF: unchanged). `functools.wraps`, so the wiring / inventory checks read the decision's own source."""
    import functools

    @functools.wraps(fn)
    def wrapped(ev: Evidence) -> Ruling:
        return _with_unseen_stem_guess(_with_head_ink_guess(fn(ev)))
    return wrapped


def _head_is_open(base: Optional[float], ev: Evidence) -> bool:
    """Is THIS glyph's own notehead OPEN (hollow)? ROADMAP 2.43, DECISIONS
    2026-09-30 (Sean): *"Correct, open noteheads are never beamed except
    tremolo."*

    Two independent witnesses, either one enough: (a) the detector's own
    CLASS already says so -- every `_HEAD_BEATS` entry but `noteheadBlack`
    (`noteheadHalf*`, `noteheadWhole*`, `noteheadDoubleWhole*`) is drawn
    hollow and none of them is ever beamed, so `base` (the head's own beat
    value before any mark) not being the black head's own `1.0` already
    settles it; (b) a decisively hollow `Q.NOTEHEAD_INK` reading on THIS
    glyph (2.23's `_ink_reads_decisively_hollow`) settles it even where the
    detector's class reads BLACK.

    ⚠️ A TREMOLO STROKE THROUGH A HOLLOW HEAD'S STEM IS A TREMOLO, NOT A
    BEAM LEVEL (Sean, same line) -- out of scope here, named only: this
    function only answers *is the head open*, and `adjudicate_duration` is
    the one that must not let a beam-shaped reading narrow it.
    """
    if base is not None and base != _HEAD_BEATS["noteheadBlack"]:
        return True
    for row in ev.rows(Q.NOTEHEAD_INK):
        if _ink_reads_decisively_hollow(row.detail or {}):
            return True
    return False


class _PageTipRow:
    """ROADMAP 2.687 round 4: the page stem's tip reading in the shape `_stem_tip_hook_count` reads (`value`: a hook seen; `detail.hooks`)."""
    __slots__ = ("id", "value", "detail")

    def __init__(self, tc: Dict[str, Any]) -> None:
        self.id = (tc.get("rows") or [None])[0]
        self.value = tc["hooks"] > 0
        self.detail = {"hooks": int(tc["hooks"]) if tc["hooks"] > 0 else None, "hooks_min": tc["hooks"] or None, "hooks_max": tc["hooks"] or None,
                       "page_stem_tip": tc.get("kind")}
        if tc.get("kind") == "flag" and tc["hooks"] > 0 and not tc.get("runs_on"):
            # ROUND 4 (Brahms page 4, Contrabass bar 77: a flagged eighth written a blue quarter): the page read a FLAG at the decided stem's free
            # end -- a hook on the side away from the head, its hooks counted from its shape, the stem's line not running on past the end (a
            # ledger line, a word). That is what the cell's 2.18c rows call a sure flag (`why` shaped, `witness` shape); held as unsure, the
            # count read from the stem's own ink was overruled by nothing at all.
            self.detail.update(why="shaped", witness="shape")


def _page_stems(ev: Evidence):
    """ROADMAP 2.687 round 4: the head's move-2 ruling and its page stems (`note_stems.page_stems_of_head`): the head's `Q.NOTE_STEM_AT` row and the
    page's `Q.NOTE_STEM` rows of the stems it names -- the stem read once on the page from its ink."""
    if not _NST.join_enabled():
        return None, []
    got, pairs = _NST.page_stems_of_head(ev.rows(Q.NOTE_STEM_AT), ev.refusals(Q.NOTE_STEM_AT),
                                         # read off the log by the stems' numbers: only the rows THIS head stands on enter the basis
                                         ev.log.rows(Q.NOTE_STEM, ev.subject.at(Kind.PAGE)))
    used = [r.id for _j, r in pairs if r is not None]
    if used:
        ev.considered_from_another_frame(used)
    return got, pairs


def _page_stem_tips(ev: Evidence, whole: bool = False):
    """ROADMAP 2.687 round 4, change 1 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`, default ON): `note_stems.tip_count` for this head, or None (switch off, no page
    row, a stem only narrowed, an end the page could not tell). `whole=True`: {"count": that or None} wherever the head's stem is DECIDED on the page
    (or it is one head of two voices), else None -- so a caller can tell "the page could not tell" from "the page has no say"."""
    if not _NST.join_enabled():
        return None
    got, stems = _page_stems(ev)
    tc = _NST.tip_count(got, stems)
    if not whole:
        return tc
    if got is None or not (got.get("outcome") == "decided" or got.get("reason") == "unison_two_voices"):
        return None
    return {"count": tc}


#: ROADMAP 2.687 with 2.714: the two "cannot tell" reasons of a page stem's free end that say whose ink stands there (a claimed slur, a claimed slash)
ANOTHER_MARKS_INK_AT_THE_END = ("a_curve_starts_at_the_stem", "a_slash_crosses_the_stem")


def _page_free_ends(ev: Evidence, page_read: Optional[tuple] = None) -> Tuple[Dict[str, str], str]:
    """ROADMAP 2.687 with 2.714 (both ON): ONE READER PER QUESTION. The page's stem reader says WHICH stem is this head's and which end of it is free; how
    many flags hang there is counted by `flag_strokes` and by nothing else. ({cell `Q.STEM` row id: its free end}, another mark's word) for a head whose stem
    is decided (or one head of two voices); ({}, "") where the page has no say, and the stem is then found as it is with the join off. The second value is
    the page's own reason where the ink at that end is a claimed slur's or slash's ([3.4]), else ""."""
    if not _NST.join_enabled():
        return {}, ""
    got, pairs = page_read if page_read is not None else _page_stems(ev)
    if got is None or not (got.get("outcome") == "decided" or got.get("reason") == "unison_two_voices"):
        return {}, ""
    pick = pairs[:1] if got.get("outcome") == "decided" else pairs
    ends: Dict[str, str] = {}
    another = ""
    for j, r in pick:
        if j.get("free") in ("top", "bottom"):
            ends.update({str(i): j["free"] for i in (j.get("cell_stem_rows") or ())})
        why = str((((r.detail or {}) if r is not None else {}).get("tip") or {}).get("why") or "")
        if why in ANOTHER_MARKS_INK_AT_THE_END:
            another = why
    return ends, another


def _stem_tip_flag_ink(ev: Evidence, cell, own_stems, side: Optional[str]
                       ) -> Tuple[Optional[bool], tuple]:
    """Does THIS head's own stem tip carry flag-shaped ink the detector
    never boxed? `(None, ())` -- no evidence either way -- where this head
    has no own stem direction, no own stem, or `Q.STEM_TIP_INK` never
    reached the matching end (an older record with no such row, every
    reading here abstained, or the window was guarded off). ROADMAP 2.18c.

    ⚠️ ONLY THE END THIS HEAD'S OWN STEM POINTS TO. `gather._observe_stem_
    tip_ink` files a row for BOTH a stem's top and its bottom, because
    GATHER does not know which is the true tip; reading the wrong one would
    ask the question of the wrong end of the same physical stem -- exactly
    the fault `_own_stem_side` (2.18) exists to keep out of the beam join,
    asked again here of a different reader.
    """
    from .. import flag_strokes as _FS
    free_ends: Dict[str, str] = {}
    if _NST.join_enabled():
        page = _page_stem_tips(ev, whole=True)
        if page is not None and _FS.enabled():
            # ROADMAP 2.714 owns the count: the page says which stem and which end, its own hook count is not a second answer. A beam at that end, or an
            # end it could not tell, is still "no evidence".
            tc = page.get("count")
            if tc is None or tc.get("kind") == "beam":
                return None, ()
            free_ends, _another = _page_free_ends(ev)
            if not free_ends:
                return None, ()
        elif page is not None:
            # ROADMAP 2.687 round 4, change 1: the head's stem was decided from its ink -- what hangs at ITS free end, as the page read it once, is
            # the only answer (the cell's tip rows are not a second source). An end the page could not tell is "no evidence" (None), never "bare";
            # 2.686 (b) (one flag, one stroke) is then the fallback, as everywhere.
            tc = page.get("count")
            if tc is None or tc.get("kind") == "beam":
                # a band at the tip is a beam's reading, not a flag's: it says nothing about a hook (where the beam count was set aside --
                # another mark's ink at the tip -- "no flag" would be "cannot tell" made an answer)
                return None, ()
            return tc["hooks"] > 0, (_PageTipRow(tc),)
    if free_ends:
        ids = set(free_ends)
        rows = _tip_obs_filed(ev, cell, own_stems)          # the gated accessor (2.204, 2.235); the page's free ends select below
    else:
        if side not in ("up", "down") or not own_stems:
            return None, ()
        free_ends = {s.id: "top" if side == "up" else "bottom" for s in own_stems}
        ids = set(free_ends)
        rows = _tip_obs(ev, cell, own_stems)
    # ⚠️ ROADMAP 2.83 FIX ROUND: a row the two tip witnesses DISPUTE (`tip_disagree`: the shape reader sees nothing hanging, the 2.18c
    # window sees a hook) is neither "a hook is there" nor "nothing is there" -- it is read by `_stem_tip_disputed` and NARROWS, so it
    # is left out of this function's answer in BOTH directions (it must not decide a flag level, and it must not let 2.70 read a bare stem).
    matched = tuple(r for r in rows if r.detail.get("stem_row_id") in ids
                    and r.detail.get("end") == free_ends[r.detail["stem_row_id"]]
                    and not r.detail.get("tip_disagree"))
    if not matched:
        return None, ()
    return any(bool(r.value) for r in matched), matched


def _stem_tip_disputed(ev: Evidence, cell, own_stems, side: Optional[str]) -> tuple:
    """The rows at this head's own tip end where the shape reader and the 2.18c window DISAGREE (`tip_disagree`, filed by
    `gather._observe_stem_tip_ink`): the shape reader positively reads nothing hanging from the tip while the window reads a hook.
    ROADMAP 2.83 fix round (Sean's tiles 4 and 8; CLAUDE.md rule 8). `()` where there is none."""
    if side not in ("up", "down") or not own_stems:
        return ()
    end = "top" if side == "up" else "bottom"
    ids = {s.id for s in own_stems}
    rows = _tip_obs(ev, cell, own_stems)
    return tuple(r for r in rows if r.detail.get("end") == end
                 and r.detail.get("stem_row_id") in ids
                 and r.detail.get("tip_disagree"))


def _stem_tip_unread_why(ev: Evidence, cell, own_stems, side: Optional[str]) -> Optional[str]:
    """Why the tip reader could not tell at this head's own tip end, when that is ALL it said: the `why` of the abstention(s) filed on
    `Q.STEM_TIP_INK` at that end for this stem, where EVERY one is in `TIP_UNREAD_REASONS` and no observation row stands there.
    `None` otherwise (no abstention filed, an unlisted reason, or any observation row). ROADMAP 2.88."""
    if side not in ("up", "down") or not own_stems:
        return None
    end = "top" if side == "up" else "bottom"
    ids = {s.id for s in own_stems}
    for r in _tip_obs(ev, cell, own_stems):
        if r.detail.get("end") == end and r.detail.get("stem_row_id") in ids:
            return None
    whys = [a.detail.get("why") for a in _tip_abs(ev, cell, own_stems)
            if a.detail.get("end") == end and a.detail.get("stem_row_id") in ids]
    if whys and all(w in TIP_UNREAD_REASONS for w in whys):
        return sorted(set(whys))[0]
    return None


def _stem_tip_hook_count(rows) -> Tuple[Optional[int], int, int]:
    """What the stem-tip reader says about HOW MANY hooks, over the rows that
    SAW one. ROADMAP 2.69 (Sean, 2026-10-09).

    Returns `(counted, lo, hi)`. `counted` is an int only where EVERY row
    that saw a hook counted the same level; otherwise `None` and `[lo, hi]`
    is the bracket of flag levels the ink leaves open, both >= 1 -- a hook
    seen rules out the head's own value, so level 0 is never in the bracket.
    A row from before the count existed (no `hooks_min`/`hooks_max` in its
    detail) brackets the two levels the old narrowing could not choose
    between: an eighth or a sixteenth.
    """
    seen = [r for r in rows if r.value]
    counts = {r.detail.get("hooks") for r in seen}
    if seen and len(counts) == 1:
        only = next(iter(counts))
        if isinstance(only, int) and not isinstance(only, bool) and only >= 1:
            return int(only), int(only), int(only)
    lo = min((max(1, int(r.detail.get("hooks_min") or 1)) for r in seen),
             default=1)
    hi = max((int(r.detail.get("hooks_max") or 2) for r in seen), default=2)
    return None, lo, max(lo, hi)


def _at_level_value(base: float, level: int, n_dots: int) -> float:
    """The written value of a head of `base` beats carrying `level` beam or
    flag levels and `n_dots` dots -- the arithmetic every branch of
    `adjudicate_duration` spells inline."""
    b = base / (2 ** level) if level else base
    t, add = b, b
    for _ in range(n_dots):
        add /= 2.0
        t += add
    return t


# ⚠️⚠️ ROADMAP 2.130 (`OMR_OPEN_HEAD_ON_STEM`, default ON since 2026-10-14, Sean: "Yes"). CONVENTION (Sean, DECISIONS 2026-10-09, confirmed): *"Whole
# notes never have stems"* and *"a hollow note with nothing on the stem is always a half note"*; *"open noteheads are never beamed"*
# (2.43). `stem_value` applies the first only where a stem is SHARED (`lone_head` is skipped), so a detector WHOLE class with a stem read
# on it stayed 4.0 (Brahms 20261013-night: three of Sean's dotted halves). WHAT WOULD FALSIFY IT: a print whole note with a barline or a
# neighbour's stem flush against its box, made a half. NOT CONFIRMED: the flush window and the stem length (measured on Brahms 317803
# only); they NARROW (flagged, candidates kept) wherever the ink reads the head FILLED.
OPEN_HEAD_ON_STEM_ENV = "OMR_OPEN_HEAD_ON_STEM"
#: ROADMAP 2.173 (Sean 2026-10-19 "Do both"): a WHOLE value is decided only for a hollow head no stem touches. LANDED ON 2026-10-19/20 (default ON).
WHOLE_NEEDS_HOLLOW_NO_STEM_ENV = "OMR_WHOLE_NEEDS_HOLLOW_NO_STEM"


def whole_needs_hollow_no_stem_enabled() -> bool:
    return os.environ.get(WHOLE_NEEDS_HOLLOW_NO_STEM_ENV, "").strip().lower() not in ("0", "false", "no", "off")
OPEN_STEM_FLUSH_FRAC = (-0.25, 0.40)   # stem centre, as a fraction of the head width, measured in from the head's own near edge
OPEN_STEM_MIN_SPACES = 2.0
HEAD_FILLED_CENTER_MIN = 0.85
OPEN_ON_STEM_BEAMED_CENTER_MAX = 0.80   # strokes joined to the stem: the head must read clearly hollow to be decided


def open_head_on_stem_enabled() -> bool:
    """DEFAULT ON (Sean, 2026-10-14: "Yes"); only an explicit off word turns it off."""
    return os.environ.get(OPEN_HEAD_ON_STEM_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _min_center(ink_detail: Dict[str, Any]) -> Optional[float]:
    """The lowest centre-window reading over the three `Q.NOTEHEAD_INK` rasters (None where none was read)."""
    seen = []
    for key in ("ink_raw", "ink_net", "ink_off_line"):
        reading = ink_detail.get(key)
        windows = (reading.get("windows") if isinstance(reading, dict) else None) or {}
        if windows.get("center") is not None:
            seen.append(windows["center"])
    return min(seen) if seen else None


def _reads_filled(ink_detail: Dict[str, Any]) -> bool:
    """Every `Q.NOTEHEAD_INK` reading that exists puts the centre window at the black level (>= `HEAD_FILLED_CENTER_MIN`), at least one exists.
    Measured on Brahms pp 6-7 (FINDINGS): black heads boxed whole read min 0.95-1.0, the print-hollow ones 0.49-0.79."""
    m = _min_center(ink_detail)
    return m is not None and m >= HEAD_FILLED_CENTER_MIN


def _stem_flush_to_head(own_stems, head_box, space) -> bool:
    """Is one of this head's own stems a real stem of THIS head: standing at a SIDE of the head (not through its middle, not a barline across
    it) and at least `OPEN_STEM_MIN_SPACES` long? Geometry of the stem rows only; the head's class and ink are asked elsewhere."""
    if head_box is None or not space or space <= 0:
        return False
    hx, hw = head_box[0], head_box[2]
    if hw <= 0:
        return False
    lo, hi = OPEN_STEM_FLUSH_FRAC
    for st in own_stems:
        b = _xywh(st)
        if b is None or b[3] < OPEN_STEM_MIN_SPACES * space:
            continue
        cx = b[0] + b[2] / 2.0
        if (hx + lo * hw <= cx <= hx + hi * hw) or (hx + hw - hi * hw <= cx <= hx + hw - lo * hw):
            return True
    return False


#: ROADMAP 2.202 (flag `OMR_BEAMS_FROM_STROKES`, default ON since 2026-10-28, Sean "land on"; an explicit 0/false/no/off disables; step 3 of the shared ink map, plan `docs/plan-2026-10-22-shared-ink-map.md` §5).
#: A head's beam levels from the STROKE MAP (`Q.STROKE`, `Q.GLYPH_STROKES`; they exist only under `OMR_STROKE_MAP`): the detector's beam boxes
#: are read against the strokes they stand on, and the horizontal strokes touching the head's own stem at its tip are counted. A cell with no
#: stroke map, a box with no `Q.GLYPH_STROKES` row, a stem the map holds no stroke for: the block says nothing and the head is read as today
#: (rule 8). Default ON like `OMR_STROKE_OWNER`.
BEAMS_FROM_STROKES_ENV = "OMR_BEAMS_FROM_STROKES"


def beams_from_strokes_enabled() -> bool:
    return os.environ.get(BEAMS_FROM_STROKES_ENV, "1").strip().lower() not in ("0", "false", "no", "off")


def _owner_on() -> bool:
    from . import stroke_owner as _SOA
    return _SOA.enabled()


def _owner_mask(verdict) -> Dict[int, str]:
    """ROADMAP 2.205 (`OMR_STROKE_OWNER`): `{ordinal: "owned" | "contested"}` for the strokes of a cell a mark owns or two marks contest, from
    the cell's `Q.STROKE_OWNER` verdict; `{}` with no verdict (as before). The consumers below give such a stroke that KIND, so it stays ink in
    their views (never a clean tip) but is never a beam, a hook, a stub or a stem. Callers read the verdict only with the flag on, so a
    flag-off verdict records nothing new."""
    from . import stroke_owner as _SOA
    return _SOA.masked(verdict)


def _stroke_views(ev: Evidence, cell, page_beams: bool = False) -> list:
    """The cell's `Q.STROKE` rows as `beam_strokes.StrokeView`s (ordinal = glyph number - `STROKE_GLYPH_BASE`); `[]` where the cell has none.
    With `OMR_STROKE_OWNER` on, a stroke another mark owns (or two contest) has kind `owned` / `contested` (`_owner_mask`)."""
    from ..record import STROKE_GLYPH_BASE
    out = []
    owner_v = ev.verdict(Q.STROKE_OWNER, subject=cell) if _owner_on() else None
    mask = _owner_mask(owner_v) if _owner_on() else {}
    fam = {}                       # 2.318 r4: which family owns each claimed stroke (the verdict's detail: {ordinal: [state, family, ...]})
    owner_rows = {}                # 2.367: the verdict's whole row per stroke (read only with `OMR_TIP_INK_IS_ITS_MARK` on)
    for o, rowv in ((getattr(owner_v, "detail", None) or {}).get("strokes") or {}).items():
        if isinstance(rowv, (list, tuple)) and len(rowv) > 1 and isinstance(rowv[1], str):
            try:
                fam[int(o)] = rowv[1]
                owner_rows[int(o)] = rowv
            except (TypeError, ValueError):
                pass
    # ROADMAP 2.367: a stroke the page-wide pass settled as a hairpin / word / dynamic (`beam_strokes.settled_mark`). It rests on 2.365's beam test
    # having been asked (its `beam_ink` candidate is how a beam shows), so it acts only with `OMR_BEAM_INK_NOT_HELD` on too.
    from .. import stroke_owner as _SO_
    settle_on = bool(mask) and _BS.tip_ink_is_its_mark_enabled() and _SO_.beam_ink_enabled()
    # ROADMAP 2.402 (`OMR_BEAMS_READ_ON_THE_PAGE`, built OFF, now default ON): the beams each end of a stroke carries, read once on the page from the band ink
    page_beam: Dict[Any, Any] = {}
    if page_beams and _BI.enabled():          # only the one beam count asks (it declares `Q.BEAM_INK_AT_STEM`)
        for r in ev.rows(Q.BEAM_INK_AT_STEM, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
            if isinstance(r.value, dict):
                page_beam[getattr(r.subject, "glyph", None)] = r.value
    for r in ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        g = getattr(r.subject, "glyph", None)
        d = r.detail or {}
        box = d.get("stroke_box")
        if g is None or not (STROKE_GLYPH_BASE <= g < 400_000) or not box or len(box) < 4:
            continue
        out.append(_BS.StrokeView(
            cut=(str(d.get("cut") or "") if os.environ.get(STROKE_CUT_FACT_ENV, "").strip().lower() not in ("0", "false", "no", "off") else ""),
            family=(fam.get(g - STROKE_GLYPH_BASE, "") if (g - STROKE_GLYPH_BASE) in mask else ""),
            settled=(_BS.settled_mark(owner_rows.get(g - STROKE_GLYPH_BASE) or (), str(r.value))
                     if settle_on and (g - STROKE_GLYPH_BASE) in mask else ""),
            ordinal=g - STROKE_GLYPH_BASE, kind=mask.get(g - STROKE_GLYPH_BASE, str(r.value)), box=tuple(float(v) for v in box[:4]),
            length=float(d.get("length_spaces") or 0.0), thickness=float(d.get("thickness_spaces") or 0.0),
            sagitta=d.get("sagitta_spaces"), angle=float(d.get("angle_deg") or 0.0),
            touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())),
            space_px=float(d.get("staff_space_local_px") or 0.0), row_id=r.id,
            profile=tuple(int(v) for v in (d.get("profile_sixteenths") or ())),
            ends=tuple(float(v) for v in (d.get("ends") or ())[:4]),
            end_steps=tuple(float(v) for v in (d.get("end_steps_from_top") or ())[:2]),
            tip_columns=tuple(d.get("tip_columns") or ()),        # ROADMAP 2.349: the ink beside each beamed end (GATHER `OMR_STEM_TIP_COLUMNS`)
            page_beam=page_beam.get(g)))                          # ROADMAP 2.402: None with the flag off / no row
    return out


def _voices_of_the_one_count(one_beam: Optional[Dict[str, Any]]) -> Optional[Dict[str, List[int]]]:
    """2.319: `{"up": [certain, possible], "down": [...]}` where the one beam count read a stem each way at this head (two voices sharing it,
    ROADMAP 2.75: each stem's beams are its own voice's), else None. Replaces the bar-crop reader's per-voice count (`beam_voices`)."""
    if one_beam is None or one_beam.get("state") == "silent":
        return None
    per = {st.get("side"): [int(st.get("certain") or 0), int(st.get("possible") or 0)] for st in one_beam.get("stems") or ()}
    # one stem read: that voice's count; the other voice's stem is "not read" (absent), never "no beam"
    return {k: v for k, v in per.items() if k in ("up", "down")} or None


def _kept_other_heads(ev: Evidence, cell, head_box) -> List[Tuple[float, float, float, float]]:
    """ROADMAP 2.381: the boxes of the bar's other heads ADJUDICATE kept as noteheads (`Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` decided False); a refused box (a
    slash, a duplicate, a letter) is no head a chord stem joins. As `stem_value._head_stem_by_ink` collects them for 2.375."""
    out = []
    for r in _heads_in(ev, cell):
        if r.subject == ev.subject:
            continue
        nv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
        hb = _xywh_head(r.value)
        if hb is not None and nv is not None and nv.outcome is Outcome.DECIDED and nv.value is False and tuple(hb) != tuple(head_box):
            out.append(hb)
    return out


def _one_beam_count(ev: Evidence, cell, head_box, side, finder_stem: bool = True, joined_stems=()) -> Dict[str, Any]:
    """ROADMAP 2.318 r3. The head's beam count from the stroke map alone, as facts for `adjudicate_duration` to act on. Decides nothing.
    `state` is `read` (a count), `narrowed` (a range, `causes` say why) or `silent` (no stem in the map for this head: cannot tell)."""
    views = _stroke_views(ev, cell, page_beams=True)
    if not views or head_box is None:
        return {"state": "silent", "certain": None, "possible": None, "why": "no_strokes_in_cell", "stems": [], "rows": [], "cell_beams": 0}
    role = _BS.roles(views, face_join=True, trough=True, one_count=True)
    got = _one_beam_count_on(ev, cell, views, role, head_box, side, finder_stem, ())
    if stem_from_page_ink_enabled():
        got = _with_page_stem(ev, cell, views, head_box, side, finder_stem, got)
    if joined_stems and got.get("state") == "silent" and got.get("why") == "no_vertical_touches_the_head":
        # 2.568 rule 2 (`OMR_CANNOT_TELL_NEVER_OVERTURNS`; `joined_stems` is empty with the flag off): only where neither the cell's search nor the
        # page's (2.386) found a stem at the head, the count reads the stem the stem reader joined -- never in place of a stem either search found
        got = _one_beam_count_on(ev, cell, views, role, head_box, side, finder_stem, joined_stems)
    return got


def _one_beam_count_on(ev: Evidence, cell, views, role, head_box, side, finder_stem: bool, joined_stems) -> Dict[str, Any]:
    """`_one_beam_count`'s count on the cell's strokes (2.568: split out so the joined stem is tried only after both searches)."""
    if _BS.chord_stem_count_enabled():
        # ROADMAP 2.381 (`OMR_CHORD_STEM_COUNT`, default ON): the bar's other KEPT heads, so a chord's one long stem can be found (`chord_stem_with_tip`)
        got = _BS.beam_count(views, role, head_box, side if side in ("up", "down") else None, finder_stem=finder_stem,
                             other_heads=_kept_other_heads(ev, cell, head_box), joined_stem_boxes=joined_stems)
    else:
        got = _BS.beam_count(views, role, head_box, side if side in ("up", "down") else None, finder_stem=finder_stem,
                             joined_stem_boxes=joined_stems)
    by_o = {v.ordinal: v for v in views}
    if _BI.enabled():
        # ROADMAP 2.402: each stem's count is the beams its tip carries on the PAGE (read once from the band ink) in place of the tip window's stroke walk;
        # a stem whose stroke has no reading row (a record gathered without the flag) keeps its count
        got = _BI.join_count(got, by_o)
    rows: List[str] = []
    for st in got["stems"]:
        rows.append(st["stem_row"])
        for o in list(st["beams"]) + list(st["stubs"]) + list(st["doubt"]) + list(st["hooks"]):
            if o in by_o:
                rows.append(by_o[o].row_id)
    got["rows"] = [r for r in dict.fromkeys(rows) if r]
    # 2.319: the beam ink each stem hangs on, by its `Q.STROKE` row id (unique in the record): which notes share a beam is read from these (EXPORT)
    got["beam_rows"] = sorted({by_o[o].row_id for st in got["stems"] for o in st.get("beam_ink") or () if o in by_o and by_o[o].row_id})
    # 2.319: how many strokes of the cell's map are beams (join two stems, thick as a beam): "beam ink seen in the cell" for the bar's one-note
    # correction (2.165), which read the bar-crop reader's stroke counts before
    got["cell_beams"] = sum(1 for r in role.values() if r.get("role") == "beam")
    return got


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# ROADMAP 2.386 (flag `OMR_STEM_FROM_PAGE_INK`, default ON since 2026-12-12): A PRINTED STEM IS FOUND FROM THE PAGE'S INK, NOT THE BAR'S CROP.
#
# THE RULE, as a musician says it: a note's stem is the upright stroke whose ink touches the head's ink -- rising from its right side or hanging
# from its left -- and runs on, whole, to its tip, where the beam or flag hangs. NEVER a barline, never a letter's or an accidental's stroke (ink an
# earlier page-wide claim holds stays that mark's), never across blank paper (a hair of paper only, the 2.161 bridge), and a stroke that stops at
# the head is no stem; a whole note has none.
#
# WHY (step 0, out/print/stem-2386/notes.txt): the one beam count looks for the stem among the strokes of the BAR's crop (`_stroke_views`). Where
# the crop's edge cuts the stem, or the stem's ink lies in the neighbour's crop, the count finds "no stem" (and reads a stemless head, a quarter
# decided on nothing) or a stub whose tip it cannot see. The PAGE stroke map (`Q.PAGE_STROKE`, 2.260a, filed at GATHER before any cell view) holds
# the same ink once, whole. Where the cell finds no stem, the SAME search (`beam_strokes.stems_by_ink`, the same count `beam_count`) is run once
# more on the page strokes around the head; nothing is re-tuned. Ownership is the page ledger's (2.284): a page stroke carries the owner its cell
# views were settled to (`Q.STROKE_OWNER`, through each view's `page_stroke` link) and the page claims that name it (`Q.CLAIMED_AREA`
# `page_strokes`), so a stroke an earlier claim holds is never a stem here either.
#
# A value still comes only from a flag or beam SEEN on that stem (CLAUDE section 4): the page count is the same count; "no stem on the page
# either" changes nothing (the cell's own reading stands, rule 8). Applied at ADJUDICATE, where the page map and the settled owners both exist.
STEM_FROM_PAGE_INK_ENV = "OMR_STEM_FROM_PAGE_INK"
#: Where to look on the page: strokes within this many staff spaces of the head's box (a stem with its beam is at most ~9 sp, `ONE_STEM_MAX_SPACES`).
PAGE_STEM_LOOK_SPACES = 12.0
_PAGE_INK_MEMO: Dict[str, Any] = {"log": None, "pages": {}}


def stem_from_page_ink_enabled() -> bool:
    """`OMR_STEM_FROM_PAGE_INK` (ROADMAP 2.386), default ON (landed 2026-12-12, manager under Sean's 12-12 handover; deny-list: unset = ON,
    0/false/no/off/empty disables). A stem the bar's crop cut off is read from the page's own ink, so the note keeps the flag or beam printed
    on it; never a stem where the page shows no vertical stroke at the head. ADJUDICATE only."""
    return os.environ.get(STEM_FROM_PAGE_INK_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


#: ROADMAP 2.627, LANDED ON 2026-12-23 (flag `OMR_RESTING_PLAYERS_WHOLE_BAR`, default ON; deny-list: unset or empty = ON, 0/false/no/off disables). STAGED ADJUDICATE + EXPORT.
#: THE RESTING PLAYER'S WHOLE REST IS THAT PLAYER'S WHOLE BAR. Sean: *"A whole rest means the BAR whatever the meter"* (page-facts §1); 2026-12-15
#: *"If it's below a line, then it's a whole."*; 2026-12-18, shown the Oboe bar 167 block hanging under a line beneath the notes and asked whether it
#: is the other player's whole rest, *"Yes whole rest."*; 2026-11-17 *"two whole-rest readings in one bar are one printed rest seen twice"* (page-facts
#: §1, the wording confirmed by him). STEP (a), here: the page-box rest claim (ROADMAP 2.269, `gather_page_claim_boxes`, owners `whole_rest` / `rest`)
#: names its OWNER and files no `family`; `_page_ink` then read the claim's stroke list as its family ("[2332]"), and the line-and-side reader
#: (2.531) took the rest's own ink for another mark's (`rest_stands_where_no_rest_hangs`). With the flag ON a rest claim's owner is its family, so
#: the rest's own claim is read as the rest's. NEVER: any other owner (a head, an arc, a clef ... keep today's family exactly: the abstention
#: `ink_owned_by` still fires for them); never a claim that files its own family (that family stands).
RESTING_PLAYERS_WHOLE_BAR_ENV = "OMR_RESTING_PLAYERS_WHOLE_BAR"
#: the owners the page-box rest claim files (claim_order `page_rests`: ("whole_rest", "rest"))
REST_CLAIM_OWNERS = ("whole_rest", "rest")


def resting_players_whole_bar_enabled() -> bool:
    """`OMR_RESTING_PLAYERS_WHOLE_BAR` (ROADMAP 2.627), default ON, landed 2026-12-23 (deny-list: unset or empty = ON; 0/false/no/off disables)."""
    return os.environ.get(RESTING_PLAYERS_WHOLE_BAR_ENV, "1").strip().lower() not in ("0", "false", "no", "off")


def page_claim_family(detail: Optional[Dict[str, Any]], value: Any) -> str:
    """The family `_page_ink` files for a page claim's strokes. Today: the claim's `family`, else its value, else "claim". ROADMAP 2.627 (flag ON):
    a rest claim (owner in `REST_CLAIM_OWNERS`) with no `family` of its own is the rest's -- its owner is its family. Pure."""
    d = detail or {}
    fam = d.get("family")
    if not fam and resting_players_whole_bar_enabled() and str(d.get("owner") or "") in REST_CLAIM_OWNERS:
        return str(d["owner"])
    return str(fam or value or "claim")


def _page_ink(ev: Evidence, page: int) -> Dict[str, Any]:
    """The page's strokes as `StrokeView`s in page px, with the owner each one was settled to, once per log and page. Read through an `Evidence`
    of this decision's own spec on the page's subject (the 2.363 pattern, `_missed_dot_page`)."""
    from ..adjudicate import Evidence as _Ev, REGISTRY
    if _PAGE_INK_MEMO["log"] is not ev.log:
        _PAGE_INK_MEMO["log"], _PAGE_INK_MEMO["pages"] = ev.log, {}
    memo = _PAGE_INK_MEMO["pages"]
    mkey = (page, resting_players_whole_bar_enabled())      # ROADMAP 2.627: the rest claims' family follows the flag
    if mkey in memo:
        return memo[mkey]
    psub = Subject(Kind.PAGE, page=page)
    pev = _Ev(ev.log, psub, REGISTRY[Q.DURATION])
    # the owner of each page stroke: its cell views' settled owner (2.284: one owner per page stroke), and the page claims that name it
    owner: Dict[int, Tuple[str, str]] = {}
    by_cell: Dict[Any, List[Any]] = {}
    for r in pev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
        ln = (r.detail or {}).get("page_stroke")
        c = r.subject.at(Kind.CELL) if r.subject.kind is Kind.GLYPH else None
        if ln and c is not None:
            by_cell.setdefault(c, []).append(r)
    from ..record import STROKE_GLYPH_BASE
    for c, rows in by_cell.items():
        v = pev.verdict(Q.STROKE_OWNER, subject=c) if _owner_on() else None
        mask = _owner_mask(v) if v is not None else {}
        if not mask:
            continue
        det = (getattr(v, "detail", None) or {}).get("strokes") or {}
        for r in rows:
            o = r.subject.glyph - STROKE_GLYPH_BASE
            if o in mask:
                fam = det.get(o) or det.get(str(o)) or ()
                owner.setdefault(int(r.detail["page_stroke"][0]),
                                 (mask[o], fam[1] if isinstance(fam, (list, tuple)) and len(fam) > 1 and isinstance(fam[1], str) else ""))
    for r in pev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
        fam = page_claim_family(r.detail, r.value)
        for o in (r.detail or {}).get("page_strokes") or ():
            owner.setdefault(int(o[0] if isinstance(o, (list, tuple)) else o), ("owned", fam))
    views = []
    for r in pev.rows(Q.PAGE_STROKE, subject=psub):
        d = r.detail or {}
        box = d.get("stroke_box")
        if not box or len(box) < 4 or d.get("ordinal") is None:
            continue
        o = int(d["ordinal"])
        st, fam = owner.get(o, ("", ""))
        views.append(_BS.StrokeView(
            ordinal=o, kind=(st or str(r.value)), box=tuple(float(v) for v in box[:4]), length=float(d.get("length_spaces") or 0.0),
            thickness=float(d.get("thickness_spaces") or 0.0), sagitta=d.get("sagitta_spaces"), angle=float(d.get("angle_deg") or 0.0),
            touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())), space_px=float(d.get("staff_space_local_px") or 0.0),
            row_id=r.id, profile=tuple(int(v) for v in (d.get("profile_sixteenths") or ())),
            ends=tuple(float(v) for v in (d.get("ends") or ())[:4]), end_steps=tuple(float(v) for v in (d.get("end_steps_from_top") or ())[:2]),
            family=(fam if st else "")))
    memo[mkey] = {"views": views}
    return memo[mkey]


def _with_page_stem(ev: Evidence, cell, views: Sequence[Any], head_box, side, finder_stem: bool, got: Dict[str, Any]) -> Dict[str, Any]:
    """2.386: where the cell's strokes hold no stem for the head (silent `no_vertical_touches_the_head`, or read stemless), the one beam count on the
    PAGE's strokes. Returns `got` unchanged where the page finds no stem either."""
    if not (got.get("stemless") or (got.get("state") == "silent" and got.get("why") == "no_vertical_touches_the_head")):
        return got
    page = getattr(ev.subject, "page", None)
    gb = ev.rows(Q.GLYPH_BOX, subject=ev.subject)
    pb = (gb[-1].detail or {}).get("bbox_page_px") if gb else None
    if page is None or not pb or len(pb) != 4:
        return got
    frame = _cell_frame(ev, cell)          # page = origin + canonical / up (the cell's own dual-frame glyph box)
    if frame is None:
        return got
    pink = _page_ink(ev, int(page))
    x0, y0, x1, y1 = (float(v) for v in pb)
    sp_page = (y1 - y0) or 1.0
    near_sp = [v.space_px for v in pink["views"] if v.space_px > 0 and v.box[0] <= x1 and v.box[0] + v.box[2] >= x0][:1]
    sp_page = near_sp[0] if near_sp else sp_page
    pad = PAGE_STEM_LOOK_SPACES * sp_page
    near = [v for v in pink["views"] if v.box[0] < x1 + pad and v.box[0] + v.box[2] > x0 - pad and v.box[1] < y1 + pad and v.box[1] + v.box[3] > y0 - pad]
    if not near:
        return got
    hb = (x0, y0, x1 - x0, y1 - y0)
    role = _BS.roles(near, face_join=True, trough=True, one_count=True)
    sd = side if side in ("up", "down") else None
    pg = _BS.beam_count(near, role, hb, sd, finder_stem=True)
    refused: List[Dict[str, Any]] = []
    if pg["stems"] and beam_is_a_beam_enabled():
        pg, refused = _page_strokes_that_are_no_beam(ev, cell, frame, near, role, hb, sd, pg)
    if not pg["stems"]:
        return {**got, "page_ink": {"why": pg.get("why") or "no_stem_on_the_page"}}
    ox, oy, up = frame
    # the page strokes in THIS cell's frame: the cell strokes that are views of them (2.284 link), for the flag join and the beam rows
    link: Dict[int, List[int]] = {}
    row_of: Dict[int, str] = {}
    from ..record import STROKE_GLYPH_BASE
    for r in ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        ln = (r.detail or {}).get("page_stroke")
        if ln:
            link.setdefault(int(ln[0]), []).append(r.subject.glyph - STROKE_GLYPH_BASE)
            row_of[r.subject.glyph - STROKE_GLYPH_BASE] = r.id
    by_p = {v.ordinal: v for v in near}
    stems = []
    rows: List[str] = []
    for st in pg["stems"]:
        bx, by_, bw, bh = st["stem_box"]
        cell_box = [round((bx - ox) * up, 1), round((by_ - oy) * up, 1), round(bw * up, 1), round(bh * up, 1)]
        touches = sorted({c for p in st["stem_touches"] for c in link.get(int(p), ())})
        beam_ink = sorted({c for p in st.get("beam_ink") or () for c in link.get(int(p), ())})
        stems.append({**st, "stem_box": cell_box, "stem_touches": touches, "beam_ink": beam_ink, "stem_row": "",
                      "page": {"stem": st["stem"], "stem_box": st["stem_box"], "stem_touches": st["stem_touches"], "beam_ink": st.get("beam_ink") or []}})
        for o in [st["stem"]] + list(st["beams"]) + list(st["stubs"]) + list(st["doubt"]) + list(st["hooks"]):
            if o in by_p and by_p[o].row_id:
                rows.append(by_p[o].row_id)
        rows.extend(row_of[c] for c in touches + beam_ink if c in row_of)
    beam_rows = sorted({row_of[c] for st in stems for c in st["beam_ink"] if c in row_of}
                       | {by_p[p].row_id for st in pg["stems"] for p in st.get("beam_ink") or () if p in by_p and not link.get(int(p))})
    if refused:                       # 2.520: the stroke the count looked at and refused is cited, so the verdict says what it saw
        rows.extend(by_p[r["stroke"]].row_id for r in refused if r["stroke"] in by_p)
    return {**pg, "stems": stems, "rows": [r for r in dict.fromkeys(rows) if r], "beam_rows": beam_rows, "cell_beams": got.get("cell_beams", 0),
            "page_ink": {"cell_why": got.get("why") or ("stemless" if got.get("stemless") else ""), "stems": [st["page"] for st in stems]},
            **({"beam_refused": refused} if refused else {})}


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# ROADMAP 2.520 (flag `OMR_BEAM_IS_A_BEAM`, default ON): A STROKE AT THE TIP OF A STEM IS A BEAM ONLY IF IT IS A BEAM.
#
# THE RULE, as a musician says it: a beam joins the stems of the notes it groups -- it runs from this note's stem to the stem of another note, and
# that stem stands on a notehead of its own. A stroke that touches this stem's tip and some other upright that carries no note (the stem of a
# printed `p`, the leg of a letter) is not a beam. NEVER: a stroke that reaches a second stem standing on a head is never refused (every real
# beam of the sample); a stem that is joined to its head (the finder's) is never touched; nothing is supplied -- where the stroke is refused the
# stem reads what is left at its tip, as an unbeamed stem always did (the flag reader still speaks, a black head on a stem with nothing on it is a
# quarter).
#
# WHY (benchmarks/wind-notes-together-are-voices-2026-12/FINDINGS.md, 2.519's trace; step 0 of 2.520): Brahms p1 Flute 9, the left Ab6 (a printed
# quarter) was DECIDED an eighth on a horizontal page stroke 2.2 sp long and 0.92 thick: the bowl of a printed `p` the detector never boxed and
# no page-wide pass claimed, joined by the ink of its own descender to the stem's tip. `role_of` counts every vertical under or at a horizontal
# stroke as one of its stems, so the descender of the letter was "a second stem". The ownership test cannot refuse it (no reader owns the ink);
# what refuses it is what a beam IS: its other stem stands on a head.
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
BEAM_IS_A_BEAM_ENV = "OMR_BEAM_IS_A_BEAM"


def beam_is_a_beam_enabled() -> bool:
    """`OMR_BEAM_IS_A_BEAM` (ROADMAP 2.520), default ON since 2026-12-14 (deny-list: unset = ON; 0/false/no/off/empty disables). ADJUDICATE only: the page-ink beam count of a head with no stem
    joined (`_with_page_stem`)."""
    return os.environ.get(BEAM_IS_A_BEAM_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _stem_stands_on_a_head(near: Sequence[Any], by: Dict[int, Any], v: Any, head_boxes: Sequence[Tuple[float, float, float, float]],
                           reach_memo: Dict[Any, set]) -> bool:
    """A vertical stands on a notehead when its ink touches a stroke a head reader has claimed (a stroke whose settled owner is a head: the page-wide
    pass's heads and the cell's), or holds or touches the ink of a head the bar kept (`beam_strokes._head_reach`: the head's strokes and the blobs
    that run into them; the box only says which ink to look at). Pure."""
    if any(by[j].family == "head" for j, _c in v.touches if j in by):
        return True
    sp = v.space_px if v.space_px > 0 else 1.0
    vx = v.box[0] + v.box[2] / 2.0
    for hb in head_boxes:
        if hb[0] > vx + 3.0 * sp or hb[0] + hb[2] < vx - 3.0 * sp:
            continue
        reach = reach_memo.get(hb)
        if reach is None:
            reach = reach_memo[hb] = _BS._head_reach(near, hb)
        if _BS._covers_head(v, hb) or any(j in reach for j, _c in v.touches):
            return True
    return False


def _beams_with_no_second_stem_on_a_head(near: Sequence[Any], role: Dict[int, Dict[str, Any]], stem: int, side: str, beams: Sequence[int],
                                         head_boxes: Sequence[Tuple[float, float, float, float]]) -> List[Dict[str, Any]]:
    """2.520, PURE: of `beams` (strokes the count read as beams at the stem `stem`), those that reach no second stem standing on a head of
    `head_boxes` (page px x, y, w, h: the bar's other kept heads, which say whose ink to look at). A stem the beam reaches is any upright of its role
    (`role[b]["stem_ordinals"]`) that is not this head's own stem or a piece of it."""
    by = {v.ordinal: v for v in near}
    own = {int(stem)}
    first = by.get(int(stem))
    if first is not None:
        try:
            own |= {m.ordinal for m in _BS._chain_members(near, first, side)}
        except (KeyError, ValueError, IndexError):          # a chain that cannot be walked leaves the stem alone
            pass
    memo: Dict[Any, set] = {}
    refused: List[Dict[str, Any]] = []
    for b in beams:
        r = role.get(b) or {}
        others = [int(o) for o in r.get("stem_ordinals") or () if int(o) not in own and o in by]
        if any(_stem_stands_on_a_head(near, by, by[o], head_boxes, memo) for o in others):
            continue
        refused.append({"stroke": int(b), "why": "no_second_stem_on_a_head", "stems": [int(o) for o in r.get("stem_ordinals") or ()],
                        "other_stems": others, "length_spaces": by[b].length if b in by else None, "thickness_spaces": by[b].thickness if b in by else None})
    return refused


def _page_strokes_that_are_no_beam(ev: Evidence, cell, frame, near: Sequence[Any], role: Dict[int, Dict[str, Any]], hb, sd, pg: Dict[str, Any]):
    """2.520: of the strokes the page count read as BEAMS at this head's one stem, those that reach no second stem standing on a head of the bar are
    refused (`role` "other") and the count is taken again. Returns `(count, [refusals])`; the count is `pg` itself, unchanged, where nothing is
    refused. A head with two stems (a unison) is left as it is."""
    if len(pg["stems"]) != 1 or not pg["stems"][0].get("beams"):
        return pg, []
    st = pg["stems"][0]
    ox, oy, up = frame
    boxes = []
    for r in _heads_in(ev, cell):
        if r.subject == ev.subject:
            continue
        nv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
        hbx = _xywh_head(r.value)
        if hbx is not None and nv is not None and nv.outcome is Outcome.DECIDED and nv.value is False:
            boxes.append((ox + float(hbx[0]) / up, oy + float(hbx[1]) / up, float(hbx[2]) / up, float(hbx[3]) / up))
    refused = _beams_with_no_second_stem_on_a_head(near, role, st["stem"], sd or st.get("side") or "up", st["beams"], boxes)
    if not refused:
        return pg, []
    role2 = dict(role)
    for x in refused:
        role2[x["stroke"]] = {**role[x["stroke"]], "role": "other", "why": "beam_without_a_second_stem_on_a_head"}
    return _BS.beam_count(near, role2, hb, sd, finder_stem=True), refused


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# ROADMAP 2.204 (flag `OMR_STEMS_FROM_STROKES`, default OFF; step 4 of the shared ink map, plan `docs/plan-2026-10-22-shared-ink-map.md` §5).
# A head's STEM from the stroke map: the vertical stroke its blob touches on the engraving side (up -> right, down -> left), with the
# stroke's own length and tip (`stem_strokes.py`, pure). The Q.STEM finder (`line_detection`, GATHER) is the OTHER reader: where the two
# agree the head decides as today; where the strokes find a firm stem the finder did not, the stroke stem is used (the 2.167 refused real
# stems) and named `gained`; where the finder's stem is a stroke the convention refuses for this head (wrong side, a barline) the strokes
# settle it and the finder's row is dropped (named `old_refused`); where they disagree and the strokes cannot settle it (`disagree`) the
# decision ABSTAINS with the candidates -- colour is EXPORT's. A vertical stroke no head touches is never made a stem of some head (rule 6).
# RETIRED when the flag is ON (unreachable; unchanged when OFF): `Q.HEAD_STEM_REACH` is not read (`_own_stem_side`, `_second_only_evidence`,
# `ownership._stem_owner`), `Q.STEM_TIP_INK` is not read (the four tip accessors read `_tips_from_strokes` instead) and GATHER does not file
# either row (`gather.gather_head_stem_reach`, `gather._observe_stem_tip_ink` are skipped when both flags are on). `refuse_owned` is bypassed:
# the stroke reading does not pass through the finder's refusals; it stays in the finder for the consumers not yet moved (step 10 deletes it).
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
STEMS_FROM_STROKES_ENV = "OMR_STEMS_FROM_STROKES"


def stems_from_strokes_enabled() -> bool:
    """Allow-list: an empty value or a typo must not switch a document onto an unpriced ADJUDICATE change."""
    return os.environ.get(STEMS_FROM_STROKES_ENV, "0").strip().lower() in ("1", "true", "yes", "on")


#: one-slot memo `[log, cell key, views, rows by id, head boxes]`; holds the Log strongly, so an `id` cannot be recycled under it.
_STEM_MEMO: list = [None, None, None, None, None]


def _stem_views(ev: Evidence, cell, stroke_rows=None, mask=None):
    """`(StemViews of the cell's Q.STROKE rows, {row id: row}, other head boxes)`; `([], {}, [])` where the cell has no stroke map."""
    if mask is None:                      # ROADMAP 2.205: owned / contested strokes are never a stem (`_owner_mask`)
        mask = _owner_mask(ev.verdict(Q.STROKE_OWNER, subject=cell)) if _owner_on() else {}
    ck = (cell.to_key() if hasattr(cell, "to_key") else str(cell), bool(mask))
    if _STEM_MEMO[0] is ev.log and _STEM_MEMO[1] == ck:
        return _STEM_MEMO[2], _STEM_MEMO[3], _STEM_MEMO[4]
    from ..record import STROKE_GLYPH_BASE
    from .. import stem_strokes as _SS
    views, rows = [], {}
    for r in (stroke_rows if stroke_rows is not None else ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)):
        g = getattr(r.subject, "glyph", None)
        d = r.detail or {}
        box = d.get("stroke_box")
        if g is None or not (STROKE_GLYPH_BASE <= g < 400_000) or not box or len(box) < 4:
            continue
        es = d.get("end_steps_from_top")
        ends = d.get("ends")
        steps = None
        if isinstance(es, (list, tuple)) and len(es) == 2:
            flipped = isinstance(ends, (list, tuple)) and len(ends) == 4 and ends[1] > ends[3]
            steps = (float(es[1]), float(es[0])) if flipped else (float(es[0]), float(es[1]))
        views.append(_SS.StemView(
            ordinal=g - STROKE_GLYPH_BASE, kind=mask.get(g - STROKE_GLYPH_BASE, str(r.value)), box=tuple(float(v) for v in box[:4]),
            length=float(d.get("length_spaces") or 0.0), thickness=float(d.get("thickness_spaces") or 0.0),
            sagitta=d.get("sagitta_spaces"), angle=float(d.get("angle_deg") or 0.0),
            touches=tuple((int(a), float(b)) for a, b in (d.get("touches") or ())),
            space_px=float(d.get("staff_space_local_px") or 0.0), row_id=r.id, end_steps=steps,
            ends=(tuple(float(v) for v in ends) if isinstance(ends, (list, tuple)) and len(ends) == 4 else None)))
        rows[r.id] = r
    heads = [hb for hb in (_xywh_head(h.value) for h in _heads_in(ev, cell)) if hb is not None] if views else []
    _STEM_MEMO[:] = [ev.log, ck, views, rows, heads]
    return views, rows, heads


def _whole_head(ev: Evidence) -> bool:
    """The detector's own box name says whole / double whole (read off `Q.GLYPH_BOX`, which every caller declares)."""
    box = ev.rows(Q.GLYPH_BOX)
    v = box[-1].value if box else None
    return isinstance(v, (list, tuple)) and bool(v) and str(v[0]).lower().startswith(("noteheadwhole", "noteheaddoublewhole"))


def _read_stem(ev: Evidence, head_box, views, rows, heads):
    """`(StemReading, views, rows)` from already-built stroke views, or `None` (flag off, no head box, no map, no staff space)."""
    if not stems_from_strokes_enabled() or head_box is None or not views:
        return None
    from .. import stem_strokes as _SS
    sps = sorted(v.space_px for v in views if v.space_px > 0)
    space = sps[len(sps) // 2] if sps else 0.0
    if space <= 0:
        return None
    return _SS.head_stem(views, head_box, space, whole_head=_whole_head(ev), other_heads=heads), views, rows


def _stem_reading(ev: Evidence, cell, head_box):
    """`_read_stem` over the cell's own `Q.STROKE` rows."""
    if not stems_from_strokes_enabled() or head_box is None:
        return None
    views, rows, heads = _stem_views(ev, cell)
    return _read_stem(ev, head_box, views, rows, heads)


def _stroke_stem_row(cand, rows):
    """A stand-in for a `Q.STEM` row built from the stroke row(s) of an accepted stem candidate: same row id as the first stroke (so a
    verdict cites a row the record holds), `value` the stem box, `detail` says where it came from."""
    import dataclasses
    r0 = rows[cand.row_ids[0]]
    return dataclasses.replace(
        r0, quantity=Q.STEM, value=tuple(float(v) for v in cand.box),
        detail={"from_stroke": True, "stroke_rows": list(cand.row_ids), "direction": cand.direction, "length_spaces": cand.length_sp,
                "tip_end": cand.tip_end, "tip_step": cand.tip_step, "merged": cand.merged})


def _head_stems(ev: Evidence, cell, head_box, stems):
    """`(own stems, info)`. With the flag OFF, or no stroke map in the cell: `(_stems_on(head_box, stems), None)` -- today, exactly.
    Otherwise the stroke reading is set against the finder's (see the block comment above) and `info` records the settlement:
    `state`, `settled` (`agrees` / `gained` / `old_refused` / `map_silent` / `disagree` / `no_stem` / ...), `disagree` (a reason when the
    caller must abstain), the candidates."""
    old = _stems_on(head_box, stems) if head_box is not None else []
    got = None
    if head_box is not None:
        views_, rows_, heads_ = _stem_views(ev, cell)          # the cell's Q.STROKE rows
        got = _read_stem(ev, head_box, views_, rows_, heads_)
    if got is None:
        return old, None
    rd, views, rows = got
    info: Dict[str, Any] = {"state": rd.state, "reason": rd.reason, "finder_stems": len(old),
                            "candidates": [{"rows": list(c.row_ids), "side": c.side, "direction": c.direction, "why": c.why or "stem",
                                            "length_sp": c.length_sp, "gap_sp": c.gap_sp} for c in rd.candidates]}

    def ordinal_of(o):
        b = _xywh(o)
        sv = _BS.find_stem_stroke(views, b) if b is not None else None
        if sv is None and b is not None:          # a vertical longer than any stem (a barline) is no `find_stem_stroke` match: look for it too
            best, ov = None, 0.0
            for v in views:
                if v.kind == "vertical" and v.box[0] <= b[0] + b[2] and v.box[0] + v.box[2] >= b[0]:
                    o_y = min(v.box[1] + v.box[3], b[1] + b[3]) - max(v.box[1], b[1])
                    if o_y > ov:
                        best, ov = v, o_y
            sv = best if best is not None and ov >= 0.5 * b[3] else None
        return sv.ordinal if sv is not None else None

    if rd.state in ("stem", "two_stems"):
        chosen, taken, gained = [], set(), []
        for c in rd.stems:
            hit = next((o for o in old if o.id not in taken and ordinal_of(o) in c.ordinals), None)
            if hit is not None:
                chosen.append(hit)
                taken.add(hit.id)
            else:
                chosen.append(_stroke_stem_row(c, rows))
                gained.append(list(c.row_ids))
        refused, silent = [], []
        for o in old:
            if o.id in taken:
                continue
            ordn = ordinal_of(o)
            cand = next((cc for cc in rd.candidates if ordn is not None and ordn in cc.ordinals), None)
            if cand is not None and cand.why not in ("", "bridged"):
                refused.append({"row": o.id, "why": cand.why})
            else:
                silent.append(o.id)
        info["gained"], info["old_refused"] = gained, refused
        info["directions"] = [c.direction for c in rd.stems]
        if silent:
            info["disagree"] = "finder_stem_is_not_a_stroke_beside_the_head"
            info["settled"] = "disagree"
        else:
            info["settled"] = "old_refused" if refused else "gained" if gained and not taken else "agrees"
        return chosen, info
    if rd.state in ("wrong_side", "through_head", "barline", "unanchored", "ambiguous"):
        # Only a POSITIVE refusal of the finder's own stem (it is a stroke the convention names wrong-sided, or a barline) is a disagreement.
        # `through_head` / `unanchored` / `ambiguous` are the map saying it cannot tell (tilted stems, tall cluster boxes, a neighbour's stroke
        # inside the box): the finder's stem stands as today (rule 8 both ways), recorded as `map_cannot_tell`.
        positive = []
        for o in old:
            ordn = ordinal_of(o)
            cand = next((cc for cc in rd.candidates if ordn is not None and ordn in cc.ordinals), None)
            if cand is not None and cand.why in ("wrong_side", "barline"):
                positive.append({"row": o.id, "why": cand.why})
        if positive:
            info["disagree"] = "finder_stem_but_" + positive[0]["why"]
            info["old_refused"] = positive
            info["settled"] = "disagree"
        elif old:
            info["settled"] = "map_cannot_tell"
        else:
            info["settled"] = "no_stem_candidate_only"          # strokes touch the head but none is its stem: shown, never invented (rule 6)
        return old, info
    info["settled"] = "map_silent" if rd.state in ("no_stem", "bridged") else rd.state
    return old, info


def _bridged_from_strokes(ev: Evidence, cell, head_box, old_bridged):
    """ROADMAP 2.161 on strokes: `(stem row, reading)` where the stroke map shows a stem standing a hair beside the head's box on its
    engraving side, with no head in the gap; `old_bridged` (the GATHER ink reading, kept for the box extension) must name the same stem if
    it speaks at all. None otherwise (the finder's bridge, if any, is dropped: the two disagree)."""
    got = _stem_reading(ev, cell, head_box)
    if got is None:
        return old_bridged
    rd, _views, rows = got
    if rd.state != "bridged":
        return None if old_bridged is not None and rd.state in ("stem", "two_stems") else old_bridged if rd.state == "no_stem" else None
    c = rd.stems[0]
    if old_bridged is not None:
        want = [float(v) for v in (old_bridged[1].get("stem_box") or [])]
        if len(want) != 4 or any(abs(a - b) > 0.5 for a, b in zip(c.box, want)):
            return None
    sb = dict(old_bridged[1]) if old_bridged is not None else {}
    sb.update({"side": c.side, "gap_sp": c.gap_sp, "stem_box": [round(float(v), 2) for v in c.box], "from_stroke": True,
               "stem_below": c.direction == "down", "stem_above": c.direction == "up"})
    sb.setdefault("bridge_rows", None)
    return _stroke_stem_row(c, rows), sb


#: A stroke is AT a stem's tip when its tip-side edge is at most this far inward of the stem's end (the first hook / beam level starts there);
#: each further level within `TIP_LEVEL_GAP_SPACES` of the last (a 16th's second hook is ~0.6-0.9 sp in). Geometry from the stacking convention
#: (`beam_strokes`: level 1 at the tip, 2 at ~0.9), not fitted; the 2.204 measure is the staff-line remnants it refuses.
TIP_START_SPACES = 0.6
TIP_LEVEL_GAP_SPACES = 1.1


#: ROADMAP 2.284 r7 (`OMR_PAGE_LEDGER_OWNS`): a BAR (wider than any head, a flat run) that a HEAD box owns is not "another mark's ink" at a stem tip. Litolff
#: p2 2/1/5/13/0: a noteheadDoubleWholeInSpace box over a printed beam (head_lens, 2.1 x 0.56 sp) carried by the page ledger into the neighbour
#: staff's cell turned the beam into "owned ink" and the tip into "clean": a quarter, where the print has a beam (Sean: eighth). A bar at the tip
#: owned by a head cannot be told from a beam: it stays at the tip (the GATHER word stands, rule 8). Round head blobs are ignored as before.
TIP_BAR_MIN_SPACES = 1.8
TIP_BAR_ASPECT_MIN = 2.5


def _head_owned_bar(v, family: Optional[str], sp: float) -> bool:
    from .. import page_ledger as _PL
    if not _PL.enabled() or family != "head" or sp <= 0:
        return False
    w, h = float(v.box[2]), float(v.box[3])
    return w >= TIP_BAR_MIN_SPACES * sp and w >= TIP_BAR_ASPECT_MIN * max(h, 1e-6)


def _tips_from_strokes(ev: Evidence, cell, own_stems, ignore_owned: bool = False):
    """`(observation-like rows, abstention-like rows)` standing in for `Q.STEM_TIP_INK` -- one per (own stem, end) -- read off the stroke
    map, or `None` where there is no stroke map in the cell (the caller then reads the GATHER rows as today). Row shapes follow
    `gather._observe_stem_tip_ink`: detail `end`, `stem_row_id`, `hooks`, `hooks_min`, `hooks_max`, `tip_disagree`; an abstention's
    `why` is one of `TIP_UNREAD_REASONS` / `ink_not_flag_shaped`.

      hook strokes at the tip of a stem no spanning beam touches  -> True, counted (`hooks` = the levels; a hook_or_stub: bracketed 1..2)
      a beam / beam stub at the tip, or a stem that carries a beam  -> abstains `runs_on`   (a beam leaves the tip: not a flag, not clean)
      any OTHER stroke within reach of the tip                      -> abstains `occupied`  (cannot tell: never read as a clean tip)
      nothing at the tip                                            -> False (clean)"""
    views, rows, _heads = _stem_views(ev, cell)
    if not views:
        return None
    import types
    role = _BS.roles(views)
    obs, ab = [], []
    # ROADMAP 2.235 (`ignore_owned`): a stroke `Q.STROKE_OWNER` DECIDED to another mark (kind `owned`: a dot, a slur/tie, an accidental, a
    # word/dynamic, a head) is that mark's ink, not a flag and not a beam: it is left out of what stands at the tip, and its owner family
    # is named in the row (`claims_ignored`). A CONTESTED stroke (kind `contested`) and an unclaimed one are not left out (rule 8).
    fams = _owner_families(ev.verdict(Q.STROKE_OWNER, subject=cell)) if ignore_owned else {}
    for st in own_stems:
        b = _xywh(st)
        if b is None:
            continue
        sv = _BS.find_stem_stroke(views, b)
        if sv is None:
            continue
        members = {sv.ordinal}
        if (st.detail or {}).get("merged"):
            for rid in (st.detail or {}).get("stroke_rows") or ():
                members |= {v.ordinal for v in views if v.row_id == rid}
        sp = sv.space_px if sv.space_px > 0 else 1.0
        for end, side in (("top", "up"), ("bottom", "down")):
            tr = _BS.tip_reading(views, role, sv, side)
            tip_y = b[1] if side == "up" else b[1] + b[3]
            # What stands AT the tip. A stroke is at the tip only if it STARTS there (its tip-side edge within `TIP_START_*` of the stem's
            # end) or continues such a stroke inward level by level (each level within `TIP_LEVEL_GAP_SPACES` of the last). Measured 2.204
            # (Brahms, the 4 dotted quarters it narrowed): 1.9-sp staff-line remnants touching the stem 2-5 spaces from its tip are inside the
            # 3.3-sp tip window and were read as flags/stubs. They are not at the tip, and say nothing about it.
            cand = []
            ignored = []
            for v in views:
                if v.ordinal in members or v.kind == "vertical":
                    continue
                if not (v.box[0] <= b[0] + b[2] + 0.3 * sp and v.box[0] + v.box[2] >= b[0] - 0.3 * sp):
                    continue
                s_in = (v.box[1] - tip_y) / sp if side == "up" else (tip_y - (v.box[1] + v.box[3])) / sp
                if -_BS.TIP_OUTWARD_SPACES <= s_in <= _BS.TIP_INWARD_SPACES:
                    if ignore_owned and v.kind == "owned" and not _head_owned_bar(v, fams.get(v.ordinal), sp):
                        ignored.append(fams.get(v.ordinal) or "owned")
                        continue
                    cand.append((s_in, v))
            chain, last = [], None
            for s_in, v in sorted(cand, key=lambda t: t[0]):
                if (last is None and s_in <= TIP_START_SPACES) or (last is not None and s_in <= last + TIP_LEVEL_GAP_SPACES):
                    chain.append(v)
                    last = s_in
            at_tip = {v.ordinal for v in chain}
            near = chain
            hooks = [o for o in tr["hooks"] if o in at_tip]
            beams = [o for o in tr["beams"] if o in at_tip]
            stubs = [o for o in tr["stubs"] if o in at_tip]
            ids = [sv.row_id] + [v.row_id for v in near]
            base = {"end": end, "stem_row_id": st.id, "tip_y": tip_y, "stroke_rows": ids}
            if ignore_owned:
                base["claims_ignored"] = sorted(ignored)
                base["claims_left"] = len(near)
            stub_roles = {str(role[o]["role"]) for o in stubs}
            if beams or (tr["stem_beamed"] and (stubs or hooks)) or "beam_stub" in stub_roles:
                ab.append(types.SimpleNamespace(id=sv.row_id, value=None, detail={**base, "why": "runs_on"}))
            elif hooks and not stubs:
                obs.append(types.SimpleNamespace(id=sv.row_id, value=True, detail={**base, "hooks": len(hooks), "hooks_min": len(hooks),
                                                                                     "hooks_max": len(hooks), "tip_disagree": False}))
            elif hooks or stubs:
                n = len(hooks)
                obs.append(types.SimpleNamespace(id=sv.row_id, value=True, detail={**base, "hooks": None, "hooks_min": max(1, n),
                                                                                     "hooks_max": max(2, n + len(stubs)), "tip_disagree": False}))
            elif near:
                ab.append(types.SimpleNamespace(id=sv.row_id, value=None, detail={**base, "why": "occupied"}))
            else:
                obs.append(types.SimpleNamespace(id=sv.row_id, value=False, detail={**base, "hooks": 0, "tip_disagree": False}))
    return obs, ab


#: ROADMAP 2.235 (Sean 2026-10-30: "I don't want to undo gather changes - I want to rework later stages to function better with the new
#: info"). The stem-tip readers consult the CLAIMS. Default OFF (`1`/`true`/`yes`/`on` enables) until Sean's tiles.
TIPS_HONOUR_CLAIMS_ENV = "OMR_TIPS_HONOUR_CLAIMS"
#: the GATHER tip window's cannot-tell words a claim can explain. `occupied` = a detection box covers ink attached to the tip; the rest are
#: the window's SHAPE words on raster ink (`crosses_both_sides` 55 of 104 Brahms narrowed tips, `runs_on` 21, `no_room` 10, ...): the window
#: cannot say WHOSE ink it saw, and a dot or a slur end beside the stem is ink on both sides / running on. The stroke map can: the word is
#: replaced only where, with the strokes decided to another mark left out, nothing stands at the tip (and at least one was left out).
#: `head_at_this_end` (a head, not ink) is not explained.
TIP_CLAIMS_EXPLAIN = ("occupied", "crosses_both_sides", "runs_on", "ink_not_flag_shaped", "ink_past_the_tip", "no_room",
                      "lines_take_the_window")


def tips_honour_claims_enabled() -> bool:
    """`OMR_TIPS_HONOUR_CLAIMS`, default ON (Sean 2026-10-30, tiles 12/12); an explicit 0/false/no/off disables."""
    return os.environ.get(TIPS_HONOUR_CLAIMS_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _owner_families(verdict) -> Dict[int, str]:
    """`{ordinal: family}` for the strokes a cell's `Q.STROKE_OWNER` verdict DECIDED (state decided / merged); `{}` otherwise."""
    from . import stroke_owner as _SOA
    if not _SOA.enabled() or verdict is None or not isinstance(getattr(verdict, "value", None), dict):
        return {}
    owned = {int(o) for o in verdict.value.get("owned") or ()}
    st = (getattr(verdict, "detail", None) or {}).get("strokes") or {}
    out = {}
    for o in owned:
        row = st.get(str(o))
        out[o] = str(row[1]) if isinstance(row, (list, tuple)) and len(row) > 1 else "owned"
    return out


_CLAIM_TIPS_MEMO: list = [None, None, None]


def _tips_honouring_claims(ev: Evidence, cell, own_stems):
    """ROADMAP 2.235. `(observations, abstentions, notes)`: the GATHER `Q.STEM_TIP_INK` rows, except that an `occupied` abstention
    (`TIP_CLAIMS_EXPLAIN`) at an (own stem, end) whose tip stands CLEAN once the strokes `Q.STROKE_OWNER` decided to another mark are left
    out (`_tips_from_strokes(ignore_owned=True)`: no hook, no beam, no stub, nothing else starting at the tip) is replaced by a clean
    observation (value False, `witness = "claims"`). Everything else is the GATHER row as it was: a contested or unclaimed stroke at the tip, a
    hook, a beam, an unreadable stem keep the abstention (rule 8). `notes` = `{(stem row id, end): {...}}` for every `occupied` abstention
    looked at: what GATHER said, which owner families were left out, how many strokes remain, whether it was converted."""
    key = (cell.to_key() if hasattr(cell, "to_key") else str(cell), tuple(sorted(s.id for s in own_stems)))
    if _CLAIM_TIPS_MEMO[0] is ev.log and _CLAIM_TIPS_MEMO[1] == key:
        return _CLAIM_TIPS_MEMO[2]
    obs = list(ev.rows(Q.STEM_TIP_INK, scope=Scope.SELF_AND_ANCESTORS, subject=cell))
    ab = list(ev.refusals(Q.STEM_TIP_INK, scope=Scope.SELF_AND_ANCESTORS, subject=cell))
    ids = {s.id for s in own_stems}
    todo = [a for a in ab if (a.detail or {}).get("why") in TIP_CLAIMS_EXPLAIN and (a.detail or {}).get("stem_row_id") in ids]
    notes: Dict[Any, Any] = {}
    if todo:
        got = _tips_from_strokes(ev, cell, own_stems, ignore_owned=True)
        seen = {}
        if got is not None:
            for r in list(got[0]) + list(got[1]):
                seen[((r.detail or {}).get("stem_row_id"), (r.detail or {}).get("end"))] = r
        keep = []
        for a in ab:
            if a not in todo:
                keep.append(a)
                continue
            k = ((a.detail or {}).get("stem_row_id"), (a.detail or {}).get("end"))
            r = seen.get(k)
            d = (r.detail if r is not None else {}) or {}
            clean = r is not None and r.value is False
            notes[k] = {"gather_why": a.detail.get("why"), "claims_ignored": d.get("claims_ignored"), "claims_left": d.get("claims_left"),
                        "stroke_reading": ("clean" if clean else ("no_stroke_map" if r is None else
                                                                  ("hook" if r.value else str(d.get("why"))))),
                        "converted": bool(clean and d.get("claims_ignored"))}
            if notes[k]["converted"]:
                import types
                obs.append(types.SimpleNamespace(id=r.id, value=False, detail={**d, "witness": "claims", "gather_abstention": a.id}))
            else:
                keep.append(a)
        ab = keep
    res = (obs, ab, notes)
    _CLAIM_TIPS_MEMO[:] = [ev.log, key, res]
    return res


def _tip_obs(ev: Evidence, cell, own_stems):
    """`_tip_obs_filed`, and with ROADMAP 2.714 ON only at the free tip where two stems are filed on one head (`_at_the_free_tip`)."""
    from .. import flag_strokes as _FS
    rows = _tip_obs_filed(ev, cell, own_stems)
    return _at_the_free_tip(ev, cell, own_stems, rows) if _FS.enabled() else rows


def _tip_obs_filed(ev: Evidence, cell, own_stems):
    """The tip rows of the head's own stems: the stroke map's when the flag is on and the cell has a map, else `Q.STEM_TIP_INK` as today
    (2.235, `OMR_TIPS_HONOUR_CLAIMS`: with the `occupied` abstentions the claims explain read as clean)."""
    if stems_from_strokes_enabled():
        got = _tips_from_strokes(ev, cell, own_stems)
        if got is not None:
            return got[0]
    if tips_honour_claims_enabled():
        return _tips_honouring_claims(ev, cell, own_stems)[0]
    return ev.rows(Q.STEM_TIP_INK, scope=Scope.SELF_AND_ANCESTORS, subject=cell)


def _tip_abs(ev: Evidence, cell, own_stems):
    if stems_from_strokes_enabled():
        got = _tips_from_strokes(ev, cell, own_stems)
        if got is not None:
            return got[1]
    if tips_honour_claims_enabled():
        return _tips_honouring_claims(ev, cell, own_stems)[1]
    return ev.refusals(Q.STEM_TIP_INK, scope=Scope.SELF_AND_ANCESTORS, subject=cell)


# ════════════════════════════════════════════════════════════════════════════
# ROADMAP 2.243 (Sean 2026-10-30: "I don't want to undo gather changes - I want to rework later stages to function better with the new
# info"; the precedent is 2.235 above). TWO MORE READERS CONSULT THE CLAIMS, each behind its own flag, LANDED ON 2026-10-30 after Sean's tiles
# (default ON; docs/flags-2026-09.md): the augmentation-dot ROLE reader (`OMR_DOTS_HONOUR_CLAIMS`) and the beam reader (`OMR_BEAMS_HONOUR_CLAIMS`).
# Both read the cell's `Q.STROKE_OWNER` verdict (strokes DECIDED / MERGED to a mark) and the strokes the box stands on; neither measures
# anything new and neither has a cut-off. A stroke that is CONTESTED, unclaimed, or the reader's own kind's stays as it was (rule 8).
# ════════════════════════════════════════════════════════════════════════════
DOTS_HONOUR_CLAIMS_ENV = "OMR_DOTS_HONOUR_CLAIMS"
#: owner families whose ink a DOT box may legitimately stand on: a dot's own family and the other small-mark family (a staccato is `mark`).
DOT_OWN_FAMILIES = ("dot", "mark")
def dots_honour_claims_enabled() -> bool:
    """`OMR_DOTS_HONOUR_CLAIMS`, default ON (ROADMAP 2.243; Sean 2026-10-30, tiles 12/12); an explicit 0/false/no/off disables."""
    return os.environ.get(DOTS_HONOUR_CLAIMS_ENV, "").strip().lower() not in ("0", "false", "no", "off")


# ════════════════════════════════════════════════════════════════════════════
# ROADMAP 2.260a M0 (flag `OMR_STROKE_CUT_FACT`, default ON, deny-list; GATHER files the fact, `stroke_map.stroke_cut_fact_enabled`) -- A STROKE THE CELL CUT IS
# NOT A THIN STROKE. The honest form of the parked 2.259 patch: the fact is on the stroke (`cut`: the cell-crop edges its ink reaches, page border
# ignored), not re-derived from a band. A reader that would refuse the stroke on its THICKNESS or on a level it did not see says CANNOT TELL (rule 8)
# and counts it (`beam_cut_kept` in the verdict); the stroke is then judged only by the tests that do not read its thickness (stems at its ends,
# straightness, through-heads). It never supplies a value (CLAUDE §4: an eighth only on a flag or beam read on its stem).
# ════════════════════════════════════════════════════════════════════════════
STROKE_CUT_FACT_ENV = "OMR_STROKE_CUT_FACT"


def _dot_ink_owned_elsewhere(ev: Evidence, cell) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.243. `{"strokes": [...], "families": [...], "rows": [...]}` where EVERY stroke this dot box stands on (`Q.GLYPH_STROKES`,
    at least the register's cover share inside the box) was DECIDED or MERGED by `Q.STROKE_OWNER` to a mark that is not a dot's own
    family: the box is a slur's tip, a hairpin's end, a word's full stop, an accidental's piece -- not a dot and not a staccato. `None`
    (the box stays a dot candidate, as before) where it stands on no filed stroke, on ink nobody claimed, on a CONTESTED stroke, or on
    any stroke a dot / staccato owns (rule 8: "cannot tell" is not "not a dot")."""
    rows = ev.rows(Q.GLYPH_STROKES)
    if not rows or not isinstance(rows[-1].value, (list, tuple)) or not rows[-1].value:
        return None
    verdict = ev.verdict(Q.STROKE_OWNER, subject=cell)
    fam = _owner_families(verdict)
    if not fam:
        return None
    ords = [int(o) for o in rows[-1].value]
    got = [fam.get(o) for o in ords]
    if any(g is None or g in DOT_OWN_FAMILIES for g in got):
        return None
    return {"strokes": ords, "families": sorted(set(got)), "rows": [rows[-1].id] + ([verdict.id] if verdict is not None else [])}


def stem_reach_equivalent(ev: Evidence, stroke_rows=None, mask=None):
    """What `Q.HEAD_STEM_REACH` told `ownership._stem_owner`, read off the stroke map for THIS glyph: `{"way", "tip_y_page", "head_box_page",
    "ext", "rows"}` or `None` (silent: flag off, no map, no single stem). Page px by the head box's own scale (canonical -> page)."""
    if not stems_from_strokes_enabled():
        return None
    cell = ev.subject.at(Kind.CELL)
    box = ev.rows(Q.GLYPH_BOX)
    if not box:
        return None
    hb = _xywh_head(box[-1].value)
    page = (box[-1].detail or {}).get("bbox_page_px")
    views_, rows_, heads_ = _stem_views(ev, cell, stroke_rows, mask)
    got = _read_stem(ev, hb, views_, rows_, heads_)
    if got is None or not page or len(page) < 4:
        return None
    rd = got[0]
    if rd.state != "stem" or len(rd.stems) != 1 or rd.stems[0].tip_y is None:
        return None
    c = rd.stems[0]
    scale = (float(page[3]) - float(page[1])) / hb[3] if hb[3] > 0 else 0.0
    if scale <= 0:
        return None
    return {"way": c.direction, "tip_y_page": float(page[1]) + (c.tip_y - hb[1]) * scale, "head_box_page": [float(v) for v in page[:4]],
            "ext": c.from_head_sp, "rows": list(c.row_ids)}


# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
# ROADMAP 2.634 (flag `OMR_BEAM_ON_THE_STEM_KEEPS_THE_HEAD_BLACK`, LANDED ON 2026-12-24, default ON, a deny-list: unset or empty = ON, 0/false/no/off disables). A BEAM ON THE STEM KEEPS THE NOTEHEAD BLACK --
# UNLESS IT IS A TREMOLO. STAGED ADJUDICATE, `adjudicate_duration` only.
#
# SEAN (2026-12-23, asked whether to start this lane): "Start the Beamon stems keeps noteheads black unless it is tremolando." His 2026-09-30
# convention (2.43): "open noteheads are never beamed except tremolo". OURS: the rule below is that convention read the other way.
#
# THE RULE, as a musician says it: a note whose stem carries a beam is a black note -- a beam joins the stems of eighths and shorter, and a half
# note is never beamed. NEVER a tremolo: (a) a stroke across ONE stem (a tremolo slash, `Q.STEM_SLASH` on this head's stem) -- the hollow head
# stays hollow; (b) a TWO-NOTE TREMOLO -- bars drawn between two HOLLOW heads -- both stay hollow. THE BOUNDARY: a beam is a bar whose ink is
# joined to THIS stem's ink and to ANOTHER stem's ink (the one beam count's beam-role strokes: horizontal, thick as a beam, touching two stems),
# and at least one head on another stem of that beam is black by its OWN fill (the detector's black class, its own ink read black, nothing of
# it read hollow). Where every head on the beam reads hollow it is a two-note tremolo, or cannot be told: the rule is silent and the heads keep
# today's reading. Never where the beam count is a range or silent (the count must be read, a whole number of beams); never from a beam count
# read off the page alone with no beam ink at the stem.
#
# CAUSE (Probe BV rounds 1-3, loss-ledger FINDINGS): the head's FILL is read before the beams (2.148 / 2.220); once a black head reads hollow
# (worn ink, a white speck, a staff line through it) 2.43 set its beam count to ZERO, so the beam joined to its stem -- a witness from ANOTHER
# mark -- was thrown away before the two were weighed; `stem_value` then made the whole stem a half and `share_stem_value` wrote that on every
# stem-mate.
#
# WHERE EACH VALUE IS READ: the beam's joining from INK (the stroke map's beam-role strokes and the stems their ink touches, `beam_strokes.roles`;
# each head's stem by `beam_strokes.stems_by_ink`, the stem whose ink touches the head's ink); each head's fill from its own INK (`Q.NOTEHEAD_INK`
# interior white, `Q.HEAD_INK`); the tremolo stroke from `Q.STEM_SLASH` (the stem row is matched to the head's stem as GATHER filed it: a box only
# says which stem row to read). WRITTEN READ (plain): the beam is the evidence a note is an eighth (CLAUDE section 4, "a flag or beam read on its
# stem"), the convention is his, and a second head on the beam is black by its own ink; the fill reading it overrode is kept on the verdict with
# its margin (`beam_keeps_head_black.fill_overridden`).
# ═══════════════════════════════════════════════════════════════════════════════════════════════════════════════════════
BEAM_KEEPS_HEAD_BLACK_ENV = "OMR_BEAM_ON_THE_STEM_KEEPS_THE_HEAD_BLACK"
BEAM_KEEPS_HEAD_BLACK_KEY = "beam_keeps_head_black"
BEAM_KEEPS_HEAD_BLACK_REASON = "beam_joined_to_its_stem"


def beam_keeps_head_black_enabled() -> bool:
    """`OMR_BEAM_ON_THE_STEM_KEEPS_THE_HEAD_BLACK` (ROADMAP 2.634), default ON, LANDED ON 2026-12-24 (deny-list: unset or empty = ON; 0/false/no/off
    disables). A head read hollow whose own stem carries a beam joined to another stem's black head is a black head. ADJUDICATE only."""
    return os.environ.get(BEAM_KEEPS_HEAD_BLACK_ENV, "1").strip().lower() not in ("0", "false", "no", "off")


def black_by_its_own_fill(cls: str, ink_detail: Optional[Dict[str, Any]], head_ink_value: Optional[str]) -> Dict[str, Any]:
    """2.634, pure: is a head black by its OWN fill? The detector's black class (`cls`), a black reading of its own ink (2.148's interior white
    read black in `ink_detail`, the `Q.NOTEHEAD_INK` detail, or the trimmed head `Q.HEAD_INK` read "filled"), and NO reading of its ink hollow.
    `{"black": bool, "why", ...}` with what was read."""
    cls = str(cls or "")
    out: Dict[str, Any] = {"class": cls, "interior": None, "head_ink": head_ink_value, "black": False}
    if not cls.startswith("noteheadBlack"):
        out["why"] = "not_a_black_class"
        return out
    fill = None
    d = ink_detail or {}
    iw = d.get("interior_white")
    if isinstance(iw, dict) and iw.get("rows_read"):
        share = float(iw.get("rows_share") or 0.0)
        fill = ("hollow" if share >= HEAD_INTERIOR_WHITE_HOLLOW_MIN else "black" if share <= HEAD_INTERIOR_WHITE_FILLED_MAX else None)
        out["interior"] = {"fill": fill, "rows_share": round(share, 4)}
    if d and _ink_reads_decisively_hollow(d):
        out["why"] = "its_ink_reads_hollow"
        return out
    if fill == "hollow" or head_ink_value == "hollow":
        out["why"] = "its_ink_reads_hollow"
        return out
    if fill == "black" or head_ink_value == "filled":
        out["black"] = True
        out["why"] = "its_ink_reads_black"
        return out
    out["why"] = "its_fill_unread"
    return out


def beam_keeps_the_head_black(one_beam: Optional[Dict[str, Any]], views: Sequence[Any], own_extra: Sequence[int], slashed: Sequence[Any],
                              heads: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """2.634, pure: does a beam joined to this head's own stem, and to another stem whose head is black by its own fill, keep this head black?

    `one_beam`: the one beam count for the head (`_one_beam_count`); `views`: the cell's stroke map (`beam_strokes.StrokeView`s); `own_extra`: cell
    stroke ordinals that are pieces of this head's stem read off the page (2.386); `slashed`: the `Q.STEM_SLASH` rows (ids) reading a tremolo stroke
    on this head's stem; `heads`: the bar's other kept heads, each `{"head": key, "box": (x, y, w, h), "fill": black_by_its_own_fill(...)}`.
    Returns `{"acted": bool, "why": str, ...}` with every fact read either way (a refusal says how close it came). Decides nothing itself."""
    out: Dict[str, Any] = {"acted": False, "rule": BEAM_KEEPS_HEAD_BLACK_REASON}
    if one_beam is None or one_beam.get("state") != "read":
        out["why"] = "beam_count_not_read"
        return out
    certain = int(one_beam.get("certain") or 0)
    out["levels"] = certain
    if certain < 1:
        out["why"] = "no_beam_counted"
        return out
    stems = [st for st in one_beam.get("stems") or () if st.get("stem_beamed") and st.get("beam_ink") and int(st.get("certain") or 0) >= 1]
    if not stems:
        out["why"] = "no_beam_ink_at_its_stem"
        return out
    # NEVER (a): a tremolo stroke across this head's own stem
    if slashed:
        out["why"] = "tremolo_stroke_on_its_stem"
        out["stem_slash_rows"] = list(slashed)
        return out
    if not views:
        out["why"] = "no_strokes_in_cell"
        return out
    # the beam: a beam-role stroke (horizontal, thick as a beam, its ink touching two stems) on this stem's ink
    role = _BS.roles(views, face_join=True, trough=True, one_count=True)
    beam_ords = sorted({int(o) for st in stems for o in st.get("beam_ink") or () if (role.get(int(o)) or {}).get("role") == "beam"})
    out["beam_strokes"] = beam_ords
    if not beam_ords:
        out["why"] = "no_beam_role_stroke"
        return out
    own = {int(st["stem"]) for st in stems if "page" not in st and st.get("stem") is not None} | {int(o) for o in own_extra}
    beam_stems = sorted({int(j) for o in beam_ords for j in (role.get(o) or {}).get("stem_ordinals") or ()})
    others = {j for j in beam_stems if j not in own}
    out["beam_stems"] = beam_stems
    out["own_stem"] = sorted(own)
    if not others:
        out["why"] = "beam_joins_no_other_stem"
        return out
    # ...and ANOTHER stem's ink, where a head stands whose stem (by ink: the stem touching the head's ink) is that stem
    beam_set = set(beam_ords)
    mates: List[Dict[str, Any]] = []
    for h in heads:
        found = _BS.stems_by_ink(views, h["box"], None)
        on_beam = [s for s, _sd in found.get("stems") or ()
                   if s.ordinal not in own and (s.ordinal in others or any(j in beam_set for j, _c in s.touches))]
        if on_beam:
            mates.append({"head": h["head"], "stem": on_beam[0].ordinal, **(h.get("fill") or {})})
    out["heads_on_the_beam"] = mates
    if not mates:
        out["why"] = "no_other_head_on_the_beam"
        return out
    # NEVER (b): every head on the beam reads hollow -- a two-note tremolo, or cannot tell: silent, today's reading stands
    if not any(m.get("black") for m in mates):
        out["why"] = "every_head_on_the_beam_reads_hollow"
        return out
    out["acted"] = True
    out["why"] = "a_beam_joined_to_its_stem"
    out["black_mate"] = next(m["head"] for m in mates if m.get("black"))
    return out


def _beam_keeps_head_black_inputs(ev: Evidence, cell, head_box, one_beam: Optional[Dict[str, Any]], stem_rows: Sequence[Any]
                                  ) -> Dict[str, Any]:
    """2.634: what `beam_keeps_the_head_black` reads, off the record: the cell's stroke map, the page-stem pieces, the tremolo strokes on this head's
    stem (`Q.STEM_SLASH`: the GATHER stem row is matched to the head's stem by its row id, else by its column -- a box says which row to read, the
    stroke count is the reader's), and the bar's other kept heads with their own fill."""
    stems = [st for st in (one_beam or {}).get("stems") or () if st.get("stem_beamed") and st.get("beam_ink")]
    ids = {getattr(r, "id", None) for r in stem_rows}
    sboxes = [st.get("stem_box") for st in stems if st.get("stem_box")]
    slashed: List[str] = []
    if stems:
        stem_by_id = {r.id: r for r in ev.rows(Q.STEM, scope=Scope.SELF_AND_ANCESTORS, subject=cell)}
        for r in ev.rows(Q.STEM_SLASH, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
            try:
                n = int(r.value or 0)
            except (TypeError, ValueError):
                n = 0
            if n < 1:
                continue
            sid = (r.detail or {}).get("stem_row_id")
            srow = stem_by_id.get(sid)
            sb = _xywh(srow) if srow is not None else None
            if sid in ids or (sb is not None and any(b[0] <= sb[0] + sb[2] and sb[0] <= b[0] + b[2] for b in sboxes)):
                slashed.append(r.id)
    views = _stroke_views(ev, cell, page_beams=True) if stems else []
    own_extra: List[int] = []
    pst = {int((st.get("page") or {}).get("stem")) for st in stems if (st.get("page") or {}).get("stem") is not None}
    if pst:
        # 2.386: a stem read off the page's strokes; its pieces in this cell's map are the cell strokes linked to it
        from ..record import STROKE_GLYPH_BASE
        for r in ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
            ln = (r.detail or {}).get("page_stroke")
            if ln and int(ln[0]) in pst:
                own_extra.append(r.subject.glyph - STROKE_GLYPH_BASE)
    heads: List[Dict[str, Any]] = []
    if stems and views and head_box is not None:
        for r in _heads_in(ev, cell):
            if r.subject == ev.subject:
                continue
            nv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
            hb = _xywh_head(r.value)
            if hb is None or nv is None or nv.outcome is not Outcome.DECIDED or nv.value is not False or tuple(hb) == tuple(head_box):
                continue
            cls = next((str(x.value) for x in ev.rows(Q.NOTEHEAD_CLASS, subject=r.subject)), "")
            ink = ev.rows(Q.NOTEHEAD_INK, subject=r.subject)
            hi = ev.rows(Q.HEAD_INK, subject=r.subject)
            heads.append({"head": r.subject.to_key(), "box": tuple(hb),
                          "fill": black_by_its_own_fill(cls, (ink[-1].detail or {}) if ink else None, str(hi[-1].value) if hi else None)})
    return {"views": views, "own_extra": own_extra, "slashed": slashed, "heads": heads}


@decision(
    quantity=Q.DURATION,
    checkable=Checkable.MIXED,
    checked_by=(
        '"bar sum: the durations of one voice in one bar must equal the meter (rhythm_sum_warning -- 111 of 193 scan staves, UNCONSUMED)"',
    ),
    implicates=(Q.DURATION, Q.METER, Q.GLYPH_OWNER, Q.MEASURE_PARTITION,
                Q.TUPLET_RATIO),
    # ⚠️ ROADMAP 2.12b PUTS `Q.STAFF_LINES` AND `Q.STAFF_SPACING` IN
    # `composed_from`, AND THAT IS A CLAIM ABOUT THE VALUE. A `restWhole` and
    # a `restHalf` are the same rectangle one line apart, so for those two
    # classes the staff's own lines are not context -- they are where the
    # VALUE comes from, and the class is the corroborating witness.
    # ⚠️ ROADMAP 2.12c ADDS `Q.DOT_ROLE`: `Q.AUG_DOT` now pools two classes
    # and the VALUE this decision reaches for -- how many dots lengthen the
    # note -- depends on which of its rows the geometry actually placed as an
    # augmentation dot, not on which rows merely carry the class.
    # ⚠️ `Q.GROUP_SYMBOL`/`Q.STAFF_GROUP` JOIN AT ROADMAP 2.27d, same reason
    # `Q.ARC_BOX`/`Q.ARC_KIND` did at 2.25b: `_not_the_neighbours_beam` now
    # asks whether the touched neighbour is a DECIDED brace partner before
    # discounting a cross-staff stroke, so the OUTCOME can depend on a fact
    # about the SYSTEM and the neighbour's own STAFF_GROUP, not only on this
    # glyph's own cell.
    composed_from=(Q.BEAM_STROKE, Q.FLAG, Q.AUG_DOT, Q.DOT_ROLE,
                   Q.NOTEHEAD_CLASS, Q.STEM, Q.REST, Q.STAFF_LINES,
                   Q.STAFF_SPACING, Q.FLAG_IS_NOT_A_FLAG, Q.STEM_DIRECTION,
                   Q.STEM_TIP_INK, Q.NOTEHEAD_INK, Q.GLYPH_OWNER,
                   # 2.319 r2: Q.ARC_BOX / Q.ARC_KIND / Q.GROUP_SYMBOL / Q.STAFF_GROUP / Q.STEM_SLASH / Q.STEM_HEAD_CONTACT left with the bar-crop
                   # beam reader's filters that read them (arc, neighbour staff, slash, head-contact); the one beam count reads none of them.
                   # ⚠️ ROADMAP 2.77b: the head's own stem direction where no
                   # CV stem is attached (`_own_stem_side`), so the beams that
                   # can be its own, and with them the value, depend on it;
                   # and the physical-mark group that says the owner holds a
                   # twin of a contest's losing copy.
                   Q.HEAD_STEM_REACH, Q.MARK_GROUP,
                   # ROADMAP 2.102: a head already REFUSED as a notehead is
                   # never read as a hollow half, and one refused as a mark
                   # that is not a note (a tremolo slash, a meter sign) has no
                   # duration at all.
                   Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
                   # ROADMAP 2.128 (`OMR_DOT_POSITION_JOIN`): which head a dot
                   # lengthens now also asks the dot's and the head's staff
                   # positions (`_attached_dots`).
                   Q.DOT_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION,
                   # ROADMAP 2.318 / 2.319: THE ONE BEAM COUNT reads the stroke map (the stem by ink, the beams at its far end), so the level,
                   # the value, the OUTCOME and the beam group written depend on it.
                   Q.STROKE, Q.GLYPH_STROKES, Q.STROKE_OWNER,
                   # ROADMAP 2.220 m2 (flag `OMR_FILL_FROM_STROKES`): the trimmed head's own fill turns an unread black hollow.
                   Q.HEAD_INK,
                   # ROADMAP 2.402 (`OMR_BEAMS_READ_ON_THE_PAGE`, built OFF, now default ON): the beams the stem's tip carries, read once on the page from the band ink
                   Q.BEAM_INK_AT_STEM,
                   # ROADMAP 2.634 (`OMR_BEAM_ON_THE_STEM_KEEPS_THE_HEAD_BLACK`, LANDED ON 2026-12-24, default ON): a tremolo stroke on the head's stem keeps a hollow head hollow
                   Q.STEM_SLASH,
                   # ROADMAP 2.663 rule C (`OMR_SPECK_IS_NOT_A_DOT`): the dot's own ink on the page and in the cell, and the page's notehead size
                   Q.PAGE_MARK, Q.DOT_STROKE_INK, Q.PAGE_SIZE,
                   # ROADMAP 2.686 (c) (`OMR_DOT_TAIL_IS_NOT_A_DOT`, ON since landing run 11, 2026-12-27): each dot box's own ink height, and the page's own dots
                   Q.MARK_SHAPE),
    scope=Kind.GLYPH,
    # ⚠️ `Q.STEM_SLASH` JOINS AT ROADMAP 2.71: a beam stroke that is a read
    # tremolo slash's own ink is not counted (`_not_a_slash`), so the level,
    # and with it the value and the OUTCOME, depends on it.
    # ⚠️ `Q.ARC_BOX`/`Q.ARC_KIND` JOIN AT ROADMAP 2.25b: a beam stroke
    # standing inside a DECIDED slur/tie's own box is discounted from this
    # note's beam count (`_not_a_decided_arc`) unless it joins >= 2 of this
    # cell's own stems -- so the OUTCOME can depend on facts about a
    # DIFFERENT glyph entirely, and hiding that from `wiring`/`trace` would
    # be exactly the anti-pattern `Q.STEM`'s own comment below names.
    # `Q.WEDGE_BOX` does NOT join: the hairpin class was named and NOT
    # built (Sean, before merge -- see the comment above `_flag_levels_
    # table`, where the removed `_not_inside_a_wedge` used to live).
    # `Q.STEM` itself is ALSO now read at the NEIGHBOURING staff's
    # cell (`_not_the_neighbours_beam`), a second subject this same
    # quantity reaches -- `composed_from` names the QUANTITY, not the
    # subject, so no new entry is needed for that one.
    # ⚠️ `Q.STEM_DIRECTION` JOINED `composed_from` AT ROADMAP 2.18. Under
    # 2.12e it was a `wants` only -- a flag's direction does not touch its
    # hook count, and zero durations moved. 2.18 makes it choose WHICH beam
    # strokes can be this note's (`_on_stem_side`), so the level, and with it
    # the value, now depends on it; declaring otherwise would hide the
    # dependence from `wiring` and `trace`.
    # ⚠️ `Q.STEM_TIP_INK` JOINS IT AT ROADMAP 2.18c, for the same reason: a
    # head that would otherwise DECIDE its head value NARROWS instead where
    # its own stem's tip reads flag-shaped ink the detector never boxed
    # (`_stem_tip_flag_ink`), so the OUTCOME, not only the value, depends on
    # it.
    # ⚠️ `Q.NOTEHEAD_INK` JOINS IT AT ROADMAP 2.23, same reason as
    # `Q.STEM_TIP_INK`: a head that would otherwise DECIDE its head value
    # NARROWS instead where the ink under its OWN box reads decisively
    # hollow against the detector's BLACK class (`_ink_reads_decisively_
    # hollow`).
    # ⚠️ `Q.BEAM_STEM_JOIN` JOINS IT AT ROADMAP 2.38: a stroke `_beam_levels`
    # would otherwise count as merely POSSIBLE (`beams_ambiguous`) is
    # promoted to CERTAIN, or dropped outright, by `_beam_join_witness`'s
    # ink-continuity reading -- so the OUTCOME, not only the value, depends
    # on it, same reason `Q.STEM_TIP_INK` is declared above rather than left
    # a bare `wants`.
    wants=(Q.BEAM_STROKE, Q.FLAG, Q.AUG_DOT, Q.DOT_ROLE, Q.NOTEHEAD_CLASS,
           Q.STEM, Q.TUPLET_RATIO, Q.GLYPH_BOX, Q.REST, Q.CELL_STAFF_SPACE,
           Q.STAFF_LINES, Q.STAFF_SPACING, Q.STEM_DIRECTION,
           Q.FLAG_IS_NOT_A_FLAG, Q.STEM_TIP_INK, Q.NOTEHEAD_INK,
           Q.GLYPH_OWNER,
           Q.HEAD_STEM_REACH, Q.MARK_GROUP,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.SECOND_HOLLOW,
           Q.DOT_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION, Q.NOTEHEAD_LETTER_INK,
           Q.PAGE_STEM,          # ROADMAP 2.306 (flag `OMR_PAGE_STEMS`): the head's stem read once on the page
           # ROADMAP 2.318 / 2.319: the stroke map, the one beam count's only source.
           Q.STROKE, Q.GLYPH_STROKES, Q.STROKE_OWNER,
           # ROADMAP 2.220 m2 (flag `OMR_FILL_FROM_STROKES`): the head's one trimmed-ink reading.
           Q.HEAD_INK,
           # ROADMAP 2.359 (flag `OMR_MISSED_DOT_TWO_WITNESSES`, default ON): the unread round mark in the dot place, off the page stroke map.
           Q.PAGE_STROKE, Q.CLAIMED_AREA,
           # ROADMAP 2.598 r2 (flag `OMR_DOT_NEVER_ANOTHER_MARKS_INK`, ON since 2026-12-18): a dot box ADJUDICATE decided is an eighth rest's knob is never a dot.
           Q.NOTEHEAD_IS_AN_EIGHTH_REST,
           # ROADMAP 2.372 (flag `OMR_REST_VALUE_BY_INK_HEIGHT`): the edition the rest-height bands were measured on.
           Q.DOCUMENT_IDENTITY,
           # ROADMAP 2.402 (flag `OMR_BEAMS_READ_ON_THE_PAGE`): the beams each stem end carries, read once on the page from the band ink.
           Q.BEAM_INK_AT_STEM,
           # ROADMAP 2.634 (flag `OMR_BEAM_ON_THE_STEM_KEEPS_THE_HEAD_BLACK`): the tremolo stroke on the head's stem (the rule's first never).
           Q.STEM_SLASH,
           # ROADMAP 2.663 rule C (`OMR_SPECK_IS_NOT_A_DOT`): the dot's own ink on the page and in the cell, and the page's notehead size
           Q.PAGE_MARK, Q.DOT_STROKE_INK, Q.PAGE_SIZE,
           # ROADMAP 2.686 (c) (`OMR_DOT_TAIL_IS_NOT_A_DOT`, ON since landing run 11, 2026-12-27): each dot box's own ink height, and the page's own dots
           Q.MARK_SHAPE,
           # ROADMAP 2.687 round 4 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`, default ON): the head's page stem and what hangs at its free end (`note_stems.tip_count`)
           Q.NOTE_STEM_AT, Q.NOTE_STEM),
    reasons=("no_stem_joined", "whole_class_filled_or_stemmed", "whole_class_on_a_stem", "whole_class_filled_on_a_stem", "open_head_flag_contradiction", "second_hollow_confirmed", "second_hollow_unclear", "second_only_hollow", "second_hollow_refuted_by_ink",
             "second_hollow_contradicted_by_marks", "second_only_no_independent_evidence",
             "head_and_marks", "beams_ambiguous", "flags_disagree",
             "flag_ink_unread", "hooks_counted",
             "tip_readers_disagree",
             # ROADMAP 2.341 (OFF by default): the two head reads disagree; a hook seen at the tip in a beamless cell.
             "head_reads_disagree", "flag_ink_in_beamless_cell",
             "flag_ink_at_joined_stem",     # ROADMAP 2.615 (`OMR_FLAG_READ_FROM_ITS_INK_AT_A_JOINED_STEM`, default ON): == FLAG_INK_RULE
             "head_fill_from_ink", "hollow_head_bare_stem", "no_notehead",
             "unknown_head", "rest_class", "unreadable_rest",
             "rest_slot_contradicts_class", "rest_stands_where_no_rest_hangs", "rest_hangs_from_own_line",
             "rest_sits_on_its_line",     # ROADMAP 2.531 (OMR_REST_LINE_AND_SIDE, ON)
             "owned_by_another_staff", "not_a_note_mark", "refused_as_a_notehead", "wide_box_unread",
             "rest_value_from_ink_height", "taller_than_one_head", "taller_than_one_rest",       # ROADMAP 2.372 (all ON by default)
             "stem_readers_disagree",
             "dot_ink_no_box",        # ROADMAP 2.359 (default ON): == MISSED_DOT_REASON
             "beam_joined_to_its_stem",  # ROADMAP 2.634 (OFF by default): == BEAM_KEEPS_HEAD_BLACK_REASON
             "flag_seen_not_counted",     # ROADMAP 2.714 (`OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK`, default ON): == FLAG_NOT_COUNTED_REASON
             "one_flag_one_stroke"),     # ROADMAP 2.686 (b) (`OMR_ONE_FLAG_ONE_STROKE`, ON since landing run 11, 2026-12-27): == ONE_FLAG_ONE_STROKE_RULE
    mode=Mode.ADDITIVE,
    # ⚠️ NOTEHEADS *AND* RESTS. One question -- how long is this event -- for
    # two kinds of ink. A rest reads its value straight off its class and
    # needs no beam, flag or stem, so the branch below is short; what it must
    # NOT be is a second quantity, or every consumer would ask twice for one
    # fact.
    subjects_from=(Q.NOTEHEAD_CLASS, Q.REST),
    # ⚠️ EVALUATE's `reconcile_duration` supersedes this verdict, so the
    # revision is DECLARED here. Without it `Log.record` raises
    # `AlreadyAdjudicated` -- which is the no-fixpoint guard working, not a
    # bug. The bound lives on the rule.
    revises=Q.DURATION,
)
@_missed_dot_marks
@_head_ink_marks
def adjudicate_duration(ev: Evidence) -> Ruling:
    """The written value, composed from the marks around one notehead.

    ⚠️ ITS RELIABILITY IS ITS WEAKEST INPUT, not the sum of them -- which is
    why `composed_from` names five quantities and why `tally` is deliberately
    not used here. Today `Q.BEAM_STROKE` and `Q.STEM` are DECLARED STUBS
    (`gather_cv_lines`), so every beamed note falls back to its head value and
    `declined` says so on the record rather than the duration silently being
    wrong.

    ⚠️ THE BEAM LEVEL IS THE FRAGILE INPUT and the reason
    `_reconcile_measure_to_meter` exists: durations come from clustering beam
    y-positions, so one extra or missing cluster HALVES OR DOUBLES a note.
    That repair belongs to EVALUATE and is bounded there.
    """
    rest = ev.rows(Q.REST)
    if rest:
        return _rest_ruling(ev, rest)

    head = _head_class(ev)
    if head is None:
        return Ruling.abstain("no_notehead")

    # ⚠️⚠️ ROADMAP 2.77b (Sean, 2026-10-09, rhythm-leftovers-2 crop 9): A COPY
    # THE CONTEST AWARDED TO ANOTHER STAFF, WHOSE TWIN THAT STAFF HOLDS, HAS NO
    # DURATION OF ITS OWN. The detector boxed ONE printed head in each of two
    # staves' padded cells and `glyph_owner` named one the winner; a resolved
    # contest DROPS the loser, it never relocates it (CLAUDE.md §10;
    # `is_relocated_copy` is the one test EXPORT, `consequences._left_the_bar`
    # and the articulation owners apply). What the loser's home cell holds
    # around it is the home staff's own notes' marks, not this head's: crop 9's
    # loser counted two of them (a beam below the head against a stem that
    # runs up) and decided a SIXTEENTH on a printed eighth, a value nothing
    # writes and every population count then included.
    #
    # THE TWIN IS READ OFF `Q.MARK_GROUP` (the same physical mark filed on the
    # owner staff), not assumed: a lone copy -- the owner's box refused, a
    # record gathered without mark groups, `OMR_RELOCATE_AT_EXPORT`'s own
    # population -- is the only reading of that head there is and keeps its
    # duration. An owner that ABSTAINED names no loser either.
    owner = ev.verdict(Q.GLYPH_OWNER)
    if owner is not None and owner.outcome is Outcome.DECIDED \
            and is_relocated_copy(ev.subject, owner.value):
        me = ev.subject.to_key()
        twin = None
        for g in ev.rows(Q.MARK_GROUP):
            for m in (g.detail or {}).get("members") or ():
                ms = Subject.from_key(m).at(Kind.STAFF) if m != me else None
                if ms is not None and ms.to_key() == owner.value:
                    twin = m
        if twin is not None:
            return Ruling.abstain("owned_by_another_staff",
                                  owner=owner.value, twin=twin,
                                  head=str(head))

    # ⚠️⚠️ ROADMAP 2.102 (b), Sean's tiles 11 and 17 (2026-10-12): A MARK THAT
    # IS NOT A NOTE HAS NO DURATION. `adjudicate_notehead_is_not_a_notehead`
    # (ORDER 17, long before this) had already refused both -- a C meter sign
    # (`too_narrow`) and a tremolo slash across a stem
    # (`tremolo_slash_crosses_stem`) -- and this decision, which did not read
    # that verdict, read the ring-vs-centre ink of the same box as a HOLLOW
    # head and decided a half. The refusal takes the box out of its bar, so
    # the file never held the half, but the verdict on the record did. It is
    # filed `not_a_note_mark` and decides nothing (rule 8).
    refusal = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD)
    if refusal is not None and refusal.outcome is not Outcome.DECIDED and refusal.reason == "wide_box_unread":
        # ROADMAP 2.245 round 3 (flag `OMR_BOX_KIND_SIZE`): a head box wider than any head whose inside could not be read is NEVER a note
        # (Sean: "never keep the wide box as one head"); no duration, so EXPORT writes nothing for it (rule 8: unread, counted)
        return Ruling.abstain("wide_box_unread", head=str(head))
    if refusal is not None and refusal.outcome is not Outcome.DECIDED and refusal.reason == "taller_than_one_head":
        # ROADMAP 2.372 rule 2 (flag `OMR_ONE_HEAD_SIZE`): a box twice a head's height is not ONE head -- held, no duration (rule 8)
        return Ruling.abstain("taller_than_one_head", head=str(head))
    refused = (refusal is not None and refusal.outcome is Outcome.DECIDED
               and refusal.value is True)
    if refused:
        why = _not_a_note_mark(ev, refusal)
        if why is not None:
            return Ruling.abstain("not_a_note_mark", why=why, head=str(head))
        # ⚠️ ROADMAP 2.143 (flag `OMR_REFUSED_HEAD_NO_DURATION`, default OFF), RULE 8: a head ADJUDICATE refused as not a notehead
        # for ANY other reason (too_narrow, is_a_beam_piece, a duplicate box, a clef...) is out of its bar, so it has no
        # duration either -- the verdict stays on the record only as "not a note", never as a value a tile, a report or a
        # chord-mate rule (`reconcile_chord_duration`) can read. Filed `refused_as_a_notehead`; decides nothing.
        if refused_head_no_duration_enabled():
            return Ruling.abstain("refused_as_a_notehead", why=str(refusal.reason), head=str(head))

    # ROADMAP 2.450 (`OMR_TWIN_FILL_FROM_INK`): a box whose twin on the same printed head has the other fill class reads as the class the
    # head's own ink confirms (`_twin_class_from_ink`), so both boxes of one head carry one value.
    twin_fill = _twin_class_from_ink(ev) if twin_fill_from_ink_enabled() else None
    if twin_fill is not None:
        if twin_fill["class"] == str(head):
            twin_fill = None
        else:
            twin_fill = {**twin_fill, "box_class": str(head)}
            head = twin_fill["class"]
    base = None
    for name, beats in _HEAD_BEATS.items():
        if str(head).startswith(name):
            base = beats
            break
    if base is None:
        return Ruling.abstain("unknown_head", head=str(head))

    if missed_dot_enabled():
        # ROADMAP 2.363: a note from here on. The page's stroke and claim rows `_with_missed_dot` rests on are read here, once per page, through
        # this decision's declared reads (`_missed_dot_page`), so the wiring and inventory checks see the read; the ruling's basis takes only
        # the rows it used.
        _missed_dot_page(ev.log, ev.subject.page)

    # ⚠️⚠️ ROADMAP 2.43, DECISIONS 2026-09-30 (Sean): "open noteheads are
    # never beamed except tremolo" -- computed once, up front, and read at
    # every beam-shaped narrowing below (never the flag branches: a flag
    # box actually attached to an open head is a contradiction the tree
    # already handles unchanged, not this rule's business).
    hollow = _head_is_open(base, ev)
    # ⚠️ NARROWER THAN `hollow`, AND DELIBERATELY SO: the detector's CLASS
    # alone, with NO ink witness folded in. `_stem_tip_flag_ink` (2.18c)
    # infers an unread FLAG from CV ink at the stem's own tip; a
    # detector-class HALF/WHOLE/DOUBLE-WHOLE head can never carry one
    # either (same convention), so that inference is skipped there too --
    # but a BLACK-classed head whose ink separately reads decisively
    # hollow (2.23) is `_head_fill_from_ink`'s OWN, already-ordered
    # territory (`test_it_NEVER_FIRES_where_stem_tip_ink_ALREADY_narrowed`
    # depends on `flag_ink_unread` still being TRIED first there), so
    # `hollow`'s ink half must not also gate it.
    open_by_class = base is not None and base != _HEAD_BEATS["noteheadBlack"]

    used = [r.id for r in ev.rows(Q.NOTEHEAD_CLASS)]
    if twin_fill is not None:
        used.extend(twin_fill["used"])

    box = ev.rows(Q.GLYPH_BOX)
    if box:
        used.append(box[-1].id)

    cell = ev.subject.at(Kind.CELL)
    # ⚠️ `Q.STEM` WAS DECLARED IN `wants` AND `composed_from` AND READ BY
    # NOTHING -- this project's own named anti-pattern, inside the decision
    # whose docstring calls the beam level its fragile input. The stems were
    # gathered (916 rows on a three-page fixture) and the association that
    # needs them was being made on the notehead's centre instead.
    stems = ev.rows(Q.STEM, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    if _NST.join_enabled():
        # ROADMAP 2.687 round 4: a view of a page stem filed in the cell (reader `note_stem_ink`) is the page stem's NAME, so a chord's heads carry one
        # stem; it is never read again by a box (the page read that stem once, `_page_stem_tips` below) -- [4.10]
        stems = tuple(r for r in stems if getattr(r, "reader", None) != READERS.NOTE_STEM_INK)
    head_box = None
    if box:
        hb = _xywh_head(box[-1].value)
        head_box = hb
    if twin_fill is not None and twin_fill["fill"] == "hollow":
        # ROADMAP 2.450: the black box's own first fill read (2.148, in a head-sized box only, as below), kept so the hollow direction
        # is marked as main marks a black box read hollow: plain where 2.148 itself read it hollow, GUESSED where only the trimmed ink did
        _own = _head_reads_hollow_first(ev) or {}
        _sp_rows = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
        _sp = float(_sp_rows[-1].value) if _sp_rows else 0.0
        _sized = (head_box is not None and _sp > 0 and HEAD_BOX_MIN_SPACES <= head_box[3] / _sp <= HEAD_BOX_MAX_SPACES
                  and HEAD_FIRST_MIN_WIDTH_SPACES <= head_box[2] / _sp <= HEAD_BOX_MAX_WIDTH_SPACES)
        twin_fill = {**twin_fill, "own_first_read": _own.get("fill") if _sized else None}
    # ⚠️ MOVED EARLY FOR ROADMAP 2.25b: `_not_the_neighbours_beam`'s own
    # override (a stroke THIS head's own stem reaches stays, whatever else
    # it touches) needs this head's attached stems before any filtering,
    # not only after 2.18's side test. Reused below where 2.18/2.18b read it.
    own_stems = _stems_on(head_box, stems) if head_box is not None else []
    _page_own = page_own_stems(ev, stems)        # ROADMAP 2.306: the page's one reading of this head's stem, where it read one
    if _page_own is not None:
        own_stems = _page_own
    # ROADMAP 2.204 (flag `OMR_STEMS_FROM_STROKES`): the head's stem from the stroke map, set against the finder's. OFF: `_stems_on`, as above.
    stem_info = None
    if stems_from_strokes_enabled():
        own_stems, stem_info = _head_stems(ev, cell, head_box, stems)
        if stem_info is not None and stem_info.get("disagree"):
            return Ruling.abstain("stem_readers_disagree", used=tuple(used) + tuple(r.id for r in own_stems), stems_from_strokes=stem_info)
    # ⚠️ ROADMAP 2.148 (flag `OMR_HEAD_FILL_FIRST`): THE HEAD FIRST (Sean 2026-10-16). A BLACK-classed head whose own ink holds
    # white inside it is HOLLOW; with a stem of its own it is a half -- decided here, before any stroke, flag or tip is read,
    # so nothing below can make it a quarter or beam it (2.43: an open head is never beamed). No stem -> not decided here
    # (a whole or a half, the next step's question). Between the populations -> unchanged (rule 8), the margin recorded.
    head_first = None
    head_reads_disagree = None      # ROADMAP 2.341: the box read and the head's own ink read disagree (narrowed below, never decided)
    # ROADMAP 2.220 m2 (flag `OMR_FILL_FROM_STROKES`, default ON since 2026-10-29): the head's own trimmed ink, read ONCE, here, for every class.
    head_ink_read = _head_ink(ev) if head_ink_consumer_enabled() else None
    if head_fill_first_enabled() and base == _HEAD_BEATS["noteheadBlack"]:
        head_first = _head_reads_hollow_first(ev)
        # Sean's 2.148 tiles (2026-10-16): every wrong change and every non-note sat in a box that is not ONE head's size
        # (a chord/head+stem 3.8 sp tall, a beam piece 2.7 sp wide, a head clipped to 0.9 sp, a clef, a key flat). The head
        # is read only in a head-sized box; any other box keeps today's path.
        _sp_rows = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
        _sp = float(_sp_rows[-1].value) if _sp_rows else 0.0
        if head_first is not None and not (head_box is not None and _sp > 0
                                           and HEAD_BOX_MIN_SPACES <= head_box[3] / _sp <= HEAD_BOX_MAX_SPACES
                                           and HEAD_FIRST_MIN_WIDTH_SPACES <= head_box[2] / _sp <= HEAD_BOX_MAX_WIDTH_SPACES):
            head_first = {**head_first, "fill": None, "not_head_sized": True}
            # ROADMAP 2.159 (flag `OMR_HEAD_FILL_LOCATED_BOX`, default ON): the box is not one head's size, but an
            # earlier reader located the head; its slit reading on that head box may say HOLLOW (never black).
            # Not on a box ADJUDICATE already refused as not a notehead (2.143's stale-duration population: 67 of the 114
            # Litolff and 216 of the 231 Brahms `head_fill_from_ink` boxes, mostly quarter rests boxed `too_narrow`).
            if head_fill_located_enabled() and not refused:
                located = _head_reads_hollow_on_located_box(ev, head_box, refusal)
                if located is not None:
                    head_first = {**located, "not_head_sized": True, "detector_box_rows_share": head_first["rows_share"]}
        # ROADMAP 2.161 (flag `OMR_HEAD_STEM_BRIDGE`, default ON): no stem box touches the detector box, but the head's own
        # ink runs into a stem standing beside it (the box stops short of the head's stem side). That stem is the head's own
        # stem HERE, at the first step only; and a box too narrow for one head is read on the box extended to that stem.
        first_stems = own_stems
        if head_stem_bridge_enabled() and head_first is not None and not own_stems and not refused:
            bridged = _bridged_stem(ev, stems, head_box)
            if stem_info is not None:          # ROADMAP 2.204: the bridge on strokes (the GATHER ink reading is kept for the box extension)
                bridged = _bridged_from_strokes(ev, cell, head_box, bridged)
            if bridged is not None:
                b_row, b_read = bridged
                if head_first.get("fill") is None and head_first.get("not_head_sized"):
                    on_bridged = _head_reads_hollow_on_bridged_box(ev, b_read, _sp, refusal)
                    if on_bridged is not None:
                        head_first = {**on_bridged, "not_head_sized": True,
                                      "detector_box_rows_share": head_first.get("rows_share")}
                if head_first.get("fill") == "hollow":
                    first_stems = [b_row]
                    head_first = {**head_first, "stem_bridge": {k: b_read.get(k) for k in
                                                                ("side", "gap_sp", "bridge_rows", "stem_box")},
                                  "stem_bridge_row": b_row.id}
                    used.append(b_row.id)
        # ROADMAP 2.220 m2: 2.148 read nothing on this box (not one head's size, no located / bridged hollow); the trimmed head is ONE
        # head and its ink reads hollow. Hollow at the first step (so nothing below beams it, 2.43), written GUESSED (`_with_head_ink_guess`).
        if _head_ink_reads_hollow_unread_black(ev, head_ink_read, head_first, refused, refusal):
            head_first = {**head_first, "fill": "hollow", "head_ink_hollow": True, "head_ink_row": head_ink_read["row"]}
            used.append(head_ink_read["row"])
            if not first_stems and head_stem_bridge_enabled():
                bridged = _bridged_stem(ev, stems, head_box)
                if bridged is not None:
                    first_stems = [bridged[0]]
                    used.append(bridged[0].id)
        if hollow_head_wins_enabled():
            head_reads_disagree = _head_reads_disagree(ev, head_ink_read, head_first, refused, refusal)
            if head_reads_disagree is not None:
                head_reads_disagree["has_stem"] = bool(first_stems)
        # ROADMAP 2.418 (b) (`OMR_HOLLOW_HEAD_NEVER_A_QUARTER`): the box AND the head's own ink read hollow, no stem box meets the head, but the stem
        # whose INK touches the head's ink (2.375's join, which `Q.HEAD_STEM` makes AFTER this decision) is its stem: a hollow head on a stem.
        if (hollow_head_never_a_quarter_enabled() and head_first is not None and head_first.get("fill") == "hollow" and not first_stems
                and not refused and head_box is not None and head_ink_read is not None and head_ink_read.get("value") == "hollow"
                and _slit_in_a_head_wide_oval(ev, head_ink_read) and _own_ink_hollow_guards_hold(ev, refusal)):
            from . import stem_value as _SV
            _pairs = [(r_, _SV._xywh(r_.value)) for r_ in stems if _SV._xywh(r_.value) is not None]
            _by_ink = _SV._head_stem_by_ink(ev, cell, head_box, _pairs, box[-1].id)
            if _by_ink is not None and getattr(_by_ink, "reason", None) == "stem_by_head_ink" and head_reads_disagree is None:
                # HELD, never decided here: the stem is the ink's join, and a flag or a beam read on it (the consumer below asks) says black.
                head_reads_disagree = {"box_fill": "hollow", "box_rows_share": head_first.get("rows_share"), "own_ink": "hollow",
                                       "own_slit": head_ink_read.get("slit"), "own_extent_sp": head_ink_read.get("extent_sp"),
                                       "head_ink_row": head_ink_read["row"], "has_stem": True, "rule": HOLLOW_HEAD_NEVER_A_QUARTER_RULE,
                                       "half_chosen": True, "stem_by_ink": {"stem": _by_ink.value, "how": (_by_ink.detail or {}).get("how")},
                                       "stem_used": list(_by_ink.used or ())}
        head_reads_disagree = (_white_inside_the_head(ev, head_ink_read, head_first, refused, refusal, bool(first_stems))   # ROADMAP 2.400
                               if white_inside_the_head_enabled() and head_reads_disagree is None else head_reads_disagree)
        if hollow_head_never_a_quarter_enabled() and head_reads_disagree is None:       # ROADMAP 2.418 (a): the box read black on the rim
            head_reads_disagree = _hollow_head_never_a_quarter(ev, head_ink_read, head_first, refused, refusal, bool(first_stems))
        # ROADMAP 2.663 rule B (`OMR_HAIR_OF_WHITE_IS_NOT_A_HALF`): where a fill reader above is about to make this black head a half, and its
        # white is only a hair (`white_is_a_hair`), the head is wear, not open: quarter-or-half, written blue with the quarter chosen.
        if hair_of_white_enabled() and not refused and head_first is not None:
            _makes_half = head_first.get("fill") == "hollow" or (
                head_reads_disagree is not None and not head_reads_disagree.get("black_chosen")
                and (head_reads_disagree.get("box_fill") is None or head_reads_disagree.get("half_chosen")))
            _hair = white_is_a_hair(head_first, head_ink_read) if _makes_half else None
            if _hair is not None and ((head_ink_read or {}).get("row") or head_first.get("row")):
                head_first = {**head_first, "fill": None, "head_ink_hollow": False, "hair_of_white": _hair}
                head_reads_disagree = {"box_fill": "black", "box_rows_share": head_first.get("rows_share"),
                                       "own_ink": (head_ink_read or {}).get("value"), "own_slit": (head_ink_read or {}).get("slit"),
                                       "head_ink_row": (head_ink_read or {}).get("row") or head_first.get("row"), "has_stem": bool(first_stems),
                                       "rule": HAIR_OF_WHITE_RULE, "black_chosen": True, "hair": _hair}
        if head_first is not None and head_first["fill"] == "hollow" and first_stems:
            base = _HEAD_BEATS["noteheadHalf"]
            hollow = True
            open_by_class = True
            used.append(head_first["row"])
            head_first["settled"] = "half_on_a_stem"
        elif head_first is not None and head_first["fill"] == "black":
            # The head was read SOLID at the first step: the late centred-window reading (2.23, `_head_is_open`'s ink half)
            # may not turn it hollow afterwards (Sean 2026-10-16: "will you also amend the previous application of the rule?").
            hollow = False
            head_first["settled"] = "black"
    # ⚠️⚠️ ROADMAP 2.318 / 2.319 (Sean 2026-11-18 "Yes", after "Why don't we used the erased staff to get beams?"; 2026-11-13: no old reader beside
    # the new one): THE ONE BEAM COUNT IS THE ONLY BEAM READER. The bar-crop reader (A, `_beam_levels` over `_kept_beams` and its filters: ledger,
    # slash, neighbour, arc, side, beyond-the-tip, ink), the stem-tip look's beam count (C, 2.140) and the 2.202 box-support block are retired with
    # their rule-8 guards (2.25b / 2.74 / 2.18b, `beam_discounted_uncertain`, 2.146, 2.170), which only that reader's refusals could reach. The count
    # comes from the stroke map alone (`_one_beam_count`: the stem found by ink and followed to its far end, the beams read on the staff-erased raster,
    # every head on one stem sharing the one count). Where the map cannot tell it NARROWS ("cannot tell" is never "no beam", rule 8). FLAGS are another
    # mark and stay with the flag reader: a stem the map counts no beam on takes its value from it, as an unbeamed stem always did. An OPEN head is read
    # too (a fact for the hollow-head rules below: whether its stem carries a beam), and its levels are then fixed at zero (2.43).
    tol = _join_tolerance(ev, cell)
    unison = _unison_two_voices(ev, own_stems, head_box) if unison_both_stems_enabled() else None
    side, side_verdict = _own_stem_side(ev, unison)
    if unison is not None:
        used.extend(getattr(unison, "used", ()) or ())
    # ⚠️ ROADMAP 2.77b: a stem the RULER read where the CV rung attached none (its flag is read through `_flags_on_reach_stem` below).
    reach_stem = (side is not None and not own_stems
                  and getattr(side_verdict, "quantity", None)
                  == Q.HEAD_STEM_REACH)
    if side_verdict is not None:
        used.append(side_verdict.id)
    _no_beams, attached = _stem_joined([], stems, head_box)     # the stems the head stands on (the flag attachment reads them)
    one_beam = None
    one_beam_pending = 0
    certain = possible = 0
    one_value = None
    if head_box is not None:
        # 2.568 rule 2 (`OMR_CANNOT_TELL_NEVER_OVERTURNS`): the stems the stem reader joined to this head (`attached`), for the count to read
        # where its own search finds no stroke at the head
        one_beam = _one_beam_count(ev, cell, head_box, side, finder_stem=bool(own_stems),
                                   joined_stems=[_xywh(s_) for s_ in attached if _xywh(s_)] if _BS.cannot_tell_never_overturns_enabled() else ())
        used.extend(one_beam["rows"])
        if unison is not None and one_beam["state"] == "narrowed":
            # ROADMAP 2.368 (a) (`OMR_TWO_STEMS_ONE_VALUE`, default ON since 2026-11-29): one head with a stem up and a stem down is one written value -- where one
            # stem's beam is read and the other stem reads none, the read count is the head's (`unison_two.one_head_one_count`). Per-stem readings
            # stay as read (`beam_voices`), so Q.UNISON_VOICES sees what each stem showed.
            from . import unison_two as _U2
            if _U2.one_value_enabled():
                one_value = _U2.one_head_one_count(one_beam.get("stems"))
                if one_value is not None:
                    one_beam = {**one_beam, "state": "read", "certain": one_value["levels"], "possible": one_value["levels"],
                                "one_head_one_value": one_value}
        page_tips = _page_stem_tips(ev)
        if page_tips is not None and int(page_tips["levels"]) > 0 and _NST.tip_meets_claimed_ink(one_beam, list(page_tips.get("voices") or {})):
            # ROUND 4 (Brahms page 4, Contrabass bar 78: a slur from the next note runs across this stem's free end; the stem reader took the
            # slur's ink for a beam and the quarter was written an eighth). The page's beam reader, which reads ink an earlier page-wide mark
            # claimed, found that mark's ink at this very tip (`claimed_ink_at_tip`): there the page's two readings of the one tip disagree and
            # the page cannot tell -- it gives no count, and the cell's own count stands as it stood before the lane. Never a beam taken from
            # another mark's ink; never "no beam" made of it either.
            page_tips = None
        if page_tips is not None:
            # ROADMAP 2.687 round 4, change 1 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`): ONE READER PER STEM. Where the head's stem is decided from its ink and
            # the page read what hangs at its free end, that is the count -- beams here, the hooks through `_stem_tip_flag_ink`. The cell's own count
            # is kept beside it in the detail; it decides nothing.
            used.extend(page_tips["rows"])
            one_beam = {"state": "read", "certain": int(page_tips["levels"]), "possible": int(page_tips["levels"]), "why": "",
                        # each voice's stem, its own count (a head of two voices: `beam_voices`, what `unison_two` reads per voice)
                        # ...each beside the cell's own reading of that stem (its beam ink, its stem row: what 2.634 reads to keep a beamed head
                        # black), the count the page's tip; a side the cell did not read carries the count alone
                        "stems": [{**next((dict(st) for st in (one_beam.get("stems") or ()) if st.get("side") == sd), {}),
                                   "side": sd, "certain": c, "possible": pz}
                                  for sd, (c, pz) in sorted((page_tips.get("voices") or {}).items())],
                        "rows": [], "page_stem_tip": page_tips,
                        # ...and WHICH notes share a beam is still read where 2.319 reads it: the beam ink the cell's count found at this stem
                        # (`beam_rows`, the strokes its ink meets; EXPORT groups neighbouring stems that hang on the same ink).  Kept only where the
                        # page's tip carries a beam: a stem the page reads bare or flagged is in no group, whatever the cell saw.  (Round 4 c4:
                        # dropping it wrote every beamed eighth of the ON arm flagged -- Litolff p1 194 beam groups -> 94.)
                        "beam_rows": list(one_beam.get("beam_rows") or ()) if int(page_tips["levels"]) > 0 else [],
                        "cell_count": {k: v for k, v in one_beam.items() if k not in ("rows",)}}
        if one_beam["state"] == "silent":
            one_beam_pending = 0 if hollow else 1         # the map has no stem: it says NOTHING about beams (the flag reader still speaks)
        else:
            certain, possible = int(one_beam["certain"]), int(one_beam["possible"])
            if certain == 0 and possible > 0 and not hollow:
                # no beam certain, one possible: the flag reader (attached flags, the stem-tip hooks) speaks first; the count never overrules it in
                # either direction. Only where it has nothing is the note narrowed (head value or the possible levels): the final decision below.
                one_beam_pending, possible = possible, 0
    strokes_before_hollow = (certain, possible, 0)
    # 2.319: "the beam reader LOOKED at this stem" (the hollow-head rules' witness, ROADMAP 2.70) is now the one count's: it read the stem, or None
    # where the map holds no stem for the head ("cannot tell", never "nothing").
    # Where it found no stem for the head, the map still LOOKED at the cell (it holds strokes): that is the cell-level look the rule always had
    # (the bar-crop reader's "it ran here"); a cell with no stroke map is "cannot tell". (Measured: requiring a stem read turned a printed
    # Brahms half chord, p8 0/2/7, into a quarter.)
    beam_looked = (None if one_beam is None or one_beam.get("why") == "no_strokes_in_cell"
                   else "one_count:" + str(one_beam["state"]))
    # ROADMAP 2.634 (`OMR_BEAM_ON_THE_STEM_KEEPS_THE_HEAD_BLACK`, LANDED ON 2026-12-24, default ON): a head read hollow whose own stem carries a beam joined to another
    # stem's black head is BLACK (2.43 read the other way) -- asked BEFORE 2.43 zeroes the count, so the beam is weighed, never thrown away. Never a
    # tremolo (a stroke across this one stem; every head on the beam hollow). The fill reading overridden is kept with its margin.
    beam_black = None
    if hollow and beam_keeps_head_black_enabled():
        _bk = _beam_keeps_head_black_inputs(ev, cell, head_box, one_beam, list(own_stems) + list(attached))
        beam_black = beam_keeps_the_head_black(one_beam, _bk["views"], _bk["own_extra"], _bk["slashed"], _bk["heads"])
        if beam_black["acted"]:
            beam_black["fill_overridden"] = {
                "class": str(head), "open_by_class": open_by_class,
                "head_fill_first": ({k: head_first.get(k) for k in ("fill", "rows_share", "margin", "head_ink_hollow", "settled")}
                                    if head_first else None),
                "head_ink": ({k: head_ink_read.get(k) for k in ("value", "margin", "slit")} if head_ink_read else None),
                "twin_fill": ({k: v for k, v in twin_fill.items() if k != "used"} if twin_fill else None)}
            hollow = False
            open_by_class = False
            base = _HEAD_BEATS["noteheadBlack"]
            if head_first is not None:
                head_first = {**head_first, "settled": "black_by_beam"}
    if hollow:
        certain = possible = 0
    levels = certain
    used.extend(s.id for s in attached)

    # ⚠️ THREE STATES, AND THEY MUST NOT COLLAPSE INTO ONE. A duration that is
    # right BECAUSE THE BEAMS WERE READ and one that is right because the note
    # HAPPENED TO BE UNBEAMED are different facts, and the second must not be
    # promoted to the first when the CV rung lands. `beam_evidence` says
    # which, and `declined` carries the reader's own abstention beside it.
    if _beam_state(ev, cell) is not State.READ:
        beam_evidence = "reader_declined"
    elif levels:
        beam_evidence = "read"
    else:
        beam_evidence = "none_over_this_note"
    if one_beam is not None:
        # 2.318 r3: the stroke map ran for this head (the CV bar reader's state is not its evidence): a count is `read`; none is the stem it read
        # 2.318 r6: ...and where it counts NO beam the state is the one an unbeamed stem always had (`reader_declined` in a cell the bar reader
        # accepted nothing in, else `none_over_this_note`). Round 5 wrote `none_over_this_note` for every such head, which sent the heads of
        # beamless cells to the stem-tip flag look for the first time: it read a ledger line and the word `Vcl.` as hooks (Litolff p15 1/1/14,
        # 0/10/12: quarters written eighths or marked). Flags stay with the flag reader EXACTLY as today -- the count changes the beams, not who is
        # asked about flags.
        if levels:
            beam_evidence = "read"

    from .. import flag_strokes as _FS
    flags_by_own_ink = _FS.enabled()
    flags, flag_levels = _attached_flags(ev, cell, attached, tol)
    # ⚠️⚠️ ROADMAP 2.83: A HEAD WHOSE STEM ONLY THE RULER READ carries the flag the detector boxed at THAT stem's tip. The CV
    # path above joins a flag through a CV stem; with none, `_flags_on_reach_stem` stands the ruler's own stem in for it.
    if not flags and reach_stem and head_box is not None:
        flags, flag_levels = _flags_on_reach_stem(ev, cell, head_box, side, side_verdict, tol)
    # 2.319 r2: a head the stem finder joined no stem to carries the flag whose INK touches the stem the one beam count found by ink
    flag_on_ink_stem = False
    if not flags and not attached and not levels and not hollow:
        flags, flag_levels, _gs_rows = _flags_on_ink_stem(ev, cell, one_beam)
        if flags:
            flag_on_ink_stem = True
            used.extend(r.id for r in _gs_rows)
    # ROADMAP 2.615 (`OMR_FLAG_READ_FROM_ITS_INK_AT_A_JOINED_STEM`, default ON): a head the ink joined a stem to, with no flag box and no beam, whose flag
    # the detector never boxed: the flag is read from its own ink at that stem's tip (`flag_ink_at_stem_tip`). Never where the old tip reader saw a hook
    # (it counts them) or its two witnesses dispute; never a hollow or open-class head; never a second-detector-only box.
    ink_flag_read = None
    if (flag_read_from_its_ink_enabled() and not flags and not flag_levels and not levels and not hollow and not open_by_class
            and head_box is not None and not _is_second_only(ev)):
        _tip_seen, _tip_seen_rows = _stem_tip_flag_ink(ev, cell, own_stems, side)
        # 2.714: where the flag-stroke counter read this stem's tip (either way), no older reader speaks beside it
        if _tip_seen is not True and not (flags_by_own_ink and _tip_seen is False) and not _stem_tip_disputed(ev, cell, own_stems, side):
            ink_flag_read = _flag_from_its_ink_at_joined_stem(ev, cell, one_beam, not one_beam_pending and not certain and not possible)
    # ⚠️⚠️ ROADMAP 2.18b, RULE 8: FLAGS THAT DISAGREE NARROW. `_attached_flags`
    # returns the MAX of its flags' levels, which is right while they agree
    # (two boxes, one glyph). Where one mark is boxed as `flag8th*` AND
    # `flag16th*` (Breitkopf p1 `glyph/1/1/9/0/13`, Litolff idx 3
    # `glyph/3/0/7/3/5`, both reached through the join tolerance) the max is
    # an argmax over a disagreement. A box an existing verdict refuses never
    # got here (`_attached_flags` skips it), so it does not vote.
    flag_level_votes: Dict[int, int] = {}
    for f in flags:
        lv = _flag_levels_for(f.value)
        if lv:
            flag_level_votes[lv] = flag_level_votes.get(lv, 0) + 1
    # ROADMAP 2.714 (`OMR_FLAGS_COUNTED_FROM_THEIR_OWN_INK`): the count is the ink's, whatever the box is called. An attached box says a flag hangs here;
    # with none, the ink is asked wherever the stem-tip look was asked before (no beam counted or pending over this head, never an open class).
    ink_flags = None
    if flags_by_own_ink:
        _ask = bool(flags) or (not levels and not open_by_class and possible <= certain
                               and (beam_evidence == "none_over_this_note"
                                    or (beam_evidence == "reader_declined" and stem_tip_flag_when_declined_enabled() and one_beam is not None
                                        and one_beam.get("state") == "read" and not one_beam_pending)))
        ink_flags = flags_by_ink(ev, cell, own_stems, attached, side, flags) if _ask else None
        flag_levels = 0 if ink_flags is None else (ink_flags["counted"] or ink_flags["lo"])
        flag_level_votes = {flag_levels: 1} if flag_levels else {}
        if ink_flags is not None and not levels:
            used.extend(x for x in ink_flags["rows"] if x not in used)
    # ROADMAP 2.306 r14 (default ON; Sean 2026-11-16 on r14 tile 8, Litolff p10 glyph/10/0/9/0/2: "It was definitely just an 8th note, not a 16th
    # note"): A STEM CARRIES AS MANY FLAGS AS HOOKS HANG FROM ITS TIP; the detector's class name never adds one. Where the stem-tip reader
    # COUNTED fewer hooks at this head's own stem tip than the attached flag box's class names, the count is the level. Never: the count never
    # raises a level above the class's (a tip count higher than the box stays today's reading), and a tip that saw no hook, or saw hooks it could
    # not count (`_stem_tip_hook_count` gives no single count), changes nothing -- the class's level, or the disagreement narrowing, stands.
    hooks_over_class: Optional[Tuple[int, int]] = None
    # Boxes that DISAGREE (8th and 16th on one stem) are settled by the same count below (ROADMAP 2.74 / 2.69, `flags_disagree`), unchanged.
    if not flags_by_own_ink and flags and flag_levels >= 2 and not levels and len(flag_level_votes) == 1:
        _tip_h, _tip_h_rows = _stem_tip_flag_ink(ev, cell, own_stems, side)
        if _tip_h:
            _ch, _lo_h, _hi_h = _stem_tip_hook_count(_tip_h_rows)
            if flag_levels_by_hooks(flag_levels, _ch) != flag_levels:
                hooks_over_class = (_ch, flag_levels)
                flag_levels = _ch
                flag_level_votes = {_ch: len(flags)}
                used.extend(r.id for r in _tip_h_rows)
    flags_disagree = False
    if flag_levels and not levels:
        # A flag says the same thing a beam does for an unbeamed note.
        levels = flag_levels
        used.extend(r.id for r in flags)
        beam_evidence = "flag"
        flags_disagree = len(flag_level_votes) > 1
    beats = base / (2 ** levels) if levels else base

    # dots lengthen: each adds half of what stands so far.
    space_row = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS,
                        subject=cell)
    space = float(space_row[-1].value) if space_row else None
    if space_row:
        used.append(space_row[-1].id)
    dots_refused: List[Dict[str, Any]] = []        # ROADMAP 2.598 r2: dots set aside because their ink is another mark's (switch OFF: stays empty)
    dots = _attached_dots(ev, cell, head_box, space, refused=dots_refused)
    n_dots = len(dots)
    used.extend(r.id for r in dots)
    # ROADMAP 2.406: dots that named this head and were set aside because they do not stand side by side (a chord's stacked dots)
    dots_not_side_by_side = (len(_attached_dots(ev, cell, head_box, space, raw=True, note=True)) - n_dots) if dot_side_by_side_enabled() else 0
    total, add = beats, beats
    for _ in range(n_dots):
        add /= 2.0
        total += add

    # ⚠️ A TUPLET SCALES THE TIME AND LEAVES THE WRITTEN VALUE ALONE. The
    # noteheads of a triplet are ORDINARY eighths on the page; the bracket
    # says three of them occupy two's worth. So `duration_beats` is scaled and
    # `written` is not -- which is what MusicXML's <type> and LilyPond's `8`
    # both want inside a tuplet.
    ratio = ev.verdict(Q.TUPLET_RATIO, subject=ev.subject.at(Kind.CELL))
    scaled = total
    if ratio is not None and isinstance(ratio.value, dict):
        num = ratio.value.get("actual")
        den = ratio.value.get("normal")
        if num and den and ev.subject.glyph in (ratio.value.get("members") or []):
            scaled = total * den / num
            used.append(ratio.id)

    shared = {"head": str(head), "head_is_open": hollow, **({"head_fill_first": head_first} if head_first else {}),
              **({"twin_fill_from_ink": {k: v for k, v in twin_fill.items() if k != "used"}} if twin_fill else {}),
              **({"head_ink": head_ink_read} if head_ink_read else {}),
              "beam_evidence": beam_evidence,
              **({"one_beam_count": {k: v for k, v in one_beam.items() if k != "rows"}} if one_beam is not None else {}),
              **({"stems_from_strokes": stem_info} if stem_info else {}),
              # 2.319: a head with a stem each way (two voices): each stem's own count, the one beam count's (`unison_two` reads it per voice).
              "beam_voices": _voices_of_the_one_count(one_beam),
              "beam_side": side,
              "join_tolerance_px": round(tol, 2),
              # 2.319: the beam ink this note's stem hangs on (the one beam count's strokes, `Q.STROKE` row ids): which notes share a beam
              "stems_attached": len(attached), "beam_strokes": list(one_beam.get("beam_rows") or ()) if (one_beam is not None and levels and not hollow) else [],
              "flags_attached": len(flags), "flag_levels": flag_levels,
              **({"flag_on_ink_stem": True} if flag_on_ink_stem else {}),
              **({"flag_read_from_its_ink": {k: v for k, v in ink_flag_read.items() if k != "rows"}} if ink_flag_read is not None else {}),
              "dots_attached": n_dots,
              **({"dots_not_side_by_side": dots_not_side_by_side} if dots_not_side_by_side > 0 else {}),
              **({"dots_refused_another_marks_ink": dots_refused} if dots_refused else {}),
              "staff_space": space,
              "levels_certain": certain, "levels_possible": possible,
              # ⚠️ ROADMAP 2.12e. Read AFTER `flag_levels` is fixed, so the
              # ordering on the page says what the code does: the hook count
              # is the flag's SHAPE claim and sets the duration; the direction
              # is its ROLE claim and comes from the stem. Empty where this
              # head carries no flag, so a reader cannot mistake *no flag* for
              # *a flag with no direction*.
              **_flag_direction(ev, flags)}
    if ink_flags is not None:
        shared["flags_by_ink"] = {**{k: ink_flags[k] for k in ("counted", "lo", "hi", "why")}, "boxed": bool(flags)}
    if hooks_over_class is not None:
        shared["flag_hooks_counted"], shared["flag_class_levels"] = hooks_over_class
    if beam_black is not None:
        shared[BEAM_KEEPS_HEAD_BLACK_KEY] = beam_black       # ROADMAP 2.634: what the rule read, acted on or not (switch OFF: never present)

    if ink_flag_read is not None and ink_flag_read["read"]:
        # ROADMAP 2.615: a flag read from its own ink at the tip of the ink-joined stem. WRITTEN GUESSED (blue) -- the eighth chosen, the sixteenth and the
        # quarter beside it -- never READ plain: nothing of Sean's judged marks holds this reader yet. The quarter stays a candidate: nothing is invented.
        used.extend(ink_flag_read["rows"])
        _ink_chosen = {"beats": _scale(_at_level_value(base, 1, n_dots), ratio, ev), "written": _at_level_value(base, 1, n_dots), "dots": n_dots, "beam_levels": 1}

        def _ink_cand(lv):
            t_ = _at_level_value(base, lv, n_dots)
            return {"beats": _scale(t_, ratio, ev), "written": t_, "dots": n_dots, "beam_levels": lv}
        _ink_guess = {"rule": FLAG_INK_RULE, "chosen": _ink_chosen, "marks_blue": True, "files_under": str(Q.DURATION),
                      "candidates": [dict(_ink_chosen, support=2.0), dict(_ink_cand(2), support=1.0), dict(_ink_cand(0), support=1.0)]}
        return Ruling(value=_ink_chosen, reason="flag_ink_at_joined_stem", used=tuple(used), detail={**shared, HEAD_INK_GUESS_KEY: _ink_guess})

    # ⚠️⚠️ ROADMAP 2.114: A HEAD ONLY THE SECOND DETECTOR BOXED. Production saw nothing here, so there is no production class to
    # disagree with -- the second detector's hollow class is the only claim, and the head's own ink and marks test it. NEVER DECIDED (see the
    # block comment above `_second_hollow_row`): a hollow box over ink that reads FILLED is refused (`second_hollow_refuted_by_ink`, nothing
    # invented); a beam or flag on the stem contradicts a hollow head (`second_hollow_contradicted_by_marks`); anything else is NARROWED, the
    # second detector's class first, the black head and the other hollow value beside it unless the interior is firm.
    if _is_second_only(ev):
        sh = _second_hollow_row(ev)
        ink_rows = ev.rows(Q.NOTEHEAD_INK)
        ink_detail = (ink_rows[-1].detail or {}) if ink_rows else {}
        reading, axis, margin = _second_hollow_interior(ink_detail, head_box, space)
        facts = {"relation": "second_only", "second_class": str(head), "second_score": (sh.detail or {}).get("second_score") if sh else None,
                 "interior": reading, "margin_axis": axis, "margin": margin, "settled": None}
        # `levels` is zeroed for a hollow CLASS (2.43 discounts its beams), so the strokes the stem joined are read from `shared`.
        if levels or flags or shared.get("beam_strokes") or strokes_before_hollow[0]:
            facts["settled"] = "refused_marks"
            return Ruling.abstain("second_hollow_contradicted_by_marks", **shared, second_hollow=facts)
        if reading == "filled":
            facts["settled"] = "refused_filled"
            return Ruling.abstain("second_hollow_refuted_by_ink", **shared, second_hollow=facts,
                                  notehead_ink=ink_detail)
        own_name = "half" if base == _HEAD_BEATS["noteheadHalf"] else "whole"
        other = "whole" if own_name == "half" else "half"
        if reading == "firm":
            order, sup = (own_name, other), {own_name: 2.0, other: 1.0}
        else:
            order, sup = (own_name, "black", other), {own_name: 2.0, "black": 1.0, other: 1.0}
        # ROUND 2: a head ONLY the second detector saw needs a witness of a note that is not that box. None -> refused, candidates and
        # signed margin recorded (CLAUDE.md 4: a refusal says how close it came), nothing written.
        witnesses = _second_only_evidence(ev, own_stems, n_dots)
        facts["independent_evidence"] = witnesses
        if not witnesses:
            facts["settled"] = "refused_no_evidence"
            facts["would_narrow"] = [c.value["head_fill"] for c in _fill_candidates(order, n_dots, ratio, ev, sup)]
            return _with_hollow_margin(
                Ruling.abstain("second_only_no_independent_evidence", **shared, second_hollow=facts, notehead_ink=ink_detail),
                ink_detail, head_box, space)
        facts["settled"] = "narrowed_firm" if reading == "firm" else "narrowed_" + reading
        used.extend(r.id for r in ink_rows[-1:])
        if sh is not None:
            used.append(sh.id)
        return _with_hollow_margin(
            Ruling.narrow(_fill_candidates(order, n_dots, ratio, ev, sup), "second_only_hollow", used=tuple(used), **shared,
                          second_hollow=facts, notehead_ink=ink_detail),
            ink_detail, head_box, space)


    # ⚠️⚠️ ROADMAP 2.130 (`OMR_OPEN_HEAD_ON_STEM`): AN OPEN-CLASS HEAD WITH A STEM OR A FLAG THAT CANNOT BE ITS OWN VALUE. (a) a detector WHOLE
    # class with a stem READ flush at its side is not a whole (whole notes have no stem): the head is hollow by its class and the ink does not
    # say filled, so it is a HALF -- DECIDED, with the margin recorded; where the ink reads the head FILLED the class is contradicted and the
    # head NARROWS (black, half). (b) an open head never carries a flag (2.43), so a flag attached to one is another stem's (Brahms p10: a
    # black eighth's flag counted on the hollow half beside it, a quarter on a dotted half): NARROWED between the open value and the flagged
    # levels, the open value ranked first. Reached only where no beam/flag claim was already narrowed above; the bar sum is not read.
    if open_by_class and open_head_on_stem_enabled():
        ink_rows_o = ev.rows(Q.NOTEHEAD_INK)
        ink_o = (ink_rows_o[-1].detail or {}) if ink_rows_o else {}
        filled_o = _reads_filled(ink_o)
        stem_flush = base >= 4.0 and _stem_flush_to_head(own_stems, head_box, space)
        min_c = _min_center(ink_o)
        beamed_unclear = bool(strokes_before_hollow[0]) and (min_c is None or min_c > OPEN_ON_STEM_BEAMED_CENTER_MAX)
        if stem_flush and not flag_levels:
            half_t = _at_level_value(2.0, 0, n_dots)
            if not filled_o and not beamed_unclear:
                if ink_rows_o:
                    used.append(ink_rows_o[-1].id)
                return Ruling(value={"beats": _scale(half_t, ratio, ev), "written": half_t, "dots": n_dots, "beam_levels": 0,
                                     "head_fill": "half"},
                              reason="whole_class_on_a_stem", used=tuple(used),
                              detail={**shared, "open_on_stem": {"settled": "half", "class": str(head), "ink_filled": False,
                                                                   "own_stems": len(own_stems)}, "notehead_ink": ink_o})
            cands = [Candidate(value={"beats": _scale(_at_level_value(b, 0, n_dots), ratio, ev), "written": _at_level_value(b, 0, n_dots),
                                      "dots": n_dots, "beam_levels": 0, "head_fill": nm}, support=1.0)
                     for b, nm in ((1.0, "black"), (2.0, "half"))]
            return Ruling.narrow(cands, "whole_class_filled_on_a_stem", used=tuple(used), **shared,
                                 open_on_stem={"settled": "narrowed", "class": str(head), "ink_filled": True}, notehead_ink=ink_o)
        if flag_levels and not (base >= 4.0 and not stem_flush):
            open_val = 2.0 if stem_flush else base
            lvls = sorted(flag_level_votes) if flag_level_votes else [flag_levels]
            if ink_flags is not None and ink_flags["counted"] is None:
                lvls = list(range(ink_flags["lo"], ink_flags["hi"] + 1))
            cands = []
            for lv in [0] + [l for l in lvls if l]:
                t = _at_level_value(open_val, lv, n_dots)
                cands.append(Candidate(value={"beats": _scale(t, ratio, ev), "written": t, "dots": n_dots, "beam_levels": lv},
                                       support=(2.0 if (lv == 0 and not filled_o) else 1.0)))
            return Ruling.narrow(cands, "open_head_flag_contradiction", used=tuple(used), **shared,
                                 open_on_stem={"settled": "narrowed_flag", "class": str(head), "ink_filled": filled_o})

    # ⚠️ WHERE THE BEAM READING IS A RANGE, SO IS THE DURATION. Narrowing is
    # not a weaker answer than deciding -- it is the true one, and it is what
    # lets `reconcile_duration` search ADMITTED levels instead of arithmetic
    # +/-1. A note whose strokes are unambiguous still DECIDES.
    if ink_flags is not None and ink_flags["counted"] is None and beam_evidence == "flag":
        # ROADMAP 2.714 / 2.69 (Sean 2026-10-09: "if you can't count use the fact that there is a hook to help later deduction process"): a flag is there and
        # its strokes could not be counted: never the head's own value, at least one flag, fewest first.
        return _flag_seen_not_counted(ink_flags, base, n_dots, ratio, ev, used, shared)
    if flags_disagree:
        # ⚠️ ROADMAP 2.74 / 2.69 (tile 15): the detector boxed ONE flag as
        # both `flag8th*` and `flag16th*`. The stem-tip reader COUNTS the
        # hooks at this head's own stem (2.69) -- the same fact, off the ink,
        # from a reader that does not share the detector's box. Where its
        # count is one of the levels the boxes vote for, it breaks the tie
        # (the counted ink is the witness that can say which box is right);
        # where it names a level NO box voted for, or did not count, the
        # disagreement stands and narrows as before (never an argmax).
        _tip, _tip_rows = _stem_tip_flag_ink(ev, cell, own_stems, side)
        if _tip:
            _counted, _lo, _hi = _stem_tip_hook_count(_tip_rows)
            if _counted is not None and _counted in flag_level_votes:
                used.extend(r.id for r in _tip_rows)
                t = _at_level_value(base, _counted, n_dots)
                return Ruling(value={"beats": _scale(t, ratio, ev),
                                     "written": t, "dots": n_dots,
                                     "beam_levels": _counted},
                              reason="hooks_counted", used=tuple(used),
                              detail={**shared, "hooks_counted": _counted,
                                      "flags_disagree_settled_by_hooks": True,
                                      "flag_level_votes": {
                                          str(k): v for k, v in
                                          sorted(flag_level_votes.items())}})
        # ROADMAP 2.686 (b) (`OMR_ONE_FLAG_ONE_STROKE`, ON since landing run 11, 2026-12-27): where the tip could not be counted, boxes on ONE stroke of flag ink are one flag,
        # and a flag no longer along its stem than the page's own one-hook flags is one hook -- GUESSED (blue), the sixteenth kept beside it.
        if one_flag_one_stroke_enabled() and 1 in flag_level_votes and not (_tip and _stem_tip_hook_count(_tip_rows)[0] is not None):
            one = _one_flag_one_stroke(ev, cell, flags)
            if one is not None and one["one_hook"]:
                used.extend(one["rows"])

                def _of(lv):
                    t_ = _at_level_value(base, lv, n_dots)
                    return {"beats": _scale(t_, ratio, ev), "written": t_, "dots": n_dots, "beam_levels": lv}
                _chosen = _of(1)
                _guess = {"rule": ONE_FLAG_ONE_STROKE_RULE, "chosen": _chosen, "marks_blue": True, "files_under": str(Q.DURATION),
                          "candidates": [dict(_chosen, support=2.0)] + [dict(_of(lv), support=1.0) for lv in sorted(flag_level_votes) if lv != 1]}
                return Ruling(value=_chosen, reason="one_flag_one_stroke", used=tuple(used),  # == ONE_FLAG_ONE_STROKE_RULE
                              detail={**shared, HEAD_INK_GUESS_KEY: _guess, "one_flag_one_stroke": {k: v for k, v in one.items() if k != "rows"},
                                      "flag_level_votes": {str(k): v for k, v in sorted(flag_level_votes.items())}})
        cands = []
        for level in sorted(flag_level_votes):
            b = base / (2 ** level)
            t, add = b, b
            for _ in range(n_dots):
                add /= 2.0
                t += add
            cands.append(Candidate(
                value={"beats": _scale(t, ratio, ev), "written": t,
                       "dots": n_dots, "beam_levels": level},
                # ⚠️ SUPPORT = how many attached boxes name this level; no
                # other ordering is claimed.
                support=float(flag_level_votes[level])))
        return Ruling.narrow(cands, "flags_disagree", used=tuple(used),
                             **shared, flag_level_votes={
                                 str(k): v for k, v in
                                 sorted(flag_level_votes.items())})

    if possible > certain and beam_evidence in ("read", "none_over_this_note"):
        cands = []
        for level in range(certain, possible + 1):
            b = base / (2 ** level) if level else base
            t, add = b, b
            for _ in range(n_dots):
                add /= 2.0
                t += add
            cands.append(Candidate(
                value={"beats": _scale(t, ratio, ev), "written": t,
                       "dots": n_dots, "beam_levels": level},
                # ⚠️ SUPPORT, NOT PROBABILITY: a stroke that certainly covers
                # the note outranks one that merely might, and the ORDER is
                # the whole claim. These numbers are in this function's own
                # units and must never be normalised.
                # ⚠️ ROADMAP 2.153: where the range comes from strokes only a box overlap put over the column and nothing is joined,
                # "the certain level outranks" would be a claim no witness makes: equal support, the bar settles it.
                support=2.0 if level == certain and not (one_beam is not None and one_beam["state"] == "silent") else 1.0))
        return Ruling.narrow(cands, "beams_ambiguous", used=tuple(used),
                             **shared)

    # ⚠️⚠️ ROADMAP 2.18c, RULE 8. Reached only where NOTHING over this head
    # was read as a beam or a flag (`beam_evidence == "none_over_this_note"`,
    # not `"reader_declined"` -- the reader ran and found no mark, which is
    # different from never having run at all) -- so today's fallback is the
    # head's own value, "quarter". `benchmarks/omr-missing-notes-2026-09/
    # FINDINGS.md` SS11.4b: ~6 of 53 such heads on Breitkopf p1 PRINT a flag
    # nothing on the record witnesses -- `cannot tell` written as an answer.
    # `_stem_tip_flag_ink` is a SECOND, CV witness at the stem's own tip;
    # where it reads flag-shaped ink, NARROW instead of deciding -- and only
    # ever between the head value and ONE flag level. Never straight to
    # eighth: the ink says a hook is there, not how many, and deciding a
    # specific count from it would be exactly the guess rule 6 forbids.
    # ⚠️ ROADMAP 2.43: `not open_by_class` -- there is no such notation as an
    # open head carrying a flag, so a detector-class HALF/WHOLE/DOUBLE-WHOLE
    # head's stem tip is never asked this question either. NOT `hollow`'s
    # ink half: an ink-decided-hollow BLACK-classed head is `head_fill_
    # from_ink`'s own territory below, tried in this ORDER on purpose
    # (`test_it_NEVER_FIRES_where_stem_tip_ink_ALREADY_narrowed`).
    tip_ink = tip_ink_rows = None
    tip_in_beamless_cell = False
    if beam_evidence == "none_over_this_note" and not flag_levels \
            and not open_by_class:
        tip_ink, tip_ink_rows = _stem_tip_flag_ink(ev, cell, own_stems, side)
    elif (beam_evidence == "reader_declined" and stem_tip_flag_when_declined_enabled() and not flag_levels and not open_by_class
          and not levels and one_beam is not None and one_beam.get("state") == "read" and not one_beam_pending):
        # ⚠️ ROADMAP 2.341 (`OMR_STEM_TIP_FLAG_WHEN_DECLINED`). `reader_declined` says only that the CELL holds no beam the page beam
        # reader accepted -- a bar of flagged eighths and quarters -- not that anyone looked at THIS stem's tip; there the 2.18c look
        # never ran, so an eighth whose flag the detector never boxed was written a plain quarter. Asked here only where the one beam
        # count READ this head's stem and counted no beam. "A flag is a curved stroke hanging from the free tip of the stem, on the side
        # away from the head ... NEVER a beam end, a ledger line, a slur end, a word or a neighbour's stem" -- 2.318 r5 opened this
        # look for these cells and it read a ledger line and the word `Vcl.` as hooks, so a hook seen HERE never decides: it NARROWS
        # quarter-or-flagged (equal support, below), the bar settles it, INFER labels it -- held blue, never a plain quarter or eighth.
        tip_ink, tip_ink_rows = _stem_tip_flag_ink(ev, cell, own_stems, side)
        tip_in_beamless_cell = bool(tip_ink)
    if tip_ink and tip_in_beamless_cell:
        used.extend(r.id for r in tip_ink_rows)
        # SURE only where every row that saw it says a FLAG: the hook was COUNTED, its shape read (`why` shaped, `witness` shape) at a
        # FREE tip. Never where the stroke crosses both sides of the stem (a ledger line or a slash: a flag hangs from one side), where
        # the stem runs on past the tip (`runs_on`: into ledger lines, a word), or where the shape reader was not blocked-checked
        # (`shape_unblocked`) -- the Litolff p15 quarters 2.318 r5 wrote as eighths are all of these. Sure: the counted level, written.
        # Seen but not sure: HELD -- the quarter written GUESSED (blue) with the flagged value beside it, never a plain quarter (a
        # narrowing would be left red in a busy bar: 2.154, the bar never chooses).
        _c, lo_b, hi_b = _stem_tip_hook_count(tip_ink_rows)
        seen = [r for r in tip_ink_rows if r.value]
        sure = _c is not None and all((r.detail or {}).get("why") == "shaped" and (r.detail or {}).get("witness") == "shape"
                                      and isinstance((r.detail or {}).get("hooks"), int) for r in seen)

        def _plain(lv):
            t = _at_level_value(base, lv, n_dots)
            return {"beats": _scale(t, ratio, ev), "written": t, "dots": n_dots, "beam_levels": lv}
        if sure:
            return Ruling(value=_plain(_c), reason="flag_ink_in_beamless_cell", used=tuple(used),
                          detail={**shared, "hooks_counted": _c, "flag_sure": True})
        chosen = _plain(0)
        guess = {"rule": "flag_ink_in_beamless_cell", "chosen": chosen, "marks_blue": True, "files_under": str(Q.DURATION),
                 "candidates": [dict(chosen, support=1.0), dict(_plain(_c if _c is not None else lo_b), support=1.0)]}
        return Ruling(value=chosen, reason="flag_ink_in_beamless_cell", used=tuple(used),
                      detail={**shared, "hooks_counted": _c, "hooks_min": lo_b, "hooks_max": hi_b, "flag_sure": False,
                              HEAD_INK_GUESS_KEY: guess})
    if tip_ink:
        used.extend(r.id for r in tip_ink_rows)

        # ⚠️⚠️ ROADMAP 2.69 (Sean, 2026-10-09: *"Count the hooks and if you
        # can't count use the fact that there is a hook to help later
        # deduction"*) REPLACES 2.18c's head-value-or-one-flag-level
        # narrowing. A hook SEEN on this head's own stem rules out the
        # head's own value -- a flagged note is never a quarter -- so level
        # 0 is in NEITHER branch below. Counted: DECIDED at that level.
        # Seen but not counted: NARROWED over the flag levels the ink leaves
        # open (>= 1 only), the lowest best-supported, and EVALUATE's
        # `reconcile_duration` settles it where exactly one candidate makes
        # the bar add up (INFER, labelled, where it does not).
        def _at_level(level):
            b = base / (2 ** level)
            t, add = b, b
            for _ in range(n_dots):
                add /= 2.0
                t += add
            return t

        counted, lo, hi = _stem_tip_hook_count(tip_ink_rows)
        if counted is not None:
            t = _at_level(counted)
            _hv = {"beats": _scale(t, ratio, ev), "written": t, "dots": n_dots, "beam_levels": counted}
            # ROADMAP 2.663 rule H (`OMR_HOOK_COUNT_ALONE_IS_GUESSED`): a hook count no flag box agrees with is a guess -- written blue, value
            # unchanged, the one-hook-fewer reading beside it (`hook_count_alone_guess`)
            return Ruling(value=_hv,
                          reason="hooks_counted", used=tuple(used),
                          detail={**shared, "hooks_counted": counted,
                                  **({HEAD_INK_GUESS_KEY: hook_count_alone_guess(_hv, _at_level(counted - 1) if counted >= 1 else None,
                                                                                 _scale(_at_level(counted - 1), ratio, ev) if counted >= 1 else None)}
                                     if hook_count_alone_enabled() else {})})
        cands = []
        for level in range(lo, hi + 1):
            t = _at_level(level)
            cands.append(Candidate(
                value={"beats": _scale(t, ratio, ev), "written": t,
                       "dots": n_dots, "beam_levels": level},
                # ⚠️ SUPPORT, NOT PROBABILITY, same convention as
                # `beams_ambiguous` above: the ink's own lower bound (the
                # hooks it certainly shows) outranks the levels it merely
                # does not exclude, and the ORDER is the whole claim.
                support=2.0 if level == lo else 1.0))
        return Ruling.narrow(cands, "flag_ink_unread", used=tuple(used),
                             **shared, hooks_min=lo, hooks_max=hi)

    # ⚠️⚠️ ROADMAP 2.23. CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT
    # CONFIRMED (nobody has been asked, CLAUDE.md rule 3): a hollow
    # (half/whole) notehead's own interior stays near-empty even where its
    # BORDER merges with neighbouring ink on a MERGING plate (CLAUDE.md
    # §10), so `Q.NOTEHEAD_INK`'s `center` window stays decisively lighter
    # than its `ring` window; a genuinely filled BLACK head shows the
    # opposite. It would be falsified by a Sean-adjudicated crop where a
    # confirmed BLACK head reads this way, or a confirmed HOLLOW head does
    # not (`benchmarks/omr-head-fill-2026-09/FINDINGS.md`).
    #
    # Reached only where NOTHING else already narrowed or added a mark to
    # this note (no flags, no ambiguous beams, no stem-tip flag ink) and the
    # detector's own class says BLACK (a hollow head never carries a beam
    # or a flag, so this is exactly the population `beam_evidence ==
    # "none_over_this_note"` names). `benchmarks/omr-bar-sum-holdout-2026-09/
    # FINDINGS.md` §17b: on Litolff 1/i this is the single biggest minimal-
    # fix class over the whole movement's held bars (`F`, 300 bars, 405
    # released as the sole fix).
    #
    # ⚠️ NEVER FLIPPED OUTRIGHT (rule 6: connect, never guess). Where the
    # ink is decisive, NARROW between the head as the detector read it and
    # BOTH hollow readings (half, whole) -- `reconcile_duration` (2.19,
    # 2.22) is the only place that picks among them, and only where exactly
    # one candidate lands the bar's own arithmetic exactly. Where the ink is
    # not decisive, this note is unchanged -- a fallback never converts
    # "cannot tell" into an answer (rule 8).
    fill_row = None
    if not flag_levels and not tip_ink \
            and base == _HEAD_BEATS["noteheadBlack"]:
        ink_rows = ev.rows(Q.NOTEHEAD_INK)
        if ink_rows:
            fill_row = ink_rows[-1]
    ink_hollow = (fill_row is not None
                  and _ink_reads_decisively_hollow(fill_row.detail or {}))
    if head_first is not None and head_first.get("settled") == "black":
        ink_hollow = False   # 2.148: the first step read the head solid; the late window does not overrule it
    if ink_hollow and filled_head_never_a_half_enabled() and _paper_beside_the_head(ev, head_box, space):
        ink_hollow = False   # ROADMAP 2.414 (a): the box is wider than any head and the head's own ink is not hollow: paper beside the head

    # ⚠️⚠️ ROADMAP 2.70 (Sean, DECISIONS 2026-10-09): *"A hollow note with
    # nothing on the stem is always a half note."* CONVENTION CONFIRMED. The
    # ink outranks the detector's black class where ALL of these hold: the
    # ink reads the head decisively hollow (2.23's own cut, NOT loosened);
    # the head has its OWN stem (a stemless hollow head is a WHOLE note, or a
    # whole rest boxed as a head, never a half -- it keeps the 2.23 narrowing
    # below); and NOTHING is on that stem, each part READ and none assumed:
    # no beam stroke joined to it (`strokes_before_hollow`, the readings a
    # hollow head's fixed-zero hides), no attached flag box, no hook at the
    # tip (a tip nobody measured is "cannot tell"), and a CV beam reader that
    # LOOKED (`_beam_reader_looked`) -- a cell with no beam at all is
    # `ran_empty`, not `reader_declined`. A tremolo slash on the stem is NOT
    # a beam (ROADMAP 2.71, built apart); if the beam reader counts one as a
    # stroke this rule stands down, which is the safe direction.
    # ⚠️ ROADMAP 2.83 FIX ROUND: only on a box that holds ONE head (`HEAD_BOX_MAX_SPACES`); a box whose size or the cell's staff space
    # is unknown cannot be said to (rule 8) and does not decide a half either.
    one_head_box = (head_box is not None and space is not None and space > 0
                    and head_box[3] / space <= HEAD_BOX_MAX_SPACES)
    if ink_hollow and own_stems and not flags \
            and strokes_before_hollow == (0, 0, 0) and one_head_box:
        beam_reader = beam_looked
        tip_looked, tip_rows = tip_ink, (tip_ink_rows or ())
        if tip_looked is None and beam_reader is not None:
            # `tip_ink` is only asked above where the old spelling of "the
            # reader spoke" held; ask it here for a cell that ran empty.
            tip_looked, tip_rows = _stem_tip_flag_ink(ev, cell, own_stems,
                                                      side)
        if beam_reader is not None and tip_looked is False:
            used.append(fill_row.id)
            used.extend(r.id for r in tip_rows)
            t, add = 2.0, 2.0
            for _ in range(n_dots):
                add /= 2.0
                t += add
            return _with_hollow_margin(Ruling(
                value={"beats": _scale(t, ratio, ev), "written": t,
                       "dots": n_dots, "beam_levels": 0,
                       "head_fill": "half"},
                reason="hollow_head_bare_stem", used=tuple(used),
                detail={**shared, "beam_reader": beam_reader,
                        "stem_tip_hook": False,
                        "notehead_ink": fill_row.detail or {}}),
                fill_row.detail or {}, raw_gate=False)

    # ⚠️⚠️ ROADMAP 2.88 (see `HEAD_HOLLOW_MIN_READINGS`): the same half, where the tip reader could not tell. The tip no longer decides
    # anything for a hollow head; the head's own reading must be firm (two rasters, a head-shaped box).
    if ink_hollow and own_stems and not flags and strokes_before_hollow == (0, 0, 0) and one_head_box \
            and head_box[3] / space >= HEAD_BOX_MIN_SPACES and head_box[2] / space <= HEAD_BOX_MAX_WIDTH_SPACES \
            and _raw_reads_firmly_hollow(fill_row.detail or {}) \
            and _hollow_readings(fill_row.detail or {}) >= HEAD_HOLLOW_MIN_READINGS \
            and beam_looked is not None and not _stem_tip_disputed(ev, cell, own_stems, side) \
            and not (tip_ink_rows and any(bool(r.value) for r in tip_ink_rows)):
        unread = _stem_tip_unread_why(ev, cell, own_stems, side)
        if unread is not None:
            used.append(fill_row.id)
            t, add = 2.0, 2.0
            for _ in range(n_dots):
                add /= 2.0
                t += add
            return _with_hollow_margin(Ruling(
                value={"beats": _scale(t, ratio, ev), "written": t,
                       "dots": n_dots, "beam_levels": 0,
                       "head_fill": "half"},
                reason="hollow_head_bare_stem", used=tuple(used),
                detail={**shared, "beam_reader": beam_looked,
                        "stem_tip_hook": None, "tip_unread": unread,
                        "hollow_readings": _hollow_readings(fill_row.detail or {}),
                        "notehead_ink": fill_row.detail or {}}),
                fill_row.detail or {}, head_box, space)

    # ⚠️⚠️ ROADMAP 2.83 FIX ROUND, RULE 8. 2.70 DECIDES a half in a BEAMLESS cell (the beam reader RAN and accepted nothing, so
    # `beam_evidence` reads `reader_declined`) over a tip read clean; where the tip is NOT read clean the head fell through all of this to
    # `head_and_marks` -- the detector's black, DECIDED, over ink that reads the head decisively hollow. That was `cannot tell` written as an
    # answer, and the new tip reader declines more tips than the 2.18c window did (Litolff pdf 3 `glyph/2/0/7/6/1`: a hollow half note main
    # decided a half, the shape reader cannot tell, and a quarter was decided). MEASURED on the Litolff tile pages: of 32 such one-head
    # boxes (main decides the same 33), 9 of the 12 looked at on the print were hollow heads and 3 were not clear. The same NARROWING 2.23 gives a head in a cell with beams (the detector's
    # black, half, whole; Sean's answer inside) now also covers the beamless-and-looked cell -- only on a box that holds ONE head
    # (`HEAD_BOX_MAX_SPACES`): a cluster box's ink windows say nothing about a head, and it keeps the detector's black as it did.
    beamless_looked = (beam_evidence == "reader_declined" and one_head_box
                       and beam_looked is not None)
    # ⚠️⚠️ ROADMAP 2.114: production boxed a BLACK head and the second detector a HOLLOW one on it. The head's own ink decides (see the block
    # comment above `_second_hollow_row`). Reached only where nothing above spoke for this head (no flag, no read hook, no 2.70 / 2.88 half).
    second_dis = None
    sh_row = _second_hollow_row(ev)
    if sh_row is not None and (sh_row.detail or {}).get("relation") == "disagrees" and base == _HEAD_BEATS["noteheadBlack"]:
        ink_rows2 = ev.rows(Q.NOTEHEAD_INK)
        ink_detail2 = (ink_rows2[-1].detail or {}) if ink_rows2 else {}
        reading2, axis2, margin2 = _second_hollow_interior(ink_detail2, head_box, space)
        second_dis = {"relation": "disagrees", "second_class": (sh_row.detail or {}).get("second_class"),
                      "second_score": (sh_row.detail or {}).get("second_score"),
                      "production_class": (sh_row.detail or {}).get("production_class"), "interior": reading2,
                      "margin_axis": axis2, "margin": margin2, "settled": "black_stands"}
        marks_free = (not flag_levels and not tip_ink and strokes_before_hollow == (0, 0, 0)
                      and (beam_evidence == "none_over_this_note" or beamless_looked))
        if reading2 in ("firm", "unclear") and marks_free:
            used.append(sh_row.id)
            used.extend(r.id for r in ink_rows2[-1:])
            tip_clear = not (tip_ink_rows and any(bool(r.value) for r in tip_ink_rows))
            if reading2 == "firm" and own_stems and not flags and one_head_box and tip_clear \
                    and not _stem_tip_disputed(ev, cell, own_stems, side) and beam_looked is not None:
                second_dis["settled"] = "hollow_read"
                t, add = 2.0, 2.0
                for _ in range(n_dots):
                    add /= 2.0
                    t += add
                return _with_hollow_margin(Ruling(
                    value={"beats": _scale(t, ratio, ev), "written": t, "dots": n_dots, "beam_levels": 0, "head_fill": "half"},
                    reason="second_hollow_confirmed", used=tuple(used),
                    detail={**shared, "second_hollow": second_dis, "notehead_ink": ink_detail2}),
                    ink_detail2, head_box, space)
            second_dis["settled"] = "narrowed_" + reading2
            return _with_hollow_margin(
                Ruling.narrow(_fill_candidates(("black", "half", "whole"), n_dots, ratio, ev, {"black": 1.0, "half": 2.0, "whole": 1.0}),
                              "second_hollow_unclear", used=tuple(used), **shared, second_hollow=second_dis,
                              notehead_ink=ink_detail2),
                ink_detail2, head_box, space)
    # ROADMAP 2.341 (`OMR_HOLLOW_HEAD_WINS`): "A head whose middle is open paper is a half note (with a stem) -- never a quarter. NEVER
    # call hollow a head whose opening is a staff-line gap, a ledger-line gap, or the gap between two fused heads." The two readings of
    # this head disagree (the box read black / between, the head's own ink hollow: `_head_reads_disagree`) and neither is sure, so the
    # note is HELD -- written GUESSED (blue) with both values as candidates, never plain. (A NARROWING here would be left red in a busy
    # bar: the bar never chooses among candidates, 2.154.) Which value is written: where the box read NOTHING (between its two
    # populations) the half (the 2.220 rule for a box 2.148 could not read); where the box read BLACK the quarter stays (Sean
    # 2026-10-28: a black head 2.148 READ is never overturned -- although on these heads it read paper above the slit; asked, not
    # assumed). Only on a head with its own stem and NOTHING read on that stem (a beam or flag on the stem says the head is black:
    # 2.43); never a whole (a stem).
    if head_reads_disagree is not None and head_reads_disagree.get("has_stem") and base == _HEAD_BEATS["noteheadBlack"] \
            and not flags and not flag_levels and not tip_ink and not levels and not one_beam_pending \
            and strokes_before_hollow == (0, 0, 0) and not _stem_tip_disputed(ev, cell, own_stems, side):
        used.append(head_reads_disagree["head_ink_row"])
        used.extend(x_ for x_ in head_reads_disagree.get("stem_used", ()) if x_ not in used)
        half, black = (_fill_candidates(("half", "black"), n_dots, ratio, ev, {"half": 1.0, "black": 1.0}))
        chosen, other = ((half, black) if (head_reads_disagree.get("box_fill") is None or head_reads_disagree.get("half_chosen"))
                         and not head_reads_disagree.get("black_chosen") else (black, half))
        plain = {k: chosen.value[k] for k in ("beats", "written", "dots", "beam_levels")}
        guess = {"rule": head_reads_disagree.get("rule", HEAD_READS_DISAGREE_RULE), "chosen": plain, "marks_blue": True, "files_under": str(Q.DURATION),
                 "candidates": [dict(plain, support=1.0), dict({k: other.value[k] for k in plain}, support=1.0)],
                 "head_ink": head_ink_read}
        return Ruling(value=plain, reason="head_reads_disagree", used=tuple(used),
                      detail={**shared, "head_reads_disagree": head_reads_disagree, HEAD_INK_GUESS_KEY: guess})
    if (beam_evidence == "none_over_this_note" or beamless_looked) and ink_hollow:
        ink_detail = fill_row.detail or {}
        used.append(fill_row.id)
        cands = []
        for fill_base, name, support in (
                (base, "black", 1.0),
                (2.0, "half", 2.0),
                (4.0, "whole", 1.0)):
            t, add = fill_base, fill_base
            for _ in range(n_dots):
                add /= 2.0
                t += add
            cands.append(Candidate(
                value={"beats": _scale(t, ratio, ev), "written": t,
                      "dots": n_dots, "beam_levels": 0,
                      "head_fill": name},
                # ⚠️ SUPPORT, NOT PROBABILITY, same convention as
                # every other branch above: `half` outranks the
                # always-available detector reading because it is
                # the single-step misread §17b's own crops show
                # (a lone quarter-valued chord in a 2/4 bar); `whole`
                # is the rarer two-step misread and ranks with the
                # detector's own reading, not above it.
                support=support))
        return _with_hollow_margin(
            Ruling.narrow(cands, "head_fill_from_ink",
                          used=tuple(used), **shared,
                          notehead_ink=ink_detail),
            ink_detail, head_box, space)

    # ⚠️⚠️ ROADMAP 2.83 FIX ROUND, RULE 8 (Sean's tiles 4 and 8, eighths the 2.18c window counted and the shape reader could not
    # tell). A tip the TWO tip witnesses DISPUTE -- the shape reader positively reads nothing hanging from it, the 2.18c window (and
    # the hook counter run under it) reads a hook -- is not a quarter and is not an eighth: the head value's own level 0 and the lowest
    # flag level the hook allows (the count where it counted, else 1). NARROWED with NO ordering claim (equal support): the bar's
    # arithmetic settles it (`reconcile_duration`), INFER labels it, and nothing here decides 0. Reached only where nothing else
    # spoke for this head (no flag box, no read hook, not an ink-hollow head -- a hollow head carries no flag).
    if beam_evidence == "none_over_this_note" and not flag_levels and not open_by_class:
        disputed = _stem_tip_disputed(ev, cell, own_stems, side)
        if disputed:
            used.extend(r.id for r in disputed)
            counted, lo, _hi = _stem_tip_hook_count(disputed)
            level = counted if counted is not None else lo
            cands = []
            for lv in (0, level):
                b = base / (2 ** lv) if lv else base
                t, add = b, b
                for _ in range(n_dots):
                    add /= 2.0
                    t += add
                cands.append(Candidate(
                    value={"beats": _scale(t, ratio, ev), "written": t,
                           "dots": n_dots, "beam_levels": lv},
                    support=1.0))
            return Ruling.narrow(cands, "tip_readers_disagree", used=tuple(used), **shared,
                                 hooks_counted=counted)

    # ⚠️⚠️ ROADMAP 2.173, `adjudicate_duration`'s WHOLE-CLASS branch, the final decision only (rule 8; engraving: a whole note has a
    # HOLLOW head and NO stem). A detector-whole box whose own ink reads FILLED, or that a stem touches, is not a whole note (53 of 56
    # exported wholes were digit loops, rest curls and whole-rest blocks: Brahms p8 s1 staff8 cell11 is a quarter rest's lower curl
    # boxed whole at 0.285): UNREAD, nothing invented. A head whose fill was not read at all is not contradicted and stands.
    if base == 4.0 and whole_needs_hollow_no_stem_enabled():
        _ink_w = ev.rows(Q.NOTEHEAD_INK)
        _hf = _head_reads_hollow_first(ev)
        _filled_w = _reads_filled((_ink_w[-1].detail or {}) if _ink_w else {}) or (_hf is not None and _hf["fill"] == "black")
        if _filled_w or own_stems:
            return Ruling.abstain("whole_class_filled_or_stemmed", used=tuple(used),
                                  filled=bool(_filled_w), own_stems=len(own_stems), **shared)

    if one_beam_pending and not levels and not flag_levels and not open_by_class:
        # 2.318 r5: the count could not say "no beam" (no stem in the map, or ink at the tip a beam could be hiding in) and nothing else spoke for this
        # head: never a bare head value (rule 8) -- the head's value or the possible beam levels; equal support where the map has no stem at all.
        cands = []
        for level in range(0, one_beam_pending + 1):
            b = base / (2 ** level) if level else base
            t, add = b, b
            for _ in range(n_dots):
                add /= 2.0
                t += add
            cands.append(Candidate(value={"beats": _scale(t, ratio, ev), "written": t, "dots": n_dots, "beam_levels": level},
                                   support=2.0 if (level == 0 and one_beam["state"] != "silent") else 1.0))
        return Ruling.narrow(cands, "beams_ambiguous", used=tuple(used), **shared)

    if no_value_without_a_stem(_page_own, base, flag_levels, levels):
        # ROADMAP 2.306 r18 (CLAUDE §4, rule 8): with the page stem reader on, a head the page read and could join to NO stem has no value of its
        # own -- a quarter (or a half) is a STEMMED head; a box with no stem and no whole-note value is held and marked, never a quarter by default.
        return Ruling.abstain("no_stem_joined", used=tuple(used), **shared)
    if beam_black is not None and beam_black["acted"] and levels:
        # ROADMAP 2.634: the head is black because a beam is joined to its stem (and to another stem's black head); its value is the beam's,
        # written READ (CLAUDE section 4: a beam read on its stem); the fill reading it overrode rides on the detail with its margin.
        return Ruling(value={"beats": scaled, "written": total, "dots": n_dots, "beam_levels": levels},
                      reason="beam_joined_to_its_stem", used=tuple(used),
                      detail={**shared, **({"second_hollow": second_dis} if second_dis is not None else {})})
    if second_dis is not None:
        # ROADMAP 2.114: black stands -- the interior reads filled / unread, or a mark is on the head. Recorded with its margin.
        return Ruling(value={"beats": scaled, "written": total,
                             "dots": n_dots, "beam_levels": levels},
                      reason="head_and_marks", used=tuple(used), detail={**shared, "second_hollow": second_dis})
    return Ruling(value={"beats": scaled, "written": total,
                         "dots": n_dots, "beam_levels": levels},
                  reason="head_and_marks", used=tuple(used), detail=shared)


def _rest_slot(ev: Evidence, box_rows) -> Tuple[Optional[float], Dict[str, Any],
                                                List[str]]:
    """This rest's centre as a staff step, in `WHOLE_REST_STEP`'s own frame.

    ⚠️ `_staff_step` IS CALLED, NOT COPIED. It is the function
    `adjudicate_notehead_is_a_whole_rest` measures the mirror case with -- *is
    this ink the detector called a notehead actually a whole rest* -- and the
    two questions are one measurement asked from opposite sides. A second
    spelling here would be free to answer differently about the same ink on
    the same page, and a reader would have no way to tell the drift from a
    reading fault.

    ⚠️ PAGE PIXELS, and the frame control is that there is no other frame
    available: `Q.GLYPH_BOX` carries `bbox_page_px` BESIDE its canonical box
    and omits it rather than inventing one, `Q.STAFF_LINES` and
    `Q.STAFF_SPACING` are filed in the page frame, and a canonical box --
    measured inside one cell rescaled so the staff span is constant -- cannot
    be compared with a staff's own lines at all. Where the page box is missing
    this returns `None` and the caller leaves the class's reading alone.

    Returns `(step, detail, used_row_ids)`; `step` is `None` where the
    measurement could not be made, and `detail` says which input was missing.
    """
    page_box = None
    used: List[str] = []
    for r in box_rows:
        page_box = (r.detail or {}).get("bbox_page_px") or page_box
    if not page_box:
        return None, {"slot": "no_page_frame"}, used

    staff = ev.subject.at(Kind.STAFF)
    lines = ev.rows(Q.STAFF_LINES, scope=Scope.SELF_AND_ANCESTORS,
                    subject=staff)
    space = ev.rows(Q.STAFF_SPACING, scope=Scope.SELF_AND_ANCESTORS,
                    subject=staff)
    if not lines or not space:
        return None, {"slot": ABSTAIN.NO_STAFF_GEOMETRY}, used
    step = _staff_step(page_box, lines[-1].value, space[-1].value)
    if step is None:
        return None, {"slot": ABSTAIN.NO_STAFF_GEOMETRY}, used
    used = [lines[-1].id, space[-1].id]

    detail: Dict[str, Any] = {"slot": "measured", "staff_step": round(step, 3)}
    # ⚠️⚠️ RECORDED HERE, DECIDED NOWHERE -- AND THE RESTRAINT IS THE POINT.
    # A staff is 8 half-steps tall in this frame (bottom line 0, top line 8),
    # so a rest measuring outside that stands on ink the cell reached but the
    # staff does not own: the measure cell is padded 4 staff spaces (6 where
    # the neighbour is far) and on a conductor's page that reaches the NEXT
    # STAFF'S ink (CLAUDE.md §10). Measured: 276 of the 433 rests that land on
    # neither convention are outside their own staff -- 186 of Breitkopf's 235
    # clustered at step -7.3, which is the next staff down, not a slot error.
    #
    # ⚠️ IT MUST NOT BECOME A SECOND ABSTAIN REASON. *Which staff owns this
    # ink* is `glyph_owner`'s contest, resolved by ladder, then range, then
    # distance, and a resolved contest DROPS the loser. A duration decision
    # inventing an ownership verdict would be a second, weaker copy of that
    # contest wearing a rhythm decision's name. So the fact goes on the record
    # beside the step and the reason word stays one.
    detail["outside_its_own_staff"] = (
        "below" if step < 0.0 else "above" if step > 8.0 else None)
    # ⚠️⚠️ `Q.REST_POSITION` IS **NOT** READ HERE, AND THE REASON IS A
    # MEASUREMENT AND A TOOL BLIND SPOT, NOT AN OVERSIGHT.
    #
    # `reach.py` names `adjudicate_duration` as that quantity's FIRST
    # CONSUMER, and on the face of it this is the day the entry comes out:
    # `positions._rest_discriminator` measures which EDGE of the rectangle is
    # nearer a line and how decisively (`attach_margin`), which is strictly
    # more of the convention than a centre is. Two things stop it.
    #
    #   1. It files ZERO rows on ALL THREE acceptance records, measured
    #      (`probe/rest_slot_and_flag_join.py`): `OMR_FAMILY_POSITIONS` is
    #      DEFAULT OFF. A rule resting on it would be inert exactly where it
    #      is needed -- CLAUDE.md §6b, reach before accuracy.
    #   2. Declaring it in `wants` opens a NEW finding on `inventory --check`
    #      -- *"duration wants 'rest_position', which no gather site observes
    #      and no decision produces"* -- because `inventory._producers` walks
    #      the AST of `gather.py` AND NOTHING ELSE, so every quantity
    #      `positions.py` observes is invisible to it. That is a blind spot in
    #      the tool, and closing it is a change to a derived check, which is
    #      its own roadmap item and not this one. Suppressing the finding with
    #      a `KNOWN_GAPS` entry would be worse: a known entry is a reason a
    #      gap EXISTS, never a reason one is acceptable.
    #
    # So the slot is measured from the box and the staff, which every record
    # carries. REMOVE THIS NOTE the day either constraint goes.
    return step, detail, used


WHOLE_REST_OWN_STAFF_ENV = "OMR_WHOLE_REST_OWN_STAFF"
#: edge-to-line tolerance in staff spaces (measured on Litolff hanging rests 0.0-0.25) and the rest's own size window.
WHOLE_REST_HANG_TOL_SP = 0.25
WHOLE_REST_HANG_W_SP = (0.9, 2.0)
WHOLE_REST_HANG_H_SP = (0.35, 1.0)


def _whole_rest_own_staff_on() -> bool:
    # ROADMAP 2.257 r2 (Sean 2026-11-03, 12/12 tiles, "Trace then land"): default ON, deny-list ("0"/"false"/"no"/"off" turns it off)
    return os.environ.get(WHOLE_REST_OWN_STAFF_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _rest_hangs_from_own_line(ev: Evidence, box_rows) -> Tuple[bool, Dict[str, Any], List[str]]:
    """Does this rect hang from one of ITS OWN staff's five lines (top edge on the line, bottom edge off every line)?"""
    page_box = None
    for r in box_rows:
        page_box = (r.detail or {}).get("bbox_page_px") or page_box
    if not page_box:
        return False, {"hang": "no_page_frame"}, []
    staff = ev.subject.at(Kind.STAFF)
    lines = ev.rows(Q.STAFF_LINES, scope=Scope.SELF_AND_ANCESTORS, subject=staff)
    space = ev.rows(Q.STAFF_SPACING, scope=Scope.SELF_AND_ANCESTORS, subject=staff)
    if not lines or not space:
        return False, {"hang": ABSTAIN.NO_STAFF_GEOMETRY}, []
    try:
        ys = [float(y) for y in lines[-1].value]
        sp = float(space[-1].value)
        top, bot = float(page_box[1]), float(page_box[3])
        w = (float(page_box[2]) - float(page_box[0])) / sp
    except (TypeError, ValueError, ZeroDivisionError):
        return False, {"hang": ABSTAIN.NO_STAFF_GEOMETRY}, []
    if len(ys) != 5 or sp <= 0:
        return False, {"hang": "not_five_lines"}, []
    h = (bot - top) / sp
    dt = min(abs(top - y) for y in ys) / sp
    db = min(abs(bot - y) for y in ys) / sp
    ok = (WHOLE_REST_HANG_W_SP[0] <= w <= WHOLE_REST_HANG_W_SP[1]
          and WHOLE_REST_HANG_H_SP[0] <= h <= WHOLE_REST_HANG_H_SP[1]
          and dt <= WHOLE_REST_HANG_TOL_SP and db > WHOLE_REST_HANG_TOL_SP)
    return ok, {"hang": "hangs" if ok else "not_hanging", "hang_top_edge_sp": round(dt, 3),
                "hang_bottom_edge_sp": round(db, 3), "hang_w_sp": round(w, 2), "hang_h_sp": round(h, 2)}, \
        [lines[-1].id, space[-1].id]


#: The three answers the slot can give, spelled as
#: `benchmarks/omr-shape-role-2026-09/probe/role_disagreement.py` spells them,
#: so the rule's census and the audit's table use ONE vocabulary.
#:
#: ⚠️⚠️ `class_not_contradicted` IS NOT `the slot confirms the class`, and the
#: weaker word is the true one. Each class's band is bounded only on the side
#: the other convention lies on (see `_rest_slot_verdict`), so ink displaced
#: AWAY from both slots -- 97 Breitkopf and 13 Litolff rests standing wholly
#: ABOVE the staff they are filed on -- falls in here rather than in a
#: disagreement bucket. Calling that `agrees` would be this rule claiming
#: corroboration it has not got, and 2.12b-cal made the word truer still: the
#: whole-rest band now reaches a step and a third below its slot, so a great
#: deal of what it covers is ink it can say nothing against.
SLOT_NOT_CONTRADICTED = "class_not_contradicted"
SLOT_OTHER = "lands_on_the_other_convention"
SLOT_NEITHER = "lands_on_neither_convention"


def _rest_slot_verdict(name: str, step: Optional[float]) -> Optional[str]:
    """Which of the three the slot says -- or `None` where nothing was measured.

    ⚠️⚠️ **ROADMAP 2.12b-cal: THE BANDS ARE MEASURED, AND EACH CLASS IS
    BOUNDED ONLY ON THE SIDE THE OTHER CONVENTION LIES ON.** 2.12b asked
    *which of two slots one line apart is this ink nearer*, with a slack of
    half the gap -- a comparison whose answer is fixed by the convention's two
    nominal lines and cannot be widened past 1.0 without going silent
    everywhere. Sean adjudicated the rows it fired on: **ten of ten are whole
    rests**, at steps 4.16-4.713. So the comparison was reading a real
    population's low tail as a role error.

    What replaced it is a BAND per class, from the plate:

      * a `restWhole` is contradicted only BELOW
        `WHOLE_REST_STEP - REST_SLOT_TOLERANCE_WHOLE` (5.5 - 1.35 = 4.15) --
        the extent of the print-confirmed whole-rest population;
      * a `restHalf` only ABOVE
        `HALF_REST_STEP + REST_SLOT_TOLERANCE_HALF` (4.5 + 0.5 = 5.0) --
        NOT measured, because these plates print 3 half rests inside a staff.

    ⚠️ AND NO EDGE ON THE FAR SIDE, WHICH IS A CONVENTION ARGUMENT AND NOT A
    TOLERANCE CHOICE. There is no third rest convention above the whole rest's
    slot or below the half rest's, so ink there is DISPLACED, not AMBIGUOUS,
    and displacement is not this decision's question -- 111 confirmed rests
    stand outside their own staff altogether and `glyph_owner` owns that
    contest. An upper edge on the whole band would convert 2-3% of a
    print-confirmed population into abstentions to answer a question nothing
    asked.

    ⚠️ `other` AND `neither` ARE TWO FACTS THAT MUST NOT COLLAPSE. Ink landing
    where the OTHER convention puts a rest is a role error the geometry could
    repair; ink landing on NEITHER is a rectangle standing where no rest of
    either kind can hang, which is a weaker claim and a different finding. The
    other band's far edge is carried over from the whole rest's own measured
    tolerance -- the two glyphs are the same rectangle and whatever displaces
    one displaces the other -- and it only ever bounds a NARROWING, never
    creates a DECISION.

    ⚠️ THE AUDIT PROBE NO LONGER AGREES WITH THIS FUNCTION, AND THAT IS
    DELIBERATE. `benchmarks/omr-shape-role-2026-09/probe/role_disagreement.py`
    `f_rest_whole_half` keeps the nominal 0.5 because it is the 2.12 AUDIT's
    frozen measurement, and its 134 / 433 split is the population this
    calibration was derived against; a probe rewritten to match the rule it
    priced would be a probe that can no longer price it.
    `probe/rest_slot_calibration.py` records both verdicts per row for exactly
    this reason.
    """
    slot = _REST_SLOT_BY_CLASS.get(name.lower())
    if slot is None or step is None:
        return None
    if slot == WHOLE_REST_STEP:
        if step >= WHOLE_REST_STEP - REST_SLOT_TOLERANCE_WHOLE:
            return SLOT_NOT_CONTRADICTED
        return (SLOT_OTHER
                if step >= HALF_REST_STEP - REST_SLOT_TOLERANCE_WHOLE
                else SLOT_NEITHER)
    if step <= HALF_REST_STEP + REST_SLOT_TOLERANCE_HALF:
        return SLOT_NOT_CONTRADICTED
    return (SLOT_OTHER if step <= WHOLE_REST_STEP + REST_SLOT_TOLERANCE_WHOLE
            else SLOT_NEITHER)


def _rest_ruling(ev: Evidence, rest_rows) -> Ruling:
    """A rest's value is its SHAPE, and for two of the classes its SLOT.

    ⚠️⚠️ ROADMAP 2.12b. `restWhole` and `restHalf` are THE SAME RECTANGLE and
    differ only in which line they touch and on which side -- a whole rest
    HANGS below the fourth line from the bottom, a half rest SITS on the
    third. The registry says so in terms: *the vertical slot is the rest's
    IDENTITY, not decoration -- NO shape, size or aspect-ratio classifier can
    ever separate a whole rest from a half rest.* So the detector deciding
    between them is reporting something it cannot know, and this function
    used to take that report as the value.

    It no longer does. The slot is MEASURED (`_rest_slot`) and the class
    becomes the corroborating witness, recorded beside it:

      * the measurement does not contradict the class -> DECIDED exactly as
        before, with `slot_says: "class_not_contradicted"` on the record --
        the weaker word, deliberately, because each band is bounded only on
        the side facing the other convention and ink displaced away from BOTH
        slots also lands here;
      * the rectangle lands on the OTHER convention -> NARROWED over both
        values, the measured one first. Not flipped: see the branch's own
        note -- a bowed plate and multi-voice displacement both move a rest
        off its slot, and EXPORT already refuses to argmax a narrowing;
      * it lands on NEITHER -> ABSTAIN. No fallback to the class, because the
        class is the guess the ink has just contradicted.

    ⚠️⚠️ ROADMAP 2.12b-cal, 2026-09-23 -- **THE BANDS CAME FROM THE PLATES,
    NOT FROM THE CONVENTION'S NOMINAL LINES.** 2.12b's slack was half the gap
    between the two slots, so the rule contradicted a `restWhole` below step
    4.75; Sean adjudicated ten of the rows that fired and **all ten are whole
    rests**, measured at 4.16-4.713. The print-confirmed whole-rest population
    (n = 3,259 over the three acceptance records, p5 5.01 / p50 5.41 / p95
    5.91, reaching to 4.16) is one continuous distribution with **no gap
    anywhere through the half rest's slot** -- and the half-rest population
    that would have to separate from it is **3 rows inside a staff in the
    whole corpus**. So the two families do not separate on this repertoire,
    and `REST_SLOT_TOLERANCE_WHOLE` says by how much. 124 of the 134 rows
    2.12b narrowed are DECIDED whole here; the slot's remaining claim is the
    ~40 rows a step or more below even that.

    ⚠️ ONLY THOSE TWO CLASSES. Every other rest names its value by its shape
    and no slot can speak to it; `_REST_SLOT_BY_CLASS` holds the whole domain.

    ⚠️ THE TABLE IS `rhythm._REST_DURATIONS`, IMPORTED RATHER THAN RESTATED.
    It is the paid-for mapping, including the two entries it deliberately
    omits -- `restHBar` / `restHNr` are MULTI-MEASURE REST INDICATORS and name
    no single value, so the lookup returns None and this abstains with a
    reason instead of inventing one.

    ⚠️ A TUPLET DOES NOT SCALE A REST HERE, and that is a measured position
    rather than an omission: pairing a rest to a beam group needs a signal the
    beam box does not carry, so the legacy reader leaves rests out of the
    ratio and so does this. A triplet whose middle member is a rest therefore
    comes out long; that is the honest reading of the evidence available, and
    it is recorded (`tuplet_in_cell`) so a later decision can see the case
    without re-deriving it.

    ⚠️ AND THE BAR-LENGTH CONVENTION IS NOT HERE. A lone whole rest stands for
    the BAR whatever the meter -- 90.3% of wrong rest durations on the scan
    gate are exactly that -- but it is a fact about the CELL and the METER,
    not about the glyph, so it belongs to EVALUATE where the meter is settled.
    See `consequences.size_measure_rest`.
    """
    from ...rhythm import _rest_duration

    row = max(rest_rows, key=lambda r: (r.score or 0.0))
    found = _rest_duration(str(row.value))
    if found is None:
        return Ruling.abstain("unreadable_rest", rest=str(row.value),
                              note="multi-measure indicator: names no single "
                                   "value")
    base, written_type = found

    # ⚠️ THE SAME READ A NOTEHEAD MAKES, AND IT USED TO BE `ev.rows(Q.AUG_DOT)`
    # ON THE REST'S OWN GLYPH SUBJECT -- the exact fault fixed for noteheads,
    # in this same function, one branch over: GATHER files a dot at the DOT's
    # subject, so asking the rest's own subject for one returns nothing and
    # every dotted rest read as undotted. Measured over the three documents,
    # 848 `aug_dot` rows attach 752 to a notehead and exactly ONE to a rest,
    # so this is CONSISTENCY rather than payoff -- what it removes is a module
    # that dots noteheads and silently not rests, which is worse than the
    # even gap it replaced.
    cell = ev.subject.at(Kind.CELL)
    box = ev.rows(Q.GLYPH_BOX)
    rest_box = _xywh_head(box[-1].value) if box else None
    space_row = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS,
                        subject=cell)
    space = float(space_row[-1].value) if space_row else None
    dots = _attached_dots(ev, cell, rest_box, space)
    used = [row.id] + [r.id for r in dots]
    if box:
        used.append(box[-1].id)
    if space_row:
        used.append(space_row[-1].id)
    # ROADMAP 2.721 (switch `OMR_SMALL_PRINT_RULES`, rule `rest_dot`, default OFF): a rest carries no augmentation dot. NOT CONFIRMED by Sean
    # (`small_rules`), so the dot is not refused: the rest is written without it, GUESSED (blue), the dotted length its other candidate.
    dotted_rest, dots = (list(dots), []) if dots and _small_rules.on("rest_dot") else ([], dots)
    total, add = base, base
    for _ in range(len(dots)):
        add /= 2.0
        total += add

    ratio = ev.verdict(Q.TUPLET_RATIO, subject=ev.subject.at(Kind.CELL))
    detail: Dict[str, Any] = {
        "rest": str(row.value), "written_type": written_type,
        "tuplet_in_cell": ratio is not None and ratio.value is not None}
    if dotted_rest:
        full = 2.0 * base - base / 2.0 ** len(dotted_rest)
        detail["dot_beside_a_rest"] = {"dots": [r.subject.to_key() for r in dotted_rest], "candidates": [
            {"value": {"beats": b, "written": b, "dots": n, "beam_levels": 0, "is_rest": True}, "support": s}
            for b, n, s in ((base, 0, 1.0), (full, len(dotted_rest), 0.0))]}

    # ── ROADMAP 2.12b — THE SLOT DECIDES; THE CLASS CORROBORATES ────────────
    step, slot_detail, slot_used = _rest_slot(ev, box)
    detail.update(slot_detail)
    used.extend(slot_used)
    slot = _rest_slot_verdict(str(row.value), step)
    detail["slot_says"] = slot
    if slot is not None:
        detail["slot_convention"] = {
            "restWhole": WHOLE_REST_STEP, "restHalf": HALF_REST_STEP,
            # ⚠️ BOTH, AND NAMED APART, because one is MEASURED HERE from the
            # print-confirmed population (2.12b-cal) and the other is the
            # convention's own midpoint on a plate that prints nothing to
            # measure. A record that carried one number could not say which.
            "tolerance_below_whole_half_steps": REST_SLOT_TOLERANCE_WHOLE,
            "tolerance_above_half_half_steps": REST_SLOT_TOLERANCE_HALF,
            "whole_band_from": round(
                WHOLE_REST_STEP - REST_SLOT_TOLERANCE_WHOLE, 3),
            "half_band_to": round(
                HALF_REST_STEP + REST_SLOT_TOLERANCE_HALF, 3),
            "frame": "bottom line 0, one step per half space, up positive"}

    # ROADMAP 2.531 (flag OMR_REST_LINE_AND_SIDE, default ON): the block's own ink against its own staff's lines AT ITS OWN x decides whole
    # against half; the detector's class is a witness, never the judge. Acts only where today's reading would hold the rest out (the slot) or
    # where the ink and the class disagree; never from the bar's arithmetic.
    if str(row.value).lower() in ("restwhole", "resthalf") and rest_line_and_side_enabled():
        by_side = _rest_by_line_and_side(ev, row, slot, len(dots), used, detail)
        if by_side is not None:
            return by_side

    # ROADMAP 2.257 (flag OMR_WHOLE_REST_OWN_STAFF, default ON since 2026-11-03): a whole rest HANGS from a staff line -- any of its own staff's
    # five lines, not only the fourth -- and a half rest STANDS on one. The centre-step slot above tests ONE absolute height
    # (the 4th line), so a Litolff whole rest that hangs from another line (alternate bars of one staff, a displaced voice)
    # lands on 'neither' and is held out. The ink's own edge against its own staff's lines decides, never the class alone:
    # hung = top edge on a line and the bottom edge off every line; anything else keeps the slot's answer.
    if slot in (SLOT_NEITHER, SLOT_OTHER) and str(row.value).lower() == "restwhole" and _whole_rest_own_staff_on():
        hang, hang_detail, hang_used = _rest_hangs_from_own_line(ev, box)
        detail.update(hang_detail)
        if hang:
            return Ruling(
                value={"beats": total, "written": total, "dots": len(dots),
                       "beam_levels": 0, "is_rest": True},
                reason="rest_hangs_from_own_line", used=tuple(used + hang_used), detail=detail)

    if slot == SLOT_NEITHER:
        # ⚠️ ABSTAIN, AND THE REST IS HELD OUT RATHER THAN VALUED. This is a
        # rectangle standing where NEITHER convention puts a rest, so the one
        # measurement that can separate a whole rest from a half rest has
        # separated nothing -- and the class cannot be fallen back on, because
        # the class is precisely the guess this ink has just contradicted.
        # CLAUDE.md §2 rule 8: a fallback never converts *cannot tell* into an
        # answer, and 4.0 quarters of silence is a very loud answer.
        #
        # ⚠️ IT IS THE BIGGER BUCKET AND THE WEAKER CLAIM -- 433 rows against
        # 134 on the two scans -- and `benchmarks/omr-shape-role-2026-09/`
        # §5 says in terms that it is a DIFFERENT finding. Crops go to Sean
        # (`out/print/`); nothing here reads the population as repaired.
        return Ruling.abstain("rest_stands_where_no_rest_hangs", **detail)

    if slot == SLOT_OTHER:
        # ⚠️ NARROWED, NOT FLIPPED, AND THE REFUSAL TO FLIP IS THE POINT.
        # The geometry is the measurement that can separate these two glyphs
        # and the class is a guess from a crop -- but the convention's own
        # registry entry names two killers for the absolute slot on this
        # repertoire: a scanned staff tilts and bows up to a whole step, and
        # *in multi-voice writing rests are displaced from their default
        # position*, which destroys the absolute-position discriminator
        # outright. Deciding here would be a default flipped on agreement
        # with our own reading, which CLAUDE.md §2 rule 5 forbids until a
        # print check says otherwise. EXPORT already refuses to argmax a
        # narrowing, so the bar is held out and counted rather than filled
        # with either answer.
        #
        # ⚠️ THE ORDER IS THE CLAIM. `support` is in this decision's own units
        # and is not a probability: the MEASURED slot outranks the class,
        # which is the whole of "shape from the class, role from the geometry"
        # said as a number a later stage can read.
        other_name = ("restHalf" if str(row.value).lower() == "restwhole"
                      else "restWhole")
        other = _rest_duration(other_name)
        cands = [Candidate(value={"beats": total, "written": total,
                                  "dots": len(dots), "beam_levels": 0,
                                  "is_rest": True, "rest": str(row.value)},
                           support=1.0)]
        if other is not None:
            o_total, add = other[0], other[0]
            for _ in range(len(dots)):
                add /= 2.0
                o_total += add
            cands.append(Candidate(
                value={"beats": o_total, "written": o_total,
                       "dots": len(dots), "beam_levels": 0, "is_rest": True,
                       "rest": other_name},
                support=2.0))
        return Ruling.narrow(cands, "rest_slot_contradicts_class",
                             used=tuple(used),
                             **{**detail, "slot_prefers": other_name})

    # ROADMAP 2.372 rule 1 (flag `OMR_REST_VALUE_BY_INK_HEIGHT`, default ON): the rest's own ink height names its value.
    held = _rest_box_is_a_stem(ev, row, space, detail)
    if held is not None:
        return held
    by_ink = _rest_value_from_ink_height(ev, row, len(dots), used, detail)
    if by_ink is not None:
        return by_ink

    return Ruling(
        value={"beats": total, "written": total, "dots": len(dots),
               "beam_levels": 0, "is_rest": True},
        reason="rest_class", used=tuple(used), detail=detail)


#: ROADMAP 2.531. STAGED ADJUDICATE. A WHOLE REST HANGS FROM A LINE, A HALF REST SITS ON ONE: the same block of ink, told apart only by which
#: line it touches and on which side (page-facts; Sean 2026-11-03 "a whole rest hanging off the bottom of the staff" is still a whole rest).
#: THE RULE, in Sean's words (2026-12-15, SCOPE general): *"If the rectangle is above a line, it's a half. If it's below a line, then it's a whole."* The side of the
#: line the rectangle stands on decides it -- never which line, never the detector's class. The edge measurement below is the number beside that sentence: the
#: block's BOTTOM edge on a line (the block above it) = half, `rest_sits_on_its_line`; its TOP edge on a line (the block below it) = whole, `rest_hangs_from_own_line`.
#: The OLD reader (`_rest_slot`, `_rest_slot_verdict`) asked instead how high the rectangle's centre stands on the staff against two fixed heights (the 4th and the middle line), staff-wide.
#: CAUSE (Step 0, benchmarks/rest-line-and-side-2531-2026-12/FINDINGS.md): the slot test reads ONE absolute height on the staff-wide lines, so
#: a half rest displaced to another line in a two-voice bar (Mozart: it sits on the 4th line or on the top line) is held out, a Litolff whole
#: rest hanging off the bottom line is held out where the staff tilts, and a half rest on the middle line under a `restWhole` box is written
#: as a whole rest (the whole band reaches down through the half rest's slot). The page stroke map files each stroke's two ends in steps from
#: its staff's lines AT THEIR OWN x (`stroke_map.LocalStaff.lines_at`, read on the raw raster), so the block's top and bottom edges are
#: placed against the lines where the block stands.
#: NEVER: from the bar's arithmetic; on a block whose edges cannot be told (both on lines, or neither: it abstains here and today's reading
#: stands, the candidates and the signed margin filed in `detail["line_and_side"]`); on ink another mark's reader owns (a head, beam, word...);
#: on ink that is not one block of a rest's size; on any class but `restWhole` / `restHalf`.
REST_LINE_AND_SIDE_ENV = "OMR_REST_LINE_AND_SIDE"
#: an edge stands ON a line when it is within a quarter space of it (2.257's `WHOLE_REST_HANG_TOL_SP`), in half-space steps
REST_EDGE_ON_LINE_STEPS = 2.0 * WHOLE_REST_HANG_TOL_SP
#: the block's main stroke holds at least this share of the box's page ink (Sean's judged rests on the two plates and Mozart: a lone block)
REST_BLOCK_INK_SHARE_MIN = 0.8


def rest_line_and_side_enabled() -> bool:
    """`OMR_REST_LINE_AND_SIDE` (ROADMAP 2.531), default ON (landed 2026-12-15; deny-list: unset = ON, 0/false/no/off/empty = OFF)."""
    return os.environ.get(REST_LINE_AND_SIDE_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def rest_line_and_side(main: Any) -> Dict[str, Any]:
    """Which line the block touches and on which side, from ONE page stroke (a `StrokeView`: page px, `ends` with `end_steps` against the
    staff's own lines at their own x, `space_px` the local staff space). Pure. Returns `side` "hangs" / "sits" / "cannot_tell" (or `why`)."""
    try:
        half = float(main.space_px) / 2.0
        e, s = list(main.ends), list(main.end_steps)
        x, y, w, h = (float(v) for v in main.box[:4])
    except (TypeError, ValueError, AttributeError):
        return {"why": "no_local_steps"}
    if half <= 0 or len(e) < 4 or len(s) < 2:
        return {"why": "no_local_steps"}
    top_line = ((e[1] - s[0] * half) + (e[3] - s[1] * half)) / 2.0     # the staff's top line at the block's own x, page px
    top, bottom = (y - top_line) / half, (y + h - top_line) / half       # edges in steps from the top line (down positive)
    w_sp, h_sp = w / (2.0 * half), h / (2.0 * half)

    def off(step: float) -> float:          # steps to the nearest line or ledger position
        return abs(step - 2.0 * round(step / 2.0))
    dt, db = off(top), off(bottom)
    out = {"top_step": round(top, 2), "bottom_step": round(bottom, 2), "top_off_line": round(dt, 2), "bottom_off_line": round(db, 2),
           "w_sp": round(w_sp, 2), "h_sp": round(h_sp, 2), "margin_steps": round(db - dt, 2),      # > 0 hangs, < 0 sits
           "candidates": ["restWhole", "restHalf"]}
    if not (WHOLE_REST_HANG_W_SP[0] <= w_sp <= WHOLE_REST_HANG_W_SP[1] and WHOLE_REST_HANG_H_SP[0] <= h_sp <= WHOLE_REST_HANG_H_SP[1]):
        out["side"] = "cannot_tell"; out["why"] = "not_a_rest_sized_block"
        return out
    if dt <= REST_EDGE_ON_LINE_STEPS < db:
        out["side"], out["line_step"] = "hangs", int(2 * round(top / 2.0))
    elif db <= REST_EDGE_ON_LINE_STEPS < dt:
        out["side"], out["line_step"] = "sits", int(2 * round(bottom / 2.0))
    else:
        out["side"] = "cannot_tell"
    return out


def _whole_rest_claimed(ev: Evidence, page: int) -> set:
    """ROADMAP 2.721: the page strokes a READ, uncontested page claim gives to a whole rest."""
    from ..adjudicate import Evidence as _Ev, REGISTRY
    psub, out = Subject(Kind.PAGE, page=page), set()
    for r in _Ev(ev.log, psub, REGISTRY[Q.DURATION]).rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
        d = r.detail or {}
        if d.get("owner") == "whole_rest" and d.get("standing") == "READ" and not d.get("contested"):
            out.update(int(o[0] if isinstance(o, (list, tuple)) else o) for o in d.get("page_strokes") or ())
    return out


def _rest_by_line_and_side(ev: Evidence, row, slot: Optional[str], n_dots: int, used: List[str],
                           detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.531: the line-and-side ruling for a `restWhole` / `restHalf` box, or None (today's reading stands)."""
    from ...rhythm import _rest_duration
    srows = ev.rows(Q.GLYPH_STROKES)
    if not srows:
        detail["line_and_side"] = {"why": "no_stroke_rows"}
        return None
    sd = srows[-1].detail or {}
    ink = [p for p in (sd.get("page_ink") or ()) if isinstance(p, (list, tuple)) and len(p) >= 2 and int(p[0]) >= 0]
    allpx = sum(float(p[1]) for p in (sd.get("page_ink") or ()) if isinstance(p, (list, tuple)) and len(p) >= 2)
    if not ink or allpx <= 0:
        detail["line_and_side"] = {"why": "no_page_ink"}
        return None
    big = max(ink, key=lambda p: float(p[1]))
    share = float(big[1]) / allpx
    page = ev.subject.page
    views = {v.ordinal: v for v in _page_ink(ev, page)["views"]}
    main = views.get(int(big[0]))
    if main is None:
        detail["line_and_side"] = {"why": "no_page_stroke"}
        return None
    m = rest_line_and_side(main)
    m["ink_share"] = round(share, 2)
    m["detector_class"] = str(row.value)
    detail["line_and_side"] = m
    if share < REST_BLOCK_INK_SHARE_MIN:
        m["why"] = "not_one_block"
        return None
    fam = (main.family or "").lower()
    if fam and "rest" not in fam and _small_rules.on("whole_rest") and main.ordinal in _whole_rest_claimed(ev, page):
        # ROADMAP 2.721: the page-wide pass claims this block, READ, as a whole rest; the owner read above came from a bar's crop (the box of the `sf`
        # printed over the rest, Litolff p9 Flute 284). The page claim came first: a later reader may mark claimed ink, never take it.
        m["owner_in_the_bars_crop"], fam = fam, ""
    if fam and "rest" not in fam:          # never a rest from ink another mark's reader owns
        m["why"] = "ink_owned_by:" + fam
        return None
    if m.get("side") not in ("hangs", "sits"):
        return None                       # cannot tell: today's reading stands; both candidates and the margin are on the record
    measured = "restWhole" if m["side"] == "hangs" else "restHalf"
    cls = str(row.value)
    m["class_witness"] = "agrees" if measured.lower() == cls.lower() else "disagrees"
    if m["class_witness"] == "agrees" and slot not in (SLOT_NEITHER, SLOT_OTHER):
        return None                       # today's reading already writes what the ink says
    found = _rest_duration(measured)
    if found is None:
        return None
    total, add = found[0], found[0]
    for _ in range(n_dots):
        add /= 2.0
        total += add
    det = {**detail, "rest": measured, "detector_class": cls}
    used2 = list(used) + [srows[-1].id] + ([main.row_id] if main.row_id else [])
    val = {"beats": total, "written": total, "dots": n_dots, "beam_levels": 0, "is_rest": True}
    if measured == "restWhole":     # the rectangle hangs below a line: a whole (Sean 2026-12-15)
        return Ruling(value=val, reason="rest_hangs_from_own_line", used=tuple(used2), detail=det)
    return Ruling(value=val, reason="rest_sits_on_its_line", used=tuple(used2), detail=det)


#: ROADMAP 2.531 round 3 (same flag). Sean, 2026-12-15, on Litolff p11 `glyph/11/0/2/4/5` (a restWhole box): *"a part of a tie where it coincides
#: with a staff line"*. NEVER: a rest is never a tie's or slur's ink. A tie or slur that crosses a staff line leaves, after the line is taken out, a
#: block of rest size at the crossing; the arc's own thin ink runs on from the block's end, up or down away from the line. A real rest's ends stand
#: alone: whatever arc stands over it, no piece of the arc's ink leaves the rest's end at the rest's height.
#: OURS (not confirmed): how far from the block's end the arc's piece may stop (the staff line's own cut), how far from the block's height it may
#: stand, and how far its far end must lie from its near end (it leaves the line).
REST_ARC_GAP_SP = 2.0
REST_ARC_LEVEL_SP = 0.75
REST_ARC_LEAVES_SP = 0.4


def rest_block_continues_into_arc(main: Any, pieces: Sequence[Any]) -> Dict[str, Any]:
    """Pure. Does any arc-owned page stroke in `pieces` (`StrokeView`s, page px, `ends` x0 y0 x1 y1) run on from `main`'s end at the block's own
    height, leaving the line? Returns `continues` plus the best piece's ordinal, gap and level offset (staff spaces) and the signed margins
    (> 0 inside the cut). Measures the ink's own ends, never a box."""
    out: Dict[str, Any] = {"continues": False, "pieces_seen": 0}
    try:
        sp = float(main.space_px)
        mx, my, mw, mh = (float(v) for v in main.box[:4])
    except (TypeError, ValueError, AttributeError):
        out["why"] = "no_block"
        return out
    if sp <= 0:
        out["why"] = "no_block"
        return out
    best = closest = None
    for s in pieces:
        e = list(getattr(s, "ends", ()) or ())
        if len(e) < 4 or s.ordinal == main.ordinal:
            continue
        out["pieces_seen"] += 1
        ends = [(float(e[0]), float(e[1])), (float(e[2]), float(e[3]))]
        def dgap(pt):
            return 0.0 if mx <= pt[0] <= mx + mw else min(abs(pt[0] - mx), abs(pt[0] - mx - mw))
        def dlev(pt):
            return 0.0 if my <= pt[1] <= my + mh else min(abs(pt[1] - my), abs(pt[1] - my - mh))
        near, far = sorted(ends, key=lambda pt: (dgap(pt), dlev(pt)))
        beyond = near[0] < mx or near[0] > mx + mw         # the piece leaves from outside the block's own span
        gap, lev, leave = dgap(near) / sp, dlev(near) / sp, abs(far[1] - near[1]) / sp
        cand = {"piece": s.ordinal, "gap_sp": round(gap, 2), "level_sp": round(lev, 2), "leaves_sp": round(leave, 2),
                "margin_gap": round(REST_ARC_GAP_SP - gap, 2), "margin_level": round(REST_ARC_LEVEL_SP - lev, 2),
                "margin_leaves": round(leave - REST_ARC_LEAVES_SP, 2)}
        cand["beyond"] = beyond
        tight = min(cand["margin_gap"], cand["margin_level"], cand["margin_leaves"]) if beyond else -9.0
        if tight >= 0 and (best is None or cand["gap_sp"] < best["gap_sp"]):
            best = cand
        if closest is None or tight > closest[0]:
            closest = (tight, cand)
    if best is not None:
        out.update(best)
        out["continues"] = True
    elif closest is not None:
        out["closest"] = closest[1]          # a refusal says how close it came: the nearest piece and the signed margins
    return out


def _in_a_read_words_ink(ev: Evidence, page: int, box: Sequence[float]) -> bool:
    """ROADMAP 2.721 (`OMR_SMALL_PRINT_RULES`, rule `whole_rest`). Does this page stroke stand inside the ink of a word or dynamic the page-wide pass
    READ and claimed (`Q.CLAIMED_AREA`, owner `word`, its value the ink's own extent)? Litolff p9 Clarinet 277: the top of the printed `f` was taken for
    a tie running on from the whole rest beside it."""
    x0, y0, x1, y1 = float(box[0]), float(box[1]), float(box[0]) + float(box[2]), float(box[1]) + float(box[3])
    for r in ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_DESCENDANTS, subject=Subject(Kind.PAGE, page=page)):
        d, v = r.detail or {}, r.value
        if (d.get("owner") == "word" and d.get("unit") == "area" and d.get("standing") == "READ" and isinstance(v, (list, tuple)) and len(v) == 4
                and v[0] - 1 <= x0 and v[1] - 1 <= y0 and x1 <= v[2] + 1 and y1 <= v[3] + 1):
            return True
    return False


def rest_is_arc_ink(ev: Evidence, box_row) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.531 r3 (flag `OMR_REST_LINE_AND_SIDE`, default ON). STAGED ADJUDICATE. For a `restWhole` / `restHalf` box: the page stroke that is
    the block, the detector arc boxes (tie / slur) that cover that same stroke, the other page strokes those arc boxes cover (the arc's own ink),
    and `rest_block_continues_into_arc` over them. None = no block / no arc box over it (nothing to say); else the measure's dict (`continues`
    True = the block is the arc's ink)."""
    from .. import stroke_owner as _SO
    if not rest_line_and_side_enabled() or str(box_row.value[0] if isinstance(box_row.value, (list, tuple)) and box_row.value else "").lower() not in ("restwhole", "resthalf"):
        return None
    cell = ev.subject.at(Kind.CELL)
    page = getattr(ev.subject, "page", None)
    if cell is None or page is None:
        return None
    own = ev.rows(Q.GLYPH_STROKES)
    sd = (own[-1].detail or {}) if own else {}
    ink = [p for p in (sd.get("page_ink") or ()) if isinstance(p, (list, tuple)) and len(p) >= 2 and int(p[0]) >= 0]
    if not ink:
        return None
    big = max(ink, key=lambda p: float(p[1]))
    views = {v.ordinal: v for v in _page_ink(ev, int(page))["views"]}
    main = views.get(int(big[0]))
    if main is None:
        return None
    arc_keys = set()
    for b in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        v = b.value
        if isinstance(v, (list, tuple)) and v and _SO.family_of(str(v[0]), (b.detail or {}).get("category")) == "arc":
            arc_keys.add(b.subject.to_key())
    pieces, over = [], []
    for r in ev.rows(Q.GLYPH_STROKES, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if r.subject.to_key() not in arc_keys:
            continue
        ords = [int(p[0]) for p in ((r.detail or {}).get("page_ink") or ()) if isinstance(p, (list, tuple)) and int(p[0]) >= 0]
        if main.ordinal in ords:
            over.append(r.subject.to_key())
            pieces += [views[o] for o in ords if o in views and o != main.ordinal]
    if not over:
        return None
    if pieces and _small_rules.on("whole_rest"):        # ROADMAP 2.721: a piece of a dynamic or a word is not the arc's ink running on
        pieces = [s for s in pieces if not _in_a_read_words_ink(ev, int(page), s.box)]
    m = rest_block_continues_into_arc(main, pieces)
    m["arc_boxes"] = over
    m["block"] = main.ordinal
    return m


def _rest_box_is_a_stem(ev: Evidence, row, space: Optional[float], detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.372 rule 1, the "not" half (flag `OMR_REST_VALUE_BY_INK_HEIGHT`, default ON). STAGED ADJUDICATE.

    Sean, 2026-11-30: boxes *"can help us tell what something is not"*. A quarter-rest box whose own ink is a straight stroke longer
    than any rest's (Brahms), or whose box stands taller than any rest box he judged right on the plate (Litolff), is a stem, not a rest
    (his tiles: *"the stem of an eighth note"*, *"the stem of a couple of eighth notes"*): HELD -- the duration abstains
    (`taller_than_one_rest`, the margin filed), so EXPORT writes no quarter rest there and the bar is marked unread (rule 8). Never says
    what the box is. None = the rule says nothing."""
    from .. import symbol_size as _SS
    if not _SS.rest_enabled() or not space or space <= 0:
        return None
    ident = ev.rows(Q.DOCUMENT_IDENTITY, subject=DOCUMENT)
    edition = _SS.hold_edition(ident[-1].detail) if ident else None
    if edition is None or str(row.value).lower() != "restquarter":
        return None
    gs = ev.rows(Q.GLYPH_STROKES)
    covered = [int(o) for o in gs[-1].value] if gs and isinstance(gs[-1].value, (list, tuple)) else []
    from ..record import STROKE_GLYPH_BASE
    cell = ev.subject.at(Kind.CELL)
    strokes: Dict[int, Dict[str, Any]] = {}
    for r in ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        g = getattr(r.subject, "glyph", None)
        if g is not None and STROKE_GLYPH_BASE <= g < 400_000:
            strokes[g - STROKE_GLYPH_BASE] = {**(r.detail or {}), "kind": str(r.value)}
    box = ev.rows(Q.GLYPH_BOX)
    box_h = float(box[-1].value[4]) / space if box and isinstance(box[-1].value, (list, tuple)) and len(box[-1].value) >= 5 else None
    bv = box[-1].value if box and isinstance(box[-1].value, (list, tuple)) and len(box[-1].value) >= 5 else None
    said = _SS.rest_box_is_not_one_rest(row.value, box_h, strokes, covered, edition,
                                        box_y=float(bv[2]) if bv else None, box_h=float(bv[4]) if bv else None)
    if said is None:
        return None
    detail["not_one_rest"] = said
    return _margins.attach(
        Ruling.abstain("taller_than_one_rest", **detail),
        margin=said["margin"], axis="straight_stroke_or_box_spaces", unit="staff spaces", band={"rest": [0.0, said["bound_sp"]]},
        would_choose=("not_one_rest",))


def _rest_value_from_ink_height(ev: Evidence, row, n_dots: int, used: List[str], detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.372 rule 1 (flag `OMR_REST_VALUE_BY_INK_HEIGHT`, default ON). STAGED ADJUDICATE.

    Sean, 2026-11-30: *"Because boxes can be put up randomly, I don't think they can help us identify what something is, but I do
    think they can help us tell what something is not."* -- *"something like a rule like that might prevent it from accidentally
    calling it something that it's not."*

    A rest's value is told by how tall its ink stands (a quarter about three spaces, an eighth about two): the box says where to
    look, the rest's own connected ink in the stroke map says how tall (`symbol_size.rest_ink`). Where the height names ONE kind and
    the detector class names another, the value is the ink's -- written GUESSED (blue) with both candidates, because the bands are
    measured on one plate (CLAUDE §4; `export.guess_of`). Never from the box; never where the height sits between kinds, names two
    kinds, or the rest's ink is one piece with a neighbour: then None and the reading stays as it was, with what the ink said
    (candidates and signed margin) filed in `detail["rest_ink_height"]`. Scoped to the measured edition (`symbol_size.in_scope`)."""
    from .. import symbol_size as _SS
    if not _SS.rest_enabled():
        return None
    ident = ev.rows(Q.DOCUMENT_IDENTITY, subject=DOCUMENT)
    if not ident or not _SS.in_scope(ident[-1].detail):
        return None
    gs = ev.rows(Q.GLYPH_STROKES)
    if not gs or not isinstance(gs[-1].value, (list, tuple)):
        detail["rest_ink_height"] = {"act": "abstain", "why": "no_stroke_map"}
        return None
    from ..record import STROKE_GLYPH_BASE
    cell = ev.subject.at(Kind.CELL)
    strokes: Dict[int, Dict[str, Any]] = {}
    srows = []
    for r in ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        g = getattr(r.subject, "glyph", None)
        if g is None or not (STROKE_GLYPH_BASE <= g < 400_000):
            continue
        strokes[g - STROKE_GLYPH_BASE] = {**(r.detail or {}), "kind": str(r.value)}
        srows.append(r)
    ink = _SS.rest_ink(strokes, [int(o) for o in gs[-1].value])
    said = _SS.rest_value_by_height(str(row.value), ink)
    detail["rest_ink_height"] = {k: v for k, v in said.items() if k != "ink"}
    if said["act"] != "revalue":
        return None
    kind = said["kind"]
    total = add = _SS.REST_KIND_BEATS[kind]
    for _ in range(n_dots):
        add /= 2.0
        total += add
    cls_kind = said["class_kind"]
    cls_total = cls_add = _SS.REST_KIND_BEATS.get(cls_kind, 0.0)
    for _ in range(n_dots):
        cls_add /= 2.0
        cls_total += cls_add
    members = set(ink.get("members") or ())
    ink_used = [gs[-1].id] + [r.id for r in srows if getattr(r.subject, "glyph", 0) - STROKE_GLYPH_BASE in members]
    detail["rest_ink_height"]["candidates"] = [
        {"value": {"beats": total, "written": total, "dots": n_dots, "beam_levels": 0, "is_rest": True}, "support": 1.0, "kind": kind},
        {"value": {"beats": cls_total, "written": cls_total, "dots": n_dots, "beam_levels": 0, "is_rest": True}, "support": 0.0,
         "kind": cls_kind}]
    return _margins.attach(
        Ruling(value={"beats": total, "written": total, "dots": n_dots, "beam_levels": 0, "is_rest": True},
               reason="rest_value_from_ink_height", used=tuple(used + ink_used), detail=detail),
        margin=said["margin_sp"], axis="ink_height_spaces", unit="staff spaces",
        band={"ink_height": said["band"]}, would_choose=(kind,))


def _scale(total: float, ratio, ev: Evidence) -> float:
    if ratio is not None and isinstance(ratio.value, dict):
        num, den = ratio.value.get("actual"), ratio.value.get("normal")
        if num and den and ev.subject.glyph in (ratio.value.get("members") or []):
            return total * den / num
    return total


def _tuplet_marker_refused(ev: Evidence, mark) -> bool:
    """Did a human strike out the glyph THIS `Q.TUPLET_MARKER` row IS?

    ROADMAP 3.4g-4. Unlike the key-signature marker, `Q.TUPLET_MARKER` is
    gathered on its own glyph subject, so the refusal is read there directly
    and no frame/class/point join is needed.
    """
    refusal = ev.verdict(Q.TUPLET_MARKER_IS_NOT_A_MARKER, subject=mark.subject)
    return (refusal is not None and refusal.outcome is Outcome.DECIDED
            and refusal.value is True)


@decision(
    quantity=Q.TUPLET_RATIO,
    checkable=Checkable.MIXED,
    checked_by=(
        '"bar sum: a wrong ratio breaks it"',
        '"the group must hold exactly as many notes as the digit claims"',
    ),
    implicates=(Q.TUPLET_RATIO, Q.DURATION, Q.METER),
    composed_from=(Q.TUPLET_MARKER, Q.BEAM_STROKE, Q.NOTEHEAD_CLASS,
                   Q.TUPLET_MARKER_IS_NOT_A_MARKER),
    scope=Kind.CELL,
    wants=(Q.TUPLET_MARKER, Q.BEAM_STROKE, Q.NOTEHEAD_CLASS,
           Q.TUPLET_MARKER_IS_NOT_A_MARKER),
    reasons=("digit", "bracket", "no_marker", "wrong_member_count",
             "ambiguous_bracket"),
    mode=Mode.ADDITIVE,
    subjects_from=Q.TUPLET_MARKER,
)
def adjudicate_tuplet(ev: Evidence) -> Ruling:
    """A triplet's noteheads are ORDINARY eighths; the marker says they take
    two's worth of time.

    ⚠️ TWO MARKERS, READ DIFFERENTLY, BECAUSE THEY SIT DIFFERENTLY. The DIGIT
    is printed over the MIDDLE of its group, so its centre must fall inside
    the group's span. The BRACKET ENCLOSES the group, so the group must fall
    inside the BRACKET's span -- detected brackets are far wider than the
    notes they cover (one measured at 1846px over a 478px group) and testing a
    bracket's CENTRE rejects every one of them.

    ⚠️ IT ABSTAINS RATHER THAN GUESSING, deliberately and in four ways:
    only `3:2` (5/6/7 each need their own normal-count convention and none
    occurs in anything measured); the group must have EXACTLY as many notes as
    the digit claims, so a triplet written quarter-plus-eighth is left alone;
    an unnumbered bracket is read only over a group of exactly three and only
    when it covers exactly one group in the cell; and rests are NOT scaled,
    because pairing a rest to a beam group needs a signal the beam box does
    not carry.
    """
    # ⚠️ SELF_AND_DESCENDANTS, not EXACT. A tuplet marker is detected as a
    # GLYPH and the ratio is a fact of the CELL, so a cell-scope decision
    # reading at EXACT scope finds nothing and reports `no_marker` -- which
    # reads exactly like a cell that prints no tuplet. Found by the test
    # asserting a REASON rather than just an outcome.
    #
    # ⚠️ ROADMAP 3.4g-4: A REFUSED MARKER READS EXACTLY LIKE NO MARKER AT ALL,
    # not like a cell whose digit disagrees with its bracket. `Q.TUPLET_
    # MARKER_IS_NOT_A_MARKER` is decided on the marker's own glyph subject
    # (`m.subject`) -- the same one `Q.TUPLET_MARKER` is gathered on -- so, as
    # with the flag, no cross-quantity join is needed.
    marks = [m for m in ev.rows(Q.TUPLET_MARKER, scope=Scope.SELF_AND_DESCENDANTS)
             if not _tuplet_marker_refused(ev, m)]
    if not marks:
        return Ruling.abstain("no_marker")

    heads = sorted(ev.rows(Q.NOTEHEAD_CLASS, scope=Scope.SELF_AND_DESCENDANTS),
                   key=lambda r: r.subject.glyph or 0)
    if len(heads) != 3:
        # ⚠️ Not a failure -- the honest answer where the group is not the
        # shape the marker claims. `3:2` over four notes is somebody else's
        # tuplet or a misread marker, and guessing would corrupt the bar.
        return Ruling.abstain("wrong_member_count", n_heads=len(heads))

    digits = [m for m in marks if not m.detail.get("is_bracket")]
    brackets = [m for m in marks if m.detail.get("is_bracket")]

    if digits:
        reason = "digit"
        marker = digits[0]
    elif len(brackets) == 1:
        reason = "bracket"
        marker = brackets[0]
    else:
        return Ruling.abstain("ambiguous_bracket", n_brackets=len(brackets))

    return Ruling(value={"actual": 3, "normal": 2,
                         "members": [h.subject.glyph for h in heads]},
                  reason=reason,
                  used=tuple([marker.id] + [h.id for h in heads]),
                  detail={"marker": str(marker.value)})


#: A chord's noteheads sit within this fraction of a NOTEHEAD WIDTH of each
#: other in x. (A-EVENT-1)
#:
#: ⚠️ NOT A NEW CONSTANT — it is `voicing.group_chords_in_measure`'s own
#: default, reproduced so the record's grouping and the exporter's are ONE
#: rule rather than two that can drift. Adaptive rather than a pixel count:
#: 0.6 of the MEAN notehead width in the bar, wide enough for the stem-shifted
#: seconds of a chord and narrow enough to keep a rapid passage's notes apart.
EVENT_X_TOLERANCE_WIDTHS = 0.6

#: Fallback when the bar holds no notehead to measure a width from — the same
#: number, and the same reason, as the legacy fallback.
EVENT_X_TOLERANCE_FALLBACK_PX = 30.0


def _box_of(rows):
    """`glyph_box` value is (class, x, y, w, h)."""
    out = {}
    for r in rows:
        val = r.value
        if not isinstance(val, (list, tuple)) or len(val) < 5:
            continue
        _name, x, _y, w, _h = val[0], val[1], val[2], val[3], val[4]
        sub = r.subject
        if sub.glyph is None:
            continue
        out[sub.glyph] = (float(x) + float(w) / 2.0, float(w))
    return out


def _second_evidence(ev: Evidence, head_ids) -> Dict[int, Any]:
    """ROADMAP 2.300. For each head of this bar: `(box x, y, w, h, decided stem id or None)` -- what `_second_group_of` reads."""
    out: Dict[int, Any] = {}
    full = {}
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS):
        val = r.value
        if isinstance(val, (list, tuple)) and len(val) >= 5 and r.subject.glyph is not None:
            full[r.subject.glyph] = (float(val[1]), float(val[2]), float(val[3]), float(val[4]))
    for g in head_ids:
        if g not in full:
            continue
        sub = Subject(Kind.GLYPH, page=ev.subject.page, system=ev.subject.system,
                      staff=ev.subject.staff, cell=ev.subject.cell, glyph=g)
        hs = ev.verdict(Q.HEAD_STEM, subject=sub)
        sid = hs.value if (hs is not None and hs.outcome is Outcome.DECIDED) else None
        way = ev.verdict(Q.STEM_DIRECTION, subject=sub)
        if way is not None and way.outcome is Outcome.DECIDED:
            sid = _NST.stem_name_of(sid, way.reason, way.value)         # ROADMAP 2.687 r5: two stems in one line are two stems
        out[g] = full[g] + (sid,)
    return out


def _second_group_of(g, groups, second_ok):
    """The open group holding the other head of a second on ONE decided stem with `g`, or None (two fit: cannot tell)."""
    oc = _one_chord
    mine = second_ok.get(g)
    if mine is None or not mine[4]:
        return None
    found = None
    for grp in reversed(groups):
        if len(grp) != 1:
            continue        # a DYAD only (see `voicing._second_group`): two chords side by side are a beamed run, never joined
        for i in grp:
            theirs = second_ok.get(i)
            if (theirs is not None and theirs[4] == mine[4]
                    and oc.is_second(mine[:4], theirs[:4])):
                if found is not None and found is not grp:
                    return None
                found = grp
    return found


def _join_ink_seconds(ev: Evidence, groups: List[List[int]]) -> int:
    """ROADMAP 2.625 (`OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, LANDED ON 2026-12-23, default ON). THE RULE, Sean's: *"stem shares seconds which put note heads
    on both sides of the stem"* (2026-10-26); *"any 2 notes that are a step away will always be on opposite sides of the stem"*
    (2026-12-22). OURS, as a musician says it: two heads a line and the next space apart, found along ONE stem's ink on opposite sides of
    it (the higher on the right), sound together -- one event at that stem. Read from INK: `Q.HALF_NOTE_HEAD_PLACE` decided with
    `second_on_one_stem` (the unit GATHER's walk read, `second_on_one_stem.read_second`; also where only the pitch waits on an unbound
    accidental, `second_on_one_stem.unit_of`); every box of the unit -- a head boxed twice or cut
    in pieces is the same head by its ink -- joins the one event, whatever its box's centre. NEVER a box the walk did not decide; never
    where two of the groups also hold heads outside the unit (cannot tell which event the stem's is: left as it is). Joins in place;
    returns how many groups were folded in."""
    unit_of: Dict[int, str] = {}
    for grp in groups:
        for g in grp:
            sub = Subject(Kind.GLYPH, page=ev.subject.page, system=ev.subject.system, staff=ev.subject.staff, cell=ev.subject.cell, glyph=g)
            v = ev.verdict(Q.HALF_NOTE_HEAD_PLACE, subject=sub)
            u = _second_on_one_stem.unit_of(v.outcome, v.reason, v.detail) if v is not None else None
            if u is not None:
                unit_of[g] = u[0]
    joined = 0
    for uid in sorted(set(unit_of.values())):
        idx = [i for i, grp in enumerate(groups) if any(unit_of.get(g) == uid for g in grp)]
        if len(idx) < 2:
            continue
        mixed = [i for i in idx if any(unit_of.get(g) != uid for g in groups[i])]
        if len(mixed) > 1:
            continue
        keep = mixed[0] if mixed else idx[0]
        for i in idx:
            if i != keep:
                groups[keep].extend(groups[i])
                groups[i] = []
                joined += 1
        groups[:] = [grp for grp in groups if grp]
    return joined


@decision(
    quantity=Q.EVENT,
    checkable=Checkable.CHECKABLE,
    checked_by=(
        '"the bar sum: one event contributes ONE duration, so a bar of events must equal the meter"',
    ),
    # ⚠️ THE GROUPING IMPLICATES ITSELF. A bar that does not sum may hold a
    # wrong duration, a wrong meter -- or two notes I merged that are not
    # simultaneous, or one chord I split in two. A check that implicated only
    # the durations would have quietly decided the grouping was innocent.
    implicates=(Q.EVENT, Q.DURATION, Q.METER),
    composed_from=(Q.GLYPH_BOX,),
    scope=Kind.CELL,
    # ⚠️ `Q.STEM` AND `Q.STEM_DIRECTION` ARE BOTH DECLARED AND THEY ARE NOT
    # THE SAME INPUT. The first is read only to REPORT the guard's input state
    # (`stem_evidence`); the second is what the guard actually runs on. A bar
    # whose stems were read and whose directions all abstained is a real state
    # and the two fields are how it is told from a bar with no stems at all.
    wants=(Q.GLYPH_BOX, Q.NOTEHEAD_CLASS, Q.REST, Q.STEM, Q.STEM_DIRECTION, Q.UNISON_VOICES, Q.HEAD_STEM, Q.GLYPH_OWNER,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.HALF_NOTE_HEAD_PLACE),     # ROADMAP 2.625: a one-stem second read along its stem (switch on only)     # ROADMAP 2.603 r5: a refused FOUND head takes no part (only with the switch on)
    reasons=("x_clustered", "nothing_to_group"),
    mode=Mode.ADDITIVE,
    subjects_from=(Q.NOTEHEAD_CLASS, Q.REST),
)
def adjudicate_event(ev: Evidence) -> Ruling:
    """Which glyphs of this bar sound TOGETHER.

    ⚠️ THIS EXISTED ONLY AT SERIALISATION TIME UNTIL 2026-09-09.
    `group_chords_in_measure` was called from exactly one place —
    `export._events` — so every stage before EXPORT counted each chord member
    as a separate time-advancing event. That includes
    `consequences.reconcile_duration`, the pipeline's own bar-sum check, which
    therefore could not match the meter on any bar holding a chord: 38.2% of
    the bars on one measured page, where the double-count destroyed 5 of the
    18 bars that landed exactly on the printed meter.

    ⚠️ THE POSITION IS A MEASUREMENT; THE GROUPING IS NOT. `Q.GLYPH_BOX`
    already carries every glyph's x — the ingredient was on the record all
    along and nothing read it — but *"these are simultaneous"* is an
    interpretation of those positions under a tolerance, so it is a decision.

    ⚠️ A REST IS ITS OWN EVENT. It occupies time alone; nothing sounds with
    silence.

    ⚠️⚠️ THE DIVISI GUARD IS UNAVAILABLE HERE, AND IT IS RECORDED RATHER THAN
    OMITTED. The legacy rule additionally refuses to merge two noteheads at
    the same x whose STEMS POINT OPPOSITE WAYS — two divisi voices, not one
    chord — an audit follow-up from 2026-07. `Q.STEM` is a declared stub on
    this path, so that tier cannot run, and `_directions_conflict` is
    consequently already inert in `export._events` too (it never sets
    `stem_direction`). So this reproduces what the exporter does TODAY,
    exactly; it does not reproduce what the legacy rule can do with stems.
    The state of `Q.STEM` is read and reported per cell so the missing tier is
    on the record and not in a comment.
    """
    heads = ev.rows(Q.NOTEHEAD_CLASS, scope=Scope.SELF_AND_DESCENDANTS)
    rests = ev.rows(Q.REST, scope=Scope.SELF_AND_DESCENDANTS)
    box_rows = ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS)
    boxes = _box_of(box_rows)
    # ROADMAP 2.603 r5 (Brahms p19 Bassoon bar 123: a candidate found at a quarter rest's tail, refused `claimed_by:rest`, still stood here as a
    # head of this staff, so `Q.VOICES` kept a second voice holding only the shared rests and the read F was written in voice 2, blue, the bar
    # red). THE RULE: a head the page's own picture found and ADJUDICATE refused is another mark's ink -- it never sounds, so it takes no part
    # in which marks sound together; the bar's events are the ones it has with the switch off. NEVER a refused head the detector boxed (its
    # refusal leaves it in as before), never a found head that is written. Only with `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` on: OFF finds none.
    refused_found = set()
    for r in box_rows:
        if (r.detail or {}).get("source") == _PAGE_OWN_HOLLOW_SOURCE and r.subject.glyph is not None:
            nv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
            if nv is not None and nv.outcome == "decided" and nv.value is True:
                refused_found.add(r.subject.glyph)
    heads = [r for r in heads if r.subject.glyph not in refused_found]

    head_ids = sorted({r.subject.glyph for r in heads
                       if r.subject.glyph is not None and r.subject.glyph in boxes})
    rest_ids = sorted({r.subject.glyph for r in rests
                       if r.subject.glyph is not None and r.subject.glyph in boxes})
    if not head_ids and not rest_ids:
        return Ruling.abstain("nothing_to_group")

    # The tolerance is measured off THIS bar's own noteheads.
    if head_ids:
        widths = [boxes[g][1] for g in head_ids]
        tol = (sum(widths) / len(widths)) * EVENT_X_TOLERANCE_WIDTHS
    else:
        tol = EVENT_X_TOLERANCE_FALLBACK_PX

    # ⚠️⚠️ THE DIVISI GUARD IS LIVE, AND IT WAS `not_implemented` UNTIL ITS
    # INPUT EXISTED. A real chord's noteheads share ONE physical stem, so two
    # heads at nearly the same x whose stems point OPPOSITE ways are two
    # simultaneous voices and not one chord -- x-only grouping merged them and
    # then mode-voted one duration over the pair, corrupting both. That is the
    # legacy rule (`voicing._directions_conflict`, an audit follow-up from
    # 2026-07) and it is reproduced here rather than imported, because the
    # legacy function reads a detection dict and this reads the record.
    #
    # ⚠️ AN UNKNOWN DIRECTION NEVER BLOCKS A MERGE, exactly as it does not
    # there. A head whose stem the CV rung missed must behave as it did before
    # this quantity existed; only an explicit CONFLICT separates.
    directions = {}
    owned_elsewhere = []
    for g in head_ids:
        sub = Subject(Kind.GLYPH, page=ev.subject.page,
                      system=ev.subject.system, staff=ev.subject.staff,
                      cell=ev.subject.cell, glyph=g)
        if owned_by_another_staff(ev, sub):
            owned_elsewhere.append(g)        # ROADMAP 2.306 r3: another staff's head takes no part in this staff's split
            continue
        d = ev.verdict(Q.STEM_DIRECTION, subject=sub)
        if d is not None and d.outcome == "decided":
            directions[g] = d.value

    def _conflicts(g, grp) -> bool:
        mine = directions.get(g)
        if not mine:
            return False
        theirs = {directions[i] for i in grp if directions.get(i)}
        return bool(theirs) and mine not in theirs

    # ROADMAP 2.300 (flag `OMR_ONE_CHORD_ONE_EVENT`, default ON): the two heads of a SECOND on one decided stem are one
    # event though their x lies outside the tolerance (`one_chord` owns the geometry; EXPORT's `voicing` grouping reads the same).
    second_ok = _second_evidence(ev, head_ids) if _one_chord.enabled() else None

    groups = []
    separated = 0
    for g in sorted(head_ids, key=lambda i: boxes[i][0]):
        x = boxes[g][0]
        target = None
        blocked = False
        # Backward scan: groups are created in non-decreasing x, so once one
        # is further than the tolerance every earlier one is too.
        for grp in reversed(groups):
            gx = sum(boxes[i][0] for i in grp) / len(grp)
            if abs(x - gx) > tol:
                break
            if _conflicts(g, grp):
                # ⚠️ `continue`, NOT `break` -- a divisi split creates two
                # groups at nearly the same x, back to back, so the group this
                # head belongs to may be the one BEHIND the conflicting one.
                # The legacy scan spells it the same way and the two must
                # agree.
                blocked = True
                continue
            target = grp
            break
        if target is None and second_ok is not None:
            target = _second_group_of(g, groups, second_ok)
        if target is None:
            groups.append([g])
            if blocked:
                separated += 1
        else:
            target.append(g)
    ink_seconds_joined = _join_ink_seconds(ev, groups) if _second_on_one_stem.enabled() else 0

    events = [{"glyphs": sorted(grp),
               "x": round(sum(boxes[i][0] for i in grp) / len(grp), 2),
               "kind": "chord"} for grp in groups]
    # ⚠️ ROADMAP 2.175 (flag `OMR_UNISON_TWO_NOTES`, ON): ONE HEAD, A STEM EACH WAY, IS TWO NOTES -- and ONE EVENT HERE.
    # Every single-stream consumer of `Q.EVENT` (bar_length, the meter witnesses, reconcile, INFER) sums a bar's events as
    # one line, so a second event for the same head would be summed as a second note IN THE SAME LINE and refuse a bar
    # that adds up per voice. The event stays one; it carries each voice's own value (`unison`, from `Q.UNISON_VOICES`),
    # and `adjudicate_voices` is the consumer that stands it in two streams. Only a head that stands ALONE in its
    # cluster: a head sharing an onset column with another head is a chord the stems cannot tell apart (counted).
    from . import unison_two as _unison_two
    unison_split = unison_kept_whole = 0
    if _unison_two.enabled():
        for e in events:
            if e["kind"] != "chord":
                continue
            sub = Subject(Kind.GLYPH, page=ev.subject.page, system=ev.subject.system, staff=ev.subject.staff,
                          cell=ev.subject.cell, glyph=e["glyphs"][0])
            uv = ev.verdict(Q.UNISON_VOICES, subject=sub)
            if uv is None or uv.outcome != "decided" or not isinstance(uv.value, dict):
                continue
            if len(e["glyphs"]) != 1:
                unison_kept_whole += 1
                continue
            unison_split += 1
            e["unison"] = {v: _unison_two.voice_event_beats(uv.value, v) for v in ("up", "down")}
    events += [{"glyphs": [g], "x": round(boxes[g][0], 2), "kind": "rest"}
               for g in rest_ids]
    events.sort(key=lambda e: (e["x"], e["glyphs"][0]))

    stem_state = ev.state(Q.STEM, scope=Scope.SELF_AND_DESCENDANTS)
    chorded = sum(1 for e in events if len(e["glyphs"]) > 1)
    return Ruling(
        value={"events": events},
        reason="x_clustered",
        used=tuple(r.id for r in heads) + tuple(r.id for r in rests),
        detail={"n_events": len(events),
                "n_glyphs": len(head_ids) + len(rest_ids),
                "n_chords": chorded,
                "tolerance_px": round(tol, 2),
                **({"owned_by_another_staff": sorted(owned_elsewhere)} if owned_elsewhere else {}),
                # ⚠️ IT SAID `not_implemented` UNTIL `Q.STEM_DIRECTION`
                # EXISTED, and the field was written that way on purpose: an
                # earlier draft wrote `divisi_guard: "ran"` wherever stem rows
                # merely EXISTED, which claims a check that never happened.
                # Now it reports what the guard actually DID -- and it still
                # reports the state of its input beside it, because a guard
                # that ran over a bar whose stems were never read has
                # separated nothing and must not read as a clean bill.
                "divisi_guard": ("ran" if directions else
                                 "no_direction_decided"),
                "divisi_separated": separated,
                "directions_decided": len(directions),
                **({"unison_split": unison_split, "unison_kept_whole": unison_kept_whole}
                   if (unison_split or unison_kept_whole) else {}),
                **({"ink_seconds_joined": ink_seconds_joined} if ink_seconds_joined else {}),
                "stem_evidence": stem_state.value},
    )


#: A meter must be agreed by this share of the staves that SPOKE. (A-METER-1)
#: ⚠️ Not tuned here, but not arbitrary either: over an 11-source corpus every
#: one of the 12 correct readings was agreed by 0.909 of its system or more,
#: and the single WRONG reading by exactly 0.500.
METER_AGREEMENT_FLOOR = 0.70

#: ...and the share of the SYSTEM'S OWN STAVES that must have read it at all.
#: (A-METER-2)
#:
#: ⚠️⚠️ THE OTHER HALF OF THE LEGACY RULE, AND DROPPING IT SHIPPED A WRONG
#: METER AT FULL AGREEMENT. `METER_AGREEMENT_FLOOR` divides by the staves that
#: SPOKE, so three spurious readings that happen to agree score 3/3 = 1.0 --
#: `rhythm._dominant_detected_meter` says exactly this in its own docstring:
#: *"two spurious readings that happen to agree are unanimous among
#: themselves"*, and requires `_PROPAGATE_MIN_STAFF_FRACTION = 0.5` of the
#: page's staves as well.
#:
#: Measured on Beethoven 5 / Litolff p.2, whose reference is 2/4 on all 18
#: parts and which PRINTS NO TIME SIGNATURE AT ALL (it opens at bar 17):
#:
#:   * system 1 -- **3 staves of 11** matched a common-time `C`, agreed 1.0,
#:     and the system shipped **4/4**;
#:   * page 1 of the same run -- **12 staves of 12** read the true `2/4`.
#:
#: 3/11 = 0.27 against 12/12 = 1.0, so the floor separates them with room to
#: spare. A meter is printed on EVERY staff of a system; a reading on a
#: handful of them is a misread however much those few agree.
METER_COVERAGE_FLOOR = 0.5


# Carry a DECIDED meter forward onto systems that read none. (`_carry_meter`.)
#
# ⚠️ PROMOTED 2026-10-07 (roadmap 0.2c): this was the flag `OMR_METER_CARRY`,
# default ON since 2026-09-15 (Sean's call); the flag, its predicate and the
# OFF path are REMOVED and the carry always runs. What follows is the record
# of why the carry needs the bars to weigh it, and it is kept because
# `_carry_meter`, `_nearest_read_system` and `A-METER-6` point at it.
#
# ⚠️⚠️ THE CARRY NEEDS THE WEIGHING BECAUSE THE HAZARD IS MEASURED, NOT
# BECAUSE IT IS FEARED.
# A meter is a fact of the MOVEMENT, so a carry is right until a movement
# starts and catastrophic afterwards -- and on the very document the benefit
# was measured on, THE MOVEMENT START READS NOTHING.
#
# Beethoven 5 / Litolff `984073`, one call each:
#
#   * BENEFIT -- p1/s0 decides `2/4` from **12 of 12** staves; p2/s0 reads
#     nothing and p2/s1 reads 3 spurious `C`. Both want p1's answer.
#   * HAZARD -- p17 is the *Andante con moto*, a NEW MOVEMENT printing `3/8`
#     on every staff. All three of its systems abstain `no_evidence`: the
#     template reader RAN on all 20 staves and declined `below_threshold`,
#     because Litolff sets `3` over `8` as heavy nearly-touching digits that
#     do not correlate with the Bravura templates. So an unconditional carry
#     stamps movement 1's `2/4` onto the whole Andante.
#
# Four guards were looked for and each is REFUTED by measurement, not by
# argument:
#
#   1. *"a movement start reads SOME meter, a continuation reads none"* --
#      inverted. The continuations p14-p16 read 1-4 spurious `C`/`4/4`; the
#      movement start reads 0.
#   2. *the KEY SIGNATURE changes at a movement boundary* -- unusable on a
#      scan. Only a handful of staves per system decide a key and they
#      disagree with each other (p14/s1 reads {-5, -3, -1, 2}); the true -4
#      of the Andante is never among them.
#   3. *the printed TEMPO HEADING* -- p17 prints "Andante con moto." three
#      times, and it is the right signal in principle. `direction` yields
#      **0 decided verdicts** in the staged record today, so it cannot be
#      asked.
#   4. *a distance bound* -- DECISIVE. Movement 1 occupies pages 1-16, so a
#      meter read on p1 legitimately governs 16 pages. Any bound under 16
#      truncates a legitimate carry in this document and any bound of 16 or
#      more reaches the Andante. No reach constant separates them.
#
# So the blocking input is named and it is a MOVEMENT-START signal, not a
# tuning constant. (Sean flipped the carry ON anyway on 2026-09-15 and the
# bars weigh it; the movement-start signal itself is still missing.)


# ─────────────────────────────────────────────────────────────────────────────
# A carried meter is WEIGHED, not gated. (A-METER-3)
#
# Sean, 2026-09-09: *"We need probability based decisions with layers of
# information ... this is where the math that can be determined by its own
# equation could be weighed more heavily than information that can only be
# derived. If the measure is what we think it is - does the math of the notes
# make sense. If not then the meter should decrease in probability."*
#
# So the bars do not VETO the carry, they move its standing. A carried meter
# starts with the support of the reading it came from, and every bar it claims
# to govern adds to or subtracts from that, in this module's one sanctioned
# form: signed terms summed against a threshold (`adjudicate.Term`/`tally`).
#
# ⚠️ NOT A PROBABILITY, and the distinction is measured rather than stylistic.
# `adjudicate`'s docstring bans them because the one attempt at calibrated
# identity probabilities reached ECE 0.1277 and failed WORST at the top of the
# range -- a bin promising 0.989 and delivering 0.692. Summed signed terms are
# the same shape without the claim: they order and they threshold, they do not
# assert that a number is a frequency.
#
# ⚠️ WHAT IS CALIBRATABLE HERE, AND IT IS THE INTERESTING PART. That failure
# was diagnosed as the CORPUS, not the estimator -- the tier that would supply
# labels was empty. A bar sum needs no such corpus: it is
# `Checkable.CHECKABLE`, provable against itself on any document with no truth
# file and no human, so this family COULD be genuinely calibrated later from
# the score library alone. Nothing here does that yet.
# ─────────────────────────────────────────────────────────────────────────────

#: What the carry is worth alone: a real reading, voted by every staff of its
#: system -- but on another system, and possibly in another movement.
W_METER_CARRIED = 1.0

#: What one bar that FITS the carried meter is worth, and one that does not.
#:
#: ⚠️ SYMMETRIC, AND DECLARED UNMEASURED. There is a real argument for
#: asymmetry in EACH direction: an agreeing bar is unlikely by chance, while a
#: disagreeing bar is routine because our durations are unreliable -- even on
#: a page whose meter is READ, only half the bars land exactly. The two pages
#: available separate under every ratio tried, so the corpus cannot choose,
#: and a constant a measurement cannot settle is left neutral rather than
#: tuned to n=2.
W_METER_BAR_FITS = 1.0
W_METER_BAR_CONTRADICTS = -1.0

#: The support a carried meter needs before it stands.
#:
#: ⚠️ THE STRUCTURE IS THE CLAIM, NOT THE NUMBER: at these weights TWO net
#: contradicting bars outweigh ANY carry, and no amount of carrying outweighs
#: the bars. That is Sean's ordering made structural -- information checkable
#: by its own arithmetic cannot be outvoted by information merely inherited.
#:
#: At 2.0 a carry also needs at least one net agreeing bar to stand at all, so
#: a page with nothing to check against does not carry (`W_METER_CARRIED`
#: alone is 1.0 and falls short). Measured on Beethoven 5 / Litolff `984073`
#: carrying `2/4`: page 2 (a CONTINUATION, truth 2/4) scores 1 + 8 - 2 = +7;
#: page 17 (the *Andante*, truth 3/8) scores 1 + 1 - 7 = -5.
METER_CARRY_FLOOR = 2.0

#: How many bars must be assessable before the bars may settle anything.
#:
#: ⚠️ A SEPARATE CONSTANT FROM THE FLOOR, DELIBERATELY, and `A-CLEF-6` is why:
#: `MARGIN_FLOOR` there carries two jobs and the file records that a sweep of
#: it moves both behaviours at once. "Is there enough evidence to judge?" and
#: "does the evidence support it?" are two questions, and folding the first
#: into the threshold would hide it.
#:
#: ⚠️ MEASURED, AND IT CLOSES A REAL LEAK. On the *Andante* two of its three
#: systems refuse the carried `2/4` outright (support -3.0 and -1.0), and the
#: third CARRIED IT WRONGLY at support exactly +2.0: one bar that happened to
#: sum to 2.0, nothing contradicting it, landing precisely on the floor. One
#: bar is not a system's worth of evidence -- the same argument
#: `METER_COVERAGE_FLOOR` makes for readings ("two spurious readings that
#: happen to agree are unanimous among themselves"), applied to bars. Page 2's
#: systems have 10 and 9 assessable bars and are untouched.
METER_CARRY_MIN_BARS = 2

#: A bar needs this many staves reading it before it may vote on bar LENGTH.
#: ⚠️ Two staves that agree are not a system; the same "unanimous among
#: themselves" fault `METER_COVERAGE_FLOOR` exists for.
METER_CARRY_MIN_STAVES_PER_BAR = 3


# ─────────────────────────────────────────────────────────────────────────────
# THE BARS MAY NAME A LENGTH ON THEIR OWN. (A-DUR-7)
#
# Sean, 2026-09-09: *"If there is no meter glyph then we have to deal with bar
# sums... We have 12 systems and 10 of them say 4/4 for 6 measures."* And
# A-DUR-6's governing rule: *"If there is no established meter then it must
# derive the most likely meter based off of the order of determination
# above."*
#
# Until now the bars could only CORROBORATE a candidate someone else proposed
# -- a carried meter or a printed glyph. A system with neither had nothing,
# however clearly its own arithmetic spoke.
#
# ⚠️ WHAT THE BARS CAN AND CANNOT SAY, and the split is the whole design. A
# bar sum is a LENGTH in quarter-notes. It is not a meter: 2.0 is `2/4` and
# also `4/8`, and 4.0 is `4/4`, `2/2` and a common-time `C`. So the bars name
# the length and the ENGRAVING is borrowed from a system that actually read
# one -- and where no such system exists the decision says exactly that
# rather than picking a spelling. Naming a form we never saw would be the
# laundered guess this module's own docstring bans.
# ─────────────────────────────────────────────────────────────────────────────

# ⚠️ PROMOTED 2026-10-07 (roadmap 0.2c): `_meter_from_bars` was gated by the
# flag `OMR_METER_FROM_BARS`, default ON since 2026-09-15 (Sean's call, with
# the carry). The flag, its predicate and the OFF path are REMOVED. This rung
# is the one that cannot cross a movement boundary: every term comes from bars
# inside ONE system, so the *Andante* cannot be handed movement 1's `2/4` by
# this route however many pages of it precede. Only the SPELLING reaches back,
# and only where the length already matches.


#: ⚠️⚠️ THERE IS ONE CONSTANT HERE AND THERE WERE TWO. A separate
#: `METER_FROM_BARS_MIN_ASSESSABLE = 4` was written first, on
#: `METER_CARRY_MIN_BARS`'s reasoning that *"is there enough evidence to
#: judge?"* and *"does the evidence support it?"* are two questions and
#: folding the first into the threshold hides it. **On these weights it
#: cannot bind, and a mutation proved it**: a bar is worth 1.0, so support
#: can never reach a floor of 4.0 without four assessable bars, and deleting
#: the constant outright broke no test. It is gone rather than left as
#: decoration -- a gate that cannot fire reads to the next person as a
#: protection that is not there. The reasoning stands and would need weights
#: that separate the two, which n = 24 systems on one document cannot supply.

#: The support a bar-named length needs before it stands, in the same signed
#: currency the carry uses (`W_METER_BAR_FITS` / `W_METER_BAR_CONTRADICTS`,
#: reused rather than restated so the two mechanisms cannot drift apart about
#: what a bar is worth).
#:
#: ⚠️ "THE LONGER THE MORE LIKELY" IS THE ACCUMULATION, NOT A RUN-LENGTH
#: CONSTANT. Each agreeing bar adds 1.0 and each disagreeing bar subtracts
#: 1.0, so a long coherent stretch clears any floor and a short one does not
#: -- which is Sean's ordering without a second threshold to tune.
#:
#: ⚠️ CONSECUTIVENESS IS DELIBERATELY NOT REQUIRED, and that is a measurement
#: rather than a simplification. The literal reading of "for 6 measures" is a
#: RUN of consecutive bars; over the same 24 systems the longest such run
#: is **5** on the one page whose meter is read, **3** on the two that want
#: one, and **1** on the two dense finale systems -- because an unassessable
#: bar (under three staves, or no cross-staff majority) breaks a run without
#: contradicting anything. Requiring consecutiveness would spend the evidence
#: on the page's legibility rather than on its meter.
#:
#: ⚠️ AT 4.0 THE FLOOR IS EXERCISED BY A REAL NEGATIVE. Reached systems score
#: +10 (p.1, meter read, control), +6 and +7 (p.2, truth 2/4, both correct)
#: and **-2** on the *Andante*'s first system, whose four assessable bars
#: read four different lengths. The n is 4 and it is not a sweep.
METER_FROM_BARS_FLOOR = 4.0



def _corroborate(ev: Evidence, candidate: dict) -> dict:
    """Do this system's own bars agree with `candidate`?

    ⚠️ THE BARS NEED ONLY REFUSE A WRONG METER, NOT NAME THE RIGHT ONE, and
    the difference is what makes this usable at all. On the *Andante* the bars
    name NOTHING -- with lone whole rests excluded only 8 of 29 bars reach a
    majority and the true 1.5 gets zero votes, because a movement's opening
    page has most instruments resting and the few that play are the dense ones
    we read worst. They are still perfectly able to say the bar is not 2.0.

    ⚠️⚠️ A LONE WHOLE REST IS NEVER READ HERE, AND "not read" IS STRONGER THAN
    "read then discarded". Two separate reasons:

    * THE CIRCULARITY. An engraver fills an otherwise silent bar with ONE
      centred whole rest whatever the meter, so the glyph stands for THE BAR
      and says nothing about its length -- and the 4.0 we give it is our own
      default *for want of a meter*. Counting it reads that default straight
      back as evidence, and a page of rests would confirm 4/4 for ever.
      Measured on p.17: left in, 13 of 17 agreeing bars vote 4.0.
    * THE PROVENANCE. `size_measure_rest` SUPERSEDES exactly these durations
      using the meter, so merely touching them puts them in the meter's basis
      and the record then reports a genuine fixpoint
      (`UphillConsequence`) -- correctly, because a basis is what a decision
      TOUCHED, not what it finally believed. So the lone rest is identified
      from the EVENT grouping plus the `Q.REST` measurement, and its duration
      verdict is never requested.
    """
    num, den = candidate.get("numerator"), candidate.get("denominator")
    if not num or not den:
        return {"state": "no_candidate"}
    expected = float(num) * 4.0 / float(den)
    return _score_bars(_bar_lengths_for(ev), expected, _total_staff_count(ev))


def _bar_lengths_for(ev: Evidence) -> dict:
    """{cell_index: [length per staff]} for every bar of this system that can
    speak about its own LENGTH. See `_corroborate` for why a whole rest is
    never read here."""
    rest_rows = ev.rows(Q.REST, scope=Scope.SELF_AND_DESCENDANTS)
    whole_rests = {r.subject for r in rest_rows if r.value == "restWhole"}
    rests = {r.subject for r in rest_rows}
    bars: dict = {}
    # ROADMAP 2.346: the refusals `_glyph_left_the_bar` reads, named here so the inventory's read check sees them from this witness.
    _refusals = (Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.REST_IS_NOT_A_REST, Q.NOTEHEAD_IS_AN_EIGHTH_REST)  # noqa: F841
    # ROADMAP 2.356: the contest rows `_rest_contested_between_staves` reads, named here for the same check.
    _contest = (Q.GLYPH_BAND_DISTANCE,)  # noqa: F841
    skip = bar_sum_skips_refused_enabled()
    for grouping in ev.verdicts(Q.EVENT, scope=Scope.SELF_AND_DESCENDANTS):
        if grouping.outcome is not Outcome.DECIDED:
            continue
        cell = grouping.subject
        events = (grouping.value or {}).get("events") or []

        def _sub(gi):
            return Subject(Kind.GLYPH, page=cell.page, system=cell.system,
                           staff=cell.staff, cell=cell.cell, glyph=gi)

        # ⚠️ ANY whole rest disqualifies the BAR, not just a lone one. The
        # narrower "only if it is the bar's single event" rule left a real
        # hole: the EVENT grouping and `size_measure_rest`'s own population
        # can disagree about whether a rest is alone (a glyph with no standing
        # duration verdict is an event here and invisible there), so a bar
        # this rule kept was still a bar whose rest the consequence later
        # superseded -- and the record reported the fixpoint. A bar holding a
        # whole rest cannot corroborate a meter that may rewrite it.
        if any(_sub(gi) in whole_rests
               for e in events for gi in (e.get("glyphs") or [])):
            continue
        # ⚠️⚠️ ROADMAP 2.356: THE SAME RULE FOR A REST CONTESTED BETWEEN TWO STAVES. Whether such a rest is in this bar is not
        # known until the meter is: `consequences.reinstate_rest_between_staves` (EVALUATE, cause the METER) may overturn its
        # `rest_outside_its_staff` refusal, using the meter's bar length. Reading that refusal here (2.346) put it in the
        # meter's basis, so the rule stood on its own conclusion (meter -> rest -> meter, `UphillConsequence`, Brahms
        # glyph/21/0/4/1/2). A bar holding a rest the meter may reinstate cannot corroborate that meter: it is left out
        # WHOLE, before any refusal or duration in it is asked, and it is found from GATHER rows only (`Q.REST` and
        # `Q.GLYPH_BAND_DISTANCE` naming another staff -- the rule's own contest test), never from the refusal itself.
        # Never: a rest with no rival staff, or a contested NOTEHEAD (no meter-caused rule rewrites its refusal), takes a
        # bar out. Flag off the bar is summed as before (the refusals are not read, so there is no loop to break).
        if skip and any(_rest_contested_between_staves(ev, _sub(gi), rests)
                        for e in events for gi in (e.get("glyphs") or [])):
            continue
        # ⚠️ ROADMAP 2.162 / 2.165: THE ONE BAR-LENGTH HELPER (`staged.bar_length`). Flag off it is the old sum (a narrowing
        # at its first candidate); under `OMR_NARROWED_BAR_LENGTH_UNKNOWN` a staff bar holding a NARROWED note is a RANGE,
        # recorded as a (lo, hi) tuple, which `_resolve_lengths` lets CONFIRM a meter inside it and never refute one.
        # ⚠️ ROADMAP 2.346 (flag `OMR_BAR_SUM_SKIPS_REFUSED`, default ON): a box already refused as NOT A NOTE takes no time in its bar.
        # `Q.EVENT` still groups such a box (it reads `Q.NOTEHEAD_CLASS`, never the refusals) and its stale duration stands on the record
        # (2.143 is parked OFF), so clef/key ink at a system start (`claimed_by:leading_column`) was summed here as a note: EVALUATE and
        # INFER already leave it out (`consequences._left_the_bar`), this witness did not. Only a DECIDED refusal removes a glyph; an
        # abstained or narrowed verdict leaves it in, so the bar stays a range / unknown exactly as before.
        got = _BL.length_of_events(
            ([ev.verdict(Q.DURATION, subject=_sub(gi)) for gi in (event.get("glyphs") or [])
              if not (skip and _glyph_left_the_bar(ev, cell, gi, reinstated_stays=True))] for event in events),
            missing="skip")
        if got.unknown or got.hi <= 0:
            continue
        lo_r, hi_r = round(got.lo, 4), round(got.hi, 4)
        bars.setdefault(cell.cell, []).append((lo_r, hi_r) if got.ranged and lo_r != hi_r else lo_r)
    return bars


def _resolve_lengths(lengths, expected: float) -> list:
    """ROADMAP 2.162: one bar's per-staff lengths, judged against ONE candidate length. An exact length stands as read; a
    RANGE (a staff bar holding a narrowed note) that contains `expected` CONFIRMS it (counts as `expected`); a range that
    does not is UNKNOWN and is dropped -- it may not vote against the meter (Sean 2026-10-17). Flag off: no range exists
    and this returns `lengths` unchanged."""
    out = []
    for x in lengths:
        if isinstance(x, tuple):
            if x[0] - 1e-6 <= expected <= x[1] + 1e-6:
                out.append(expected)
        else:
            out.append(x)
    return out


def _score_bars(bars: dict, expected: float, n_staves: Optional[int] = None) -> dict:
    """Signed terms for one candidate meter, over the bars that can speak.

    ROADMAP 2.348 (c), flag `OMR_BAR_AGAINST_NEEDS_MAJORITY` (default OFF): a bar speaks AGAINST the candidate only when the staves that
    read it are most of the system's staves (`n_staves`, `_total_staff_count`); a bar read by fewer is silent -- it is neither counted for
    nor against, and the `bars_minority` list names it. A bar that AGREES is unchanged (it is the carry's own witness). With `n_staves`
    unknown nothing is silenced (cannot tell is not "a minority")."""
    terms = []
    agree = disagree = 0
    observed = Counter()
    minority: list = []
    majority_rule = bar_against_needs_majority_enabled() and bool(n_staves)
    for cell_index, lengths in sorted(bars.items()):
        lengths = _resolve_lengths(lengths, expected)      # 2.162: a range confirms or is silent
        if len(lengths) < METER_CARRY_MIN_STAVES_PER_BAR:
            continue
        mode, n = Counter(lengths).most_common(1)[0]
        if n / len(lengths) < 0.5:
            continue                 # the staves do not agree with EACH OTHER
        if majority_rule and abs(mode - expected) >= 1e-6 and len(lengths) * 2 <= n_staves:
            minority.append({"cell": cell_index, "spoke": len(lengths), "of": n_staves, "length": round(mode, 4)})
            continue
        observed[mode] += 1
        if abs(mode - expected) < 1e-6:
            agree += 1
            terms.append(Term("bar_%d_fits" % cell_index, W_METER_BAR_FITS))
        else:
            disagree += 1
            terms.append(Term("bar_%d_is_%s" % (cell_index, mode),
                              W_METER_BAR_CONTRADICTS))
    if len(terms) < METER_CARRY_MIN_BARS:
        # ⚠️ NOT "carry anyway", and NOT the same row as a carry the bars
        # outweighed. A page with too little to check against is exactly the
        # page where a movement may have started unseen; abstaining is the
        # status quo, carrying unverified is the hazard.
        return {"state": "too_few_assessable_bars",
                "bars_assessable": len(terms),
                "bars_agree": agree, "bars_disagree": disagree,
                "bar_lengths_seen": dict(observed.most_common(6)),
                **({"bars_minority": minority} if minority else {})}
    return {"terms": terms, "bars_agree": agree, "bars_disagree": disagree,
            **({"bars_minority": minority} if minority else {}),
            # ⚠️ WHAT THE BARS THEMSELVES SAY, recorded even though nothing
            # consumes it. On the *Andante* it is the honest answer that they
            # name NOTHING -- 1.0, 3.0 and 5.0 with no mode -- which is a
            # different fact from "they disagree with the carry" and a reader
            # of the record should be able to tell them apart.
            "bar_lengths_seen": dict(observed.most_common(6))}


# ─────────────────────────────────────────────────────────────────────────────
# A METER CHANGE, in Sean's order: the GLYPH opens the question, the MATH
# settles it. (A-METER-4)
#
# Sean, 2026-09-09: *"any time signature glyph should be the heaviest weight
# ... Any glyph registers should be the biggest sign that all measures at that
# point should be viewed as likely a new time signature then does the math add
# up and for how long - the longer the more likely."*
#
# ⚠️ MEASURED, AND IT INVERTED THE RATIONALE I HAD. On Beethoven 5 / Litolff
# p.62 the print changes to 3/4 mid-system. The page prints bar 147, so the
# reference's change at bar 155 is CELL 8 -- and the detector's `timeSig3` +
# `timeSig4` land on cell 8 EXACTLY, while the bar-math anomaly sits at cell 6,
# two bars early and wrong. The glyph is the precise signal; the arithmetic is
# the noisy corroborator.
#
# ⚠️ SO A CHANGE IS NEVER PROPOSED FROM BAR MATH ALONE. A run of odd sums is
# what a badly-read page looks like -- the *Andante* refuses every meter
# including its own -- and proposing a change from it would manufacture meters
# out of noise. The glyph must open the question; the math may then confirm it,
# refuse it, or choose between two readings of it.
# ─────────────────────────────────────────────────────────────────────────────

#: One staff that reads a COMPLETE meter (a numerator over a denominator) at a
#: mid-staff bar. Alone it clears `METER_CHANGE_FLOOR` -- which is Sean's
#: ordering taken literally: a printed time signature IS the biggest sign.
W_CHANGE_GLYPH_PAIR = 3.0

#: A digit at that bar that does NOT pair into a meter. Weak, and deliberately
#: so: it says "something meter-shaped is printed here" without saying what.
W_CHANGE_GLYPH_LOOSE = 0.5

#: Each subsequent bar whose length matches the proposed new meter, and each
#: that does not. ⚠️ "for how long - the longer the more likely" is expressed
#: by these ACCUMULATING over the run rather than by any run-length constant.
W_CHANGE_BAR_FITS = 1.0
W_CHANGE_BAR_CONTRADICTS = -1.0

#: What a change needs before it is written into the meter's segments.
#: ⚠️ At 3.0 a single staff reading a complete meter clears it and two
#: contradicting bars sink it again -- the same structural ordering the carry
#: uses, with the glyph in the place the carry gives to a prior reading.
METER_CHANGE_FLOOR = 3.0


# ─────────────────────────────────────────────────────────────────────────────
# AN UNCORROBORATED CHANGE GOVERNS ITS OWN SYSTEM AND IS NOT CARRIED OFF IT.
# (A-METER-6)
#
# A meter change is printed at ONE bar of ONE system, ON EVERY STAFF of that
# system — the same convention `key_signature_corroboration` transplants for
# key signatures. So a change read on exactly one staff of a twelve-staff
# system is the weakest meter fact this pipeline can produce: at
# `W_CHANGE_GLYPH_PAIR = 3.0` it clears `METER_CHANGE_FLOOR` alone, by design
# (*"a printed time signature IS the biggest sign"*), and nothing else is
# asked of it.
#
# ⚠️⚠️ THE OBVIOUS RULE — REFUSE AN UNCORROBORATED CHANGE — WAS MEASURED AND IS
# REFUSED, BECAUSE IT DELETES THE ONE TRUE METER CHANGE THIS PROJECT HAS EVER
# FOUND ON A SCAN. Beethoven 5 / Litolff p.62 prints `3/4` at the bar the
# reference names; we read it on **ONE staff of seventeen**, at support 3.0
# with its bars silent (0 fit / 0 contradict). The three false changes on the
# same corpus read one staff too, at support 3.0, 4.0 and 4.5 — two of them
# HIGHER than the true one, and the only one whose bars say anything at all
# (p.61's `C`, 1 bar fitting) is FALSE. **Stave count, support and bar math all
# fail to separate the populations**, and CLAUDE.md already records the same
# fact from the other direction: *"the p.62 `3/4` this project celebrates is
# also one staff of seventeen"*.
#
# ⚠️ SO THE ACTION IS WEAKENED UNTIL IT IS ONE-SIDED. A change does TWO things,
# and only the second is where one staff's reading gets amplified:
#
#   1. it governs the bars of ITS OWN system, through `record.meter_at` —
#      local, visible in the file, and checkable against the print;
#   2. it becomes, through `_meter_in_force_at_end`, the meter CARRIED onto
#      every following system that abstains — a document-wide claim built out
#      of a single glyph on a single staff.
#
# This rule gates (2) and leaves (1) exactly as it was. The p.62 `3/4` still
# reaches the file on its own system, to the byte; what it may no longer do is
# decide page 63. That is the `METER_SOURCE_REASONS` discipline — *"neither is
# ink on the source's own page, so admitting either would make
# `pages_since_read` a lie about the distance back to ink"* — extended one
# step, from WHICH VERDICTS may be carried from to WHICH SEGMENTS of them.
#
# ⚠️ IT IS THE STRONGER WITNESS (other staves reading THE SAME meter) PAIRED
# WITH THE WEAKER ACTION, and that pairing is deliberate.
# `key_signature_corroboration` takes the opposite pair for a stated reason: it
# REVERTS, so it needs the weakest possible witness (another staff changes at
# the same BAR, whatever value it reads) or it would break transposing
# instruments, which genuinely carry different keys at one bar. A meter has no
# such exemption — its own docstring says so: *"A meter change is corroborated
# by other staves reading THE SAME METER, because a meter is one fact shared by
# the system"* — and confining costs at most a carry where reverting costs the
# music. `staves_reading_a_meter` is recorded beside it so the weaker witness
# can be priced later without a re-gather.
# ─────────────────────────────────────────────────────────────────────────────

#: How many staves of a system must read the SAME meter at one bar for that
#: change to be carried off the system — the staff itself plus one witness.
#:
#: ⚠️ NOT A TUNED CONSTANT, and on the four-page corpus that set it, it could
#: not be one: the TRUE and FALSE one-staff populations OVERLAP at exactly 1
#: (see A-METER-6), so no threshold separates them there and every value above
#: 1 confines the same four segments. 2 is the weakest bar that can confine
#: anything at all — `key_signature_corroboration.MIN_WITNESSES`' own
#: reasoning — and it remains the ABSOLUTE floor below which nothing is ever
#: corroborated, on a system of any size.
#:
#: ⚠️⚠️ ROADMAP 2.12j — "FOR THE SAME REASON IT IS NOT A FRACTION OF THE
#: SYSTEM" IS SUPERSEDED, NOT DELETED (a correction beside the measurement it
#: corrects is worth more than a gap). That reasoning guarded against a
#: HYPOTHETICAL 24-staff score; `_required_corroboration` below is a
#: MEASUREMENT on a real 12-14-staff whole movement (Brahms 1/i, Breitkopf):
#: eleven mid-system `change_only` segments, each corroborated at this
#: absolute floor alone (2-4 of 12-14 staves, 14.3%-28.6% coverage), each with
#: `bars_fit: 0` on every one of its own bars — a control that can never fail,
#: since `len(staves) >= 2` alone already clears `METER_CHANGE_FLOOR` before a
#: single bar term is added (`W_CHANGE_GLYPH_PAIR = 3.0` twice is 6.0). Two
#: staves independently misreading the SAME wrong meter is not evidence a
#: THIRTEEN-staff system printed anything — CLAUDE.md §10's "a key change is
#: printed at one bar on every staff of the system" is the convention this
#: file already assumes for meter (2.12d's own CONVENTION ASSUMED note). See
#: `_required_corroboration` for what changed and why it does not touch any
#: existing corroborated fixture (every one already reads at or near 100%).
METER_CHANGE_MIN_STAVES = 2

#: ROADMAP 2.12j. The prior art this raises the floor with: the LEGACY
#: pipeline's OWN sibling guard, `tools/omr/rhythm.py:631`
#: `drop_uncorroborated_meter_changes`, already uses
#: `max(2, round(0.5 * n_staves))` — cited, never imported (LEGACY is frozen
#: and may not be read from `tools/omr/staged/`, CLAUDE.md §3), so the number
#: is reused and the two modules stay independent.
METER_CHANGE_COVERAGE_FLOOR = 0.5


def _required_corroboration(total_staves: Optional[int]) -> int:
    """How many staves must agree before a mid-system meter fact (a CHANGE or
    a CAUTIONARY) is `corroborated` — `METER_CHANGE_MIN_STAVES`, raised on a
    system large enough that two staves are no longer a meaningful fraction
    of it.

    ⚠️ `total_staves` MAY BE `None` (`Q.SYSTEM_STAFF_COUNT` undecided) — the
    ABSENCE of a count is not evidence the system is large, so the ABSOLUTE
    floor alone applies, exactly as before this item. This is the same
    "missing is not zero" discipline `Outcome.ABSTAINED` uses everywhere else
    in this file.

    ⚠️ THIS RAISES THE FLOOR; IT NEVER LOWERS IT. `max` with
    `METER_CHANGE_MIN_STAVES` means a tiny system (say 2 staves) still needs
    both, not `round(0.5 * 2) == 1` — a fraction can only make agreement
    HARDER to reach, never easier than the two-witness floor A-METER-6 always
    required.
    """
    if not total_staves:
        return METER_CHANGE_MIN_STAVES
    return max(METER_CHANGE_MIN_STAVES,
               round(METER_CHANGE_COVERAGE_FLOOR * total_staves))


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.12d — THE SAME AGREEMENT ALSO GATES WHETHER A CHANGE GOVERNS ITS
# OWN SYSTEM, NOT ONLY WHETHER IT IS CARRIED OFF IT.
#
# A-METER-6 above deliberately left rule (1) — "it governs the bars of ITS
# OWN system" — ungated, measured on four pages of two scans where the TRUE
# and FALSE one-staff populations overlapped at support 3.0-4.5 and confining
# it would have deleted the one true meter change this project had then
# found (Litolff p.62, one staff of seventeen).
#
# ⚠️⚠️ RE-MEASURED 2026-09-28 ON A FRESH WHOLE-MOVEMENT BREITKOPF GATHER
# (`benchmarks/omr-bar-sum-holdout-2026-09/FINDINGS.md` §13, "the funnel") AND
# THE TRADE FLIPPED. `system/1/1` reads a lone-staff `4/4` at support 3.0 with
# `bars_contradict: 1` — the bars themselves disagreeing with the one staff
# that read it — and still governed the whole system under the old rule,
# because rule (1) asked nothing but `METER_CHANGE_FLOOR`. Whole-movement,
# 91.4% of every bar 2.8 holds out is judged against a `4.0` the plate does
# not print anywhere in this movement outside one 9/8 bar at measure 8, and
# 859 of those bars' OWN readings already sum to the TRUE meter — thrown away
# only because an uncorroborated glyph on one staff had already overwritten
# `in_force` for everything after it on that system.
#
# CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: CLAUDE.md §10's
# "a key change is printed at one bar on every staff of the system" is taken
# to hold for a METER change too — an engraver does not silently retime one
# part alone. It would be FALSIFIED by a genuine printed meter change this
# gate refuses because the system's OTHER staves were simply never detected
# at that bar (a coverage failure wearing a convention failure's clothes) —
# which is exactly the risk A-METER-6 priced against Litolff p.62 and the
# risk this reversal now accepts on the strength of the Brahms evidence
# above. NOT CONFIRMED WITH SEAN — crops are cut for his read under
# `benchmarks/omr-shape-role-2026-09/out/print/m212d-*`.
#
# The BAR side of A-METER-6 is unchanged and is not what this gate asks:
# `support` already folds `bars_fit`/`bars_contradict` into the floor a
# candidate must clear before it is a candidate at all (`METER_CHANGE_FLOOR`,
# above). This gate is orthogonal to that, and it is the SAME threshold
# `METER_CHANGE_MIN_STAVES` already computes into `corroborated` for rule
# (2) — reused, not retuned: tonight's evidence is about whether to also
# apply the existing number to rule (1), not about what the number should
# be. A stronger, fraction-of-the-system threshold is visible in the fresh
# record too (`system/2/0` corroborates at 2 of an orchestral system's staves
# and is still wrong) and is NOT this item's to fix — flagged, not chased.
#
# ⚠️⚠️ ROADMAP 2.12j — CHASED. The batch re-decision of the whole movement
# (this constant, `_required_corroboration`) found ELEVEN such segments, not
# one, together governing thousands of held-out bars through the carry — see
# `benchmarks/omr-shape-role-2026-09/FINDINGS.md` PART 8. `corroborated` now
# reads `_required_corroboration(total_staves)` instead of the bare absolute
# floor; this gate (`METER_CHANGE_GATES_OWN_SYSTEM`) is unchanged and still
# reads that SAME flag, so the fix lands entirely in what "corroborated"
# means, not in a second place that has to agree with this one.
# ─────────────────────────────────────────────────────────────────────────────

#: Not a flag (CLAUDE.md: no new flag, no new benchmark derived check or
#: handoff without a roadmap item, and this roadmap item is explicit that a
#: pricing arm's "base" is the SAME tree with this parameter set False, never
#: a new `OMR_*` env var). A plain module constant, the same shape
#: `METER_CHANGE_MIN_STAVES` already is and is already read directly by this
#: suite's own tests (`rhythm_mod.METER_CHANGE_MIN_STAVES`).
METER_CHANGE_GATES_OWN_SYSTEM = True


#: The reason word a DECLINED mid-system change is filed under — never a
#: verdict `reason` (the system's own outcome keeps "voted" / "change_only" /
#: etc, unaffected by how many of its candidate changes were declined), only
#: a per-candidate tag inside `declined_changes` so a reader can tell "this
#: system's own change never existed" apart from "this system printed a
#: change we chose not to act on."
METER_CHANGE_NOT_SYSTEM_WIDE = "meter_change_not_system_wide"


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.12l — A PRINTED CHANGE WHOSE DIGITS WERE BOXED AS NOTEHEADS.
#
# `benchmarks/omr-bar-sum-holdout-2026-09/FINDINGS.md` §15b: on Breitkopf
# 317803 pdf p1, system/1/0 cell 1 prints a 6/8 change on every staff, and
# the detector boxes both digits as `noteheadWhole*`/`noteheadBlack*` --
# `Q.METER_GLYPH` (`timeSig*` classes only) never fires there, so this
# system's own `_meter_changes` loop above never even VISITS that cell (it
# only walks `by_cell`, built from `Q.METER_GLYPH`). Nothing reads the
# change; `system/1/0` stays 9/4 to its own end and hands that wrong value
# on into `system/1/1`, whose own bars then refuse the carry outright.
#
# `notehead_precision.adjudicate_notehead_is_not_a_notehead` (ROADMAP 2.12l,
# same item) now REFUSES those two boxes, reason `is_a_meter_digit` --
# backed by a cross-staff quorum, so it fires only where the SAME pattern
# repeats on most of the system's staves, never on one staff's own chord.
# This file reads that refusal back as a WITNESS: a change IS printed at
# that cell, its VALUE unread. CLAUDE.md rule 6 ("connect, never guess") and
# rule 8 (a fallback never turns "cannot tell" into an answer) both apply --
# so this never sets a numerator/denominator from the witness alone. Two
# uses, both value-free:
#
#   1. `_meter_changes` files the cell into `declined_changes` (this
#      system's OWN record of what it saw and refused, next to the
#      corroboration failures ROADMAP 2.12d already keeps there) with NO
#      numerator/denominator -- a witness, not a candidate.
#   2. `_carry_meter` reads that same fact back off `src`'s own recorded
#      value (`found.value["declined_changes"]`, already on the record from
#      (1) -- no second query) and, where the carry is refused by `src`'s
#      OWN later bars, relabels the generic `carry_outweighed_by_the_bars`/
#      `carry_not_corroborated` to `meter_change_digits_misread` -- the SAME
#      shape ROADMAP 2.12k already uses to LABEL a return the bars proved
#      but the reader missed, applied to a different, specifically-known
#      cause. It is still an ABSTENTION either way; only the word changes.
# ─────────────────────────────────────────────────────────────────────────────

#: `notehead_precision.METER_DIGIT_REASON`'s own spelling, cited rather than
#: imported: that module already keeps its thresholds self-contained (see
#: its own file docstring) and this file is the meter chain's home, not a
#: dependency of the notehead decision. The two are the SAME LITERAL and a
#: test asserts it (`test_staged_meter_digit_witness.py`), so a rename of
#: one without the other fails loudly rather than reading as "nothing found".
METER_DIGIT_REASON = "is_a_meter_digit"

#: Filed on a `declined_changes` entry (this system's own, or read back off
#: a carry source's) with NO numerator/denominator: a change is printed
#: here, unread -- never a value, only a place. Also the abstain reason
#: `_carry_meter` returns when a carry it would otherwise refuse generically
#: is refused for exactly this known cause.
METER_CHANGE_DIGITS_MISREAD = "meter_change_digits_misread"


def _meter_digit_witness_cells(ev: Evidence,
                               total_staves: Optional[int]) -> Dict[int, tuple]:
    """ROADMAP 2.12l. `{cell_index: (staff, ...)}` for every cell of THIS
    system where a QUORUM of staves carry a `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD`
    verdict reasoned `is_a_meter_digit` -- read back as a fact, never
    re-derived (the notehead decision already did the cross-staff geometry;
    this only counts how many staves it fired on).

    ⚠️ THE SAME FLOOR A MID-SYSTEM METER FACT ALREADY NEEDS
    (`_required_corroboration`, ROADMAP 2.12j), reused rather than a second
    number that could drift from it -- "printed on the system" means the
    same thing whether the witness is a read digit or a misread one.

    ⚠️ ONE QUERY, `Scope.SELF_AND_DESCENDANTS` OFF `ev.subject` (the
    SYSTEM this decision already scopes to) -- the SAME shape
    `_last_cell_per_staff` already uses for `Q.MEASURE_PARTITION`, called
    once per system, never per glyph.
    """
    # ⚠️⚠️ TWO PASSES, AND THE ORDER IS WHAT KEEPS THIS DECISION'S OWN
    # FOOTPRINT HONEST. A first cut read `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD`
    # VERDICTS broadly (`ev.verdicts(..., scope=SELF_AND_DESCENDANTS)`) and
    # was measured to break `test_stage_review_evidence.py` TWICE: every
    # notehead verdict returned by that call is marked `considered` by THIS
    # decision (`Evidence._seen`), so `adjudicate_meter` ended up
    # transitively citing a human's confirm/refuse row on a glyph six staff
    # spaces from any barline, in a system that prints no meter change at
    # all -- `verdicts_that_named_it`/`basis_names_human` (review tooling
    # that answers "which decisions would a human's correction touch")
    # reported `adjudicate_meter` for EVERY notehead in the document, not
    # the handful near a bar's own head.
    #
    # The fix is not a narrower SCOPE (any `SELF_AND_DESCENDANTS` sweep of a
    # VERDICT marks everything it returns, however small the result) but a
    # narrower QUERY: find candidates from OBSERVATIONS first (`Q.GLYPH_BOX`,
    # `Q.CELL_STAFF_SPACE` -- plain detector/geometry rows, never a human's,
    # so being marked `considered` here is inert for that tracking) filtered
    # to the SAME near-barline x-window `notehead_precision` itself gates
    # on, and only THEN ask each SURVIVING candidate's own verdict by EXACT
    # subject (`ev.verdict`, not `ev.verdicts`) -- a handful of glyphs per
    # system, never the population. `wants` still declares
    # `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` (this file's own docstring said so
    # first); it is read narrowly now, not left unread.
    by_cell: Dict[int, set] = {}
    spacing_by_cell: Dict[Tuple[int, int], float] = {}
    for r in ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_DESCENDANTS):
        st, ce = getattr(r.subject, "staff", None), getattr(r.subject, "cell", None)
        if st is None or ce is None:
            continue
        try:
            sp = float(r.value)
        except (TypeError, ValueError):
            continue
        if sp > 0:
            spacing_by_cell[(int(st), int(ce))] = sp
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS):
        sub = r.subject
        st, ce, gl = (getattr(sub, "staff", None), getattr(sub, "cell", None),
                     getattr(sub, "glyph", None))
        if st is None or ce is None or gl is None or int(ce) == 0:
            continue                  # cell 0 is the OPENING, not a change
        v = r.value
        if not isinstance(v, (list, tuple)) or len(v) != 5:
            continue
        if not str(v[0]).lower().startswith("notehead"):
            continue
        sp = spacing_by_cell.get((int(st), int(ce)))
        if sp is None:
            continue
        if not (0.0 <= float(v[1]) / sp <= _NP.METER_DIGIT_X_MAX_SPACES):
            continue                  # not near a barline -- not a candidate
        found = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
        if (found is not None and found.outcome is Outcome.DECIDED
                and found.reason == METER_DIGIT_REASON):
            by_cell.setdefault(int(ce), set()).add(int(st))
    floor = _required_corroboration(total_staves)
    return {c: tuple(sorted(sts)) for c, sts in by_cell.items()
            if len(sts) >= floor}


def _ocr_at_bar_candidates(ev: Evidence) -> Dict[int, dict]:
    """ROADMAP 2.29. `{cell_index: majority reading}` for every cell of this
    system `Q.METER_OCR_AT_BAR` read anything plausible at -- most systems
    empty, and every system empty while `OMR_METER_OCR_AT_BAR` is off
    (CLAUDE.md, "off writes nothing at all").

    ⚠️ FETCHED HERE, ONCE, AND PASSED DOWN -- the same shape `_carry_meter`
    already uses for `n_cells` (see that function's own comment): a `Q.`
    read a further call inside `_meter_changes` would be invisible to
    `inventory._never_read`'s depth-3 walk from `adjudicate_meter` and read
    as an INERT declaration despite being genuinely consumed.

    ⚠️ READ BACK, NEVER RE-DERIVED -- the same "connect, never guess" shape
    `_carry_source_digit_misread` already uses for the digit witness itself.
    NEVER TREATED AS A DECISION: `_meter_changes` files this on a
    `declined_changes` entry as `ocr_candidate`, a value for the carry
    ladder (or a human) to weigh -- see the ROADMAP 2.12l block comment
    above `_meter_digit_witness_cells`. This function itself decides
    nothing about the SYSTEM's meter.
    """
    by_cell: Dict[int, dict] = {}
    for r in ev.rows(Q.METER_OCR_AT_BAR, scope=Scope.SELF_AND_DESCENDANTS):
        cell_index = getattr(r.subject, "cell", None)
        if cell_index is None:
            continue
        v = r.value
        if not isinstance(v, (list, tuple)) or len(v) != 2:
            continue
        by_cell.setdefault(int(cell_index), {}).setdefault(
            (int(v[0]), int(v[1])), []).append(r)
    out: Dict[int, dict] = {}
    for cell_index, by_value in by_cell.items():
        (num, den), witnesses = max(by_value.items(), key=lambda kv: len(kv[1]))
        out[cell_index] = {"numerator": num, "denominator": den,
                           "raw": "%d/%d" % (num, den),
                           "staves_reading_it": len(witnesses)}
    return out


def _carry_source_digit_misread(value: Optional[dict]) -> Optional[dict]:
    """The first `declined_changes` entry on a `Q.METER` VALUE (this
    system's own, or a carry source's) filed `meter_change_digits_misread`,
    or None. Reads a fact already on the record (filed by
    `_meter_changes`/`_with_segments` below) -- no second query, no new
    evidence."""
    for c in (value or {}).get("declined_changes") or ():
        if c.get("declined_reason") == METER_CHANGE_DIGITS_MISREAD:
            return c
    return None
# ─────────────────────────────────────────────────────────────────────────────


#: The meters the repertoire actually prints, from the template reader's own
#: `DEFAULT_METERS` -- imported rather than restated so the two readers cannot
#: drift apart about what a meter IS.
#:
#: ⚠️ IMPORTED AT MODULE LOAD AND NOT GUARDED. The first version wrapped this
#: in `except Exception: frozenset()`, which swallowed a wrong relative import
#: and left the set EMPTY -- so the gate silently admitted nothing and every
#: change was refused. That is this project's own "an optional pass may abstain
#: quietly, it may not fail like a defect quietly", reproduced inside the fix
#: for a different quiet failure.
from ... import time_signature_locator as _tsl
_PLAUSIBLE_METERS = frozenset((n, d) for n, d, _raw in _tsl.DEFAULT_METERS)

#: Bar length in quarter-notes -> the meters that print it, from the template
#: reader's own table. ⚠️ A LENGTH NO METER HAS IS NOT A CANDIDATE: without
#: this the *Andante*'s bars would nominate 1.0 quarter-notes, and
#: `rhythm._drop_implausible_meters` already names `1/4` in its own docstring
#: as garbage that survives upstream filtering.
_METER_LENGTHS: dict = {}
for _n, _d in sorted(_PLAUSIBLE_METERS):
    _METER_LENGTHS.setdefault(round(_n * 4.0 / _d, 6), []).append((_n, _d))


def _meter_from_digits(rows) -> Optional[tuple]:
    """One staff's meter glyphs at one bar -> (numerator, denominator).

    ⚠️ THE STACK IS THE READING. A time signature is two digits stacked, so the
    numerator is simply the higher one -- `y_center` is on every row and is the
    whole of what distinguishes them. A bar whose digits do not separate into
    two heights says "something is printed here" and nothing more, which is
    what `W_CHANGE_GLYPH_LOOSE` is for.
    """
    digits = []
    for r in rows:
        name = str(r.value)
        if not name.startswith("timeSig"):
            continue
        tail = name[len("timeSig"):]
        if not tail.isdigit():
            continue                      # timeSigCommon and friends: no pair
        y = (r.detail or {}).get("y_center")
        if y is None:
            continue
        digits.append((float(y), int(tail)))
    if len(digits) < 2:
        return None
    digits.sort()
    top, bottom = digits[0], digits[-1]
    if top[0] == bottom[0]:
        return None                       # all at one height: not a stack
    return (top[1], bottom[1])


#: The one-glyph meters, and what each one NAMES. Derived from
#: `time_signature_locator.LETTER_METERS` (raw -> SMuFL glyph) inverted, so the
#: two modules cannot drift about which glyph is which letter, and paired with
#: the numbers `DEFAULT_METERS` already gives that raw.
_LETTER_BY_GLYPH = {"timeSigCommon": (4, 4, "C"),
                    "timeSigCutCommon": (2, 2, "C|")}
#: ⚠️ BOTH ASSERTS ARE LOAD-BEARING AND NEITHER IS DECORATION. The first fails
#: the moment `time_signature_locator` learns a third one-glyph meter and this
#: table does not; the second is the same gate `_meter_changes` applies to a
#: digit reading, so a letter can never nominate a meter the digits could not.
assert set(_LETTER_BY_GLYPH) == set(_tsl.LETTER_METERS.values())
assert all((n, d) in _PLAUSIBLE_METERS for n, d, _raw in _LETTER_BY_GLYPH.values())


def _meter_from_letter(rows) -> Optional[tuple]:
    """One staff's meter glyphs at one bar, read as a LETTER meter.

    ⚠️⚠️ THIS EXISTS BECAUSE A CHANGE PRINTED AS `C` WAS DETECTED AND DROPPED,
    which is this repository's most expensive recurring shape. `4/4` and `C`
    are one bar length and two engravings; `_meter_from_digits` needs two
    stacked digits and says so in its own comment (*"timeSigCommon and
    friends: no pair"*), so a system whose meter CHANGES to common time
    produced no candidate at all -- while the glyph sat on the record.
    Measured on an engraved Beethoven 5 finale at the 3/4 -> 4/4 change of bar
    209: `timeSigCommon` detected on **23 staves of 23**, unanimous, and
    `_meter_changes` proposed nothing.

    ⚠️ IT EARNS `W_CHANGE_GLYPH_PAIR`, NOT `W_CHANGE_GLYPH_LOOSE`, and the
    weight's name is what misleads. That constant is worth what it is because
    the staff read a COMPLETE meter -- a numerator AND a denominator -- and a
    letter meter is complete in one glyph. The loose weight is for ink that is
    meter-shaped without saying what it is, which a `C` never is.

    ⚠️ AMBIGUOUS INK ABSTAINS. A staff carrying BOTH a `timeSigCommon` and a
    `timeSigCutCommon` at one bar has not read a meter, it has read two, and a
    stroke through a C is exactly the distinction that is easy to lose (see
    `time_signature_locator._looks_cut`, which reads it by position rather than
    by template for that reason).
    """
    seen = {_LETTER_BY_GLYPH[str(r.value)] for r in rows
            if str(r.value) in _LETTER_BY_GLYPH}
    if len(seen) != 1:
        return None
    return next(iter(seen))


def _bar_run(bars: dict, from_cell: int, expected: float) -> tuple:
    """(bars that FIT, bars that do NOT) from `from_cell` onward."""
    fits = misses = 0
    for cell_index, lengths in sorted(bars.items()):
        lengths = _resolve_lengths(lengths, expected)      # 2.162: a range confirms or is silent
        if cell_index < from_cell or len(lengths) < METER_CARRY_MIN_STAVES_PER_BAR:
            continue
        mode, n = Counter(lengths).most_common(1)[0]
        if n / len(lengths) < 0.5:
            continue
        if abs(mode - expected) < 1e-6:
            fits += 1
        else:
            misses += 1
    return fits, misses


def _last_cell_per_staff(ev: Evidence) -> dict:
    """Each staff of this system -> the index of its LAST measure cell.

    ⚠️ PER STAFF, NOT PER SYSTEM, because the staves of one system do not
    always agree about how many bars they hold — on the Breitkopf Brahms the
    scan reads 8 cells where the print has 7 bars, and the extra one is the
    trailing sliver the cautionary sits in.
    """
    out = {}
    for v in ev.verdicts(Q.MEASURE_PARTITION, scope=Scope.SELF_AND_DESCENDANTS):
        if v.outcome is not Outcome.DECIDED or not isinstance(v.value, int):
            continue
        staff = getattr(v.subject, "staff", None)
        if staff is not None and v.value > 0:
            out[staff] = v.value - 1
    return out


def _total_staff_count(ev: Evidence) -> Optional[int]:
    """ROADMAP 2.12j. This system's own `Q.SYSTEM_STAFF_COUNT`, or `None`.

    ⚠️ FETCHED HERE, BESIDE `_bar_lengths_for`/`_last_cell_per_staff`, NOT
    inside `_meter_changes` — the same `inventory._never_read` depth-3 shape
    those two are already threaded as arguments for (see `_meter_changes`'s
    own docstring). `Q.SYSTEM_STAFF_COUNT` is already in `adjudicate_meter`'s
    `wants`, read the identical way at that decision's own top level.
    """
    if ev is None:  # no evidence handed in: the count is unknown, and unknown silences nothing
        return None
    v = ev.verdict(Q.SYSTEM_STAFF_COUNT)
    return v.value if v is not None and v.value else None


# ─────────────────────────────────────────────────────────────────────────────
# A CAUTIONARY IS NOT A CHANGE. (A-METER-5)
#
# An engraver announcing a new meter prints it TWICE: once after the final
# barline of the system that is ending -- the courtesy, or cautionary,
# signature -- and once at the head of the system that is beginning. The first
# governs NO BAR. It is a statement about the next system.
#
# `_meter_changes` had no notion of one: any meter glyph past cell 0 was a
# change. Measured on Brahms 1 mvt 1, whose LilyPond render and whose Breitkopf
# scan both print a cautionary `9/8` after page 0's last barline, it proposed a
# change at that page's last cell in BOTH printings -- support 57.0 engraved
# (19 staves) and 26.5 scanned -- and the segment would re-size a bar the
# cautionary does not govern.
#
# ⚠️ THE RULE IS THE ENGRAVING CONVENTION, NOT A FITTED THRESHOLD: a change is
# put at a system's START, and the cautionary exists precisely so it can be.
# So a meter standing in a system's LAST cell is the announcement, not the
# change -- unless the bar it would govern says otherwise, which is the one
# thing that could distinguish a genuine last-bar change from a courtesy.
#
# Measured over every change in this corpus: **all four TRUE changes sit at a
# non-last cell** (Litolff p.62 cell 8 of 13, Brahms 1 mvt 1 cell 1 of 8,
# Beethoven 5 mvt 4 cell 3 of 9, Brahms 1 mvt 4 cell 6 of 8) and **both
# cautionaries sit at a last cell**, 6 of 7 and 7 of 8.
#
# ⚠️ IT IS RECORDED, NOT DISCARDED. A cautionary states the meter of the NEXT
# system, and the document's own answer to a misread opening is often exactly
# that -- on the Breitkopf scan the opening `9/8` is voted `9/4` while the
# cautionary one system earlier reads `9` over `8` on ten and twenty staves.
# Consuming it belongs with the carry, so it goes on the record where the carry
# can find it rather than being dropped here.
# ─────────────────────────────────────────────────────────────────────────────


# ─── BEGIN template-at-bar consumer ──────────────────────────────────────────
# Everything between this marker and its END marker is the consumer for
# `Q.METER_TEMPLATE_AT_BAR`, the template reader aimed at a mid-staff bar head
# (`gather.gather_meter_at_bars`, default ON). It is kept contiguous and
# marked so it can be moved wholesale, because the WEIGHING around it
# (`METER_CHANGE_FLOOR`, `W_CHANGE_*`) is being changed in parallel and this
# block deliberately touches none of it.

#: How many staves of one system must AGREE on one meter, read off their own
#: bar heads at the same bar, before any of their readings is admitted.
#:
#: ⚠️⚠️ THIS IS WHERE THE SAFETY IS, AND IT IS MEASURED. A mid-staff crop is an
#: EMPTY WINDOW almost everywhere, and `key_signature_template` already taught
#: this project what that costs: *the reader that can say "zero" is the one
#: that must never be given an empty window*. Over **1,612 mid-staff bar-head
#: windows on ten real scanned pages of two publishers** (Brahms 1 /
#: Breitkopf, Beethoven 5 / Litolff), none of which prints a meter change,
#: the reader answered above its own floor:
#:
#:     admitted on 1 staff  ->  16 spurious readings, 16 spurious columns
#:     admitted on 2        ->                         2 spurious columns
#:     admitted on 3        ->                         **0**
#:
#: ⚠️ IT IS NOT A NUMBER READ OFF THAT CORPUS, WHICH IS WHY IT IS 3 AND NOT
#: 2.5-ish. A meter change is printed on EVERY staff of the system at one bar
#: — that is what an engraver does — so agreement across staves is the shape
#: the real thing has, and this project has made that argument twice already
#: (`vote_system_time_signature`'s `min_staff_fraction`, and
#: `OMR_KEYSIG_CORROBORATION`). The corpus says where the noise stops; the
#: convention says why the test is agreement at all.
#:
#: ⚠️ THE COST IS UNMEASURED AND IS ONE-SIDED: no page in reach prints a
#: mid-staff meter change, so what this refuses has never been observed. A
#: real change on a badly-read system where only two staves clear the floor is
#: refused by this, and that refusal has not been priced.
METER_TEMPLATE_AT_BAR_MIN_STAVES = 3


def _template_readings_at_bars(ev: Evidence) -> dict:
    """`{cell: {(num, den, raw): {staves}}}` from `Q.METER_TEMPLATE_AT_BAR`.

    ⚠️ THE KEY CARRIES THE PRINTED FORM, for the same reason `_meter_changes`
    already keys on it: `C` and `4/4` are one bar length and two engravings,
    and a page must not average them into one answer.

    Empty when the gatherer is off, which is its default — so with the flag
    off this function returns `{}` and the block below is a no-op.
    """
    out: dict = {}
    for row in ev.rows(Q.METER_TEMPLATE_AT_BAR, scope=Scope.SELF_AND_DESCENDANTS):
        detail = row.detail or {}
        cell = detail.get("cell")
        value = row.value
        if cell is None or not isinstance(value, (tuple, list)) or len(value) != 2:
            continue
        cell = int(cell)
        if cell == 0:
            continue                      # cell 0 states the staff's OPENING
        num, den = int(value[0]), int(value[1])
        raw = detail.get("raw") or f"{num}/{den}"
        out.setdefault(cell, {}).setdefault((num, den, raw), set()).add(
            row.subject.staff)
    return out


def _admit_template_consensus(readings: dict, at_this_bar: dict,
                              already_read: set) -> dict:
    """Fold an AGREEING set of bar-head template readings into `readings`.

    Returns `{key: n_admitted}` for the record. A reading admitted here is
    indistinguishable downstream from a glyph reading by the same staff, which
    is the point: it IS a reading of a printed meter, taken by the better
    reader on a crop the detector was never asked about.

    ⚠️ GAPS ONLY, INHERITED RATHER THAN RE-DECIDED. A staff that already read
    a meter from its own DIGITS at this bar keeps that reading and this adds
    nothing for it — the same precedence `adjudicate_key_signature` applies to
    `key_signature_template`, and for the same reason: the second reader is
    the one that can OVER-produce, so it speaks where the first was silent.
    """
    admitted: dict = {}
    for key, staves in sorted(at_this_bar.items()):
        if len(staves) < METER_TEMPLATE_AT_BAR_MIN_STAVES:
            continue
        gained = sorted(st for st in staves if st not in already_read)
        if not gained:
            continue
        seen = set(readings.setdefault(key, []))
        for st in gained:
            if st not in seen:
                readings[key].append(st)
        admitted[key] = len(gained)
    return admitted
# ─── END template-at-bar consumer ────────────────────────────────────────────


def _meter_changes(ev: Evidence, opening: dict, bars: dict,
                   last_cell: dict, templates: Optional[dict] = None,
                   total_staves: Optional[int] = None,
                   digit_witnesses: Optional[dict] = None,
                   ocr_at_bar: Optional[dict] = None) -> tuple:
    """Every mid-system meter change this system's own evidence supports.

    Takes its facts as arguments — `opening`, `bars`, `last_cell` and
    `total_staves` — rather than reaching for them, which is how `bars`
    already worked. ⚠️ The inconsistency was surfaced by
    `inventory._never_read`, which follows a decision's own helpers to depth
    3: with `last_cell` fetched HERE the read sat one level too deep and
    `measure_partition` was reported as an inert `wants` entry. The check was
    right that the call chain was one link longer than the others, and moving
    the fetch beside `_bar_lengths_for` is the fix the report was pointing at
    — not a workaround for it. `total_staves` (ROADMAP 2.12j) follows the
    SAME shape for the SAME reason: `Q.SYSTEM_STAFF_COUNT` is fetched by the
    two callers, beside `_bar_lengths_for`, not by this function.

    Returns `(changes, cautionaries, declined)` — segment dicts in bar order,
    each with `from_cell` and the terms that carried it. The GLYPH opens each
    candidate; the bar math confirms it, refuses it, or chooses between two
    staves that read it differently.

    ⚠️ A CAUTIONARY IS SEPARATED OUT RATHER THAN DROPPED — see `A-METER-5`
    above. It is a statement about the NEXT system and governs nothing here.

    ⚠️ 2.12d: A CANDIDATE THAT CLEARS THE FLOOR BUT NOT THE STAVES IS
    SEPARATED OUT THE SAME WAY, into `declined` — see
    `METER_CHANGE_GATES_OWN_SYSTEM` above. It never reaches `changes`, never
    updates `in_force`, and is recorded under `METER_CHANGE_NOT_SYSTEM_WIDE`
    so a reader can tell "the system printed nothing here" apart from "the
    system printed something we chose not to act on."

    ⚠️ 2.12j: "THE STAVES" IS NOW A FRACTION OF `total_staves`, NOT A BARE
    COUNT — see `_required_corroboration`. `None` (staff count undecided)
    falls back to the absolute floor alone, exactly as before this item.

    ⚠️ 2.12l: `digit_witnesses` FOLLOWS THE SAME SHAPE, FOR THE SAME REASON
    — `{cell_index: (staff, ...)}`, fetched by the caller
    (`_meter_digit_witness_cells`, beside `_total_staff_count`) and passed
    in rather than read here, or `inventory --check` reports `meter`'s own
    `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` declaration as inert (the read would sit
    one helper-frame deeper than `_never_read`'s depth-3 bound). `{}` where
    the flag has nothing or the caller supplied none.
    """
    digit_witnesses = digit_witnesses or {}
    rows = ev.rows(Q.METER_GLYPH, scope=Scope.SELF_AND_DESCENDANTS)
    cautionaries: list = []
    declined: list = []
    by_cell: dict = {}
    for r in rows:
        cell = (r.detail or {}).get("cell")
        if cell is None or int(cell) == 0:
            continue                      # cell 0 states the staff's OPENING
        by_cell.setdefault(int(cell), []).append(r)
    # ─── BEGIN template-at-bar consumer ──────────────────────────────────────
    # Empty dict when `OMR_METER_TEMPLATE_AT_BAR` is off, which is the default.
    # ⚠️ A CANDIDATE COLUMN THE DETECTOR OPENED IS STILL WHAT MAKES A BAR
    # ASKABLE — the gatherer only ever looks where some staff saw meter-shaped
    # ink — so this can add staves to a bar, never a bar to the page.
    #
    # ⚠️ TAKEN AS AN ARGUMENT, NOT FETCHED HERE, and `inventory --check` is
    # what said so: it follows a decision's own helpers to a bounded depth, and
    # fetched here the read sat one level too deep, so `meter` was reported as
    # declaring `meter_template_at_bar` in `wants` and never reading it — the
    # INERT DECLARATION anti-pattern, bought with a green line. `last_cell` was
    # moved for exactly this reason and this follows it.
    templates = templates if templates is not None else {}
    # ─── END template-at-bar consumer ────────────────────────────────────────

    out = []
    # ⚠️⚠️ THE METER IN FORCE, NOT THE OPENING — and comparing against the
    # opening was TWO bugs, both measured.
    #
    # 1. A RESTATEMENT OF THE SEGMENT ALREADY ACCEPTED WAS EMITTED AGAIN. Each
    #    candidate was tested against the system's OPENING only, so once a
    #    change to `4/4` was accepted at cell 2, cells 3, 4, 5 and 6 proposing
    #    `4/4` all differed from the opening and were appended too. Measured on
    #    Brahms 1 / Breitkopf p.1: **five consecutive segments, every one of
    #    them `4/4`** — a system does not change meter five times to the meter
    #    it is already in.
    # 2. A CHANGE *BACK* TO THE OPENING WAS SILENTLY DROPPED, which is the same
    #    comparison failing in the other direction. A movement that goes
    #    `3/4 -> 4/4 -> 3/4` — Beethoven 9's finale does it repeatedly — could
    #    record the departure and never the return.
    #
    # Both disappear by comparing against what is actually in force at that
    # bar, which is the opening until a segment supersedes it. ⚠️ This is not
    # a threshold and there is nothing to tune: a segment identical to its
    # predecessor changes nothing, by the definition of `record.meter_at`.
    in_force = (opening.get("numerator"), opening.get("denominator"))
    # ⚠️ ROADMAP 2.12l: CELLS THE MAIN LOOP ACTUALLY EVALUATED, NOT MERELY
    # CELLS `by_cell` HAS A ROW FOR. A stray, unreadable `Q.METER_GLYPH`
    # detection (one lone `timeSig1`, no stacked partner) puts a cell in
    # `by_cell` without ever producing a `readings` entry -- measured on the
    # Breitkopf fixture itself, staff 9 fires one at cell 1, the SAME cell
    # the digit witness names -- and `by_cell`'s bare presence must not be
    # allowed to silently shadow the far stronger cross-staff witness below.
    cells_with_a_candidate: set = set()
    # ⚠️ ROADMAP 2.72: A BAR THE DETECTOR SAID NOTHING ABOUT IS STILL A BAR
    # WHERE THE STAVES' OWN TEMPLATE READINGS AGREE. This loop used to visit
    # only cells with a `Q.METER_GLYPH` row ("this can add staves to a bar,
    # never a bar to the page" -- true while the gatherer asked only where
    # some staff had detected meter-shaped ink). The gatherer's candidates now
    # include the stacked-head pair the detector boxes where it fails to box a
    # time signature, so a printed change can reach this function with no
    # glyph row at all; `_admit_template_consensus` below is the gate that
    # refuses a lone or scattered reading (>= 3 staves, one meter).
    for cell in sorted(set(by_cell) | set(templates)):
        per_staff = {}
        for r in by_cell.get(cell, ()):
            per_staff.setdefault(r.subject.staff, []).append(r)

        # ⚠️ THE STAVES MAY DISAGREE, AND THE MATH IS WHAT SETTLES IT. On p.62
        # cell 8 one staff reads 3 over 4 and another reads four 4s; a vote
        # alone would tie. Each distinct reading is scored on its own, and the
        # bars that follow decide -- which is the layering working rather than
        # a tie-break rule.
        readings: dict = {}
        loose = 0
        staves_with_a_meter: set = set()
        for staff, staff_rows in per_staff.items():
            # ⚠️ DIGITS FIRST AND THE LETTER ONLY AFTER, so a bar that prints
            # digits is never re-read as a letter by a stray detection.
            pair = _meter_from_digits(staff_rows)
            # ⚠️ THE KEY CARRIES THE PRINTED FORM, because `adjudicate_meter`'s
            # own rule is that `C` and `4/4` are ONE bar length and TWO
            # engravings and a page must not average them into one answer.
            read = ((pair[0], pair[1], f"{pair[0]}/{pair[1]}") if pair
                    else _meter_from_letter(staff_rows))
            if read is None:
                loose += len(staff_rows)
            else:
                readings.setdefault(read, []).append(staff)
                # ⚠️ ACROSS ALL READINGS, so this counts staves that read a
                # COMPLETE meter here whatever value they read. It is the
                # WEAKER witness of A-METER-6 and NOTHING DECIDES ON IT — it is
                # recorded so the weaker rule can be priced later without a
                # re-gather, the way `cautionary` was recorded before anything
                # consumed it.
                staves_with_a_meter.add(staff)
        # ─── BEGIN template-at-bar consumer ──────────────────────────────────
        # A no-op with the flag off (`templates` is `{}`), and a no-op wherever
        # fewer than `METER_TEMPLATE_AT_BAR_MIN_STAVES` staves of this system
        # read the SAME meter off their own bar heads at this bar.
        #
        # ⚠️⚠️ IT DELIBERATELY DOES NOT FEED `staves_with_a_meter`, AND THAT IS
        # A DECISION TAKEN AT THE MERGE. That set is A-METER-6's weaker witness,
        # defined over what the DETECTOR's glyphs said and recorded so the
        # weaker rule can be priced later WITHOUT a re-gather. Folding a second
        # reader into it would silently change what such a pricing measures —
        # two readers pooled into one number that was defined over one of them.
        # The template's contribution is reported APART, as
        # `staves_from_bar_head_template`, which is this repository's own rule
        # (`cv_glyphs` beside `detector_glyphs`; `detector` beside
        # `cv_hairpins`) rather than a new convention.
        template_admitted = _admit_template_consensus(
            readings, templates.get(cell, {}),
            already_read={st for st, rs in per_staff.items()
                          if (_meter_from_digits(rs)
                              or _meter_from_letter(rs)) is not None})
        # ─── END template-at-bar consumer ────────────────────────────────────
        if not readings:
            continue
        cells_with_a_candidate.add(cell)

        best = None
        for (num, den, raw), staves in sorted(readings.items()):
            # ⚠️ A METER MUST BE ONE THE REPERTOIRE PRINTS, and without this
            # the detector proposes meters that do not exist. Measured: p.61
            # cell 3 produced a change to **1/1** at support 5.0, out of
            # `timeSig1` detections -- a confident reading of a meter nobody
            # has ever engraved. The list is `time_signature_locator`'s own
            # `DEFAULT_METERS`, imported rather than restated so the two
            # readers cannot drift apart about what a meter is.
            if (num, den) not in _PLAUSIBLE_METERS:
                continue
            expected = float(num) * 4.0 / float(den)
            fits, misses = _bar_run(bars, cell, expected)
            terms = [Term(f"glyph_pair_staff_{st}", W_CHANGE_GLYPH_PAIR)
                     for st in staves]
            terms += [Term("glyph_loose", W_CHANGE_GLYPH_LOOSE)
                      for _ in range(loose)]
            terms += [Term(f"bar_fits_{i}", W_CHANGE_BAR_FITS)
                      for i in range(fits)]
            terms += [Term(f"bar_contradicts_{i}", W_CHANGE_BAR_CONTRADICTS)
                      for i in range(misses)]
            support = tally(terms)
            # ⚠️ `raw` IS THE INK HERE, unlike the form a bar-derived meter
            # BORROWS. `_form_for_length` refuses to copy a letter because the
            # borrowing system printed nothing we could read; this system's own
            # staves read the `C`, so `symbol="common"` reaching the export is
            # a claim the page supports.
            cand = {"from_cell": cell, "numerator": num, "denominator": den,
                    "raw": raw, "support": round(support, 3),
                    "staves_reading_it": sorted(staves),
                    "staves_reading_a_meter": len(staves_with_a_meter),
                    # ⚠️ A-METER-6. Written on EVERY change, including the
                    # corroborated ones, so `True` means "asked and answered"
                    # rather than "this build did not look" -- the
                    # `empty_bars_padded_without_meter` lesson, where a counter
                    # written only on the bad branch made "we sized all 184
                    # correctly" and "this figure was never computed" read
                    # identically.
                    # ⚠️ 2.12j: `_required_corroboration`, NOT THE BARE
                    # ABSOLUTE FLOOR — see that helper and the constant above
                    # it. `total_staves=None` (staff count undecided) reduces
                    # to the SAME `METER_CHANGE_MIN_STAVES` this always was.
                    "corroborated": (len(staves)
                                     >= _required_corroboration(total_staves)),
                    "bars_fit": fits, "bars_contradict": misses,
                    "loose_digits": loose}
            # ─── BEGIN template-at-bar consumer ──────────────────────────────
            # ⚠️ RECORDED, NEVER NETTED AWAY. A change that exists only because
            # the template reader was asked at this bar must SAY so, or the
            # flag's effect becomes invisible the moment the verdict is read
            # rather than the log. Absent (not zero) when nothing was admitted,
            # so a flag-off record carries no new key at all.
            if template_admitted.get((num, den, raw)):
                cand["staves_from_bar_head_template"] = (
                    template_admitted[(num, den, raw)])
            # ─── END template-at-bar consumer ────────────────────────────────
            if best is None or support > best["support"]:
                best = cand
        if best is None or best["support"] < METER_CHANGE_FLOOR:
            continue
        # ⚠️ THE CAUTIONARY TEST COMES BEFORE THE RESTATEMENT ONE, because a
        # courtesy signature is not a restatement of anything on THIS system —
        # it names the next one, and calling it a restatement would lose it.
        reading = best["staves_reading_it"]
        # ⚠️ ROADMAP 2.72: A GLYPH IN THE TAIL IS A COURTESY BY CONSTRUCTION.
        # `last_cell` is `Q.MEASURE_PARTITION - 1`, and since 2.47b the
        # partition does NOT count the trailing strip a cautionary stands in
        # (`cautionary_tail_not_a_bar`), so on Brahms 1/i p.0 the last BAR is
        # cell 6 and the printed `9/8` courtesy stands in cell 7. The old test
        # (`== cell`) was written when that strip WAS a cell; after 2.47b it
        # never matched, the `9/8` fell through as a CHANGE at a cell that is
        # not a bar, and `_adjacent_corroborated_cautionary` (2.12h) found no
        # `cautionary` on the system before page 1's `9/8` header -- so the
        # misread `9/4` was never weighed against it. A glyph past the last bar
        # needs no bar test: there is no bar there to fit. At the last bar
        # itself the old test stands (a genuine last-bar change is possible
        # and only the bars can say).
        if reading and (
                all(st in last_cell and cell > last_cell[st]
                    for st in reading)
                or (all(last_cell.get(st) == cell for st in reading)
                    and not best["bars_fit"])):
            cautionaries.append(dict(best, cautionary=True))
            continue
        # ⚠️ 2.12d, AND IT COMES BEFORE THE RESTATEMENT TEST FOR THE SAME
        # REASON THE CAUTIONARY TEST DOES: a candidate nobody but one staff
        # printed is not evidence about whether the system changed AT ALL,
        # so it must not be allowed to silently agree with `in_force` either
        # — it is declined outright, on its own terms, before anything asks
        # what it would have meant. Only the SAME-VALUE requirement
        # `METER_CHANGE_MIN_STAVES` already computes into `corroborated`; the
        # bar math stays exactly where A-METER-6 left it, already folded into
        # `support` before a candidate is even a candidate for this gate.
        if not best["corroborated"] and METER_CHANGE_GATES_OWN_SYSTEM:
            declined.append(dict(best, declined_reason=METER_CHANGE_NOT_SYSTEM_WIDE))
            continue
        if (best["numerator"], best["denominator"]) == in_force:
            continue                      # a RESTATEMENT, not a change
        out.append(best)
        in_force = (best["numerator"], best["denominator"])
    # ─── ROADMAP 2.12l: a printed change GATHER never proposed at all ──────
    # ⚠️ AFTER THE MAIN LOOP, NOT INSIDE IT: a cell whose digits were boxed as
    # noteheads has no `readings` for the loop above to visit, refuse or
    # accept, which is exactly the gap this closes.
    # ⚠️ `cells_with_a_candidate`, NEVER THE BARE `by_cell` -- a stray,
    # unreadable `Q.METER_GLYPH` detection (no stacked partner: `loose`, not
    # a `readings` entry) puts a cell in `by_cell` without the main loop ever
    # having evaluated it, and that must not shadow a real cross-staff
    # witness (measured: staff 9's lone `timeSig1` at cell 1 on the Breitkopf
    # fixture is exactly this shape, at the SAME cell the digit witness
    # names).
    # ⚠️ NEVER A CELL THE MAIN LOOP ALREADY SPOKE FOR. `out`'s own from_cells
    # are real, READ changes; a witness at or before the LAST of them is
    # already governed by an actual value and must not be second-guessed by
    # a weaker, value-free fact.
    last_read_cell = max([0] + [c["from_cell"] for c in out])
    for cell, staves in sorted(digit_witnesses.items()):
        if cell in cells_with_a_candidate or cell <= last_read_cell:
            continue
        entry = {"from_cell": cell, "numerator": None,
                "denominator": None, "raw": None,
                "declined_reason": METER_CHANGE_DIGITS_MISREAD,
                "staves_with_digit_witness": list(staves)}
        # ⚠️ ROADMAP 2.29: A CANDIDATE, ABSENT-NOT-ZERO, NEVER A VALUE ON
        # THIS ENTRY'S OWN `numerator`/`denominator`. The digit witness
        # above is still value-free by construction (`is_a_meter_digit`
        # names a PLACE, never a reading); where the OCR reader also read
        # something plausible at this same cell, it rides alongside as a
        # candidate for `_carry_meter` (or a human) to weigh -- see
        # `_ocr_at_bar_candidate_for_cell`'s own docstring.
        ocr_candidate = (ocr_at_bar or {}).get(cell)
        if ocr_candidate is not None:
            entry["ocr_candidate"] = ocr_candidate
        declined.append(entry)
    # ─────────────────────────────────────────────────────────────────────────
    return out, cautionaries, declined


#: Which fields of a change candidate reach the SEGMENT, written ONCE.
#:
#: ⚠️⚠️ THERE ARE TWO SEGMENT-BUILDING SITES — `_with_segments` and
#: `_change_only` — AND THEY EACH HAND-LISTED THESE FIELDS. A-METER-6 added
#: `corroborated` to the first and not the second, so a `change_only` verdict's
#: segment carried no flag, `_meter_in_force_at_end`'s
#: `seg.get("corroborated", True)` read it as an OLD record, and a one-staff
#: change was carried forward exactly as before. Green everywhere: the
#: behavioural test that caught it is the one asserting the walk RUNS OUT.
#:
#: A field list written twice is the *two records of one thing nothing forces
#: to agree* shape this project has paid for repeatedly. Derived once here, so
#: the next field cannot be added to one site only.
#: ⚠️ `staves_from_bar_head_template` is here and is ABSENT-NOT-ZERO by the
#: projection's own `if k in change`: a change the bar-head template reader did
#: not contribute to carries no such key at all, so a flag-off record is
#: byte-identical and a reader cannot mistake *"nothing was admitted"* for
#: *"the mechanism ran and found none"*.
_SEGMENT_FIELDS = ("from_cell", "numerator", "denominator", "raw", "support",
                   "staves_reading_it", "staves_reading_a_meter",
                   "corroborated", "bars_fit", "bars_contradict",
                   "staves_from_bar_head_template")


def _segment_from_change(change: dict) -> dict:
    """One `_meter_changes` candidate, projected onto a `segments` entry."""
    return {k: change[k] for k in _SEGMENT_FIELDS if k in change}


def _with_segments(ev: Evidence, opening: dict) -> dict:
    """The system's meter, plus any change its own evidence supports.

    ⚠️ ONE FACT, NOT TWO. `segments` always exists -- a one-entry list where
    nothing changes -- so a consumer never has to ask whether this system is
    the special case. `record.meter_at` is how a bar's meter is read.
    """
    total_staves = _total_staff_count(ev)
    changes, cautionaries, declined = _meter_changes(
        ev, opening, _bar_lengths_for(ev), _last_cell_per_staff(ev),
        # ─── template-at-bar consumer: `{}` with the flag off ───
        _template_readings_at_bars(ev),
        total_staves=total_staves,
        # ⚠️ ROADMAP 2.12l: fetched HERE, beside `total_staves`, not inside
        # `_meter_changes` -- see that function's own docstring.
        digit_witnesses=_meter_digit_witness_cells(ev, total_staves),
        # ⚠️ ROADMAP 2.29: fetched HERE too, for the SAME reason.
        ocr_at_bar=_ocr_at_bar_candidates(ev))
    # ⚠️ A-METER-6's flag rides along in `_segment_from_change`: a segment still
    # governs THIS system's bars through `record.meter_at` exactly as before,
    # and the flag is read only by `_meter_in_force_at_end`, on the way OFF.
    #
    # ⚠️⚠️ AND SO DOES `staves_from_bar_head_template`, THROUGH THE SAME ONE
    # PROJECTION. This branch arrived with a hand-written dict literal here and
    # a second, patched-on assignment for that field — which had ALREADY
    # dropped it once (the whitelist that did not carry it). That is the exact
    # *a field list written twice* shape `_SEGMENT_FIELDS` was introduced to
    # end, so the merge resolves toward the helper and DELETES the literal. It
    # is also strictly better than what either side had: the field now reaches
    # `_change_only`'s segments too, which the literal never could.
    segments = [dict(opening, from_cell=0)]
    segments.extend(_segment_from_change(c) for c in changes)
    out = dict(opening, segments=segments)
    if cautionaries:
        # ⚠️ ON THE VALUE, NOT IN `detail`, because it is a fact about the
        # music the next system opens with — a consumer reading this system's
        # meter is exactly who needs to find it.
        out["cautionary"] = cautionaries[-1]
    if declined:
        # ⚠️ 2.12d, ON THE VALUE beside `cautionary` for the same reason: a
        # reader of this system's meter is exactly who needs to see what was
        # printed here and refused, not only what took effect. Never read by
        # `meter_at` (segments only) or by `_meter_in_force_at_end` (which
        # strips to a fixed key set), so it cannot leak into a carry.
        out["declined_changes"] = declined
    return out


#: Which verdicts may be carried from, or have their spelling borrowed.
#:
#: ⚠️⚠️ IT WAS `reason == "voted"` ALONE, AND THAT EXCLUDED INK. A
#: `change_only` verdict's value is a meter READ on this system's own staves --
#: `_meter_changes` builds it from `Q.METER_GLYPH` rows and weighs it against
#: the bars -- so refusing it as a source refused exactly the evidence the gate
#: exists to require. Beethoven 5 / Litolff p.62 is the case: it reads the
#: printed `3/4` at the bar the reference names, on a system whose opening is
#: unknown, and no later system could be handed it.
#:
#: ⚠️ WHAT STAYS OUT IS WHAT A CARRY WOULD CHAIN ONTO. `carried` is another
#: system's answer repeated, and `derived_from_bars` is arithmetic with a
#: BORROWED spelling -- neither is ink on the source's own page, so admitting
#: either would make `pages_since_read` a lie about the distance back to ink.
def _meter_in_force_at_end(value: dict, n_cells: int) -> Optional[dict]:
    """The source system's LAST CORROBORATED meter, or None if it has none.

    ⚠️ THE READ-OFF GOES THROUGH `record.meter_at`, which is the whole reason
    that helper exists -- its docstring says it *is* how a bar's meter is read
    and it was called by nothing but its own tests. Asking it for the source's
    last bar is the question a carry has always been asking.

    ⚠️⚠️ AN UNCORROBORATED SEGMENT IS SKIPPED HERE AND ONLY HERE (A-METER-6).
    A change one staff read governs its own system's bars through `meter_at`
    exactly as before; what this refuses is letting it become the meter handed
    to every following system that abstains. The segments are filtered BEFORE
    `meter_at` runs, so the fallback is the previous corroborated meter -- the
    opening, usually -- rather than nothing.

    ⚠️ **None IS A REAL OUTCOME AND IS NOT A FAILURE.** A `change_only`
    verdict's only segment IS the change, so where that change is
    uncorroborated the system has NO meter anyone corroborated and is not a
    carry source at all. Returning the unfiltered value there would reinstate
    exactly the amplification this rule exists to stop, and returning a
    default would be a fallback converting *cannot tell* into a definite
    answer -- the one conversion this project's own rule forbids outright.

    ⚠️ THE SOURCE'S OWN BAR-SCOPED FIELDS ARE STRIPPED, and must be: they
    describe the SOURCE's bar ranges and mean nothing in this system's
    numbering. This system's own segments are added by `_with_segments`, from
    its own ink -- including its own `cautionary`, which is a statement about
    the system AFTER it and travels with neither.
    """
    if not value:
        return None
    segments = value.get("segments")
    if segments:
        # ⚠️ `seg.get("corroborated", True)` -- a segment with no flag is an
        # OPENING (segment 0 never carries one) or a record written before
        # A-METER-6, and neither is a single-staff mid-system change. Defaulting
        # to False there would silently refuse every carry on an older record.
        kept = [s for s in segments if s.get("corroborated", True)]
        if not kept:
            return None
        value = dict(value, segments=kept)
    at_end = meter_at(value, n_cells - 1 if n_cells else 0) or value
    carried = {k: v for k, v in at_end.items()
               if k not in ("segments", "cautionary", "support",
                            "staves_reading_it", "staves_reading_a_meter",
                            "corroborated", "bars_fit", "bars_contradict",
                            "from_cell")}
    # ⚠️⚠️ THE CONTRACT IS *A METER OR NOTHING*, AND SAYING SO TAKES A LINE.
    # Found by a mutation arm: `{"segments": []}` is TRUTHY, so the filter
    # above is skipped, `meter_at` falls back to the value itself and this
    # returned `{}` — which `_carry_meter` tests with `carried is None` and
    # therefore accepts, walking an empty dict into `_corroborate` as though a
    # meter had been handed on. Unreachable today (`_with_segments` always
    # writes the opening), which is why nothing exercised it.
    #
    # "A fallback must never convert *cannot tell* into a definite answer" is
    # about the value a caller READS, so the guard belongs on the way OUT and
    # not only on the way in.
    if carried.get("numerator") is None or carried.get("denominator") is None:
        return None
    return carried


METER_SOURCE_REASONS = ("voted", "change_only")

#: ROADMAP 2.477 flag, default ON (deny-list).
METER_CARRY_FROM_A_READ_CHANGE_ENV = "OMR_METER_CARRY_FROM_A_READ_CHANGE"


def _read_change_at_end(found: Any) -> Optional[dict]:
    """ROADMAP 2.477 (flag `OMR_METER_CARRY_FROM_A_READ_CHANGE`, default ON; STAGED ADJUDICATE `_carry_meter`). A change
    HOLDS until the printed return, so a line whose OPENING was carried but which READ a change on its own staves is the
    source of the meter after it: the change is ink on that line. Returns the corroborated change segment in force at
    the line's end (`from_cell` > 0), or None -- never the carried opening (a carry still never chains onto a carry).
    The case: Dvorak 9 / Simrock p6 system 1 carries 4/8 and reads 2/4 from its 5th cell; without this the next lines
    walked past it to p4's 4/8 (the same bar length, so the bars could not object) and wrote 4/8 where 2/4 holds."""
    if not (os.environ.get(METER_CARRY_FROM_A_READ_CHANGE_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")):
        return None
    if found is None or found.reason in METER_SOURCE_REASONS:
        return None
    segs = [sg for sg in ((found.value or {}).get("segments") or []) if sg.get("corroborated", True)]
    if not segs or not segs[-1].get("from_cell"):
        return None
    return segs[-1]

#: ROADMAP 2.22b: a carried meter DECIDED because the bars were silent (too
#: few assessable, none contradicting) -- Sean 2026-09-28, "a change holds
#: until the plate prints a change back". Not a carry SOURCE (above): a carry
#: still never chains onto a carry.
METER_CARRIED_UNCONTESTED = "carried_uncontested"


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.12k — A CHANGE HOLDS UNTIL A PRINTED CHANGE BACK, AND THE RETURN
# IS ALWAYS PRINTED (Sean, 2026-09-28).
#
# A CORROBORATED CAUTIONARY (2.12h, above) is independent evidence that a
# meter change is printed at `here`'s own opening (cell 0) -- corroborated on
# several staves of the PRECEDING system, not a guess. So where `_carry_meter`
# tries that change as `here`'s candidate and this system's OWN bars cannot
# sustain it -- too few assessable to check at all, or enough to check and
# net against it -- the honest reading is not "the change silently reverted",
# it is "a printed RETURN exists somewhere in this system and we did not read
# it": GATHER produced no glyph for it (measured on Brahms 1/i Breitkopf
# `317803`, `system/1/0` cell 1 -- FINDINGS SS2.12h.b/PART 7 -- a clean, printed
# `6/8` twelve of fourteen staves show by eye and the detector boxes on none).
#
# ⚠️ CONNECT, NEVER GUESS (CLAUDE.md rule 6). This does not name what the
# return prints -- we do not know, and asserting a numerator/denominator we
# never read would be exactly the "cannot tell converted into an answer"
# rule 8 forbids. It renames ONLY the two abstentions `_carry_meter` already
# reaches when `is_cautionary_source` is True, so the fact that a return is
# MISSING is labelled instead of reading identically to any other unrelated
# carry failure (sparse ink, an unrelated page).
#
# ⚠️ WHY §4a PUTS THIS IN ADJUDICATE AND NOT INFER. The carry-weighing this
# rests on (`_carry_meter`/`_corroborate`) already lives here; INFER's own
# harness (`infer._admit`) requires a PRIOR verdict of the SAME quantity at
# the SAME subject to already exist before it may speak, and forces every
# accepted proposal to `Outcome.DECIDED` with a concrete value -- exactly the
# thing rule 4 and rule 8 both forbid once the value is "a meter we never
# read". Staying an ABSTENTION, merely a more informative one, is what keeps
# this an ADJUDICATE fact: "it can read it; else abstains" -- and this still
# abstains, it just names WHY precisely enough for export to act on it.
#
# ⚠️ THE CELL IS ALWAYS 1, NOT A BRAHMS-SPECIFIC NUMBER.
# `_adjacent_corroborated_cautionary` only ever names `here`'s own OPENING
# (cell 0) -- see its own docstring -- so the first bar this system's
# abstention does NOT independently confirm is always the very next one.
METER_RETURN_NOT_READ_REASON = "meter_return_not_read"
METER_RETURN_MARK_CELL = 1
# ─────────────────────────────────────────────────────────────────────────────


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.12h — A CAUTIONARY NAMES THE VERY NEXT SYSTEM'S OPENING.
#
# A-METER-5 already reads and RECORDS a courtesy signature (`cautionary` on
# the value, never a segment of the printing system's own bars) with the
# comment that consuming it "belongs with the carry" — but nothing ever did.
# Brahms 1 / Breitkopf, whole-movement: `system/0/0`'s last cell corroborates
# a `9/8` cautionary at support 26.5 on 9 of 14 staves (measured, not a
# fixture number); `system/1/0` — the very next system — VOTES its own
# opening unanimously (10 of 10 staves that spoke) at `9/4`, and every one of
# those 10 template readings carries a THIN margin over its own runner-up
# (0.04-0.09, never `9/8`) with a score barely over `min_score`. A print crop
# of the header (`benchmarks/omr-shape-role-2026-09/out/print/
# m212h-brahms1-breitkopf/`) shows `9/8` engraved, not `9/4` — the "9" is
# right, the denominator "8" is not.
#
# ⚠️ THE TEMPLATE READER'S OWN SCORE FOR A GENUINE `9/8` CANDIDATE IS NOT ON
# THE RECORD AT ALL — `LocatedTimeSignature` keeps only the WINNER and its
# single runner-up, so an ADJUDICATE-only fix cannot "pick a better
# candidate" out of what GATHER wrote down; it can only WEIGH the vote
# against a DIFFERENT witness already on the record. The cautionary is
# exactly that witness: read from a different crop, on more staves, at
# higher support, by the same per-staff template reader.
#
# ⚠️ CONNECT, NEVER GUESS (CLAUDE.md rule 6). This does not adopt the
# cautionary on its own say-so — a corroborated courtesy signature could
# itself be a misread. It reroutes a vote that CONTRADICTS one through the
# existing fallback ladder, where `_carry_meter` weighs the cautionary
# against THIS system's own bars via `_corroborate` exactly as any other
# carry candidate is weighed (`METER_CARRY_FLOOR`, `METER_CARRY_MIN_BARS`) —
# the same safety net that already refuses a bad carry
# (`carry_outweighed_by_the_bars`). A vote is never simply overruled; it is
# RECHECKED against a witness the vote itself cannot see, and if the bars
# refuse the cautionary too the system ABSTAINS (rule 8: never converts
# "cannot tell" into an answer) rather than asserting either one.
#
# ⚠️ ADJACENCY, NOT "nearest system with a decided meter". A cautionary is a
# statement about the system directly after it and nothing farther — so only
# the STRICT immediate predecessor in document order (by page then system,
# `Subject`'s own ordering) may ever supply one, never a system `_carry_meter`
# had to walk past an abstention to reach.
# ─────────────────────────────────────────────────────────────────────────────


def _movement_spans(ev: Evidence) -> tuple:
    """ROADMAP 4.2: the declared `Q.MOVEMENT_SPANS` fact, empty with none
    supplied (the single-movement default).

    ⚠️ READ HERE, IN THIS MODULE, RATHER THAN THROUGH `movements.
    spans_from_evidence` (which does not exist for exactly this reason).
    `inventory --check` and `wiring --check` both trace a decision's reads by
    walking helpers defined in ITS OWN FILE; a call that crossed into
    `movements.py` would be invisible to either tool and `Q.MOVEMENT_SPANS`
    would report as an inert, unreachable declaration on `adjudicate_meter`
    even though this line reads it every time.

    ⚠️ ROADMAP 4.2b, THE FALLBACK ADDED BELOW. A human `--movements` is filed
    at GATHER time as an OBSERVATION on this exact subject/quantity, and
    `ev.rows()` reads it -- so where one was given, it is returned first and
    ALWAYS (CLAUDE.md rule 3: a human always wins over detection, and the
    `if rows:` below never even looks at the alternative). Where none was
    given, `adjudicators.movement.adjudicate_movement_start` may have
    DECIDED a detected set of spans -- filed as a VERDICT on the same
    subject/quantity, not an observation, because it runs in ADJUDICATE and
    ADJUDICATE reads no raster. `ev.verdict()` is declared through the SAME
    `wants=(..., Q.MOVEMENT_SPANS)` this function's `rows()` call already
    requires, so no new declaration was needed; what makes the fallback
    reachable at all is `adjudicate.ORDER` running `movement_start` before
    `adjudicate_meter` -- see the comment on `Q.MOVEMENT_SPANS` at the top of
    that list.
    """
    rows = ev.rows(Q.MOVEMENT_SPANS, subject=DOCUMENT)
    if rows:
        return tuple(rows[0].value or ())
    verdict = ev.verdict(Q.MOVEMENT_SPANS, subject=DOCUMENT)
    if verdict is not None and verdict.outcome is Outcome.DECIDED:
        return tuple(verdict.value or ())
    return ()


def _adjacent_corroborated_cautionary(ev: Evidence,
                                      here: Subject) -> Optional[Dict[str, Any]]:
    """The STRICT immediate predecessor system's cautionary, if corroborated.

    None where `here` is the document's first system, where the predecessor's
    own meter is not DECIDED, or where it decided one but printed no
    cautionary — or printed one no second staff confirmed (A-METER-6's own
    `corroborated` flag, computed once by `_meter_changes` and read here
    rather than re-derived).

    ⚠️ ROADMAP 4.2: ALSO None ACROSS A MOVEMENT BOUNDARY. A courtesy
    signature announces the very next system's opening — but where `--
    movements` has drawn a boundary between the two, "the very next system"
    is a different movement's first system, and a meter/key carry may never
    cross one (CLAUDE.md §1). With no `Q.MOVEMENT_SPANS` fact on the record
    `_movements.same_movement` is always True, so a record with no
    `--movements` is unaffected.
    """
    all_systems = ev.subjects(Kind.SYSTEM)
    try:
        idx = all_systems.index(here)
    except ValueError:
        return None
    if idx <= 0:
        return None
    prev = all_systems[idx - 1]
    spans = _movement_spans(ev)
    if not _movements.same_movement(spans, here, prev):
        return None
    found = ev.verdict(Q.METER, subject=prev)
    if found is None or found.outcome is not Outcome.DECIDED:
        return None
    caution = (found.value or {}).get("cautionary")
    if not caution or not caution.get("corroborated"):
        return None
    num, den = caution.get("numerator"), caution.get("denominator")
    if not num or not den:
        return None
    return {"numerator": int(num), "denominator": int(den),
            "raw": caution.get("raw") or f"{num}/{den}",
            "source": prev.to_key(),
            "support": caution.get("support"),
            "staves_reading_it": caution.get("staves_reading_it")}


def _carry_meter(ev: Evidence, instead_of: str) -> Optional[Ruling]:
    """The nearest preceding system whose meter was READ, or None.

    ⚠️ A CARRY NEVER CHAINS ONTO A CARRY. Only a `voted` verdict is a source,
    so `pages_since_read` is the true distance back to ink rather than the
    distance to whoever last repeated the answer. That is what makes the
    number in the record worth reading: a meter carried 16 pages is visibly
    suspect where a chain of 16 one-page hops would each look local.

    ⚠️ It is also why this needs no reach constant of its own -- see
    the `_carry_meter` note on the carry's hazard, where the reach bound is refuted outright.

    ⚠️⚠️ ROADMAP 4.2: A CARRY NEVER CROSSES A `--movements` BOUNDARY. Walking
    backward through the document's systems STOPS outright (not merely
    "skips") the first time it steps into a movement earlier than `here`'s --
    movements are contiguous, non-overlapping page/system ranges, so every
    system further back is in that SAME earlier movement or one earlier
    still, and none of them may answer for `here`. With no `Q.MOVEMENT_SPANS`
    fact on the record `_movements.same_movement` is always True, so this is
    a no-op on a record with no `--movements` -- exactly the pre-4.2 walk.
    """
    here = ev.subject
    spans = _movement_spans(ev)
    #: Sources walked PAST because A-METER-6 left them nothing carryable.
    #: ⚠️ A page with no carry source and a page that walked past one are two
    #: different pages and must not read the same in the log.
    skipped_uncorroborated: list = []
    # ⚠️ 2.12h, computed ONCE: the strict immediate predecessor's corroborated
    # cautionary, if any. See the block comment above
    # `_adjacent_corroborated_cautionary` for why this is safe to prefer over
    # "in force at end" on its OWN named system only.
    adjacent_caution = _adjacent_corroborated_cautionary(ev, here)
    for src in reversed([s for s in ev.subjects(Kind.SYSTEM) if s < here]):
        if not _movements.same_movement(spans, here, src):
            # ⚠️ BREAK, NOT CONTINUE. Every system before `src` in document
            # order is in `src`'s movement or an earlier one, never `here`'s.
            break
        found = ev.verdict(Q.METER, subject=src)
        if found is None or found.outcome is not Outcome.DECIDED:
            continue
        if found.reason not in METER_SOURCE_REASONS and _read_change_at_end(found) is None:
            continue
        pages = (here.page or 0) - (src.page or 0)
        # ⚠️ 2.12h: THIS source, and only this one, may be the cautionary's
        # own named system -- `_adjacent_corroborated_cautionary` already
        # checked strict adjacency and corroboration, so nothing here
        # re-derives either.
        is_cautionary_source = (adjacent_caution is not None
                                and adjacent_caution["source"] == src.to_key())
        # ⚠️ ROADMAP 2.12l: `src`'s OWN recorded value, read back (no second
        # query -- `_meter_changes` already filed it there). `None` where
        # `src` printed no unread digit change, which is the common case.
        digit_misread = (_carry_source_digit_misread(found.value)
                         if not is_cautionary_source else None)
        # ⚠️⚠️ THE SECOND WITNESS, AND IT IS WHAT MAKES THE CARRY SAFE
        # WITHOUT A MOVEMENT DETECTOR. A carried meter is a CANDIDATE; this
        # system's own bars confirm or refuse it. A movement boundary needs no
        # detecting because the new movement's bars simply contradict the old
        # movement's meter -- measured 8 agree / 1 disagree on a continuation
        # page and 1 / 7 on the Andante.
        # ⚠️⚠️ THE CANDIDATE IS THE SOURCE'S *END* METER, NOT ITS OPENING.
        # The old `{k: v for k, v in found.value.items() if k != "segments"}`
        # handed on the meter a source had already STOPPED being in -- Brahms
        # 1 i passed the ONE-bar `9/8` that opens its source instead of the
        # `6/8` governing seven of eight bars, and Brahms 1 iv passed `C`
        # instead of the `¢` the same system had just read on 24 staves of 24.
        #
        # ⚠️ AND CORROBORATING THE OPENING WAS THE SAME BUG'S SECOND HALF:
        # reading the end meter only AFTER the check left the carry weighing a
        # meter it was not going to carry, so a correct carry was refused
        # `carry_outweighed_by_the_bars` at -2.0, 0 agreeing / 3 disagreeing.
        #
        # ⚠️ The cell count is fetched HERE and passed down, not read inside
        # the helper -- the same shape `_meter_changes` uses for `bars` and
        # `last_cell`, and for the same reason: `inventory._never_read`
        # follows a decision's own helpers to depth 3, and a `Q.` read one
        # link further reads as an INERT declaration.
        n_cells = 0
        for mp in ev.verdicts(Q.MEASURE_PARTITION,
                              scope=Scope.SELF_AND_DESCENDANTS, subject=src):
            if mp.outcome is Outcome.DECIDED and isinstance(mp.value, int):
                n_cells = max(n_cells, mp.value)
        # ⚠️ 2.12h: THE COURTESY SIGNATURE OUTRANKS "in force at end" ON ITS
        # OWN NAMED SYSTEM. A cautionary states what `here` opens with
        # directly; `_meter_in_force_at_end` only ever answers what the
        # SOURCE's own bars were doing, which is a different question the
        # moment a change is printed between them.
        if is_cautionary_source:
            carried = {"numerator": adjacent_caution["numerator"],
                      "denominator": adjacent_caution["denominator"],
                      "raw": adjacent_caution["raw"]}
        else:
            carried = _meter_in_force_at_end(found.value, n_cells)
        if carried is None:
            # ⚠️ A-METER-6: this source's only meter is a change ONE staff
            # read, so it has nothing anyone corroborated to hand on. Keep
            # walking back — a source with no carryable meter is not a source,
            # the same treatment `METER_SOURCE_REASONS` gives a `carried` one.
            # ⚠️ RECORDED, NOT SILENT: skipping is a decision, and a page that
            # found no source at all and a page that walked past one must not
            # read the same in the log.
            skipped_uncorroborated.append(src.to_key())
            continue
        check = _corroborate(ev, carried)
        if "terms" not in check:
            # ⚠️ ROADMAP 2.12k: TOO FEW BARS TO CHECK THE CAUTIONARY'S OWN
            # CHANGE AGAINST IS STILL "the change could not be sustained
            # here", not a different fact. See the block comment above
            # `METER_RETURN_NOT_READ_REASON`.
            if is_cautionary_source:
                return Ruling.abstain(METER_RETURN_NOT_READ_REASON,
                                      carried_from=src.to_key(),
                                      pages_since_read=pages,
                                      instead_of=instead_of,
                                      carried_via_cautionary=is_cautionary_source,
                                      skipped_uncorroborated=skipped_uncorroborated,
                                      at_cell=METER_RETURN_MARK_CELL,
                                      **check)
            # ⚠️ ROADMAP 2.12l: THE SAME LABELLING 2.12k USES ABOVE, for a
            # DIFFERENT, specifically-known cause -- `src` itself recorded a
            # printed change its own digits could not be read at, so "too
            # few bars to check the carry against" is not a generic gap here,
            # it is the same gap that change witnessed.
            #
            # ⚠️⚠️ ROADMAP 2.46: THIS MUST NOT FIRE WHERE `here`'S OWN (too
            # few to reach `_corroborate`'s floor) BARS ALREADY AGREE WITH
            # THE CARRY AND NONE DISAGREE. CLAUDE.md §10: "the carry is
            # WEIGHED by the bars, not gated" -- a witness on `src`, however
            # many systems back, is evidence about the SOURCE's own next bar,
            # not a standing veto over every later system regardless of what
            # its own ink says. Measured on the whole-movement Brahms record
            # (`benchmarks/omr-meter-digits-2026-09/FINDINGS.md` ROADMAP
            # 2.46): before this gate, `system/1/1` (`bars_agree: 1,
            # bars_disagree: 0`) and `system/6/0` (same) were abstained
            # `meter_change_digits_misread` citing a witness on `system/0/0`
            # -- 25+ systems back -- despite their OWN one assessable bar
            # fitting the carry 1-for-1. `clean_here` is exactly the test
            # `METER_RETURN_NOT_READ_REASON`'s own sibling branch below
            # already uses for "no vote against the carry" (`not
            # check.get("bars_disagree")`), tightened to also require at
            # least one bar that DID agree -- a page with literally nothing
            # to say falls through to 2.22b's `carried_uncontested`, not to
            # silence being read as corroboration for THIS branch specifically.
            clean_here = bool(check.get("bars_agree")) and not check.get("bars_disagree")
            if digit_misread is not None and not clean_here:
                # ⚠️ ROADMAP 2.29: THE OCR CANDIDATE RIDES ALONG, STILL NOT
                # DECIDED. `digit_misread["ocr_candidate"]` (absent, not
                # `None`, where the OCR reader never read this cell -- see
                # `_ocr_at_bar_candidate_for_cell`) is a NAME for what the
                # carry ladder or a human should look at next, not a value
                # this abstention asserts. `Ruling.abstain` refuses `value`
                # by construction (`record.Verdict.__post_init__`), so
                # surfacing it in `detail` is the only way to weigh it
                # without silently deciding it here.
                extra = {}
                if "ocr_candidate" in digit_misread:
                    extra["ocr_candidate"] = digit_misread["ocr_candidate"]
                return Ruling.abstain(METER_CHANGE_DIGITS_MISREAD,
                                      carried_from=src.to_key(),
                                      pages_since_read=pages,
                                      instead_of=instead_of,
                                      carried_via_cautionary=is_cautionary_source,
                                      skipped_uncorroborated=skipped_uncorroborated,
                                      digit_misread_at_cell=digit_misread["from_cell"],
                                      **extra, **check)
            # ⚠️⚠️ ROADMAP 2.22b: WHERE THE BARS ARE SILENT, THE CARRY HOLDS.
            # Sean, 2026-09-28 (DECISIONS): "a meter change holds until the
            # plate prints a change back"; CLAUDE.md §10: "the carry is
            # WEIGHED by the bars, not gated". Too few assessable bars is
            # not a vote against the carry -- it is no vote -- so a system
            # that READ nothing of its own (`no_evidence`), whose one or
            # two speaking bars contradict nothing, and on which no printed
            # change was witnessed unread, is IN the meter it was carried
            # into. Applied by the manager from Sean's recorded words
            # (FINDINGS §17g); the question stays open in
            # `held-mvt-2026-09-29-W-manifest.json` for him to overturn.
            # Still ABSTAINED, each with its own reason: a bar that DOES
            # contradict it (not silent); a system whose own staves read a
            # meter-shaped thing (`instead_of` other than `no_evidence`);
            # a printed change witnessed here but unread (2.12l's digit
            # witness, below); the two labelled cases above (2.12k's
            # cautionary return, 2.12l's witness on the source); and a
            # carry never crosses a movement boundary (the walk above
            # BREAKS at one, 4.2).
            if instead_of == "no_evidence" and not check.get("bars_disagree"):
                value = _with_segments(ev, carried)
                unread_here = _carry_source_digit_misread(value)
                if unread_here is None:
                    return Ruling(value=value, reason=METER_CARRIED_UNCONTESTED,
                                  used=(found.id,), margin=W_METER_CARRIED,
                                  detail={"carried_from": src.to_key(),
                                          "pages_since_read": pages,
                                          "instead_of": instead_of,
                                          "carried_via_cautionary":
                                              is_cautionary_source,
                                          "skipped_uncorroborated":
                                              skipped_uncorroborated,
                                          **check})
                return Ruling.abstain(
                    "carry_not_corroborated", carried_from=src.to_key(),
                    pages_since_read=pages, instead_of=instead_of,
                    carried_via_cautionary=is_cautionary_source,
                    skipped_uncorroborated=skipped_uncorroborated,
                    unread_change_on_this_system_at_cell=unread_here["from_cell"],
                    **check)
            return Ruling.abstain("carry_not_corroborated",
                                  carried_from=src.to_key(),
                                  pages_since_read=pages,
                                  instead_of=instead_of,
                                  carried_via_cautionary=is_cautionary_source,
                                  skipped_uncorroborated=skipped_uncorroborated,
                                  **check)
        # ⚠️ THE CARRY IS A TERM, NOT A DECISION. It enters the sum on the
        # same footing as the bars and can be outweighed by them.
        terms = [Term("carried_from_read_meter", W_METER_CARRIED,
                      (found.id,))] + check["terms"]
        support = tally(terms)
        detail = {"carried_from": src.to_key(),
                  "pages_since_read": pages,
                  "instead_of": instead_of,
                  # ⚠️ 2.12h: WHICH FACT of the source travelled -- its own
                  # in-force meter, or the courtesy signature naming `here`
                  # directly -- because the two answer different questions
                  # and a reader must be able to tell them apart.
                  "carried_via_cautionary": is_cautionary_source,
                  "source_share": (adjacent_caution.get("support")
                                   if is_cautionary_source
                                   else (found.detail or {}).get("share")),
                  "source_staves_spoke":
                      (len(adjacent_caution.get("staves_reading_it") or [])
                       if is_cautionary_source
                       else (found.detail or {}).get("n_staves_spoke")),
                  "support": round(support, 3),
                  "floor": METER_CARRY_FLOOR,
                  "bars_agree": check["bars_agree"],
                  "bars_disagree": check["bars_disagree"],
                  "bar_lengths_seen": check["bar_lengths_seen"],
                  **({"bars_minority": check["bars_minority"]} if check.get("bars_minority") else {}),   # 2.348 (c): bars silenced as a minority
                  "skipped_uncorroborated": skipped_uncorroborated}
        if support < METER_CARRY_FLOOR:
            # ⚠️ Its own reason, and the SUPPORT is on the record beside it: a
            # carry the bars outweighed, a carry with nothing to check against
            # and a page with no carry available are three different pages,
            # and a reader must be able to tell them apart.
            #
            # ⚠️ ROADMAP 2.12k: WHERE THE BARS THEMSELVES OUTWEIGH THE
            # CAUTIONARY'S OWN CONFIRMED CHANGE, that is the literal case the
            # roadmap item names -- "where the bars overturn a CARRIED meter
            # change". See `METER_RETURN_NOT_READ_REASON`'s block comment.
            if is_cautionary_source:
                return Ruling.abstain(METER_RETURN_NOT_READ_REASON,
                                      at_cell=METER_RETURN_MARK_CELL, **detail)
            # ⚠️ ROADMAP 2.12l: see the identical branch above -- `src` itself
            # named the cause, so the generic "the bars outweighed it" is not
            # the truest thing to say here either.
            if digit_misread is not None:
                return Ruling.abstain(
                    METER_CHANGE_DIGITS_MISREAD,
                    digit_misread_at_cell=digit_misread["from_cell"], **detail)
            return Ruling.abstain("carry_outweighed_by_the_bars", **detail)
        # ⚠️ A CARRIED METER IS STILL SUBJECT TO A CHANGE PRINTED ON THIS
        # SYSTEM. The carry says what the music was doing; a time signature
        # standing at bar N says it stopped doing it there.
        return Ruling(value=_with_segments(ev, carried), reason="carried",
                      used=(found.id,), margin=support, detail=detail)
    if skipped_uncorroborated:
        # ⚠️ A-METER-6, and this is the ONLY path where the rule alone changes
        # the OUTCOME rather than the value carried: every source back to the
        # start of the document had nothing corroborated to hand on. Before
        # this rule that page took a single staff's reading and spread it
        # forward; now it abstains, NAMING the sources it walked past.
        # ⚠️ `_meter_fallbacks` prefers this over `_change_only`'s bare
        # "nothing here", which is its own documented ordering — the most
        # INFORMATIVE refusal, not the last one tried.
        return Ruling.abstain("carry_source_uncorroborated",
                              instead_of=instead_of,
                              skipped_uncorroborated=skipped_uncorroborated)
    return None


def _bars_opinion(ev: Evidence) -> dict:
    """What this system's OWN bars say about their length, on their own.

    ⚠️ NO CANDIDATE IS SUPPLIED, which is what separates this from
    `_corroborate`. There the bars answer *"is it 2/4?"*; here they answer
    *"what is it?"*, and the difference is that a wrong answer cannot be
    inherited from somewhere else -- the reach of this reader is exactly one
    system.
    """
    bars = _bar_lengths_for(ev)
    voted = []
    for cell_index, lengths in sorted(bars.items()):
        # ⚠️ ROADMAP 2.162: a RANGE names no length, so it never stands for election; it may still confirm the length
        # the exact bars elect (`_score_bars` below resolves it against that length).
        lengths = [x for x in lengths if not isinstance(x, tuple)]
        if len(lengths) < METER_CARRY_MIN_STAVES_PER_BAR:
            continue
        mode, n = Counter(lengths).most_common(1)[0]
        if n / len(lengths) < 0.5:
            continue                 # the staves do not agree with EACH OTHER
        voted.append(round(mode, 6))
    seen = Counter(voted)
    if not voted:
        return {"state": "no_assessable_bars", "bars_assessable": 0,
                "bar_lengths_seen": {}}
    # ⚠️ ONLY A LENGTH SOME METER PRINTS may stand for election. See
    # `_METER_LENGTHS`.
    plausible = Counter({length: n for length, n in seen.items()
                         if length in _METER_LENGTHS})
    if not plausible:
        return {"state": "no_plausible_length",
                "bars_assessable": len(voted),
                "bar_lengths_seen": dict(seen.most_common(6))}
    # ⚠️ A TIE HERE IS RESOLVED BY FIRST APPEARANCE, and it does not matter:
    # a tie means no length dominates, so whichever is chosen scores at or
    # below (n/2 - n/2) = 0 and the floor refuses it. This is the *Andante*'s
    # own case -- 3.0, 3.5 and 1.5 at one bar each.
    length, _ = plausible.most_common(1)[0]
    scored = _score_bars(bars, length, _total_staff_count(ev))
    if "terms" not in scored:
        return dict(scored, state="too_few_assessable_bars")
    return {"state": "named", "length": length,
            "support": round(tally(scored["terms"]), 3),
            "floor": METER_FROM_BARS_FLOOR,
            "terms": scored["terms"],
            "bars_assessable": len(voted),
            "bars_agree": scored["bars_agree"],
            "bars_disagree": scored["bars_disagree"],
            "bar_lengths_seen": scored["bar_lengths_seen"]}


def _form_for_length(ev: Evidence, length: float) -> Optional[dict]:
    """A preceding system that READ a meter of exactly this length, if any.

    ⚠️ THE BARS NAME THE LENGTH; THE ENGRAVING IS BORROWED. `2/4` and `4/8`
    are one bar length and two printings, and no arithmetic separates them --
    so the spelling comes from a system that actually saw one, on the same
    "only ink is a source" discipline `_carry_meter` uses (`reason == "voted"`
    and nothing else, so a borrow can never chain onto a borrow).

    ⚠️⚠️ THE LETTER IS DELIBERATELY NOT BORROWED. `raw` reaches
    `staged.export` as `symbol="common"` / `"cut"`, which is a positive claim
    that a `C` is PRINTED on this system -- and this system printed nothing we
    could read. So the borrowed meter is spelled in digits and the source's
    own `raw` is recorded beside it rather than copied. The same distinction
    `export._mxl_attributes_block` already makes for `rhythm._propagated_meter`.

    ⚠️ ROADMAP 4.2: THE SAME MOVEMENT-BOUNDARY STOP `_carry_meter` USES. A
    borrowed spelling is still a carry in every sense CLAUDE.md §1 means by
    the word, and must not reach across a `--movements` boundary either.
    """
    here = ev.subject
    spans = _movement_spans(ev)
    for src in reversed([s for s in ev.subjects(Kind.SYSTEM) if s < here]):
        if not _movements.same_movement(spans, here, src):
            break
        found = ev.verdict(Q.METER, subject=src)
        if found is None or found.outcome is not Outcome.DECIDED:
            continue
        if found.reason not in METER_SOURCE_REASONS:
            continue
        # ⚠️ EVERY SEGMENT OF THE SOURCE IS ELIGIBLE, NOT JUST ITS OPENING. A
        # system that printed `6/8` and changed to `9/8` READ BOTH, so both are
        # spellings this document has evidence for; asking only the top-level
        # fields silently skips a source whose opening happens to be the wrong
        # length while the meter it changed TO is the right one.
        val = found.value or {}
        for seg in (val.get("segments") or [val]):
            num, den = seg.get("numerator"), seg.get("denominator")
            if not num or not den:
                continue
            if abs(float(num) * 4.0 / float(den) - length) > 1e-6:
                continue
            return {"numerator": int(num), "denominator": int(den),
                    "source": src.to_key(), "source_raw": seg.get("raw"),
                    "source_id": found.id}
    return None


def _meter_from_bars(ev: Evidence, instead_of: str) -> Optional[Ruling]:
    """This system's own bars, asked what the meter is. Default OFF.

    ⚠️ IT RUNS ONLY WHERE THE READING AND THE CARRY BOTH FAILED, so it can
    never overturn ink and never overturn a carry the bars already weighed.

    ⚠️ IT CANNOT CROSS A MOVEMENT BOUNDARY, and that is the structural reason
    it is a different mechanism from the carry rather than a second copy of
    it. Every term comes from bars inside this one system, so the *Andante*'s
    first system cannot be handed movement 1's `2/4` by this route however
    many pages of `2/4` precede it -- its own four bars read four different
    lengths and it scores -2.0. The only thing that reaches back is the
    SPELLING, and that is gated on the length already matching.
    """
    op = _bars_opinion(ev)
    if op["state"] != "named":
        return None                   # the caller's own abstention stands
    # ⚠️ The `Term` objects are dropped before `op` becomes record `detail`:
    # the SUPPORT and the counts are what a reader needs, and a Term does not
    # serialise. Their sum is already in `op["support"]`.
    op.pop("terms")
    if op["support"] < METER_FROM_BARS_FLOOR:
        # ⚠️ Falls THROUGH rather than abstaining here: a system whose bars
        # name nothing may still print a change, and `_change_only` is what
        # finds it.
        return None
    form = _form_for_length(ev, op["length"])
    if form is None:
        # ⚠️ A REAL ANSWER, NOT A GAP: *"these bars are 3.0 quarter-notes
        # long and nothing on this document has told us whether that is
        # printed 3/4, 6/8 or 12/16"*. Still routed through `_change_only`,
        # because a printed change on this same system is evidence this
        # reader does not have.
        return _change_only(ev, "bars_name_a_length_without_a_form",
                            instead_of=instead_of,
                            candidate_forms=[f"{n}/{d}" for n, d
                                             in _METER_LENGTHS[op["length"]]],
                            **op)
    opening = {"numerator": form["numerator"],
               "denominator": form["denominator"],
               "raw": f"{form['numerator']}/{form['denominator']}"}
    detail = {"instead_of": instead_of,
              "form_borrowed_from": form["source"],
              "form_source_raw": form["source_raw"], **op}
    return Ruling(value=_with_segments(ev, opening), reason="derived_from_bars",
                  used=(form["source_id"],), margin=op["support"],
                  detail=detail)


def _change_only(ev: Evidence, why: str, **detail) -> Ruling:
    """A system whose OPENING meter is unknown but which prints a CHANGE.

    ⚠️ THIS IS THE RANGE-SCOPED FACT EARNING ITS KEEP. Beethoven 5 / Litolff
    p.62 reads a usable meter on 2 staves of 17 -- far under the coverage
    floor -- so the system abstains and a system-scoped meter would have had
    nowhere to put the `3/4` its print states plainly at bar 155. As segments
    it says the true thing: *unknown until bar 8, 3/4 from there*.
    """
    total_staves = _total_staff_count(ev)
    changes, cautionaries, declined = _meter_changes(
        ev, {}, _bar_lengths_for(ev), _last_cell_per_staff(ev),
        # ─── template-at-bar consumer: `{}` with the flag off ───
        _template_readings_at_bars(ev),
        total_staves=total_staves,
        # ⚠️ ROADMAP 2.12l: see `_with_segments`'s identical fetch.
        digit_witnesses=_meter_digit_witness_cells(ev, total_staves))
    if cautionaries:
        detail = dict(detail, cautionary=cautionaries[-1])
    if declined:
        # ⚠️ 2.12d. A system whose ONLY candidate meter fact was a lone-staff
        # change now has NOTHING left once that candidate is declined — the
        # abstention below is real, not a gap, and `why` (the reason its
        # OPENING was never read either) is still the truest thing to say:
        # the system read nothing usable anywhere. `declined_changes` says
        # what was printed and refused, so the two are not the same abstain.
        detail = dict(detail, declined_changes=declined)
    if not changes:
        return Ruling.abstain(why, **detail)
    first = changes[0]
    # ⚠️ `_segment_from_change`, NOT a second hand-written field list — see its
    # docstring: this site is where A-METER-6's flag was silently missing.
    segments = [_segment_from_change(c) for c in changes]
    return Ruling(value={"numerator": first["numerator"],
                         "denominator": first["denominator"],
                         "raw": first["raw"], "segments": segments},
                  reason="change_only",
                  detail={"opening_unknown_because": why,
                          "n_changes": len(changes), **detail})


def _meter_fallbacks(ev: Evidence, why: str, **detail) -> Ruling:
    """Everything to try when this system's own READING failed, in order.

    ⚠️⚠️ AN ABSTENTION IS NOT AN ANSWER, AND CHAINING THESE WITH `or` TREATED
    IT AS ONE. `_carry_meter` returns a `Ruling` both when it decides and when
    the bars OUTWEIGH it, and both are truthy -- so `a() or b() or c()`
    stopped at a refusal and never asked the later rungs. Measured on
    Beethoven 5 / Litolff p.63, which is exactly the case the mechanisms exist
    for: the carried `2/4` is refused at **-6.0 (1 agree / 8 disagree)** and
    **-7.0 (0/8)**, and with `OMR_METER_FROM_BARS` also on the page STILL
    abstained `carry_outweighed_by_the_bars` -- because the bar reader was
    unreachable behind the refusal it had itself caused. Off its own flag the
    same page names **length 3.0 at +5.0**, which is the printed 3/4.

    ⚠️ IT ALSO COST THE PRINTED CHANGE. `_change_only` sat behind the same
    `or`, so a system whose carry was refused could not report a meter change
    printed on it either. That half predates `OMR_METER_FROM_BARS`.

    So the order is by WHAT EACH KNOWS, and a refusal never blocks a rung that
    might know more:

      1. a CARRY the bars corroborated -- it names an engraving that was read;
      2. this system's OWN BARS -- self-checking arithmetic, which is why it
         outranks a carry the same bars just refused (Sean's ordering);
      3. a CHANGE printed on this system;
      4. failing all three, the most INFORMATIVE refusal, which is not the
         last one tried: a refusal naming the bar length beats one naming only
         the carry's support, which beats a bare "nothing here".
    """
    carried = _carry_meter(ev, why)
    if carried is not None and not carried.abstained:
        return carried
    from_bars = _meter_from_bars(ev, why)
    if from_bars is not None and not from_bars.abstained:
        return from_bars
    changed = _change_only(ev, why, **detail)
    if not changed.abstained:
        return changed
    return from_bars or carried or changed


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.29 — a SECOND, INDEPENDENT reader of the system's OPENING meter.
# `meter_digit_ocr` OCRs the numerator/denominator halves of the SAME header
# crop `Q.METER_TEMPLATE`'s own NCC match already read; see that module's
# docstring for why the two readers' failure modes do not correlate (shape
# match vs. stroke topology) rather than merely asserting it here.
# ─────────────────────────────────────────────────────────────────────────────


def _ocr_opening_reading(ev: Evidence) -> Optional[Tuple[int, int, float, tuple]]:
    """`(numerator, denominator, share, witness_rows)` for the OCR reader's
    OWN majority reading of this system's opening, or `None` where it read
    nothing at all. ⚠️ NO coverage/agreement floor of its own -- this reader
    has no measured floor yet (CLAUDE.md rule 5: reach before accuracy), so
    `adjudicate_meter` decides what a disagreement means; this only reports
    what was read."""
    rows = ev.rows(Q.METER_OCR, scope=Scope.SELF_AND_DESCENDANTS)
    if not rows:
        return None
    tally: dict = {}
    for row in rows:
        v = row.value
        if not isinstance(v, (list, tuple)) or len(v) != 2:
            continue
        tally.setdefault((int(v[0]), int(v[1])), []).append(row)
    if not tally:
        return None
    best, witnesses = max(tally.items(), key=lambda kv: len(kv[1]))
    return best[0], best[1], len(witnesses) / len(rows), tuple(witnesses)


def _bar_corroboration_margin(ev: Evidence, candidate: dict) -> Optional[float]:
    """Net signed support (`Term.weight` summed) this system's own bars give
    `candidate`, via the SAME `_corroborate` the carry ladder already uses --
    never a second arbiter. `None` where the bars have nothing assessable to
    say (too few bars, or no candidate), which `adjudicate_meter` treats as
    "the bars did not settle it", never as a zero."""
    check = _corroborate(ev, candidate)
    terms = check.get("terms")
    if terms is None:
        return None
    return sum(t.weight for t in terms)


#: ROADMAP 2.528. How far apart, in staff spaces, the cut-time signs of one system's staves may stand and still be ONE sign at ONE place:
#: one staff space. Mozart 40 / Baerenreiter's nine stand within 0.2 spaces of each other (4.3 px of 21.75; the template match steps in
#: 0.15-space strides). Read off ONE plate, so it only NARROWS where the staves are asked to agree and never decides a meter (the rule
#: also needs a majority of the staves and a staff that cleared the template reader's own floor).
CUT_SIGN_PLACE_SPACES = 1.0


def _cut_sign_at_one_place(ev: Evidence, template_rows, total) -> Optional[Ruling]:
    """ROADMAP 2.528 (flag `OMR_METER_CUT_SIGN`, default ON). A movement OPENS with its meter, printed on every staff at one place; where
    the staves show the same cut-time sign at that place the system reads cut time, though the template reader's floor lost most of them.

    Said as a musician would: *a cut-time sign is a C with a stroke through it; if more than half the staves of the movement's first
    system show that stroke at one place, and none shows a plain C or a different meter there, and the bars do not argue, the
    movement is in cut time -- 2/2, from the sign, never from the bars.*

    THE NEVERS. Never a meter from one staff (a majority of the system's staves, `METER_COVERAGE_FLOOR`); never from the staves'
    near-misses alone (at least one staff must have CLEARED the template reader's floor and read `C|` itself); never where the page
    disagrees with itself (one staff's ink shows a plain C at that place, or one staff reads a digit meter -- ABSTAIN naming it);
    never past the movement's opening (later systems CARRY the read meter, `_carry_meter`; a later system's stray `C`s are not this
    rule's to read); never the 2/2 against the 4/4 from the bar sums (`_bar_corroboration_margin` may only REFUSE it).

    Returns the DECIDED ruling, an abstention that says what disagreed, or None where this rule has nothing to say (not the movement's
    first system, no cut sign measured, too few staves, or the signs do not stand at one place) and the strict reading carries on
    exactly as with the flag off.
    """
    here = ev.subject
    spans = _movement_spans(ev)
    if any(_movements.same_movement(spans, here, s) for s in ev.subjects(Kind.SYSTEM) if s < here):
        return None
    signs = ev.rows(Q.METER_CUT_SIGN, scope=Scope.SELF_AND_DESCENDANTS)
    cut = [r for r in signs if r.value == "cut" and (r.detail or {}).get("best_is_c")]
    if not cut or not total:
        return None
    if len(cut) / float(total) <= METER_COVERAGE_FLOOR:
        return None                         # "more than half": a minority's stroke is not this rule's to read, whatever else is on the system
    xs = sorted(float(r.detail["x_page"]) for r in cut)
    space = sorted(float(r.detail["space_page_px"]) for r in cut)[len(cut) // 2]
    spread = (xs[-1] - xs[0]) / space if space else None
    if spread is None or spread > CUT_SIGN_PLACE_SPACES:
        return None
    centre = xs[len(xs) // 2]
    here_detail = {"n_staves_cut": len(cut), "n_staves_on_system": total, "place_spread_spaces": round(spread, 3)}
    # THE PAGE DISAGREES WITH ITSELF: a plain C (no stroke) at that place on any staff, or a staff that read some other meter.
    plain = [r for r in signs if r.value == "plain" and abs(float(r.detail["x_page"]) - centre) <= CUT_SIGN_PLACE_SPACES * space]
    others = [r for r in template_rows if (r.detail or {}).get("raw") != "C|"]
    if plain or others:
        return _meter_fallbacks(ev, "staves_disagree_about_the_stroke", **here_detail,
                                plain_c_staves=[r.subject.to_key() for r in plain],
                                other_meter_staves=[r.subject.to_key() for r in others])
    anchors = [r for r in template_rows if (r.detail or {}).get("raw") == "C|"]
    if not anchors:
        return _meter_fallbacks(ev, "cut_sign_without_an_anchor", **here_detail)
    opening = {"numerator": 2, "denominator": 2, "raw": "C|"}
    margin = _bar_corroboration_margin(ev, {"numerator": 2, "denominator": 2})
    if margin is not None and margin < 0:
        return _meter_fallbacks(ev, "bars_outweigh_the_cut_sign", **here_detail, bar_margin=margin)
    return Ruling(value=_with_segments(ev, opening), reason="voted", margin=len(cut) / float(total),
                  used=tuple(r.id for r in cut) + tuple(r.id for r in anchors),
                  detail=dict(here_detail, read_by="cut_sign_at_one_place", n_cleared_the_floor=len(anchors),
                              form="from the sign: a C with a stroke is 2/2", bar_margin=margin))


@decision(
    quantity=Q.METER,
    checkable=Checkable.MIXED,
    checked_by=(
        '"bar sum, on every bar of every staff it governs"',
        '"a meter is a SYSTEM fact: a mid-staff change no other staff witnessed is a misread (21 fired on scans, 0 survive)"',
    ),
    implicates=(Q.METER, Q.DURATION, Q.MEASURE_PARTITION),
    composed_from=(Q.METER_GLYPH, Q.METER_TEMPLATE, Q.METER_TEMPLATE_AT_BAR,
                   # ⚠️ ROADMAP 2.29: a SECOND, INDEPENDENT reader of the
                   # opening (`Q.METER_OCR`) and of a mid-bar change,
                   # including a 2.12l witness cell with no template
                   # reading at all (`Q.METER_OCR_AT_BAR`, read back by
                   # `_meter_digit_witness_cells`).
                   Q.METER_OCR, Q.METER_OCR_AT_BAR,
                   Q.DURATION,
                   # ⚠️ ROADMAP 2.12l: `_meter_digit_witness_cells` finds its
                   # candidates from `Q.GLYPH_BOX`/`Q.CELL_STAFF_SPACE` (plain
                   # GATHER facts, read broadly and safely) and confirms only
                   # the survivors against THIS decision's own verdict, one
                   # subject at a time -- never a raster of its own.
                   Q.GLYPH_BOX, Q.CELL_STAFF_SPACE,
                   Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
                   # ROADMAP 2.346: the bar sum leaves out a glyph with a DECIDED refusal (`_glyph_left_the_bar`).
                   Q.REST_IS_NOT_A_REST, Q.NOTEHEAD_IS_AN_EIGHTH_REST,
                   # ROADMAP 2.356: a rest contested with another staff takes its bar out of the sum (`_rest_contested_between_staves`).
                   Q.GLYPH_BAND_DISTANCE,
                   # ROADMAP 2.528: the ink through each staff's best `C` (`_cut_sign_at_one_place`).
                   Q.METER_CUT_SIGN),
    scope=Kind.SYSTEM,
    wants=(Q.METER_GLYPH, Q.METER_TEMPLATE, Q.METER_TEMPLATE_AT_BAR, Q.METER_CUT_SIGN,
           Q.METER_OCR, Q.METER_OCR_AT_BAR,
           Q.DURATION, Q.DOSSIER_FACT,
           Q.SYSTEM_STAFF_COUNT, Q.METER, Q.EVENT, Q.REST,
           Q.MEASURE_PARTITION, Q.MOVEMENT_SPANS,
           Q.GLYPH_BOX, Q.CELL_STAFF_SPACE, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
           Q.REST_IS_NOT_A_REST, Q.NOTEHEAD_IS_AN_EIGHTH_REST, Q.GLYPH_BAND_DISTANCE),
    reasons=("voted", "no_agreement", "no_evidence",
             "too_few_staves_read_it", "carried",
             # ⚠️ ROADMAP 2.22b: the carry held where the bars were silent.
             "carried_uncontested",
             "carry_not_corroborated", "carry_outweighed_by_the_bars",
             "carry_source_uncorroborated",
             "change_only", "derived_from_bars",
             "bars_name_a_length_without_a_form",
             "opening_disagrees_with_prior_cautionary",
             # ⚠️ ROADMAP 2.12k. See `METER_RETURN_NOT_READ_REASON`'s block
             # comment above `_carry_meter`: a corroborated cautionary
             # confirmed a printed change into this system, and the change
             # could not be sustained by this system's own bars -- an
             # ABSTENTION, still, just one that says a printed RETURN exists
             # and was not read rather than reading like any other refusal.
             "meter_return_not_read",
             # ⚠️ ROADMAP 2.12l. See `METER_CHANGE_DIGITS_MISREAD`'s block
             # comment above `_meter_digit_witness_cells`: a printed change
             # whose digits were boxed as noteheads, refused there and read
             # back here -- an ABSTENTION naming the specific, known cause
             # rather than the generic "the bars outweighed it."
             "meter_change_digits_misread",
             # ⚠️ ROADMAP 2.29: the template and OCR readers disagree about
             # this system's opening and this system's own bars did not
             # settle it either -- NARROWED, never an argmax on either
             # reader's share.
             "template_ocr_disagree",
             # ⚠️ ROADMAP 2.528 (flag `OMR_METER_CUT_SIGN`, default ON): a movement's opening printed a cut-time sign and the
             # staves do not agree about it -- ABSTENTIONS naming the disagreement (see `_cut_sign_at_one_place`).
             "staves_disagree_about_the_stroke", "cut_sign_without_an_anchor", "bars_outweigh_the_cut_sign"),
    mode=Mode.ADDITIVE,
)
def adjudicate_meter(ev: Evidence) -> Ruling:
    """A meter is a fact of the SYSTEM, printed once on every staff.

    ⚠️ ONE VOTE PER STAFF. The rows are already per-staff (GATHER emits one),
    which is the fix for the fault that once turned a single `timeSig4` at
    confidence 0.42 into eighteen unanimous votes.

    ⚠️ THE VOTE KEY IS THE PRINTED FORM, NOT THE BAR LENGTH. `C` and `4/4` are
    one bar length and two engravings, and a page must not average them into
    one answer -- musicdiff charges the difference at 3 edits per staff.

    ⚠️ NOT WIRED HERE: the bar-sum check. It is this decision's strongest
    constraint (`implicates` names it) and it is the one redundant group with
    a DERIVED member, so consuming it is a bounded REPAIR and belongs in
    EVALUATE, not in this vote. See `consequences.reconcile_duration`.
    """
    rows = ev.rows(Q.METER_TEMPLATE, scope=Scope.SELF_AND_DESCENDANTS)
    ocr = _ocr_opening_reading(ev)
    # ROADMAP 2.528 (flag `OMR_METER_CUT_SIGN`, default ON): a movement's opening that prints one cut-time sign on its staves.
    n_staves_ = ev.verdict(Q.SYSTEM_STAFF_COUNT)
    cut_sign = (_cut_sign_at_one_place(ev, rows, n_staves_.value if n_staves_ is not None and n_staves_.value else None)
                if _tsl.meter_cut_sign_enabled() else None)
    if cut_sign is not None:
        return cut_sign
    if not rows:
        # ⚠️ THE CARRY IS TRIED ONLY WHERE THIS SYSTEM'S OWN EVIDENCE FAILED,
        # so it can never overturn a reading. Off by default -- see
        # the carry-hazard note above `_carry_meter` for the movement-boundary hazard, measured.
        #
        # ⚠️ ROADMAP 2.29: WHERE ONLY THE OCR READ, IT IS STILL NOT DECIDED
        # HERE. `ocr` is handed to `_meter_fallbacks` as a NAMED CANDIDATE
        # for the carry ladder to weigh (CLAUDE.md rule 6) -- never asserted
        # as this system's opening on its own say, however plausible.
        fallback = _meter_fallbacks(ev, "no_evidence")
        if ocr is not None:
            import dataclasses
            fallback = dataclasses.replace(
                fallback, detail=dict(fallback.detail,
                                      ocr_only_candidate={
                                          "numerator": ocr[0],
                                          "denominator": ocr[1],
                                          "share": round(ocr[2], 3)}))
        return fallback

    tally_: dict = {}
    for row in rows:
        raw = row.detail.get("raw") or str(row.value)
        tally_.setdefault(raw, []).append(row)

    best_raw, witnesses = max(tally_.items(), key=lambda kv: len(kv[1]))

    # ⚠️ COVERAGE FIRST, AND IT IS A DIFFERENT QUESTION FROM AGREEMENT.
    # "Do the staves that spoke agree?" and "did enough of them speak?" are
    # two facts, and the second is the one a handful of spurious readings
    # passes trivially -- they are unanimous among themselves. Reported apart,
    # with its own reason, so a page that shipped a wrong meter and a page
    # whose staves disagreed are never the same row.
    n_staves = ev.verdict(Q.SYSTEM_STAFF_COUNT)
    total = n_staves.value if n_staves is not None and n_staves.value else None
    coverage = (len(witnesses) / float(total)) if total else None
    if coverage is not None and coverage < METER_COVERAGE_FLOOR:
        return _meter_fallbacks(
            ev, "too_few_staves_read_it",
            coverage=round(coverage, 3),
            n_staves_spoke=len(rows),
            n_staves_on_system=total,
            would_have_been=best_raw)

    share = len(witnesses) / len(rows)
    if share < METER_AGREEMENT_FLOOR:
        # ⚠️ Recorded, not defaulted. A system whose staves disagree about the
        # meter is exactly the page a human should see.
        return _meter_fallbacks(
            ev, "no_agreement",
            share=round(share, 3),
            readings={k: len(v) for k, v in tally_.items()})

    opening = {"numerator": witnesses[0].value[0],
               "denominator": witnesses[0].value[1],
               "raw": best_raw}

    # ─── ROADMAP 2.29: THE OCR READER WEIGHS IN ON THE SAME OPENING ────────
    # ⚠️ A SECOND, INDEPENDENT READER OF THE SAME INK (see `meter_digit_ocr`'s
    # own docstring for why OCR and the NCC template are not one signal
    # wearing two names). Silent where `ocr is None` -- an OCR abstention is
    # not evidence either way, and the template's own vote stands exactly as
    # it always has.
    ocr_used: tuple = ()
    ocr_detail: dict = {}
    if ocr is not None:
        ocr_num, ocr_den, ocr_share, ocr_rows = ocr
        if (ocr_num, ocr_den) == (opening["numerator"], opening["denominator"]):
            # AGREE: a second witness for the SAME opening, never a second
            # vote -- the template's own share still decides the margin.
            ocr_used = tuple(r.id for r in ocr_rows)
            ocr_detail = {"ocr_agrees": True, "ocr_share": round(ocr_share, 3)}
        else:
            # DISAGREE. Never an argmax on reader share (CLAUDE.md rule 5/6):
            # ask this system's OWN bars which of the two candidates they
            # corroborate, through the SAME `_corroborate` the carry ladder
            # already uses -- never re-derived, never a new arbiter.
            template_candidate = {"numerator": opening["numerator"],
                                  "denominator": opening["denominator"]}
            ocr_candidate = {"numerator": ocr_num, "denominator": ocr_den}
            t_margin = _bar_corroboration_margin(ev, template_candidate)
            o_margin = _bar_corroboration_margin(ev, ocr_candidate)
            if (t_margin is not None and o_margin is not None
                    and t_margin != o_margin):
                # The bars settle it -- DECIDED, but on the bars' own say,
                # never on which reader merely spoke first or loudest.
                if o_margin > t_margin:
                    opening = {"numerator": ocr_num, "denominator": ocr_den,
                              "raw": "%d/%d" % (ocr_num, ocr_den)}
                    used = tuple(r.id for r in ocr_rows)
                else:
                    used = tuple(r.id for r in witnesses)
                return Ruling(
                    value=_with_segments(ev, opening),
                    reason="voted", margin=share, used=used,
                    detail={"share": round(share, 3),
                            "n_staves_spoke": len(rows),
                            "template_ocr_disagree": True,
                            "template_reading": template_candidate,
                            "ocr_reading": ocr_candidate,
                            "template_bar_margin": t_margin,
                            "ocr_bar_margin": o_margin,
                            "settled_by": "bars"})
            # Neither the bars nor an argmax may settle it: NARROW. "It is
            # one of these" (`Ruling.narrow`), and the carry ladder at the
            # NEXT system sees a NARROWED, not DECIDED, verdict here and
            # falls to its own evidence rather than inheriting either guess.
            return Ruling.narrow(
                candidates=(
                    Candidate(value=dict(template_candidate, raw=best_raw),
                             support=share),
                    Candidate(value=dict(ocr_candidate,
                                        raw="%d/%d" % (ocr_num, ocr_den)),
                             support=ocr_share)),
                reason="template_ocr_disagree",
                used=tuple(r.id for r in witnesses) + tuple(r.id for r in ocr_rows),
                template_reading=template_candidate, ocr_reading=ocr_candidate,
                template_share=round(share, 3), ocr_share=round(ocr_share, 3))
    # ─────────────────────────────────────────────────────────────────────

    # ⚠️ ROADMAP 2.12h. A vote -- however unanimous -- is not the only
    # witness to this system's OPENING: the immediately preceding system's
    # own courtesy signature names it directly (A-METER-5). Where that
    # cautionary is CORROBORATED and disagrees, this vote is not asserted
    # outright; it is rerouted through the same fallback ladder an
    # unreadable opening already uses, so `_carry_meter` can weigh the
    # cautionary against THIS system's own bars (`_corroborate`) exactly as
    # any other carry candidate -- never a blind swap, and never a default.
    # See the block comment above `_adjacent_corroborated_cautionary`.
    caution = _adjacent_corroborated_cautionary(ev, ev.subject)
    if caution is not None and (
            (caution["numerator"], caution["denominator"])
            != (opening["numerator"], opening["denominator"])):
        return _meter_fallbacks(
            ev, "opening_disagrees_with_prior_cautionary",
            would_have_been=best_raw, would_have_been_share=round(share, 3),
            contradicts_cautionary=caution)
    return Ruling(value=_with_segments(ev, opening),
                  reason="voted", margin=share,
                  used=tuple(r.id for r in witnesses) + ocr_used,
                  detail=dict({"share": round(share, 3),
                              "n_staves_spoke": len(rows)}, **ocr_detail))





# ─────────────────────────────────────────────────────────────────────────────
# Cross-staff simultaneity — the column through a system
# ─────────────────────────────────────────────────────────────────────────────

#: How close two staves' events must sit to be called the same instant.
#:
#: ⚠️ READ OFF A MEASURED DISTRIBUTION AGAINST A NULL, NOT TUNED TO A SCORE.
#: Over 51 real bars (Brahms 1 / Breitkopf, 6 systems, 13-14 staves) the
#: nearest event in another staff sits at a median 0.027 staff spaces; a
#: reshuffle of the same events inside the same bar span gives 0.122. The
#: separation is ~4x at the median and holds at every density, while the mere
#: EXISTENCE of a near neighbour does not (see `ONSET_COLUMN_*` in FINDINGS).
#: 0.10 is where the real/null ratio is largest; 0.25 and 0.5 wash out.
ONSET_COLUMN_TOLERANCE_SPACES = 0.10

#: Below this many staves a "column" is not corroboration, it is one reading.
ONSET_COLUMN_MIN_WITNESSES = 2


def _page_x_of(rows) -> Dict[Tuple[int, int, int], float]:
    """(staff, cell, glyph) -> page-frame x centre, for rows that carry one.

    ⚠️ Rows WITHOUT a page frame are dropped rather than fallen back to the
    canonical x. A canonical x is measured inside one rescaled cell, so using
    it here would silently compare two different units across staves — the
    exact fault this decision exists to avoid.

    ⚠️⚠️ THE KEY IS THE WHOLE ADDRESS, AND KEYING ON THE GLYPH ORDINAL ALONE
    IS A REAL BUG THAT WAS WRITTEN AND MEASURED. `Subject.glyph` counts
    within its CELL, so it is unique for `adjudicate_event` (scope `CELL`,
    where `_box_of` may key on it) and NOT unique here (scope `SYSTEM`):
    glyph 3 of staff 0 and glyph 3 of staff 9 are different ink at the same
    ordinal, and one dict entry silently took the other's x. The tell was
    that 699 of 814 corroborated columns had a residual of EXACTLY zero —
    fourteen staves agreeing to the float, which no scan does. A plausible
    column count is not evidence that the columns are real.
    """
    out: Dict[Tuple[int, int, int], float] = {}
    for r in rows:
        sub = r.subject
        if sub.glyph is None or sub.cell is None or sub.staff is None:
            continue
        x = (r.detail or {}).get("x_center_page")
        if x is not None:
            out[(sub.staff, sub.cell, sub.glyph)] = float(x)
    return out


@decision(
    quantity=Q.ONSET_COLUMN,
    checkable=Checkable.CHECKABLE,
    checked_by=(
        '"a column is an instant: every staff of the system either sounds '
        'something in it or is silent there, and a staff whose event sits '
        'alone at an x its neighbours all skip is the one to look at"',
    ),
    # ⚠️ It implicates the GROUPING, never the pitch or the duration. A
    # misaligned event says this staff read a different set of onsets — which
    # is Q.EVENT's business one scope down — and says nothing about how long
    # any of them are.
    implicates=(Q.ONSET_COLUMN, Q.EVENT),
    # ⚠️ `Q.STAFF_SPACING` is in here because it is not decoration: the
    # tolerance IS a staff-space count, so a wrong spacing moves every column
    # boundary on the system. A consumer weighing this verdict has to be able
    # to see that its unit came from somewhere.
    composed_from=(Q.EVENT, Q.GLYPH_BOX, Q.STAFF_SPACING),
    scope=Kind.SYSTEM,
    wants=(Q.EVENT, Q.GLYPH_BOX, Q.STAFF_SPACING),
    reasons=("columns_read", "single_staff", "no_page_frame", "nothing_to_align"),
    mode=Mode.ADDITIVE,
)
def adjudicate_onset_column(ev: Evidence) -> Ruling:
    """Which events of DIFFERENT staves sound at the same instant.

    ⚠️⚠️ THIS RECORDS; IT DOES NOT OVERTURN. Sean's governing principle is
    additive evidence rather than a gate, and the measurement says why it must
    be here in particular: against a circular-shift null on 51 real bars the
    page needs 1,483 columns where the null needs 2,409 — but the
    corroboration RATE rises with density while the information falls (sparse
    2.06x, dense 1.52x), so much of the alignment on a crowded bar is
    available by chance. A rule that re-grouped a staff's events to match its
    neighbours would, on a 26-staff page, be enforcing density.

    ⚠️ `Q.EVENT` IS CONSUMED, NOT REDONE. Within-staff simultaneity is already
    decided per cell under a tolerance measured off that bar's own noteheads;
    this groups those verdicts. Re-clustering the glyphs here would answer the
    same question twice and let the two answers disagree.

    ⚠️ THE UNIT IS STAFF SPACES AND THE FRAME IS THE PAGE. Both are load-
    bearing: pixels are a property of one scan's resolution, and a canonical x
    is measured inside one rescaled cell, so neither crosses a staff boundary.
    A cell whose glyphs carry no page frame is DECLINED by name.
    """
    ev_verdicts = ev.verdicts(Q.EVENT, scope=Scope.SELF_AND_DESCENDANTS)
    if not ev_verdicts:
        return Ruling.abstain("nothing_to_align")

    boxes = _page_x_of(ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS))
    if not boxes:
        return Ruling.abstain("no_page_frame")

    # (measure index) -> staff -> [page x of each event]
    per_bar: Dict[int, Dict[int, List[float]]] = {}
    used: List[str] = []
    for v in ev_verdicts:
        sub = v.subject
        if sub.cell is None or sub.staff is None or not isinstance(v.value, dict):
            continue
        xs: List[float] = []
        for e in v.value.get("events", ()):
            gx = [boxes[(sub.staff, sub.cell, g)]
                  for g in e.get("glyphs", ())
                  if (sub.staff, sub.cell, g) in boxes]
            if gx:
                xs.append(sum(gx) / len(gx))
        if xs:
            per_bar.setdefault(sub.cell, {}).setdefault(sub.staff, []).extend(xs)
            used.append(v.id)

    if not per_bar:
        return Ruling.abstain("no_page_frame")

    spacing = _system_spacing(ev)
    if spacing is None:
        return Ruling.abstain("no_page_frame")
    tol_px = spacing * ONSET_COLUMN_TOLERANCE_SPACES

    bars: List[Dict[str, Any]] = []
    for mi in sorted(per_bar):
        by_staff = per_bar[mi]
        if len(by_staff) < ONSET_COLUMN_MIN_WITNESSES:
            bars.append({"measure": mi, "staves": len(by_staff),
                         "note": "single_staff"})
            continue
        points = sorted((x, st) for st, xs in by_staff.items() for x in xs)
        # ⚠️ Single-link chaining is REFUSED. A first cut merged distinct
        # onsets 323 px apart on a dense bar by walking neighbour to
        # neighbour; a column must stay within the tolerance of its OWN
        # centre, which is the same discipline `_dedupe_cross_staff_detections`
        # needed when one-winner-per-cluster chained distinct glyphs.
        cols: List[List[Tuple[float, int]]] = []
        for x, st in points:
            if cols and abs(x - (sum(p[0] for p in cols[-1]) / len(cols[-1]))) <= tol_px:
                cols[-1].append((x, st))
            else:
                cols.append([(x, st)])
        span = points[-1][0] - points[0][0]
        n_ev = len(points)
        rows_out = []
        for c in cols:
            xs = [p[0] for p in c]
            witnesses = sorted({p[1] for p in c})
            centre = sum(xs) / len(xs)
            rows_out.append({
                "x_page": round(centre, 2),
                "witnesses": witnesses,
                "n_witness": len(witnesses),
                "residual_spaces": round(
                    (max(xs) - min(xs)) / spacing, 4) if len(xs) > 1 else 0.0,
            })
        corroborated = [c for c in rows_out
                        if c["n_witness"] >= ONSET_COLUMN_MIN_WITNESSES]
        bars.append({
            "measure": mi,
            "staves": len(by_staff),
            "columns": rows_out,
            "n_columns": len(rows_out),
            "n_corroborated": len(corroborated),
            "alone": [c["x_page"] for c in rows_out if c["n_witness"] == 1],
            # ⚠️ THE DENSITY TRAVELS WITH THE VERDICT. A consumer that reads
            # corroboration without it cannot tell evidence from crowding.
            "events_per_space": round(n_ev / (span / spacing), 2)
            if span > spacing else None,
        })

    read = [b for b in bars if "columns" in b]
    if not read:
        return Ruling.abstain("single_staff")
    all_res = [c["residual_spaces"] for b in read for c in b["columns"]
               if c["n_witness"] > 1]
    return Ruling(
        value={"bars": bars},
        reason="columns_read",
        used=tuple(used),
        detail={
            "n_bars": len(read),
            "n_columns": sum(b["n_columns"] for b in read),
            "n_corroborated": sum(b["n_corroborated"] for b in read),
            "n_alone": sum(len(b["alone"]) for b in read),
            "median_residual_spaces": round(
                sorted(all_res)[len(all_res) // 2], 4) if all_res else None,
            "tolerance_spaces": ONSET_COLUMN_TOLERANCE_SPACES,
            "staff_spacing_px": round(spacing, 2),
        },
    )


def _system_spacing(ev: Evidence) -> Optional[float]:
    """The system's staff-line spacing in PAGE pixels, or None.

    ⚠️ Read from `Q.STAFF_SPACING`, which `gather_geometry` measures per staff
    in the page frame. Median across the system's staves: one warped staff
    must not set the unit for the rest.
    """
    rows = ev.rows(Q.STAFF_SPACING, scope=Scope.SELF_AND_DESCENDANTS)
    vals = []
    for r in rows:
        try:
            v = float(r.value)
        except (TypeError, ValueError):
            continue
        if v > 0:
            vals.append(v)
    if not vals:
        return None
    vals.sort()
    return vals[len(vals) // 2]


# ─────────────────────────────────────────────────────────────────────────────
# Stem direction, and the voices it splits
# ─────────────────────────────────────────────────────────────────────────────


class _Shim:
    """The three fields `transcribe._stem_direction` reads off a detection.

    ⚠️ A SHIM AND NOT A REIMPLEMENTATION, deliberately. That function's rule
    was paid for by a real regression -- comparing a single notehead's centre
    against a stem's MIDPOINT handed the two members of a double stop opposite
    directions, which reads as divisi and split Brahms's Viola chords into two
    voices through a `<backup>` -- so the arithmetic is CALLED here rather
    than restated, and the tested code is the code that runs.
    """

    __slots__ = ("y_canonical", "height_canonical", "x_canonical",
                 "width_canonical")

    def __init__(self, x, y, w, h):
        self.x_canonical, self.y_canonical = x, y
        self.width_canonical, self.height_canonical = w, h


def _project(stem_row, heads, head_box, ev=None, cell=None, note=None) -> str:
    """The direction of ONE stem, from the whole group of heads it carries.

    ⚠️ FACTORED OUT RATHER THAN DUPLICATED. The beam-mate tier below needs the
    direction of a NEIGHBOUR's stem, and it must be the same computation --
    two copies of *"direction belongs to the stem and is decided from the whole
    group on it"* would be free to disagree, and the disagreement would look
    like a reading fault rather than a drift.
    """
    sx, sy, sw, sh = _xywh(stem_row)
    group = [_Shim(*_xywh_head(h.value)) for h in heads
             if _boxes_overlap(_xywh_head(h.value), (sx, sy, sw, sh))]
    if not group:
        group = [_Shim(*head_box)]
    boxed = _legacy_stems._stem_direction(_Shim(sx, sy, sw, sh), group)
    answer = boxed
    used_boxes = [_xywh_head(h.value) for h in heads if _boxes_overlap(_xywh_head(h.value), (sx, sy, sw, sh))] or [tuple(head_box)]
    views = None
    if ev is not None and len(group) > 1 and _SGI.enabled():
        # ROADMAP 2.386 (`OMR_STEM_GROUP_BY_INK`, default ON since 2026-12-06): the heads on a stem are the heads its INK touches, never the heads its box overlaps.
        views = _stroke_views(ev, cell)
        pairs = [(h.subject.glyph, _xywh_head(h.value)) for h in heads if _boxes_overlap(_xywh_head(h.value), (sx, sy, sw, sh))]
        keep = _SGI.heads_on_this_stem(views, head_box, pairs) if views else None
        if keep is not None and not keep:
            # 2.386 r6: this head's own ink holds a stem, but no head the finder's box overlaps stands on it (the stem came from the ink, the box
            # belongs to a neighbour): a stem with no head on it tells no direction -- abstain, never up or down (rule 8)
            if note is not None:
                note["no_head_on_stem"] = True
            return ""
        if keep is not None:
            by_key = dict(pairs)
            used_boxes = [by_key[k] for k in keep]
            answer = _SGI.direction_by_ink((sx, sy, sw, sh), used_boxes)
            if note is not None:
                note.update({"boxes": boxed, "ink": answer, "dropped": sorted(str(k) for k in by_key if k not in keep)})
    if ev is not None and _SGI.overhang_enabled():
        # ROADMAP 2.386 (`OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG`, default OFF): a stem tells its direction only where it runs past the heads on it.
        views = _stroke_views(ev, cell) if views is None else views
        sp = _SGI.space_of(views)
        if sp and not _SGI.runs_past((sx, sy, sw, sh), used_boxes, sp):
            if note is not None:
                note["ends_in_its_heads"] = True
            # 2.386 r4: a stem that ends at a beam has its tip there (the ink's own witness); the old answer stands only where they agree
            beam_side = _SGI.tip_by_beam(views, head_box) if views else None
            if beam_side is not None and beam_side == answer:
                if note is not None:
                    note["tip_by_beam"] = beam_side
                return answer
            # 2.386 r5: flat ink that spans two stems closer than a head is wide is a head's, not a beam: there is no beam tip, so nothing withdraws
            if views and _SGI.tip_ink_is_a_head(views, head_box):
                if note is not None:
                    note["tip_ink_is_a_head"] = True
                return answer
            return ""
    return answer


def _without_refused_heads(ev, heads, head_box):
    """ROADMAP 2.386 r7 (`OMR_STEM_GROUP_BY_INK`): of `heads` (the bar's notehead boxes), those the page has NOT refused as a head. A box that
    `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` positively refused (a beam's end, a letter, a slash) is no head on any stem: it never joins a stem's group and never
    tells which way the stem runs. ONLY A REFUSAL THAT SAYS THE INK IS NOT A HEAD'S (`_SGI.NOT_HEAD_INK_REASONS`: a beam piece, a clipped fragment): a box refused as
    a DUPLICATE of another head's (`stacked_head_duplicate`) still marks head ink on the stem, and the stem's extent still includes it (2.386 r8, Litolff
    12/0/3/2: the E4 half note refused as a duplicate stands at the top of the chord's stem; dropping it read the stem "up" and split the chord into two voices). Only a DECIDED refusal removes a box; a box nobody has refused, or whose refusal is only narrowed, stays. The
    asking head itself is never removed (its own refusal is another decision's, and this one must still answer for it)."""
    out, dup = [], []
    for r in heads:
        hb = _xywh_head(r.value)
        if hb is not None and head_box is not None and tuple(hb) == tuple(head_box):
            out.append(r)
            continue
        nv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
        if nv is not None and nv.outcome is Outcome.DECIDED and nv.value is True:
            if nv.reason in _SGI.NOT_HEAD_INK_REASONS:
                continue
            if nv.reason in _SGI.DUPLICATE_REASONS and hb is not None:
                dup.append((r, hb))          # 2.386 r9: left out only where the head it doubles stands in the group (below)
                continue
        out.append(r)
    kept = [b for b in (_xywh_head(r.value) for r in out) if b is not None]
    for r, hb in dup:
        if not _SGI.holds_a_head_of_its_own(hb, kept):
            out.append(r)
    return out


def _on_beam(head_box, beam) -> bool:
    """Does this head's x-CENTRE stand inside the beam's span?

    ⚠️ THE CENTRE, NOT AN OVERLAP, AND THE DIFFERENCE IS 4 POINTS OF ACCURACY.
    Scored against the heads whose direction a STEM already decided, an
    overlap test reads 0.798 and the centre test 0.829 -- a head whose box
    merely grazes the end of a stroke is usually hanging from the NEXT group.
    """
    hx = head_box[0] + head_box[2] / 2.0
    return beam[0] <= hx <= beam[0] + beam[2]


def _heads_in(ev, cell):
    """Every notehead row of this bar, with a readable box.

    ⚠️ SPELLED ONCE because both tiers need it and the cost of asking is what
    made the first draft of the beam tier slow: `ev.rows` at
    `SELF_AND_DESCENDANTS` walks the cell, so WHERE it is called matters more
    than how it is written.
    """
    return [r for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                               subject=cell)
            if (r.detail or {}).get("category") == "notehead"
            and _xywh_head(r.value) is not None]


def _direction_from_a_beam_mate(ev, cell, head_box, stems):
    """A head with no stem of its own, answered by a head that shares its BEAM.

    ⚠️⚠️ THE CLAIM IS PHYSICAL AND NOT GEOMETRIC, WHICH IS THE WHOLE RESULT.
    A beam joins stem TIPS, so every stem hanging from one stroke points the
    same way -- a fact about how the mark was engraved rather than a
    measurement of where ink fell. Both readings were scored on the 1,443
    heads a stem already decided, LEAVE-ONE-OUT:

        always the commoner direction (baseline)        0.506
        where the beam SITS relative to the head        0.829
        what a head on the SAME BEAM says, majority     0.938
        what a head on the SAME BEAM says, UNANIMOUS    0.984

    The geometric rule is refused at 0.829: this quantity feeds
    `adjudicate_event`'s divisi guard, whose own reasoning is that an UNKNOWN
    is better than a confident wrong answer, and one head in six is not an
    unknown.

    ⚠️ UNANIMITY, NOT A MAJORITY, and it costs 15 of 167 reach to buy 4.6
    points. A head standing on two strokes whose mates disagree is exactly the
    two-voice bar this quantity exists to keep straight, and `stems_disagree`
    one branch up already refuses that case when the stems are the head's own.

    ⚠️⚠️ IT IS NOT IN `INFER`, AND THAT IS NOT A PREFERENCE. Borrowing a
    neighbour's reading is BEST rather than FORCED, so the fourth stage is
    where the claim belongs -- but `Q.STEM_DIRECTION` is ORDER 17 and its only
    two consumers, `Q.EVENT` (21) and `Q.VOICES` (22), read it inside
    ADJUDICATE. INFER runs after all of ADJUDICATE, so a rule there would
    write a verdict **after both readers had already looked**, and reach
    nothing at all. The stage boundary is honoured by the REASON instead:
    `beam_mate` is a different word from `stem_projection`, so a consumer or
    a cleanup count can separate what was read from what was borrowed.

    Returns `(direction, cited row ids, detail)` or None.
    """
    beams = [b for b in _live_beam_rows(ev, cell, ev.rows(Q.BEAM_STROKE, scope=Scope.SELF_AND_ANCESTORS,
                                                          subject=cell)) if _xywh(b) is not None]
    on = [b for b in beams if _on_beam(head_box, _xywh(b))]
    if not on:
        return None

    heads = _heads_in(ev, cell)
    votes, cited, mates = set(), [], 0
    for b in on:
        bbox = _xywh(b)
        for h in heads:
            other = _xywh_head(h.value)
            if other == head_box or not _on_beam(other, bbox):
                continue
            its = _stems_on(other, stems)
            if not its:
                continue
            answers = {_project(s, heads, other) for s in its}
            if len(answers) != 1:
                # ⚠️ A MATE THAT CANNOT ANSWER FOR ITSELF IS NOT A WITNESS.
                # It is the `stems_disagree` case, and letting it vote would
                # launder an ambiguity into a corroboration.
                continue
            votes |= answers
            cited.extend([b.id, h.id] + [s.id for s in its])
            mates += 1
    if mates == 0 or len(votes) != 1:
        return None
    return (votes.pop(), sorted(set(cited)),
            {"beams_on": len(on), "mates": mates,
             # ⚠️ WRITTEN EVEN WHEN THE TIER DOES NOT FIRE'S SIBLING CASE
             # WOULD BE ZERO: a reader must be able to tell "one mate agreed"
             # from "many did", because the first is not corroboration.
             "unanimous": True})


def owned_by_another_staff(ev: Evidence, sub) -> bool:
    """ROADMAP 2.306 r3 (flag `OMR_PAGE_STEMS`, default OFF): this head is a copy whose owner is ANOTHER staff -- the `Q.GLYPH_OWNER` verdict EXPORT already
    honours (`is_relocated_copy`, the same test that drops the copy from the file). One owner per head; the ledger lines name the owner (2.216 B). Such a
    head takes no part in THIS staff's chord or voice split: its stem direction is not read by the divisi guard (`adjudicate_event`) or the voice
    streams (`adjudicate_voices`). With the flag off: False (today's behaviour).

    ROADMAP 2.687 round 4 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`, default ON): the same never rides move 2. There every head on a page stem has its
    stem, and so a direction, read from the stem's ink -- a head of the staff below standing in this staff's bar on its ledger lines included
    (Litolff p1 Flutes 40/41: the oboe's head, its stem down, split the flutes' bar into two voices and the second flute's whole rest was not
    sized to the bar)."""
    from .. import page_stems as _PS
    from .. import note_stems as _NST
    if not (_PS.enabled() or _NST.join_enabled()):
        return False
    v = ev.verdict(Q.GLYPH_OWNER, subject=sub)
    if v is None or v.outcome != "decided":
        return False
    return bool(is_relocated_copy(sub, v.value))


def no_value_without_a_stem(page_own: Any, base: float, flag_levels: int, levels: int) -> bool:
    """ROADMAP 2.306 r18 (flag `OMR_PAGE_STEMS`; CLAUDE §4, rule 8): True where a head has NO value of its own -- the page read it and joined it
    to no stem (`page_own_stems` returned []), it is not a whole note (base < 4), and no flag or beam was read on it. Flag off (`page_own` None)
    or a page join: False (unchanged). Pure."""
    return page_own == [] and float(base) < 4.0 and not flag_levels and not levels


def page_own_stems(ev: Evidence, stems):
    """ROADMAP 2.306 (flag `OMR_PAGE_STEMS`, default OFF): this head's own stem rows as the page read them -- the `Q.STEM` row the head's `Q.PAGE_STEM`
    names (the page map's vertical at its engraving side) and every row of the cell that is the same physical stem; `[]` where the page abstained (the
    cell join is retired: no stem the page cannot name); None (flag off, no page reading: the cell's own box-overlap join then stands)."""
    from .. import page_stems as _PS
    if not _PS.enabled():
        return None
    rows = ev.rows(Q.PAGE_STEM)
    pv = _PS.voice_rows(rows)
    if pv is not None:
        # ROADMAP 2.306 two-voice piece: the page filed both stems of a head shared by two voices -- both are its own stems (each voice is
        # counted on its own, `page_voice_stems`)
        from .stem_value import page_voice_stems
        vs = page_voice_stems({"page_voices": {d: r.value for d, r in pv.items()}}, stems)
        return None if vs is None else vs["up"] + [s for s in vs["down"] if s not in vs["up"]]
    if not rows or rows[-1].value is None:
        # ROADMAP 2.306 RETIRE: where the page read this head and named no stem, the cell's box-overlap join no longer answers -- the head has no
        # stem it can stand on (a unison of two voices, and a head the page could not hand to a cell, keep the cell join)
        ab = ev.refusals(Q.PAGE_STEM)
        if ab and str((ab[-1].detail or {}).get("how") or "") != "two_voices" and (ab[-1].detail or {}).get("note") != "no_cell":
            return []
        return None
    named = [s for s in stems if s.id == rows[-1].value]
    if not named:
        return None
    from .stem_value import _same_stem_row, _xywh as _sv_xywh
    b = _sv_xywh(named[0].value)
    return [s for s in stems if s is named[0] or (b is not None and _sv_xywh(s.value) is not None and _same_stem_row(b, _sv_xywh(s.value)))]


def _stems_on(head_box, stems):
    """Every stem whose box overlaps this notehead's.

    ⚠️ THE SAME ATTACHMENT TEST `_stem_joined` USES, and imported from beside
    it rather than re-derived: box overlap with NO tolerance, because the
    populations separate with nothing between them (819 heads take exactly one
    stem; where none overlaps the nearest is 94 px away but for three pairs at
    1-2 px).
    """
    from ..geometry import stem_touches_head
    return [s for s in stems if _xywh(s) and stem_touches_head(_xywh(s), head_box)]


@decision(
    quantity=Q.STEM_DIRECTION,
    composed_from=(Q.STEM, Q.GLYPH_BOX, Q.BEAM_STROKE, Q.STROKE, Q.STROKE_OWNER),
    scope=Kind.GLYPH,
    # ⚠️ `Q.NOTEHEAD_CLASS` is the DOMAIN, not a `wants`. A declaration the
    # body never reads records nothing -- `Evidence` fills `missing`/`declined`
    # only for quantities actually queried -- so it cannot be told from one
    # that is read and always present. `inventory --check` fails on it.
    wants=(Q.STEM, Q.GLYPH_BOX, Q.BEAM_STROKE, Q.STROKE, Q.STROKE_OWNER, Q.PAGE_STEM,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,             # 2.386 r7 (`OMR_STEM_GROUP_BY_INK` on only): a box already refused as a head joins no stem's group
           Q.NOTE_STEM_AT, Q.NOTE_STEM),             # 2.687 round 4 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`, default ON): the head's page stem and its free end
    subjects_from=Q.NOTEHEAD_CLASS,
    reasons=("stem_projection", "beam_mate", "no_stem", "stems_disagree",
             "no_evidence", "stem_readers_disagree", "page_stem", "stem_ends_in_its_heads", "stem_has_no_head",
             "note_stem_free_end", "two_stems_in_one_line", "note_stem_has_no_free_end", "no_one_note_stem", "every_upright_at_the_head_runs_one_way"),
    mode=Mode.ADDITIVE,
)
def adjudicate_stem_direction(ev: Evidence) -> Ruling:
    """Which way this notehead's stem points.

    ⚠️ DIRECTION BELONGS TO THE STEM AND IS DECIDED FROM THE WHOLE GROUP ON
    IT. A double stop is two heads on ONE physical stem, so the direction is
    computed once from every head that stem carries and handed to each of
    them. Deciding it head-by-head against the stem's midpoint is the
    documented regression: for any interval wider than the stem is long the
    same stem comes out above the lower head and below the upper one, the two
    members disagree, `group_chords_in_measure`'s divisi guard refuses to
    merge them, and one chord exports as two voices one note each. Thirds were
    unaffected, which is what made it look intermittent.

    ⚠️ IT WAS GATHERED AND READ BY NOTHING FOR THE DIRECTION. `Q.STEM` has
    carried 916 rows on a three-page fixture since the CV rung was wired, and
    `gather_coverage` reported `stem_direction` in `NO_VOCABULARY` -- derivable
    from a row already on the record and undeclared. It is what the divisi
    guard runs on, so while it was undeclared that guard was inert in
    `export._events` and `adjudicate_event` said so in its own docstring.

    ⚠️ TWO DIFFERENT SILENCES, AND THEY MUST NOT COLLAPSE. `no_stem` means the
    CV rung read no stem meeting this head -- a whole note has none, and on a
    scan a stem is often simply missed -- while `stems_disagree` means two
    stems meet it and point opposite ways, which is ink we cannot read. The
    first is ordinary; the second is a warning.

    ⚠️ NO CONSTANT, and the attachment test it borrows has none either: the
    populations separate with nothing between them, so a tolerance would be
    decoration.
    """
    box = ev.rows(Q.GLYPH_BOX)
    head_box = _xywh_head(box[-1].value) if box else None
    if head_box is None:
        return Ruling.abstain("no_evidence")

    cell = ev.subject.at(Kind.CELL)
    if _NST.join_enabled():
        # ROADMAP 2.687 round 4, change 2 (`OMR_HEAD_STEM_FROM_THE_NOTE_STEM`): THE DIRECTION IS THE PAGE STEM'S, READ ONCE FROM ITS INK, AND EVERY HEAD
        # ON THAT STEM TAKES IT -- the way its free end runs from the heads (up / down).  Never by a box ([4.10]); never a direction for a head whose
        # stem is only narrowed or that two stems touch (the page has no ONE stem for it); a stem with heads at both ends has no free end: abstain.
        got, pst = _page_stems(ev)
        if got is not None:
            if got.get("outcome") != "decided" or not pst:
                if got.get("outcome") == "abstained":
                    return Ruling.abstain("no_stem", used=(box[-1].id,), note_stems=got.get("reason"))
                way = _NST.way_beside_a_sign_leg(got)
                if way is not None:            # round 6: the sign's leg and the stem leave the head the same way, so the way follows whichever is the stem
                    return Ruling(value=way, reason="every_upright_at_the_head_runs_one_way", used=(box[-1].id,) + tuple(r.id for _j, r in pst if r is not None),
                                  detail={"note_stem": got["stems"][0].get("stem"), "set_aside": [a["note_stem"] for a in got["set_aside"]]})
                return Ruling.abstain("no_one_note_stem", used=(box[-1].id,), note_stems=got.get("reason"))
            j, prow = pst[0]
            free = ((prow.detail or {}).get("free") if prow is not None else None)
            two = _NST.way_of_two_stems_in_line((prow.detail or {}).get("heads") or (), ev.subject.to_key()) if free == "both" else None
            if two is not None:
                return Ruling(value=two, reason="two_stems_in_one_line", used=(box[-1].id, prow.id),
                              detail={"note_stem": j.get("stem"), "free": free, "side": j.get("side"), "by": j.get("by")})
            if free not in ("top", "bottom"):
                return Ruling.abstain("note_stem_has_no_free_end", used=(box[-1].id,) + ((prow.id,) if prow is not None else ()),
                                      note_stem=j.get("stem"))
            return Ruling(value="up" if free == "top" else "down", reason="note_stem_free_end", used=(box[-1].id, prow.id),
                          detail={"note_stem": j.get("stem"), "free": free, "side": j.get("side"), "by": j.get("by")})
    stems = ev.rows(Q.STEM, scope=Scope.SELF_AND_ANCESTORS, subject=cell)

    # ROADMAP 2.306 r5 (flag `OMR_PAGE_STEMS`): where the page read this head's stem, its direction IS the page's answer (the engraving side the
    # stroke stands at: up at the right, down at the left) -- one answer, read once; it is not worked out again from the cell's rows (r4: three
    # Litolff heads, `6/1/9/10/2`, `6/1/9/10/7`, `10/1/7/3/2`, came out the opposite way from the cell rows' projection).
    from .. import page_stems as _PS
    if _PS.enabled():
        _pr = ev.rows(Q.PAGE_STEM)
        if (_pr and _pr[-1].value is not None and (_pr[-1].detail or {}).get("direction") in ("up", "down")
                and _PS.voice_rows(_pr) is None):         # a head of two voices has no one direction: its two stems go on below, as before
            return Ruling(value=str(_pr[-1].detail["direction"]), reason="page_stem", used=(box[-1].id, _pr[-1].id),
                          detail={"page_stroke": _pr[-1].detail.get("page_stroke"), "page_how": _pr[-1].detail.get("how")})

    mine = _stems_on(head_box, stems)
    _page_own = page_own_stems(ev, stems)        # ROADMAP 2.306: the page's one reading of this head's stem, where it read one
    if _page_own is not None:
        mine = _page_own
    stem_info = None
    if stems_from_strokes_enabled():
        # ROADMAP 2.204: the head's stem from the stroke map set against the finder's; a disagreement the strokes cannot settle abstains.
        mine, stem_info = _head_stems(ev, cell, head_box, stems)
        if stem_info is not None and stem_info.get("disagree"):
            return Ruling.abstain("stem_readers_disagree", used=(box[-1].id,) + tuple(s.id for s in mine), n_stems=len(mine),
                                  answers=sorted(set(stem_info.get("directions") or ())), stems_from_strokes=stem_info)
    if not mine:
        # ⚠️⚠️ THE BEAM ROWS ARE ASKED FOR BEFORE THE HEADS, AND THE ORDER IS
        # MEASURED RATHER THAN TIDY. An earlier draft hoisted the whole-cell
        # glyph scan above this branch so both tiers could share it, and the
        # stem pass went from 80 s to minutes on four pages: `ev.rows` at
        # `SELF_AND_DESCENDANTS` walks the cell, and hoisting made all 793
        # STEMLESS heads pay for a scan they had never paid for. Asking the
        # beams first means only the heads that actually stand on one -- 245
        # of 793 here -- reach the scan at all.
        borrowed = _direction_from_a_beam_mate(ev, cell, head_box, stems)
        if borrowed is not None:
            value, cited, detail = borrowed
            return Ruling(value=value, reason="beam_mate",
                          used=(box[-1].id,) + tuple(cited), detail=detail)
        return Ruling.abstain("no_stem", used=(box[-1].id,))

    # Every notehead in this bar, so a stem's whole group can be found.
    heads = _heads_in(ev, cell)
    if _SGI.enabled():
        heads = _without_refused_heads(ev, heads, head_box)

    answers, used = set(), [box[-1].id]
    ink_group: Dict[str, Any] = {}
    _no_head_stems = 0
    for s in mine:
        _one: Dict[str, Any] = {}
        _a = _project(s, heads, head_box, ev=ev, cell=cell, note=_one)
        if _a == "" and _one.get("no_head_on_stem") and len(mine) > 1 and _SGI.keep_real_notes_enabled():
            # ROADMAP 2.409 (`OMR_SWITCH_BOUNDARIES_KEEP_REAL_NOTES`): a neighbour's stem that no head of THIS head's ink stands on tells this head
            # nothing; it neither answers nor cancels the answer of the head's own stem (never the head's only stem: see below)
            _no_head_stems += 1
            ink_group.setdefault("neighbour_stems_ignored", []).append(s.id)
            continue
        ink_group.update(_one)
        answers.add(_a)
        used.append(s.id)
    if _no_head_stems and not answers:
        answers.add("")
        ink_group["no_head_on_stem"] = True

    if stem_info is not None and len(answers) == 1 and stem_info.get("directions") and set(stem_info["directions"]) != answers:
        # the stroke reading (engraving side + which end stands in the head) and the stem's projection onto the heads it carries disagree
        return Ruling.abstain("stem_readers_disagree", used=tuple(used), n_stems=len(mine), answers=sorted(answers | set(stem_info["directions"])),
                              stems_from_strokes=stem_info)
    if "" in answers:
        # 2.386 (`OMR_STEM_DIRECTION_NEEDS_AN_OVERHANG`): the stem ends within its heads, so the boxes cannot say which way it runs (rule 8)
        return Ruling.abstain("stem_has_no_head" if ink_group.get("no_head_on_stem") else "stem_ends_in_its_heads", used=tuple(used), n_stems=len(mine), group_by_ink=ink_group)
    if len(answers) != 1:
        # ⚠️ ABSTAIN RATHER THAN VOTE. A head met by two stems pointing
        # opposite ways is exactly the divisi/double-stop ambiguity this
        # quantity exists to keep straight, and picking one would hand the
        # guard downstream a confident wrong answer -- worse than the unknown
        # it already tolerates (`_directions_conflict` never blocks a merge on
        # an unknown direction).
        return Ruling.abstain("stems_disagree", n_stems=len(mine),
                              answers=sorted(answers))

    return Ruling(value=answers.pop(), reason="stem_projection",
                  used=tuple(used),
                  detail={"n_stems": len(mine), "heads_on_stem": len(heads), **({"stems_from_strokes": stem_info} if stem_info else {}),
                          **({"group_by_ink": ink_group} if ink_group else {})})


# ─────────────────────────────────────────────────────────────────────────────
# A WHOLE REST WEARING A NOTEHEAD'S LABEL
#
# ⚠️ STAFF SPACES AND STAFF STEPS, NEVER PIXELS. The staves of one plate differ
# in spacing and the DPI differs between runs, so a pixel constant here would be
# a property of one render of one page.
#
# Every cut below is DERIVED from a population the rule never judges -- the
# document's own 395 correctly-detected `restWhole` glyphs on Beethoven 5 /
# Litolff `984073` pp.1-4 -- and is then SWEPT, because a constant read off the
# population it is about to judge is a constant fitted to it.
# (`benchmarks/omr-note-where-silence-2026-09/probe/sweep.py`.)
#
#   height  p05 0.46  p95 0.84 staff spaces   (a notehead's median is 1.31)
#   aspect  p05 1.63  p95 3.09                (a notehead's median is 1.14)

#: ⚠️ A NARROW PLATEAU, and saying so is the point. 0.80 and 0.84 fire on the
#: same 25 glyphs; 0.90 admits two more and 0.75 loses eight. The two it admits
#: were cropped and are ambiguous ink in bars that hold real notes, so the cut
#: is LOAD-BEARING rather than cosmetic -- which is an argument for keeping it
#: at the conservative edge, not for trusting it on a second document.
WHOLE_REST_INK_MAX_HEIGHT_SPACES = 0.84
#: ⚠️ Also narrow: 1.40 admits two more (both ambiguous), 1.80 loses two real
#: whole rests. There is no plateau here at all; it is the document's own p05.
WHOLE_REST_INK_MIN_ASPECT = 1.63
#: ⚠️ THE UPPER BOUND SITS IN A MEASURED EMPTY INTERVAL and costs nothing: the
#: widest of the 25 catches is 2.35 and the next thing a one-sided rule admitted
#: is a 5.49 sliver of line residue. Anywhere in 2.40-4.50 gives the identical
#: answer. It exists because that sliver is not a whole rest EITHER, and a
#: decision may only claim what it can support -- excluding it by description
#: rather than reaching the right outcome through a wrong one.
WHOLE_REST_INK_MAX_ASPECT = 3.09
#: Where a whole rest HANGS: under the fourth staff line from the bottom. With
#: the bottom line 0 and one step per half space its body spans step 6 down to
#: step 5, so its centre is 5.5. ⚠️ NOT TUNED -- it is the engraving convention,
#: and it is an obligation rather than a preference, which is what makes it
#: usable as a witness at all.
WHOLE_REST_STEP = 5.5
#: Where a HALF rest SITS: on the third line from the bottom, its body
#: standing in the space ABOVE it, so its centre is one half space -- one step
#: -- lower in this frame than the whole rest's.
#:
#: ⚠️ DERIVED FROM `WHOLE_REST_STEP`, NEVER TYPED. The two rests are the same
#: rectangle one line apart, and that is the whole content of the convention
#: (`docs/engraving-conventions.md`, *A whole rest HANGS under the 4th line; a
#: half rest SITS on the 3rd -- and they are the same shape*). Two independent
#: constants would be free to drift into a gap that is not one line, which is
#: the one number this rule stands on.
HALF_REST_STEP = WHOLE_REST_STEP - 1.0
#: How far BELOW its slot a whole rest's centre may stand and still be read as
#: a whole rest, in half steps. ⚠️⚠️ **MEASURED HERE, ROADMAP 2.12b-cal,
#: 2026-09-23** -- it replaces a nominal 0.5, which was half the gap between
#: the two slots and therefore a statement about the CONVENTION rather than
#: about these plates.
#:
#: The derivation, reproducible with one command
#: (`probe/rest_slot_calibration.py --all` then `--derive`):
#:
#:   * the print-confirmed whole-rest population -- every `restWhole` the
#:     bands do not contradict, standing inside its own staff, on all three
#:     acceptance records, plus the ten Sean adjudicated against the print --
#:     is **n = 3,259, p5 5.01, p50 5.41, p95 5.91, min 4.16, max 7.93**;
#:   * **Sean, 2026-09-23: ten of ten of the rows the nominal band called the
#:     other convention are WHOLE RESTS** (`out/print/ADJUDICATION-sean-
#:     2026-09-23-rests.json`), measured at steps **4.16 - 4.713** -- the
#:     bottom 0.3% of that population's own low tail;
#:   * so the tolerance is the distance from the slot to the LOWEST rest a
#:     human has confirmed off the print: 5.5 - 4.16 = 1.34, rounded out to
#:     **1.35** so that rest is inside the band rather than on its edge.
#:
#: ⚠️ THE POOLED p5/p95 IS NOT THE BAND, AND THE REASON IS THE WHOLE FINDING.
#: A ±(p95-p5)/2 band is ±0.45 -- the nominal 0.5 back again -- and it
#: contradicts ten of ten rests a musician read off the plate. The dispersion
#: of the BULK is not the extent of the POPULATION: on a scan the tail is the
#: thing being measured, because warp and multi-voice displacement move
#: individual rests and not the median.
#:
#: ⚠️ IT SITS BELOW THE PLATEAU, DELIBERATELY. The narrowed count is flat at
#: 68 rows for a tolerance of 1.60-1.90 (the measured density trough of the
#: `restWhole` population, steps 3.4-3.9); 1.35 lies under it, which is the
#: conservative side -- it NARROWS 24 rows a wider band would DECIDE, and a
#: narrowing loses nothing (EXPORT refuses to argmax one) while a decision on
#: ink no one has looked at is a default flipped on agreement with our own
#: reading (CLAUDE.md §2 rule 5).
REST_SLOT_TOLERANCE_WHOLE = 1.35
#: The same question for the HALF rest, ABOVE its slot -- and it is **NOT
#: MEASURED HERE**, which is why it is a second constant and not the first
#: one reused.
#:
#: ⚠️⚠️ THESE PLATES PRINT ALMOST NO HALF RESTS AND THERE IS NOTHING TO
#: MEASURE. Across all three acceptance records the detector says `restHalf`
#: **44 times against 3,918 `restWhole`** (1.1%), and **3 of those 44 stand
#: inside the staff they are filed on** -- 31 of Breitkopf's 35 sit at step
#: −7.4, which is the next staff down through the cell's pad. A tolerance
#: derived from three rows would be a number wearing a measurement's clothes.
#: So this stays at the convention's own midpoint, unchanged from 2.12b, and
#: says so. It is the number to revisit when a plate that prints half rests
#: is read.
REST_SLOT_TOLERANCE_HALF = 0.5
#: The two classes whose ROLE-half this rule reads, and the slot each claims.
#:
#: ⚠️ EXACTLY TWO, AND NOTHING ELSE IS TOUCHED. `restQuarter`, `restEighth`
#: and the rest of the table name a value by their SHAPE -- a quarter rest is
#: not a half rest one line away, it is a different glyph -- so no slot can
#: corroborate or contradict them and this rule must be silent about them.
#: A lone quarter rest does NOT mean the bar (CLAUDE.md §10), and widening
#: this map is how that fact would be lost.
_REST_SLOT_BY_CLASS = {"restwhole": WHOLE_REST_STEP,
                       "resthalf": HALF_REST_STEP}
#: ⚠️ THE TOLERANCE IS STAFF-LINE REGISTRATION ERROR, NOT ENGRAVING SLACK.
#: `Q.STAFF_LINES` models a staff as five ideal rows while a scanned staff tilts
#: and bows 8-17 page px across its width (CLAUDE.md, `OMR_CELL_LINE_TRACE`),
#: which on this plate is up to a whole step. Measured: the document's own
#: correctly-read whole rests spread over steps 2.5-5.9. Plateau 1.0-1.5.
WHOLE_REST_STEP_TOLERANCE = 1.0
#: How far along the staff the NEIGHBOUR witness looks, in bars. ⚠️ Deliberately
#: SHORT: a tacet part prints a whole rest in every bar, so a real one always
#: has a neighbour within a bar or two, while a long reach would let one distant
#: rest vouch for ink anywhere on the staff. 3, 4 and 8 all admit the same one
#: extra glyph, which on the crop is a blob beside a slur.
WHOLE_REST_NEIGHBOUR_BARS = 2
#: How closely the neighbour's height must agree, in staff steps. Plateau
#: 1.0-3.0; below 1.0 it loses a real catch. It can be loose precisely because
#: it is only ever the SECOND witness.
WHOLE_REST_NEIGHBOUR_STEPS = 1.5


def _staff_step(page_box, line_ys, spacing) -> Optional[float]:
    """This ink's centre as a STAFF STEP -- bottom line 0, one step per half
    space, up positive.

    ⚠️ EVERYTHING IS IN PAGE PIXELS. `Q.STAFF_LINES` and `Q.STAFF_SPACING` are
    filed in the page frame and `Q.GLYPH_BOX` carries `bbox_page_px` beside its
    CANONICAL box. Mixing the two is the fault `Q.ONSET_COLUMN` paid for: a
    canonical box is measured inside one cell rescaled so the staff span is
    constant, so it cannot be compared with a staff's own lines at all.
    """
    if not page_box or len(page_box) != 4 or not line_ys or not spacing:
        return None
    try:
        bottom = max(float(y) for y in line_ys)
        half = float(spacing) / 2.0
    except (TypeError, ValueError):
        return None
    if half <= 0:
        return None
    return (bottom - (float(page_box[1]) + float(page_box[3])) / 2.0) / half


def _rest_shaped(height_spaces: float, aspect: float) -> bool:
    """Is this ink the SIZE AND PROPORTION of a whole rest?"""
    return (height_spaces <= WHOLE_REST_INK_MAX_HEIGHT_SPACES
            and WHOLE_REST_INK_MIN_ASPECT <= aspect
            <= WHOLE_REST_INK_MAX_ASPECT)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.270 (flag `OMR_WHOLE_REST_FROM_INK` default ON since 2026-11-05). STAGED ADJUDICATE.
# CAUSE: `adjudicate_notehead_is_a_whole_rest` measures the DETECTOR'S BOX (height, aspect) and the slot, never the INK under it. Sean's 16
# refused marks (benchmarks/whole-rest-refusal-2026-11): the box of a stemmed quarter, three eighths, a clef fragment and a tremolo slash
# is as short as a rest's, because the detector boxes the head's interior; the page ink says 1.0-1.6 sp tall, hollow, or on a stem. The
# ink readers (`Q.HEAD_INK`, `Q.NOTEHEAD_STEM_CROSS_INK`, `Q.HEAD_STEM_REACH`) were on the record and nothing here read them.
# The evidence a whole rest has on the print: a filled bar about half a space tall, no stem. Anything taller, hollow, or on a stem is
# never decided one. (The stem test alone, Sean's fallback "add the stem rule" of 2026-11-05, had its own switch; he chose the whole ink read
# and the switch was removed 2026-12-25, ROADMAP 2.655 round 2. The stem test is part of the ink read.)
# ─────────────────────────────────────────────────────────────────────────────
WHOLE_REST_FROM_INK_ENV = "OMR_WHOLE_REST_FROM_INK"
#: Measured on Sean's 16 marks: the ink-trimmed height of his 8 whole rests is 0.44-0.83 sp; of the filled non-rests 1.02-1.59 sp (hollow
#: ones are vetoed by their fill). A cut-off is a measurement: two plates, 16 marks, a gap 0.83-1.02 is the whole of the evidence.
WHOLE_REST_INK_MAX_TRIMMED_HEIGHT_SP = 0.92
#: the least ink share on BOTH sides of a stem for the mark to be a slash across it, not a head beside it (gap 0.03-0.41 on 5 marks).
WHOLE_REST_STRADDLE_MIN_SHARE = 0.25
#: the narrowest ink a head or a whole rest can be (gap 0.62 -- the half sharp -- to 1.27 sp on Sean's marks).
WHOLE_REST_INK_MIN_WIDTH_SP = 0.9


def whole_rest_from_ink_enabled() -> bool:
    # default ON since 2026-11-05 (ROADMAP 2.270 landed): deny-list -- off only for 0/false/no/off
    return os.environ.get(WHOLE_REST_FROM_INK_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _whole_rest_ink_read(ev: Evidence) -> Tuple[Optional[str], Dict[str, Any]]:
    """What the INK says about a box the shape and slot call a whole rest: `(veto reason or None, detail)`. `detail["ink_read"]` is True
    only when the head's own ink was measured (height) and passed -- EXPORT converts only such a box; an unmeasured one stays refused."""
    info: Dict[str, Any] = {"ink_read": False}
    # ROADMAP 2.270 r1 (Sean's tile 12: "half of a sharp sign", a box freed from the rest verdict was written as a quarter): ink
    # narrower than a head is neither a rest nor a head. Real heads of Sean's 16 marks are 1.29-1.59 sp wide, rests 1.27+, the half sharp 0.62.
    _hi = _head_ink(ev)
    try:
        _w = float(_hi["extent_sp"][0]) if _hi else None
    except (TypeError, ValueError, IndexError, KeyError):
        _w = None
    if _w is not None and _w < WHOLE_REST_INK_MIN_WIDTH_SP:
        info["trimmed_width_sp"] = round(_w, 3)
        return "ink_not_head_shaped", info
    stem = None
    for r in ev.rows(Q.NOTEHEAD_STEM_CROSS_INK):
        stem = {"by": "stem_cross_ink", "value": r.value}
        d = r.detail or {}
        try:
            both = min(float(d.get("left_share")), float(d.get("right_share")))
        except (TypeError, ValueError):
            both = 0.0
        if both >= WHOLE_REST_STRADDLE_MIN_SHARE:
            # a head sits on ONE side of its stem (Sean's 5 stemmed marks: 0.00-0.03 on the other side); ink with 0.25+ on both is a
            # slash drawn across the stem (his tremolo slash: 0.41/0.59) -- not a rest, not a head
            info["stem"] = stem
            return "straddles_a_stem", info
    for r in (() if stems_from_strokes_enabled() else ev.rows(Q.HEAD_STEM_REACH)):
        if str(r.value).lower() in ("up", "down", "both"):
            stem = {"by": "head_stem_reach", "value": r.value}
    if stem is not None:
        info["stem"] = stem
        return "has_a_stem", info
    hi = _head_ink(ev)
    if hi is None:
        info["ink"] = "unmeasured"
        return None, info
    info["head_ink"] = hi.get("value")
    if hi.get("value") == "hollow":
        return "ink_is_hollow", info
    ext = hi.get("extent_sp")
    try:
        height = float(ext[1])
    except (TypeError, ValueError, IndexError):
        info["ink"] = "no_extent"
        return None, info
    info["trimmed_height_sp"] = round(height, 3)
    if height > WHOLE_REST_INK_MAX_TRIMMED_HEIGHT_SP:
        return "ink_is_head_tall", info
    info["ink_read"] = True
    return None, info


# ROADMAP 2.384 (flag `OMR_WHOLE_REST_HANGS_FROM_LOCAL_LINE`, default ON since 2026-12-02). STAGED ADJUDICATE.
# CAUSE (Sean 2026-12-02, tiles 1, 3, 19 of out/print/not-notes-2384: three whole rests, each refused and then written as a pitched quarter): the
# decision asks WHERE a whole rest hangs against one slot (under the 4th line, 5.5 +- 1) measured on the STAFF-WIDE lines (`_staff_step`), and how
# TALL the detector's box is (<= 0.84 sp). A whole rest DISPLACED to another line (a second voice: Litolff p6 hangs under the 2nd line from the
# bottom and under the bottom line; DECISIONS 2026-10-09 "a whole rest hanging off the bottom line") fails the slot; the same block beside a line
# whose thickness the box takes in (Litolff p8: box 0.89 sp, ink 0.44) fails the height. On Litolff p6 0/0/9/1 the staff-wide lines put the block
# 1.5 steps from where the bar's OWN lines at that x put it (0.94 against -0.6). What a whole rest IS is not a slot: it hangs from a line. 2.257 r2
# reads that for a detector restWhole (`_rest_hangs_from_own_line`, page-wide lines); here it is read for a notehead-boxed block on the cell's own
# grid (`Q.NOTEHEAD_STAFF_POSITION`: the box centre on the bar's own five lines; a position the reader moved to an ink or hole centre is NOT used).
WHOLE_REST_LOCAL_HANG_ENV = "OMR_WHOLE_REST_HANGS_FROM_LOCAL_LINE"
#: the five lines, as half-steps from the TOP line (the frame of `Q.NOTEHEAD_STAFF_POSITION`)
_FIVE_LINES = (0.0, 2.0, 4.0, 6.0, 8.0)
#: position-row detail keys that say the position is of the box's centre and nothing else
_PLAIN_POSITION_KEYS = {"residual", "rounded"}
#: the one page stroke in the box lies at least this far inside it (Sean's three rests 0.89-0.96; the beamed eighth 0.65 with its stem stroke beside it)
WHOLE_REST_ALONE_SHARE_MIN = 0.85


def whole_rest_local_hang_enabled() -> bool:
    return os.environ.get(WHOLE_REST_LOCAL_HANG_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _hangs_from_local_line(ev: Evidence, page_box, spacing: float) -> Tuple[bool, Dict[str, Any]]:
    """A flat block that HANGS from one of its own bar's five lines: its top edge on the line (within `WHOLE_REST_HANG_TOL_SP`), its bottom edge in the
    space below (further than that from every line), as wide as 2.257's rest window. Never a block whose two edges both stand on lines (a head in a
    space), never one with no local position, never one whose position was moved off the box centre."""
    # STANDS ALONE, by ink: the page strokes in the box are ONE stroke that lies (nearly) wholly inside it and no other stroke enters it. A stem, a beam, a
    # tie or a slash that touches the block is another stroke in the box; "no stem was found" is never the answer (the finders miss real stems:
    # Litolff p10 0/7/9/9 is a beamed eighth no `Q.HEAD_STEM_REACH` row names).
    srows = ev.rows(Q.GLYPH_STROKES)
    if not srows:
        return False, {"local_hang": "no_stroke_rows"}
    sv, sd = srows[-1].value, (srows[-1].detail or {})
    try:
        shares = [float(x) for x in sd.get("shares") or ()]
    except (TypeError, ValueError):
        shares = []
    if len(sv or ()) != 1 or not shares or shares[0] < WHOLE_REST_ALONE_SHARE_MIN or sd.get("partial"):
        return False, {"local_hang": "not_alone", "local_strokes": len(sv or ()), "local_partial": len(sd.get("partial") or ())}
    rows = ev.rows(Q.NOTEHEAD_STAFF_POSITION)
    if not rows:
        return False, {"local_hang": "no_local_position"}
    r = rows[-1]
    if set((r.detail or {}).keys()) - _PLAIN_POSITION_KEYS:
        return False, {"local_hang": "position_not_of_the_box_centre"}
    try:
        p = float(r.value)
        half_px = float(spacing) / 2.0
        h_px = float(page_box[3]) - float(page_box[1])
        w_sp = (float(page_box[2]) - float(page_box[0])) / float(spacing)
    except (TypeError, ValueError, ZeroDivisionError):
        return False, {"local_hang": "no_local_position"}
    if half_px <= 0 or h_px <= 0:
        return False, {"local_hang": "no_local_position"}
    top, bot = p - h_px / 2.0 / half_px, p + h_px / 2.0 / half_px
    dt = min(abs(top - ln) for ln in _FIVE_LINES) / 2.0          # staff spaces
    # the bottom edge is off EVERY line, ledger positions (any even half-step beyond the staff) included: a head in the space under or over the
    # staff has its two edges on a staff line and a ledger position, and is not a hanging block
    db = abs(bot - 2.0 * round(bot / 2.0)) / 2.0
    h_sp = h_px / float(spacing)
    ok = (WHOLE_REST_HANG_W_SP[0] <= w_sp <= WHOLE_REST_HANG_W_SP[1]
          and WHOLE_REST_HANG_H_SP[0] <= h_sp <= WHOLE_REST_HANG_H_SP[1]
          and dt <= WHOLE_REST_HANG_TOL_SP and db > WHOLE_REST_HANG_TOL_SP)
    return ok, {"local_hang": "hangs" if ok else "not_hanging", "local_top_edge_sp": round(dt, 3), "local_bottom_edge_sp": round(db, 3),
                "local_position": round(p, 3), "local_w_sp": round(w_sp, 2), "local_h_sp": round(h_sp, 2)}


@decision(
    quantity=Q.NOTEHEAD_IS_A_WHOLE_REST,
    composed_from=(Q.GLYPH_BOX, Q.STAFF_LINES, Q.STAFF_SPACING, Q.REST),
    scope=Kind.GLYPH,
    wants=(Q.GLYPH_BOX, Q.STAFF_LINES, Q.STAFF_SPACING, Q.REST,
           Q.HEAD_INK, Q.HEAD_STEM_REACH, Q.NOTEHEAD_STEM_CROSS_INK, Q.NOTEHEAD_STAFF_POSITION, Q.GLYPH_STROKES),
    subjects_from=Q.NOTEHEAD_CLASS,
    reasons=("shape_and_position_agree", "not_rest_shaped",
             "not_where_a_whole_rest_can_hang", "no_page_frame",
             "read_at_a_stem_end",
             "has_a_stem", "straddles_a_stem", "ink_not_head_shaped", "ink_is_hollow", "ink_is_head_tall",
             ABSTAIN.NO_STAFF_GEOMETRY),
    mode=Mode.ADDITIVE,
)
def adjudicate_notehead_is_a_whole_rest(ev: Evidence) -> Ruling:
    """Is this glyph the detector called a notehead actually a WHOLE REST?

    ⚠️⚠️ SEAN, 2026-09-11, reading the first cleanup artefact against the
    print: *"in bars where it should be just whole note rest in two four. It's
    showing an actual quarter note, not a quarter note rest."* On a bitonal
    1870 plate a whole rest is a small filled RECTANGLE hanging under a line
    and a notehead is a small filled OVAL, and the detector confuses them.

    ⚠️ THE MIRROR OF THIS IS ALREADY ON THE RECORD, which is what says the
    confusion runs both ways rather than being one page's bad luck: the arc
    work found a `restWhole` read at 0.56 in a bar of this same document where
    the print shows no whole rest at all.

    ⚠️ TWO WITNESSES, AND THE RULE IS THEIR AGREEMENT -- see
    `Q.NOTEHEAD_IS_A_WHOLE_REST` for the measurement that says neither is
    admissible alone (SHAPE alone 148 of 2,347, POSITION alone 310, together
    25, and all 25 hand-adjudicated against the print).

    ⚠️ POSITION IS ESTABLISHED TWO WAYS, and the second is not decoration.
    The absolute slot is measured against `Q.STAFF_LINES`, which models a staff
    as five ideal rows; a scanned staff tilts and bows, and this document's own
    correctly-read whole rests spread over steps 2.5-5.9 as a result. So a
    NEIGHBOURING BAR of the SAME STAFF holding a detected `restWhole` at nearly
    the same height counts as well -- a tacet part prints one in every bar, and
    a shared registration error cancels between two rows of one staff. It is
    what catches `P1 m85`, one of the instances Sean named, which the absolute
    slot misses at step 4.21.

    ⚠️ CONFIDENCE IS NOT A WITNESS, deliberately. The flagged glyphs do sit low
    (median 0.36 against 0.66 for noteheads generally) and CLAUDE.md records a
    confidence filter measured and REFUSED one family over, at 233 good dynamic
    letters lost to remove half of 35 bad ones. A tier that is a proxy for ink
    quality is not evidence about what a glyph IS.

    ⚠️ IT DOES NOT RECLASSIFY, and the stage boundary is the reason. What ink
    is on the page is a GATHER fact; this is ADJUDICATE answering *what does
    this ONE thing mean*. A `True` verdict is consumed by the exporter as a
    refusal to write a NOTE; nothing manufactures a `Q.REST` row, so the bar
    falls to the existing padded measure rest -- *we read nothing here*, which
    is weaker than *we read silence* and is the statement the record can
    support.

    ⚠️ FALSE IS A DECISION AND ITS REASON NAMES WHICH WITNESS REFUSED.
    *"the ink is not rest-shaped"* and *"it is rest-shaped but stands where no
    whole rest can hang"* are different facts about the page, and folding them
    together would hide that the second names the population a shape-only rule
    would have deleted.
    """
    box_rows = ev.rows(Q.GLYPH_BOX)
    # lane-stem-end-head round 2: a head the page ink alone read AT A STEM'S END (`OMR_STEM_END_HEAD_INK`) has a stem, and a rest never
    # has one (the 2.179 convention `rest_has_a_stem`); its box is the TRIMMED head (line rows out), which a black head welded into a line
    # leaves block-shaped. Litolff p9 (1734, 2385), Sean's real quarter, read as a whole rest this way.
    if box_rows:
        d0 = box_rows[-1].detail or {}
        # round 3: every box the flag filed at a stem end (agree / rerun_only / ink_only; OFF files no `ink_verdict`)
        if d0.get("source") == "stem_end_head" and d0.get("ink_verdict") in ("ink_only", "agree", "rerun_only"):
            return Ruling(value=False, reason="read_at_a_stem_end", used=(box_rows[-1].id,),
                          detail={"end": d0.get("end"), "read_from": d0.get("read_from")})
    page_box = None
    for r in box_rows:
        page_box = (r.detail or {}).get("bbox_page_px") or page_box
    if not page_box:
        # ⚠️ DECLINED, NOT DEFAULTED. `gather_detections` carries the page box
        # beside the canonical one and OMITS it rather than inventing one, and
        # the canonical frame cannot answer a question about a staff's lines.
        return Ruling.abstain("no_page_frame")

    staff = ev.subject.at(Kind.STAFF)
    lines = ev.rows(Q.STAFF_LINES, scope=Scope.SELF_AND_ANCESTORS, subject=staff)
    space = ev.rows(Q.STAFF_SPACING, scope=Scope.SELF_AND_ANCESTORS,
                    subject=staff)
    if not lines or not space:
        return Ruling.abstain(ABSTAIN.NO_STAFF_GEOMETRY)
    step = _staff_step(page_box, lines[-1].value, space[-1].value)
    if step is None:
        return Ruling.abstain(ABSTAIN.NO_STAFF_GEOMETRY)
    try:
        spacing = float(space[-1].value)
        w = (float(page_box[2]) - float(page_box[0])) / spacing
        h = (float(page_box[3]) - float(page_box[1])) / spacing
    except (TypeError, ValueError, ZeroDivisionError):
        return Ruling.abstain(ABSTAIN.NO_STAFF_GEOMETRY)
    if h <= 0:
        return Ruling.abstain(ABSTAIN.NO_STAFF_GEOMETRY)
    aspect = w / h

    used = [box_rows[-1].id, lines[-1].id, space[-1].id]
    detail: Dict[str, Any] = {"height_spaces": round(h, 3),
                              "aspect": round(aspect, 3),
                              "staff_step": round(step, 3)}

    local_hang = False
    if whole_rest_local_hang_enabled() and whole_rest_from_ink_enabled():
        # 2.384: needs the ink read below (a stem, a hollow head or a tall ink still veto), so it is never asked without it
        local_hang, _lh = _hangs_from_local_line(ev, page_box, spacing)
        detail.update(_lh)
    if not _rest_shaped(h, aspect) and not local_hang:
        return Ruling(value=False, reason="not_rest_shaped",
                      used=tuple(used), detail=detail)

    at_the_slot = abs(step - WHOLE_REST_STEP) <= WHOLE_REST_STEP_TOLERANCE
    neighbour = None
    if not at_the_slot and not local_hang:
        # ⚠️ THE SAME STAFF'S OTHER BARS, never another staff's. A staff two
        # rows down is a different part with its own registration error and
        # its own music, so its rests say nothing about this one.
        my_index = getattr(ev.subject.at(Kind.CELL), "cell", None)
        # ⚠️ THE NEIGHBOUR'S PAGE BOX IS ON ITS `Q.GLYPH_BOX` ROW, NOT ON ITS
        # `Q.REST` ROW. `gather_glyph_families` files the KIND of rest under
        # `Q.REST` and the geometry under `Q.GLYPH_BOX`, so reading
        # `detail.bbox_page_px` off the rest row finds nothing -- silently, and
        # the witness would simply never fire. A test caught it; no count
        # would have, because "no neighbour on this staff" and "the witness is
        # dead" are the same number.
        near = {r.subject for r in ev.rows(Q.REST,
                                           scope=Scope.SELF_AND_DESCENDANTS,
                                           subject=staff)
                if str(r.value).lower().startswith("restwhole")
                and my_index is not None
                and getattr(r.subject.at(Kind.CELL), "cell", None) is not None
                and abs(r.subject.at(Kind.CELL).cell - my_index)
                <= WHOLE_REST_NEIGHBOUR_BARS}
        for b in (ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                          subject=staff) if near else ()):
            if b.subject not in near:
                continue
            other_step = _staff_step((b.detail or {}).get("bbox_page_px"),
                                     lines[-1].value, space[-1].value)
            if (other_step is not None
                    and abs(other_step - step) <= WHOLE_REST_NEIGHBOUR_STEPS):
                neighbour = {"cell": b.subject.at(Kind.CELL).cell,
                             "staff_step": round(other_step, 3)}
                used.append(b.id)
                break

    if at_the_slot or neighbour is not None or local_hang:
        detail["witness"] = "slot" if at_the_slot else "neighbouring_bar" if neighbour is not None else "hangs_from_local_line"
        if neighbour is not None:
            detail["neighbour"] = neighbour
        if whole_rest_from_ink_enabled():
            veto, ink = _whole_rest_ink_read(ev)
            detail["ink"] = ink
            # literal reasons (not `reason=veto`) so the brakes vocabulary check can judge them statically
            if veto == "ink_not_head_shaped":
                return Ruling(value=False, reason="ink_not_head_shaped", used=tuple(used), detail=detail)
            if veto == "straddles_a_stem":
                return Ruling(value=False, reason="straddles_a_stem", used=tuple(used), detail=detail)
            if veto == "has_a_stem":
                return Ruling(value=False, reason="has_a_stem", used=tuple(used), detail=detail)
            if veto == "ink_is_hollow":
                return Ruling(value=False, reason="ink_is_hollow", used=tuple(used), detail=detail)
            if veto == "ink_is_head_tall":
                return Ruling(value=False, reason="ink_is_head_tall", used=tuple(used), detail=detail)
            if veto is not None:
                raise ValueError(f"_whole_rest_ink_read returned an undeclared veto {veto!r}")
        return Ruling(value=True, reason="shape_and_position_agree",
                      used=tuple(used), detail=detail)
    return Ruling(value=False, reason="not_where_a_whole_rest_can_hang",
                  used=tuple(used), detail=detail)


#: ROADMAP 2.27c, Sean 2026-09-29 answering `PLACEMENT-CONVENTIONS.md`'s
#: Rests row question 1: "displaced rests in multi-voice bars DO occur in
#: this orchestral corpus" (two players sharing a staff, e.g. Fl. 1/2) --
#: ESTABLISHED practice, a rest pushed above the staff's own MIDDLE LINE
#: belongs to the upper (stem-up) voice, one pushed below to the lower
#: (stem-down) voice. `_staff_step`'s own frame puts the middle line at
#: step 4.0 (bottom line 0, top line 8).
STAFF_MIDDLE_LINE_STEP = 4.0

#: CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: Sean's answer
#: confirms displaced rests occur and should be wired, not a numeric
#: threshold -- no crop was adjudicated this pass (2026-09-29's process
#: decision: conceptual wiring, no crop batches). Falsified by a print crop
#: where a rest this close to the middle line is centred (not
#: voice-displaced), or one further out that is not. Set well inside the
#: "outside its own staff" bound `_rest_slot` already reports (step < 0 or
#: > 8), so a genuinely displaced rest is never confused with cross-staff
#: bleed -- CLAUDE.md's own rule that a displaced rest stays on its OWN
#: staff, never read as the neighbour's.
REST_VOICE_DISPLACEMENT_MIN_STEPS = 1.5


def _rest_voice_side(ev: Evidence, glyph_indices: Sequence[int]
                     ) -> Optional[str]:
    """"upper" or "lower" where this rest sits DECISIVELY off the staff's
    own middle line; `None` where it is centred (the ordinary, undisplaced
    case) or its geometry could not be read.

    ⚠️ `_rest_slot` IS CALLED, NOT COPIED -- the same reader `Q.NOTEHEAD_IS_
    A_WHOLE_REST` and `adjudicate_duration`'s own rest branch measure a
    rest's position with, so a rest's vertical reading cannot drift between
    consumers. `ev.subject.at(Kind.STAFF)` inside it resolves to THIS bar's
    own staff regardless of which rest glyph's box is passed in, because
    every rest considered here shares one cell and therefore one staff.
    """
    for gi in glyph_indices:
        sub = Subject(Kind.GLYPH, page=ev.subject.page,
                      system=ev.subject.system, staff=ev.subject.staff,
                      cell=ev.subject.cell, glyph=gi)
        box_rows = ev.rows(Q.GLYPH_BOX, subject=sub)
        if not box_rows:
            continue
        step, _detail, _used = _rest_slot(ev, box_rows)
        if step is None:
            continue
        if step >= STAFF_MIDDLE_LINE_STEP + REST_VOICE_DISPLACEMENT_MIN_STEPS:
            return "upper"
        if step <= STAFF_MIDDLE_LINE_STEP - REST_VOICE_DISPLACEMENT_MIN_STEPS:
            return "lower"
    return None


def _event_page_x(ev: Evidence, cell: Subject, glyphs) -> Optional[float]:
    """The PAGE-frame x centre of an event's glyphs, or `None`.

    ⚠️ PAGE FRAME ONLY, NEVER THE CANONICAL x `Q.EVENT` SORTS BY. That frame
    is rescaled PER CELL (CLAUDE.md SS10; `Q.ONSET_COLUMN`'s own history), so
    comparing it to a tolerance measured in staff spaces would silently
    compare two different units -- the exact fault `Q.ONSET_COLUMN`'s own
    `_page_x_of` exists to avoid. `Q.GLYPH_BOX.detail.bbox_page_px` is that
    same field.
    """
    xs = []
    for g in glyphs:
        sub = Subject(Kind.GLYPH, page=cell.page, system=cell.system,
                      staff=cell.staff, cell=cell.cell, glyph=g)
        for r in ev.rows(Q.GLYPH_BOX, subject=sub):
            bp = (r.detail or {}).get("bbox_page_px")
            if bp:
                xs.append((float(bp[0]) + float(bp[2])) / 2.0)
                break
    return sum(xs) / len(xs) if xs else None


def _voices_overlap_in_time(ev: Evidence, up_events, down_events
                            ) -> Tuple[Optional[bool], Dict[str, Any]]:
    """RULE (1) of Sean's convention (2026-09-29): does some up-stem event
    share an onset with some down-stem event -- notes on the SAME BEAT with
    stems in different directions are ALWAYS two voices.

    Returns `(True, detail)` (a shared onset was found -- rule 1 decides two
    voices OUTRIGHT), `(False, detail)` (both directions have a page frame
    and NEITHER shares one -- rule 1 does not fire, fall through to rules 2
    and 3), or `(None, detail)` -- the record cannot say either way, which is
    ALSO "rule 1 does not fire": the caller falls through rather than
    guessing, and only abstains if rules 2 and 3 fail too.

    ⚠️ PREFERS `Q.ONSET_COLUMN` WHEN IT IS DECIDED FOR THIS BAR -- the
    system's own measured, corroborated column list -- and falls back to
    THIS STAFF'S OWN page x under the SAME tolerance
    (`ONSET_COLUMN_TOLERANCE_SPACES`) only where that decision has nothing
    for this cell. The fallback needs no cross-staff corroboration: two of
    ONE staff's own events at the same page x are simultaneous regardless of
    what any other staff read. Neither path restates a new number.
    """
    cell = ev.subject
    up_x = [x for x in (_event_page_x(ev, cell, e["_glyphs"])
                        for e in up_events) if x is not None]
    down_x = [x for x in (_event_page_x(ev, cell, e["_glyphs"])
                          for e in down_events) if x is not None]
    if not up_x or not down_x:
        return None, {"why": "no_page_frame",
                      "up_with_frame": len(up_x), "down_with_frame": len(down_x)}

    staff_subj = cell.at(Kind.STAFF)
    space = ev.rows(Q.STAFF_SPACING, scope=Scope.SELF_AND_ANCESTORS,
                    subject=staff_subj)
    sp = None
    if space:
        try:
            sp = float(space[-1].value)
        except (TypeError, ValueError):
            sp = None
    if not sp or sp <= 0:
        return None, {"why": "no_staff_spacing"}
    tol_px = sp * ONSET_COLUMN_TOLERANCE_SPACES

    system_subj = cell.at(Kind.SYSTEM)
    onset = ev.verdict(Q.ONSET_COLUMN, subject=system_subj)
    if (onset is not None and onset.outcome is Outcome.DECIDED
            and isinstance(onset.value, dict)):
        bar = next((b for b in onset.value.get("bars", ())
                   if b.get("measure") == cell.cell), None)
        cols = [c["x_page"] for c in bar.get("columns", ())] if bar else []
        if cols:
            def _nearest(x):
                best = min(cols, key=lambda c: abs(c - x))
                return best if abs(best - x) <= tol_px else None
            up_cols = {_nearest(x) for x in up_x} - {None}
            down_cols = {_nearest(x) for x in down_x} - {None}
            if up_cols and down_cols:
                return bool(up_cols & down_cols), {
                    "source": "onset_column",
                    "tolerance_spaces": ONSET_COLUMN_TOLERANCE_SPACES,
                    "up_columns": sorted(up_cols),
                    "down_columns": sorted(down_cols)}

    # Fallback: this staff's own page x, same tolerance, no cross-staff
    # corroboration needed.
    overlap = any(abs(u - d) <= tol_px for u in up_x for d in down_x)
    return overlap, {"source": "raw_page_x",
                     "tolerance_spaces": ONSET_COLUMN_TOLERANCE_SPACES,
                     "up_x": [round(x, 1) for x in up_x],
                     "down_x": [round(x, 1) for x in down_x]}


WIND_PLAYERS_KEEP_THEIR_LINES_ENV = "OMR_WIND_PLAYERS_KEEP_THEIR_LINES"
#: ROADMAP 2.572: `Q.VOICES`' reason where a beat holds one player's note and the other player's rest.
PLAYERS_APART_AT_A_REST = "players_apart_at_a_rest"


WIND_BARS_KEEP_TWO_LINES_ENV = "OMR_WIND_BARS_KEEP_TWO_LINES"


def wind_bars_keep_two_lines_enabled() -> bool:
    """ROADMAP 2.572 r2 form, `OMR_WIND_BARS_KEEP_TWO_LINES`, default ON from 2026-12-17 (0/false/no/off/empty turns it off); read in STAGED EXPORT only. A wind
    or brass bar ADJUDICATE decided is two players (`Q.VOICES` two voices) whose lines cannot be placed in time is written as TWO marked lines,
    never folded -- each note in the stream the record put it in (its stem's player), whether or not a printed rest names it. Built so its
    one known loss (Brahms p1 Flute 9) can be put to Sean; the unison ruling of 2026-12-16 is what it may overrule."""
    import os
    return os.environ.get(WIND_BARS_KEEP_TWO_LINES_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def wind_players_keep_their_lines_enabled() -> bool:
    """ROADMAP 2.572, `OMR_WIND_PLAYERS_KEEP_THEIR_LINES`, default ON from 2026-12-17 (0/false/no/off/empty turns it off). The one reader of the flag (ADJUDICATE
    `adjudicate_voices` and EXPORT both call it).

    ON A WOODWIND OR BRASS STAFF THAT CARRIES TWO PLAYERS, EACH PLAYER KEEPS THEIR OWN LINE. A note printed at a beat where the other player's
    rest is printed belongs to one player alone -- stem up the upper player, stem down the lower -- and the rest is the other's; each player's
    line is laid out in time on its own and adds up on its own; a bar whose two lines do not both add up is written as two lines and marked,
    never folded into one. OWNERS (page-facts): Sean 2026-12-14 (wind notes together are voices), 2026-11-14 (upper head the up stem, lower the
    down stem), 2026-12-15 (each voice adds up on its own). The boundary (Sean 2026-11-19): where ONE mark is printed at the beat it speaks for
    both players and nothing changes; here TWO are printed, a note and a rest (OURS: his 64 two-voice wind bars all write it so).
    NEVER: a string, timpani, harp or keyboard staff; a staff whose instrument is not known; a note whose stem direction was not read (it stays
    where today's rules put it and the bar is marked); a rest invented to fill a line."""
    return os.environ.get(WIND_PLAYERS_KEEP_THEIR_LINES_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _staff_family_of_the_bar(ev: Evidence) -> Dict[str, Any]:
    """ROADMAP 2.572: the family of the staff this bar stands on -- the staff's own decided `Q.INSTRUMENT`, else the part it continues (the
    same decided `Q.SLOT_INDEX` named on another staff of the document, with its `Q.CLEF`). The same reads and the same decision
    (`staff_family.decide`) as `stem_value._staff_family`, made here so the declaration and its reads stand in the one decision that wants them."""
    from .. import staff_family as SF
    staff = ev.subject.at(Kind.STAFF)
    name = SF._name_of(ev.verdict(Q.INSTRUMENT, subject=staff))
    if name:
        return SF.decide(name, None, None, ())
    slot = SF._int_value(ev.verdict(Q.SLOT_INDEX, subject=staff))
    clef = SF._str_value(ev.verdict(Q.CLEF, subject=staff))
    if slot is None:
        return SF.decide(None, clef, None, ())
    mates = []
    for sv in ev.verdicts(Q.SLOT_INDEX, scope=Scope.SELF_AND_DESCENDANTS, subject=ev.subject.at(Kind.DOCUMENT)):
        if sv.subject == staff or SF._int_value(sv) != slot:
            continue
        n = SF._name_of(ev.verdict(Q.INSTRUMENT, subject=sv.subject))
        if n:
            mates.append((sv.subject.to_key(), n, SF._str_value(ev.verdict(Q.CLEF, subject=sv.subject))))
    return SF.decide(None, clef, slot, mates)


def _players_apart_at_a_rest(ev: Evidence, events: List[Dict[str, Any]], fam: Dict[str, Any]
                             ) -> Tuple[Optional[Tuple[List[List[Dict[str, Any]]], Dict[int, str]]], Dict[str, Any]]:
    """ROADMAP 2.572 (`wind_players_keep_their_lines_enabled`). On a staff KNOWN to be woodwind or brass, a beat that holds a note whose stem
    direction was DECIDED and a rest is two players: the note is its stem's player (up the upper, down the lower) and the rest the other's.
    Returns `((streams, rest_sides), detail)` where such a beat exists -- every decided-up note and every note whose direction was not read in
    the first stream (where today's rule puts it), every decided-down note in the second, a rest standing at a note's beat in the OTHER
    player's stream only (`rest_sides`: glyph -> "upper"/"lower"), every other rest in both (the cover `split_events_into_voices` makes) --
    else `(None, detail)` saying how close it came. Reads only decided directions, the bar's decided events and the staff's known family;
    nothing is guessed, no rest is made."""
    from .. import staff_family as SF
    detail: Dict[str, Any] = {"family": fam.get("family")}
    if fam.get("family") not in (SF.WOODWIND, SF.BRASS):
        detail["why"] = "not_a_woodwind_or_brass_staff"
        return None, detail
    def real(e) -> bool:
        # a mark of THIS staff that is what it was boxed as: never a head refused as no notehead (a barline's ink, a beam piece), a rest
        # refused as no rest (Q.EVENT groups every box it saw). Ownership is NOT read: Q.VOICES never wants Q.GLYPH_OWNER (a displaced
        # rest stays on its own staff, `test_a_displaced_rest_never_moves_to_the_NEIGHBOUR_STAFF`)
        refusal = Q.NOTEHEAD_IS_NOT_A_NOTEHEAD if e["kind"] == "chord" else Q.REST_IS_NOT_A_REST
        for g in e["_glyphs"]:
            sub = Subject(Kind.GLYPH, page=ev.subject.page, system=ev.subject.system, staff=ev.subject.staff, cell=ev.subject.cell, glyph=g)
            r = ev.verdict(refusal, subject=sub)
            if r is not None and r.outcome is Outcome.DECIDED and r.value is True:
                return False
        return True

    notes = [e for e in events if e["kind"] == "chord" and real(e)]
    rests = [e for e in events if e["kind"] == "rest" and real(e)]
    decided = [e for e in notes if e["stem_direction"] in ("up", "down")]
    detail.update(notes_with_a_decided_direction=len(decided), notes=len(notes), rests=len(rests))
    if not decided or not rests:
        detail["why"] = "no_decided_direction" if not decided else "no_rest"
        return None, detail
    side_of: Dict[int, str] = {}
    at_rest: Dict[Any, int] = {}
    beats = []
    for r in rests:
        here = set()
        with_it = []
        for n in decided:
            same, _d = _voices_overlap_in_time(ev, [n], [r])
            if same:
                here.add(n["stem_direction"])
                with_it.append(n)
        if len(here) == 1:
            side_of[id(r)] = "lower" if here == {"up"} else "upper"
            beats.append({"rest": list(r["_glyphs"]), "note_stem": next(iter(here))})
            for n in with_it:
                for g in n["_glyphs"]:
                    at_rest[g] = 0 if n["stem_direction"] == "up" else 1
    detail["note_and_rest_beats"] = beats
    if not side_of:
        detail["why"] = "no_beat_holds_a_note_and_a_rest"
        return None, detail
    s0 = [e for e in events if (e["kind"] == "chord" and e["stem_direction"] != "down")
          or (e["kind"] == "rest" and side_of.get(id(e)) != "lower")]
    s1 = [e for e in events if (e["kind"] == "chord" and e["stem_direction"] == "down")
          or (e["kind"] == "rest" and side_of.get(id(e)) != "upper")]
    if not any(e["kind"] == "chord" for e in s0) and not any(e["kind"] == "chord" for e in s1):
        detail["why"] = "no_note"
        return None, detail
    sides = {g: side_of[id(e)] for e in rests if id(e) in side_of for g in e["_glyphs"]}
    return ([s0, s1], sides, at_rest), detail


#: A sum within this many quarter-notes of the meter's own length counts as
#: "the bar" -- floating rational arithmetic on dotted/tuplet beats, not a
#: musical tolerance. Microscopic tests are built with exact values, so this
#: only guards float accumulation error over a real bar's many events.
VOICE_SUM_EPSILON_QUARTERS = 1e-6


def _meter_in_force(ev: Evidence) -> Optional[Dict[str, Any]]:
    """The `Q.METER` segment covering this cell, or `None`.

    Read at the SYSTEM ancestor, DECIDED under ANY reason -- `voted` or
    `carried` are both *"the meter is in force"*, Sean's own phrase (2026-09-
    29). Resolved to the right segment with `meter_at` because a system may
    print a change mid-system (CLAUDE.md SS10); the top-level `numerator`/
    `denominator` on a MULTI-segment value describe only the FIRST segment
    and would silently misjudge a bar past the change.

    `None` where no meter is in force at all -- Sean: *"no meter -> abstain"*,
    the same discipline `consequences.size_measure_rest` and `export.
    _bar_holds_out` both already use.
    """
    cell = ev.subject
    system_subj = cell.at(Kind.SYSTEM)
    v = ev.verdict(Q.METER, subject=system_subj)
    if v is None or v.outcome is not Outcome.DECIDED:
        return None
    return meter_at(v.value, cell.cell)


def _meter_quarters(segment: Optional[Dict[str, Any]]) -> Optional[float]:
    if not segment:
        return None
    num, den = segment.get("numerator"), segment.get("denominator")
    if not num or not den:
        return None
    try:
        return float(num) * 4.0 / float(den)
    except (TypeError, ValueError, ZeroDivisionError):
        return None


def _sum_beats(ev: Evidence, cell: Subject, events) -> Optional[float]:
    """The sum, in QUARTER-NOTE beats, of these events' `Q.DURATION`
    verdicts -- ONE representative glyph per event (a chord's members share
    one physical duration by construction; a rest is its own event). `None`
    where any event's representative glyph has no DECIDED `Q.DURATION` --
    rule 8: a bar with an unread duration cannot be said to sum OR not to.

    ROADMAP 2.348 (b): a glyph `_glyph_left_the_bar` says left (a DECIDED not-a-note refusal; a refused box read as an eighth rest
    stays) takes no time here either -- the one decision `_bar_lengths_for` made in 2.346, under the same flag.
    """
    total = 0.0
    skip = bar_sum_skips_refused_enabled()
    for e in events:
        glyphs = sorted(e.get("_glyphs") or ())
        if not glyphs:
            continue
        if e.get("unison_beats") is not None:
            total += float(e["unison_beats"])       # ROADMAP 2.175: this voice's own stem value
            continue
        if skip:
            # ROADMAP 2.348 (b): the SAME decision as the meter's bar sum (`_bar_lengths_for`, 2.346, flag `OMR_BAR_SUM_SKIPS_REFUSED`):
            # a box already refused as not a note takes no time in its bar (`_glyph_left_the_bar`, a reinstated eighth rest stays).
            # An event whose every glyph left takes no time; otherwise its first glyph that is still IN the bar stands for it. An
            # undecided head is not "left", so it is still asked for below and the sum stays unknown.
            glyphs = [g for g in glyphs if not _glyph_left_the_bar(ev, cell, g, reinstated_stays=True)]
            if not glyphs:
                continue
        rep = glyphs[0]
        sub = Subject(Kind.GLYPH, page=cell.page, system=cell.system,
                      staff=cell.staff, cell=cell.cell, glyph=rep)
        d = ev.verdict(Q.DURATION, subject=sub)
        if d is None or d.outcome is not Outcome.DECIDED \
                or not isinstance(d.value, dict):
            return None
        beats = d.value.get("beats")
        if beats is None:
            return None
        total += float(beats)
    return total


def _sums_to(total: Optional[float], target: Optional[float]) -> bool:
    return (total is not None and target is not None
            and abs(total - target) <= VOICE_SUM_EPSILON_QUARTERS)


def _vertically_separated(ev: Evidence, cell: Subject, stream_a, stream_b
                          ) -> Tuple[Optional[bool], Dict[str, Any]]:
    """RULE (2)'s second test: are stream A and stream B in separate,
    non-overlapping bands on the staff -- EVERY note of one entirely above
    EVERY note of the other.

    ⚠️ THE RANGE TEST, NOT THE MEAN. Sean offered both ("every up-stem head
    higher than every down-stem head, or by mean position"); the range is
    the stricter of the two -- a mean can agree while individual heads
    interleave -- and 2.19/2.21's own history (a rung reading, a clef guess)
    is full of cases where an aggregate hid a real exception. `Q.NOTEHEAD_
    STAFF_POSITION` is the CLEF-FREE geometric measurement (staff steps from
    the top line) built for exactly this: a page fact, not a pitch.

    Rests carry no position and are skipped -- they are not evidence for or
    against separation, only for or against the SUM (`_sum_beats`). `None`
    where either stream has no positioned notehead to test at all.
    """
    def _range(stream):
        vals = []
        for e in stream:
            if e.get("kind") != "chord":
                continue
            for g in e.get("_glyphs") or ():
                sub = Subject(Kind.GLYPH, page=cell.page, system=cell.system,
                              staff=cell.staff, cell=cell.cell, glyph=g)
                for r in ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=sub):
                    try:
                        vals.append(float(r.value))
                    except (TypeError, ValueError):
                        pass
        return (min(vals), max(vals)) if vals else None

    ra, rb = _range(stream_a), _range(stream_b)
    if ra is None or rb is None:
        return None, {"why": "no_position"}
    separated = ra[1] < rb[0] or rb[1] < ra[0]
    return separated, {"a_range": [round(ra[0], 3), round(ra[1], 3)],
                       "b_range": [round(rb[0], 3), round(rb[1], 3)]}


#: ROADMAP 2.257 round 2 (flag OMR_WHOLE_REST_OWN_STAFF, default ON since 2026-11-03). Sean 2026-11-03, 2.257 tiles 1/2/6/9/10: a whole rest
#: hanging off the middle in a bar where the other voice has notes is "whole rest in second voice" (5/5); 2026-09-29: a rest
#: above the middle belongs to the upper voice, one below to the lower (`REST_VOICE_DISPLACEMENT_MIN_STEPS`).
#: CAUSE of the red bars: the stream split below needs an up-stem AND a down-stem note, so a bar whose notes all stand one
#: way is `one_voice` and the displaced rest is ADDED into it ("should hold 2, counted 6": 1 + 1 + a 4-quarter rest).
def _glyph_left_the_bar(ev: Evidence, cell: Subject, g: int, reinstated_stays: bool = False) -> bool:
    """A DECIDED refusal that EXPORT honours takes this box out of its bar: not a rest or not a notehead (two of the tests `consequences._left_the_bar` applies; the glyph-owner test is NOT read here: a displaced rest never reads the neighbour staff). The record's `Q.EVENT` still
    groups such a box (it reads `Q.REST` / `Q.NOTEHEAD_CLASS`, never the refusals), so a sum over events must ask."""
    sub = Subject(Kind.GLYPH, page=cell.page, system=cell.system, staff=cell.staff, cell=cell.cell, glyph=g)
    if reinstated_stays:
        # ROADMAP 2.346: a refused-narrow box ADJUDICATE read as an eighth rest on its own ink (2.80b) is IN its bar, as a rest
        # (`consequences._reinstated_rest`); the refusal that made it "not a head" does not take it out.
        er = ev.verdict(Q.NOTEHEAD_IS_AN_EIGHTH_REST, subject=sub)
        reinstated = er is not None and er.outcome is Outcome.DECIDED and er.value is True
    else:
        reinstated = False
    for q in (Q.REST_IS_NOT_A_REST, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD):
        if reinstated and q == Q.NOTEHEAD_IS_NOT_A_NOTEHEAD:
            continue
        v = ev.verdict(q, subject=sub)
        if v is not None and v.outcome is Outcome.DECIDED and v.value is True:
            return True
    return False


def _rest_contested_between_staves(ev: Evidence, sub: Subject, rests) -> bool:
    """ROADMAP 2.356: a rest box (`Q.REST`, in `rests`) that GATHER also measured against ANOTHER staff (a `Q.GLYPH_BAND_DISTANCE`
    row naming a staff other than its own) -- exactly the contest `consequences.reinstate_rest_between_staves` asks for before it
    may overturn the rest's `rest_outside_its_staff` refusal with the meter. Read off GATHER rows only: the refusal is never asked,
    so asking this puts nothing a meter-caused rule rewrites into the asker's basis."""
    if sub not in rests:
        return False
    own = sub.at(Kind.STAFF).to_key()
    return any(r.detail and r.detail.get("candidate") is not None and str(r.detail.get("candidate")) != own
               for r in ev.rows(Q.GLYPH_BAND_DISTANCE, subject=sub))


def _rest_own_voice_split(ev: Evidence, events):
    """`(streams, reason, detail)` when a DECISIVELY displaced, dotless whole rest is the only thing in its voice and the
    bar's OTHER live events fill the meter by themselves; else None (the bar stays one voice, exactly as before).

    Evidence, all of it: (1) the rest is a whole rest that is still IN the bar (`_glyph_left_the_bar`), its decided duration
    a dotless `restWhole`, and its ink stands at least `REST_VOICE_DISPLACEMENT_MIN_STEPS` off the middle line
    (`_rest_voice_side`, the reader the 2.27c placement uses); it is the ONLY such rest; (2) every other event still in the
    bar, summed alone, equals the meter in force; (3) no note's stem points the way the rest does (an upper rest wants the
    notes' stems down, a lower rest up). Nothing here chooses between two fits: where any of the three fails the answer
    is None."""
    cell = ev.subject
    cands = []
    for e in events:
        if e["kind"] != "rest" or not e["_glyphs"]:
            continue
        glyphs = sorted(e["_glyphs"])
        if any(_glyph_left_the_bar(ev, cell, g) for g in glyphs):
            continue
        d = ev.verdict(Q.DURATION, subject=Subject(
            Kind.GLYPH, page=cell.page, system=cell.system, staff=cell.staff, cell=cell.cell, glyph=glyphs[0]))
        if (d is None or d.outcome is not Outcome.DECIDED or not isinstance(d.value, dict)
                or str((d.detail or {}).get("rest")) != "restWhole" or d.value.get("dots")):
            continue
        side = _rest_voice_side(ev, glyphs)
        if not side and d.reason == "rest_hangs_from_own_line":
            # the default slot test REFUSED this rest (it lies below the whole-rest band, `_rest_slot_verdict`) and only the
            # hang test reads it: it is displaced BELOW its default position, whether or not it is 1.5 steps off the middle
            # line -- the lower voice's rest, which hangs from the middle line or below
            sub = Subject(Kind.GLYPH, page=cell.page, system=cell.system, staff=cell.staff, cell=cell.cell, glyph=glyphs[0])
            rows = ev.rows(Q.GLYPH_BOX, subject=sub)
            step = _rest_slot(ev, rows)[0] if rows else None
            if step is not None and step < WHOLE_REST_STEP - REST_SLOT_TOLERANCE_WHOLE:
                side = "lower"
        if side:
            cands.append((e, side, glyphs))
    if len(cands) != 1:
        return None
    rest, side, glyphs = cands[0]
    others = [e for e in events if e is not rest]
    live = [e for e in others if not all(_glyph_left_the_bar(ev, cell, g) for g in e["_glyphs"])]
    if not any(e["kind"] == "chord" for e in live):
        return None
    dirs = {e["stem_direction"] for e in live if e["kind"] == "chord"}
    if "up" in dirs and "down" in dirs:
        return None         # the notes are two voices themselves: a third stream is not this rule's to add
    if ("up" if side == "upper" else "down") in dirs:
        return None
    meter_segment = _meter_in_force(ev)
    target = _meter_quarters(meter_segment)
    live_sum = _sum_beats(ev, cell, live)
    if not _sums_to(live_sum, target):
        return None
    streams = [[rest], others] if side == "upper" else [others, [rest]]
    return streams, "one_voice_plus_displaced_whole_rest", {
        "rest_own_voice": {"glyphs": glyphs, "side": side, "meter": meter_segment, "target_quarters": target,
                           "others_quarters": live_sum}}


@decision(
    quantity=Q.VOICES,
    # ⚠️ 2.27c (displaced rests: `Q.STAFF_LINES` via `_rest_slot`) merged
    # with 2.21b (Sean's voice convention: onsets, meter, durations,
    # head positions).
    composed_from=(Q.STEM_DIRECTION, Q.EVENT, Q.GLYPH_BOX, Q.STAFF_LINES,
                   Q.STAFF_SPACING, Q.ONSET_COLUMN, Q.METER, Q.DURATION,
                   Q.NOTEHEAD_STAFF_POSITION, Q.REST_IS_NOT_A_REST, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.NOTEHEAD_IS_AN_EIGHTH_REST),
    scope=Kind.CELL,
    wants=(Q.STEM_DIRECTION, Q.EVENT, Q.GLYPH_BOX, Q.STAFF_LINES,
           Q.STAFF_SPACING, Q.ONSET_COLUMN, Q.METER, Q.DURATION,
           Q.NOTEHEAD_STAFF_POSITION, Q.REST_IS_NOT_A_REST, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
           Q.NOTEHEAD_IS_AN_EIGHTH_REST,      # ROADMAP 2.348 (b): `_sum_beats` keeps a reinstated eighth rest in its bar
           Q.INSTRUMENT, Q.SLOT_INDEX, Q.CLEF),   # ROADMAP 2.572: the staff's family (`_staff_family_of_the_bar`), flag on only
    reasons=("one_voice", "two_voices_same_beat", "one_voice_sums",
             "two_voices_separated_and_full", "no_voice_convention_fits",
             "nothing_to_split", "one_voice_plus_displaced_whole_rest",
             "players_apart_at_a_rest"),       # ROADMAP 2.572, flag OMR_WIND_PLAYERS_KEEP_THEIR_LINES only
    mode=Mode.ADDITIVE,
)
def adjudicate_voices(ev: Evidence) -> Ruling:
    """How many voice streams this bar holds, and which glyph is in each --
    Sean's convention, `docs/DECISIONS.md` 2026-09-29, answering
    `benchmarks/omr-voice-split-2026-09/QUESTION.md`'s 8 crops (all ONE
    voice): *"those crops would obviously be 1 voice because the measure
    math adds up to 1 measure."*

    Three rules, in this order, over the candidate `voicing.
    split_events_into_voices` would make from the up/down stem streams
    (CALLED, not restated -- the same arithmetic the exporter's `<backup>`
    depends on):

    1. **Same beat, opposite stems, is ALWAYS two voices** (`_voices_
       overlap_in_time`, unchanged from ROADMAP 2.21 -- some up-stem event
       and some down-stem event share an onset column). Decides outright.
    2. **One line whose durations sum to the METER IN FORCE is one voice**
       (*"the measure math adds up to 1 measure"*) -- tried next because it
       is the simpler, more committal claim: a bar that reads as ONE
       complete measure has no unexplained second voice to posit.
    3. **Two streams that are NOT lined up are still two voices where a
       human would recognise them another way: EACH stream on its own sums
       to a full measure AND the two sit in separate, vertically
       non-overlapping bands on the staff** (`_vertically_separated`) --
       *"two voices ... each line ... has a full measure of durations and
       the two are spaced apart on the staff, one above and one below."*

    Where none of the three fits -- no meter, an unread duration, sums that
    do not close, or two full streams that interleave in height (Sean's own
    positive control for "this is NOT two voices even though both sides are
    full") -- this ABSTAINS (`no_voice_convention_fits`, rule 8) rather than
    picking a side. `export._voice_split` already treats a non-decided
    `Q.VOICES` verdict as one stream, so nothing downstream is left without
    a fallback.

    ⚠️ ROADMAP 2.27c (a separate, concurrent lane) adds displaced-rest
    placement WITHIN an already-decided voice, in `export.py`. This decision
    is confined to the voice COUNT, upstream of that; no file overlap is
    expected, but both touch `voicing`-adjacent code and whichever lane
    lands second should re-read the other's FINDINGS.

    ⚠️ A COVER, NOT A PARTITION, once two voices ARE decided. A rest is in
    both streams and is written twice, so the exporter's note-accounting
    control has to know the duplicate is deliberate -- an equality that did
    not would raise `Unbalanced` for correct behaviour.

    ⚠️ IT NAMES GLYPHS AND NOT EVENTS. The exporter re-derives its own events
    from the detections it actually wrote, and a glyph key is the one address
    both sides agree on -- the same join `_place_articulations` and
    `_place_fermatas` use. It is also exactly the map `_paired_spans` wants:
    MusicXML pairs `<slur>` WITHIN a `<voice>`, and the staged exporter has
    been passing that test an EMPTY dict, so the rule was inert and
    indistinguishable from one that had run and found nothing.
    """
    grouping = ev.verdict(Q.EVENT)
    if grouping is None or grouping.outcome != "decided":
        # ⚠️ NOT "there are no voices" -- "nobody grouped this bar". The
        # exporter withholds a split rather than inventing one glyph per
        # stream, which is what building shim events out of glyph boxes here
        # would quietly have done.
        return Ruling.abstain("nothing_to_split",
                              event_outcome=(grouping.outcome if grouping
                                             else None))
    raw = (grouping.value or {}).get("events") or []
    owned_elsewhere = set((grouping.detail or {}).get("owned_by_another_staff") or ()) if grouping is not None else set()
    if not raw:
        return Ruling.abstain("nothing_to_split", n_events=0)

    # ⚠️ ONE SHIM PER RECORDED EVENT, carrying only what the legacy splitter
    # reads. The record has already decided which glyphs sound together;
    # re-clustering them here would be a second grouping rule nothing forces
    # to agree with the first.
    def _expand(unison):
        out = []
        for e in raw:
            # ⚠️ ROADMAP 2.175: a unison head's ONE event stands as TWO here, one per voice, each in the voice of its own
            # stem and carrying that stem's own value -- but only where the two voices then each sum to the same length.
            if unison and e.get("unison"):
                for voice in ("up", "down"):
                    out.append({**e, "voice": voice, "unison_beats": e["unison"].get(voice)})
            else:
                out.append(e)
        return out

    def _shim(seq):
        events, read = [], 0
        for e in seq:
            glyphs = list(e.get("glyphs") or ())
            kind = e.get("kind") or "chord"
            direction = None
            if e.get("voice"):
                direction = e["voice"]
                read += 1
            elif kind == "chord":
                # ⚠️ THE MAJORITY OVER THE CHORD, which is what
                # `group_chords_in_measure` puts on its own event. A chord whose
                # members genuinely disagree has already been SPLIT by the divisi
                # guard, so a disagreement surviving to here is one head whose
                # stem was missed, not two voices.
                votes = Counter()
                for g in glyphs:
                    sub = Subject(Kind.GLYPH, page=ev.subject.page,
                                  system=ev.subject.system,
                                  staff=ev.subject.staff, cell=ev.subject.cell,
                                  glyph=g)
                    if g in owned_elsewhere:
                        continue        # ROADMAP 2.306 r3: named by the event verdict (voices never reads the ownership contest itself)
                    d = ev.verdict(Q.STEM_DIRECTION, subject=sub)
                    if d is not None and d.outcome == "decided":
                        votes[d.value] += 1
                if votes:
                    direction = votes.most_common(1)[0][0]
                    read += 1
            events.append({"kind": kind, "x_position": float(e.get("x") or 0.0),
                           "stem_direction": direction, "_glyphs": glyphs,
                           **({"unison_beats": e["unison_beats"]} if e.get("unison_beats") is not None else {})})

        return events, read

    events, read = _shim(_expand(True))
    unison_declined = None
    if any(e.get("unison") for e in raw):
        two = _legacy_voicing.split_events_into_voices(events)
        sums = [_sum_beats(ev, ev.subject, st) for st in two] if len(two) == 2 else []
        if len(sums) == 2 and None not in sums and abs(sums[0] - sums[1]) <= VOICE_SUM_EPSILON_QUARTERS:
            pass
        else:
            unison_declined = "streams_unequal" if len(sums) == 2 and None not in sums else "stream_sum_unknown"
            events, read = _shim(_expand(False))

    rests = sorted(g for e in events if e["kind"] == "rest"
                   for g in e["_glyphs"])
    up_events = [e for e in events if e["kind"] == "chord"
                and e["stem_direction"] == "up"]
    down_events = [e for e in events if e["kind"] == "chord"
                  and e["stem_direction"] == "down"]

    own = _rest_own_voice_split(ev, events) if _whole_rest_own_staff_on() else None
    # ROADMAP 2.572 (`OMR_WIND_PLAYERS_KEEP_THEIR_LINES`, ON): on a woodwind or brass staff, a beat holding one player's note and the other
    # player's rest is two players -- also where the players never share a beat with opposite stems (rule 1 still decides where they do;
    # never a unison bar, 2.175's own).
    apart, apart_detail, at_rest = None, None, None
    if own is None and wind_players_keep_their_lines_enabled() and not any(e.get("unison") for e in raw):
        found, apart_detail = _players_apart_at_a_rest(ev, events, _staff_family_of_the_bar(ev))
        if found is not None:
            at_rest = found[2]
            if not (up_events and down_events and _voices_overlap_in_time(ev, up_events, down_events)[0]):
                apart = found
    rest_sides: Dict[Any, str] = {}
    if own is not None:
        streams, reason, rule_detail = own
    elif apart is not None:
        streams, rest_sides = apart[0], apart[1]
        reason, rule_detail = PLAYERS_APART_AT_A_REST, {"players_apart": apart_detail}
    elif not up_events or not down_events:
        # ⚠️ NO CANDIDATE TO GATE. `split_events_into_voices` would return
        # `[events]` here too (its own guard, restated nowhere) -- this is
        # the ordinary one-voice bar, not the convention question at all.
        streams, reason, rule_detail = [events], "one_voice", {}
    else:
        cell = ev.subject
        overlap, overlap_detail = _voices_overlap_in_time(ev, up_events,
                                                           down_events)
        rule_detail: Dict[str, Any] = {"rule_1_same_beat": overlap_detail}
        if overlap:
            # RULE (1): same beat, opposite stems -- ALWAYS two voices.
            streams = _legacy_voicing.split_events_into_voices(events)
            reason = "two_voices_same_beat"
        else:
            meter_segment = _meter_in_force(ev)
            target = _meter_quarters(meter_segment)
            rule_detail["meter"] = meter_segment
            if target is None:
                # No meter in force: rules (2)/(3) both need one to sum
                # against, and rule (1) already did not fire.
                return Ruling.abstain("no_voice_convention_fits",
                                      why="no_meter", **rule_detail,
                                      **({"players_apart": apart_detail} if apart_detail else {}))

            merged_sum = _sum_beats(ev, cell, events)
            rule_detail["merged_quarters"] = merged_sum
            rule_detail["target_quarters"] = target
            if _sums_to(merged_sum, target):
                # RULE (3): one line, and it sums to a full measure.
                streams, reason = [events], "one_voice_sums"
            else:
                # RULE (2): two streams NOT lined up, each its own full
                # measure, vertically separated.
                candidate = _legacy_voicing.split_events_into_voices(events)
                fits = False
                if len(candidate) == 2:
                    s0, s1 = candidate
                    sum0 = _sum_beats(ev, cell, s0)
                    sum1 = _sum_beats(ev, cell, s1)
                    rule_detail["stream_quarters"] = [sum0, sum1]
                    if _sums_to(sum0, target) and _sums_to(sum1, target):
                        sep, sep_detail = _vertically_separated(
                            ev, cell, s0, s1)
                        rule_detail["separation"] = sep_detail
                        fits = bool(sep)
                if fits:
                    streams = candidate
                    reason = "two_voices_separated_and_full"
                else:
                    return Ruling.abstain("no_voice_convention_fits",
                                          **rule_detail,
                                          **({"players_apart": apart_detail} if apart_detail else {}))

    # ⚠️ ROADMAP 2.27c: `split_events_into_voices` puts every rest in BOTH
    # streams unconditionally (its own docstring: "so each voice's bar can
    # sum"). Where exactly TWO streams exist and a rest's own ink sits
    # DECISIVELY off the staff's middle line, it is pulled OUT of the
    # stream it does not belong to -- the displaced rest joins ONE voice,
    # never both, and never the neighbour STAFF (this stays entirely within
    # `ev.subject`'s own cell; `Q.GLYPH_OWNER` is never read here). A
    # centred rest, or one whose geometry could not be read, is left exactly
    # as the legacy rule already had it.
    displaced: Dict[int, str] = {}
    if reason == "one_voice_plus_displaced_whole_rest":
        # the carve-out already placed the ONE rest in its own stream; 2.27c's pull would take a displaced eighth rest out of
        # the notes' stream
        for g in rule_detail["rest_own_voice"]["glyphs"]:
            displaced[g] = rule_detail["rest_own_voice"]["side"]
    elif reason == PLAYERS_APART_AT_A_REST:
        # 2.572: a rest standing at one player's note is already the other player's (one stream); the rest stay in both, as rule 1 leaves them
        displaced.update(rest_sides)
    elif len(streams) > 1:
        for e in events:
            if e["kind"] != "rest":
                continue
            side = _rest_voice_side(ev, e["_glyphs"])
            if side == "upper":
                streams[1] = [o for o in streams[1] if o is not e]
                for g in e["_glyphs"]:
                    displaced[g] = "upper"
            elif side == "lower":
                streams[0] = [o for o in streams[0] if o is not e]
                for g in e["_glyphs"]:
                    displaced[g] = "lower"
    voices = [sorted(g for e in s for g in e["_glyphs"]) for s in streams]
    n = len(voices)
    # ⚠️ A DISPLACED REST HAS LEFT THE COVER: it is now in exactly one of
    # `voices`, not both, so it is no longer named here -- a consumer
    # counting glyphs across `voices` would otherwise double it AND find it
    # in `rests_in_every_voice`, over-reporting the duplication this field
    # exists to declare.
    covering = sorted(g for g in rests if g not in displaced)
    return Ruling(
        value={"n_voices": n, "voices": voices,
               # ⚠️ NAMED, because a rest in EVERY stream is the one place this
               # value is not a partition and a consumer counting glyphs would
               # otherwise report a loss. Empty in the one-voice case, where
               # there is no duplication to declare.
               "rests_in_every_voice": covering if n > 1 else [],
               "rests_displaced_by_position": displaced,
               # ROADMAP 2.572 (flag on only): the notes whose player the PAGE names -- each stands at the other player's printed rest
               # (glyph -> 0 the upper player, 1 the lower); every other lone note is the players' unison where both are free (Sean 2026-12-16)
               **({"players_at_a_rest": {str(g): k for g, k in at_rest.items()}} if at_rest and n > 1 else {}),
               **({"rest_own_voice": rule_detail["rest_own_voice"]["glyphs"]}
                  if "rest_own_voice" in rule_detail else {})},
        reason=reason,
        used=(grouping.id,),
        detail={"n_events": len(events), "n_rests": len(rests),
                **({"unison_two_voices_declined": unison_declined} if unison_declined else {}),
                "directions_read": read, "n_rests_displaced": len(displaced),
                **rule_detail})
