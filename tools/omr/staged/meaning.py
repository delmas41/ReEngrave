"""What KIND of measurement is this, and may two rows of it be COMBINED?
— the sixth derived question.

    python3 -m tools.omr.staged.meaning            # the table
    python3 -m tools.omr.staged.meaning --json
    python3 -m tools.omr.staged.meaning --check    # non-zero on a HARD fault
                                                   # or a stale gap entry

⚠️⚠️ **WHY THIS IS NOT A SEVENTH COPY OF AN EXISTING TOOL.** Five derived
instruments stand, and each asks whether a value *arrives*:

  `gather_coverage`   is it OBSERVED at all?
  `inventory --check` is a `wants` entry actually READ?
  `wiring --check`    can a declared read REACH it (frame / detail / roundtrip)?
  `no_producer`       is a threaded PARAMETER ever supplied?
  `reach --check`     does ANYTHING read it?
  `capture --check`   per FAMILY: is shape recorded with a score, is a
                      staff-grid position recorded as its own scoreless row,
                      which raster answered, is the resolution right?

**None of them asks whether the consumer knows what the value MEANS.** A value
can arrive, be declared, be read, and still be combined with a value it is not
commensurable with. That failure passes every check above.

⚠️⚠️ **AND `wiring`'s FIRST QUESTION IS CALLED "FRAME" AND IS NOT ABOUT ONE.**
`wiring.py`'s FRAME question asks whether a declared input is read at a
`Scope` that can reach where it is FILED -- a SUBJECT-reach question. This
module is about the COORDINATE frame, `Observation.frame`. The two words
collide, and a reader who sees `wiring --check` green may reasonably conclude
that frames are checked. They are not, and were not: see section 2.

## THE MOTIVATING FAULT, and it is this repo's own

`Q.ONSET_COLUMN` (CLAUDE.md, *Cross-staff simultaneity*): a measure cell is
rescaled so the staff span is constant, so **two cells' canonical frames
coincide BY CONSTRUCTION** -- two staves agreeing at canonical x is not
evidence of anything. It reported **1,062 columns at 76.6% corroborated**, a
plausible aggregate over nothing, and what caught it was not a check but a
number that was too good (699 of 814 residuals EXACTLY zero). The repair was
to carry page pixels beside the canonical ones.

Section 3 is that fault stated derivably: a decision at `Kind.SYSTEM` reading
rows written in a `cell:*` frame is pooling across frames. **The repaired
`onset_column` is the ONE row of that table marked exempt, because it is the
one decision that reads a page-frame key** -- which is the closest thing to a
calibration a static check gets.

## THE THREE QUESTIONS, and what each can and cannot see

**1. MULTI-FRAME QUANTITY** — is one quantity written in more than one
coordinate frame? Then two of its rows are not comparable without asking, and
nothing asks. 4 of the written quantities are.

**2. A ROW'S OWN DETAIL DISAGREES WITH ITS `frame` FIELD** — nine quantities
are filed at `cell:*` and carry page-pixel geometry in `detail`. ⚠️ These are
**not nine bugs**: they are the `Q.ONSET_COLUMN` repair, deliberately. What it
costs is that the field cannot be used for comparability even though it looks
like it could. That is a finding about the RECORD's shape, not about any site.

**2b. A ROW'S VALUE IS IN A FRAME ITS `frame` FIELD DOES NOT NAME** — one:
`Q.CELL_BOX`, filed `cell:*` with `c.bbox_page_px` as its value. ⚠️⚠️ **IT IS
WHY SECTION 2 IS NOT ENOUGH, AND IT MAKES THE HEADLINE STRONGER.** It carries
no unit-declaring detail key and is written in only one frame, so sections 1
and 2 BOTH reported it clean. So the honest statement is not *"frame describes
the value"* -- it is that **`Observation.frame` names the frame of the CROP THE
READER WORKED IN, and not the frame of anything the row carries.**

**3. SCOPE COARSER THAN FRAME** — the arm above. The only arm here that would
have caught `Q.ONSET_COLUMN` before its repair.

## ⚠️ WHAT THIS CANNOT SEE, stated rather than implied

* **A SUBJECT-IDENTITY fault.** `Q.FLAG` and `Q.AUG_DOT` are gathered on the
  MARK's glyph and were read on the NOTEHEAD's -- both `Kind.GLYPH`, both
  `cell:*`, 134 and 157 rows reaching ZERO durations. Same Kind, same frame,
  different subject. Neither this module nor `wiring` sees it; what would is a
  check on *which* subject a quantity is filed on against the one the consumer
  asks about, WITHIN a Kind.
* **A UNIT error inside one value.** `gap_bridging_counts` was
  `(crossing objects) x (each object's width)`, and CLAUDE.md records that **no
  threshold could have worked**. One number, one frame, wrong composition. No
  static check reaches it.
* **TWO QUANTITIES THAT MEASURE THE SAME THING IN DIFFERENT FRAMES.**
  `Q.STAFF_SPACING` (page) and `Q.CELL_STAFF_SPACE` (cell) are one measurement
  in two frames. ⚠️ Measured: **no single function reads both today**, so there
  is nothing live to catch -- but a check would need a HUMAN to say the two are
  the same measurement, which is not derivable from either name.
* **PROVENANCE-as-evidence.** `Q.METER_TEMPLATE.raw` is a matched glyph and IS
  evidence; `rhythm._propagated_meter.raw` is SYNTHESISED and is not. Same key
  name, same unit, opposite standing. The distinction is a claim about where a
  value came from; `Observation.reader` carries it and no arm here weighs it.
* Anything about a metric's own semantics (musicdiff `wrong note` is not wrong
  pitch), which is outside the record entirely.

## ⚠️ IT REPORTS AND DOES NOT GATE BEHAVIOUR

`A-INK-4`: *a factor CONTRIBUTES, it does not decide.* Nothing here adds a
rule, a veto or a threshold to the pipeline. The accounted tier is an
INVENTORY with a reason per entry, never a suppression list, and a closed gap
must LEAVE it -- `--check` fails on an entry nothing reports any more.

⚠️ **`DERIVED_CHECK = True` IS LOAD-BEARING.** This module NAMES detail keys
(`bbox_page_px`, `band_offset_spaces`, ...) in order to audit them and consumes
none of them. `wiring`'s DETAIL question reports a key written and read by
nobody, and would count this module's mention as a read -- the exact hazard
`capture.py` hit and closed the same way. The marker is read from the AST so a
comment cannot opt a real consumer out.
"""
from __future__ import annotations

import argparse
import ast
import collections
import json
import pathlib
import sys
from typing import Dict, List, Set, Tuple

#: ⚠️ THIS MODULE IS A DERIVED CHECK, NOT A STAGE. It names detail keys to
#: audit them and reads none of them at run time. See the docstring.
DERIVED_CHECK = True

_HERE = pathlib.Path(__file__).resolve().parent
_OMR = _HERE.parent
_ROOT = _OMR.parent.parent


# ─────────────────────────────────────────────────────────────────────────────
# Declared tables — both GUARDED, so a new entry is a loud failure
# ─────────────────────────────────────────────────────────────────────────────

