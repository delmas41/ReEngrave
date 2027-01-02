"""Does every QUANTITY reach a consumer? — the fifth derived question.

    python3 -m tools.omr.staged.reach            # the table
    python3 -m tools.omr.staged.reach --json
    python3 -m tools.omr.staged.reach --check    # non-zero on anything not
                                                 # on KNOWN_GAPS
    python3 -m tools.omr.staged.reach --run rec.json   # which edges CARRIED

⚠️⚠️ **WHY THIS IS NOT A SIXTH COPY OF AN EXISTING TOOL.** Four derived
instruments already stand and each asks a different question:

  `gather_coverage`  is it OBSERVED at all?
  `inventory --check` is a `wants` entry actually READ?
  `wiring --check`   can a declared read REACH it (frame / detail / roundtrip)?
  `no_producer`      is a threaded PARAMETER ever supplied?

**None of them asks whether anything reads a quantity AT ALL.** `wiring.py`'s
own docstring defers that one to run time -- *"`export.status_census` already
answers it at RUN time as a PARTITION"* -- and that is measurement-first. A
quantity that is gathered, declared by nobody and read by nobody is reported
by `gather_coverage` as **GATHERED (observed)**, i.e. as healthy.
`Q.STAFF_SKEW` sat in exactly that cell (`Q.STAFF_EXTENT` did too, until
ROADMAP 4.2b's movement-boundary detection became its first reader; STAFF_SKEW
until lane-owner-from-staves read its thickness) -- see `KNOWN_GAPS` below.

## ⚠️ THE ACCESSOR SET IS DERIVED, AND THIS TOOL'S OWN FIRST RUN PROVES WHY

The first version hand-wrote the accessor names off a `grep`, missed
`rec.obs_of(...)` and `ev.state(...)`, and reported `Q.CELL_BOX` and
`Q.KEYSIG_RUN_POSITION` as read by nothing -- two false positives, from this
repo's own named anti-pattern, in a tool written to catch that anti-pattern.
`_accessors()` now reads every public method of `Log` / `Evidence` /
`export.Record` that takes a `quantity` parameter, and takes the ARGUMENT
INDEX from the signature rather than assuming it is first: `observe` and
`abstain` take the subject first, so an index assumption silently reads the
subject as the quantity and reports every gather site as unresolved.

## The four outcomes, which are four different repairs

  LIVE        produced and read by a later stage -- nothing to do
  GHOST       in `Q`, produced by nothing and declared by nobody
  UNREAD      produced, and NOTHING anywhere reads it
  GATHER_ONLY read, but only inside GATHER -- no later stage sees it

⚠️ UNREAD is not automatically a bug: a quantity may be gathered so a HUMAN
can read the record. What it must never be is UNREAD *and unremarked*, which
is how `Q.STEM` stayed unread through three separate discoveries.

## The stricter question (ROADMAP 2.331 step 3): `live_producers()`, `reason_words()`

`survey()` counts a `wants` line or an abstention as a producer and a producer
behind a default-off flag as live, which is how `Q.CLEF_LOCATED` read as LIVE
after its only producer was retired. `live_producers()` asks it again with
`flow_map`'s derivation: a READ quantity needs an `observe` site reached with
every `OMR_*` flag at its default (or a decision, an EVALUATE effect, an INFER
collapse). `reason_words()` asks it of the literal reason words consumers test.
Both are open findings in `check` (`staged.reach_live`, `staged.reason_words`);
`python3 -m tools.omr.staged.reach --live` prints them.
"""
from __future__ import annotations

import argparse
import ast
import collections
import importlib
import inspect
import json
import pathlib
import sys
from typing import Dict, Set, Tuple

from .record import Q