#: Frame token -> the `Kind` whose extent that frame is measured within.
#:
#: ⚠️ DECLARED, because there is no mechanical link from the string `"cell:0"`
#: to `Kind.CELL`. It is guarded: a frame token this module cannot place is a
#: HARD failure, never a skip. That is the `class_aliases.unaccounted()`
#: contract -- a wider vocabulary must be loud.
FRAME_EXTENT: Dict[str, str] = {
    "cell:*": "CELL",
    "bar_head:*": "CELL",
    "header_window": "STAFF",
    "system": "SYSTEM",
    "system_margin": "SYSTEM",
    "page": "PAGE",
    "dossier": "DOCUMENT",
    # ROADMAP 2.654 r2: the four frames gather.py has named since 2.13 and
    # 2.85 and this table never placed (red since a38183604, 2026-09-29).
    # Each extent is read from the code that cuts the crop.
    #
    # `gather_printed_bar_numbers`: ONE crop per system, cut from the page
    # directly above the system's topmost staff (`min(members, key=top_y)`),
    # a few staff spaces right of `Staff.x_start`; one row per SYSTEM
    # subject; the value is text, no coordinate.
    "bar_number_crop": "SYSTEM",
    # `gather_volta_brackets` -> `volta_bracket.find_brackets`: ONE band per
    # system above its top staff, from `x_start - 2 sp` to `x_end + 1 sp`;
    # the bracket's `x0`/`x1`/`y` are returned in PAGE pixels (`bx + x0`).
    "volta_band": "SYSTEM",
    # `gather_volta_numerals` -> `volta_bracket.numeral_crop_box`: a
    # page-pixel box under ONE bracket's left hook, inside that system's
    # band; filed on the SYSTEM subject with `bracket=k`; the value is text.
    # ⚠️ Finer than a system (one per bracket), but no Kind sits between
    # SYSTEM and STAFF, and the row carries no coordinate to pool.
    "volta_numeral_crop": "SYSTEM",
    # `gather_repeat_dots` -> `repeat_dots.find_pair`: a window bounded by
    # ONE staff's own lines (2nd to 4th, +-0.2 sp) beside one barline x of
    # one cell; the dots come back in PAGE pixels; filed on the SYSTEM with
    # `staff=` and `cell=` in detail; the value is the edge word.
    "repeat_dot_window": "STAFF",
}

#: Suffix -> the unit/frame the KEY NAME itself declares. Longest first, so
#: `_page_px` is not read as `_px`.
#:
#: ⚠️ A NAMING convention, not a type. It is trusted here only to report a
#: DISAGREEMENT between a row's `frame` field and its own detail keys, never
#: to assert what a key holds.
UNIT_SUFFIX: List[Tuple[str, str]] = [
    ("_page_px", "page/px"),
    ("_canonical", "canonical/px"),
    ("_page", "page/px"),
    ("_spaces", "staff-space"),
    ("_steps", "staff-step"),
    ("_px", "?/px"),
    ("_ql", "quarter-length"),
    ("_beats", "beat"),
    ("_fraction", "dimensionless"),
    ("_ratio", "dimensionless"),
    ("_frac", "dimensionless"),
]

#: Which row frames a declared unit is compatible with. A unit that makes no
#: frame claim (staff-space, staff-step, time, dimensionless) is absent on
#: purpose: those COMPOSE across frames, which is why the positional store
#: keys on staff steps.
#:
#: ⚠️ ROADMAP 2.654 r2: the four 2.13/2.85 crops are cut straight out of the
#: page with no rescale (`image[y0:y1, x0:x1]`, `numeral_crop_box`,
#: `find_brackets`'s `bx + x0`, `find_pair`'s window), so a page-pixel key on
#: their rows -- the crop's own `bbox_page_px` -- is in the frame the row
#: names, exactly as for `header_window` and `system_margin`.
FRAME_OF_UNIT: Dict[str, Set[str]] = {
    "page/px": {"page", "system", "header_window", "system_margin",
                "bar_number_crop", "volta_band", "volta_numeral_crop",
                "repeat_dot_window"},
    "canonical/px": {"cell:*", "bar_head:*"},
}

#: Detail keys that lift a row into the PAGE frame. A decision pooling
#: per-cell rows across cells is safe iff it reads one of these instead of the
#: row's own value.
PAGE_FRAME_KEYS = frozenset({
    "bbox_page_px", "x_center_page", "y_center_page",
    "staff_bottom_line_page", "x_page",
})


#: Accounted findings, each with its reason. An INVENTORY, never a
#: suppression list: `--check` passes with these recorded and FAILS on an
#: entry nothing reports any more.
#:
#: Keyed `"<decision>/<quantity>"` for section 3 and `"<quantity>"` for
#: sections 1 and 2.
KNOWN_GAPS: Dict[str, str] = {
    # ROADMAP 2.654 r2: `slot_index/clef_glyph`, `slot_index/clef_located`,
    # `clef/clef_glyph`, `clef/clef_located` and `clef/clef_position` LEFT
    # this list: bef49d18a (2.324) retired the readers that wrote those
    # quantities, so no site writes them and nothing reports them.

    # ── section 1: one quantity, several frames ──────────────────────────
    "direction_word": (
        "MULTI-FRAME BY REPAIR, and section 2 as well. The words are read by "
        "a CV rung that works in page pixels and filed per cell; CLAUDE.md "
        "records the marks carrying a PAGE x while the noteheads carry a "
        "CANONICAL one, and `_place_directions` therefore places a dynamic at "
        "the HEAD of its bar as a DECLARED simplification rather than against "
        "its nearest note. The frames are recorded; what is missing is any "
        "consumer that asks."),
    "dynamic_letter": (
        "MULTI-FRAME BY REPAIR. Same shape as `direction_word` and the same "
        "declared simplification in the exporter. ⚠️ CLAUDE.md measures the "
        "cost of the frame it is NOT read in: 24% of dynamic letters stand in "
        "the band of the staff ABOVE, because the letters go through "
        "per-measure cells while the hairpin reader works in page pixels per "
        "staff and is right BY CONSTRUCTION."),
    "wedge_box": (
        "MULTI-FRAME BY CONSTRUCTION, and the honest case: 46 of 47 rows are "
        "`cv_hairpins` carrying page pixels and 1 is a detector box in a cell "
        "frame. `adjudicate_wedge_anchor` abstains `no_page_frame` on exactly "
        "the box-less row, which is a consumer declining rather than "
        "guessing. REMOVE THIS ENTRY if the two readers are ever unified."),
    "meter_template_at_bar": (
        "MULTI-FRAME BY DESIGN: `OMR_METER_TEMPLATE_AT_BAR` reads the opening "
        "in a 16-space `header_window` and a mid-staff change in a 4-space "
        "`bar_head`, and CLAUDE.md measures WHY they cannot share one frame — "
        "the score is MONOTONE IN WINDOW WIDTH (968 rise, 0 fall), so a "
        "maximum over a subset is not comparable with a maximum over a "
        "superset. ⚠️ This is the one entry where the incommensurability is "
        "already MEASURED and written down."),

    # ── section 2: a row's detail disagrees with its own `frame` field ────
    # ⚠️ ALL TEN ARE ONE FINDING ABOUT THE RECORD, NOT TEN SITE BUGS. They
    #    are the `Q.ONSET_COLUMN` repair applied deliberately. Listed per
    #    quantity so that a quantity LOSING its page keys leaves the list.
    "glyph_box": (
        "ROW MIXES FRAMES BY REPAIR — the canonical case. CLAUDE.md: "
        "`gather_detections` had read `cell.bbox_page_px` all along and threw "
        "it away after converting one glyph; page pixels are carried beside "
        "the canonical box now, DECLINED rather than defaulted. The row's "
        "`frame` says `cell:*` and three of its detail keys are page pixels."),
    "arc_box": "ROW MIXES FRAMES BY REPAIR — `gather_glyph_families` was gathering in a frame that could not answer, so `arc_owner`'s declared input was present and could not answer its own cross-staff question. Page pixels added beside.",
    "articulation_mark": "ROW MIXES FRAMES BY REPAIR — same `gather_glyph_families` change as `arc_box`.",
    "fermata_mark": "ROW MIXES FRAMES BY REPAIR — same `gather_glyph_families` change as `arc_box`.",
    "ornament_mark": "ROW MIXES FRAMES BY REPAIR — same `gather_glyph_families` change as `arc_box`.",
    "rest": "ROW MIXES FRAMES BY REPAIR — same `gather_glyph_families` change as `arc_box`.",
    "ink": (
        "ROW MIXES FRAMES BY DESIGN — `Q.INK` carries the box in BOTH frames "
        "on purpose (`ink_bbox_canonical` AND `bbox_page_px`), because the "
        "p.62 alignment result had to be counted in page pixels: the printed "
        "meter's page x drifts 13.9 px (0.88 staff spaces) down the plate. "
        "PRODUCER ONLY; nothing reads either yet."),
    "vertical_run": (
        "ROW MIXES FRAMES BY DESIGN, AND THE PAGE HALF IS THE WHOLE REASON THE "
        "QUANTITY EXISTS -- `Q.INK`'s case one family over. The box is in the "
        "CELL's canonical frame (matching `Q.STEM`, which it is the "
        "pre-filter population of) and the endpoints are in PAGE PIXELS, "
        "because Sean's barline test -- *a barline's two ends sit ON the outer "
        "staff lines; a stem's do not* -- needs the run's ends and "
        "`Q.STAFF_LINES` in ONE coordinate system, and `Q.STAFF_LINES` is page "
        "px while every `Q.STEM` row is cell canonical with no page fields at "
        "all. The test was UNCOMPUTABLE before this row. ⚠️ A cell that cannot "
        "supply the page frame gets `frame_note` and NO page fields -- "
        "DECLINED, never defaulted. PRODUCER ONLY; nothing reads either "
        "frame yet."),

    # -- section 2b: a row's VALUE is in a frame its `frame` does not name -
    "value:cell_box": (
        "OPEN FINDING, and the one that FORCED section 2b to exist. "
        "`Q.CELL_BOX`'s value is `c.bbox_page_px` -- PAGE PIXELS -- filed at "
        "`frame=cell:*`. It carries no unit-declaring detail key, so section "
        "2 cannot see it, and it is written in only one frame, so section 1 "
        "cannot either: BOTH reported it clean. It makes the honest statement "
        "stronger than 'frame describes the value' -- **`Observation.frame` "
        "names the frame of the CROP THE READER WORKED IN, not the frame of "
        "anything the row carries.** The CONSUMER is correct: `export.build` "
        "compares an arc's page box against this page box, which is exactly "
        "why `Q.CELL_BOX` had to be a GATHER change rather than a derived "
        "edge. Nothing is broken; the FIELD is misleading. REMOVE THIS ENTRY "
        "the day the row says `page`."),

    # ── section 3: a decision pooling rows finer-framed than its scope ────
    "onset_column/glyph_box": (
        "⚠️⚠️ THE REPAIRED CASE, AND THIS CHECK'S ONLY CALIBRATION POINT. "
        "`adjudicate_onset_column` is the decision whose canonical-frame "
        "version reported 1,062 columns of nothing, and it is the ONE row of "
        "section 3 that reads a page-frame key (`x_page`) instead of the "
        "row's own canonical value. It is listed as ACCOUNTED rather than "
        "dropped so that the day someone removes that page-frame read, this "
        "entry goes STALE and `--check` says so. ⚠️ DO NOT DELETE: an exempt "
        "row that leaves the table is indistinguishable from a fault that "
        "was never flagged."),
    "meter/meter_glyph": (
        "⚠️ OPEN FINDING, and the one this check would rank first. "
        "`adjudicate_meter` runs at `Kind.SYSTEM` and votes over `cell:*` "
        "rows from every staff, with NO page-frame key — so the cross-staff "
        "agreement it counts is agreement in frames that coincide by "
        "construction. CLAUDE.md records the scan-side meter READING as the "
        "standing blocker (`9/8` read as `9/4` on 10 staves, five spurious "
        "`4/4`), and records separately that a cross-staff majority is not an "
        "independent umpire. This is a third route to the same place. NOT a "
        "claim that the vote is wrong: a meter IS printed at one x on every "
        "staff, so the frames may well agree — what is missing is that "
        "nothing checks."),
    "meter/meter_template": "OPEN — same shape as `meter/meter_glyph`: a SYSTEM-scope vote over per-STAFF `header_window` readings, no page-frame key.",
    "meter/meter_template_at_bar": "OPEN — same shape, and compounded by the measured window-width monotonicity recorded under `meter_template_at_bar` above.",
    "meter/rest": "OPEN — `_bar_lengths_for` pools `cell:*` rest rows at SYSTEM scope. ⚠️ Bar LENGTH is a `quarter-length`, a unit that makes no frame claim, so this row is likely benign; it is listed because the check cannot tell from the scope alone.",
    "clef/notehead_staff_position": "BENIGN BY UNIT — a staff STEP makes no frame claim and is exactly the quantity the positional store keys on BECAUSE it composes. Flagged on scope alone.",
    "key_signature/keysig_marker": "BENIGN BY STRUCTURE — a key signature stands in the header cell of its staff; same one-population argument as `clef/clef_glyph`. ⚠️ Also an inert `wants` (owned by `inventory --check`), so nothing reads it at all.",
    "part_partition/staff_ordinal": "BENIGN BY UNIT — an ORDINAL is not a coordinate; `system` frame vs DOCUMENT scope is a counting fact, not a geometric one. Flagged because the check reads the scope, not the unit.",
    "part_partition/system_staff_count": "BENIGN BY UNIT — a COUNT, as above.",
}


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.654 r2: the findings that reached this check after 2026-09-29 and
# were never entered (the module is in no shared check, so nothing ran it).
# Each is listed by its own key so that one that closes goes STALE alone;
# keys that share ONE cause share one reason, said once.
# ─────────────────────────────────────────────────────────────────────────────

#: Section 2 (and 1 / 2b for `claimed_area`): a reader that works on the PAGE
#: in page pixels files its row at `frame=frame_cell(k)` -- the word names
#: the BAR the row belongs to, and the geometry it carries is page pixels.
_FILED_BY_BAR = (
    "ROW MIXES FRAMES BY DESIGN -- the `Q.ONSET_COLUMN` repair's shape, "
    "from a page-wide CV reader (2.2xx-2.6xx): the row is filed at "
    "`frame=frame_cell(k)` because it BELONGS to bar k, and the geometry it "
    "carries is page pixels (`bbox_page_px`, `x_page`, `space_page_px`, "
    "...), cut from the page raster, not from the cell's rescaled crop. The "
    "`frame` field names the bar, not the frame of anything on the row. "
    "Nothing is known broken; the FIELD is misleading. REMOVE an entry the "
    "day its row says `page` or loses its page keys.")
KNOWN_GAPS.update({q: _FILED_BY_BAR for q in (
    "claimed_area", "value:claimed_area", "dot_staff_position",
    "empty_bar_rest_search", "head_ink", "head_oval", "key_change_group",
    "narrow_box_shape", "notehead_stem_cross_ink", "stroke",
    "unboxed_rest_shape")})