#: Quantities whose lack of a reader is ACCOUNTED FOR, each with its reason.
#:
#: ⚠️ An INVENTORY, never a suppression list -- the same contract as
#: `export_coverage.KNOWN_GAPS` and `inventory.KNOWN_GAPS`. `--check` fails on
#: anything NOT here, **and on an entry nothing reports any more**: a closed
#: gap must LEAVE the list or the list stops describing the pipeline and starts
#: describing its history.
KNOWN_GAPS: Dict[str, str] = {
    # ROADMAP 2.260a M2: the page stroke map is a FACT filed beside the cell strokes; its first reader is M3 (claim translation) / M4 (one beam reader).
    Q.BARLINE_COLUMN_FIT: (
        "PRODUCER ONLY BY DESIGN -- ROADMAP 2.260a M1: the tilted barline column (slope, intercept) is a fact; its first reader is M2's carve "
        "(`page_strokes.carve_columns`, which refits the same columns itself until a later step reads the row) and M5. Byte-identical export is the proof. "
        "A reader that appears removes this entry."),
    # (Q.PAGE_STROKE left this list in ROADMAP 2.305 r6: the arc binder reads it for the unread head ink at an arc's end, `ownership._unread_head_ink`.)
    Q.PAGE_HEAD: (
        "RETIRED READER, KEPT DECLARED (ROADMAP 2.332): M6a's page head fold (`page_heads.gather_page_heads` / `file_page_heads`, flag `OMR_PAGE_HEADS`, "
        "default OFF) was its only producer and M6b (`OMR_PAGE_HEAD_VIEWS`) its only consumer; 2.290's `read_one` replaced the fold and both are gone. "
        "The quantity stays because a record gathered with `OMR_PAGE_HEADS` on carries `page_head` rows, and `review.rerun.rebuild_gather` replays them "
        "through `Log.observe`, which raises on an unknown quantity."),
    # ROADMAP 2.319 r2: three GATHER facts whose only reader was the bar-crop beam reader (A, retired). Named, not removed: taking a GATHER producer
    # out needs a re-gather, and the records carry the rows (`review.rerun.rebuild_gather` replays them, so the quantities stay declared).
    Q.BEAM_STEM_JOIN: (
        "ORPHANED BY ROADMAP 2.319: `gather.gather_beam_stem_join` files which `Q.STEM` row meets which `Q.BEAM_STROKE` row; its reader was the bar-crop "
        "beam reader's join (`rhythm._stem_joined` over `Q.BEAM_STROKE`), retired. The one beam count joins stems and beams by the stroke map's ink. "
        "The producer goes when GATHER is next re-gathered for another reason (a GATHER change measured with a gather, not at a landing)."),
    Q.BEAM_STEM_LEVELS: (
        "ORPHANED BY ROADMAP 2.319: the per-stem level ruler (`OMR_BEAM_STEM_LEVELS`) read only by the retired bar-crop reader's level count. Same as "
        "`Q.BEAM_STEM_JOIN`: named here until a re-gather removes the producer."),
    Q.PAGE_BEAM: (
        "ORPHANED BY ROADMAP 2.319: the page beam reader's rows (M4a, `OMR_PAGE_BEAMS` default OFF) were read by EXPORT's retired `_beam_boxes_by_cell` "
        "(the `views_filed` marker, `OMR_PAGE_BEAMS_RETIRE_A`) and the cell-reader retirement switch; the one beam count reads neither. Leaves this list "
        "with the page beam reader's own row (M4b-e) or when its producer is removed."),
    Q.PAGE_BEAM_INK: (
        "PRODUCER ONLY BY DESIGN -- ROADMAP 2.402: the bands of beam ink the page read (and its census); the readings per stem end (`Q.BEAM_INK_AT_STEM`) "
        "are what the count reads. A reader that appears removes this entry."),
    Q.PAGE_BEAM_TIP: (
        "PRODUCER ONLY BY DESIGN -- ROADMAP 2.260c M4a: the beam levels at each stem tip on the page map; read by NOTHING until M4c (levels and join retire the "
        "cell reads). Byte-identical export with `OMR_PAGE_BEAMS` on is the proof. A reader that appears removes this entry."),
    # ROADMAP 2.240 step 3: Q.PAGE_MARK / Q.PAGE_MARK_OWNER / Q.PAGE_SPAN are read by `glyph_owner` / `arc_owner` (OMR_PAGE_OWNER_READ).
    Q.HUMAN_VERDICT_STANCE: (
        "⚠️ PRODUCER ONLY BY DESIGN, NOT AN UNCLOSED GAP — roadmap 3.4. A "
        "human's `agree`/`disagree` is filed AGAINST a verdict and must never "
        "be read BY one: if a stage consumed it, his agreement would become a "
        "term in the very decision he is judging, and the review would stop "
        "measuring the pipeline and start steering it. Sean's own framing is "
        "that a review pass produces a FEEDBACK FILE FOR A SESSION, not a "
        "corrected score. Its consumer is `review/feedback.py`, a reporting "
        "instrument registered in NOT_A_STAGE. ⚠️ THIS ENTRY DOES NOT LEAVE "
        "THE LIST WHEN SOMETHING READS IT — something reading it is the "
        "finding, and the right response is to ask Sean, not to close a gap."),
    # ── already reported by a sibling instrument; listed so this tool's own
    #    --check does not duplicate a failure another tool already owns.
    Q.DOSSIER_FACT: (
        "⚠️ CORRECTED 2026-09-21. There is still no `--dossier` and there will "
        "not be one -- Sean's ruling is that a dossier reaches this pipeline "
        "ONLY through a sheet whose `movement.dossier_id` a human confirmed "
        "(`--sheet`, `factsheet.dossier_for`), so the measurement path is "
        "structurally unable to consume one rather than trusted not to. The "
        "row is therefore an abstain on every run that passes no confirmed "
        "sheet, which is every benchmark run. ⚠️⚠️ AND IT IS STILL AN INERT "
        "`wants` ON key_signature AND meter (inventory owns that half): "
        "`grep DOSSIER_FACT adjudicators/` returns two `wants` tuples and no "
        "read, so even an admitted dossier reaches NEITHER. Its one live "
        "consumer is `Q.CLEF_SEED` -> `adjudicate_clef` (`clef.py:301`)."),
    # ── ROADMAP 3.4g. A FAMILY WHOSE REFUSAL REACHES ONLY THE CENSUS ──
    #
    # ⚠️ TWO FACTS, BOTH TRUE, AND THE ENTRY IS USELESS WITHOUT BOTH.
    #
    #   1. THIS TOOL CANNOT SEE THE READ THAT EXISTS. `export._family_refusals`
    #      reads every family refusal through `rec.verdicts_of(quantity)` in a
    #      LOOP over `family_precision.FAMILY_REFUSALS`, which is DERIVED from
    #      the adjudicators' own table rather than typed twice. `qname()`
    #      resolves a literal `Q.X` or a literal string and nothing else, so a
    #      loop-bound quantity reads as unresolved — the same blind spot
    #      `inventory._gather_sites` documents paying for on `gather_cv_lines`
    #      and answers with a loop resolver. The other family refusals do NOT
    #      appear here only because each has a second reader that names it
    #      literally.
    #   2. AND THE CENSUS REALLY IS ITS ONLY READER, so the entry would be
    #      half-true even with a loop resolver. The family reaches no MusicXML
    #      element on ANY path (`gather_coverage.FAMILY_TO_Q` maps
    #      `arpeggiato` to `None`). What the refusal buys is that a human's
    #      *nothing* on one of these boxes lands on the record as a verdict he
    #      can be shown, instead of on no stage at all.
    #
    # ⚠️ `Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL` STOOD HERE BESIDE IT UNTIL ROADMAP
    # 2.7 LANDED (2026-09-27), and it left by the route this comment named:
    # its family gained a reader that is not the census —
    # `adjudicate_accidental_owner` reads the refusal literally and a refused
    # glyph owns no head. The entry was deleted when this tool reported it
    # STALE, not before.
    # ROADMAP 2.339 (2026-11-23): `Q.ARPEGGIATO_IS_NOT_AN_ARPEGGIATO` left this table when the quarter-rest rule went default ON:
    # `adjudicate_unboxed_ink_is_a_rest` now reads it literally. Deleted when this tool reported it STALE.
    Q.GAP_BRIDGING: (
        "inert declaration, owned by `inventory --check`: the connectivity veto "
        "already ran in GATHER and `adjudicate_system_membership` reads the "
        "COUNT, not the bridging."),
    # ⚠️ ROADMAP 2.4a CLOSED THIS: `adjudicate_notehead_is_not_a_notehead`'s
    # `unladdered` rule reads `Q.GLYPH_CONF` to gate a low-confidence
    # outside-staff notehead, so the quantity is no longer read by nobody.
    # `glyph_owner`'s OWN standing observation that IT declares but does not
    # weight confidence is untouched and stays documented at its own site
    # (`ownership.py`'s `adjudicate_glyph_owner`) -- a decision declaring a
    # quantity in `wants` and not weighting it is a different fact from the
    # quantity being read by nothing at all, and only the second is this
    # tool's question.
    Q.VERTICAL_RUN: (
        "PRODUCER ONLY and deliberately unread, the `Q.INK` discipline: a "
        "producer and its first consumer landing in one change makes the reach "
        "measurement circular. ⚠️ Its first intended consumer is NAMED in "
        "`wiring.KNOWN_GAPS` -- an ADJUDICATE decision asking WHAT KIND of "
        "vertical mark a run is, reading the page frame these rows carry "
        "against `Q.STAFF_LINES`. It does not exist. ⚠️ AND THE REACH IS "
        "MEASURED RATHER THAN PROMISED: 6,128 candidates on Litolff pp.1-4 "
        "against 1,920 `Q.STEM` strokes and 6,816 against 2,305 on Breitkopf "
        "pp.0-3, so the record was carrying about a third of the population "
        "the pipeline looked at. This entry LEAVES the day a decision reads "
        "it."),
    Q.SYSTEMIC_COLUMN: (
        "ABSTAIN-ONLY, and `gather_coverage` section 1b already reports it as "
        "such -- a reader declared it and never observed one."),
    Q.CLEF_LOCATED: (
        "RETIRED READER, KEPT DECLARED (ROADMAP 2.324): `gather_clef_locator` was its only producer and is gone, and its "
        "consumers went with it. The quantity stays because every record gathered before 2.324 carries `clef_located` rows, "
        "and `review.rerun.rebuild_gather` (lane_report, claim_readout, the review viewer) replays them through "
        "`Log.observe`, which raises on an unknown quantity. Before 2.324's clean-up a READ in `gather_clef_slot_claim` "
        "made this look LIVE; it never was after the landing."),
    Q.TEXT_LAYER: (
        "DECLARED, UNGATHERED — reported by `gather_coverage` section 2. ⚠️ Not "
        "to be confused with `READERS.TEXT_LAYER`, which is alive and is what "
        "`gather_margin_labels` files a label under."),

    # Q.DOCUMENT_IDENTITY left this list with ROADMAP 2.372: `rhythm._rest_ruling` and `adjudicate_notehead_is_not_a_notehead` read the edition.

    # ── THE TEN FAMILY POSITIONS + their refusal. OPEN BY DESIGN. ──────────
    #
    # ⚠️⚠️ THE SAME DISCIPLINE AS `Q.INK` ONE DAY EARLIER, AND FOR THE SAME
    # REASON: a producer and its first consumer landing together makes the
    # reach measurement circular. `positions.py` answers Sean's 2026-09-17
    # instruction — *"give the families real position information - or if it
    # should be symbol specific then make it so"* — for the eleven families
    # `capture.py` graded `position: NONE`, and wires NOTHING to read them.
    #
    # ⚠️ EACH ONE'S FIRST CONSUMER IS NAMED, because *UNREAD and unremarked*
    # is how `Q.STEM` stayed unread through three separate discoveries.
    # **REMOVE AN ENTRY THE DAY ITS CONSUMER LANDS.**
    Q.REST_POSITION: (
        "⚠️ OPEN BY DESIGN — producer only, `OMR_FAMILY_POSITIONS`. ⚠️⚠️ "
        "UPDATED 2026-09-23, ROADMAP 2.12b: the named FIRST CONSUMER LANDED "
        "AND STILL DOES NOT READ THIS ROW, and the two reasons are worth more "
        "than the entry. `_rest_ruling` no longer takes a rest's value off its "
        "class — it measures the slot with `_staff_step` over `Q.GLYPH_BOX`'s "
        "page box, narrows where the ink lands on the other convention and "
        "abstains where it lands on neither. It does not read `Q.REST_POSITION` "
        "because (i) that quantity files ZERO rows on all three acceptance "
        "records, `OMR_FAMILY_POSITIONS` being default OFF, so a rule resting "
        "on it would be inert exactly where it is needed. ⚠️ (ii) IS CLOSED, "
        "ROADMAP 0.5 / 3.4b-check: declaring it in `wants` USED TO open a "
        "NEW `inventory --check` finding — *no gather site observes it* — "
        "because `inventory._gather_sites` walked the AST of `gather.py` "
        "AND NOTHING ELSE, so every quantity `positions.py` observes, "
        "including this one (routed through its own `_STEP_FAMILIES` table), "
        "was invisible to that tool. `inventory` now walks every file "
        "`reach.STAGE_OF_FILE` marks GATHER and follows a module-level table "
        "a recording function indexes into, so declaring `Q.REST_POSITION` "
        "in `wants` today would read as a MEASUREMENT, not a hole — measured "
        "by `test_staged_out_of_pipeline_producer.py`. What remains open is "
        "reason (i) alone. What `Q.REST_POSITION` would still "
        "ADD is real and unmeasured: it reads which EDGE of the rectangle is "
        "nearer a line and how decisively (`attach_margin`), which is strictly "
        "more of the convention than a centre. Second CONSUMER: "
        "`OMR_WHOLE_REST_INK`, whose position witness is reconstructed "
        "per-document from the detector's boxes and INVERTS between two "
        "publishers. `benchmarks/omr-shape-role-2026-09/FINDINGS.md` §2.12b."),
    Q.ARC_POSITION: (
        "⚠️ OPEN BY DESIGN — producer only. FIRST CONSUMER: "
        "`adjudicate_arc_kind`, which declares `notehead_staff_position` (the "
        "NOTES' positions) and has nothing about the curve's own ink. "
        "`depth_steps` is the geometric half of the tie/slur grammar that "
        "`OMR_ARC_RECLASS` decides without."),
    Q.ARTICULATION_POSITION: (
        "⚠️ OPEN BY DESIGN — producer only. FIRST CONSUMER: "
        "`adjudicate_articulation_owner`, whose attach rule requires the "
        "geometry to AGREE with the side the class names — and the side is "
        "read off that class, so today the two cannot disagree."),
    Q.FERMATA_POSITION: (
        "⚠️ OPEN BY DESIGN — producer only. FIRST CONSUMER: "
        "`adjudicate_fermata_owner`. ⚠️ Its `nearest_in_bar` fallback fired "
        "ZERO times on the page it was measured on, so this family's own "
        "reach is the thing to measure before its accuracy."),
    Q.ORNAMENT_POSITION: (
        "⚠️ OPEN BY DESIGN — producer only. FIRST CONSUMER: "
        "`adjudicate_ornament_owner`. The sharpest case is the TREMOLO, whose "
        "class states no side at all because it rides the stem."),
    Q.TUPLET_MARKER_POSITION: (
        "⚠️ OPEN BY DESIGN — producer only. FIRST CONSUMER: "
        "`adjudicate_tuplet_ratio`, which fired ZERO times across 286 runs of "
        "the plumbing matrix on fixtures printing explicit tuplets. One "
        "`numeral` class covers meters, tuplet digits, fingerings and measure "
        "numbers — *a POSITIONAL distinction, made by where the digit "
        "stands* — so shape structurally cannot answer this and position is "
        "the only thing that can."),
    Q.METER_GLYPH_POSITION: (
        "⚠️ OPEN BY DESIGN — producer only. FIRST CONSUMER: "
        "`_meter_from_digits`, which accepts ANY two `timeSig*` glyphs at two "
        "different `y_center` values — no width, height, x or half test — and "
        "is how one barline broken into two fragments became the Litolff p.62 "
        "`3/4` this project cited for weeks."),
    # ⚠️ ROADMAP 2.27c: `Q.DYNAMIC_BAND_POSITION` LEFT THIS LIST HERE.
    # `adjudicate_dynamic` now reads it (gated on `Q.GLYPH_OWNER` leaving a
    # letter's ownership undecided, and on its own decisive zone -- see
    # `adjudicators/text.py`'s docstring), and THIS module's own measurement
    # -- unlike `capture.KNOWN_GAPS`'s sibling entry, which stays: that
    # check's AST walk never resolves the quantity's GATHER site at all,
    # a different blind spot -- reports it LIVE. Leaving the entry made
    # `reach --check` fail on a STALE GAP, which is the check doing its job;
    # `test_staged_positions.py::test_reach_accounts_for_every_one_as_an_
    # OPEN_finding`'s own docstring records why this one, and only this one
    # of the ten, is now asserted ABSENT rather than present.
    Q.WEDGE_BAND_POSITION: (
        "⚠️ OPEN BY DESIGN — producer only, PROMOTED for the CV rung and "
        "MEASURED for the detector rung, which never carried one. FIRST "
        "CONSUMER: `adjudicate_wedge_anchor`."),
    Q.DIRECTION_BAND_POSITION: (
        "⚠️ OPEN BY DESIGN — producer only, and the only one of the ten that "
        "is genuinely NEW: this family has no detector row to promote a "
        "detail off. FIRST CONSUMER: `adjudicate_direction`, whose only "
        "staff-relative input today is `placement`, an above/below far too "
        "coarse to separate a `cresc.` in the dynamics row from an `Allegro` "
        "above the system."),
    Q.CELL_POSITION_BASIS: (
        "⚠️ ABSTAIN-ONLY BY CONSTRUCTION, never observed — it is the REFUSAL "
        "a cell with no five-line grid files, once, instead of the position "
        "rows it cannot measure. Same shape as `Q.SYSTEMIC_COLUMN` above. Its "
        "consumer is a HUMAN reading the record: it is what separates *this "
        "page prints no rests* from *this staff has one line and no ruler*."),

    # ── OPEN FINDINGS. Reported by NO other instrument. Recorded rather than
    #    excused, so `--check` can pass while the finding stays visible.
    #
    # ⚠️ `Q.STAFF_EXTENT`'S ENTRY REMOVED 2026-09-28 (ROADMAP 4.2b), AS ITS
    # OWN TEXT SAID TO: `adjudicators.movement.adjudicate_movement_start`
    # (`wants=(..., Q.STAFF_EXTENT, ...)`) is now a real consumer -- the
    # system's own top-staff left edge, read for the "wider first-system
    # indent" movement-boundary cue. `reach --check` itself catches a stale
    # entry left in place (`stale gap entries`), which is how this one was
    # found; the module docstring's own "sit in exactly that cell today"
    # line (above) is corrected the same day.
    # ⚠️ `Q.STAFF_SKEW`'S ENTRY REMOVED 2026-10-06 (lane-owner-from-staves), AS ITS
    # OWN TEXT SAID TO: the ownership adjudicator's `_staff_band` now reads the staff's
    # measured line thickness (`thickness_px`) for the half-line-thickness the
    # staves tier adds to a band.
    # ⚠️ THE `Q.GROUP_SYMBOL` ENTRY THAT STOOD HERE LEFT 2026-09-29, ROADMAP
    # 2.27d: `adjudicators/text.py` (`_canonical_grand_staff_owner`),
    # `adjudicators/rhythm.py` (`_not_the_neighbours_beam`) and
    # `adjudicators/ownership.py` (`adjudicate_pedal_owner`) each read the
    # verdict directly to gate the grand-staff exceptions Sean asked to be
    # built anyway (DECISIONS 2026-09-29). Deleted rather than left, per
    # this file's own rule: "a closed gap must LEAVE the list or it stops
    # describing the pipeline and starts describing its history."
    Q.SYSTEM_MEMBERSHIP: (
        "⚠️ OPEN FINDING — decision #0's verdict is read by nothing. It appears "
        "in `implicates`, in `DOWNHILL`, in `legacy.EXTRACTED_QUANTITIES` and "
        "in `wants` — all DECLARATIONS, none of them a read."),
}