KNOWN_GAPS["cell_ink_pieces"] = (
    "ROW MIXES FRAMES BY DESIGN, consumer CHECKED (fault 3 of 2.654, red "
    "since 1629319d0, 2026-10-11). `gather` reads the pieces in the cell's "
    "upscaled crop and files them converted to PAGE pixels "
    "(`cell_box[0] + x / up`) with `staff_space_page_px = spacing / up`, at "
    "`frame=frame_cell(k)`. Its one reader, "
    "`consequences.unexplained_ink_witness`, compares the pieces only with "
    "`Q.GLYPH_BOX`'s `bbox_page_px` and `Q.DIRECTION_WORD`'s `bbox_page_px` "
    "and divides widths by `staff_space_page_px` -- page with page "
    "throughout -- so nothing is mixed; the FIELD says cell. Not a meaning "
    "this check can resolve: the row's `frame` IS `cell:*` and its detail IS "
    "page pixels, which is exactly section 2's question. REMOVE THIS ENTRY "
    "the day the row says `page`.")

#: Section 3, the EXEMPT rows: like `onset_column`, each reads a page-frame
#: key (`bbox_page_px` / `x_page`) to pool per-cell rows across cells.
_READS_PAGE_KEY = (
    "EXEMPT -- the decision reads a page-frame key (`bbox_page_px`, "
    "`x_page`) to compare rows from different cells, the `onset_column` "
    "repair; named with its commit in "
    "`test_the_exempt_decisions_are_the_four_that_read_a_page_frame_key`. "
    "⚠️ NOT CHECKED that THIS quantity is the one read through the page key: "
    "the arm sees the decision's source, not which row each key came from. "
    "Listed, never dropped, so that removing the page read turns it STALE.")
KNOWN_GAPS.update({k: _READS_PAGE_KEY for k in (
    "dynamic_anchor/dynamic_letter", "dynamic_anchor/glyph_box",
    "page_arc_binding/accidental_staff_position", "page_arc_binding/arc_box",
    "page_arc_binding/cell_box", "page_arc_binding/cell_staff_space",
    "page_arc_binding/claimed_area", "page_arc_binding/glyph_box",
    "page_arc_binding/notehead_staff_position",
    "page_arc_binding/notehead_staff_position_ink", "page_arc_binding/stem",
    "tremolo_binding/claimed_area", "tremolo_binding/glyph_box",
    # ROADMAP 2.672 (landing run 10): the page-wide held-chord tie decision compares heads of different cells by `bbox_page_px`
    "held_chord_tie/glyph_box", "held_chord_tie/notehead_staff_position",
    "held_chord_tie/notehead_staff_position_ink", "held_chord_tie/stroke")})

#: Section 3, the three key decisions (`adjudicators/header.py`).
_KEY_PER_STAFF = (
    "BENIGN BY STRUCTURE, CHECKED in `header.py`: every geometric read of "
    "`key_signature`, `system_key` and `part_key` goes through "
    "`_staff_reading(ev, subject)` with `subject=` ONE staff, the marker x's "
    "in that staff's header cell only (`_cell0_space`: `cell == 0`), and "
    "`clef_own_ink_right` converts the page-px clef claim into that cell's "
    "canonical frame (`key_slots._cell_frame`) before comparing. What "
    "crosses staves at SYSTEM / DOCUMENT scope is each staff's fifths COUNT, "
    "which makes no frame claim. Flagged on scope alone.")
KNOWN_GAPS.update({k: _KEY_PER_STAFF for k in (
    "key_signature/cell_staff_space", "key_signature/claimed_area",
    "key_signature/glyph_box",
    "system_key/cell_staff_space", "system_key/claimed_area",
    "system_key/glyph_box", "system_key/keysig_clef_fit",
    "system_key/keysig_marker", "system_key/keysig_run_position",
    "system_key/keysig_template_fit",
    "part_key/cell_staff_space", "part_key/claimed_area",
    "part_key/glyph_box", "part_key/keysig_clef_fit",
    "part_key/keysig_marker", "part_key/keysig_run_position",
    "part_key/keysig_template_fit")})
KNOWN_GAPS.update({
    "part_key/input_domain": "BENIGN BY UNIT -- `Q.INPUT_DOMAIN` is the raster's domain WORD (scan / engraved), filed per page; a word is not a coordinate.",
    "part_key/margin_label": "BENIGN BY UNIT -- read for the part's NAME (text); no coordinate of the label is compared across systems.",
    "part_key/movement_spans": "BENIGN BY UNIT -- the spans are system INDICES, filed on a page; an index is a counting fact, not a geometric one.",

    # meter (`rhythm.py`), the same shape as `meter/meter_glyph` above
    "meter/cell_staff_space": "OPEN -- same shape as `meter/meter_glyph`. ⚠️ Read per CELL (`subject=cell`, `SELF_AND_ANCESTORS`) to size that cell's own candidates, so this row itself pools nothing; listed because the check reads the scope, not the use.",
    "meter/glyph_box": "OPEN -- same shape as `meter/meter_glyph`. Candidates are read per cell (`subject=cell`); the SYSTEM vote over their meter values is the open question.",
    "meter/meter_cut_sign": "OPEN -- same shape as `meter/meter_template`: a SYSTEM-scope vote over per-STAFF `header_window` readings, no page-frame key.",
    "meter/meter_ocr": "OPEN -- same shape as `meter/meter_template`: the opening meter OCRed per staff in its `header_window`, voted at SYSTEM scope.",
    "meter/meter_ocr_at_bar": "OPEN -- same shape as `meter/meter_template_at_bar`: a mid-staff change read per staff in a `bar_head` window, voted at SYSTEM scope.",

    # movement_spans (`movement.py`), DOCUMENT scope over every page
    "movement_spans/staff_extent": (
        "⚠️ OPEN, AND THE ONE ROW IN THIS LIST WHERE THE POOLED THING IS A "
        "COORDINATE. `_top_staff_indent` takes each system's top staff's "
        "`Q.STAFF_EXTENT` left edge in PAGE pixels, and the baseline it is "
        "compared with is the MEDIAN over every system of the DOCUMENT -- "
        "page-pixel x's of different PAGES pooled at DOCUMENT scope "
        "(`_indent_fires`: `cur_x >= baseline_x * INDENT_RATIO`). Two pages "
        "of one scan usually share scale but not margin (recto / verso, "
        "crop), so the indent cue compares frames that do not coincide. NOT "
        "measured here how often it fires wrongly; a finding about the "
        "decision, for the loss ledger, not a change this check makes."),
    "movement_spans/direction_word": "BENIGN BY USE -- grouped per system (`_group_by_system`) and read as a CUE (is a tempo word printed over this system), not compared by position across systems.",
    "movement_spans/margin_label": "BENIGN BY USE -- read for the label's NAME per system (`_labels_that_name_an_instrument`), compared with the previous system's names, not by position.",
    "movement_spans/meter_glyph": "BENIGN BY USE -- read as a CUE per system after `meter_rows_outside_key_slots` tests each row against ITS OWN cell's `Q.CELL_STAFF_SPACE` (keyed by the row's subject) and its own staff's key slots.",
    "movement_spans/cell_staff_space": "BENIGN BY USE -- keyed by each cell's own subject and used only to size THAT cell's key slots for `meter_rows_outside_key_slots`.",
    "movement_spans/glyph_box": "BENIGN BY USE -- passed to `meter_rows_outside_key_slots` to find each staff's own key slots; NOT traced row by row here.",
    "movement_spans/claimed_area": "BENIGN BY USE -- the page-read clef's claim, passed to `meter_rows_outside_key_slots` so a staff's key window starts right of its own clef; NOT traced row by row here.",
    "movement_spans/movement_spans": "BENIGN BY UNIT -- the human-supplied spans rows are read only to stand aside (`human_spans_supplied`); system INDICES, no coordinate.",
    "movement_spans/staff_lines": "BENIGN BY USE -- read to COUNT the staves of each system (`n_staves`), no coordinate compared.",

    # one staff's own header, or one system's cells by index
    "clef/claimed_area": "BENIGN BY STRUCTURE -- `_pagewide_terms` reads THIS staff's page-wide clef HEADER reads (`clef_pagewide.header_reads`) for their KIND name; one staff prints one clef in one header, no second frame to pool against.",
    "slot_index/claimed_area": "BENIGN BY STRUCTURE -- reads the page-wide clef header reads of THIS staff (`subject=`) for their KIND name only, as `clef/claimed_area`.",
    "measure_partition/glyph_box": "BENIGN BY STRUCTURE, CHECKED: `_trailing_cell_signature_vote` tests each staff's trailing-cell boxes PER STAFF (its docstring: a box on one staff says nothing about another at the same cell INDEX) and counts staves; no coordinate crosses staves.",
    "endings/cell_box": "BENIGN BY VALUE FRAME, CHECKED: `adjudicate_endings` reads `Q.CELL_BOX`'s VALUE, which is PAGE pixels (`value:cell_box` above), and compares it with the bracket's page-pixel `x0`/`x1` -- page with page; the `cell:*` field is what is misleading.",
    "key_change/key_change_group": "BENIGN BY VALUE FRAME, CHECKED: the staves' groups are pooled by cell INDEX (`detail['cell']`) and counted; the one coordinate read, `value[0]`, is the group's PAGE-pixel left edge, so the staves of one page compare in one frame.",
    "repeat_barline/repeat_dots": "BENIGN BY STRUCTURE, CHECKED: the staves' dot pairs are pooled by (cell INDEX, edge) and counted; the only coordinate read is `barline_x` (page px) for the median it reports. ⚠️ Until 2.654 r2 the page-key arm counted this decision EXEMPT because its source names `\"x_page\"` -- a key it WRITES into its own ruling, not one it reads (`_page_keys_read`).",
})