STAGE_OF_FILE = {
    "gather.py": "GATHER", "legacy.py": "GATHER",
    # ⚠️ A GATHER MODULE, and this tool's `unaccounted_modules()` is what
    # caught it being in neither list on the day it landed — a new staged
    # module is otherwise silently skipped and every quantity only it reads
    # reads as UNREAD, which for a module of ten producers would have been a
    # very plausible-looking table.
    "positions.py": "GATHER",
    # ROADMAP 2.166: files `Q.SYSTEM_ARC` (and erases the traced stroke from `cell.image_no_staff`) from its one hook
    # line in `gather.gather()`.
    "arcs_system.py": "GATHER",
    # ROADMAP 2.273: files `Q.GLYPH_BOX` / `Q.GLYPH_CONF` (and refusals) for the far halves of barline-cut arcs from its one hook line in `gather.gather()`.
    "arc_strip.py": "GATHER",
    # ROADMAP 2.240 step 1: files `Q.PAGE_MARK` from its one hook line in `gather.gather()`.
    "page_marks.py": "GATHER",
    # ROADMAP 2.260a M1 / M2: files `Q.BARLINE_COLUMN_FIT` / `Q.PAGE_STROKE` from their hook lines in `gather.gather()`.
    "barline_columns.py": "GATHER",
    "page_strokes.py": "GATHER",
    # ROADMAP 2.714: counts the flags of a stem for `gather._observe_flag_strokes` (`Q.STEM_TIP_INK`); reads no quantity of its own.
    "flag_strokes.py": "GATHER",
    # ROADMAP 2.260c M4a: files `Q.PAGE_BEAM` / `Q.PAGE_BEAM_TIP` from its hook line in `gather.gather()`.
    "page_beams.py": "GATHER",
    # ROADMAP 2.402: files `Q.PAGE_BEAM_INK` / `Q.BEAM_INK_AT_STEM` from its hook line in `gather.gather()`; its `join_count` / `reading_for` are pure
    # functions ADJUDICATE's `rhythm._one_beam_count` calls.
    "beam_ink.py": "GATHER",
    # ROADMAP 2.616: files `Q.PAGE_SIZE` from its hook line in `gather.gather()` (right after the page head read) and once per document at its end.
    "page_sizes.py": "GATHER",
    # ROADMAP 2.274 step 1: files `Q.PAGE_ARC` from its hook line in `gather.gather()`.
    "page_arcs.py": "GATHER",
    # ROADMAP 2.306: files `Q.PAGE_STEM`, the `owner: stem` `Q.CLAIMED_AREA` rows and the stem views from its hook line in `gather.gather()`; `Q.PAGE_STEM` is read by `adjudicate_head_stem` (ADJUDICATE).
    "page_stems.py": "GATHER",
    # ROADMAP 2.260e M6a: files `Q.PAGE_HEAD` and the head / ledger `Q.CLAIMED_AREA` rows from its hook lines in `gather.gather()`.
    "page_heads.py": "GATHER",
    # ROADMAP 2.276: files the `owner: tremolo` `Q.CLAIMED_AREA` rows from its hook line in `gather.gather()`.
    "page_tremolo.py": "GATHER",
    # ROADMAP 2.623 round 6 (switch OMR_SLASH_READ_IN_ORDER_BY_INK, LANDED ON 2026-12-23, default ON): the slash read in Sean's order and from ink; files the `owner: tremolo`
    # `Q.CLAIMED_AREA` rows from `page_tremolo.gather_page_tremolo` with the switch on.
    "slash_in_order.py": "GATHER",
    # ROADMAP 2.285: files the `owner: accidental_ink` `Q.CLAIMED_AREA` rows from its hook line in `gather.gather()`.
    "page_accidental_ink.py": "GATHER",
    # ROADMAP 2.644 (switch OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK, landed ON 2026-12-25): files `Q.DYNAMIC_LETTERS_INK` from its hook line in `gather.gather()`;
    # its `ink_spelling` / `reading_for_word` are pure functions ADJUDICATE's `adjudicate_dynamic` calls.
    "dynamic_letters_ink.py": "GATHER",
    # ROADMAP 2.665 (switch OMR_DYNAMIC_READ_ONCE_FROM_THE_PAGE, default ON, landed 2026-12-26): files `Q.DYNAMIC_PAGE_READ` from `gather.gather_page_claims` (the page-wide pass);
    # its `bar_reading` is a pure function ADJUDICATE's `adjudicate_dynamic` calls.
    "dynamic_page_read.py": "GATHER",
    # ROADMAP 2.694 (switch OMR_ONE_DYNAMIC_READ_WHOLE, ON since landing run 13): files `Q.DYNAMIC_PAGE_READ` from `gather.gather_page_claims` in place of 2.665's reader;
    # its `gap_owner` is a pure function ADJUDICATE's `adjudicate_dynamic_gap_owner` calls.
    "dynamic_mark.py": "GATHER",
    # ROADMAP 2.653 (switch OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK, LANDED ON 2026-12-25): files `Q.SIGN_BEFORE_NOTE_INK` from its hook line in `gather.gather()`
    # (after the page-wide pass); its `tie` is a pure function ADJUDICATE's `adjudicate_sign_before_note` calls.
    "sign_before_note_ink.py": "GATHER",
    # ROADMAP 2.751 (switch OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT, default ON 2027-01-01): called by `gather_signs_before_notes`, files `Q.SIGN_AT_NOTES_HEIGHT_INK`; its
    # `read_notes` is a pure function ADJUDICATE's `adjudicate_sign_at_notes_height` calls.
    "sign_at_notes_height.py": "GATHER",
    # ROADMAP 2.719 (switch OMR_NOTE_MARKS_BY_INK, default ON): files `Q.NOTE_MARK` and its `Q.CLAIMED_AREA` rows, the last step of the page-wide pass.
    "note_mark_ink.py": "GATHER",
    # ROADMAP 2.687 (switch OMR_NOTE_STEMS_BY_INK, default ON): files `Q.NOTE_STEM` / `Q.NOTE_STEM_AT` and the stems' `owner: stem` page-ink claims from its
    # hook line in `gather.gather()` (after the page-wide pass); `head_stem_ruling` / `box_on_stem` are pure functions ADJUDICATE calls.
    "note_stems.py": "GATHER",
    # ROADMAP 2.685 (switch OMR_FAR_CHORD_STEM_WALK, ON since landing run 11, 2026-12-27): files `Q.FAR_CHORD_STEM_WALK` from its hook line in `gather.gather()` (after the
    # page-wide pass); its `rule` is a pure function ADJUDICATE's `adjudicate_notehead_position` calls.
    "far_chord_stem_walk.py": "GATHER",
    # ROADMAP 2.752 (switch OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS, default ON 2027-01-01): files `Q.SAME_PRINT` from its hook line in `gather.gather()` (after the
    # page-wide pass); its `rule` is a pure function ADJUDICATE's `adjudicate_notehead_position` calls.
    "same_print.py": "GATHER",
    # ROADMAP 2.669 rules 1 and 2 (switches OMR_SIGNED_SPELLING_FIRST, OMR_OTHER_STAFF_SIGN, ON since landing run 11, 2026-12-27): read the record for EVALUATE
    # (`consequences.respell_accidental` -> `_signed_spelling_plan`; `consequences.narrow_by_another_staffs_sign`), file no row themselves.
    "signed_spelling.py": "EVALUATE",
    "other_staff_sign.py": "EVALUATE",
    # ROADMAP 2.762 (switches OMR_SIGN_FROM_ANOTHER_PART, OMR_SIGN_LEG_IS_NOT_THE_CHORDS_STEM, default ON 2027-01-01): the plan `consequences.confirm_sign_by_another_part`
    # reads and the pure test `export._stem_facts_of` asks; files no row itself.
    "sign_from_another_part.py": "EVALUATE",
    # ROADMAP 2.690 rule 1 (switch OMR_SIGN_TWO_READINGS, ON since landing run 11, 2026-12-27): the arithmetic `consequences.narrow_sign_two_readings` reads; files no row itself.
    "sign_two_readings.py": "EVALUATE",
    # ROADMAP 2.404 r2: files the BOXED accidentals' own-ink `owner: accidental_ink` claims from its line on the page-wide pass (`page_pass.CALLS`).
    "not_a_note_first.py": "GATHER",
    # ROADMAP 2.269 step 1: files `unit: page_ink` `Q.CLAIMED_AREA` rows from its hook line in `gather.gather()`.
    "page_claim_names.py": "GATHER",
    # ROADMAP 2.378 stage 4c (flag OMR_HEADER_OWN_INK, default ON): files `unit: page_ink` `Q.CLAIMED_AREA` rows from its hook lines in `gather.gather()`, and hands the header readers the raster minus the barline / earlier marks' ink.
    "header_ink.py": "GATHER",
    # ROADMAP 2.378 stage 6c (flag OMR_BRACKET_OWN_INK, default ON since 2026-12-06): files the bracket's `Q.CLAIMED_AREA` rows (the branch lifted out of `gather_page_claims`) and a `unit: page_ink` companion naming the mark's own page strokes, from its one call line in `gather.gather()`.
    "bracket_ink.py": "GATHER",
    # ROADMAP 2.378 stage 6a (flag OMR_GATHER_LEDGER, default ON): the one driver of the page-wide claims; `gather.gather()` calls it under the flag (OFF = the same call lines) and the replay calls it; files no row, the ledger it fills is in memory.
    "page_pass.py": "GATHER",
    # ROADMAP 2.378 stage 5 (flag OMR_WORD_OWN_INK, default ON since 2026-12-03): the PURE naming of a printed word's own letters as page strokes (`name_letters`); `gather.gather_page_claims` calls it and files the result on the word's claim row.
    "word_ink.py": "GATHER",
    "word_ink_5c.py": "GATHER",
    "rest_flag.py": "ADJUDICATE",           # 2.567 (flag OMR_REST_NEVER_ON_A_FLAG, default ON): the pure question "is this rest box's ink the flag hanging from the free end of a stem that carries a notehead?", called by `adjudicators/family_precision._rest_is_the_flag_of_a_stem`
    "ink_attachment.py": "GATHER",          # 2.288 r4: pure shared questions of the stroke map (what the ink hangs from, which side of its line, two long verticals), called by GATHER readers
    # ROADMAP 2.240 step 2: files `Q.PAGE_MARK_OWNER` / `Q.PAGE_SPAN` from its one hook line in `gather.gather()`.
    "page_owner.py": "GATHER",
    "adjudicate.py": "ADJUDICATE", "groups.py": "ADJUDICATE",
    "evaluate.py": "EVALUATE", "consequences.py": "EVALUATE",
    "infer.py": "INFER", "inferences.py": "INFER",
    "export.py": "EXPORT",
    "export_unison.py": "EXPORT",    # ROADMAP 2.175: writes a head with a stem each way as two notes (Q.UNISON_VOICES)
    # ⚠️ ROADMAP 3.1. `lilypond.py` is a SECOND RENDERER over `export.py`'s
    # own `build()`/`_pair_arcs`/`_place_wedges` -- it calls those rather
    # than reading any `Q.*` quantity itself (`_accessors()`'s scan of it
    # finds no `rec.value`/`ev.observe`-shaped call at all), so registering
    # it "EXPORT" contributes zero new sites to the wiring graph and is safe
    # by construction. It still has to be in ONE of the two lists or
    # `unaccounted_modules()` reports it, the same guard that caught
    # `positions.py` on the day it landed.
    "lilypond.py": "EXPORT",
    # ROADMAP 2.642 (switch LANDED ON 2026-12-24): the LilyPond writer's tremolo suffix, called from
    # `lilypond.py` on an event `build()` already made; reads no `Q.*`.
    "no_writer_marks.py": "EXPORT",
    "pipeline.py": "HARNESS", "record.py": "HARNESS",
    # ⚠️ ROADMAP 3.2 (first half). `weight_routing.py` runs BEFORE `gather()`
    # -- it classifies the PDF and picks a checkpoint, then hands its
    # classification into `gather_input_domain` so `Q.INPUT_DOMAIN` is filed
    # from the SAME evidence rather than a second, independently re-run
    # classification. Like `pipeline.py` it orchestrates rather than reading
    # a `Q.*` quantity through `Evidence` (`_accessors()`'s scan finds no
    # `ev.rows`/`ev.value`-shaped call in it), so it is HARNESS for the same
    # reason `pipeline.py` is, not a stage with its own row of the table.
    "weight_routing.py": "HARNESS",
    # ⚠️ ROADMAP 4.2. `movements.py` holds the one real accessor call this
    # module makes (`spans_from_evidence`'s `ev.rows(Q.MOVEMENT_SPANS, ...)`),
    # and it is called from ADJUDICATE (`rhythm.py`, `header.py`) -- its
    # other functions (`spans_from_result`, `split_result`, `export_each`,
    # the parser, the membership tests) read a loaded record's plain dict or
    # take no `Evidence`/`Log` at all, so `_accessors()`'s scan finds nothing
    # in them to attribute to any other stage.
    "movements.py": "ADJUDICATE",
}
ORDER = ["GATHER", "ADJUDICATE", "EVALUATE", "INFER", "EXPORT", "HARNESS"]

#: Staged modules that are deliberately NOT a stage — instruments that REPORT
#: on quantities without consuming them, and the package marker.
#:
#: ⚠️⚠️ `STAGE_OF_FILE` is a HAND LIST keyed on filename, so a new staged
#: module is silently skipped and every quantity only it reads reads as
#: UNREAD. `unaccounted_modules()` closes that: every `.py` under `staged/`
#: must be in one list or the other, and `--check` fails otherwise. An earlier
#: draft guarded this with a separate `INSTRUMENTS` frozenset, which was an
#: EQUIVALENT MUTANT — the stage map already skipped those files, so the
#: exclusion could never change an answer. Deleted rather than left as
#: decoration.
NOT_A_STAGE = frozenset({
    "inventory.py", "health.py", "wiring.py", "gather_coverage.py",
    # ROADMAP 2.118: the detailed re-gather report. Reads a saved record, the
    # exporter's own report and the MusicXML; runs no stage, decides nothing.
    "regather_report.py",
    # ROADMAP 2.606. The place map between two scans of one engraving (pocket Litolff imslp984073 -> full-size imslp575951):
    # carries a place from one page render to the other; files no row, names no quantity, decides nothing.
    "plate_map.py",
    "check_helpers.py", "margins.py", "judged.py",
    # ⚠️ ROADMAP 2.114. Pure helpers for `gather.gather_second_hollow` (the flag, the class list, box matching): files no row, names
    # no quantity, so it is neither a reader nor a decider.
    "second_hollow.py",
    # ROADMAP 2.172. Pure helpers for `gather.gather_detector_views` (the flag, the views, the phase median, the family-aware merge): files no row,
    # names no quantity; the rows are `gather_detector_views`'s own.
    "detector_views.py",
    # ROADMAP 2.179. Pure helpers for `gather.gather_stem_end_heads` (the flag, orphan stems, the stem-end window, the candidate pick):
    # files no row, names no quantity; the rows are `gather_stem_end_heads`'s own.
    "stem_end_heads.py",
    # ROADMAP 2.737 rules 1 and 2 (rule 1 OMR_BOX_KEEPS_ONLY_ITS_OWN_INK default ON 2026-12-31 (Sean); rule 2, the lone-note second look, has its own switch): pure; the second looks and `notehead_precision` ask it
    "box_own_ink.py",
    # ROADMAP 2.268 (trial). Pure helpers for `gather.gather_dyad_head_rescue`; files no row, names no quantity.
    "dyad_head_rescue.py",
    # ROADMAP 2.603 (`OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, ON). Pure helpers for `gather.gather_page_own_hollow_heads` (the flag, the page's
    # pictures, the likeness, the nevers): files no row, names no quantity; the rows are `gather_page_own_hollow_heads`'s own.
    "page_own_hollow_heads.py",
    # ROADMAP 2.300. Pure geometry for the second's stem join (`stem_value._stem_of_a_second`) and the one-stem grouping
    # (`rhythm.adjudicate_event`, `voicing.group_chords_in_measure`): files no row, names no quantity, decides nothing.
    "one_chord.py",
    # ROADMAP 2.306 / 2.78. Pure helper: a staff's family from verdicts already filed (`Q.INSTRUMENT`, `Q.SLOT_INDEX`, `Q.CLEF`), read by
    # `stem_value._staff_family` and `export`; files no row, decides nothing of its own.
    "staff_family.py",
    # ROADMAP 2.375. Pure helper: a head's stem by the ink it touches, over the stroke views `stem_value.adjudicate_head_stem` builds from
    # `Q.STROKE` / `Q.STROKE_OWNER`; files no row, names no quantity, decides nothing of its own.
    "stem_ink_join.py",
    # ROADMAP 2.376. Pure numpy/cv2 helper: the barline's own ink (`attach` at the barline step, `unclaimed` for the page-wide clef reader); files no row, names no quantity.
    "barline_ink.py",
    # ROADMAP 2.195. Pure numpy/cv2 helpers for `gather.gather_stroke_map` (the run analysis, the local staff): files no row, names no quantity.
    "stroke_map.py",
    # ROADMAP 2.202. Pure helpers for `rhythm._beams_from_strokes` (a stroke's role by its measured fields, what a beam box stands on, the strokes
    # at a stem's tip): files no row, names no quantity, decides nothing; the decision is `adjudicate_duration`'s.
    "beam_strokes.py",
    "stem_strokes.py",
    # ROADMAP 2.205. Pure helpers for `adjudicators/stroke_owner.py` (the claim order, the family shapes, one owner per stroke): files no row,
    # names no quantity; the decision is `adjudicate_stroke_owner`'s.
    "stroke_owner.py",
    # ROADMAP 2.245. Pure: a detector box against its own class's printed size (`head_box_misfit`), read by
    # `adjudicate_notehead_is_not_a_notehead` and `adjudicators/stroke_owner`; files no row, names no quantity.
    "box_kind.py",
    # ROADMAP 2.372. Pure: a rest's ink height and a head box's height against the size its kind never leaves, read by `rhythm` and
    # `adjudicate_notehead_is_not_a_notehead`; files no row, names no quantity.
    "symbol_size.py",
    # lane-arcs-claim-1029. Pure helpers for `gather.gather_arc_claim`, `adjudicate_arc_kind` and the exporter's anchored slurs: files no row, names no quantity.
    "arc_claim.py",
    # ROADMAP 2.223. Pure helpers for `adjudicate_wedge_anchor`'s page-wide hairpin binding (OMR_HAIRPIN_BIND_PAGEWIDE): files no row.
    "hairpin_bind.py",
    # ROADMAP 2.274 step 2: pure helpers for `adjudicators/page_arc.adjudicate_page_arc_binding` and the exporter's page-arc plan (the flag, the curve detail, the plan); files no row.
    "page_arc_bind.py",
    # ROADMAP 2.608: pure helpers and the switch (`OMR_ARC_OPEN_END_FROM_ITS_LINE`, default ON (landed 2026-12-22)) for an arc end the page binder leaves open -- the tip and
    # its ink for `page_arcs.gather_page_arcs`, the rule for `page_arc_bind.closest_binder`; files no row of its own.
    "arc_open_end.py",
    # ROADMAP 2.621: pure helpers and the switch (`OMR_ARC_SEEN_NOT_JOINED_DRAWN`, default ON) for the exporter's arc line seen and not joined -- drawn
    # once as a blue dashed curve with its kind open (`export._draw_seen_not_joined`); files no row of its own.
    "arc_seen_not_joined.py",
    # ROADMAP 2.709: pure helpers and the switch (`OMR_TRACED_SLUR_WRITTEN_AT_ITS_BEATS`, default ON, landing run 12) for a traced curve the binder wrote as no slur, written
    # at its two tips' beats (`export._traced_slurs_at_beats`); files no row of its own.
    "traced_slur_at_beats.py",
    # ROADMAP 2.637: pure rules and the switch (`OMR_TIE_OR_SLUR_JUDGED_BY_INK`, LANDED ON 2026-12-24) for a tie or slur judged by its ink -- read by
    # `ownership._ties_and_slurs_judged_by_ink` (the page arc pass's last step) and the exporter's guessed arc words; files no row of its own.
    "tie_or_slur_by_ink.py",
    # ROADMAP 2.651: the pure rule and the switch (`OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT`, LANDED ON 2026-12-24) for a tie across the barline between two
    # notes beyond the staff, judged by each note's own ledger lines -- read by `ownership._page_binding`; files no row of its own.
    "far_tie_by_ledger_count.py",
    # ROADMAP 2.629: pure rules and the switch (`OMR_STACCATO_DOT_ON_ITS_OWN`, LANDED ON 2026-12-23, default ON) for a staccato dot standing on its own and the head nearest it,
    # read by `rhythm._staccato_on_its_own` and `export._place_dot_role_marks`; files no row of its own.
    "staccato_ink.py",
    # ROADMAP 2.640: pure rules and the switch (`OMR_SEEN_AND_NOT_WRITTEN_GETS_A_RED_WORD`, LANDED ON 2026-12-24) for the exporter's red word at the spot of a mark seen
    # and not written (`export._file_seen_not_written`, the LilyPond twin `lilypond._attach_seen_mark_words`); files no row of its own.
    "seen_not_written.py",
    # ROADMAP 2.736 / 2.738: the pure rules and four switches (`OMR_SOLID_HEAD_WRITTEN_OR_MARKED`, `OMR_RED_WORD_IN_ITS_OWN_PART`, `OMR_HELD_STAFF_ALWAYS_SHOWN`,
    # `OMR_SILENT_EXITS_COUNTED`, all built 2026-12-29, default ON 2026-12-31 (Sean)) for "the last stage may not drop ink without saying so" (`export._file_solid_heads`,
    # `_file_dropped_heads`, `_held_out_marked`, the report's `silent_exits`, the LilyPond twin); reads page rows, files no row of its own.
    "ink_at_export.py",
    # ROADMAP 2.715: the pure placement and the switch (`OMR_MARK_WRITTEN_AT_ITS_NOTE`, default ON) for a dynamic or word written at the note it is printed with
    # (`export._part_xml`, the LilyPond twin `lilypond._collect_bars`); reads page rows, files no row of its own.
    "mark_place.py",
    # ROADMAP 2.721: the pure rules and the switch (`OMR_SMALL_PRINT_RULES`, default ON since 2026-12-29) of six small engraving rules, read by `text.adjudicate_dynamic_gap_owner`,
    # `text.adjudicate_direction`, `rhythm._rest_ruling`, `rhythm.rest_is_arc_ink` and the exporter; reads no record, files no row of its own.
    "small_rules.py",
    # ROADMAP 2.594: pure helpers and the switches (`OMR_NOT_DROPPED_*`, default ON since 2026-12-17) for the exporter's 'nothing we had in hand is dropped without a trace'; files no row.
    "not_dropped.py",
    # ROADMAP 2.719: pure (a mark's place and the notes near it in; its note out) for `adjudicators/note_mark_binding.adjudicate_note_mark_binding`, and for
    # `note_mark_ink`, which asks it which notes a mark could belong to; files no row.
    "note_mark_binding.py",
    # ROADMAP 2.458: pure helpers for `adjudicators/tremolo_binding.adjudicate_tremolo_binding` and the exporter's slash tremolos (the flag, the binder, the plan); files no row.
    "tremolo_note.py",
    # ROADMAP 2.672: pure helpers and the switch (`OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH`, default ON, landed 2026-12-26) for `adjudicators/held_chord_ties.adjudicate_held_chord_tie`
    # and the exporter's `_held_chord_tie_pairs`; files no row of its own.
    "held_chord_ties.py",
    # ROADMAP 2.697: the two pure rules, the page binding's last step and the switch (`OMR_CHORD_TWO_TIES_READ_AS_A_PAIR`, ON since landing run 11, 2026-12-27) for "a chord's two ties are read as
    # a pair": it marks runs of `Q.PAGE_ARC_BINDING` (called from `ownership.adjudicate_page_arc_binding`) and its entries go in `Q.HELD_CHORD_TIE`; files no row of its own.
    # ROADMAP 2.759: also the one guard of the later curve rules (`OMR_ARC_NEVER_WRITTEN_ON_INK_HELD_UNREAD`, default ON 2027-01-01): puts back a run a rule wrote onto a head held back as unread; files no row.
    "chord_tie_pair.py",
    # ROADMAP 2.726: three pure slur rules, their page steps and three switches (`OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES`, `OMR_ARC_PAIR_ONE_SLUR_PER_PLAYER`,
    # `OMR_ARC_TO_A_CHANGED_SIGN_IS_A_SLUR`, all default ON 2026-12-31 (Sean)): it marks runs of `Q.PAGE_ARC_BINDING` (called from `ownership.adjudicate_page_arc_binding`); files no row of its own.
    "arc_with_its_neighbours.py",
    # ROADMAP 2.728: four slur rules, the last steps of the page arc pass, and their switches (`OMR_ARC_IN_PIECES_IS_ONE_CURVE`, `OMR_ARC_ENDS_ON_THE_NOTE_ITS_TIP_STANDS_OVER`,
    # `OMR_ARC_NEVER_SHARES_ONLY_ONE_END`, `OMR_ARC_SAME_OUTER_NOTE_IS_A_TIE`, default ON 2026-12-31 (Sean) except the pieces and tip rules, OFF): marks runs of `Q.PAGE_ARC_BINDING`; files no row of its own.
    "arc_whole_curve.py",
    # ROADMAP 2.734: the switch (`OMR_ARC_BOUND_FIRST_THEN_NAMED`, default ON 2027-01-01) and pure helpers of the arc pass's tie-or-slur step and `export._record_tie_spans`; files no row of its own.
    "arc_named_after.py",
    # ROADMAP 2.254. The OMR_HAIRPIN_REACH flag (read by `gather.gather_wedge_boxes` and `ownership._wedge_page_binding`): files no row.
    "hairpin_reach.py",
    # ROADMAP 2.698. A hairpin read as two strokes meeting at a point (switch `OMR_HAIRPIN_READ_BY_TWO_STROKES`, ON since landing run 16; it replaces the one-piece
    # reader): pure readers called from `gather.gather_wedge_boxes`, whose rows (`Q.WEDGE_BOX`) carry what they read; files no row of its own.
    "hairpin_strokes.py",
    # ROADMAP 2.188. The shared lane report: replays a saved record OFF vs ON and counts the exported file; runs no stage of
    # its own, files no row, decides nothing.
    "lane_report.py",
    # ROADMAP 2.244. The combined lane run: base / each flag alone / all through `lane_report`'s arm worker; files no row,
    # names no quantity, decides nothing.
    "one_test.py",
    # ROADMAP 2.440. The counter-kinds registry: labels every export counter a real LOSS or BOOKKEEPING for the reports that print
    # them; files no row, names no quantity, decides nothing.
    "counter_kinds.py",
    # ROADMAP 2.464. The red-bar reasons readout: counts unread / red / partial bars per plate with the stage and reason of the first loss;
    # reads the export's report, files no row, names no quantity, decides nothing.
    "red_bar_reasons.py",
    # ROADMAP 2.231. The master cell map: freezes / loads / compares what `pipeline.prepare_pages` cut (before GATHER);
    # files no row, names no quantity, decides nothing.
    "cell_map.py",
    # ROADMAP 2.236. The capture readout: re-runs `stroke_owner` over saved GATHER rows and counts page ink by claim state;
    # files no row, names no quantity it writes, decides nothing.
    "claim_readout.py",
    # ROADMAP 2.286. The note-conservation command: replays saved GATHER rows to EXPORT and prints where every read head/rest went;
    # reads the export's report, files no row, names no quantity, decides nothing.
    "conservation.py",
    # ROADMAP 2.316. Printed notes and arcs, not boxes: the census over the detector's head boxes by what the exporter did with each, and the arcs row from the
    # export report; a tapped export that stamps and unstamps each `<note>`; files no row, names no quantity it writes, decides nothing, changes no byte of the file.
    "counted_marks.py",
    # ROADMAP 2.385. The lost-notes ranking counts a note only on evidence (Sean's judged marks, his hand-labelled page): EXPORT over a saved record through
    # `counted_marks.tapped_export`, then a table; files no row, names no quantity it writes, decides nothing, changes no byte of the file.
    "lost_notes_rank.py",
    # ROADMAP 2.371 r2. Who owns this ink: one read-only question over the page claims, the stroke owner's verdicts and later readers' use (the census
    # and the arc binder call it); files no row, decides nothing.
    "ink_owner.py",
    # ROADMAP 2.295. The judged-claims replay: Sean's answers about what a boxed ink IS, replayed over a saved slice's page ledger;
    # reads the ledger canvas, files no row, names no quantity, decides nothing.
    "judged_claims.py",
    # ROADMAP 2.475. Sean's answered bars (pitch, value, rest, ties, slurs) scored against a written file BY PLACE, OFF -> ON: reads MusicXML and the
    # truth copies under data/hand-truth/bars; files no row, names no quantity, decides nothing, changes no exported byte.
    "bar_truth.py",
    # ROADMAP 2.601. The loss ledger: every item of Sean's bar truth a saved read loses, with the stage, reader and reason it was first lost, read from the
    # saved read's files (its `companion` command reads truth pages outside the frozen sample through lane_report's arm worker); files no row, names no
    # quantity, decides nothing, changes no exported byte.
    "loss_ledger.py",
    # ROADMAP 2.676. The case book: Sean's answered bars, each with the saved GATHER rows of its slice, re-decided by the real stages in child
    # processes (switch unset / ON) and scored against his truth; files no row, names no quantity it writes, decides nothing, changes no exported byte.
    "case_book.py",
    # ROADMAP 2.765. "Does it work?": Sean's answered pages re-decided from a real read's saved GATHER rows (case_book's `decide`), scored by
    # `bar_truth`, switch on against off; swaps rows between two real reads for a few GATHER switches, decides nothing, changes no exported byte.
    "does_it_work.py",
    # ROADMAP 2.526. Sean's judged answers scored against a written file BY PLACE (`judged score-file`), OFF -> ON: reads MusicXML, the judged index and
    # the arm's page boxes; files no row, names no quantity, decides nothing, changes no exported byte.
    "judged_file.py",
    # ROADMAP 2.241. The claim-order check beside the capture readout: reads the same claims and asks whether the earliest READ layer
    # owns each piece of ink; files no row, names no quantity, decides nothing.
    "claim_order.py",
    # ROADMAP 2.679. The note journey: every note of Sean's answered bars followed through every stage of a SAVED read (its record's rows, its written
    # file, the bar-truth scorer's items, the loss ledger's matching); files no row, names no quantity it writes, decides nothing, changes no exported byte.
    "note_journey.py",
    # ROADMAP 2.378 stage 3. The bench: replays ONE saved page under a claim order (a fresh process per order) and compares the written file, Sean's judged marks and the
    # stroke owner's page settle between two orders; files no row, names no quantity, decides nothing, changes no default.
    "claim_order_bench.py",
    # ROADMAP 2.378 stage 4b. The one-page replay: re-runs the barline claim and the page-wide header readers on ONE saved page into a scratch record and hands it to
    # the bench's reporter; test tooling only -- the pipeline never imports it, it names no quantity of its own and changes no default.
    "claim_order_replay.py",
    # ROADMAP 2.378 stage 6b. One mark read twice, told apart from two different marks meeting: a count of the candidates a saved page settle dump lists, by `claim_order.same_mark`;
    # test tooling -- the pipeline never imports it, it files no row, names no quantity and decides nothing.
    "claim_order_marks.py",
    # ROADMAP 2.277. Claimed ink is final: the PURE measurement (the share of a box's own ink another claim holds; copies by position as one mark);
    # files no row, names no quantity, decides nothing (the stroke owner records it, the precision rules read it).
    "claim_final.py",
    # ROADMAP 2.284. The page ledger: pure helpers -- the cell-stroke -> page-stroke link `gather.gather_stroke_map` files on `Q.STROKE`, and the one
    # settle per page stroke `adjudicators/stroke_owner` reads; files no row, names no quantity, decides nothing of its own.
    "page_ledger.py",
    "record_coverage.py", "reach.py", "__init__.py", "__main__.py",
    # ROADMAP 2.331 step 3. The generated data-flow map (`docs/data-flow.md`): reads the SOURCE of every stage, calls the flag predicates under
    # the defaults, files no row and decides nothing (`DERIVED_CHECK = True`). `reach.live_producers` / `reason_words` use its derivation.
    "flow_map.py",
    # ROADMAP 2.650 round 1. The provenance registry and table (`python3 -m tools.omr.staged.provenance`): READS a saved record and its written
    # file and says, per written value, whether ink or a box answered; files no row, names no quantity to a stage, decides nothing (`DERIVED_CHECK = True`).
    "provenance.py",
    # ROADMAP 2.656. The account of every layer (`python3 -m tools.omr.staged.layers`): one row per mark through boxes, gather, adjudicate, evaluate,
    # infer and export, built from the read's own record and the exporter's filing, written beside the file at the end of every read; and its
    # page (`layers_page`). Both READ a finished read; they file no row, name no quantity to a stage, decide nothing (`DERIVED_CHECK = True`).
    "layers.py", "layers_page.py",
    # ROADMAP 2.656 r2. What the exporter files while it writes (every mark it handled, every bar, every decision of its own): the collector and
    # its pure helpers, called by `export`; reads no row, files none in the record, and no byte of the written file depends on it.
    "mark_ends.py",
    # ⚠️ ROADMAP 3.4. `review/server.py` is the STAGE REVIEW viewer: it
    # SHOWS a saved record to a human and writes his corrections to a
    # sidecar. It runs no stage and decides nothing — its export figures are
    # `export.to_musicxml`'s own, instrumented at run time — so registering
    # it here contributes zero sites to the wiring graph. ⚠️⚠️ AND THAT IS
    # THE POINT rather than a convenience: a viewer that READ a quantity
    # would make an UNREAD quantity read as LIVE, which is this tool's
    # question answered by its own instrument. It still has to be in ONE of
    # the two lists or `unaccounted_modules()` reports it — the guard that
    # caught `positions.py` on the day it landed, and it caught this file
    # too (run `python3 -m tools.omr.staged.reach --check` with this line
    # removed: exit 1, naming `review/server.py`).
    "server.py",
    # ⚠️ ROADMAP 3.4, the STAGE REVIEW (`review/`). These three run OUTSIDE
    # the pipeline: `human_evidence.py` turns a review sidecar into rows,
    # `rerun.py` replays ADJUDICATE→EXPORT over a saved record, `feedback.py`
    # writes the session-readable report. They NAME quantities — a human's
    # box, his stance on a verdict — in order to file and to report them, and
    # no stage is standing here, so registering them as stages would put a
    # reader on the wiring graph that the pipeline does not have.
    #
    # ⚠️ The one place a human row is actually CONSUMED is inside ADJUDICATE:
    # `adjudicators/notehead_precision.py` reads `Q.HUMAN_BOX_VERDICT`, and
    # the adjudicators package is a stage by directory. That is the CONNECT;
    # everything else a review pass produces is reported and applied by
    # nobody, on purpose.
    #
    # ⚠️ Registering them is not optional — `unaccounted_modules()` must
    # return empty and `--check` fails on a staged `.py` in neither list.
    # `__init__.py` is already named above and covers this package's marker
    # (the scan keys on the file NAME, not the path).
    "human_evidence.py", "rerun.py", "feedback.py",
    # ⚠️ `capture.py` is a DERIVED CHECK, like the six above it: it asks, per
    # notation family, whether the ink's SHAPE, its staff-grid POSITION and
    # the RASTER it was measured on are recorded. It names quantities in
    # order to audit them and reads none of them at runtime — the same reason
    # it declares `DERIVED_CHECK = True` for `wiring`'s DETAIL question,
    # which counted its mention of `staff_lines_erased` as a consumer.
    "capture.py",
    # ⚠️ `meaning.py` is the seventh derived check: what KIND of measurement
    # is a quantity, and may two of its rows be COMBINED. It names detail
    # keys and frame tokens in order to audit them and reads none of them at
    # run time, so it declares `DERIVED_CHECK = True` for the same reason
    # `capture.py` does.
    "meaning.py",
    # ⚠️ `brakes.py` is a DERIVED CHECK for the same reason: it asks whether a
    # REFUSAL's premise was written against a capability the staged
    # architecture has since grown, and it NAMES quantities and reasons in
    # order to audit them while reading none of them at run time. It declares
    # `DERIVED_CHECK = True` for `wiring`'s DETAIL question too. Registering it
    # here is not optional — `unaccounted_modules()` must return empty, and a
    # staged `.py` in neither list breaks it.
    #
    # ⚠️⚠️ THAT GUARD WAS A TEST AND NOT `--check`, AND IS NOW BOTH. The
    # brake audit found it by a mutation arm that removed this very line and
    # watched `reach --check` exit 0, and reported it rather than repairing
    # it; the measurement-meaning audit found the same gap independently.
    # `check()` now calls `unaccounted_modules()` and FAILS on an
    # unregistered module (proved with a stray `_orphan_probe.py`: exit 1
    # naming it, exit 0 once removed). ⚠️ THE TWO HALVES LANDED ON DIFFERENT
    # BRANCHES AND ONLY THIS MERGE HAS BOTH — the comment was true when
    # written and false the moment the trees met, which is exactly the
    # 'merged tree is the one thing nobody runs' hazard.
    "brakes.py",
    # ROADMAP 2.649. `stale_default_text.py` is a DERIVED CHECK (`DERIVED_CHECK = True`): it NAMES every `OMR_*` switch in order
    # to compare each default (found by CALLING the switch's own function) with the words written beside it, and reads no
    # quantity at run time.
    "stale_default_text.py",
    # ⚠️ `trace.py` is the ninth derived check, and the only one that is
    # PER-SUBJECT rather than aggregate: given a saved record and a subject
    # key it replays what each stage DID to that symbol, and given a family
    # it walks the stage funnel. Like the eight above it, it NAMES quantities
    # and reason words in order to audit them and reads none of them at run
    # time, so it declares `DERIVED_CHECK = True` for `wiring`'s DETAIL
    # question as well.
    #
    # ⚠️ REGISTERING IT HERE IS NOT OPTIONAL, and the control was run in both
    # directions rather than assumed: with `trace.py` on disk and this line
    # absent, `reach --check` exits 1 naming it; move the file aside and it
    # exits 0. That is the guard the brake audit's mutation arm asked for,
    # doing its job on the next module to arrive.
    "trace.py",
    # ⚠️ ROADMAP 1.5. `readout.py` is the STAGE READOUT: it READS a saved
    # record and prints what one stage produced per symbol, diffs two records
    # at GATHER+ADJUDICATE, and draws the page over the print. It runs no
    # stage and decides nothing -- the stage of a verdict is `trace`'s own
    # `stage_of_decider` -- and it names quantities only to show them, so it
    # declares `DERIVED_CHECK = True` like `trace.py`. Registered here because
    # the guard above tripped on it on arrival (`reach --check`: "UNREGISTERED
    # MODULE readout.py").
    "readout.py",
    # ⚠️ `check.py` (2026-09-22, plan §5 Phase 0.4b) is the tenth derived
    # check and folds the other nine plus `conventions.py`, `no_producer.py`,
    # `export_coverage.py` and `accuracy_record.py` into one open-findings
    # number. It calls their own `build()` / `report()` / `survey()` /
    # `check()` functions and reads none of their `Q.` quantities itself, so
    # it declares `DERIVED_CHECK = True` for `wiring`'s DETAIL question and
    # is registered here for the same reason as the nine above it: the
    # guard this comment sits beside is what a new, unregistered staged
    # module trips, proved on itself before this line existed.
    "check.py",
    # ⚠️ ROADMAP 1.1. `record_slim.py` is an OFFLINE MIGRATION TOOL, not a
    # pipeline stage or a derived check: it rewrites an already-written
    # record's `Q.INK` rows into the roadmap-1.1 summary form for a record
    # gathered before that default existed. It never imports `record.py`
    # (it re-derives the tiny bit of subject-string parsing it needs rather
    # than pull in the `Q`/`Evidence`/`Log` machinery) and reads no
    # quantity through `Evidence` -- it streams raw JSON with `ijson`. It is
    # registered here rather than left unaccounted for the same reason
    # `check.py` names: an unregistered staged module trips
    # `unaccounted_modules()`.
    "record_slim.py",
    # ⚠️ ROADMAP 1.1b. `record_io.py` is the record FILE's spelling and
    # nothing else: it pools the verdict id lists (`considered`/`basis`/
    # `correlated`) that a system-scoped read repeats per verdict and
    # expands them again on load. It reads no quantity, names no quantity
    # and no detail key, and touches no `Log` -- `pool_id_lists` takes the
    # dict `Log.to_json` already produced. Registered here for the reason
    # the four entries above give: the guard tripped on it on arrival (the
    # fast tier's `test_brakes.py::test_reach_accounts_for_this_module` and
    # `check` both went red), which is that guard doing its job.
    "record_io.py",
    # ROADMAP 2.249: `run_meter.py` times the stages and pages of a run and reads its RSS; it reads no quantity and
    # touches no `Log` (the CLI stamps its summary into `provenance["run"]`).
    "run_meter.py",
    # ⚠️ ROADMAP 0.5 / 3.4b-check. `producers.py` DECLARES the out-of-pipeline
    # producers (`review/human_evidence.py` today) and reads none of `record.Q`
    # at run time itself -- it walks THEIR AST for a literal `Q.X` argument,
    # the same way `inventory._gather_sites` walks `gather.py`'s. Registering
    # it as a stage would make `survey()` scan IT for `.observe`/`.abstain`/
    # read calls, which it makes none of, and would risk exactly the trap this
    # comment warns about elsewhere in this file: a module that NAMES a
    # quantity in order to report on it is not a consumer of it. It still has
    # to be in one of the two lists or `unaccounted_modules()` reports it.
    "producers.py",
    # ⚠️ ROADMAP 1.2b / 3.3 (second half). `budget.py` is a per-page TIME
    # ESTIMATE, not a pipeline stage or a derived check: it multiplies a
    # page count by constants CLAUDE.md §5b already names and returns
    # seconds. It reads no `Q.*` quantity and touches no `Record`/`Log` at
    # all -- `estimate_job_budget_s`'s only input is an integer. Registered
    # here for the reason every entry above gives: an unregistered staged
    # `.py` trips `unaccounted_modules()`, the guard that caught
    # `positions.py` on arrival.
    "budget.py",
    # ⚠️ ROADMAP 2.39. `geometry.py` is the shared STANDARD-notehead-box
    # helper (constants + pure arithmetic), imported by both GATHER
    # (`gather.py`) and ADJUDICATE (`adjudicators/notehead_precision.py`) so
    # the box's size cannot drift between the two stages. It reads no
    # `Q.*` quantity and touches no `Record`/`Log`/`Evidence` at all --
    # `standard_head_box`'s only inputs are three floats a CALLER already
    # read off the record. Registered here for the reason every entry above
    # gives: an unregistered staged `.py` trips `unaccounted_modules()`.
    "geometry.py",
    # ROADMAP 2.107. `letter_look.py` is PURE (ink in, a reading out: no log, no
    # cell, no quantity named) -- `gather.gather_letter_look` is its stage;
    # `letter_look_report.py` READS a saved record to count and show what the
    # look did, and runs no stage.
    "letter_look.py", "letter_look_report.py",
    # ROADMAP 2.150b. `rest_ink.py` is PURE (a staff-erased ink mask and boxes in, numbers out: no log, no cell, no
    # quantity named) -- `gather.gather_rest_ink_contact` is its stage; `family_precision` reads only its flag.
    "rest_ink.py",
    # ROADMAP 2.588. `word_near_miss.py` is PURE (readings, a word, an ink raster and staves in; a match, echoes or a yes/no out: no log,
    # no cell, no quantity named) -- `gather.gather_direction_words` (via `_word_ink_echoes`) and ADJUDICATE `text._near_miss_words` /
    # `text._ink_echo_words` are its stages, and they declare what they read and file.
    "word_near_miss.py",
    # ROADMAP 2.602 r2. `word_admission.py` is PURE (a page's READ words, its staves and the reader's info in; the words kept, mended or moved
    # and a note per candidate out: no log, no cell, no quantity named) -- `gather.gather_direction_words` is its stage.
    "word_admission.py",
    # ROADMAP 2.707. `text_marks_claim.py` is PURE (rasters, boxes and header reads in; an agreed meter, a letter mask and ink shares out: no log, no
    # cell, no quantity named) -- `gather.gather_text_meter_claims` and `gather.gather_text_word_echo_claims` are its stages (switch
    # `OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK`, ON since landing run 16).
    "text_marks_claim.py",
    # ROADMAP 2.710. `letter_molds.py` is PURE (rasters, the readings' boxes and the claim rows' pixels in; clean copies, molds and fits out: no log, no
    # cell, no quantity named) -- `gather.gather_letter_mold_page` and `gather.gather_letter_mold_fills` are its stages, `adjudicators/text._letter_mold_words`
    # reads its rows (switch `OMR_LETTER_MOLDS_FILL`, ON since landing run 16); r3's "a 2": `gather.gather_letter_mold_players` and `text._letter_mold_players`
    # (switch `OMR_LETTER_MOLDS_TWO_PLAYERS`, ON since landing run 16).
    "letter_molds.py",
    # ROADMAP 2.722. `page_words.py` is PURE (the page's pictures, its staff lines and the text readers' words in; sure words, patterns, fits and refused
    # places out: no log, no cell, no quantity named) -- `gather.gather_direction_words` and `gather.gather_page_word_fills` are its stages (switch
    # `OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE`, default ON 2027-01-01).
    "page_words.py",
    # ROADMAP 2.756 r2. `word_store.py` reads pages for their words and keeps the word cuts on disk: no log, no quantity named -- `gather.gather_word_store`
    # is its stage (switch `OMR_WORDS_LEARNED_FROM_THE_WHOLE_SCORE`, default ON 2027-01-01).
    "word_store.py",
    # ROADMAP 2.162 / 2.165. `bar_length.py` is the ONE bar-length helper: given a caller's log, cell and the standing
    # duration verdicts the caller already chose, it sums them per `Q.EVENT` (known / a range over narrowed candidates /
    # unknown). It writes nothing and runs no stage; its callers (ADJUDICATE `rhythm._bar_lengths_for`, EVALUATE
    # `consequences`) are the stages, and they declare what they read.
    "bar_length.py",
    # ROADMAP 2.165. `one_note.py` holds only the GATES of the one-note correction (a pure function of verdicts the caller
    # already chose: it writes nothing and runs no stage); EVALUATE `consequences.reconcile_duration` is the stage.
    "one_note.py",
    # ROADMAP 2.164. `head_oval.py` is PURE (a page raster and a box in, numbers out: no log, no cell, no quantity
    # named) -- `gather.gather_head_oval` is its stage; `notehead_precision` reads its constants and flag.
    "head_oval.py",
    # ROADMAP 2.220. `head_ink.py` is PURE (a page raster and a box in, a trimmed head and its slit out: no log, no cell, no quantity
    # named) -- `gather.gather_head_ink` is its stage; nothing reads it yet (milestone 1).
    "head_ink.py",
    # ROADMAP 2.248. `head_extent.py` is PURE (a page raster and a box in, the head's grown ink extent and an ink-centred position
    # out; no log, no cell, no quantity named) -- `gather.gather_notehead_positions` is its stage, behind OMR_HEAD_INK_EXTENT.
    "head_extent.py",
    # ROADMAP 2.252 r4. `head_hole_position.py` is PURE (a cell raster, a box and the grid in, a hole-read position out; no log, no
    # quantity named) -- `gather.gather_notehead_positions` is its stage, behind OMR_HEAD_HOLE_POSITION.
    "head_hole_position.py",
    # ROADMAP 2.516. `stacked_upper.py` is PURE (a page raster and two boxes in, the middle of the whole upper head or a refusal out; no log,
    # no cell, no quantity named) -- `gather.gather_notehead_positions` is its stage, behind OMR_STACKED_UPPER_SHARES_INK.
    "stacked_upper.py",
    # ROADMAP 2.593. `head_place_ink.py` is PURE (page ink, a column's seeds and the five lines at x in, a place per head or a refusal
    # out; no log, no cell, no quantity named) -- `gather.gather_notehead_positions` is its stage, behind OMR_HEAD_PLACE_FROM_INK (ON since 2026-12-19).
    "head_place_ink.py",
    # ROADMAP 2.593 r15. `head_place_second.py` is PURE on its GATHER side (page ink, a head's box and the five lines at it in, two witnesses'
    # steps out; no log, no quantity) and a pure ordering on its ADJUDICATE side -- `consequences._stacked_upper_verdict` is its stage,
    # riding OMR_HEAD_PLACE_FROM_INK (ON since 2026-12-19); r16: its facts are gathered by `gather.gather_head_place_second_look` (`Q.HEAD_PLACE_SECOND_LOOK`).
    "head_place_second.py",
    # ROADMAP 2.604. `stem_end_ledger_ink.py` is PURE (page ink, a head's box, the staff model's five rows in; the printed rungs out: no log,
    # no quantity) -- `gather.gather_stem_end_ledger_ink` is its GATHER stage (`Q.STEM_END_HEAD_LEDGER_INK`), and
    # `notehead_precision._stem_end_ledger_ink_kept` its ADJUDICATE reader; both read its flag (OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK, ON since 2026-12-21).
    "stem_end_ledger_ink.py",
    # ROADMAP 2.614. `half_note_heads_along_stem.py` reads a page's ink, stroke map and rows and returns a row per half-note box (no log
    # written by the reader itself) -- `gather.gather_half_note_heads_along_stem` is its GATHER stage (`Q.HALF_NOTE_HEADS_ALONG_STEM`) and
    # `adjudicators.position.adjudicate_half_note_head_place` its ADJUDICATE reader; behind OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM (ON).
    "half_note_heads_along_stem.py",
    # ROADMAP 2.625. `second_on_one_stem.py` is PURE (a `Q.HALF_NOTE_HEADS_ALONG_STEM` row's detail in, the one-stem second or None out; no
    # log, no quantity filed) -- read by `adjudicators.position.adjudicate_half_note_head_place`, `rhythm.adjudicate_event`,
    # `ownership._page_binding` and EXPORT's grouping; behind OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER (LANDED ON 2026-12-23, default ON).
    "second_on_one_stem.py",
    # ROADMAP 2.177. `meter_object.py` is PURE (a page raster, five line rows and a staff space in, an area out: no log, no cell, no
    # quantity named) -- `gather.gather_meter_object` is its stage; the refusals read its flag.
    "meter_object.py",
    # ROADMAP 2.181. `claims.py` is PURE (a raster and boxes in, numbers out; no log, no cell, no quantity named) --
    # `gather.gather_claimed_register` is its stage; `adjudicators/claimed_by.py` is the consult.
    "claims.py",
    # ROADMAP 2.542. `name_above.py` is PURE (a page raster, staff geometry and two crop readers in; a name or a refusal per staff out; the
    # flag): it files no row -- `gather.gather_name_above_staff` is its stage.
    "name_above.py",
    # ROADMAP 2.251. `clef_pagewide.py` is PURE (a page raster, a staff's five lines and a staff space in; candidates, names and the clef
    # in force out; no log, no quantity named) -- `gather.gather_clef_pagewide` is its stage, `consequences.restate_pitch` and the
    # exporter read its step-2 helpers.
    "clef_pagewide.py",
    # ROADMAP 2.186. `one_ink.py` is PURE (boxes in, a merge plan out; the flag, the READ bar, the guess candidates): it files no row and names
    # no quantity -- `gather.py` calls `merge` and files `detail.one_ink` on the rows it already files.
    "one_ink.py",
    # ROADMAP 2.187. `key_object.py` is PURE (a page raster, staff geometry and detector boxes in, a count and per-staff areas out); `gather.gather_key_object`
    # is its stage.
    "key_object.py",
    # ROADMAP 2.256. `key_header_ink.py` is PURE (the staff's `cv_key_object` claim rows and the marker slot count in, a raised slot count out; the
    # flag): it files no row and names no quantity -- `adjudicators/header._staff_reading` calls it.
    "key_header_ink.py",
    # ROADMAP 2.386. `stem_group_ink.py` is PURE (the cell's stroke views and head boxes in; the heads on a stem, a direction, a tip out; the flags): it
    # files no row and names no quantity -- `adjudicators/rhythm._project` (`Q.STEM_DIRECTION`) calls it.
    "stem_group_ink.py",
    # ROADMAP 2.380. `key_change.py` is PURE (measured marks in, a group reading out; a verdict value in, a staff's changes out; the flag): it
    # files no row -- `gather.gather_key_change` is its stage, `consequences.respell_accidental` and `export` read the verdict through it.
    "key_change.py",
    # ROADMAP 2.299. `key_kind_slots.py` is PURE (the staff's `cv_key_object` claim rows and its READ clef in; a kind, a count and a margin out; the flag):
    # it files no row and names no quantity -- `adjudicators/header._staff_reading` calls it.
    "key_kind_slots.py",
    # ROADMAP 2.190. `accidental_shape.py` is PURE (a raster and a box in, two corner stem strengths and a shape out; the flag, the READ bar, the
    # choice among the detector's own candidates): it files no row and names no quantity -- `gather._accidental_shape_detail` files it as
    # `detail.shape` on the ACCIDENTAL_STAFF_POSITION row, `adjudicate_accidental_owner` consumes it.
    "accidental_shape.py",
    # ROADMAP 2.201. `accidental_family.py` is PURE (strokes, a box and a staff space in; the mark's own extent, its type and the guess it carries out; the
    # flag): it files no row and names no quantity -- `gather.gather_accidental_family` sets it on the detection, `gather_accidental_positions` files it as
    # `detail.family` on the ACCIDENTAL_STAFF_POSITION row, `adjudicate_accidental_owner` and `export.one_ink_guess_of` consume it.
    "accidental_family.py",
    # ROADMAP 2.638. `sign_by_its_ink.py` is PURE (a cell's ink, a box, a family reading and the five lines at x in; the sign's readings and the
    # note level with it out; the flag): it files no row -- `gather.gather_sign_own_ink` files `Q.SIGN_OWN_INK`, `adjudicators/sign_by_its_ink`
    # decides `Q.SIGN_BY_ITS_INK`, `export.sign_by_its_ink_guess_of` writes it, behind OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE (LANDED ON 2026-12-24).
    "sign_by_its_ink.py",
    # ROADMAP 2.653. `ink_shape_layer.py` is PURE (a page's ink, its staff-line ink, its boxes and a staff space in; each mark's own ink, its shape
    # check and the sign before each note out): it reads no record, no file and no switch, files no row and names no quantity --
    # `sign_before_note_ink.gather_signs_before_notes` calls it and files `Q.SIGN_BEFORE_NOTE_INK`, behind OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK (LANDED ON 2026-12-25).
    "ink_shape_layer.py",
    # ROADMAP 2.671. `part_transposition.py` is PURE (a margin label's text, a staff's instrument, clef, part mates and keys in; the pitch a
    # name prints, a staff's transposition, the interval table and a written note's sounding pitch out): it reads no record and files no
    # row -- `adjudicators/part_transposition` files `Q.TRANSPOSITION_NAMED`, `consequences.carry_part_transposition` files
    # `Q.PART_TRANSPOSITION`, behind OMR_PART_TRANSPOSITION_FROM_ITS_NAME (default ON, landed 2026-12-26).
    "part_transposition.py",
    # ROADMAP 2.687. `note_ink.py` is PURE (a page's ink, its staves, its barline columns and the boxes kept as heads in; each
    # note put together by its ink out -- the stem, the heads whose ink it touches, what hangs at its free end, and every other
    # box whose ink is that stem's): it reads no record, no file and no switch, files no row and names no quantity --
    # `note_stems.file_page` calls it and files `Q.NOTE_STEM` / `Q.NOTE_STEM_AT`, behind OMR_NOTE_STEMS_BY_INK (round 2, default ON).
    "note_ink.py",
    # ROADMAP 2.669 rule 3. `sign_height_ink.py` is PURE (rows in, one height out; the flag): it files no row --
    # `adjudicators/ownership._sign_height_of` reads `Q.SIGN_BEFORE_NOTE_INK` and calls it, behind OMR_SIGN_HEIGHT_FROM_INK (built OFF).
    "sign_height_ink.py",
    # ROADMAP 2.730 rule 1. PURE (written heads in; which middle head to leave out and which pair to mark out) with the switch
    # `OMR_SAME_SIDE_STEP_NEVER_BOTH` (default ON 2026-12-31 (Sean)), read by `export._apply_same_side`; files no row.
    "same_side.py",
    # ROADMAP 2.730 rule 2. PURE (a mark's ink and the notes' ink in; whether it has no tail and which note it stands at out) with the switch
    # `OMR_STACCATO_WEDGE_IS_NEVER_A_REST` (default ON 2026-12-31 (Sean)), read by `adjudicators/family_precision` and `export._place_wedge_staccatos`; files no row.
    "wedge_not_a_rest.py",
})