# ─────────────────────────────────────────────────────────────────────────────
# Derivation
# ─────────────────────────────────────────────────────────────────────────────

def _q_by_attr() -> Dict[str, str]:
    from .record import Q
    return {k: v for k, v in vars(Q).items()
            if isinstance(v, str) and not k.startswith("_")}


def _files() -> List[pathlib.Path]:
    """Every non-test module under `tools/omr/`.

    ⚠️ The BENCHMARK tree is excluded on the rule `wiring` had to learn: a
    probe that NAMES a key in order to measure it is not a consumer of it,
    and committing one turned four live `Q.INK` gaps STALE.
    """
    out = []
    for p in sorted((_OMR).rglob("*.py")):
        if p.name.startswith("test_") or "tests" in p.parts:
            continue
        out.append(p)
    return out


def _accessors():
    from . import reach
    return reach._accessors()


def _frame_of(node: ast.AST, locals_: Dict[str, str] | None = None) -> str:
    """Canonicalise a `frame=` argument to a comparable token.

    A per-cell frame becomes `cell:*`: `cell:0` and `cell:7` are the same KIND
    of frame, and what matters for comparability is that a cell frame and a
    page frame are different kinds. ⚠️ That two DIFFERENT cells' canonical
    frames coincide by construction is a stronger statement, and is what
    section 3 is for.
    """
    consts = {"FRAME_PAGE": "page", "FRAME_SYSTEM": "system",
              "FRAME_HEADER_WINDOW": "header_window",
              "FRAME_MARGIN": "system_margin"}
    v = node
    if isinstance(v, ast.Constant) and isinstance(v.value, str):
        return "cell:*" if v.value.startswith("cell:") else v.value
    if isinstance(v, ast.Name):
        if v.id in consts:
            return consts[v.id]
        if locals_ and v.id in locals_:
            return locals_[v.id]
        return "<unresolved:%s>" % v.id
    if isinstance(v, ast.Attribute):
        return consts.get(v.attr, "<unresolved:%s>" % v.attr)
    if isinstance(v, ast.Call):
        f = v.func
        nm = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "?")
        if nm == "frame_cell":
            return "cell:*"
        if nm == "frame_bar_head":
            return "bar_head:*"
        return "<unresolved:call:%s>" % nm
    if isinstance(v, ast.BinOp):                      # "cell:%d" % c
        if (isinstance(v.left, ast.Constant)
                and str(v.left.value).startswith("cell:")):
            return "cell:*"
        return "<unresolved:binop>"
    if isinstance(v, ast.JoinedStr):                  # f"cell:{c}"
        head = next((x.value for x in v.values if isinstance(x, ast.Constant)),
                    "")
        return "cell:*" if str(head).startswith("cell:") else "<unresolved:f>"
    return "<unresolved:%s>" % type(v).__name__


def _local_frames(scope: ast.AST) -> Dict[str, str]:
    """`{name: frame token}` for `name = <frame expr>` inside one scope.

    ⚠️ NOT cosmetic. Every per-cell gather helper writes
    `frame = frame_cell(...)` once and then passes `frame=frame`, so a
    resolver that stops at the `Name` reports THIRTEEN quantities as
    unresolved and the multi-frame population reads far smaller than it is.
    """
    out: Dict[str, str] = {}
    for n in ast.walk(scope):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            t = n.targets[0]
            if isinstance(t, ast.Name):
                tok = _frame_of(n.value)
                if not tok.startswith("<unresolved"):
                    out[t.id] = tok
    return out


def _dict_kwargs(scope: ast.AST) -> Dict[str, Set[str]]:
    """`{var: keyword names}` ever put into a dict here — `dict(...)` AND
    `.update(...)`.

    ⚠️⚠️ THE `.update()` HALF IS NOT OPTIONAL AND THIS MODULE'S OWN FIRST RUN
    PROVES IT. `capture.py` documents `**common` bound to `dict(...)` as the
    trap that made the shipped `gather_coverage` report five families as
    having NO READER. The dominant spelling in `gather.py` is the other one --
    `box_detail.update(bbox_page_px=..., ...)` then `**box_detail` -- and
    resolving only `dict(...)` found 12 unit-declaring keys and **ZERO** frame
    disagreements: it reported the question clean by failing to ask it. The
    true figures are 54 and 29. Same anti-pattern, one spelling further on.
    """
    out: Dict[str, Set[str]] = collections.defaultdict(set)
    for n in ast.walk(scope):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            t = n.targets[0]
            if (isinstance(t, ast.Name) and isinstance(n.value, ast.Call)
                    and getattr(n.value.func, "id", None) == "dict"):
                out[t.id] |= {k.arg for k in n.value.keywords if k.arg}
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and n.func.attr == "update"
                and isinstance(n.func.value, ast.Name)):
            out[n.func.value.id] |= {k.arg for k in n.keywords if k.arg}
    return out