def unaccounted_modules() -> list:
    """Staged modules in neither `STAGE_OF_FILE` nor `NOT_A_STAGE`."""
    root = pathlib.Path(__file__).resolve().parent
    out = []
    for p in sorted(root.rglob("*.py")):
        if p.name.startswith("test_"):
            continue
        if p.parent.name == "adjudicators":
            continue          # the whole package is ADJUDICATE, by directory
        if p.name in STAGE_OF_FILE or p.name in NOT_A_STAGE:
            continue
        out.append(str(p.relative_to(root)))
    return out


def _accessors() -> Tuple[Dict[str, int], Dict[str, int]]:
    """(read, write) -> {method name: index of its `quantity` argument}.

    ⚠️ DERIVED from the classes, and the INDEX is derived too. `observe` and
    `abstain` take `subject` first; assuming index 0 makes every gather site
    read as unresolved and every quantity as a GHOST.
    """
    read: Dict[str, int] = {}
    write: Dict[str, int] = {}
    for mname in ("tools.omr.staged.record", "tools.omr.staged.adjudicate",
                  "tools.omr.staged.export"):
        mod = importlib.import_module(mname)
        for _, cls in inspect.getmembers(mod, inspect.isclass):
            if cls.__module__ != mname:
                continue
            for name, fn in inspect.getmembers(cls, inspect.isfunction):
                if name.startswith("_"):
                    continue
                try:
                    params = [p for p in inspect.signature(fn).parameters
                              if p != "self"]
                except (TypeError, ValueError):
                    continue
                if "quantity" not in params:
                    continue
                (write if name in ("observe", "abstain") else read)[name] = \
                    params.index("quantity")
    return read, write


def _q_values() -> Dict[str, str]:
    return {k: v for k, v in vars(Q).items()
            if isinstance(v, str) and not k.startswith("_")}


def survey() -> dict:
    by_attr = _q_values()
    values = set(by_attr.values())
    read_at, write_at = _accessors()

    def qname(node):
        if (isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name)
                and node.value.id == "Q" and node.attr in by_attr):
            return by_attr[node.attr]
        if isinstance(node, ast.Constant) and node.value in values:
            return node.value
        return None

    produced: Dict[str, Set[str]] = collections.defaultdict(set)
    declared: Dict[str, Set[str]] = collections.defaultdict(set)
    read: Dict[str, Set[str]] = collections.defaultdict(set)
    sites: Dict[str, Set[str]] = collections.defaultdict(set)
    unresolved = []

    root = pathlib.Path(__file__).resolve().parent
    files = [p for p in sorted(root.rglob("*.py"))
             if not p.name.startswith("test_")]
    for path in files:
        stage = ("ADJUDICATE" if path.parent.name == "adjudicators"
                 else STAGE_OF_FILE.get(path.name))
        if stage is None:
            continue
        for node in ast.walk(ast.parse(path.read_text())):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Attribute):
                continue
            attr = node.func.attr
            table = write_at if attr in write_at else (read_at if attr in read_at else None)
            if table is None:
                continue
            idx = table[attr]
            if len(node.args) <= idx:
                unresolved.append(f"{path.name}:{node.lineno} .{attr}(<kwarg>)")
                continue
            q = qname(node.args[idx])
            if q is None:
                unresolved.append(f"{path.name}:{node.lineno} .{attr}(<expr>)")
                continue
            site = f"{path.name}:{node.lineno}"
            if attr == "observe":
                produced[q].add(stage); sites[q].add(site)
            elif attr == "abstain":
                declared[q].add(stage)
            else:
                read[q].add(stage); sites[q].add(site)

    # VERDICTS are produced too: a decision produces its own quantity, a
    # consequence produces its effect, and both DECLARE what they consume.
    from . import adjudicate, evaluate
    importlib.import_module("tools.omr.staged.adjudicators")
    importlib.import_module("tools.omr.staged.consequences")
    importlib.import_module("tools.omr.staged.inferences")
    for quantity, spec in adjudicate.REGISTRY.items():
        produced[quantity].add("ADJUDICATE")
        for want in spec.wants:
            declared[want].add("ADJUDICATE")
    for rule in evaluate.RULES:
        produced[rule.effect].add("EVALUATE")
        declared[rule.cause].add("EVALUATE")
    from . import infer
    for rule in getattr(infer, "RULES", []):
        for q in getattr(rule, "reads", ()):
            read[q].add("INFER")

    rows = []
    for _, q in sorted(by_attr.items(), key=lambda kv: kv[1]):
        p, d, r = produced.get(q, set()), declared.get(q, set()), read.get(q, set())
        if not p and not d:
            state = "GHOST"
        elif not r:
            state = "UNREAD"
        elif not (r - {"GATHER"}):
            state = "GATHER_ONLY"
        else:
            state = "LIVE"
        rows.append({"quantity": q, "state": state, "produced": sorted(p),
                     "declared": sorted(d), "read": sorted(r),
                     "sites": sorted(sites.get(q, ()))[:4]})

    return {
        "rows": rows,
        "unresolved": unresolved,
        "controls": {
            "read_accessors": sorted(read_at),
            "write_accessors": sorted(write_at),
            "quantities": len(by_attr),
            "with_a_producer": sum(1 for r in rows if r["produced"]),
            "with_a_reader": sum(1 for r in rows if r["read"]),
            "quantity_stage_read_pairs": sum(len(v) for v in read.values()),
            "files_walked": len(files),
        },
    }