def _unpacked_frames(scope: ast.AST, locals_: Dict[str, str]) -> Dict[str, str]:
    """`{dict var: frame token}` for `var = dict(..., frame=...)`."""
    out: Dict[str, str] = {}
    for n in ast.walk(scope):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            t = n.targets[0]
            if (isinstance(t, ast.Name) and isinstance(n.value, ast.Call)
                    and getattr(n.value.func, "id", None) == "dict"):
                for kw in n.value.keywords:
                    if kw.arg == "frame":
                        out[t.id] = _frame_of(kw.value, locals_)
    return out


#: Tokens in a VALUE expression that betray a page-frame measurement.
#:
#: ⚠️⚠️ THIS ARM EXISTS BECAUSE `Q.CELL_BOX` PROVED SECTIONS 1 AND 2 BOTH
#: BLIND TO IT. That row is filed `frame="cell:*"` and its VALUE is
#: `c.bbox_page_px` -- page pixels. It carries no unit-declaring detail key,
#: so section 2 cannot see it, and it is written in one frame, so section 1
#: cannot either. Both reported it CLEAN. The honest statement is therefore
#: stronger than "frame describes the value": **`Observation.frame` names the
#: frame of the CROP the reader worked in, and not the frame of anything the
#: row carries.**
VALUE_PAGE_TOKENS = ("bbox_page_px", "_page_px", "x_center_page",
                     "y_center_page", "page_px")


def _page_valued_locals(scope: ast.AST) -> Set[str]:
    """Local names whose assignment expression is visibly a page measurement.

    ⚠️ NEEDED, and `Q.CELL_BOX` is why. Its value expression is
    `[float(v) for v in _cell_box]`, which contains no page token at all --
    the token is one line earlier, in
    `_cell_box = getattr(c, "bbox_page_px", None)`. Without this the arm
    reported ZERO, i.e. reported the question clean by failing to ask it.
    The same shape as `_local_frames` and `_dict_kwargs`: in this codebase a
    value is nearly always bound to a name before it is written.
    """
    out: Set[str] = set()
    for n in ast.walk(scope):
        if isinstance(n, ast.Assign) and len(n.targets) == 1:
            t = n.targets[0]
            if not isinstance(t, ast.Name):
                continue
            try:
                src = ast.unparse(n.value)
            except Exception:              # pragma: no cover
                continue
            if any(tok in src for tok in VALUE_PAGE_TOKENS):
                out.add(t.id)
    return out


def _value_frame_hint(node: ast.AST, page_names: Set[str] | None = None
                      ) -> str | None:
    """`"page/px"` if a value expression is visibly a page measurement."""
    try:
        src = ast.unparse(node)
    except Exception:                      # pragma: no cover - old pythons
        return None
    if any(t in src for t in VALUE_PAGE_TOKENS):
        return "page/px"
    if page_names:
        names = {n.id for n in ast.walk(node) if isinstance(n, ast.Name)}
        if names & page_names:
            return "page/px"
    return None


def _page_keys_read(src: str) -> List[str]:
    """The `PAGE_FRAME_KEYS` a decision's source READS.

    ⚠️ ROADMAP 2.654 r2: a READ, not a mention. A substring test counted
    `adjudicate_repeat_barlines` as exempt because it WRITES `"x_page"`
    into its own ruling's detail (a dict-literal key) -- it reads no
    page-frame key at all. Counted: `d["k"]` / `d.get("k")` /
    `getattr(x, "k")` / `x.k` in a load. Not counted: a dict-literal key, a
    keyword argument, a comment or a docstring. Source that does not parse
    falls back to the substring test, so the arm never goes silent."""
    import textwrap
    try:
        tree = ast.parse(textwrap.dedent(src))
    except SyntaxError:
        return sorted(k for k in PAGE_FRAME_KEYS if k in src)
    found: Set[str] = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Subscript) and isinstance(n.ctx, ast.Load):
            sl = n.slice
            if isinstance(sl, ast.Constant) and sl.value in PAGE_FRAME_KEYS:
                found.add(sl.value)
        elif isinstance(n, ast.Call):
            nm = _call_name(n)
            args = n.args
            if nm == "get" and args and isinstance(args[0], ast.Constant):
                if args[0].value in PAGE_FRAME_KEYS:
                    found.add(args[0].value)
            elif (nm in ("getattr", "hasattr") and len(args) > 1
                    and isinstance(args[1], ast.Constant)
                    and args[1].value in PAGE_FRAME_KEYS):
                found.add(args[1].value)
        elif (isinstance(n, ast.Attribute) and isinstance(n.ctx, ast.Load)
                and n.attr in PAGE_FRAME_KEYS):
            found.add(n.attr)
    return sorted(found)


def _unit_of_key(key: str) -> str | None:
    for suf, unit in UNIT_SUFFIX:
        if key.endswith(suf):
            return unit
    return None


#: A frame a write site does not choose: it RE-FILES the frame of a row
#: already on the record (`frame=r.frame`, `frame=it["frame"]` where the item
#: was built from a row). ⚠️ Not placed in `FRAME_EXTENT` and not counted as a
#: frame of the quantity: its extent is the SOURCE row's, which a static walk
#: does not follow. Listed in `copied_frame_sites` so the blind spot is
#: counted, never silent.
COPIED = "<copied>"
#: A frame that is a PARAMETER of a function nothing in `tools/omr/` calls:
#: the site never runs, so it writes no frame. Listed in `uncalled_sites`.
NO_CALLER = "<no caller>"


class _FileCtx:
    """One parsed module: its tree, parent links and per-scope maps."""

    def __init__(self, rel: str, tree: ast.AST):
        self.rel = rel
        self.tree = tree
        self.parent: Dict[int, ast.AST] = {}
        for n in ast.walk(tree):
            for ch in ast.iter_child_nodes(n):
                self.parent[id(ch)] = n
        self.cache: Dict[int, tuple] = {}

    def chain(self, node) -> List[ast.AST]:
        """Enclosing function / module scopes, nearest first."""
        out, cur = [], node
        while id(cur) in self.parent:
            cur = self.parent[id(cur)]
            if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef,
                                ast.Module)):
                out.append(cur)
        return out

    def maps(self, node):
        """Locals visible at `node`, nearest scope winning."""
        loc, unp = {}, {}
        pnames: Set[str] = set()
        dkw: Dict[str, Set[str]] = collections.defaultdict(set)
        for scope in reversed(self.chain(node)):     # outermost first
            if id(scope) not in self.cache:
                l = _local_frames(scope)
                self.cache[id(scope)] = (l, _unpacked_frames(scope, l),
                                         _dict_kwargs(scope),
                                         _page_valued_locals(scope))
            l, u, d, pv = self.cache[id(scope)]
            loc.update(l)
            unp.update(u)
            pnames |= pv
            for k, v in d.items():
                dkw[k] |= v
        return loc, unp, dkw, pnames


def _call_name(node: ast.Call):
    f = node.func
    return f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", None)