def live_producers(analysis=None) -> list:
    """ROADMAP 2.331 step 3: every quantity a STAGE reads that has no producer LIVE UNDER THE DEFAULT FLAGS.

    `survey()` above counts a `wants` line or an abstention as a producer (`declared`), and a producer behind a default-off flag as live -- which
    is how `Q.CLEF_LOCATED` read as LIVE after its only producer was retired. This asks the stricter question with `flow_map`'s derivation:
    a producer is a real `observe` site reached with every `OMR_*` flag at its default, a registered decision, an EVALUATE effect or an INFER
    collapse. Returns `[{quantity, status, consumers, producers_off, why}]`; `status` is `READ-BUT-NEVER-FILED` or `ONLY-BEHIND-AN-OFF-FLAG`.
    A quantity filed only by a human reader outside the pipeline (`producers.OUT_OF_PIPELINE`) is a design, not a finding, and is left out.
    `analysis` is a `flow_map.Analysis` (a throwaway tree in the control); default: this tree."""
    from . import flow_map as FM
    if analysis is None:
        b = FM.build()
        an, fs = b.an, b.fs
    else:
        an, fs = analysis, FM.facts(analysis)
    out = []
    for f in fs.values():
        if not FM.is_starved(f):
            continue
        out.append({"quantity": f.q, "status": f.status,
                    "consumers": sorted({s.where for s in f.reads_live if s.stage in FM._PIPE}) + [f"infer:{r}" for r in f.infer_reads],
                    "producers_off": sorted({s.where for s in f.observe_dead}),
                    "why": sorted({an.site_why(s) for s in f.observe_dead})})
    return out