def _param_owner(ctx: "_FileCtx", node, pname: str):
    """The nearest enclosing function that takes `pname` as a parameter
    (positional, keyword-only or `**pname`), or None."""
    for scope in ctx.chain(node):
        if not isinstance(scope, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        a = scope.args
        names = [x.arg for x in a.posonlyargs + a.args + a.kwonlyargs]
        if pname in names or (a.kwarg is not None and a.kwarg.arg == pname):
            return scope
        # a local assignment in a nearer scope shadows an outer parameter
        if pname in _local_frames(scope):
            return None
    return None


def _bound_arg(call: ast.Call, fn: ast.AST, pname: str):
    """The expression a call binds to parameter `pname` of `fn`, or None.

    ⚠️ A call that passes `**d` is followed only through the keyword name;
    a method's `self` shifts positions by one."""
    for kw in call.keywords:
        if kw.arg == pname:
            return kw.value
    a = fn.args
    pos = [x.arg for x in a.posonlyargs + a.args]
    if pname in pos:
        i = pos.index(pname)
        if pos and pos[0] in ("self", "cls") and isinstance(call.func,
                                                            ast.Attribute):
            i -= 1
        if 0 <= i < len(call.args) and not isinstance(call.args[i],
                                                       ast.Starred):
            return call.args[i]
    return None


def _resolve_frames(ctx: "_FileCtx", node, expr, calls, depth: int = 0
                    ) -> Set[str]:
    """Every frame token `expr`, written at `node`, can carry.

    ⚠️ ROADMAP 2.654 r2. The four expressions round 1 left unresolved are
    all FORWARDED, not unplaceable: `frame or frame_cell(...)` (a BoolOp), a
    parameter `frame=frame` filled by the caller, `**kw` whose `frame=` the
    caller supplies, and a frame COPIED from a row already filed
    (`r.frame`, `it["frame"]`). This follows the first three to the code
    that builds the frame; the fourth is `COPIED` (see its comment)."""
    loc = ctx.maps(node)[0]
    tok = _frame_of(expr, loc)
    if not tok.startswith("<unresolved"):
        return {tok}
    if isinstance(expr, ast.BoolOp):
        out: Set[str] = set()
        for v in expr.values:
            out |= _resolve_frames(ctx, node, v, calls, depth)
        return out
    if isinstance(expr, ast.Attribute) and expr.attr == "frame":
        return {COPIED}
    if (isinstance(expr, ast.Subscript)
            and isinstance(getattr(expr, "slice", None), ast.Constant)
            and expr.slice.value == "frame"):
        return {COPIED}
    if isinstance(expr, ast.Name) and depth < 4:
        fn = _param_owner(ctx, node, expr.id)
        if fn is not None:
            return _from_callers(fn, expr.id, calls, depth, kwarg=False)
    return {tok}


def _from_callers(fn, pname: str, calls, depth: int, kwarg: bool) -> Set[str]:
    """Resolve parameter `pname` of `fn` at every call of `fn` by name."""
    out: Set[str] = set()
    found = False
    for cctx, call in calls.get(fn.name, ()):
        if kwarg:
            arg = next((kw.value for kw in call.keywords
                        if kw.arg == "frame"), None)
        else:
            arg = _bound_arg(call, fn, pname)
        if arg is None:
            continue
        found = True
        out |= _resolve_frames(cctx, call, arg, calls, depth + 1)
    return out if found else {NO_CALLER}


def survey() -> dict:
    """Everything, derived. No hand list but the two declared tables."""
    by_attr = _q_by_attr()
    values = set(by_attr.values())
    read_at, write_at = _accessors()

    def q_of(node):
        if isinstance(node, ast.Attribute) and node.attr in by_attr:
            return by_attr[node.attr]
        if isinstance(node, ast.Constant) and node.value in values:
            return node.value
        return None

    writes: Dict[str, Set[str]] = collections.defaultdict(set)
    write_sites: Dict[str, List[tuple]] = collections.defaultdict(list)
    reads: Dict[str, Set[str]] = collections.defaultdict(set)
    detail: Dict[str, Dict[tuple, Set[tuple]]] = collections.defaultdict(
        lambda: collections.defaultdict(set))
    value_frame: List[tuple] = []
    copied_sites: List[tuple] = []
    uncalled_sites: List[tuple] = []
    files = 0

    ctxs: List[_FileCtx] = []
    for p in _files():
        try:
            tree = ast.parse(p.read_text())
        except (SyntaxError, UnicodeDecodeError):
            continue
        ctxs.append(_FileCtx(str(p.relative_to(_ROOT)), tree))
    calls: Dict[str, List[tuple]] = collections.defaultdict(list)
    for ctx in ctxs:
        for n in ast.walk(ctx.tree):
            if isinstance(n, ast.Call):
                nm = _call_name(n)
                if nm:
                    calls[nm].append((ctx, n))

    for ctx in ctxs:
        files += 1
        rel, tree, maps = ctx.rel, ctx.tree, ctx.maps

        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            name = _call_name(node)
            if name in write_at:
                idx = write_at[name]
                q = q_of(node.args[idx]) if len(node.args) > idx else None
                if q is None:
                    continue
                loc, unp, dkw, pnames = maps(node)
                frs: Set[str] = {"<unspecified>"}
                for kw in node.keywords:
                    if kw.arg == "frame":
                        frs = _resolve_frames(ctx, node, kw.value, calls)
                        break
                else:
                    for kw in node.keywords:
                        if kw.arg is None and isinstance(kw.value, ast.Name):
                            vid = kw.value.id
                            if vid in unp:
                                frs = {unp[vid]}
                            else:
                                fn = _param_owner(ctx, node, vid)
                                if (fn is not None and fn.args.kwarg is not None
                                        and fn.args.kwarg.arg == vid):
                                    frs = _from_callers(fn, vid, calls, 0,
                                                        kwarg=True)
                                else:
                                    frs = {"<unresolved:**%s>" % vid}
                            break
                writes[q]                       # the quantity IS written
                for fr in sorted(frs):
                    if fr == COPIED:
                        copied_sites.append((q, rel, node.lineno))
                        continue
                    if fr == NO_CALLER:
                        uncalled_sites.append((q, rel, node.lineno))
                        continue
                    writes[q].add(fr)
                    write_sites[q].append((rel, node.lineno, fr))
                real = sorted(frs - {COPIED, NO_CALLER})
                # the VALUE's own frame, where the expression betrays it
                if name == "observe" and len(node.args) > idx + 1:
                    vh = _value_frame_hint(node.args[idx + 1], pnames)
                    if vh:
                        ok = FRAME_OF_UNIT.get(vh, set())
                        for fr in real:
                            if fr not in ok:
                                value_frame.append(
                                    (q, vh, fr, rel, node.lineno))
                keys = [kw.arg for kw in node.keywords if kw.arg]
                for kw in node.keywords:
                    if kw.arg is None and isinstance(kw.value, ast.Name):
                        keys += sorted(dkw.get(kw.value.id, ()))
                for k in keys:
                    u = _unit_of_key(k)
                    if u:
                        for fr in real:
                            detail[q][(k, u)].add((fr, rel, node.lineno))
            elif name in read_at:
                idx = read_at[name]
                q = q_of(node.args[idx]) if len(node.args) > idx else None
                if q is None:
                    q = next((q_of(kw.value) for kw in node.keywords
                              if kw.arg == "quantity"), None)
                if q is not None:
                    reads[q].add(rel)

    # ── section 1 ───────────────────────────────────────────────────────
    multi_frame = {q: sorted(v) for q, v in writes.items() if len(v) > 1}

    # ── section 2 ───────────────────────────────────────────────────────
    mixed, unit_keys = [], 0
    for q, keys in sorted(detail.items()):
        for (k, u), sites in sorted(keys.items()):
            unit_keys += 1
            ok = FRAME_OF_UNIT.get(u)
            if not ok:
                continue                 # unit makes no frame claim
            bad = sorted({fr for fr, _, _ in sites} - ok)
            if bad:
                site = sorted(sites)[0]
                mixed.append((q, k, u, bad, site[1], site[2]))

    # ── section 3 ───────────────────────────────────────────────────────
    from . import adjudicate as A
    from . import adjudicators as _ad      # noqa: F401  populates REGISTRY
    from .record import _KIND_DEPTH

    depth = {k.name: v for k, v in _KIND_DEPTH.items()}
    scope_vs_frame, unknown_frames = [], set()
    for fr_set in writes.values():
        for fr in fr_set:
            if fr.startswith("<") or fr not in FRAME_EXTENT:
                unknown_frames.add(fr)
    for name, spec in sorted(A.REGISTRY.items()):
        sdepth = depth[spec.scope.name]
        try:
            import inspect
            src = inspect.getsource(spec.fn)
        except (OSError, TypeError, AttributeError):
            src = ""
        for q in sorted(spec.wants):
            for fr in sorted(writes.get(q, ())):
                ext = FRAME_EXTENT.get(fr)
                if ext is None:
                    continue             # already in unknown_frames
                if depth[ext] > sdepth:  # frame FINER than the scope
                    keys = _page_keys_read(src)
                    scope_vs_frame.append(
                        (name, spec.scope.name, q, fr, ext, keys))

    return {
        "files_walked": files,
        "n_quantities": len(by_attr),
        "n_written": len(writes),
        "n_read": len(reads),
        "n_decisions": len(A.REGISTRY),
        "n_unit_keys": unit_keys,
        "multi_frame": multi_frame,
        "mixed_detail": mixed,
        "value_frame": sorted(set(value_frame)),
        "scope_vs_frame": scope_vs_frame,
        "unknown_frames": sorted(unknown_frames),
        "frame_histogram": dict(
            collections.Counter(f for v in writes.values() for f in v)),
        "write_sites": {q: v for q, v in write_sites.items()},
        "copied_frame_sites": sorted(set(copied_sites)),
        "uncalled_sites": sorted(set(uncalled_sites)),
    }


# ─────────────────────────────────────────────────────────────────────────────
# Reporting
# ─────────────────────────────────────────────────────────────────────────────

def _keys_reported(s: dict) -> Set[str]:
    """Every KNOWN_GAPS key this run actually reports."""
    out = set(s["multi_frame"])
    out |= {q for q, *_ in s["mixed_detail"]}
    out |= {"%s/%s" % (n, q) for n, _, q, _, _, _ in s["scope_vs_frame"]}
    out |= {"value:%s" % q for q, *_ in s["value_frame"]}
    return out


def report(s: dict) -> int:
    print("═══ WHAT KIND OF MEASUREMENT IS THIS? ═" + "═" * 34)
    print()
    print(f"  files walked {s['files_walked']}   quantities {s['n_quantities']}"
          f"   written {s['n_written']}   read {s['n_read']}"
          f"   decisions {s['n_decisions']}")
    print()

    print(f"[1] ONE QUANTITY, SEVERAL FRAMES  ({len(s['multi_frame'])})")
    print("    two rows are not comparable without asking, and nothing asks")
    for q, fr in sorted(s["multi_frame"].items()):
        print(f"      {q:26s} {fr}")
    print()

    print(f"[2] A ROW'S DETAIL DISAGREES WITH ITS OWN `frame` FIELD "
          f"({len(s['mixed_detail'])} keys, "
          f"{len({q for q, *_ in s['mixed_detail']})} quantities)")
    print("    ⚠️ NOT that many bugs — this is the Q.ONSET_COLUMN repair, and")
    print("    what it costs is that `frame` describes the VALUE, not the row")
    for q, k, u, bad, rel, ln in s["mixed_detail"]:
        print(f"      {q:24s} {k:24s} says {u:12s} frame={bad}"
              f"   {rel.rsplit('/', 1)[-1]}:{ln}")
    print()

    vf = s["value_frame"]
    print(f"[2b] A ROW'S VALUE IS IN A FRAME ITS `frame` FIELD DOES NOT NAME"
          f"  ({len(vf)})")
    print("    section 1 and section 2 are BOTH blind to this: no")
    print("    unit-declaring detail key, and written in only one frame")
    for q, u, fr, rel, ln in vf:
        print(f"      {q:24s} value is {u:10s} frame={fr:10s}"
              f"   {rel.rsplit('/', 1)[-1]}:{ln}")
    print()

    svf = s["scope_vs_frame"]
    blind = [r for r in svf if not r[5]]
    print(f"[3] DECISION SCOPE COARSER THAN ROW FRAME  ({len(svf)})")
    print("    rows whose coordinate systems coincide BY CONSTRUCTION;")
    print("    the one arm that would have caught Q.ONSET_COLUMN unrepaired")
    for name, scope, q, fr, ext, keys in svf:
        mark = ("reads " + ",".join(keys) if keys
                else "** no page-frame key **")
        print(f"      {name:26s} scope={scope:8s} {q:24s} "
              f"frame={fr:14s} {mark}")
    print(f"    reading NO page-frame detail key: {len(blind)} of {len(svf)}")
    print()

    print("frame tokens (quantities carrying each):")
    for f, n in sorted(s["frame_histogram"].items(), key=lambda kv: -kv[1]):
        print(f"      {f:26s} {n}")
    print()
    print("── POSITIVE CONTROLS (a zero means the question did not run) ──")
    for k in ("files_walked", "n_written", "n_read", "n_decisions",
              "n_unit_keys"):
        print(f"   {k:16s} {s[k]}")
    return 0


def check(s: dict) -> int:
    """HARD tier, which is at zero today; plus the stale-entry contract."""
    bad = []

    # (a) positive controls. A question that cannot run must not pass.
    controls = {"files_walked": 10, "n_written": 30, "n_read": 30,
                "n_decisions": 20, "n_unit_keys": 20}
    for k, floor in controls.items():
        if s[k] <= floor:
            bad.append(f"CONTROL {k}={s[k]} <= {floor}: the derivation did "
                       f"not run, so every zero below it is vacuous")

    # (b) a frame token this module cannot place. Never a silent skip.
    for fr in s["unknown_frames"]:
        bad.append(f"UNPLACED FRAME {fr!r}: add it to FRAME_EXTENT, or fix "
                   f"the site that writes it. A frame this check cannot "
                   f"place is one it cannot reason about.")

    # (c) accounted / stale
    reported = _keys_reported(s)
    for k in sorted(reported - set(KNOWN_GAPS)):
        bad.append(f"UNACCOUNTED {k}: reported by this check and not in "
                   f"KNOWN_GAPS. Add it WITH ITS REASON.")
    for k in sorted(set(KNOWN_GAPS) - reported):
        bad.append(f"STALE {k}: KNOWN_GAPS names it and nothing reports it "
                   f"any more. A closed gap must LEAVE the list, or the list "
                   f"stops describing the pipeline and starts describing its "
                   f"history.")

    if bad:
        print("── FAILURES ──")
        for b in bad:
            print("  ✗ " + b)
        return 1
    print(f"ok — {len(reported)} findings, all accounted; "
          f"{len(s['unknown_frames'])} unplaced frames; controls live")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args(argv)
    s = survey()
    if a.json:
        print(json.dumps(s, indent=2, default=str))
        return 0
    if a.check:
        return check(s)
    return report(s)


if __name__ == "__main__":
    sys.exit(main())