def reason_words(analysis=None) -> list:
    """ROADMAP 2.331 step 3: every literal reason word a live consumer tests that no stage can still return under the default flags (a literal,
    or a module constant holding it, reached by default; an f-string reason counts by its fixed prefix). `[{word, kind, tested_at, made_at}]`."""
    from . import flow_map as FM
    an = analysis if analysis is not None else FM.build().an
    return [{"word": g.word, "kind": g.kind, "tested_at": g.tested_at, "made_at": g.made_at} for g in FM.reason_gaps(an)]


def _report(s: dict, check: bool) -> int:
    rows = s["rows"]
    print("═══ DOES EVERY QUANTITY REACH A CONSUMER? ═══════════════════════")
    bad = [r for r in rows if r["state"] != "LIVE"]
    for state, blurb in (("GHOST", "in Q, produced by nothing and declared by nobody"),
                         ("UNREAD", "produced, and NOTHING anywhere reads it"),
                         ("GATHER_ONLY", "read only inside GATHER")):
        group = [r for r in rows if r["state"] == state]
        print(f"\n{state} — {blurb} ({len(group)})")
        if not group:
            print("   none")
        for r in group:
            mark = "  " if r["quantity"] in KNOWN_GAPS else "⚠️"
            print(f" {mark} {r['quantity']:30} produced {','.join(r['produced']) or '—':22}"
                  f" read {','.join(r['read']) or '—'}")

    unaccounted = [r["quantity"] for r in bad if r["quantity"] not in KNOWN_GAPS]
    reported = {r["quantity"] for r in bad}
    stale = [q for q in KNOWN_GAPS if q not in reported]

    c = s["controls"]
    print("\n── POSITIVE CONTROLS (a zero means the question did not run) ──")
    for k in ("quantities", "with_a_producer", "with_a_reader",
              "quantity_stage_read_pairs", "files_walked"):
        print(f"   {k:24} {c[k]}")
    print(f"   read accessors derived   {len(c['read_accessors'])} {c['read_accessors']}")
    print(f"   write accessors derived  {len(c['write_accessors'])} {c['write_accessors']}")
    print(f"   call sites unresolved    {len(s['unresolved'])}")

    # ⚠️⚠️ THE MODULE ROSTER, WHICH THIS CHECK PROMISED TO ENFORCE AND DID
    # NOT. `NOT_A_STAGE`'s own comment says *"every `.py` under `staged/` must
    # be in one list or the other, and `--check` fails otherwise"* — and until
    # 2026-09-17 `unaccounted_modules()` was called by NOTHING but
    # `test_staged_reach.py:61`, so the CHECK exited 0 on an unregistered
    # module while the docstring said it would not. `STAGE_OF_FILE` is a HAND
    # LIST keyed on filename, so an unregistered staged module makes every
    # quantity only it reads read as UNREAD — the exact silent failure this
    # roster exists to prevent. CLAUDE.md's *a rule described in a docstring
    # and never built*, inside a derived check; found by the
    # measurement-meaning audit, which tripped it with its own new module.
    orphan_modules = unaccounted_modules()

    print(f"\n── {len(bad)} not LIVE, {len(unaccounted)} unaccounted, "
          f"{len(stale)} stale gap entries, "
          f"{len(orphan_modules)} unregistered modules")
    for q in unaccounted:
        print(f"   ⚠️ UNACCOUNTED {q}")
    for q in stale:
        print(f"   ⚠️ STALE GAP   {q} — nothing reports it any more; delete the entry")
    for m in orphan_modules:
        print(f"   ⚠️ UNREGISTERED MODULE {m} — put it in `STAGE_OF_FILE` or "
              f"`NOT_A_STAGE`; until then every quantity only it reads counts "
              f"as UNREAD")

    if c["with_a_reader"] == 0 or c["quantity_stage_read_pairs"] == 0:
        print("\n⚠️ POSITIVE CONTROL AT ZERO — the question did not run.")
        return 2
    return 1 if check and (unaccounted or stale or orphan_modules) else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--live", action="store_true",
                    help="ROADMAP 2.331: quantities read with no producer live under the default flags, and dead reason words")
    args = ap.parse_args(argv)
    if args.live:
        lp, rw = live_producers(), reason_words()
        print(f"═══ READ, WITH NO PRODUCER LIVE UNDER THE DEFAULT FLAGS ({len(lp)}) ═══")
        for r in lp:
            print(f"  {r['quantity']:28} {r['status']:26} read at {', '.join(r['consumers'][:4])}"
                  + (f"  | filed only at {', '.join(r['producers_off'][:3])}" if r["producers_off"] else ""))
        print(f"═══ REASON WORDS TESTED THAT NO DECIDER CAN RETURN ({len(rw)}) ═══")
        for r in rw:
            print(f"  {r['word']:36} {r['kind']:34} tested at {', '.join(r['tested_at'][:3])}")
        return 1 if (lp or rw) else 0
    s = survey()
    if args.json:
        print(json.dumps(s, indent=2))
        return 0
    return _report(s, args.check)


if __name__ == "__main__":
    sys.exit(main())
