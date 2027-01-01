"""*Is this really one?* — asked ONCE PER GATHERED FAMILY. ROADMAP 3.4g.

⚠️⚠️ WHY THIS FILE EXISTS, MEASURED, AND IT IS A PERSON WHO MEASURED IT.
Sean's first stage-review pass on Litolff Beethoven 5 p3 `staff/3/0/9`
(ROADMAP 3.4, 2026-09-23) marked 23 boxes as *nothing*. **Eighteen of them
reached no stage at all** — `ledgerLine` ×11, `arpeggiato` ×3,
`accidentalFlat` ×2, `accidentalNatural`, `restQuarter` — not because the
rows were lost but because `adjudicate_notehead_is_not_a_notehead` was the
whole pipeline's only "is this really one" question and it is asked of
NOTEHEADS. A reader whose reading is filed and then read by nobody is the
ABSENT/DECLINED collapse `record.py` exists to prevent, happening to the
person the project calls its cheapest evidence.

So: one decision per gathered family, each declaring `Q.HUMAN_BOX_VERDICT` and
each reading it through `notehead_precision._human_not_a_symbol` — the SAME
function, imported, never a second copy. A second parser of the human
vocabulary is how `not_a_symbol` comes to mean two things, which is the
argument `human_evidence.human_says`'s own docstring makes about `split(":")`.

⚠️⚠️ SIX OF THE SEVEN ARE HUMAN-ONLY, AND THAT IS A STATEMENT ABOUT THE
EVIDENCE, NOT A PLACEHOLDER. "Shape from the class, role from the geometry"
(DECISIONS 2026-09-23) says a geometric rule must come from a CONVENTION
somebody can state and a measurement somebody has made. Exactly one family
has both today: Sean gave the ledger line's convention in the same sitting
(*"often a staff line, a bar line or extra ink"*), and §LEDGER below measures
it on three records. For a rest, an arc, a dynamic letter, an articulation, an
accidental and an arpeggiato, nobody has stated one and nothing has been
measured, so these decisions refuse on a human witness and on nothing else.
Inventing a shape test per family to make the file look symmetrical would be
seven unmeasured defaults shipped at once.

⚠️ WHAT EACH REFUSAL REACHES IS NOT THE SAME, AND THE DIFFERENCES ARE STATED
RATHER THAN EVENED OUT. `rest` stops a `<rest>` being written, `arc` stops a
`<slur>`/`<tie>`, `articulation` stops an `<articulations>` entry, `dynamic`
stops a letter being spelled into a word, `ledger` stops a rung being counted
in ADJUDICATE's own ladder. `arpeggiato` reaches the EXPORT CENSUS AND
NOTHING ELSE, because the family reaches no file today at all
(`gather_coverage.FAMILY_TO_Q` maps it to `None`); what the decision buys is
precisely that a human's *nothing* lands on the record as a verdict he can be
shown, instead of on no stage — which is the whole of 3.4g's gate and is
worth saying plainly rather than dressing up. `accidental` was in the same
position when this file was written; since roadmap 2.7 landed (2026-09-27)
its refusal is also read by `adjudicate_accidental_owner`, so a refused
accidental owns no notehead and no `<accidental>` is written for it.

⚠️ THE DOMAIN OF THREE OF THEM IS CLASS-NARROWED, and `adjudicate.
DecisionSpec.subjects_classed` records why: `ledger`, `accidental` and
`arpeggiato` have NO quantity of their own, so their only domain is
`Q.GLYPH_BOX`, whose rows are every detection on the page.

─────────────────────────────────────────────────────────────────────────────
§LEDGER — the one family with a convention and a measurement
─────────────────────────────────────────────────────────────────────────────

Sean, 2026-09-23 (`docs/DECISIONS.md`): a LEDGER LINE stands OUTSIDE the
staff, at a whole number of spaces beyond the top or bottom line, short and
horizontal; a `ledgerLine` box lying on a staff line's y is a staff-line
fragment, a tall one is a barline or a stem, and neither is a ledger line.

Three candidate rules follow from that sentence. All three were measured on
the three records BEFORE any of them was written — `benchmarks/
omr-family-refusals-2026-09/probe/ledger_geometry.py`, 17,313 `ledgerLine`
boxes, every one of them carrying a page frame — and they came out very
differently:

  `on_a_staff_line`    SHIPS. The box's centre lands within
                       `ON_A_STAFF_LINE_TOL_SPACES` of one of the staff's own
                       five lines. Reach 1,215 of 1,878 / 4,709 of 7,617 /
                       1,409 of 7,818 — and 1,059 / 4,011 / 1,125 of those are
                       INSIDE the staff band, where the convention says a
                       ledger line cannot be at all.

  `tall_not_a_rung`    SHIPS, and its population is tiny and honest about it:
                       7 / 22 / 8 boxes of 17,313 stand taller than half a
                       staff space. ⚠️ THE ASPECT ARM SEAN'S WORDING SUGGESTS
                       — taller than wide, i.e. a barline or a stem — IS DEAD:
                       **0 of 17,313** boxes are taller than wide (max aspect
                       0.40 / 0.78 / 0.57). The detector never draws a
                       `ledgerLine` box around a whole barline; when it fires
                       on barline ink it draws a SHORT HORIZONTAL SLICE of it,
                       which no proportion test can separate from a rung. So
                       the arm is not written — a rule that cannot fire is not
                       a conservative rule, it is an unmeasured one wearing a
                       zero.

  `not_at_a_rung_step` MEASURED AND HELD BACK (`RUNG_STEP_SHIPS = False`),
                       exactly the `notehead_precision.UNLADDERED_SHIPS`
                       precedent. Over the boxes that are unambiguously
                       outside the staff (at least 1.25 spaces clear of the
                       outer line, so the nearest rung is always within half a
                       space and the number measured is scatter), the offset
                       from the nearest rung step is **very nearly UNIFORM on
                       Litolff**: p5/p50/p95 = 0.075 / 0.330 / 0.470 spaces on
                       p1-p4 and 0.073 / 0.285 / 0.470 on the whole movement,
                       on a lattice whose half-period IS 0.5. A uniform
                       distribution over the lattice carries no signal: the
                       measurement cannot tell a rung from anything else,
                       and a rule read off it would refuse 522 / 1,945 boxes
                       on evidence that is indistinguishable from noise.
                       ⚠️ Breitkopf's SAME measurement is peaked (p50 0.135,
                       p25 0.070), so the lattice is resolvable on that plate
                       and not on this one — which is a fact about the
                       registration of `Q.STAFF_LINES` against a MERGING
                       bitonal plate, not about the convention. `rhythm.py`
                       records the same cause in its own tolerance: a scanned
                       staff tilts and bows 8-17 page px, *up to a whole
                       STEP*, and a whole step is half the rung lattice.
                       The signal is computed on every ledger box and recorded
                       in `detail["rung_step_signal"]` so the finding stays on
                       the record; it sets no value.

⚠️ THE TOLERANCE IS DERIVED AND NOT CHOSEN. `ON_A_STAFF_LINE_TOL_SPACES` is
the p75 of the MEASURED gap between a `ledgerLine` box's centre and its
nearest modelled staff line, over the boxes INSIDE the staff band — the one
population where the ink can only be a staff-line fragment, so the number is
registration scatter and nothing else. That p75 is 0.245 / 0.235 / 0.162
spaces on the three records; 0.25 is the smallest round value covering all
three. See `ON_A_STAFF_LINE_TOL_SPACES` for why it cannot reach a real rung.

§LEDGER, 3.4g-2 — SEAN'S TWO CONVENTIONS (2026-09-24, on 13 crops)
─────────────────────────────────────────────────────────────────────────────
*"the ledger lines will only be on the outside of the staff and only happen
if there are actual notes in the staff"* — `[C90]` and `[C91]` in
`docs/engraving-conventions.md`. Two reasons join the three above:

  `inside_the_staff`     the box's centre lies in the band between line 1
                         and line 5. Subsumes `on_a_staff_line` for the
                         inner lines, which now reaches only a box just
                         OUTSIDE an outer line; catches the "middle of the
                         staff" boxes no line tolerance could (crops 1, 10).
  `no_head_on_the_rung`  no notehead box in the same cell x-overlaps the
                         rung within `HEAD_NEAR_TOL_SPACES` (a measured p95),
                         and none stands farther OUT than it.

and `tall_not_a_rung` now requires that no head's box INTERSECTS the rung's:
its one miss on the print (crop 9) was a real rung whose box had swallowed
the head standing on it. Crops 3 and 9 — the two real rungs the 3.4g rules
refused or would have — are KEPT; the 13 crops are pinned as fixtures in
`tests/test_staged_family_refusals.py`. Measurement and crops:
`benchmarks/omr-family-refusals-2026-09/FINDINGS.md` §3.4g-2.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Tuple

from ..adjudicate import Evidence, Mode, Ruling, decision
from ..record import ABSTAIN, Kind, Outcome, Q, Scope, Subject
from .. import geometry as _geom
from .. import margins as _margins
from .. import one_ink as _one_ink
from .. import rest_ink as _rest_ink
from .. import wedge_not_a_rest as _wedge
from . import key_slots as _key_slots
from . import inside_meter as _inside_meter
from . import claimed_by as _claimed_by
from . import claim_final as _claim_final
from . import ink_consult as _ink_consult
from . import letter_cover as _letter_cover
from . import stroke_owner as _stroke_owner
from .notehead_precision import (HUMAN_OTHER_STAFF, HUMAN_REFUSAL_REASONS,
                                 CELL_EDGE_TOLERANCE_PAGE_PX,
                                 _same_mark_centres,
                                 # higher wins: detector confidence first, then the LOWER glyph index -- one
                                 # tie-break for rests and noteheads, so two glyphs judging each other agree
                                 _notehead_duplicate_priority as _rest_duplicate_priority,
                                 _human_not_a_symbol as _human_says_no)
# ⚠️ ONE STAFF-STEP CONVENTION IN THE PIPELINE, IMPORTED NOT RESTATED. Bottom
# line 0, top line 8, one step per half space, up positive, measured in PAGE
# pixels. `rhythm.py` owns it because `adjudicate_notehead_is_a_whole_rest`
# needed it first; a second copy here is how the two would come to disagree
# about which line is zero. ⚠️ THIS FILE DOES NOT EDIT `rhythm.py` (lane
# 2.12b-cal holds its rest ruling); it reads one geometry helper.
from .rhythm import _staff_step
# ROADMAP 2.33(c): the SAME stem-attachment overlap test
# `adjudicate_stem_direction` uses to find a notehead's own stems -- box
# overlap, no tolerance (`_stems_on`'s own docstring: the two populations
# separate with nothing between them). Imported, not re-derived, for the
# same reason `_staff_step` is.
from .rhythm import _stems_on

# ─────────────────────────────────────────────────────────────────────────────
# §LEDGER — the constants, every one of them measured. See the module
# docstring for the measurement and `benchmarks/omr-family-refusals-2026-09/`
# for the probe that made it and the crops that adjudicate it.
# ─────────────────────────────────────────────────────────────────────────────

#: A staff's five lines as STAFF STEPS in `_staff_step`'s frame.
_LINE_STEPS = (0.0, 2.0, 4.0, 6.0, 8.0)
#: The staff band, in the same frame. A ledger line cannot be inside it.
_BAND_TOP_STEP = 8.0

#: How close a `ledgerLine` box's centre must come to a staff line before it
#: is a staff-line fragment rather than a rung, in STAFF SPACES.
#:
#: ⚠️ DERIVED: the p75 of the measured centre-to-nearest-line gap over the
#: boxes INSIDE the staff band on the three records — 0.245 (beethoven5-p1-p4)
#: / 0.235 (litolff whole) / 0.162 (breitkopf whole). 0.25 is the smallest
#: round value that covers all three.
#:
#: ⚠️ IT CANNOT REACH A REAL RUNG, and that is the bound that matters. The
#: first legal rung stands ONE WHOLE SPACE beyond the outer line, so this
#: tolerance is FOUR TIMES clear of it; the largest registration error
#: `rhythm.py` measures on this plate is a whole STEP (0.5 spaces), still
#: half the distance to the first rung. The positive control the tests pin is
#: exactly that box: a rung one space below line 1 with a head on it is NOT
#: refused.
ON_A_STAFF_LINE_TOL_SPACES = 0.25

#: A `ledgerLine` box taller than this many staff spaces is not a rung.
#:
#: ⚠️ REACH 7 / 22 / 8 of 17,313, and the smallness is the point rather than
#: an embarrassment: the height distribution is p50 0.28, p95 0.37, p99 0.41
#: on all three records, so 0.5 sits well past the population's own tail and
#: catches only ink that is the wrong SHAPE for a rung. ⚠️ See the module
#: docstring for the arm that is NOT here: taller-than-wide fires 0 of 17,313.
TALL_MIN_HEIGHT_SPACES = 0.5

#: How close to a whole number of spaces beyond the outer line a rung must
#: sit, for `not_at_a_rung_step`. ⚠️ THE RULE IS HELD BACK — see
#: `RUNG_STEP_SHIPS` — and this constant exists so the signal it records is
#: reproducible, not so the rule can be turned on without re-measuring.
RUNG_STEP_TOL_SPACES = 0.25

#: ⚠️⚠️ MEASURED AND HELD BACK, 2026-09-23, on all three records. The offset
#: from the nearest rung step is very nearly UNIFORM over the lattice on
#: Litolff (p5/p50/p95 0.073 / 0.285 / 0.470 spaces on a lattice of
#: half-period 0.5), so the measurement carries no signal there at all and a
#: rule read off it would refuse 1,945 of 7,617 boxes on noise. It IS peaked
#: on Breitkopf (p50 0.135), which says the cause is the registration of
#: `Q.STAFF_LINES` against a MERGING plate rather than the convention.
#: "Print before default" (CLAUDE.md §2 rule 5) forbids shipping it on the
#: strength of the convention alone. The signal is computed on every ledger
#: box and recorded in `detail["rung_step_signal"]`; it sets no value. What
#: would have to change first: a staff-line model that follows the bow
#: (`OMR_CELL_LINE_TRACE` traces one per cell and this decision does not read
#: it), re-measured on Litolff, with the offset histogram peaked.
RUNG_STEP_SHIPS = False

#: ⚠️⚠️ SEAN'S SECOND CONVENTION, 2026-09-24 (`docs/DECISIONS.md`, ROADMAP
#: 3.4g-2, `[C91]`): *"only happen if there are actual notes in the staff"* —
#: a rung with no notehead on or near it is not a rung. How near is "near",
#: in STAFF SPACES of the cell's own frame, measured centre to centre between
#: the rung box and a notehead box that x-overlaps it in the same cell.
#:
#: ⚠️ DERIVED, NOT CHOSEN: the p95 of that distance over the rungs the 3.4g
#: rules KEEP (outside the band, off every line, rung-thick) —
#: **2.67 (beethoven5-p1-p4) / 2.67 (litolff whole) / 1.885 (breitkopf
#: whole)** spaces (`benchmarks/omr-family-refusals-2026-09/probe/
#: ledger_heads.py`, `out/ledger-heads*.json`). 2.75 is the smallest
#: quarter-space value covering all three, by the same arithmetic that made
#: `ON_A_STAFF_LINE_TOL_SPACES` 0.25.
#:
#: ⚠️ WHY A TAIL AS LONG AS TWO AND THREE-QUARTER SPACES AND NOT ONE: a note
#: three spaces beyond the staff prints three rungs and stands on the
#: outermost, so the innermost is two spaces from the only head that
#: x-overlaps it. The p95 is "how long is a ledger run on this plate", not
#: "how thick is a notehead". And past it — see `_heads_on_the_rung` — a head
#: FARTHER OUT than the rung is always its note, whatever the distance.
HEAD_NEAR_TOL_SPACES = 2.75

#: ⚠️⚠️ ROADMAP 3.4g-3 — THE SECOND WITNESS'S THRESHOLDS, on
#: `Q.LEDGER_INK_UNDER` (the ink fraction in a notehead-sized window on the
#: rung, stroke removed, off the staff-erased raster; `gather.
#: ledger_ink_under`). Sean, 2026-09-27: of the four rungs 3.4g-2 refused
#: `no_head_on_the_rung`, TWO were real rungs whose head the detector never
#: boxed — so "no boxed head" is *cannot tell*, and the paper decides.
#:
#:   KEPT (`ink_under_the_rung`)  under >= `LEDGER_INK_KEPT_MIN` AND
#:                                under - background >=
#:                                `LEDGER_INK_KEPT_CONTRAST_MIN`
#:   REFUSED (`no_head_on_the_rung`, two witnesses)
#:                                under <= `LEDGER_INK_REFUSED_MAX`
#:   otherwise                    the abstention stands
#:
#: ⚠️ MEASURED, NOT CHOSEN — `benchmarks/omr-family-refusals-2026-09/probe/
#: ledger_ink_hist.py` on a real arm gather of Litolff pdf pages 1-12
#: (4,947 ledger boxes; FINDINGS §3.4g-3). Positives = kept rungs with a
#: notehead box ON the rung (n 548); negatives = boxes refused
#: `inside_the_staff` / `on_a_staff_line` (n 3,821).
#:   * `LEDGER_INK_KEPT_MIN` 0.55 = the positives' p5 of `under` (0.574),
#:     floored to 0.05.
#:   * `LEDGER_INK_KEPT_CONTRAST_MIN` 0.10 = the positives' p5 of
#:     under - background (0.098), to 0.05. Together they keep 501 of 548
#:     positives (0.91).
#:   * `LEDGER_INK_REFUSED_MAX` 0.05: 0 of 548 positives read at or below it
#:     (their minimum is 0.076); 1,024 of 3,821 negatives do.
#: ⚠️ THE NEGATIVES CANNOT BOUND THE KEEP SIDE, and that is stated rather
#: than hidden: inside the band the erased raster still holds the staff's
#: own notes, so 23% of negatives clear both keep thresholds. The keep rule
#: is only ever applied to a box that is OUTSIDE the band, off every line,
#: rung-thick and has no boxed head — the population where a head-sized
#: blot of ink is least likely to be anything else. RED (the windows
#: swapped, background read as `under`): AUC 0.786 against 0.931 for the
#: real window, so the window measures something its neighbourhood does not.
LEDGER_INK_KEPT_MIN = 0.55
LEDGER_INK_KEPT_CONTRAST_MIN = 0.10
LEDGER_INK_REFUSED_MAX = 0.05


def _glyph_box_row(ev: Evidence):
    rows = ev.rows(Q.GLYPH_BOX)
    return rows[-1] if rows else None


# ─────────────────────────────────────────────────────────────────────────────
# §REST-DUPLICATE — ROADMAP 2.15. One physical rest, boxed more than once.
# ─────────────────────────────────────────────────────────────────────────────
#
# ⚠️⚠️ MEASURED, NOT THE WORK ORDER'S OWN GUESS. ROADMAP 2.15 said the two
# boxes of its own named example "overlap substantially"; the record
# disagrees. `glyph/2/1/0/7/0` / `.../1` (Brahms, provenance c19cbca7)
# measure IoU 0.16 -- moderate, not substantial -- and a crop of it
# (`benchmarks/omr-bar-sum-holdout-2026-09/out/print/r215-*`) shows ONE
# filled rectangle (a whole rest) with two detector boxes side by side, each
# covering roughly half of it: the SHATTERING plate (CLAUDE.md SS10)
# fragmented one mark's ink and the detector drew a box per fragment.
#
# The record's own IoU distribution, over every pair of rest glyphs with a
# STANDING decided `Q.DURATION` verdict in one cell on both documents
# (Brahms whole-movement 20260928T110702Z and the Litolff shared record --
# ⚠️ SUPERSESSION MUST BE RESOLVED FIRST: a naive read of `outcome ==
# "decided"` over every verdict row counts an EVALUATE-stage revision
# alongside the ADJUDICATE-stage reading it superseded as if they were two
# glyphs, and manufactured 214 fake "duplicates" -- all ONE subject twice --
# on the clean engraved control before that bug was found and fixed in the
# probe), splits into three populations, not one:
#
#   genuinely unrelated   IoU exactly 0.0 -- 1,284/1,713 same-class pairs on
#                         Brahms, 83/154 on Litolff. The smallest NONZERO
#                         pair the other direction (Litolff, 0.0019) is two
#                         boxes roughly 1,000 canonical units apart, one of
#                         them a misdetection nowhere near the other.
#   one mark, same class  ANY nonzero overlap, up to 0.71 on BOTH documents
#                         and never higher -- crops across that whole range
#                         (Brahms 0.05, 0.16, 0.37, 0.71) each show ONE
#                         rectangle, two boxes. No gap exists inside this
#                         population; the gap is between it and zero.
#   one mark, role-twin   DIFFERENT classes (`rest8th`/`rest16th` etc.), IoU
#                         clustered 0.80-1.00 on Brahms -- a crop shows one
#                         hook-shaped mark with both boxes drawn almost
#                         exactly on top of each other.
#
# So ONE threshold serves both same-class and different-class pairs: it
# sits inside the empty gap above "exactly 0" and above the Litolff noise
# floor (0.0019, 0.016) and below every crop-confirmed real pair (0.028 and
# up). ⚠️ `Q.DURATION` HAS NOT RUN YET at this point in `adjudicate.ORDER`
# (`Q.REST_IS_NOT_A_REST` is scheduled before it), so "do the two boxes
# AGREE" is read off the CLASS `Q.REST`/`Q.GLYPH_BOX` already filed at
# GATHER, never off a beats figure this decision cannot see -- which is
# also why this is not the second rest-slot geometry the module docstring
# warns against: it never asks what VALUE a box means, only whether two
# boxes are the same ink.
REST_DUPLICATE_IOU_MIN = 0.02


def _rest_box_iou(a: Any, b: Any) -> float:
    """IoU of two `Q.GLYPH_BOX` VALUE tuples `(class, x, y, w, h)`.

    ⚠️ CANONICAL, NOT PAGE PIXELS, and that is safe ONLY because both boxes
    come from `_cell_rest_boxes`'s domain -- the SAME cell. A canonical box
    is rescaled PER CELL (CLAUDE.md SS10: "a canonical cell frame cannot
    answer a cross-staff question"), so two boxes sharing one cell share one
    rescaling and the ratio is exact; comparing across cells this way would
    not be, and nothing here does. The arithmetic lives once, in
    `geometry.box_iou` (as `notehead_precision._notehead_box_iou` reads it).
    """
    return _geom.box_iou(a, b)


def _cell_rest_boxes(ev: Evidence, cell) -> Dict[Any, Any]:
    """Every rest glyph's `Q.GLYPH_BOX` row in THIS glyph's own cell, keyed
    by subject -- including this glyph's own.

    ⚠️ SAME CELL ONLY, `_ledger_rungs_in_cell`'s own rule (this module's
    §LEDGER docstring): the crop that makes a cell wide enough to hold a
    note also holds the rest ink a duplicate detection would fragment, and a
    physical mark that is genuinely one cell wide never needs a wider
    search. `Q.REST` names the domain, `Q.GLYPH_BOX` carries the geometry --
    two reads of two quantities already in `wants`, not a new one.
    """
    rest_subjects = {r.subject for r in
                     ev.rows(Q.REST, scope=Scope.SELF_AND_DESCENDANTS,
                             subject=cell)}
    out: Dict[Any, Any] = {}
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell):
        if r.subject in rest_subjects:
            out[r.subject] = r
    return out


def _duplicate_box_refusal(ev: Evidence, this_row, detail: Dict[str, Any]
                           ) -> Optional[Ruling]:
    """ROADMAP 2.15: is this box the SAME physical mark as another rest
    glyph the detector boxed in this cell?

    ⚠️ TWO OUTCOMES, SYMMETRIC BY CONSTRUCTION, NEVER A THIRD. Every glyph
    in an overlapping cluster runs this SAME rule over the SAME evidence
    (no shared state between calls), so:

    * a SAME-CLASS overlapping pair is one mark under two readings that
      would otherwise both reach EXPORT and both be summed -- ROADMAP
      2.15's whole complaint. The pair converges on exactly one survivor
      (`_rest_duplicate_priority`'s max) and the other is refused
      `rest_is_a_duplicate_box`.
    * a DIFFERENT-CLASS overlapping pair is one mark whose VALUE this
      decision cannot tell -- CLAUDE.md rule 8, "a fallback never converts
      cannot tell into an answer" -- so BOTH are refused. The bar loses
      this event's contribution; ROADMAP 2.8 holds the bar out if that now
      leaves it short, which is the right outcome for ink nobody could read
      to one value, and the right one FOR EXPORT to reach on its own
      (`export._place_notes` already honours a decided `Q.REST_IS_NOT_A_
      REST`, so no export-side change is needed for either outcome).

    A glyph that disagrees with ANY overlapping sibling is refused for the
    disagreement even if it would also have won a same-class comparison
    against a different sibling -- disagreement is the more conservative
    reading and wins.
    """
    cell = ev.subject.at(Kind.CELL)
    if cell is None:
        return None
    this_val = this_row.value
    if not isinstance(this_val, (list, tuple)) or len(this_val) != 5:
        return None
    this_class = this_val[0]
    this_priority = _rest_duplicate_priority(this_row)
    # ROADMAP 2.186 (`OMR_ONE_INK_ONE_MARK`): the merge at GATHER already settled which class of this ink stands. The box it ABSORBED is
    # refused as the duplicate it is (kept, refused, like every other refused box -- its glyph index is unchanged); the winner is not
    # compared with it. Pairs below the merge's IoU, and 2.172 view boxes, still reach the rule below.
    on = _one_ink.enabled()
    merged_away = (this_row.detail or {}).get("one_ink_absorbed_by") if on else None
    if merged_away:
        detail["duplicate_of_key"] = merged_away
        detail["one_ink_absorbed"] = True
        return Ruling(value=True, reason="rest_is_a_duplicate_box", used=(this_row.id,), detail=detail)

    disagreeing: List[str] = []
    better: Optional[Any] = None
    for subj, row in _cell_rest_boxes(ev, cell).items():
        if subj == ev.subject:
            continue
        if on and (row.detail or {}).get("one_ink_absorbed_by"):
            continue
        other_val = row.value
        if not isinstance(other_val, (list, tuple)) or len(other_val) != 5:
            continue
        if _rest_box_iou(this_val, other_val) < REST_DUPLICATE_IOU_MIN:
            continue
        if other_val[0] != this_class:
            disagreeing.append(row.id)
            continue
        if _rest_duplicate_priority(row) > this_priority:
            better = row

    if disagreeing:
        detail["duplicate_disagrees_with"] = list(disagreeing)
        return Ruling(value=True, reason="rest_is_a_duplicate_box",
                      used=(this_row.id,) + tuple(disagreeing), detail=detail)
    if better is not None:
        detail["duplicate_of"] = better.id
        return Ruling(value=True, reason="rest_is_a_duplicate_box",
                      used=(this_row.id, better.id), detail=detail)
    return None


# ─────────────────────────────────────────────────────────────────────────────
# §REST-PLACEMENT — ROADMAP 2.33. Sean, 2026-09-29
# (`docs/DECISIONS.md`, `benchmarks/omr-owner-domain-2026-09/
# PLACEMENT-CONVENTIONS.md` Rests row): *"whole and half [rests] will always
# be found geometrically near the horizontal middle of the bar -- I saw some
# false whole and half rests far off to one side"*, and *"I don't think rests
# are found as high as note heads on the ledger lines."* Narrowed and
# recalibrated across the same conversation, in order:
#
#   1. answering the first quote, Sean confirmed the CENTRING rule is for
#      WHOLE rests only: *"a whole rest = the bar, centred"*. Half and
#      smaller rests do NOT get a blanket off-centre refusal -- *"based upon
#      the other notes in a measure there will be a limited space
#      geometrically where the rest can be"*, i.e. a BEAT-SLOT rule keyed on
#      the bar's other events, not a bar-wide fraction. That fuller rule is
#      DESIGNED, not built -- see the docstring above
#      `_rest_overlaps_notehead_refusal` below for what is built instead and
#      why, and `benchmarks/omr-bar-sum-holdout-2026-09/FINDINGS.md` §20 for
#      the design written out in full.
#   2. answering the second quote with a numeric window (2.5 spaces beyond
#      the outer line), Sean added a correction from his own observation:
#      *"I did see some 8th note rests outside the staff but not nearly as
#      far as note heads."* So the window is PER REST CLASS, not one number
#      -- tight for whole/half/quarter (which this project has never seen
#      leave the staff at all) and wider for 8th-and-smaller (which Sean has
#      seen do it, displaced for a second voice, `REST_VOICE_DISPLACEMENT_
#      MIN_STEPS` in `rhythm.py`). CALIBRATED TO SEAN'S OBSERVATION, NOT
#      MEASURED -- no crop was pulled this pass (2026-09-29's process
#      decision: conceptual wiring, no crop batches); both tiers are
#      CONVENTION ASSUMED and are falsified by a print crop showing a
#      tight-tier rest genuinely printed beyond its own window, or a
#      wide-tier rest printed farther out than 2.5 spaces.
#   3. a THIRD, independent cause Sean named from his own crops: *"a notehead
#      looked a little bit like a whole note rest when the notehead was cut
#      in half by the image crop -- all examples where the rests were in a
#      staff above or below the main staff."* A notehead sliced by the
#      cell's own top or bottom edge leaves a flat black rectangle -- exactly
#      a `restWhole`/`restHBar` silhouette -- and it is a CROP ARTEFACT, not
#      a placement question, so it gets its own direct-cause refusal
#      (`_rest_clipped_by_crop_refusal`) rather than being folded into the
#      vertical window. The two overlap in what they catch (a fragment flush
#      against the edge is also, ordinarily, far beyond the staff), and both
#      are kept: the window is the geometric backstop, the crop check is the
#      named cause.
#
# ⚠️ ALL THREE RUN BEFORE `Q.GLYPH_OWNER`, STRUCTURALLY, NOT BY ANY GATE
# WRITTEN HERE. `adjudicate.ORDER` schedules `Q.REST_IS_NOT_A_REST` before
# `Q.GLYPH_OWNER` (the same slot `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` holds, and for
# the same reason: a question about what a box IS must be settled before the
# questions that assume the answer). So a rest this file refuses can never
# have a DECIDED `Q.GLYPH_OWNER` verdict on the record yet to contradict --
# there is nothing to fight, and no code here pretends otherwise by reading a
# verdict that cannot exist. `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` is the one
# exception: it runs BEFORE this file's rest checks (beside the ledger, ahead
# of `Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL`/`Q.REST_IS_NOT_A_REST` in `ORDER`),
# so `_rest_overlaps_notehead_refusal` below is a real CONNECTION to an
# already-decided verdict, not a guess about one still in flight.
# ─────────────────────────────────────────────────────────────────────────────

#: Rule 1 (restWhole only): how far a rest's centre may sit from the bar's
#: own horizontal centre, as a fraction of the FULL bar width, before it is
#: refused. 1/6 is "the middle third" stated geometrically -- the band
#: [1/3, 2/3] of the bar has half-width 1/6 around the centre -- the smallest
#: named fraction that reads as "near the middle" rather than a tuned number;
#: CLAUDE.md rule 5 ("print before default") is not violated because nothing
#: here defaults ON agreement with a reading, but see the module-level note
#: above: no crop confirms this exact fraction, so it is CONVENTION ASSUMED.
REST_WHOLE_CENTER_MAX_OFFSET_FRACTION = 1.0 / 6.0

#: Rule 2 (every rest class): how far beyond the staff band (`_beyond_spaces`,
#: the SAME "spaces past line 1 or line 5" measurement `_LEDGER` uses) a
#: rest's centre may sit before it is refused as belonging to some OTHER
#: staff's ink rather than a legitimate mark on this one.
#:
#: ⚠️⚠️ RECALIBRATED (manager, on review, before merge): the first cut put
#: whole/half/quarter/`restHNr`/`restHBar` all in one TIGHT (1.0-space)
#: tier. Too tight for two real cases: (1) a QUARTER rest, which -- like
#: 8th and smaller -- is displaced for a second voice and needs the SAME
#: room those classes get; (2) a displaced WHOLE or HALF rest, which in a
#: two-voice bar moves up to hang from a space clear ABOVE the staff, not
#: merely to the band's own edge. Three tiers now:
#:
#:   WIDE (2.5 spaces) -- 8th-and-smaller PLUS `restQuarter`, per Sean's own
#:   correction (*"I did see some 8th note rests outside the staff but not
#:   nearly as far as note heads"*): far enough to admit a genuinely
#:   displaced-voice rest (`REST_VOICE_DISPLACEMENT_MIN_STEPS` in
#:   `rhythm.py`, a DIFFERENT, narrower convention about which VOICE a rest
#:   belongs to, not which STAFF, and one that never leaves the staff band
#:   at all), short of how far a note on a ledger line goes (CLAUDE.md §10's
#:   Brahms C Horn 2, 4.5 spaces below its staff).
#:   MEDIUM (1.5 spaces) -- `restWhole`, `restHalf`, `restHBar` and the two
#:   remaining bar-filling long rests (`restDoubleWhole`, `restHNr`): wide
#:   enough for a displaced whole/half rest hanging one space clear of the
#:   staff, tighter than the 8th-and-smaller tier because this project has
#:   not observed one of these classes go as far as a displaced 8th rest.
#:
#: Unknown/unlisted classes fall back to MEDIUM -- the tightest tier still
#: named, now that `restQuarter` has moved to WIDE.
REST_VERTICAL_WIDE_BEYOND_SPACES = 2.5
REST_VERTICAL_MEDIUM_BEYOND_SPACES = 1.5
REST_VERTICAL_WIDE_CLASSES = frozenset((
    "rest8th", "rest16th", "rest32nd", "rest64th", "rest128th",
    "restQuarter",
))


def _rest_vertical_limit_spaces(cls: Any) -> float:
    name = str(cls).lower() if cls is not None else ""
    for wide in REST_VERTICAL_WIDE_CLASSES:
        if name == wide.lower():
            return REST_VERTICAL_WIDE_BEYOND_SPACES
    return REST_VERTICAL_MEDIUM_BEYOND_SPACES


#: Rule 3's overlap floor. ⚠️⚠️ CAUGHT BEFORE MERGE (manager, on review):
#: `REST_DUPLICATE_IOU_MIN` (0.02) is a REST-DUPLICATE floor, tuned for two
#: boxes fragmenting ONE mark on a SHATTERING plate -- it is UNSAFE for a
#: rest-vs-notehead pair, where a displaced voice's rest legitimately sits
#: right next to the OTHER voice's notehead (CLAUDE.md's own multi-voice
#: convention) and their boxes can touch without being one mark at all.
#: `notehead_precision._notehead_duplicate_box_refusal` (ROADMAP 2.30) faced
#: the SAME shape of unsafe-IoU-alone problem for a notehead/notehead pair
#: and fixed it with a SECOND, independent gate on top of a substantial
#: IoU: `_same_mark_centres` (imported, not restated) -- both boxes'
#: CENTRES must sit within `NOTEHEAD_DUPLICATE_MAX_DY_STAFF_SPACES` (0.25
#: space) vertically and `NOTEHEAD_DUPLICATE_MAX_DX_HEAD_WIDTHS` (0.5 head
#: widths) horizontally. This rule reuses that SAME centre test (one
#: physical mark reads as centred on itself, in ANY pair of overlapping
#: classes) and raises the IoU floor itself to 0.3 -- "substantial overlap",
#: not the near-zero floor that only had to clear REGISTRATION noise for a
#: fragmenting mark. Both gates must agree.
REST_NOTEHEAD_OVERLAP_IOU_MIN = 0.3


def _cell_box_page_px(ev: Evidence) -> Optional[List[float]]:
    """This bar's own page-pixel rectangle, `(x0, y0, x1, y1)`, or `None`.

    ⚠️ A DUPLICATE OF `notehead_precision._cell_box_page`, ON PURPOSE, THE
    SAME SHAPE AS `_cell_staff_space` ALREADY DUPLICATED BETWEEN THE TWO
    FILES. `inventory._never_read`'s AST walk follows a same-module helper
    call, and (since 2.27c) one hop through a `from . import X` MODULE
    import — but not a direct `from .module import name` NAME import, which
    is what importing the function itself would be. A cross-module import
    here would leave `Q.CELL_BOX` declared in `wants` and reported as never
    read, exactly the "inert declaration" `inventory --check` exists to
    catch — so the reader is one line, local, and real.
    """
    rows = ev.rows(Q.CELL_BOX, scope=Scope.SELF_AND_ANCESTORS)
    if not rows or not isinstance(rows[-1].value, (list, tuple)) \
            or len(rows[-1].value) != 4:
        return None
    return [float(v) for v in rows[-1].value]


def _rest_off_center_refusal(ev: Evidence, this_row, detail: Dict[str, Any]
                             ) -> Optional[Ruling]:
    """Rule 1: is this WHOLE rest's centre far from the bar's own centre?

    ⚠️ CALLER RESTRICTS TO `restWhole` -- see the section docstring, Sean's
    own narrowing. This function does not re-check the class.

    ⚠️ NO EVENT/VOICE READ, AND NONE IS NEEDED. `adjudicate.ORDER` places
    `Q.REST_IS_NOT_A_REST` before `Q.EVENT` and `Q.VOICES` (both want
    `Q.DURATION`, itself after this one), so this rule could not read either
    even if the convention wanted it to -- and Sean's own narrowing says it
    should not: a whole rest denoting one voice's silence for the WHOLE bar
    is centred regardless of what another voice is doing (a second voice's
    own rest is vertically, never horizontally, displaced -- rule 2 and
    `rhythm.py`'s `_rest_voice_side`).

    ⚠️ THE CELL FRAME HAS NO HORIZONTAL PAD. `measure_extractor`'s own cut
    grows the cell VERTICALLY only (its own module docstring: "bounded by
    adjacent barlines and the staff's vertical band (WITH SOME PADDING)" --
    the padding is named for the vertical band alone), so `Q.CELL_BOX`'s own
    [x0, x1] IS the bar's horizontal extent and no second measurement is
    invented here.
    """
    cell_box = _cell_box_page_px(ev)
    page_box = (this_row.detail or {}).get("bbox_page_px")
    if cell_box is None or not page_box or len(page_box) != 4:
        # ⚠️ DECLINED, NOT DEFAULTED -- no page frame for the bar or the
        # glyph, no opinion (the same shape `_clipped_fragment` returns
        # `False` for a missing frame).
        return None
    bx0, _by0, bx1, _by1 = cell_box
    rx0, _ry0, rx1, _ry1 = page_box
    # ⚠️ Manager check 2026-09-30: a system's FIRST bar also holds the
    # clef/key/meter header, and a whole rest is centred in the space AFTER
    # it (all 35 refusals on the engraved fixture were first bars). The
    # playable span starts at the right edge of the last header glyph that
    # lies left of this rest.
    cell = ev.subject.at(Kind.CELL)
    if cell is not None:
        for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                           subject=cell):
            val = row.value
            hb = (row.detail or {}).get("bbox_page_px")
            if not isinstance(val, (list, tuple)) or not val or not hb \
                    or len(hb) != 4:
                continue
            if str(val[0]).startswith(("clef", "key", "timeSig")) \
                    and float(hb[2]) <= rx0:
                bx0 = max(bx0, float(hb[2]))
        detail["playable_x0_page_px"] = round(bx0, 2)
    width = bx1 - bx0
    if width <= 0:
        return None
    centre = (rx0 + rx1) / 2.0
    offset = abs(centre - (bx0 + bx1) / 2.0) / width
    detail["bar_centre_offset_fraction"] = round(offset, 4)
    if offset > REST_WHOLE_CENTER_MAX_OFFSET_FRACTION:
        return Ruling(value=True, reason="rest_off_center",
                      used=(this_row.id,), detail=detail)
    return None


def _rest_clipped_by_crop_refusal(ev: Evidence, this_row,
                                  detail: Dict[str, Any]) -> Optional[Ruling]:
    """Rule 3 (named third in the section docstring, checked first below):
    is this box flush against the CELL's own crop edge?

    ⚠️ THE EDGE TEST IS IMPORTED, NOT RESTATED -- `notehead_precision.
    _clipped_fragment`'s own edge half, `CELL_EDGE_TOLERANCE_PAGE_PX` against
    `_cell_box_page_px`'s page-pixel cell box (a duplicate reader, not a
    duplicate constant -- see that function's own docstring for why).
    That function ALSO gates on
    height (a notehead sliver reads short); this one does not, because
    Sean's own case is the opposite shape -- a notehead cut in HALF by the
    crop can measure a NORMAL rest height while being pure crop artefact, so
    a height gate here would let the exact case through. The edge test alone
    is what a `restWhole`/`restHBar`-shaped fragment shares with the real
    thing being cut.

    ⚠️ NEVER RELOCATED. The neighbour staff's own cell holds its own
    detection of the same ink (CLAUDE.md §10's ledger-line rule states this
    for cross-staff ink generally); this refuses ON THIS STAFF and stops
    there.
    """
    page_box = (this_row.detail or {}).get("bbox_page_px")
    cell_box = _cell_box_page_px(ev)
    if not page_box or len(page_box) != 4 or cell_box is None:
        return None
    py0, py1 = page_box[1], page_box[3]
    cy0, cy1 = cell_box[1], cell_box[3]
    dist = min(abs(py0 - cy0), abs(py1 - cy1))
    detail["edge_distance_page_px"] = round(dist, 3)
    if dist <= CELL_EDGE_TOLERANCE_PAGE_PX:
        return Ruling(value=True, reason="rest_clipped_by_crop",
                      used=(this_row.id,), detail=detail)
    return None


def _rest_vertical_window_refusal(ev: Evidence, this_row,
                                  detail: Dict[str, Any]) -> Optional[Ruling]:
    """Rule 2: is this rest's centre farther outside the staff band than its
    own class is ever seen to go?

    ⚠️ THE GEOMETRY IS SHARED WITH THE LEDGER, NOT COPIED FOR THIS RULE --
    `_ledger_geometry` and `_beyond_spaces` measure "how many spaces past
    line 1 or line 5", the identical question a ledger rung answers about
    itself. A rest and a ledger box are read by the same ruler because they
    ARE the same question about two different classes of ink.
    """
    step, geom_rows = _ledger_geometry(ev, this_row)
    if step is None:
        return None
    beyond = _beyond_spaces(step)
    detail["beyond_the_band_spaces"] = round(beyond, 4)
    limit = _rest_vertical_limit_spaces(detail.get("class"))
    detail["vertical_limit_spaces"] = limit
    if beyond > limit:
        return Ruling(value=True, reason="rest_outside_its_staff",
                      used=(this_row.id,) + tuple(geom_rows), detail=detail)
    return None


# ─────────────────────────────────────────────────────────────────────────────
# §REST-VS-NOTEHEAD — ROADMAP 2.33(c)/(a)/(b). Sean, DECISIONS 2026-09-29
# (the two entries after the ones §REST-PLACEMENT above quotes): *"it went
# both ways but a common mistake was a black notehead called a whole or
# half rest. The rest should never touch 2 different staff lines"*, and,
# on being asked what else helps decide between the two readings: *"if
# there is a stem attached or the bar sum needs the notehead then those
# also help."* Three witnesses, in the order checked (most decisive first):
#
#   (c) STEM (`_rest_has_a_stem_refusal`) -- a rest NEVER has a stem. If a
#       `Q.STEM` box overlaps this mark's own box (the SAME test
#       `adjudicate_stem_direction` uses to find a notehead's stem,
#       imported), the notehead reading stands and this box is refused
#       outright -- for `restWhole`/`restHalf` ONLY since 2026-09-30
#       (ROADMAP 2.33b: a quarter/8th rest's own stroke reads as a stem).
#   (a) TWO STAFF LINES (`_rest_touches_two_staff_lines_refusal`) --
#       `restWhole`/`restHalf` ONLY (quarter/8th/etc. legitimately span
#       more than one line/space by their own printed shape, so the test
#       says nothing about them). A genuine WHOLE rest hangs from ONE
#       line; a genuine HALF rest sits ON one line. Ink whose top and
#       bottom edges each sit on a DIFFERENT staff line -- filling a whole
#       space, a notehead's own shape -- is refused.
#   (b) THE OVERLAP RESOLUTION (inside `_rest_overlaps_notehead_refusal`,
#       below) -- where THIS box also overlaps a live notehead detection
#       (2.15/2.30's own "one mark, two class guesses" shape) and (a)'s
#       test applies (restWhole/restHalf) but did NOT already refuse (so
#       it read "one_line" or "cannot_tell", never "two_lines" -- that
#       case is refused by (a) itself, earlier in this ladder, and never
#       reaches here): "one_line" means the rest reading is the one WITH
#       positive shape evidence, so the rest STANDS and this rule does not
#       refuse it -- what SHOULD happen next is dropping the competing
#       notehead reading, which this stage cannot do (see below);
#       "cannot_tell" (no staff geometry, or an ambiguous touch count)
#       refuses NEITHER (CLAUDE.md rule 8 -- a cannot-tell case is not
#       converted into a pick). For every OTHER rest class the overlap
#       rule is unchanged from before (b): a live, same-mark overlap
#       always refuses the rest, because (a)'s shape test has no opinion
#       on those classes at all.
#
# ⚠️⚠️ THE NOTEHEAD SIDE DOES NOT YET LEARN "one_line" ON ITS OWN, AND THAT
# IS NAMED RATHER THAN BUILT. `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` runs BEFORE
# `Q.REST_IS_NOT_A_REST` in `adjudicate.ORDER` (the section docstring above
# states why), so by the time this file could say "the rest reading won,
# drop the competing notehead" the notehead's OWN verdict is already
# frozen on the log -- ADJUDICATE cannot revise an earlier decision, only
# EVALUATE can (the same shape `move_glyph`/`respell_accidental` already
# use to revise an ADJUDICATE verdict from later-known facts). Building
# that EVALUATE consequence, and its sibling for (d) -- letting
# `consequences.reconcile_duration` choose the rest-vs-notehead reading
# that lands the bar sum, where (b) could not tell -- is named as the next
# connection, not built here (`benchmarks/omr-bar-sum-holdout-2026-09/
# FINDINGS.md` §20, ROADMAP 2.33): both would touch EVALUATE machinery this
# item's own brief (ADJUDICATE-only refusals, microscopic tests, no
# reordering) does not reach into. `detail["notehead_reading_should_be_
# dropped"]` on the "one_line" branch records WHICH notehead rows a future
# EVALUATE consequence would need to revise, so the connection point is on
# the record even though nothing reads it yet.
# ─────────────────────────────────────────────────────────────────────────────

#: (a): the classes the two-staff-line shape test applies to. Quarter and
#: smaller are excluded -- their own printed shapes (a stem, a flag, a
#: hook) legitimately reach past one line/space, so "touches two lines"
#: is not evidence of anything wrong for them.
REST_LINE_SHAPE_CLASSES = frozenset(("restWhole", "restHalf"))

#: (a)'s own edge-touch tolerance. ⚠️ REUSED, NOT A NEW NUMBER:
#: `ON_A_STAFF_LINE_TOL_SPACES` (defined above for the LEDGER'S "is this
#: box's centre on a staff line" test) is the p75 of MEASURED registration
#: scatter between a box and its nearest staff line on three records --
#: the closest thing this file has to a measured line-contact tolerance,
#: and "does an edge sit ON a line" is the same physical question the
#: ledger rule asks of a box's centre. CONVENTION ASSUMED that the SAME
#: number transfers to an edge rather than a centre; not separately
#: measured this pass.
REST_LINE_TOUCH_TOL_SPACES = ON_A_STAFF_LINE_TOL_SPACES


#: ROADMAP 2.230 m1 (flag `OMR_WHOLE_REST_HANGS`, default ON since 2026-10-29). Sean 2026-09-29: a whole rest never touches TWO staff lines. The
#: refusal measured that as "the detector BOX has an edge within 0.25 sp of two staff-wide lines"; a real hanging whole rest (ink
#: 0.70-0.78 sp tall, hung from line 4) sits 0.03-0.5 sp above the next line on Litolff/Brahms, so box + tolerance reach it and it
#: is refused (59 L / 18 B on the frozen sample; Sean's m0 tiles 2, 4: whole rest bars). What separates it from the notehead the
#: convention is about is the INK's height, not its contact: a black head in a space is a solid blob >= 0.9 sp
#: (`REST_HEAD_BLOB_MIN_SP`, 2.150b, the same measured cut) against a whole rest's blob 0.55-0.82 and box height 0.3-0.84. A cut-off
#: measured on two plates may only NARROW (CLAUDE §4): the rest is written GUESSED (blue) with both readings. No ink row: the
#: refusal stands as before (rule 8).
WHOLE_REST_HANGS_ENV = "OMR_WHOLE_REST_HANGS"
#: The same flag DROPS the off-centre test for a restWhole from the decision (Sean 2026-10-29, page-facts "A whole rest need not be
#: centred"; the 1/6 cut was "CONVENTION ASSUMED, no crop confirms" and his m0 tiles 3 and 6 are whole rest bars at 0.2-0.3).


def whole_rest_hangs_enabled() -> bool:
    """`OMR_WHOLE_REST_HANGS`, default ON (Sean 2026-10-29); `0/false/no/off` or empty disables."""
    return os.environ.get(WHOLE_REST_HANGS_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")


def _whole_rest_narrowing(reason: str, used, detail: Dict[str, Any], margin: Optional[float], axis: str, unit: str) -> Ruling:
    from ..record import Candidate
    cands = (Candidate(value=False, support=1.0), Candidate(value=True, support=0.5))
    r = Ruling.narrow(cands, reason, used=tuple(used), **detail)
    return _margins.attach(r, margin=margin, axis=axis, unit=unit, band=None, would_choose=(False,))


def _whole_rest_hangs_narrowing(ev: Evidence, this_row, two_lines: Ruling, used, detail: Dict[str, Any]) -> Optional[Ruling]:
    """The two-lines refusal of a restWhole whose own ink is rest-sized -> NARROWED {rest, not a rest}; None leaves the refusal."""
    if not whole_rest_hangs_enabled() or str(detail.get("class")) != "restWhole":
        return None
    rows = [r for r in ev.rows(Q.REST_INK_CONTACT) if isinstance(r.detail, dict) and "blob_sp" in r.detail
            and "box_height_sp" in r.detail]
    if not rows:
        return None
    d = rows[-1].detail
    tallest = max(float(d["blob_sp"]), float(d["box_height_sp"]))
    detail["whole_rest_hangs"] = {"blob_sp": d["blob_sp"], "box_height_sp": d["box_height_sp"], "cut_sp": REST_HEAD_BLOB_MIN_SP,
                                  "lines_touched": detail.get("lines_touched")}
    if tallest >= REST_HEAD_BLOB_MIN_SP:
        return None
    return _whole_rest_narrowing("whole_rest_hangs", tuple(used) + (rows[-1].id,), detail,
                                 round(REST_HEAD_BLOB_MIN_SP - tallest, 3), "ink_height_under_head_cut",
                                 "staff spaces under the head cut")


def _whole_rest_ink_not_a_block_refusal(ev: Evidence, this_row, detail: Dict[str, Any]) -> Optional[Ruling]:
    """`OMR_WHOLE_REST_HANGS`: a restWhole box that owns none of the strokes it covers, every one of which is a shape that can never be a block
    (a vertical, a curve), is not a rest block -> refused with the lost strokes' shapes. Else None (no stroke-owner
    verdict, no ink, contested: rule 8, cannot tell is not a refusal)."""
    cell = ev.subject.at(Kind.CELL)
    if cell is None:
        return None
    v = ev.verdict(Q.STROKE_OWNER, subject=cell)
    entry = ((getattr(v, "detail", None) or {}).get("boxes") or {}).get(ev.subject.to_key())
    if not entry or entry[0] not in ("refused", "contested") or not entry[1]:
        return None
    strokes = (getattr(v, "detail", None) or {}).get("strokes") or {}
    if entry[0] == "contested":
        # the block shape FITS and an ARC box claims the same stroke just as well (a rest on / under a slur's line): the ink cannot tell,
        # so it is NARROWED {rest, arc ink} and written GUESSED (blue); not refused (rule 8), not READ plain (a contest is no read).
        arcs = [x for x in entry[1] if x[1] == "contested"
                and any(c[1] == "arc" for c in (strokes.get(str(x[0])) or [None] * 5)[4] or ())]
        if not arcs:
            return None
        from ..record import Candidate
        cands = (Candidate(value=False, support=1.0), Candidate(value=True, support=1.0))
        detail["whole_rest_ink"] = ["contested_with_arc"]
        return Ruling.narrow(cands, "claim_narrowed:arc", used=(this_row.id,), **detail)
    shapes = []
    for x in entry[1]:
        cand = next((c for c in (strokes.get(str(x[0])) or [None] * 5)[4] or () if c[0] == ev.subject.to_key()), None)
        # only a SHAPE KIND that is no block (a vertical, a curve) refuses: a blob or horizontal piece a little over `BLOCK_MAX_H_SP` is a
        # real rest fused with a line stub (4 of 6 such refusals were real whole rests on the print, 2026-10-29 m3 crops), so it stays.
        if cand is None or not str(cand[4]).startswith("not_a_whole_rest_block") \
                or ("kind=blob" in str(cand[4]) or "kind=horizontal" in str(cand[4])):
            return None
        shapes.append(cand[4])
    detail["whole_rest_ink"] = shapes
    return Ruling(value=True, reason="whole_rest_ink_not_a_block", used=(this_row.id,),
                  detail=detail)


def _stems_connected_to_a_head(ev: Evidence, cell, stems):
    """ROADMAP 2.87 (`OMR_STEM_FINDER=head_contact`): a rest is refused for a stem,
    and a stem is a stroke that touches a notehead (Sean 2026-10-11). Flag unset, or
    the verdict absent/abstained: every stroke, exactly as before."""
    from .stem_value import stems_connected_to_a_head
    return stems_connected_to_a_head(
        ev.verdict(Q.STEM_HEAD_CONTACT, subject=cell), stems)


def _rest_has_a_stem_refusal(ev: Evidence, this_row, detail: Dict[str, Any]
                             ) -> Optional[Ruling]:
    """(c): a rest never has a stem. Checked FIRST among the three
    rest-vs-notehead witnesses, for the block rests only (ROADMAP 2.33b):
    a quarter/8th rest's own printed stroke reads as a `Q.STEM`.
    """
    val = this_row.value
    if not isinstance(val, (list, tuple)) or len(val) != 5:
        return None
    # ⚠️ Manager print check 2026-09-30: 6 of 8 random refusals on the
    # Litolff whole movement were REAL quarter rests -- `Q.STEM`'s CV reader
    # finds a quarter/8th rest's OWN vertical stroke. Like (a), the witness
    # speaks only for the block rests, whose printed shape has no stroke.
    if str(val[0]) not in REST_LINE_SHAPE_CLASSES:
        return None
    head_box = (float(val[1]), float(val[2]), float(val[3]), float(val[4]))
    cell = ev.subject.at(Kind.CELL)
    if cell is None:
        return None
    stems = _stems_connected_to_a_head(
        ev, cell, ev.rows(Q.STEM, scope=Scope.SELF_AND_DESCENDANTS, subject=cell))
    joined = _stems_on(head_box, stems)
    if not joined:
        return None
    detail["stem_rows"] = [s.id for s in joined]
    return Ruling(value=True, reason="rest_has_a_stem",
                  used=(this_row.id,) + tuple(s.id for s in joined),
                  detail=detail)


_REST_FLAG_MEMO: Dict[str, Any] = {"log": None, "pages": {}}


def _rest_flag_page_strokes(ev: Evidence, page: int) -> Dict[int, Dict[str, Any]]:
    """The page's strokes as `rest_flag.measure` reads them (kind, box, ends, length, local space, contacts), once per log and page. Read through an `Evidence`
    of THIS decision's own spec on the page's subject (the 2.363 pattern, `rhythm._page_ink`), so `Q.PAGE_STROKE` is declared by `wants` here and the
    thousands of rows are not entered into one verdict's basis."""
    from ..adjudicate import Evidence as _Ev, REGISTRY
    if _REST_FLAG_MEMO["log"] is not ev.log:
        _REST_FLAG_MEMO["log"], _REST_FLAG_MEMO["pages"] = ev.log, {}
    memo = _REST_FLAG_MEMO["pages"]
    if page not in memo:
        psub = Subject(Kind.PAGE, page=page)
        pev = _Ev(ev.log, psub, REGISTRY[Q.REST_IS_NOT_A_REST])
        out: Dict[int, Dict[str, Any]] = {}
        for r in pev.rows(Q.PAGE_STROKE, subject=psub):
            d = r.detail or {}
            b = d.get("bbox_page_px")
            if d.get("ordinal") is None or not b or len(b) < 4:
                continue
            out[int(d["ordinal"])] = {"kind": str(r.value), "box": tuple(float(v) for v in b[:4]), "ends": tuple(float(v) for v in (d.get("ends") or ())[:4]),
                                      "length_sp": float(d.get("length_spaces") or 0.0), "space_px": float(d.get("staff_space_local_px") or 0.0),
                                      "touches": tuple((int(a), float(c)) for a, c in (d.get("touches") or ())), "row": r.id}
        memo[page] = out
    return memo[page]


def _rest_is_the_flag_of_a_stem(ev: Evidence, this_row, detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.567 (flag `OMR_REST_NEVER_ON_A_FLAG`, default ON, landed 2026-12-16). STAGED ADJUDICATE. A REST STANDS FREE: a rest box whose own ink (a blob or curve of
    `Q.GLYPH_STROKES`) is joined, by the stroke map's ink contact, to the FREE END of a stem that carries a decided notehead is that stem's flag, never
    a rest. `rest_flag.measure` is the whole test (module doc: the rule, its never, the convention). Sibling of `_rest_has_a_stem_refusal` (c), which
    looks for a stem INSIDE a block rest's box and speaks for the block classes only; a flag's stem stands at the box's edge and the rest is a quarter
    or an eighth. Reads declared here: `Q.GLYPH_STROKES` (this box, and each decided notehead of the cell), `Q.NOTEHEAD_CLASS` / `Q.GLYPH_BOX` /
    `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` (which glyphs are decided noteheads), `Q.PAGE_STROKE` (the page strokes and what touches what).
    Refused `rest_is_the_flag_of_a_stem` only on state `flag`; `cannot_tell` is filed in `detail["rest_flag"]` and refuses nothing (rule 8)."""
    from .. import rest_flag as _RF
    if not _RF.enabled():
        return None
    val = this_row.value
    if not isinstance(val, (list, tuple)) or len(val) != 5 or str(val[0]) in REST_LINE_SHAPE_CLASSES:
        return None
    cell = ev.subject.at(Kind.CELL)
    page = getattr(ev.subject, "page", None)
    if cell is None or page is None:
        return None

    def _ordinals(rows) -> List[int]:
        out: List[int] = []
        for r in rows:
            out += [int(p[0]) for p in ((r.detail or {}).get("page_ink") or ()) if isinstance(p, (list, tuple)) and p and int(p[0]) >= 0]
        return out
    own = _ordinals(ev.rows(Q.GLYPH_STROKES))
    if not own:
        return None
    heads: List[int] = []
    head_rows: List[str] = []
    for subj, row in _cell_notehead_boxes(ev, cell).items():
        refusal = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=subj)
        if refusal is not None and refusal.outcome == "decided" and refusal.value:
            continue                    # a refused notehead box is no head
        if refusal is None:
            continue                    # a head nobody decided is no head: rule 8, cannot tell
        got = ev.rows(Q.GLYPH_STROKES, subject=subj)
        heads += _ordinals(got)
        head_rows += [r.id for r in got]
    m = _RF.measure(own, _rest_flag_page_strokes(ev, int(page)), heads)
    detail["rest_flag"] = {k: v for k, v in m.items() if k != "own"}
    if m.get("state") != "flag":
        return None
    return _margins.attach(Ruling(value=True, reason="rest_is_the_flag_of_a_stem", used=(this_row.id,) + tuple(head_rows), detail=detail),
                           margin=float(m["margin_sp"]), axis="flag_tip_gap", unit="staff spaces inside the tip cut",
                           band=None, would_choose=("rest",))


#: A rest-classed box must be at least this many staff spaces tall before a
#: tremolo slash on its stem makes it a stem. Plain quarter rests measured at
#: 2.8 (median, Brahms p1) to 3.1 (Litolff p3, p6); the slashed stem boxed as a
#: rest is 4.5 (Litolff p6 tile 3). 3.8 sits between; NOT CONFIRMED on a plate
#: whose rests are drawn larger than 3.4 spaces.
REST_SLASHED_MIN_HEIGHT_SPACES = 3.8


def _rest_is_arc_ink_margin(m: Dict[str, Any]) -> float:
    return min(m.get("margin_gap", 0.0), m.get("margin_level", 0.0), m.get("margin_leaves", 0.0))


def _rest_is_arc_ink(ev: Evidence, this_row, detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.531 r3 (`OMR_REST_LINE_AND_SIDE`, ON). STAGED ADJUDICATE. Refused `rest_is_arc_ink` where `rhythm.rest_is_arc_ink` finds the block's
    ink running on into a tie's or slur's own ink; else None, with what the ink said kept in `detail["rest_is_arc_ink"]` (rule 8: never refused on a guess)."""
    from .rhythm import rest_is_arc_ink
    m = rest_is_arc_ink(ev, this_row)
    if m is None:
        return None
    detail["rest_is_arc_ink"] = m
    if not m.get("continues"):
        return None
    return _margins.attach(Ruling(value=True, reason="rest_is_arc_ink", used=(this_row.id,), detail=detail),
                           margin=_rest_is_arc_ink_margin(m), axis="arc_piece_gap_level_leaves", unit="staff spaces inside the tightest cut",
                           band=None, would_choose=("rest",))


def _rest_on_a_slashed_stem_refusal(ev: Evidence, this_row,
                                    detail: Dict[str, Any]
                                    ) -> Optional[Ruling]:
    """ROADMAP 2.71 (Sean, 2026-10-09: *"The slash crosses both sides of the
    stem with a thick line at an angle"*): a rest-classed box lying on a stem
    that carries a read TREMOLO SLASH is that note's stem, not a rest.

    Litolff p6 (2.65 head-fill tile 3): a half note with a slash, its stem 4.5
    spaces tall, boxed `restQuarter` by the detector and kept a quarter REST
    -- a silence written where a note is, the head beneath it never boxed.
    `rest_has_a_stem` cannot say this (a real quarter rest's own stroke reads
    as a `Q.STEM`, 6 of 8 of its refusals were real rests), and `Q.STEM_SLASH`
    can say more: of 83 rest boxes standing on a stem on Litolff p6, exactly
    one reads a slash and it is this one. But NOT ALONE -- the reader also
    passes two real Brahms p1 quarter rests (their zigzag crosses the
    "stem"), so the box must also be taller than a plain rest
    (`REST_SLASHED_MIN_HEIGHT_SPACES`). The refusal reads those facts; it
    measures nothing. Any rest class: a rest never wears a tremolo.
    """
    val = this_row.value
    if not isinstance(val, (list, tuple)) or len(val) != 5:
        return None
    cell = ev.subject.at(Kind.CELL)
    if cell is None:
        return None
    bx, by, bw, bh = (float(val[1]), float(val[2]), float(val[3]),
                      float(val[4]))
    rows = ev.rows(Q.STEM_SLASH, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)
    if not rows:
        return None
    # ⚠️ THE HEIGHT, MEASURED (FINDINGS 2.71): a quarter rest's own diagonal
    # strokes cross its "stem" as a slash does and the reader passes two of
    # them on Brahms p1, so a slash alone cannot say rest-or-stem. A rest box
    # that is TALLER than any plain rest can be is a stem with its mark: a
    # plain quarter rest is ~3 spaces (Brahms p1 median 2.8, the two false
    # slashes 2.8) and the slashed stem is a stem plus its head (Litolff p6
    # tile 3: 4.5). No unit, no refusal (rule 8).
    sp_rows = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS,
                      subject=cell)
    if not sp_rows or float(sp_rows[-1].value) <= 0 \
            or bh < REST_SLASHED_MIN_HEIGHT_SPACES * float(sp_rows[-1].value):
        return None
    stems = _stems_connected_to_a_head(
        ev, cell, ev.rows(Q.STEM, scope=Scope.SELF_AND_DESCENDANTS, subject=cell))
    on = {s.id for s in _stems_on((bx, by, bw, bh), stems)}
    if not on:
        return None
    for r in rows:
        if (r.detail or {}).get("stem_row_id") not in on:
            continue
        for s in (r.detail or {}).get("strokes") or ():
            b = s.get("box")
            if s.get("reason") is not None or not isinstance(b, (list, tuple)) \
                    or len(b) != 4:
                continue
            if b[0] < bx + bw and b[2] > bx and b[1] < by + bh and b[3] > by:
                detail["slash"] = {"angle_deg": s.get("angle_deg"),
                                   "thickness_ratio": s.get("thickness_ratio")}
                return Ruling(value=True, reason="rest_is_a_slashed_stem",
                              used=(this_row.id, r.id), detail=detail)
    return None


def _lines_touched(page_box, line_ys, tol_px: float) -> List[float]:
    """Every staff line this box's ink TOUCHES: an edge sits within `tol_px`
    of the line, OR the line's own y falls inside the box's y-range (a line
    running THROUGH the box, the half-rest shape). Two touched lines is a
    box spanning a whole space -- a notehead's shape; one is a whole rest
    (top edge on a line) or a half rest (one line through the middle)."""
    y0, y1 = float(page_box[1]), float(page_box[3])
    lo, hi = min(y0, y1), max(y0, y1)
    touched = []
    for ly in line_ys:
        ly = float(ly)
        if (abs(ly - y0) <= tol_px or abs(ly - y1) <= tol_px
                or lo - tol_px <= ly <= hi + tol_px):
            touched.append(ly)
    return touched


def _rest_line_shape(ev: Evidence, this_row, detail: Dict[str, Any]) -> str:
    """(a)'s own measurement: `"two_lines"`, `"one_line"` or `"cannot_tell"`.

    Recorded on `detail` REGARDLESS of which rule ends up reading it (the
    standalone refusal below, or the overlap resolution in (b)) -- one
    measurement, read from two call sites, never taken twice.
    """
    if "line_shape" in detail:
        return detail["line_shape"]
    page_box = (this_row.detail or {}).get("bbox_page_px")
    staff = ev.subject.at(Kind.STAFF)
    lines = ev.rows(Q.STAFF_LINES, scope=Scope.SELF_AND_ANCESTORS,
                    subject=staff)
    spacing = ev.rows(Q.STAFF_SPACING, scope=Scope.SELF_AND_ANCESTORS,
                      subject=staff)
    shape = "cannot_tell"
    if page_box and len(page_box) == 4 and lines and spacing:
        try:
            space_px = float(spacing[-1].value)
        except (TypeError, ValueError):
            space_px = 0.0
        if space_px > 0 and isinstance(lines[-1].value, (list, tuple)):
            tol_px = REST_LINE_TOUCH_TOL_SPACES * space_px
            touched = _lines_touched(page_box, lines[-1].value, tol_px)
            n = len(touched)
            shape = "two_lines" if n >= 2 else "one_line" if n == 1 \
                else "cannot_tell"
            detail["lines_touched"] = n
    detail["line_shape"] = shape
    return shape


def _rest_touches_two_staff_lines_refusal(ev: Evidence, this_row,
                                          detail: Dict[str, Any]
                                          ) -> Optional[Ruling]:
    """(a): `restWhole`/`restHalf` ONLY -- see the section docstring."""
    cls = str(detail.get("class") or "")
    if cls not in REST_LINE_SHAPE_CLASSES:
        return None
    if _rest_line_shape(ev, this_row, detail) == "two_lines":
        return Ruling(value=True, reason="rest_touches_two_staff_lines",
                      used=(this_row.id,), detail=detail)
    return None


def _cell_notehead_boxes(ev: Evidence, cell) -> Dict[Any, Any]:
    """Every NOTEHEAD glyph's `Q.GLYPH_BOX` row in this cell, keyed by
    subject. The mirror of `_cell_rest_boxes` above, over `Q.NOTEHEAD_CLASS`'s
    domain instead of `Q.REST`'s."""
    notehead_subjects = {r.subject for r in
                         ev.rows(Q.NOTEHEAD_CLASS,
                                scope=Scope.SELF_AND_DESCENDANTS,
                                subject=cell)}
    out: Dict[Any, Any] = {}
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell):
        if r.subject in notehead_subjects:
            out[r.subject] = r
    return out


#: ROADMAP 2.105(c) -- a rest-class box that is a BARLINE (Sean 2026-10-12,
#: `out/print/2.100-review-2` tile 1: *"Barline"*). Its OWN geometry: a box
#: flush on its cell's edge column (cells are cut AT the barlines), narrower
#: than any rest is printed, and at least two spaces tall. Measured on the
#: 2026-10-11 Litolff record (2,873 rest boxes): 76 kept `restQuarter`
#: boxes are 0.2-0.4 sp wide and flush on a cell edge, and every one of the
#: 23 flush ones at 0.4-0.8 sp that was cropped is a barline too. A cut-off
#: measured on one plate: it REFUSES (the bar stays marked unread), it never
#: decides a value.
REST_BARLINE_MAX_WIDTH_SPACES = 0.8


def _rest_claim_refusal(claim, box_row, detail: Dict[str, Any]) -> Ruling:
    """ROADMAP 2.181: `Ruling(True, "claimed_by:<owner>")` for a rest box, the reason a LITERAL per owner."""
    if claim.by == "meter":
        r = Ruling(value=True, reason="claimed_by:meter", used=claim.used, detail=detail)
    elif claim.by == "clef":
        r = Ruling(value=True, reason="claimed_by:clef", used=claim.used, detail=detail)
    elif claim.by == "key_signature":
        r = Ruling(value=True, reason="claimed_by:key_signature", used=claim.used, detail=detail)
    elif claim.by == "word":              # ROADMAP 2.221 m1
        r = Ruling(value=True, reason="claimed_by:word", used=claim.used, detail=detail)
    elif claim.by == "bracket":           # ROADMAP 2.221 m1b
        r = Ruling(value=True, reason="claimed_by:bracket", used=claim.used, detail=detail)
    else:
        r = Ruling(value=True, reason="claimed_by:leading_column", used=claim.used, detail=detail)
    if claim.by == "key_signature":       # 2.183: the 2.100 centre rule, so the margin is the depth of the centre inside the run
        return _margins.attach(r, margin=claim.margin, axis="stand_margin_spaces", unit="staff spaces inside the key run",
                               band=None, would_choose=(True,))
    return _margins.attach(r, margin=claim.margin, axis="ink_share_inside", unit="fraction of the box's ink inside the claim",
                           band=None, would_choose=(True,))


def _cell_owner_verdict(ev: Evidence):
    """The cell's `Q.STROKE_OWNER` verdict, READ in the deciding body (its `wants` entry is live); None where there is no cell."""
    cell = ev.subject.at(Kind.CELL)
    return ev.verdict(Q.STROKE_OWNER, subject=cell) if cell is not None else None


def _rest_claim_final_refusal(cf, box_row, detail: Dict[str, Any]) -> Ruling:
    """ROADMAP 2.277 (flag `OMR_CLAIM_FINAL`): a rest box mostly on a claim's ink is refused BY THAT CLAIM (a LITERAL reason per kind)."""
    detail = {**detail, **cf.detail}
    if cf.kind == "barline":
        r = Ruling(value=True, reason="claimed_by:barline", used=cf.used, detail=detail)
    else:
        r = Ruling(value=True, reason="claimed_by:page_claim", used=cf.used, detail=detail)
    return _margins.attach(r, margin=cf.share - _claim_final.CF.CUT, axis="ink_share_held",
                           unit="fraction of the box's own ink the claim holds", band=None, would_choose=(True,))


#: ROADMAP 2.284 r5: the reasons the ONE consult adds to a decider (`_ink_consult_refusal`)
INK_CONSULT_REASONS = ("claimed_by:barline", "claimed_by:page_claim", "claimed_by:earlier_mark")


def _ledger_finding(ev: Evidence, family: str, box_row: Any = None):
    """ROADMAP 2.277 / 2.284 r5: the claim-final refusal of a box -- with `OMR_PAGE_LEDGER_OWNS` ON, the ONE consult's page-ledger finding
    (`ink_consult.consult(...).ledger`); OFF, `claim_final.finding` exactly as before."""
    if _ink_consult.enabled():
        return _ink_consult.consult(ev, box_row, family, verdict=_cell_owner_verdict(ev)).ledger
    return _claim_final.finding(ev, box_row, _cell_owner_verdict(ev))


def _ink_consult_refusal(ev: Evidence, family: str, detail: Dict[str, Any], box_row: Any = None) -> Optional[Ruling]:
    """ROADMAP 2.284 r5 (`OMR_PAGE_LEDGER_OWNS`, default ON; with it off: None, nothing read): the ONE consult for a family that consulted no claim before
    (dynamic, articulation, flag, key marker, tuplet marker): a box whose own ink the page ledger gave mostly to an EARLIER claim (2.205 tiers), and
    which owns none of its own, is refused BY THAT CLAIM (CLAUDE section 3: a later reader may mark claimed ink, never take it). The reason is a
    LITERAL per kind (the vocabulary check reads them). A box the consult only records (a spanner) is left to the rules below."""
    if not _ink_consult.enabled():
        return None
    c = _ink_consult.consult(ev, box_row if box_row is not None else _glyph_box_row(ev), family, verdict=_cell_owner_verdict(ev))
    if c.entry:
        detail["ink_consult_entry"] = dict(c.entry, verdict=c.verdict_id)
    f = c.first()
    if f is None:
        return None
    detail = {**detail, **f.detail}
    if f.kind == "barline":
        r = Ruling(value=True, reason="claimed_by:barline", used=f.used, detail=detail)
    elif f.kind == "page_claim":
        r = Ruling(value=True, reason="claimed_by:page_claim", used=f.used, detail=detail)
    else:
        r = Ruling(value=True, reason="claimed_by:earlier_mark", used=f.used, detail=detail)
    return _margins.attach(r, margin=f.share - _claim_final.CF.CUT, axis="ink_share_held",
                           unit="fraction of the box's own ink the claim holds", band=None, would_choose=(True,))


def _one_ink_rest_narrowing(merged: Dict[str, Any], used, detail: Dict[str, Any]) -> Ruling:
    """ROADMAP 2.186: NARROWED {a rest, not a rest}, the rest first (written, blue); the merged classes ride on `detail.one_ink`, the
    detector-confidence margin to the best rival is the signed margin."""
    from ..record import Candidate
    cands = (Candidate(value=False, support=1.0), Candidate(value=True, support=0.5))
    r = Ruling.narrow(cands, "one_ink_merged", used=tuple(used), **detail)
    return _margins.attach(r, margin=merged.get("margin"), axis="confidence_gap_to_runner_up", unit="detector confidence", band=None,
                           would_choose=(False,))


def _rest_claim_narrowing(claim, used, detail: Dict[str, Any]) -> Ruling:
    """ROADMAP 2.181: NARROWED {a rest, the owner's ink} -- the rest first, so it is written (blue, GUESSED)."""
    from ..record import Candidate
    cands = (Candidate(value=False, support=1.0), Candidate(value=True, support=1.0))
    u = tuple(dict.fromkeys(tuple(used) + tuple(claim.used)))
    if claim.by == "clef":
        return Ruling.narrow(cands, "claim_narrowed:clef", used=u, **detail)
    if claim.by == "meter":
        return Ruling.narrow(cands, "claim_narrowed:meter", used=u, **detail)
    if claim.by == "key_signature":
        return Ruling.narrow(cands, "claim_narrowed:key_signature", used=u, **detail)
    if claim.by == "word":                # ROADMAP 2.221 m1
        return Ruling.narrow(cands, "claim_narrowed:word", used=u, **detail)
    if claim.by == "bracket":             # ROADMAP 2.221 m1b
        return Ruling.narrow(cands, "claim_narrowed:bracket", used=u, **detail)
    return Ruling.narrow(cands, "claim_narrowed:leading_column", used=u, **detail)

REST_BARLINE_MIN_HEIGHT_SPACES = 2.0
REST_BARLINE_EDGE_TOL_SPACES = 0.15


def _rest_is_a_barline_refusal(ev: Evidence, this_row,
                               detail: Dict[str, Any]) -> Optional[Ruling]:
    """A thin tall box standing on the cell edge is the barline, not a rest.
    Records the signed margin to each cut (negative = inside the refusal)."""
    page_box = (this_row.detail or {}).get("bbox_page_px")
    cell_box = _cell_box_page_px(ev)
    spacing = _cell_staff_space(ev)
    val = this_row.value
    if (not page_box or len(page_box) != 4 or cell_box is None or not spacing
            or not isinstance(val, (list, tuple)) or len(val) != 5
            or not val[3]):
        return None
    sp_page = spacing * (page_box[2] - page_box[0]) / float(val[3])
    if sp_page <= 0:
        return None
    w_sp = (page_box[2] - page_box[0]) / sp_page
    h_sp = (page_box[3] - page_box[1]) / sp_page
    edge_sp = min(abs(page_box[0] - cell_box[0]), abs(page_box[2] - cell_box[0]),
                  abs(page_box[0] - cell_box[2]), abs(page_box[2] - cell_box[2])
                  ) / sp_page
    signal = {"width_spaces": round(w_sp, 3), "height_spaces": round(h_sp, 3),
              "cell_edge_spaces": round(edge_sp, 3),
              "margin_width": round(w_sp - REST_BARLINE_MAX_WIDTH_SPACES, 3),
              "margin_height": round(REST_BARLINE_MIN_HEIGHT_SPACES - h_sp, 3),
              "margin_edge": round(edge_sp - REST_BARLINE_EDGE_TOL_SPACES, 3)}
    # ROADMAP 2.181: with the register ON, the LEADING case (cell 0's left edge, the system barline) is the header column's claim.
    leading = (ev.subject.at(Kind.CELL) is not None and getattr(ev.subject, "cell", None) == 0
               and min(abs(page_box[0] - cell_box[0]), abs(page_box[2] - cell_box[0])) / sp_page == edge_sp)
    if (w_sp < REST_BARLINE_MAX_WIDTH_SPACES
            and h_sp >= REST_BARLINE_MIN_HEIGHT_SPACES
            and edge_sp <= REST_BARLINE_EDGE_TOL_SPACES
            and not (leading and _claimed_by.enabled())):
        detail["barline_signal"] = signal
        # ROADMAP 2.106: how far INSIDE the tightest of the three cuts the
        # box stands (>= 0 = refused by this much); no declared band.
        axis, slk = _margins.tightest([
            ("width_spaces", -signal["margin_width"]),
            ("height_spaces", -signal["margin_height"]),
            ("cell_edge_spaces", -signal["margin_edge"])])
        return _margins.attach(
            Ruling(value=True, reason="rest_is_a_barline",
                   used=(this_row.id,), detail=detail),
            margin=slk, axis=axis, unit="staff spaces", band=None,
            would_choose=(True,))
    if w_sp < REST_BARLINE_MAX_WIDTH_SPACES and edge_sp <= 0.5:
        detail["barline_near_miss"] = signal
    return None


# §REST-WIDTH -- ROADMAP 2.150 (Sean 2026-10-16: "if the issue is a rest is not seen as a rest or confused with
# something else then make sure we are dealing with global rules about rests"). Flag `OMR_REST_WIDTH_FLOOR`,
# default OFF (only `1/true/yes/on` enables; parked, Sean 2026-10-16: keep the width floor OFF).
#
# CONVENTION ASSUMED: a rest is a fixed glyph, printed at a fixed width in staff spaces (SMuFL Bravura: restQuarter
# 1.08, rest8th 0.99, rest16th 1.28, restWhole/restHalf 1.13 spaces); a stem is a thin stroke (~0.1-0.15 space).
# So a box far narrower than its class's glyph is not that rest's ink -- on these plates it is a STEM, a barline, a
# flag's stem, a natural sign. WHAT WOULD FALSIFY IT: a print-confirmed quarter rest whose box is under the floor.
# NOT CONFIRMED by Sean (tiles `out/print/2.150-review/`).
#
# MEASURED (FINDINGS 2.150, record 20261014-night, rows streamed): kept `restQuarter` widths are bimodal on both
# plates -- Brahms 1,319 kept, 131 under 0.7 spaces, median 1.14; Litolff 812 kept, ~65 under 0.7, median 1.16. Of
# 66 boxes under 0.7 the lane LOOKED at (both plates), 0 were quarter rests (stems with their head, barlines,
# flag stems, one natural); the narrowest real quarter rest seen was 0.87. The floor is a CUT on two plates: it
# sits behind its flag until Sean's tiles and a third publisher. ONLY `restQuarter` has a floor: 2 of 13 narrow
# Brahms `rest8th` boxes are real (Breitkopf prints narrow eighths), so width does not separate eighths, and the
# block rests have `rest_has_a_stem` / `rest_touches_two_staff_lines`.
REST_WIDTH_FLOOR_ENV = "OMR_REST_WIDTH_FLOOR"
REST_MIN_WIDTH_SPACES = {"restQuarter": 0.7}


def rest_width_floor_enabled() -> bool:
    """`OMR_REST_WIDTH_FLOOR`, default OFF (ROADMAP 2.150); only an explicit `1/true/yes/on` enables."""
    import os
    return os.environ.get(REST_WIDTH_FLOOR_ENV, "").strip().lower() in ("1", "true", "yes", "on")


def _rest_narrower_than_its_class_refusal(ev: Evidence, this_row, detail: Dict[str, Any]) -> Optional[Ruling]:
    """The box is far narrower than its class's printed glyph: not that rest's ink. Reads the box's own canonical
    width and the cell's staff space (both GATHER rows, one frame). Records the signed margin on every box it
    measures, refused or kept (2.106). No staff space: declines, never refuses (rule 8)."""
    cls = str(detail.get("class") or "")
    floor = REST_MIN_WIDTH_SPACES.get(cls)
    val = this_row.value
    if floor is None or not isinstance(val, (list, tuple)) or len(val) != 5:
        return None
    space = _cell_staff_space(ev)
    if space is None:
        return None
    try:
        w_sp = float(val[3]) / space
    except (TypeError, ValueError):
        return None
    margin = round(floor - w_sp, 3)
    detail["width_floor"] = {"width_spaces": round(w_sp, 3), "floor_spaces": floor, "margin": margin}
    if w_sp >= floor:
        return None
    return _margins.attach(
        Ruling(value=True, reason="rest_narrower_than_its_class", used=(this_row.id,), detail=detail),
        margin=margin, axis="width_spaces", unit="staff spaces", band=None, would_choose=(True,))


# §REST-STROKE -- ROADMAP 2.150b (Sean 2026-10-16: "a rest box whose stroke runs on into a notehead is a stem; a real
# rest stands free"). Flag `OMR_REST_STROKE_INTO_HEAD`, default ON since 2026-10-16 (only `0/false/no/off` disables).
#
# CONVENTION ASSUMED: a rest is a free-standing glyph; a thin stroke of a few spaces that ends in a solid head is a
# note's stem. WHAT WOULD FALSIFY IT: a print-confirmed rest whose box shows the thin stroke AND a head's ink in
# contact (a rest printed touching a note). NOT CONFIRMED by Sean beyond the 21 tiles of 2.150 (cuts below are read off
# them: stems 1.45-2.98 thin, real quarter rests 0.40-0.70; stems' solid blob 0.84-1.48 or head-box ink 0.86-1.68,
# real rests' blob <= 0.70 and head-box ink 0.0) -- a cut on two plates, so it sits behind its flag.
#
# READS `Q.REST_INK_CONTACT` (GATHER, off the staff-erased raster) and NOT `Q.STEM`: `refuse_owned` deletes the strokes
# inside a rest box before `Q.STEM` exists. Declines (None) where GATHER filed no row (no raster / staff space).
REST_STROKE_MIN_SP = 1.0        # a thin stroke at least this long (spaces)
REST_HEAD_BLOB_MIN_SP = 0.9     # ... and a solid blob at least this long in the piece, OR
REST_HEAD_INK_MIN_SP2 = 0.4     # ... this much of the piece's ink in a standing head box outside the rest box


def _rest_stroke_into_head_refusal(ev: Evidence, this_row, detail: Dict[str, Any]) -> Optional[Ruling]:
    """The box's own ink is one thin stroke that runs into a head: a stem, not a rest. Files the signed margin on
    every box it measures (2.106): the binding one of {stroke, head evidence} over its cut, as `value / cut - 1`;
    positive = refusal side. No row: declines, never refuses (rule 8)."""
    rows = [r for r in ev.rows(Q.REST_INK_CONTACT) if isinstance(r.detail, dict) and "thin_run_sp" in r.detail]
    if not rows:
        return None
    d = rows[-1].detail
    m_stroke = float(d["thin_run_sp"]) / REST_STROKE_MIN_SP - 1.0
    m_blob = float(d.get("blob_sp") or 0.0) / REST_HEAD_BLOB_MIN_SP - 1.0
    m_ink = float(d.get("head_ink_sp2") or 0.0) / REST_HEAD_INK_MIN_SP2 - 1.0
    margin = round(min(m_stroke, max(m_blob, m_ink)), 3)
    detail["stroke_into_head"] = {k: d.get(k) for k in ("thin_run_sp", "thin_beyond_sp", "blob_sp", "head_ink_sp2",
                                                        "head")}
    detail["stroke_into_head"].update({"margin": margin, "stroke_margin": round(m_stroke, 3),
                                       "head_margin": round(max(m_blob, m_ink), 3)})
    if margin < 0:
        return None
    return _margins.attach(
        Ruling(value=True, reason="rest_stroke_into_a_head", used=(this_row.id, rows[-1].id), detail=detail),
        margin=margin, axis="stroke_and_head_over_cut", unit="ratio to the cut", band=None, would_choose=(True,))


def _rest_overlaps_notehead_refusal(ev: Evidence, this_row,
                                    detail: Dict[str, Any]
                                    ) -> Optional[Ruling]:
    """The decisive sub-rule Sean's beat-slot design (section docstring, item
    1) reduces to WITHOUT waiting on `Q.EVENT`/`Q.VOICES`: this glyph's own
    ink cannot simultaneously BE a rest (an absence of ink at that position)
    and sit on top of a notehead's ink, in ANY voice -- overlapping detector
    boxes on one cell are two readings of ONE mark (§REST-DUPLICATE's own
    argument), never two symbols legitimately sharing one spot regardless of
    which voice either belongs to. So this needs no voice count and no onset
    column, and answers a narrower question than the full design: not "is
    this rest's position explained by the bar's other events" but "is this
    rest's BOX the same ink as a notehead's BOX" -- the one case the design
    forces a verdict about today. The full beat-slot rule (a rest's onset
    from its voice's preceding durations, checked against `Q.ONSET_COLUMN`
    and the horizontal gap between neighbouring events) is NAMED, NOT BUILT
    -- `benchmarks/omr-bar-sum-holdout-2026-09/FINDINGS.md` §20.

    ⚠️ A NOTEHEAD ALREADY REFUSED PROVES NOTHING. If the overlapping box's
    own `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` verdict is DECIDED refused, its ink
    might be the SAME misread mark this rest box also mis-boxed (two guesses
    about one thing, not a rest sitting on a real note) -- CLAUDE.md rule 8,
    a cannot-tell case is not converted into a refusal. Reading that verdict
    here is safe only because `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` runs BEFORE this
    decision in `adjudicate.ORDER` (see the section docstring); a verdict
    read one line earlier in the same stage would be `None` regardless of
    what the record eventually decides, and this function would then, and
    only then, be guessing.

    ⚠️ IoU ALONE IS UNSAFE HERE (caught before merge, `REST_NOTEHEAD_
    OVERLAP_IOU_MIN`'s own docstring): a displaced voice's rest legitimately
    sits right next to the OTHER voice's notehead and their boxes can touch
    without being one mark. `_same_mark_centres` (imported from
    `notehead_precision`, ROADMAP 2.30's own second gate for exactly this
    shape of problem) is required IN ADDITION to a substantial IoU -- both
    boxes' centres must sit at essentially the same position, not merely
    overlap. Needs `Q.CELL_STAFF_SPACE` (the same canonical unit the centre
    test is measured in); with no cell unit this declines rather than
    guessing which pair, if any, is one mark.

    ⚠️⚠️ (b): FOR `restWhole`/`restHalf`, (a)'s SHAPE TEST RESOLVES THE PAIR
    INSTEAD OF ALWAYS REFUSING THE REST. `_rest_line_shape` cannot read
    `"two_lines"` here in practice -- `_rest_touches_two_staff_lines_
    refusal` runs earlier in the SAME decision's ladder and would already
    have returned, so this function is never reached with that shape -- but
    the branch is written explicitly rather than assumed, in case a future
    reordering changes that invariant. `"one_line"` (positive shape
    evidence FOR a genuine rest) does not refuse; `"cannot_tell"` also does
    not refuse (rule 8). Every OTHER rest class has no shape test at all
    (§REST-VS-NOTEHEAD's own docstring), so the overlap alone still decides,
    exactly as before this sub-item.
    """
    cell = ev.subject.at(Kind.CELL)
    if cell is None:
        return None
    this_val = this_row.value
    if not isinstance(this_val, (list, tuple)) or len(this_val) != 5:
        return None
    spacing = _cell_staff_space(ev)
    if spacing is None:
        return None
    overlapping: List[str] = []
    for subj, row in _cell_notehead_boxes(ev, cell).items():
        other_val = row.value
        if not isinstance(other_val, (list, tuple)) or len(other_val) != 5:
            continue
        if _rest_box_iou(this_val, other_val) < REST_NOTEHEAD_OVERLAP_IOU_MIN:
            continue
        if not _same_mark_centres(this_val, other_val, spacing):
            continue
        refusal = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=subj)
        if (refusal is not None and refusal.outcome == "decided"
                and refusal.value):
            continue
        overlapping.append(row.id)
    if not overlapping:
        return None
    cls = str(detail.get("class") or "")
    if cls in REST_LINE_SHAPE_CLASSES:
        shape = _rest_line_shape(ev, this_row, detail)
        if shape == "two_lines":
            detail["rest_overlaps_notehead"] = list(overlapping)
            return Ruling(value=True, reason="rest_touches_two_staff_lines",
                          used=(this_row.id,) + tuple(overlapping),
                          detail=detail)
        if shape == "one_line":
            # (b): positive shape evidence -- the rest STANDS. Dropping the
            # competing notehead reading is the named next connection (the
            # section docstring); recorded here so it is a real address, not
            # a TODO comment.
            detail["rest_overlaps_notehead_resolved"] = "rest_stands"
            detail["notehead_reading_should_be_dropped"] = list(overlapping)
            return None
        detail["rest_overlaps_notehead_resolved"] = "cannot_tell"
        detail["rest_overlaps_notehead_ambiguous"] = list(overlapping)
        return None
    detail["rest_overlaps_notehead"] = list(overlapping)
    return Ruling(value=True, reason="rest_overlaps_a_notehead",
                  used=(this_row.id,) + tuple(overlapping), detail=detail)


def _cell_staff_space(ev: Evidence) -> Optional[float]:
    rows = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS)
    if not rows:
        return None
    try:
        v = float(rows[-1].value)
    except (TypeError, ValueError):
        return None
    return v if v > 0 else None


def _human_refusal(ev: Evidence, detail: Dict[str, Any]
                   ) -> Optional[Tuple[Any, str]]:
    """The human witness, read through the ONE function that reads it.

    ⚠️ A GENUINE SHORT-CIRCUIT AND NOT A CEREMONY. `ev.rows(Q.HUMAN_BOX_
    VERDICT)` is how this decision DECLARES that it reads the quantity — and
    `inventory --check`'s `_never_read` follows helper calls only inside the
    decision's OWN module, so a decision here that reached the vocabulary
    solely through an import from `notehead_precision` would be reported as
    declaring a quantity it never touches. The early return is also the
    honest one: no human row, no human refusal, and the common case never
    enters the parser at all.
    """
    if not ev.rows(Q.HUMAN_BOX_VERDICT):
        return None
    # ⚠️ READ HERE AND PASSED IN, for the same reason the line above is here:
    # `inventory._never_read` follows helper calls only inside the decision's
    # own module, so a `wants` entry this module never touches reads as inert.
    # And it is the load-bearing fact, not a formality — it is what keeps a
    # NAMED owner going to `adjudicate_glyph_owner` wherever that contest can
    # hear it, and turns it into a refusal only where it cannot.
    contested = bool(ev.rows(Q.GLYPH_BAND_DISTANCE))
    return _human_says_no(ev, detail, contested=contested)


# ─────────────────────────────────────────────────────────────────────────────
# §LEDGER — the geometry
# ─────────────────────────────────────────────────────────────────────────────


def _ledger_geometry(ev: Evidence, box_row) -> Tuple[Optional[float],
                                                     List[str]]:
    """This box's centre as a STAFF STEP, in PAGE pixels, and the rows used.

    ⚠️ PAGE FRAME, NEVER CANONICAL. `Q.STAFF_LINES` and `Q.STAFF_SPACING` are
    the staff's own page-pixel measurements; `Q.GLYPH_BOX`'s canonical box is
    measured inside ONE cell rescaled so the staff span is constant, so the
    two are not the same quantity and comparing them is the fault
    `Q.ONSET_COLUMN` paid for.
    """
    page_box = (box_row.detail or {}).get("bbox_page_px")
    staff = ev.subject.at(Kind.STAFF)
    lines = ev.rows(Q.STAFF_LINES, scope=Scope.SELF_AND_ANCESTORS,
                    subject=staff)
    spacing = ev.rows(Q.STAFF_SPACING, scope=Scope.SELF_AND_ANCESTORS,
                      subject=staff)
    if not page_box or not lines or not spacing:
        return None, []
    step = _staff_step(page_box, lines[-1].value, spacing[-1].value)
    if step is None:
        return None, []
    return step, [lines[-1].id, spacing[-1].id]


def _beyond_spaces(step: float) -> float:
    """How far OUTSIDE the staff band, in spaces. 0 inside, + on either side."""
    if step < 0.0:
        return -step / 2.0
    if step > _BAND_TOP_STEP:
        return (step - _BAND_TOP_STEP) / 2.0
    return 0.0


def _line_gap_spaces(step: float) -> float:
    """|distance to the nearest of the staff's own five lines|, in spaces."""
    return min(abs(step - t) for t in _LINE_STEPS) / 2.0


def _rung_offset_spaces(step: float) -> Optional[float]:
    """|distance to the nearest whole space beyond line 1 or line 5|.

    `None` inside the band, where the question does not arise — there is no
    rung step in there to be near.
    """
    b = _beyond_spaces(step)
    if b <= 0.0:
        return None
    return abs(b - round(b))


def _is_notehead_class(name: Any) -> bool:
    """GATHER's own notehead test, imported not restated (see
    `review.human_evidence.NOTEHEAD_PREFIX`, which imports it from
    `gather._NOTEHEAD_PREFIX`)."""
    from ..review.human_evidence import NOTEHEAD_PREFIX
    return str(name).startswith(NOTEHEAD_PREFIX)


def _heads_on_the_rung(ev: Evidence, box_row, space: float,
                       step: Optional[float]) -> Dict[str, Any]:
    """Sean's second convention, measured: is there a NOTE on this rung?

    Every `notehead*` box in the SAME CELL whose x range overlaps the rung's,
    measured in the cell's own canonical frame against the cell's own staff
    space (`Q.CELL_STAFF_SPACE`) — one ruler for all three numbers. The staff
    STEP (page pixels) is used for one thing only: which way is OUT.

    Returns the facts, not a verdict:
      `heads_x_overlapping`   how many heads x-overlap the rung
      `head_distance_spaces`  the nearest one's |centre - centre|, or None
      `head_outward_spaces`   the largest SIGNED distance of one of them,
                              + meaning farther from the staff than the rung
                              (None inside the band, where out is undefined)
      `head_on_the_box`       a head's box INTERSECTS the rung's box — the
                              head is standing on it, not merely near it
      `near`                  within `HEAD_NEAR_TOL_SPACES`, OR farther out
                              than the rung (the rung lies between the staff
                              and its note, which is the only place an
                              engraver prints one — `[C4]`, the unbroken
                              ladder)

    ⚠️ THE OUTWARD CLAUSE IS MEASURED, NOT ASSUMED. Of the rungs the 3.4g
    rules keep that stand PAST the 2.75-space tolerance, **5 of 23 / 43 of
    122 / 51 of 89** (p1-p4 / Litolff / Breitkopf) have an x-overlapping head
    farther out than the rung, at 2.9-4.6 spaces — the inner rungs of four-
    and five-rung ladders. A symmetric tolerance alone would refuse all 99.
    The rungs with heads ONLY between them and the staff (10 / 35 / 19) are
    what it should refuse: Sean's crop 8 is one — *"a beam for 3 eighth
    notes"*, its heads 2.975 spaces staffward.

    ⚠️ SAME CELL ONLY, as `notehead_precision._ledger_rungs_in_cell` reads
    rungs: the padding that holds a note's rungs also holds the note.

    ⚠️ A WHOLE REST THE DETECTOR BOXED AS A NOTEHEAD COUNTS AS A HEAD HERE,
    and that is a known limit rather than an oversight: `notehead_is_a_
    whole_rest` runs AFTER this decision in `adjudicate.ORDER` (it must —
    `notehead_is_not_a_notehead` reads this one, and the whole-rest decision
    sits downstream of both), so its verdict is not on the frozen log yet.
    Sean's crops 4 and 7 are exactly this case; both are INSIDE the band and
    refused by his first convention before this test is consulted.
    """
    _n, x_r, y_r, w_r, h_r = box_row.value
    rung_mid = y_r + h_r / 2.0
    # canonical y grows DOWN the page: above the staff OUT is up.
    sign: Optional[float] = None
    if step is not None and step > _BAND_TOP_STEP:
        sign = -1.0
    elif step is not None and step < 0.0:
        sign = 1.0
    cell = ev.subject.at(Kind.CELL)
    over = 0
    dists: List[float] = []
    outward: List[float] = []
    on_box = False
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell):
        v = r.value
        if not isinstance(v, (list, tuple)) or len(v) != 5:
            continue
        if not _is_notehead_class(v[0]):
            continue
        _hn, hx, hy, hw, hh = v
        if min(hx + hw, x_r + w_r) - max(hx, x_r) <= 0.0:
            continue
        over += 1
        dy = ((hy + hh / 2.0) - rung_mid) / space
        dists.append(abs(dy))
        if sign is not None:
            outward.append(sign * dy)
        if min(hy + hh, y_r + h_r) - max(hy, y_r) > 0.0:
            on_box = True
    nearest = min(dists) if dists else None
    out_max = max(outward) if outward else None
    near = ((nearest is not None and nearest <= HEAD_NEAR_TOL_SPACES)
            or (out_max is not None and out_max > 0.0))
    return {
        "heads_x_overlapping": over,
        "head_distance_spaces": (None if nearest is None
                                 else round(nearest, 4)),
        "head_outward_spaces": None if out_max is None else round(out_max, 4),
        "head_on_the_box": on_box,
        "near": near,
    }


# ─────────────────────────────────────────────────────────────────────────────
# The seven decisions, plus 3.4g-4's three
#
# ⚠️ NAMED FUNCTIONS AND ONE BODY EACH, AND THE SHAPE IS DELIBERATE. A
# factory returning closures would give every spec a `fn.__name__` that
# `inventory._never_read` cannot find in the source it parses (it looks for a
# `FunctionDef` named `spec.name`), so every declared `wants` would be
# reported as unread — a derived check silently disabled by a code-style
# choice. Ten two-line functions keep the AST honest.
# ─────────────────────────────────────────────────────────────────────────────

#: The reason a glyph NO rule condemns decides `False` with, per family.
#: ⚠️ `False` WITH A REASON, NEVER AN ABSTENTION — the distinction
#: `adjudicate_notehead_is_a_whole_rest` and `..._is_not_a_notehead` both
#: draw: *we looked and found nothing wrong with it* is not *we could not
#: tell*, and only one of those two is a fact about the page.
_OK = {
    Q.LEDGER_IS_NOT_A_LEDGER: "ledger_line",
    Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL: "accidental",
    Q.REST_IS_NOT_A_REST: "rest",
    Q.ARPEGGIATO_IS_NOT_AN_ARPEGGIATO: "arpeggiato",
    Q.ARC_IS_NOT_AN_ARC: "arc",
    Q.DYNAMIC_IS_NOT_A_DYNAMIC: "dynamic",
    Q.ARTICULATION_IS_NOT_AN_ARTICULATION: "articulation",
    # ── roadmap 3.4g-4 ──────────────────────────────────────────────────────
    Q.FLAG_IS_NOT_A_FLAG: "flag",
    Q.KEYSIG_MARKER_IS_NOT_A_MARKER: "keysig_marker",
    Q.TUPLET_MARKER_IS_NOT_A_MARKER: "tuplet_marker",
}

#: Every reason a HUMAN-ONLY family decision can return. Derived from the two
#: human reasons plus its own `ok` word, so a family cannot grow a reason
#: without the table above growing with it.
def _human_only_reasons(quantity: str) -> Tuple[str, ...]:
    return HUMAN_REFUSAL_REASONS + (_OK[quantity],)


def _class_detail(ev: Evidence) -> Tuple[Dict[str, Any], Tuple[str, ...]]:
    """`(detail seeded with the detector's class, the box row's id)`."""
    detail: Dict[str, Any] = {}
    box_row = _glyph_box_row(ev)
    if box_row is None:
        return detail, ()
    if isinstance(box_row.value, (list, tuple)) and len(box_row.value) == 5:
        detail["class"] = box_row.value[0]
    return detail, (box_row.id,)


def _refused_by_a_human(ev: Evidence, detail: Dict[str, Any]
                        ) -> Optional[Ruling]:
    """The refusal six of the seven share, and the seventh runs first.

    ⚠️ THE TWO REASONS ARE RETURNED AS LITERALS AND NOT AS THE VARIABLE THE
    PARSER HANDED BACK, which looks like a pointless expansion and is not:
    `brakes.vocabulary_gap` asks *is every declared reason one a `Ruling` site
    in this module can actually carry*, and it answers by reading the
    `reason=` slot's AST. A computed reason makes the whole MODULE
    UNRESOLVED — every decision in it, not just the one — so a shared
    `reason=reason` here would have put seven decisions beyond the reach of
    the check that exists to catch a declared-and-unreachable reason. The
    branch is the price of keeping that check able to fail.

    ⚠️ IT NEVER ABSTAINS. A human who left no row is not a missing
    measurement; it is the absence of a refusal, which is a fact about the
    box. Abstaining here would put six whole gathered families into
    `no_staff_geometry` on every page nobody has reviewed.
    """
    human = _human_refusal(ev, detail)
    if human is None:
        return None
    row, reason = human
    if reason == HUMAN_OTHER_STAFF:
        return Ruling(value=True, reason="human_other_staff",
                      used=(row.id,), detail=detail)
    return Ruling(value=True, reason="human_not_a_symbol",
                  used=(row.id,), detail=detail)


@decision(
    quantity=Q.LEDGER_IS_NOT_A_LEDGER,
    composed_from=(Q.GLYPH_BOX, Q.STAFF_LINES, Q.STAFF_SPACING,
                   Q.CELL_STAFF_SPACE, Q.HUMAN_BOX_VERDICT,
                   Q.GLYPH_BAND_DISTANCE, Q.LEDGER_INK_UNDER, Q.STROKE_OWNER, Q.GLYPH_STROKES, Q.CLAIMED_AREA),
    scope=Kind.GLYPH,
    wants=(Q.GLYPH_BOX, Q.STAFF_LINES, Q.STAFF_SPACING, Q.CELL_STAFF_SPACE,
           Q.HUMAN_BOX_VERDICT, Q.GLYPH_BAND_DISTANCE, Q.LEDGER_INK_UNDER, Q.STROKE_OWNER, Q.GLYPH_STROKES, Q.CLAIMED_AREA),
    subjects_from=Q.GLYPH_BOX,
    subjects_classed=("ledgerLine",),
    reasons=HUMAN_REFUSAL_REASONS + ("inside_the_staff", "on_a_staff_line",
                                     "tall_not_a_rung", "no_head_on_the_rung",
                                     "ink_under_the_rung", "ledger_line",
                                     "rung_without_boxed_head", "claimed_by:barline", "claimed_by:page_claim",
                                     ABSTAIN.NO_STAFF_GEOMETRY),
    mode=Mode.ADDITIVE,
)
def adjudicate_ledger_is_not_a_ledger(ev: Evidence) -> Ruling:
    """Is this box the detector called a ledger line actually a rung?

    See the module docstring §LEDGER for Sean's convention, for the
    measurement of all three candidate rules on three records, and for why
    `not_at_a_rung_step` is built, recorded and NOT shipped.

    ⚠️ THE HUMAN IS FIRST AND OUTSIDE THE GEOMETRY GATE, for the reason
    `notehead_precision` states one file along: every other rule here needs a
    unit, and putting the human's reading after the gate would throw it away
    on exactly the cells where the machine can say least.

    ⚠️ IT REFUSES, IT DOES NOT DELETE. The `Q.GLYPH_BOX` row stays; what
    changes is that `notehead_precision._ledger_rungs_in_cell` stops counting
    the rung and `export` counts the refusal by name.

    ⚠️⚠️ AND IT CANNOT REACH GATHER'S OWN LADDER, WHICH IS THE FINDING THIS
    DECISION MUST STATE RATHER THAN PAPER OVER. `glyph_owner`'s strongest
    tier reads `Q.GLYPH_LADDER`, and that row is built in GATHER
    (`gather._observe_ladder`) from an anonymous list of rung rectangles: it
    records `expected` and `found` as COUNTS and names NONE of the ledger
    glyphs it matched. The rung -> glyph join does not exist on the record, so
    no ADJUDICATE refusal can discount a GATHER-counted rung without a GATHER
    change — and a GATHER change is invisible to `readjudicate` and needs two
    full re-gathers to price (CLAUDE.md §6b). The join DOES exist in
    ADJUDICATE's own ledger search, where the rungs are glyph subjects, and
    that is where the discount is applied.
    """
    detail, _used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused

    box_row = _glyph_box_row(ev)
    if box_row is None or not isinstance(box_row.value, (list, tuple)) \
            or len(box_row.value) != 5:
        return Ruling.abstain(ABSTAIN.NO_STAFF_GEOMETRY)

    used = [box_row.id]

    cf_row = _ledger_finding(ev, "ledger", box_row)       # ROADMAP 2.277 / 2.284 r5 (the ONE consult under OMR_PAGE_LEDGER_OWNS): claimed ink is final
    if cf_row is not None:
        return _rest_claim_final_refusal(cf_row, box_row, detail)
    gate = _ink_owner_gate_more(ev, "ledger", detail)           # ROADMAP 2.383 (OMR_INK_GATE_MORE_DECIDERS): the one gate, by ink
    if gate is not None:
        return gate

    # ⚠️⚠️ THE ORDER, 3.4g-2, AND WHY. Human (above) -> POSITION (inside the
    # band, then on an outer line: need nothing but the staff) -> SHAPE (tall,
    # and only where no head stands ON the box) -> NOTES (no head on or near
    # the rung). `tall` must precede the head rule or it could never fire on
    # a tall box with no head near it, a declared reason made unreachable.
    # Position precedes the head rule because the head tolerance was
    # MEASURED on boxes OUTSIDE the band and is applied only where it was
    # measured; inside the band Sean's first convention settles it whatever a
    # head does (the head facts are still recorded, for every box that has a
    # cell unit, so a box both conventions condemn shows both).

    # ── the cell's own unit, and the head facts, in the CELL frame ──────────
    #
    # ⚠️ A height and a head distance are lengths inside one cell and
    # `Q.CELL_STAFF_SPACE` is that cell's own staff space; the step is a
    # position on a staff and lives in page pixels. Each is measured in the
    # frame its own unit is in, and neither number is compared with the
    # other — the step only says which way is OUT.
    _name, _x, _y, w_c, h_c = box_row.value
    space = _cell_staff_space(ev)
    step, geom_rows = _ledger_geometry(ev, box_row)
    tall = False
    heads: Optional[Dict[str, Any]] = None
    if space is not None:
        detail["height_spaces"] = round(h_c / space, 4)
        detail["aspect_h_over_w"] = round(h_c / w_c, 4) if w_c else None
        heads = _heads_on_the_rung(ev, box_row, space, step)
        detail.update({k: v for k, v in heads.items() if k != "near"})
        # ── tall_not_a_rung: tall AND no head standing ON it (3.4g-2) ──────
        # ⚠️ RE-MEASURED ON ITS ONE MISS, NOT RETUNED: Sean's crop 9
        # (`glyph/4/1/2/5/14`) is a real rung at 0.68 spaces whose box has
        # swallowed the ink of the head standing on it (nearest head 0.085
        # spaces, eight x-overlapping) — on a MERGING plate the height was
        # measuring the head. The 0.5 floor is unchanged; what changed is
        # that a box a head stands ON is not a barline or a beam whatever it
        # measures. "On" is the two boxes INTERSECTING, which needs no
        # constant. Crop 8 (a beam, heads 2.975 spaces off) still fires.
        tall = (h_c / space > TALL_MIN_HEIGHT_SPACES
                and not heads["head_on_the_box"])

    if step is None:
        # ⚠️ DECLINED, NOT DEFAULTED. Without the staff's own lines in the
        # box's own frame no position rule can run, and a ledger box of
        # unknown position is not thereby a rung. The height rule needs no
        # position, so it still speaks.
        if tall:
            return Ruling(value=True, reason="tall_not_a_rung",
                          used=tuple(used), detail=detail)
        return Ruling.abstain(ABSTAIN.NO_STAFF_GEOMETRY)
    used += geom_rows

    detail["staff_step"] = round(step, 4)
    beyond = _beyond_spaces(step)
    detail["beyond_the_band_spaces"] = round(beyond, 4)
    gap = _line_gap_spaces(step)
    detail["line_gap_spaces"] = round(gap, 4)

    # ⚠️ COMPUTED UNCONDITIONALLY, BEFORE ANY SHIPPED RULE RETURNS, so the
    # held-back measurement stays on the record even where a shipped rule
    # already condemns the box for a different reason — the same discipline
    # `notehead_precision`'s `unladdered_signal` keeps.
    off = _rung_offset_spaces(step)
    detail["rung_step_signal"] = {
        "offset_spaces": None if off is None else round(off, 4),
        "would_fire": off is None or off > RUNG_STEP_TOL_SPACES,
        "ships": RUNG_STEP_SHIPS,
    }

    # ── inside_the_staff: Sean's FIRST convention, 2026-09-24 (`[C90]`) ─────
    # *"the ledger lines will only be on the outside of the staff"*. A box
    # whose centre lies in the band between line 1 and line 5 is not a rung,
    # whatever its distance to a line — which is what `on_a_staff_line`
    # could not say about a box in the MIDDLE of a space (Sean's crops 1 and
    # 10: *"middle of the staff, where there would never be a ledger line"*).
    # ⚠️ NO TOLERANCE, AND THAT IS THE HONEST SHAPE: the band's edges ARE
    # lines 1 and 5, so a box registered a hair outside them is caught by
    # `on_a_staff_line` below at its measured tolerance, not by widening the
    # band with a number the convention does not state.
    if beyond <= 0.0:
        return Ruling(value=True, reason="inside_the_staff",
                      used=tuple(used), detail=detail)

    # ── on_a_staff_line: the OUTER lines only, since 3.4g-2 ─────────────────
    # Everything inside the band is refused above, so this now reaches only a
    # box just OUTSIDE line 1 or line 5 and within the measured registration
    # scatter of it — a staff-line fragment the band test cannot see.
    if gap <= ON_A_STAFF_LINE_TOL_SPACES:
        return Ruling(value=True, reason="on_a_staff_line",
                      used=tuple(used), detail=detail)

    if tall:
        return Ruling(value=True, reason="tall_not_a_rung",
                      used=tuple(used), detail=detail)

    # ── no BOXED head: Sean's SECOND convention (`[C91]`), WITNESSED ─────────
    # *"only happen if there are actual notes in the staff"*. No notehead
    # box x-overlapping the rung within the measured tolerance, and none
    # farther out than it.
    #
    # ⚠️⚠️ ROADMAP 3.4g-3: NO BOXED HEAD IS *CANNOT TELL*, NOT *NO HEAD*.
    # Sean, 2026-09-27, on the four crops 3.4g-2 refused here: two were REAL
    # rungs whose printed notehead the detector never boxed. The detector's
    # recall is the one witness that fails where heads fuse with their
    # rungs, so on its own it may not refuse (CLAUDE.md §2 rule 8). The
    # paper is the second witness — `Q.LEDGER_INK_UNDER`, GATHER's ink
    # fraction in a notehead-sized window on the rung — and only it resolves:
    #   ink well above its own background -> KEPT, `ink_under_the_rung`
    #   ink at the paper's floor          -> REFUSED, `no_head_on_the_rung`
    #   in between, or no witness at all  -> ABSTAINED,
    #                                        `rung_without_boxed_head`
    # An abstained rung is NOT a kept rung for any consumer that counts kept
    # rungs; see FINDINGS §3.4g-3 for the one consumer that does not yet
    # honour that (`notehead_precision._ledger_rungs_in_cell`, lane 2.7b).
    # ⚠️ WITHOUT A CELL UNIT THE HEAD RULE CANNOT RUN AND DOES NOT GUESS:
    # the box falls through to `ledger_line` exactly as it did before 3.4g-2.
    if heads is not None and not heads["near"]:
        witness = _ink_under_the_rung(ev)
        detail["ink_witness"] = witness
        if witness is None:
            declined = ev.refusals(Q.LEDGER_INK_UNDER)
            if declined:
                detail["ink_witness_declined"] = declined[-1].reason
        if witness is not None:
            used.append(witness["row"])
            under, back = witness["under"], witness["background"]
            if (under >= LEDGER_INK_KEPT_MIN and back is not None
                    and under - back >= LEDGER_INK_KEPT_CONTRAST_MIN):
                return Ruling(value=False, reason="ink_under_the_rung",
                              used=tuple(used), detail=detail)
            if under <= LEDGER_INK_REFUSED_MAX:
                return Ruling(value=True, reason="no_head_on_the_rung",
                              used=tuple(used), detail=detail)
        return Ruling(value=None, reason="rung_without_boxed_head",
                      used=tuple(used), detail=detail)
    return Ruling(value=False, reason="ledger_line", used=tuple(used),
                  detail=detail)


def _ink_under_the_rung(ev: Evidence) -> Optional[Dict[str, Any]]:
    """GATHER's `Q.LEDGER_INK_UNDER` on this glyph, or `None`.

    ⚠️ AN ABSTENTION IS NOT A READING OF EMPTY PAPER. GATHER files
    `no_mask` / `no_staff_geometry` where it could not look; `ev.rows`
    returns observations only, so those arrive here as `None` — declined,
    and the decision abstains rather than reading 0.0 into a refusal.
    """
    rows = ev.rows(Q.LEDGER_INK_UNDER)
    if not rows:
        return None
    row = rows[-1]
    try:
        under = float(row.value)
    except (TypeError, ValueError):
        return None
    d = row.detail or {}
    back = d.get("ink_background")
    # ⚠️ ALL FIVE OF GATHER'S NUMBERS RIDE ON THE VERDICT, so the viewer and
    # a crop can show WHICH window saw the head and what the paper beside it
    # read -- a threshold crossed by one window is a different fact from one
    # crossed by all three.
    return {"row": row.id, "under": round(under, 4),
            "background": None if back is None else round(float(back), 4),
            "best_window": d.get("ink_best_window"),
            "windows": d.get("ink_windows"),
            "background_windows": d.get("ink_background_windows")}


#: ROADMAP 2.687 move 4 (switch `OMR_BOX_ON_A_STEM_IS_THE_STEMS`, default ON): the ONE reason a rest box or a sign box whose own ink is a note's
#: stem is refused under; the verdict names the stem, its heads, what the box was called and the share of its ink that is the stem's ([4.2]).
BOX_IS_A_NOTE_STEM = "box_is_the_ink_of_a_note_stem"


def _box_on_a_note_stem(ev: Evidence, detail: Dict[str, Any], used: Tuple[str, ...]) -> Optional[Ruling]:
    """ROADMAP 2.687 move 4: a box the detector called a rest or a sign whose own ink is mostly ONE joined note stem's, with too little ink left
    beside the stem to be a mark of its own, is that stem -- GATHER marked it (`Q.NOTE_STEM_AT`, role `ink_of_a_stem`, `note_stems.file_page`) and
    `note_stems.box_on_stem` is the rule. Asked right after the human, before every other refusal of the family. NEVER a sign or a rest with ink of
    its own beside the stem (a flat's bowl, a quarter rest's hooks): the left-over share keeps it. None: switch off, no mark, or the rule declines."""
    from .. import note_stems as _NS
    if not _NS.box_enabled():
        return None
    rows = ev.rows(Q.NOTE_STEM_AT)
    if not rows:
        return None
    got = _NS.box_on_stem(rows[-1].detail or {})
    if got is None:
        return None
    v = rows[-1].value
    detail.update(note_stem=v[0] if isinstance(v, (list, tuple)) and v else v, stem_heads=got["heads"], was=got["was"],
                  stem_share=got["share"], left_over_share=got["left_over_share"])
    return Ruling(value=True, reason=BOX_IS_A_NOTE_STEM, used=tuple(used) + (rows[-1].id,), detail=detail)


@decision(
    quantity=Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL,
    composed_from=(Q.GLYPH_BOX, Q.HUMAN_BOX_VERDICT,
                   Q.GLYPH_BAND_DISTANCE, Q.STROKE_OWNER, Q.GLYPH_STROKES, Q.CLAIMED_AREA, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.CELL_STAFF_SPACE),
    scope=Kind.GLYPH,
    wants=(Q.GLYPH_BOX, Q.HUMAN_BOX_VERDICT,
           Q.GLYPH_BAND_DISTANCE, Q.STROKE_OWNER, Q.UNBOXED_REST_SHAPE,
           Q.GLYPH_STROKES, Q.CLAIMED_AREA, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.CELL_STAFF_SPACE,      # 2.389 r2: the double-sharp rule reads the cell's staff space; ROADMAP 2.373: the one gate, asked by ink
           Q.NOTE_STEM_AT),                                                                        # ROADMAP 2.687 move 4: GATHER's mark "this box's ink is a note's stem"
    subjects_from=Q.GLYPH_BOX,
    subjects_classed=("accidental",),
    reasons=_human_only_reasons(Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL) + ("claimed_by:barline", "claimed_by:page_claim",
                                                                      "eighth_rest_shaped_ink", "double_sharp_has_no_head_beside",
                                                                      BOX_IS_A_NOTE_STEM),
    mode=Mode.ADDITIVE,
)
def adjudicate_accidental_is_not_an_accidental(ev: Evidence) -> Ruling:
    """Is this box the detector called an accidental a symbol at all?

    HUMAN WITNESS ONLY — see the module docstring. Two of Sean's eighteen
    were `accidentalFlat` and one `accidentalNatural`, and two more were the
    accidentals he marked `belongs to Violin II`, which `glyph_owner` could
    not hear because its domain is the contested NOTEHEAD population.
    `owner:other` reaches this decision and refuses them on the Viola.
    """
    detail, used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused
    on_stem = _box_on_a_note_stem(ev, detail, used)      # ROADMAP 2.687 move 4 (OMR_BOX_ON_A_STEM_IS_THE_STEMS, default ON)
    if on_stem is not None:
        return on_stem
    cf_row = _ledger_finding(ev, "accidental")          # ROADMAP 2.277 / 2.284 r5 (the ONE consult under OMR_PAGE_LEDGER_OWNS): claimed ink is final
    if cf_row is not None:
        return _rest_claim_final_refusal(cf_row, None, detail)
    gate = _ink_owner_gate(ev, "accidental", _glyph_box_row(ev), detail)     # ROADMAP 2.373 (OMR_INK_OWNER_ASKED): the one gate, by ink
    if gate is not None:
        return gate
    # ROADMAP 2.334 (OMR_REST_BOXED_AS_OTHER, default ON): a box says where to look, the ink says the kind. An accidental box standing on ink
    # with an eighth rest's shape (bulb top left, stroke down to the right, alone in the staff) is not an accidental. NEVER a real accidental:
    # a sharp, natural or flat has a full-height stroke on its left, a double sharp is an x about one space tall -- both outside the eighth's
    # windows (`unboxed_rest.eighth_rest_shaped`). The rest itself is read by the 2.99 ink reader, which this refusal lets see the ink.
    from . import unboxed_rest as _ur
    if _ur.rest_boxed_as_other_enabled():
        mine = ev.rows(Q.GLYPH_BOX)
        bb = (mine[-1].detail or {}).get("bbox_page_px") if mine else None
        if bb:
            rest_row = _ur.eighth_rest_under_box(ev, bb)
            if rest_row is not None:
                rd = rest_row.detail or {}
                return Ruling(value=True, reason="eighth_rest_shaped_ink", used=tuple(used) + (rest_row.id,),
                              detail={**detail, "rest_ink": rest_row.subject.to_key(),
                                      **{k: rd.get(k) for k in ("width_spaces", "height_spaces", "staff_step",
                                                                "max_column_share", "column_profile")}})
    if _ur.double_sharp_needs_a_head_enabled() and str(detail.get("class", "")).lower() == "accidentaldoublesharp":
        # ROADMAP 2.389 (c, flag OMR_DOUBLE_SHARP_NEEDS_A_HEAD): a double sharp stands just left of a head at its height; none -> not an accidental
        mine = ev.rows(Q.GLYPH_BOX)
        bb = (mine[-1].detail or {}).get("bbox_page_px") if mine else None
        sp = _cell_staff_space(ev)
        cell = ev.subject.at(Kind.CELL)
        val = mine[-1].value if mine else None
        scale = (float(bb[2]) - float(bb[0])) / float(val[3]) if (bb and isinstance(val, (list, tuple)) and len(val) == 5 and val[3]) else None   # page px per canonical px
        if bb and sp and scale and cell is not None:
            heads = []
            for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
                b = (r.detail or {}).get("bbox_page_px")
                if r.subject != ev.subject and b and isinstance(r.value, (list, tuple)) and r.value and str(r.value[0]).startswith("notehead"):
                    heads.append(b)
            if _ur.accidental_has_no_head_beside(bb, heads, float(sp) * scale):
                return Ruling(value=True, reason=_ur.DOUBLE_SHARP_REASON, used=tuple(used), detail={**detail, "heads_seen": len(heads)})
    return Ruling(value=False, reason="accidental", used=used, detail=detail)


def _rest_on_an_accidentals_ink(ev: Evidence, box_row, detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.340: the refusal of a rest box GATHER's rest-claim step found on an accidental's ink (`page_claim_names.accidental_rest_finding`)."""
    from .. import page_claim_names as _pcn
    if not _pcn.accidental_boxed_as_other_enabled():
        return None
    pb = (box_row.detail or {}).get("bbox_page_px")
    if not pb:
        return None
    cell = ev.subject.at(Kind.CELL)
    if cell is None:
        return None
    hit = _pcn.accidental_rest_finding(ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS), cell.to_key(), pb)
    if hit is None:
        return None
    row, why = hit
    return Ruling(value=True, reason=_pcn.ACC_REST_REFUSAL, used=(box_row.id, row.id), detail={**detail, "ink_is": why, "read_by": "page_claim_names.rest_standing"})


def _ink_owner_gate(ev: Evidence, family: str, box_row: Any, detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.373 (flag `OMR_INK_OWNER_ASKED`, default ON since 2026-12-02; OFF: None, nothing read): THE ONE GATE, asked BY INK -- a box whose own ink (lines it
    does not hold left out) is mostly ink an earlier page-wide reader claimed is that mark's: refused BY it (the owner named in the detail), never
    given another answer. A claim filed from a twin box on the same ink, or from boxes all refused, is not obeyed (`ink_owner.ask`)."""
    from .. import ink_owner as _IO
    if box_row is None or not _IO.asked():
        return None
    claims = ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS, subject=box_row.subject)   # every page claim filed on its page, staff or cell
    got = _IO.ask(ev, box_row, family, claims, strokes_of=lambda s: ev.rows(Q.GLYPH_STROKES, subject=s),
                  refused_as_head=((lambda s: None) if family == "ledger" else      # the ledger decider runs BEFORE the head decider (adjudicate.ORDER): no head verdict yet; a head claim is its own kind there
                                   (lambda s: ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=s))))
    if not got:
        return None
    if got.get("set_aside"):
        detail["ink_owner_set_aside"] = got["set_aside"]
    if not got.get("refuse"):
        return None
    d = {**detail, "ink_owner": {k: got[k] for k in ("owner", "share", "held_px", "own_px", "margin")}}
    used = tuple([box_row.id] + list(got.get("claims") or ()) + list(got.get("glyph_strokes") or ()))
    r = Ruling(value=True, reason="claimed_by:page_claim", used=used, detail=d)
    return _margins.attach(r, margin=float(got["margin"]), axis="ink_share_held", unit="fraction of the box's own ink an earlier claim holds",
                           band=None, would_choose=(True,))


def _ink_owner_gate_more(ev: Evidence, family: str, detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.383 (flag `OMR_INK_GATE_MORE_DECIDERS`, default ON; with it OFF: None, nothing read): the dynamic, articulation, ledger, tuplet-marker and arpeggiato
    deciders ask THE ONE GATE exactly as the head, rest and accidental deciders do (`_ink_owner_gate`: same call, same refusal wording, the owner named in
    the detail). Asked AFTER the register's own consult, so a claim the register already ruled on is its answer and is never asked twice."""
    from .. import ink_owner as _IO
    if not _IO.more_asked():
        return None
    return _ink_owner_gate(ev, family, _glyph_box_row(ev), detail)


@decision(
    quantity=Q.REST_IS_NOT_A_REST,
    composed_from=(Q.GLYPH_BOX, Q.REST, Q.HUMAN_BOX_VERDICT,
                   Q.GLYPH_BAND_DISTANCE, Q.CELL_BOX, Q.STAFF_LINES,
                   Q.STAFF_SPACING, Q.NOTEHEAD_CLASS,
                   Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.CELL_STAFF_SPACE,
                   Q.STEM, Q.STEM_SLASH, Q.LETTER_LOOK_COVER,
                   Q.REST_INK_CONTACT, Q.CLAIMED_AREA, Q.CLEF, Q.SLOT_INDEX, Q.PART_KEY, Q.MARGIN_LABEL, Q.STROKE_OWNER,
                   Q.GLYPH_STROKES, Q.PAGE_STROKE),
    scope=Kind.GLYPH,
    wants=(Q.GLYPH_BOX, Q.REST, Q.HUMAN_BOX_VERDICT,
           Q.GLYPH_BAND_DISTANCE, Q.CELL_BOX, Q.STAFF_LINES,
           Q.STAFF_SPACING, Q.NOTEHEAD_CLASS, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
           Q.CELL_STAFF_SPACE, Q.STEM, Q.STEM_SLASH, Q.STEM_HEAD_CONTACT,
           Q.LETTER_LOOK_COVER, Q.REST_INK_CONTACT, Q.CLAIMED_AREA, Q.CLEF, Q.SLOT_INDEX, Q.PART_KEY, Q.MARGIN_LABEL, Q.STROKE_OWNER,
           Q.GLYPH_STROKES,
           Q.MARK_GROUP,       # ROADMAP 2.730 rule 2 (OMR_STACCATO_WEDGE_IS_NEVER_A_REST, default ON 2026-12-31 (Sean)): a head's own ink centre
           Q.NOTE_STEM_AT,     # ROADMAP 2.687 move 4: GATHER's mark "this box's ink is a note's stem"
           Q.PAGE_STROKE),     # ROADMAP 2.373: the one gate, asked by ink; ROADMAP 2.567: `Q.PAGE_STROKE`, the page strokes `rest_flag.measure` joins by ink (OMR_REST_NEVER_ON_A_FLAG)
    subjects_from=Q.REST,
    reasons=HUMAN_REFUSAL_REASONS + (_OK[Q.REST_IS_NOT_A_REST],
                                     "rest_on_a_dynamic_letter",
                                     "rest_is_a_duplicate_box",
                                     "rest_in_a_key_signature_slot",
                                     "rest_is_a_meter_digit", "inside_the_meter",
                                     "claimed_by:meter", "claimed_by:clef", "claimed_by:leading_column", "claimed_by:key_signature",
                                     "claimed_by:word", "claimed_by:bracket", "claim_narrowed:word", "claim_narrowed:bracket",
                                     "claimed_by:barline", "claimed_by:page_claim",
                                     "claim_narrowed:clef", "claim_narrowed:meter", "claim_narrowed:leading_column",
                                     "claim_narrowed:key_signature",
                                     "one_ink_merged",
                                     "rest_is_a_slashed_stem",
                                     "rest_clipped_by_crop",
                                     "rest_has_a_stem",
                                     "rest_is_the_flag_of_a_stem",     # ROADMAP 2.567 (OMR_REST_NEVER_ON_A_FLAG, default ON, landed 2026-12-16)
                                     "rest_touches_two_staff_lines",
                                     "rest_off_center",
                                     "whole_rest_hangs", "whole_rest_ink_not_a_block", "claim_narrowed:arc",
                                     "rest_is_arc_ink",       # ROADMAP 2.531 r3 (OMR_REST_LINE_AND_SIDE, ON)
                                     "rest_outside_its_staff",
                                     "rest_overlaps_a_notehead",
                                     "rest_is_a_barline",
                                     "rest_narrower_than_its_class",
                                     "rest_stroke_into_a_head",
                                     "rest_owner_refused", "rest_holds_a_stem",
                                     "rest_is_an_accidentals_ink",
                                     BOX_IS_A_NOTE_STEM,     # ROADMAP 2.687 move 4 (OMR_BOX_ON_A_STEM_IS_THE_STEMS, default ON)
                                     "rest_is_a_staccato_wedge"),     # ROADMAP 2.730 rule 2 (OMR_STACCATO_WEDGE_IS_NEVER_A_REST, default ON 2026-12-31 (Sean))
    mode=Mode.ADDITIVE,
)
def adjudicate_rest_is_not_a_rest(ev: Evidence) -> Ruling:
    """Is this box the detector called a rest a symbol at all?

    HUMAN WITNESS, THEN ROADMAP 2.15's DUPLICATE-BOX GEOMETRY, THEN ROADMAP
    2.33's SIX REFUSALS (module docstrings §REST-PLACEMENT and
    §REST-VS-NOTEHEAD, in the order they are checked below):

      1. `rest_clipped_by_crop`  -- flush against the cell's own crop edge
                                    (a notehead sliced in half by the crop
                                    reads as this shape; checked FIRST as
                                    the direct, named cause).
      2. `rest_has_a_stem`       -- any rest class: a `Q.STEM` box overlaps
                                    this mark's own box. A rest never has a
                                    stem.
      3. `rest_touches_two_staff_lines` -- `restWhole`/`restHalf` ONLY: the
                                    ink's top and bottom edges each sit on a
                                    DIFFERENT staff line -- a notehead
                                    filling a whole space, not a rest
                                    hanging from (whole) or sitting on
                                    (half) exactly one.
      4. `rest_off_center`       -- WHOLE rests only, far from the bar's own
                                    horizontal centre.
      5. `rest_outside_its_staff` -- any rest class, farther outside the
                                    staff band than that class is ever seen
                                    to go (a per-class window, tight for
                                    whole/half/`restHBar`, wider for
                                    quarter-and-smaller).
      6. `rest_overlaps_a_notehead` / `rest_touches_two_staff_lines` -- this
                                    box's ink is also a decided notehead's
                                    ink; for `restWhole`/`restHalf`, rule 3's
                                    shape test RESOLVES which reading stands
                                    (see §REST-VS-NOTEHEAD); for every other
                                    class, an overlap always refuses the
                                    rest, as before this recalibration.

    ⚠️ NOT A SECOND REST-VALUE GEOMETRY: the rest's SLOT (which LINE it hangs
    on, and so what it is WORTH) is lane 2.12b-cal's open question
    (`rhythm.py`), and a rival copy of that here would be the second reader
    of one fact this project keeps paying for. 2.15's question, and 2.33's,
    are narrower and do not touch it: not *what is this rest worth*, but *is
    this box the SAME PHYSICAL INK as another mark*, or *is it geometrically
    where this project has ever seen its class printed*, or *does its own
    ink shape/attachment say notehead instead* -- answered from
    `Q.GLYPH_BOX`'s geometry, `Q.REST`'s class, `Q.STEM`'s boxes and
    `Q.CELL_BOX`/`Q.STAFF_LINES`/`Q.STAFF_SPACING`'s frame, all already
    filed at GATHER, never from a slot reading. `Q.REST` is read for the
    domain — every rest glyph and only those.
    """
    _ = ev.rows(Q.REST)       # the domain's own quantity, declared and read
    detail, used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused
    on_stem = _box_on_a_note_stem(ev, detail, used)      # ROADMAP 2.687 move 4 (OMR_BOX_ON_A_STEM_IS_THE_STEMS, default ON)
    if on_stem is not None:
        return on_stem
    box_row = _glyph_box_row(ev)
    if box_row is not None:
        # ROADMAP 2.340 (`OMR_ACCIDENTAL_BOXED_AS_OTHER`, default ON): a sharp or natural stands just left of its note at its height; whatever the
        # detector called it, that ink is the note's accidental and never a rest. GATHER's rest-claim step found this box on such ink (and filed no
        # rest claim; the accidental reader claimed it): connected here, never re-measured.
        acc_rest = _rest_on_an_accidentals_ink(ev, box_row, detail)
        if acc_rest is not None:
            return acc_rest
        gate = _ink_owner_gate(ev, "rest", box_row, detail)     # ROADMAP 2.373 (OMR_INK_OWNER_ASKED): the one gate, by ink
        if gate is not None:
            return gate
        # ROADMAP 2.100, AFTER the human and BEFORE every rest rule: nothing
        # but a clef stands before a key signature's accidentals (Sean,
        # 2026-10-12), so a rest-named box in the signature's slots is the
        # signature's own ink boxed under a second name. Geometry of the
        # header, never the bar sum (`key_slots` module docstring).
        # ROADMAP 2.183 (`OMR_KEY_SIGNATURE_CLAIM` + the register, both default ON since 2026-10-23): the key run is a claim in the register, consulted just below; this
        # geometry gate runs only when that flag is switched off (it has been ON by default since 2026-10-23).
        in_key = None if _claimed_by.key_active() else _key_slots.key_slot_occupant(ev, box_row)
        if in_key is not None:
            detail.update(in_key["detail"])
            return Ruling(value=True, reason="rest_in_a_key_signature_slot",
                          used=(box_row.id,) + in_key["used"], detail=detail)
        # ROADMAP 2.100 (Sean 2026-10-12, tiles 3 and 13: "time signatures"):
        # a rest-class box standing in the column the system's printed time
        # signature occupies, read off the sibling staves' digit boxes.
        # ROADMAP 2.177 (flag `OMR_METER_OBJECT`, LANDED ON 2026-10-20, default ON): the meter's claim is the numerals' MEASURED box; with the flag ON the
        # 18-space `meter_column` (which swallowed real eighth rests) is not consulted.
        # ROADMAP 2.181 (flag `OMR_CLAIMED_REGISTER`, default ON): the ONE register consult, in place of the 2.177 meter read; a
        # claim too weak to refuse NARROWS at the end instead.
        # ROADMAP 2.284 r5 (`OMR_PAGE_LEDGER_OWNS`): the ONE consult, read once here; its three parts stand where the three old consults stood
        ic = _ink_consult.consult(ev, box_row, "rest", head=False, tail_reads=lambda: _key_tail_reads(ev)) if _ink_consult.enabled() else None
        if ic is not None:
            claim = ic.register
        else:
            claim = _claimed_by.consult(ev, box_row, head=False, tail_reads=lambda: _key_tail_reads(ev)) if _claimed_by.enabled() else None
        if claim is not None and claim.refuse:
            detail.update(claim.detail)
            return _rest_claim_refusal(claim, box_row, detail)
        cf_row = ic.ledger if ic is not None else _claim_final.finding(ev, box_row)       # ROADMAP 2.277 (flag OMR_CLAIM_FINAL, default ON): claimed ink is final
        if cf_row is not None:
            return _rest_claim_final_refusal(cf_row, box_row, detail)
        if _inside_meter.enabled() and not _claimed_by.enabled():
            claimed = _inside_meter.read(ev, box_row, ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS), head=False)
            if claimed is not None:
                detail.update(claimed.detail)
                return _margins.attach(
                    Ruling(value=True, reason="inside_the_meter", used=claimed.used, detail=detail),
                    margin=claimed.margin, axis="ink_share_inside", unit="fraction of the box's ink inside the area", band=None,
                    would_choose=(True,))
        in_meter = (None if _inside_meter.enabled() else _key_slots.meter_column_occupant(ev, box_row))
        if in_meter is not None:
            detail.update(in_meter["detail"])
            return Ruling(value=True, reason="rest_is_a_meter_digit",
                          used=(box_row.id,) + in_meter["used"],
                          detail=detail)
        dup = _duplicate_box_refusal(ev, box_row, detail)
        if dup is not None:
            return dup
        # ROADMAP 2.238 (`OMR_OWNER_SHAPE`, default ON): the reworked stroke owner decides the cross-family questions ONCE, here, where
        # the first of them stood: refused -> refused; owns -> the covered rules below (`rest_on_a_dynamic_letter`,
        # `rest_overlaps_a_notehead`, `rest_stroke_into_a_head`) do not decide; contested / silent -> they decide as before (rule 8).
        owner_says, owner_lost, owner_vid = ic.shape if ic is not None else _stroke_owner.box_says(ev, ev.subject.to_key())
        holds_stem = owner_says == "refused" and _stroke_owner.veto_rule(ev, ev.subject.to_key()) == "rest_holds_a_stem"
        if holds_stem:
            # 2.238 round 3 (Sean's r2 tile 1, Brahms 5/0/13/2): the rest box's ink is a note's stem, but that note's stem is not read
            # (GATHER deleted the strokes inside the rest box before `Q.STEM`), so refusing the box left the bar unable to sum and main's
            # real eighth was held out red. The evidence may not cost a written note: the old rules decide; a box they keep is written
            # NARROWED (blue), never plain.
            detail["owner"] = {"lost": owner_lost, "verdict": owner_vid, "veto": "rest_holds_a_stem"}
            owner_says = "silent"
        if owner_says == "refused":
            # the refusal keeps the NAME of the evidence that decided it; the owner is recorded as the decider
            owner_veto = _stroke_owner.veto_rule(ev, ev.subject.to_key())
            detail["owner"] = {"lost": owner_lost, "verdict": owner_vid, "veto": owner_veto}
            owner_used = tuple(list(used) + ([owner_vid] if owner_vid else []))
            if owner_veto == "letter_look_cover":
                return Ruling(value=True, reason="rest_on_a_dynamic_letter", used=owner_used, detail=detail)
            if owner_veto == "rest_stroke_into_a_head":
                # the rule's own ruling (its reason and its 2.106 margin): the veto fired on the same row past the same cuts + noise
                stroke_head = _rest_stroke_into_head_refusal(ev, box_row, detail)
                if stroke_head is not None:
                    return stroke_head
            return Ruling(value=True, reason="rest_owner_refused", used=owner_used, detail=detail)
        owner_decides = owner_says == "owns"
        if owner_decides:
            detail["owner"] = {"owns": True, "verdict": owner_vid}
        # ROADMAP 2.107: a rest whose ink the second look read as a dynamic
        # letter (the `s` of an `sf` boxed `rest16th`).
        cover_row, cover_share = _letter_cover.cover_of(
            ev.rows(Q.LETTER_LOOK_COVER), detail)
        if _letter_cover.refuses(cover_share) and not owner_decides:
            detail["read_by"] = "letter_look"
            return _letter_cover.with_margin(
                Ruling(value=True, reason="rest_on_a_dynamic_letter",
                       used=(box_row.id, cover_row.id), detail=detail),
                cover_share, would_choose="rest")
        clipped = _rest_clipped_by_crop_refusal(ev, box_row, detail)
        if clipped is not None:
            return clipped
        stem = _rest_has_a_stem_refusal(ev, box_row, detail)
        if stem is not None:
            return stem
        # ROADMAP 2.71, AFTER `rest_has_a_stem` so a refusal already standing
        # keeps its reason: this one only adds the rest `rest_has_a_stem`
        # cannot say (a quarter rest's own stroke reads as a stem).
        slashed = _rest_on_a_slashed_stem_refusal(ev, box_row, detail)
        if slashed is not None:
            return slashed
        # ROADMAP 2.567 (flag OMR_REST_NEVER_ON_A_FLAG, default ON, landed 2026-12-16): a rest stands free; ink joined to the free end of a stem that carries a
        # notehead is that stem's flag. Quarter / eighth classes (the block rests have (c) above); abstains where the ink cannot tell.
        flag_of_stem = _rest_is_the_flag_of_a_stem(ev, box_row, detail)
        if flag_of_stem is not None:
            return flag_of_stem
        # ROADMAP 2.531 r3 (flag OMR_REST_LINE_AND_SIDE, default ON; Sean 2026-12-15, Litolff p11: "a part of a tie where it coincides with a staff
        # line"): a rest is never a tie's or slur's ink. Where the block's ink runs on into the arc box's own ink, it is the place the arc crosses the
        # line. A rest standing under or over an arc, with no arc ink leaving its ends at its height, is untouched.
        arc_ink = _rest_is_arc_ink(ev, box_row, detail)
        if arc_ink is not None:
            return arc_ink
        two_lines = _rest_touches_two_staff_lines_refusal(ev, box_row, detail)
        if two_lines is not None:
            hangs = _whole_rest_hangs_narrowing(ev, box_row, two_lines, used, detail)
            return hangs if hangs is not None else two_lines
        # ROADMAP 2.230 m1 (flag `OMR_WHOLE_REST_HANGS`; Sean 2026-10-29, page-facts "A whole rest need not be centred"): the centre test is
        # not part of the decision with the flag ON -- the shape against the local lines decides it, its x in the bar is no evidence.
        if str(detail.get("class")) == "restWhole" and not whole_rest_hangs_enabled():
            off_center = _rest_off_center_refusal(ev, box_row, detail)
            if off_center is not None:
                return off_center
        # With the flag ON the box is read by its OWN INK instead (Sean 2026-10-29: a displaced rest in a multi-voice bar is real, so no
        # staff-position band): the stroke owner tested every stroke the box covers against the whole-rest block shape (`stroke_owner`
        # `whole_rest`: blob or horizontal, h <= BLOCK_MAX_H_SP, w <= REST_BLOCK_MAX_W_SP) and the box owns none -> not a rest block.
        if str(detail.get("class")) == "restWhole" and whole_rest_hangs_enabled():
            not_block = _whole_rest_ink_not_a_block_refusal(ev, box_row, detail)
            if not_block is not None:
                return not_block
        vertical = _rest_vertical_window_refusal(ev, box_row, detail)
        if vertical is not None:
            return vertical
        # 2.238: `owns` does not silence this rule (its evidence was not moved into the owner)
        overlap = _rest_overlaps_notehead_refusal(ev, box_row, detail)
        if overlap is not None:
            return overlap
        # ROADMAP 2.105(c): LAST, so every refusal already standing keeps its
        # reason; this only adds the barline the others could not name.
        barline = _rest_is_a_barline_refusal(ev, box_row, detail)
        if barline is not None:
            return barline
        # ROADMAP 2.150, LAST again: only adds the narrow box no earlier rule named (a note's stem, a flag's stem).
        if rest_width_floor_enabled():
            narrow = _rest_narrower_than_its_class_refusal(ev, box_row, detail)
            if narrow is not None:
                return narrow
        # ROADMAP 2.150b, LAST of all (flag-gated; GATHER files its row only while the flag is ON).
        if _rest_ink.enabled() and not owner_decides:
            stroke_head = _rest_stroke_into_head_refusal(ev, box_row, detail)
            if stroke_head is not None:
                return stroke_head
        # ROADMAP 2.181: a claim holds this rest box but is too weak to refuse it, and no rule refused it: NARROWED {rest, the
        # owner's ink}, the rest first (written, blue), never refused on a guess.
        if claim is not None and not claim.refuse:
            detail.update(claim.detail)
            return _rest_claim_narrowing(claim, used, detail)
        # ROADMAP 2.186 (flag `OMR_ONE_INK_ONE_MARK`): this box absorbed another class of the family on its ink (`staged/one_ink.py`);
        # no rule above refused it, so it is a rest WRITTEN GUESSED (blue) with the classes it chose between, unless the margin clears
        # the READ bar (unset: nothing does). Placed AFTER every refusal, so a stem tip or a barline+ff is still refused by the rule that
        # names it.
        merged = (box_row.detail or {}).get("one_ink")
        if merged:
            detail["one_ink"] = merged
            if not _one_ink.reads(merged.get("margin")):
                return _one_ink_rest_narrowing(merged, used, detail)
        if holds_stem:
            from ..record import Candidate
            return Ruling.narrow((Candidate(value=False, support=1.0), Candidate(value=True, support=1.0)), "rest_holds_a_stem",
                                 used=tuple(list(used) + ([owner_vid] if owner_vid else [])), **detail)
    wedge = _staccato_wedge_refusal(ev, box_row, detail)       # ROADMAP 2.730 rule 2, LAST: only a box no rule above touched
    if wedge is not None:
        return wedge
    return Ruling(value=False, reason="rest", used=used, detail=detail)


def _staccato_wedge_refusal(ev: Evidence, box_row, detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.730 rule 2 (`wedge_not_a_rest`, switch OFF: None, nothing read): an eighth-or-shorter rest box whose OWN stroke ink has no tail
    and stands over or under a note is that note's staccato. The mark's height and place are its stroke ink; the note is its head's ink centre
    (`Q.MARK_GROUP`, a head with no head ink is not asked) and its stem's ink ends (`Q.NOTE_STEM_AT`). The box only converts canonical units to
    page pixels. NEVER where any of these is unread (cannot tell is not "no tail")."""
    if not _wedge.enabled() or box_row is None:
        return None
    kind = str(box_row.value[0])
    if not kind.lower().startswith(("rest8th", "rest16th", "rest32nd")):
        return None
    gs = ev.rows(Q.GLYPH_STROKES)
    mark = _wedge.ink_box((gs[-1].detail or {}).get("page_ink") or ()) if gs else None
    if mark is None:
        return None
    cell = ev.subject.at(Kind.CELL)
    space = ev.rows(Q.CELL_STAFF_SPACE, subject=cell)
    page = (box_row.detail or {}).get("bbox_page_px")
    if not space or not page or len(box_row.value) < 5 or not float(box_row.value[4]):
        return None
    sp = float(space[-1].value) * (page[3] - page[1]) / float(box_row.value[4])
    if sp <= 0 or not _wedge.has_no_tail(mark, sp):
        return None
    heads = []
    for r in ev.rows(Q.MARK_GROUP, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        d = r.detail or {}
        centre = d.get("ink_centre")
        if d.get("family") != "notehead" or not centre or not d.get("head_ink_px"):
            continue
        refused = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
        if refused is not None and refused.outcome is Outcome.DECIDED and refused.value is True:
            continue
        ends = []
        for row in ev.rows(Q.NOTE_STEM_AT, subject=r.subject):
            for j in (row.detail or {}).get("joins") or ():
                box, up, down = j.get("head_rows"), j.get("past_up"), j.get("past_down")
                if not box or up is None or down is None:
                    continue
                ends.append(("up", box[0] - up) if up > down else ("down", box[1] + down))
        heads.append({"key": r.subject.to_key(), "cx": float(centre[0]), "cy": float(centre[1]), "ends": ends, "row": r.id})
    at = _wedge.note_at(mark, heads, sp)
    if not at:
        return None
    detail.update(wedge_ink=[round(float(v), 1) for v in mark], wedge_height_sp=round((mark[3] - mark[1]) / sp, 2),
                  notes=[k for k, _w in at], where=at[0][1])
    return Ruling(value=True, reason="rest_is_a_staccato_wedge", used=(box_row.id, gs[-1].id), detail=detail)


@decision(
    quantity=Q.ARPEGGIATO_IS_NOT_AN_ARPEGGIATO,
    composed_from=(Q.GLYPH_BOX, Q.HUMAN_BOX_VERDICT,
                   Q.GLYPH_BAND_DISTANCE, Q.CELL_STAFF_SPACE, Q.CLAIMED_AREA, Q.STROKE_OWNER, Q.GLYPH_STROKES, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    scope=Kind.GLYPH,
    wants=(Q.GLYPH_BOX, Q.HUMAN_BOX_VERDICT,
           Q.GLYPH_BAND_DISTANCE, Q.CELL_STAFF_SPACE, Q.CLAIMED_AREA, Q.STROKE_OWNER, Q.UNBOXED_REST_SHAPE, Q.GLYPH_STROKES, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    subjects_from=Q.GLYPH_BOX,
    subjects_classed=("arpeggiato",),
    reasons=_human_only_reasons(Q.ARPEGGIATO_IS_NOT_AN_ARPEGGIATO)
    + ("in_a_key_signature_slot", "claimed_by:key_signature", "claimed_by:barline", "claimed_by:page_claim",
       "quarter_rest_shaped_ink"),
    mode=Mode.ADDITIVE,
)
def adjudicate_arpeggiato_is_not_an_arpeggiato(ev: Evidence) -> Ruling:
    """Is this box the detector called an arpeggiato a symbol at all?

    HUMAN WITNESS ONLY, and its only consumer is the EXPORT census: the
    family has no quantity (`gather_coverage.FAMILY_TO_Q["arpeggiato"] is
    None`) and no exporter writes one. Three of Sean's eighteen were these.
    """
    detail, used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused
    in_key = _key_slot_refusal(ev, detail)
    if in_key is not None:
        return in_key
    cf_row = _ledger_finding(ev, "arpeggiato")          # ROADMAP 2.277 / 2.284 r5 (the ONE consult under OMR_PAGE_LEDGER_OWNS): claimed ink is final
    if cf_row is not None:
        return _rest_claim_final_refusal(cf_row, None, detail)
    gate = _ink_owner_gate_more(ev, "arpeggiato", detail)       # ROADMAP 2.383 (OMR_INK_GATE_MORE_DECIDERS): the one gate, by ink
    if gate is not None:
        return gate
    # ROADMAP 2.339 (OMR_QUARTER_REST_BOXED_AS_OTHER, default ON): an arpeggiato box standing on ink with a quarter rest's shape, alone in
    # the staff, is not an arpeggio. NEVER a real arpeggio: a wavy line standing immediately left of a chord (`quarter_rest_shaped` keeps
    # the 2.99 head-beside guard). The 2.99 ink reader then reads the rest.
    from . import unboxed_rest as _ur
    if _ur.quarter_rest_boxed_as_other_enabled():
        mine = ev.rows(Q.GLYPH_BOX)
        bb = (mine[-1].detail or {}).get("bbox_page_px") if mine else None
        if bb:
            rest_row = _ur.eighth_rest_under_box(ev, bb, shaped=_ur.quarter_rest_shaped)
            if rest_row is not None:
                rd = rest_row.detail or {}
                return Ruling(value=True, reason="quarter_rest_shaped_ink", used=tuple(used) + (rest_row.id,),
                              detail={**detail, "rest_ink": rest_row.subject.to_key(),
                                      **{k: rd.get(k) for k in ("width_spaces", "height_spaces", "staff_step",
                                                                "column_profile", "right_head")}})
    return Ruling(value=False, reason="arpeggiato", used=used, detail=detail)


#: ROADMAP 2.60 (lane-arc-not-a-line) -- the thresholds `Q.ARC_INK_SHAPE` is
#: read against, FIXED BEFORE ANY COUNT WAS TAKEN. A staff line is a straight
#: horizontal stroke through the whole box; erased, it leaves nothing curved,
#: so: a box at least this wide, a staff line through it, and under this share
#: of its columns holding curve-shaped ink.
ARC_LINE_MIN_WIDTH_SPACES = 2.5
ARC_LINE_MAX_COVERAGE = 0.35
#: A barline is a straight vertical stroke: a box no wider than a space and
#: at least two spaces tall, most of whose columns are one tall vertical run.
ARC_BARLINE_MAX_WIDTH_SPACES = 1.0
ARC_BARLINE_MIN_HEIGHT_SPACES = 2.0
ARC_BARLINE_MIN_TALL_COLS = 0.6


#: ROADMAP 2.252 r5 (flag `OMR_ARC_TRACE_NOT_A_LINE`, default ON since 2026-11-03). CAUSE (benchmarks/omr-arc-binding-2026-10/FINDINGS.md, r5; Sean's
#: r3/r4 tile 12, Brahms p5 `5/1/5/4/8`): a tie that runs ALONG a staff line for most of its length (Breitkopf's dotted-quarter ties
#: across a barline) loses its middle with the line when `Q.ARC_INK_SHAPE` erases the line, so the box reads "no curve" (coverage 0.16)
#: and is refused `ink_is_a_staff_line` -- while GATHER's page-wide trace (`arcs_system`, ROADMAP 2.166) followed it as a curve that
#: BOWS (a flat trace on a line is abstained there, 2.60's fakes; a straight one is refused, 2.245) from one head to another at one
#: position (`two_heads_one_position_adjacent`). Brahms p0/p5: 12 such boxes, all 12 real ties on my crop look; Litolff p2-3/p10-11: 1.
#: The trace is filed on the curve's LEFTMOST piece; only that piece is read here (a later piece keeps its refusal, counted).
#: CONVENTION: a staff line is straight and does not bow (2.60); a tie joins two adjacent heads at one position (page-facts s1).
#: WHAT WOULD FALSIFY IT: a box kept here that Sean reads as a staff line, or as no arc.
ARC_TRACE_NOT_A_LINE_ENV = "OMR_ARC_TRACE_NOT_A_LINE"
ARC_TRACE_TIE_SHAPE = "two_heads_one_position_adjacent"


def arc_trace_not_a_line_enabled() -> bool:
    """`OMR_ARC_TRACE_NOT_A_LINE` (ROADMAP 2.252 r5), default ON; an explicit 0/false/no/off disables."""
    return os.environ.get(ARC_TRACE_NOT_A_LINE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _traced_tie(ev: Evidence) -> Optional[str]:
    """The id of this box's own `Q.SYSTEM_ARC` row where the page-wide trace read a tie's shape through it, else None."""
    for r in ev.rows(Q.SYSTEM_ARC):
        if r.value == ARC_TRACE_TIE_SHAPE:
            return r.id
    return None


def _arc_ink_refusal(ev: Evidence, detail: Dict[str, Any]
                     ) -> Optional[Ruling]:
    """The box's own ink says it is a straight line, not a curve.

    Reads GATHER's `Q.ARC_INK_SHAPE` (the erased raster, measured LOCALLY in
    the arc's own cell). ABSTAINS NOTHING: a declined or missing reading
    leaves the box standing as it did, never refused on a guess.
    """
    rows = ev.rows(Q.ARC_INK_SHAPE)
    if not rows:
        return None
    row = rows[-1]
    d = row.detail or {}
    try:
        cov = float(row.value)
        width = float(d["width_spaces"])
        height = float(d["height_spaces"])
        tall = float(d["tall_cols"])
        n_lines = int(d["lines_in_box"])
    except (KeyError, TypeError, ValueError):
        return None
    detail.update(ink_coverage=cov, ink_tall_cols=tall,
                  ink_lines_in_box=n_lines, width_spaces=width,
                  height_spaces=height)
    if (n_lines >= 1 and width >= ARC_LINE_MIN_WIDTH_SPACES
            and cov < ARC_LINE_MAX_COVERAGE):
        traced = _traced_tie(ev) if arc_trace_not_a_line_enabled() else None
        if traced is not None:
            # ROADMAP 2.252 r5: the page-wide trace followed a BOWED curve through this box from one head to another at one position
            # (a tie's shape): a staff line does not bow, so the box is not a staff line (counted on the detail, the box stands)
            detail.update(staff_line_refusal_overruled_by=traced)
            return None
        return Ruling(value=True, reason="ink_is_a_staff_line",
                      used=(row.id,), detail=detail)
    if (width <= ARC_BARLINE_MAX_WIDTH_SPACES
            and height >= ARC_BARLINE_MIN_HEIGHT_SPACES
            and tall >= ARC_BARLINE_MIN_TALL_COLS):
        return Ruling(value=True, reason="ink_is_a_barline",
                      used=(row.id,), detail=detail)
    return None


@decision(
    quantity=Q.ARC_IS_NOT_AN_ARC,
    composed_from=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.ARC_BOX, Q.HUMAN_BOX_VERDICT,
                   Q.GLYPH_BAND_DISTANCE, Q.ARC_INK_SHAPE,
                   Q.CELL_STAFF_SPACE, Q.CLAIMED_AREA, Q.SYSTEM_ARC),
    scope=Kind.GLYPH,
    wants=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.ARC_BOX, Q.HUMAN_BOX_VERDICT,
           Q.GLYPH_BAND_DISTANCE, Q.ARC_INK_SHAPE, Q.CELL_STAFF_SPACE, Q.CLAIMED_AREA, Q.SYSTEM_ARC),
    subjects_from=Q.ARC_BOX,
    reasons=_human_only_reasons(Q.ARC_IS_NOT_AN_ARC)
    + ("ink_is_a_staff_line", "ink_is_a_barline",
       "in_a_key_signature_slot", "claimed_by:key_signature"),
    mode=Mode.ADDITIVE,
)
def adjudicate_arc_is_not_an_arc(ev: Evidence) -> Ruling:
    """Is this box the detector called a slur or a tie a symbol at all?

    A human refusal first. Then the box's OWN INK (`Q.ARC_INK_SHAPE`,
    ROADMAP 2.60): a box that holds no curved ink once the staff lines are
    erased and has a staff line through it is a STAFF LINE
    (`ink_is_a_staff_line`); a narrow tall box that is one vertical stroke is
    a BARLINE (`ink_is_a_barline`). Both are refusals with a named reason --
    the box stays in the record, the arc grammar and export skip it.
    ⚠️ NOT a second opinion on `Q.ARC_KIND`: *slur or tie* and *a symbol or
    not* are different questions and this asks only the second.
    """
    _ = ev.rows(Q.ARC_BOX)       # the domain's own quantity, declared and read
    detail, used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused
    in_key = _key_slot_refusal(ev, detail)
    if in_key is not None:
        return in_key
    by_ink = _arc_ink_refusal(ev, detail)
    if by_ink is not None:
        return by_ink
    ink = _ink_consult_refusal(ev, "arc", detail)          # ROADMAP 2.284 r5 (OMR_PAGE_LEDGER_OWNS): the ONE consult
    if ink is not None:
        return ink
    return Ruling(value=False, reason="arc", used=used, detail=detail)


def _letter_is_a_note(ev: Evidence, detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.737 rule 1, the letter's side (switch `OMR_BOX_KEEPS_ONLY_ITS_OWN_INK`, default ON 2026-12-31 (Sean); at 0: None, nothing read): a head and a letter cannot both
    own one ink. Brahms p1 Horn bar 8: an f was boxed over a head, its stem and its flag; the head is a note, so the f is not a letter. Asked only of a
    black head of the letter's own cell already DECIDED a head whose ink touches a stem; `box_own_ink.letter_ink_is_a_notes` holds the rule, by ink."""
    from .. import box_own_ink as _BOI
    if not _BOI.own_ink_enabled():
        return None
    mine = ev.rows(Q.GLYPH_STROKES)
    letter_ink = (mine[-1].detail or {}).get("page_ink") if mine else None
    if not letter_ink:
        return None
    cell = ev.subject.at(Kind.CELL)
    for hb in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if hb.subject == ev.subject or not str(hb.value[0]).startswith("noteheadBlack"):
            continue
        v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=hb.subject)
        # a head decided, or one rule 1 keeps as a guess (written blue): never one refused or in doubt for another reason
        if v is None or not (v.value is False or (v.detail or {}).get("kept_by_its_solid_ink")):
            continue
        gs, at = ev.rows(Q.GLYPH_STROKES, subject=hb.subject), ev.rows(Q.NOTE_STEM_AT, subject=hb.subject)
        ids = {j.get("stem") for j in ((at[-1].detail or {}).get("joins") or ()) if j.get("by") == "touch"} if at else set()
        if not gs or not ids:
            continue
        stems = [r for r in ev.rows(Q.NOTE_STEM, subject=ev.subject.at(Kind.PAGE)) if r.value in ids]
        got = _BOI.letter_ink_is_a_notes(letter_ink, (gs[-1].detail or {}).get("page_ink") or (),
                                         [s for r in stems for s in ((r.detail or {}).get("page_strokes") or ())])
        if got is not None:
            r = Ruling(value=True, reason="claimed_by:earlier_mark", used=(mine[-1].id, gs[-1].id, at[-1].id) + tuple(r.id for r in stems) + (v.id,),
                       detail={**detail, "letter_is_a_note": dict(got, head=hb.subject.to_key())})
            return _margins.attach(r, margin=got["share"] - _BOI.LETTER_IS_A_NOTE_SHARE, axis="ink_share_held",
                                   unit="fraction of the letter's own ink that is the note's", band=None, would_choose=(True,))
    return None


@decision(
    quantity=Q.DYNAMIC_IS_NOT_A_DYNAMIC,
    composed_from=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.DYNAMIC_LETTER, Q.HUMAN_BOX_VERDICT,
                   Q.GLYPH_BAND_DISTANCE, Q.GLYPH_STROKES, Q.CLAIMED_AREA, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.NOTE_STEM, Q.NOTE_STEM_AT),
    scope=Kind.GLYPH,
    wants=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.DYNAMIC_LETTER, Q.HUMAN_BOX_VERDICT,
           Q.GLYPH_BAND_DISTANCE, Q.GLYPH_STROKES, Q.CLAIMED_AREA, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.NOTE_STEM, Q.NOTE_STEM_AT),
    subjects_from=Q.DYNAMIC_LETTER,
    reasons=_human_only_reasons(Q.DYNAMIC_IS_NOT_A_DYNAMIC)
    + INK_CONSULT_REASONS,
    mode=Mode.ADDITIVE,
)
def adjudicate_dynamic_is_not_a_dynamic(ev: Evidence) -> Ruling:
    """Is this box the detector called a dynamic letter a symbol at all?

    HUMAN WITNESS ONLY. Its consumer is `adjudicate_dynamic`, which must not
    spell a refused letter into a word — one refused `f` beside a real one is
    the difference between `f` and `ff`.
    """
    _ = ev.rows(Q.DYNAMIC_LETTER)       # the domain's own quantity, declared and read
    detail, used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused
    ink = _ink_consult_refusal(ev, "dynamic", detail)          # ROADMAP 2.284 r5 (OMR_PAGE_LEDGER_OWNS): the ONE consult
    if ink is not None:
        return ink
    gate = _ink_owner_gate_more(ev, "dynamic", detail)         # ROADMAP 2.383 (OMR_INK_GATE_MORE_DECIDERS): the one gate, by ink
    if gate is not None:
        return gate
    note = _letter_is_a_note(ev, detail)                       # ROADMAP 2.737 rule 1 (OMR_BOX_KEEPS_ONLY_ITS_OWN_INK, default ON 2026-12-31 (Sean))
    if note is not None:
        return note
    return Ruling(value=False, reason="dynamic", used=used, detail=detail)


# ─────────────────────────────────────────────────────────────────────────────
# §TENUTO-LEDGER — ROADMAP 2.84
#
# ⚠️⚠️ SEAN'S CONVENTION, 2026-10-10 (`docs/DECISIONS.md`): *"handle ledger
# lines read as articulations - tenuto vs ledger lines. There will never be
# another ledger line or note above a tenuto... right?"* -- after he answered
# "Ledger line" on 2.12f round-2 tiles 1, 4 and 7. In its general form: a
# LEDGER LINE lies between a staff and its note (a head stands ON it or
# FARTHER from that staff in its column); an articulation outside the staff
# lies BEYOND its note. Above the staff nothing is above a tenuto; below it
# is mirrored (the mirror is put to Sean as a tile, not assumed silently).
#
# ⚠️ THE CENSUS THAT SHAPED IT (`benchmarks/omr-tenuto-ledger-2026-10/
# FINDINGS.md`): every `articTenuto*` box on both whole movements, cropped and
# read against the print -- 42 boxes, ~37 LEDGER LINES, 5 other ink (a word's
# letter, a beam end, a slur, a dynamic, a half note's rim), and NO real
# tenuto. And 23 of Brahms's 30 sat in a PADDED cell, filed on the staff
# whose ledger it is NOT: against the filing staff the head is staffward,
# against the head's own staff it is beyond. So "its staff" is the staff
# that OWNS the head, `Q.GLYPH_OWNER`, which is why this decision now runs
# after the ownership contest.
# ─────────────────────────────────────────────────────────────────────────────

#: The dash-shaped class. SHAPE FROM THE CLASS, ROLE FROM THE GEOMETRY (2.12):
#: a ledger line and a tenuto are the same stroke, and only this class's ROLE
#: is in question here. An accent, staccatissimo or marcato is not a dash.
TENUTO_CLASS_PREFIX = "articTenuto"

#: How far STAFFWARD of the dash a head's centre may sit and still stand ON
#: it, in spaces. ⚠️ NOT A NEW NUMBER: the measured registration scatter of a
#: box centre on a line (`ON_A_STAFF_LINE_TOL_SPACES`). A head on its ledger
#: is centred on it (0); a tenuto stands about half a space off its head's
#: edge, so its head is ~0.75 space staffward -- three times this tolerance.
HEAD_ON_THE_DASH_TOL_SPACES = ON_A_STAFF_LINE_TOL_SPACES


def _staff_page_geometry(ev: Evidence, staff: Subject
                         ) -> Tuple[Optional[Any], Optional[Any], List[str]]:
    """`(line_ys, spacing, row ids)` of ONE staff, in page pixels."""
    lines = ev.rows(Q.STAFF_LINES, scope=Scope.SELF_AND_ANCESTORS,
                    subject=staff)
    spacing = ev.rows(Q.STAFF_SPACING, scope=Scope.SELF_AND_ANCESTORS,
                      subject=staff)
    if not lines or not spacing:
        return None, None, []
    return lines[-1].value, spacing[-1].value, [lines[-1].id, spacing[-1].id]


#: `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` reasons that say THIS STAFF does not own the
#: head, or that this box duplicates another -- the ink is still a notehead,
#: so it still stands in the dash's column. Every other `True` says the ink is
#: not a head at all, and that head is not asked.
_HEAD_STILL_A_HEAD = frozenset((
    "belongs_to_a_nearer_staff", "human_other_staff",
    "notehead_is_a_duplicate_box", "stacked_head_duplicate"))


def _candidate_owners(ev: Evidence, head: Subject, refusal: Any = None
                      ) -> Tuple[Tuple[str, ...], bool, Optional[str]]:
    """`(staves that may own this head, read?, the verdict id)`.

    A DECIDED `Q.GLYPH_OWNER` names one staff. No verdict at all is an
    uncontested head, owned by the staff it is filed on -- the fallback every
    reader of this verdict uses (`ownership._owned_elsewhere`). A NARROWED or
    ABSTAINED contest is NOT read: its candidates (or, with none, the home
    staff) are only asked whether they COULD make the dash a ledger, and the
    answer is then an abstention, never a choice between them.
    """
    home = head.at(Kind.STAFF).to_key()
    v = ev.verdict(Q.GLYPH_OWNER, subject=head)
    if v is None and refusal is not None:
        # ⚠️ ROADMAP 2.7b's refusal NAMES the staff it gives the head to
        # (`nearer_staff_signal.near_staff`); a human's `owner:other` names
        # none, so that head's owner is unread.
        near = ((refusal.detail or {}).get("nearer_staff_signal") or {}).get(
            "near_staff")
        if refusal.reason == "belongs_to_a_nearer_staff" and near:
            return (str(near),), True, refusal.id
        if refusal.reason == "human_other_staff":
            return (home,), False, refusal.id
    if v is None:
        return (home,), True, None
    if v.outcome is Outcome.DECIDED and isinstance(v.value, str) and v.value:
        return (v.value,), True, v.id
    cands: List[str] = []
    for c in v.candidates or ():
        val = c[0] if isinstance(c, (list, tuple)) else (
            c.get("value") if isinstance(c, dict) else c)
        if isinstance(val, str) and val and val not in cands:
            cands.append(val)
    return (tuple(cands) or (home,)), False, v.id


def _beyond_signed(step: float, side: int) -> float:
    """How far OUTSIDE the band on `side` (+1 above, -1 below), in spaces;
    negative where it is on the staffward side of that edge."""
    if side > 0:
        return (step - _BAND_TOP_STEP) / 2.0
    return -step / 2.0


def _ledger_reading(ev: Evidence, mark_box: List[float]
                    ) -> Tuple[Optional[Ruling], Dict[str, Any]]:
    """Is this dash a ledger of the staff that owns a head in its column?

    Returns `(ruling or None, facts)`; None means nothing here condemns it.
    Every x-overlapping notehead of the SAME CELL (the padding that holds a
    note's rungs also holds the note, `_heads_on_the_rung`) is asked, in PAGE
    pixels against ITS OWNER's own lines: is the dash outside that staff, and
    does the head stand on the dash or farther out on the same side?
    """
    mx0, my0, mx1, my1 = [float(v) for v in mark_box]
    cell = ev.subject.at(Kind.CELL)
    facts: Dict[str, Any] = {"heads_in_column": 0}
    unread: List[str] = []
    used: List[str] = []
    # ⚠️ THE SAME BAR ON BOTH NEIGHBOUR STAVES TOO, and in PAGE pixels, which
    # is what makes the three cells comparable. The census's one missed rung
    # (Brahms `glyph/24/1/2/7/20`, 2.84 crop 28) stood under a head the
    # detector boxed only in the NEXT staff's cell of that bar: the dash was
    # padded into one cell and its note into the other. A cell index is the
    # bar within the system on every staff (CLAUDE.md §10), so the
    # neighbour's cell of the same index is the same bar.
    cells = [cell]
    if cell.staff is not None:
        for d in (-1, 1):
            if cell.staff + d >= 0:
                cells.append(Subject(Kind.CELL, page=cell.page,
                                     system=cell.system, staff=cell.staff + d,
                                     cell=cell.cell))
    rows: List[Any] = []
    for c in cells:
        rows += ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                        subject=c)
    for r in rows:
        v = r.value
        if r.subject == ev.subject or not isinstance(v, (list, tuple)) \
                or len(v) != 5 or not _is_notehead_class(v[0]):
            continue
        hb = (r.detail or {}).get("bbox_page_px")
        if not hb:
            continue
        hx0, hy0, hx1, hy1 = [float(t) for t in hb]
        if min(hx1, mx1) - max(hx0, mx0) <= 0.0:
            continue
        nn = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
        refusal = None
        if nn is not None and nn.outcome is Outcome.DECIDED \
                and nn.value is True:
            if nn.reason not in _HEAD_STILL_A_HEAD:
                continue                    # the ink is not a head
            refusal = nn
        facts["heads_in_column"] += 1
        owners, read, vid = _candidate_owners(ev, r.subject, refusal)
        for owner in owners:
            lines, spacing, gids = _staff_page_geometry(
                ev, Subject.from_key(owner))
            if lines is None:
                continue
            m_step = _staff_step(mark_box, lines, spacing)
            h_step = _staff_step(hb, lines, spacing)
            if m_step is None or h_step is None:
                continue
            side = 1 if m_step > _BAND_TOP_STEP else (-1 if m_step < 0.0
                                                      else 0)
            if side == 0:
                continue                    # inside that staff: no rung there
            m_out = _beyond_signed(m_step, side)
            h_out = _beyond_signed(h_step, side)
            if h_out < m_out - HEAD_ON_THE_DASH_TOL_SPACES:
                continue                    # the head is staffward: articulation
            if not read:
                unread.append(r.subject.to_key())
                continue
            used += [r.id] + gids + ([vid] if vid else [])
            facts.update(
                ledger_of_staff=owner, head=r.subject.to_key(),
                mark_beyond_spaces=round(m_out, 4),
                head_beyond_spaces=round(h_out, 4),
                # ⚠️ RECORDED, NOT GATING -- see the FINDINGS: on Litolff the
                # printed ledgers stand ~1.1 spaces apart, so 6 of its 11
                # print-confirmed ledgers sit 0.30-0.41 off the staff's own
                # space grid, and there is no real tenuto in the population
                # to calibrate a refusal against (RUNG_STEP_SHIPS, again).
                rung_offset_spaces=round(abs(m_out - round(m_out)), 4))
            return Ruling(value=True, reason="ledger_between_staff_and_note",
                          used=tuple(used)), facts
    if unread:
        facts["heads_with_unread_owner"] = unread
        return Ruling(value=None, reason="head_owner_unread"), facts
    return None, facts


@decision(
    quantity=Q.ARTICULATION_IS_NOT_AN_ARTICULATION,
    composed_from=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.ARTICULATION_MARK, Q.HUMAN_BOX_VERDICT,
                   Q.GLYPH_BAND_DISTANCE, Q.STAFF_LINES, Q.STAFF_SPACING,
                   Q.GLYPH_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.GLYPH_STROKES, Q.CLAIMED_AREA),
    scope=Kind.GLYPH,
    wants=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.ARTICULATION_MARK, Q.HUMAN_BOX_VERDICT,
           Q.GLYPH_BAND_DISTANCE, Q.STAFF_LINES, Q.STAFF_SPACING,
           Q.GLYPH_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.GLYPH_STROKES, Q.CLAIMED_AREA),
    subjects_from=Q.ARTICULATION_MARK,
    reasons=_human_only_reasons(Q.ARTICULATION_IS_NOT_AN_ARTICULATION) + (
        "ledger_between_staff_and_note", "head_owner_unread",
        ABSTAIN.NO_STAFF_GEOMETRY) + INK_CONSULT_REASONS,
    mode=Mode.ADDITIVE,
)
def adjudicate_articulation_is_not_an_articulation(ev: Evidence) -> Ruling:
    """Is this box the detector called an articulation a symbol at all?

    The human first (3.4g), then ROADMAP 2.84 for the dash-shaped class only:
    a `articTenuto*` box outside the staff that owns a head in its column,
    with that head ON it or farther out, is that staff's LEDGER LINE
    (`ledger_between_staff_and_note`, see §TENUTO-LEDGER). Where the only
    head that could make it one has an unread owner it ABSTAINS
    (`head_owner_unread`); where the dash has no page box or no staff it
    ABSTAINS (`no_staff_geometry`) -- a dash of unknown position is not
    thereby a tenuto. Every other box decides `False`, `articulation`.

    Its consumer is `export._place_articulations`, which drops a DECIDED
    refusal by name before the owner is asked.
    """
    marks = ev.rows(Q.ARTICULATION_MARK)    # the domain's own quantity, read
    detail, used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused
    ink = _ink_consult_refusal(ev, "articulation", detail)          # ROADMAP 2.284 r5 (OMR_PAGE_LEDGER_OWNS): the ONE consult
    if ink is not None:
        return ink
    gate = _ink_owner_gate_more(ev, "articulation", detail)         # ROADMAP 2.383 (OMR_INK_GATE_MORE_DECIDERS): the one gate, by ink
    if gate is not None:
        return gate
    cls = str(marks[-1].value) if marks else str(detail.get("class") or "")
    if not cls.startswith(TENUTO_CLASS_PREFIX):
        return Ruling(value=False, reason="articulation", used=used,
                      detail=detail)
    box_row = _glyph_box_row(ev)
    page_box = (box_row.detail or {}).get("bbox_page_px") if box_row else None
    home = ev.subject.at(Kind.STAFF)
    lines, spacing, _g = _staff_page_geometry(ev, home)
    if not page_box or lines is None:
        return Ruling.abstain(ABSTAIN.NO_STAFF_GEOMETRY)
    # ⚠️ THE REASONS ARE LITERALS HERE, for the reason `_refused_by_a_human`
    # gives: `brakes.vocabulary_gap` reads the `reason=` slot's AST, and a
    # computed one would make the whole module unresolved.
    ruling, facts = _ledger_reading(ev, list(page_box))
    detail.update(facts)
    if ruling is not None and ruling.value is True:
        return Ruling(value=True, reason="ledger_between_staff_and_note",
                      used=tuple(used) + tuple(ruling.used), detail=detail)
    if ruling is not None:
        return Ruling(value=None, reason="head_owner_unread",
                      used=tuple(used), detail=detail)
    return Ruling(value=False, reason="articulation", used=used, detail=detail)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 3.4g-4 — the three families 3.4g's first pass did not cover
#
# ⚠️ Sean's second and third stage-review passes (Clarinet p12, Viola p2)
# found them: the flag family (a `duplicate` on a `flag8thDown`, page 2) and
# the key-marker family named by the ROADMAP work order; the tuplet numeral
# is 3.4g's own closing line, *"a human witness reaches EVERY gathered
# family"* — `tuplet`/`fingering3` were the one family left with a gathered
# quantity (`Q.TUPLET_MARKER`) and no precision decision at all.
#
# ⚠️ FLAG AND TUPLET USE `subjects_from=Q.FLAG` / `Q.TUPLET_MARKER` — THEIR
# OWN GATHERED QUANTITY — EXACTLY AS REST/ARC/DYNAMIC/ARTICULATION DO, and
# NEVER a `Q.GLYPH_BOX` class narrowing, because a bare class-prefix narrowing
# is a documented footgun in this tree already: `key_signature_
# corroboration.py`'s own `startswith("key")` "also catches `keyboardPedalUp`
# — a PEDAL marking." `subjects_for`'s class narrowing matches `str.
# startswith` against the WHOLE lower-cased class name, not against
# `class_aliases`' family boundary, so a decision keyed on the bare `key`
# prefix would silently widen its domain to a family `gather_coverage.
# FAMILY_TO_Q` maps to `None`.
#
# `Q.KEYSIG_MARKER` cannot take that same route — `gather.
# _gather_keysig_markers` files it on the STAFF, not on a glyph, so
# `subjects_from=Q.KEYSIG_MARKER` at `scope=Kind.GLYPH` would find no glyph to
# collapse to. Its domain is therefore `Q.GLYPH_BOX` narrowed by
# `subjects_classed=("keySharp", "keyFlat", "keyNatural")` — `gather.
# _KEYSIG_CLASSES` exactly, not the bare `key` prefix above.
#
# The tuplet family has the SAME shape the key marker's `subjects_classed`
# avoids, which is why `subjects_from` is the exact quantity and not a class
# name at all: `gather_coverage.FAMILY_TO_Q` maps the WHOLE `tuplet` family
# (`tuplet0`-`9`, `tupletBracket`) and the WHOLE `fingering` family to
# `Q.TUPLET_MARKER`, but `gather._TUPLET_CLASSES = ("tuplet3", "fingering3",
# "tupletBracket", "tupleBracket")` only ever FILES four literal class names
# under it — `tuplet0/1/2/4-9` are a digit the tuplet reader never acts on
# ("only 3:2 is acted on at all") and `fingering1/2/4/5` are ordinary piano
# fingerings, neither ever reaching a `Q.TUPLET_MARKER` row at all. Reading
# `Q.TUPLET_MARKER` itself is therefore already exactly the population
# `adjudicate_tuplet` can read, with no separate list to keep in step with
# `_TUPLET_CLASSES`.
# ─────────────────────────────────────────────────────────────────────────────


def _key_slot_refusal(ev: Evidence, detail: Dict[str, Any]
                      ) -> Optional[Ruling]:
    """ROADMAP 2.100: a box of ANY refusable class standing in its header's
    key-signature slots is a key accidental the detector named something else
    (Sean, 2026-10-12, tiles 1 6 7 8 9 11). Refused as what the detector
    called it, citing the key rows. Geometry only (`key_slots`)."""
    # ROADMAP 2.183 (`OMR_KEY_SIGNATURE_CLAIM` + the register ON): the key run is a claim in the register; a flag / arpeggiato / arc box
    # standing in it is refused as `claimed_by:key_signature`, the same test through the one consult.
    if _claimed_by.key_active():
        box_row = _glyph_box_row(ev)
        claim = _claimed_by.consult(ev, box_row, head=False, family="mark",
                                    rows=ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS)) if box_row is not None else None
        if claim is None or not claim.refuse:
            return None
        detail.update(claim.detail)
        return _margins.attach(
            Ruling(value=True, reason="claimed_by:key_signature", used=claim.used, detail=detail),
            margin=claim.margin, axis="stand_margin_spaces", unit="staff spaces inside the key run", band=None, would_choose=(True,))
    # the cell's own staff space, read HERE (not inside `key_slots`) so
    # `inventory --check` sees the declaration read
    spaces = [float(r.value) for r in ev.rows(
        Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS)
        if r.subject.kind is Kind.CELL and r.value]
    in_key = _key_slots.key_slot_occupant(
        ev, _glyph_box_row(ev), spaces[-1] if spaces else 0.0)
    if in_key is None:
        return None
    detail.update(in_key["detail"])
    return Ruling(value=True, reason="in_a_key_signature_slot",
                  used=in_key["used"], detail=detail)


@decision(
    quantity=Q.FLAG_IS_NOT_A_FLAG,
    composed_from=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.FLAG, Q.HUMAN_BOX_VERDICT,
                   Q.GLYPH_BAND_DISTANCE, Q.CELL_STAFF_SPACE, Q.CLAIMED_AREA),
    scope=Kind.GLYPH,
    wants=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.FLAG, Q.HUMAN_BOX_VERDICT, Q.GLYPH_BAND_DISTANCE,
           Q.CELL_STAFF_SPACE, Q.CLAIMED_AREA),
    subjects_from=Q.FLAG,
    reasons=_human_only_reasons(Q.FLAG_IS_NOT_A_FLAG)
    + ("in_a_key_signature_slot", "claimed_by:key_signature")
    + INK_CONSULT_REASONS,
    mode=Mode.ADDITIVE,
)
def adjudicate_flag_is_not_a_flag(ev: Evidence) -> Ruling:
    """Is this box the detector called a flag a symbol at all?

    HUMAN WITNESS ONLY, on the same pattern REST/ARC/DYNAMIC/ARTICULATION
    take in 3.4g: `subjects_from=Q.FLAG` rather than a `Q.GLYPH_BOX` class
    narrowing, because `gather_rhythm_marks` files `Q.FLAG` on every
    `flag*`-prefixed glyph 1:1 — no widening the way `Q.ACCIDENTAL_STAFF_
    POSITION` excludes key-signature shapes. Its consumer is `rhythm.
    _attached_flags`: a refused flag is a glyph a human struck out and must
    not hand an unbeamed notehead its hook count.
    """
    _ = ev.rows(Q.FLAG)       # the domain's own quantity, declared and read
    detail, used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused
    in_key = _key_slot_refusal(ev, detail)
    if in_key is not None:
        return in_key
    ink = _ink_consult_refusal(ev, "flag", detail)          # ROADMAP 2.284 r5 (OMR_PAGE_LEDGER_OWNS): the ONE consult
    if ink is not None:
        return ink
    return Ruling(value=False, reason="flag", used=used, detail=detail)


@decision(
    quantity=Q.KEYSIG_MARKER_IS_NOT_A_MARKER,
    composed_from=(Q.GLYPH_BOX, Q.HUMAN_BOX_VERDICT, Q.GLYPH_BAND_DISTANCE),
    scope=Kind.GLYPH,
    wants=(Q.GLYPH_BOX, Q.HUMAN_BOX_VERDICT, Q.GLYPH_BAND_DISTANCE),
    subjects_from=Q.GLYPH_BOX,
    subjects_classed=("keySharp", "keyFlat", "keyNatural"),
    reasons=_human_only_reasons(Q.KEYSIG_MARKER_IS_NOT_A_MARKER),
    mode=Mode.ADDITIVE,
)
def adjudicate_keysig_marker_is_not_a_marker(ev: Evidence) -> Ruling:
    """Is this `key*` box the detector drew in the header a symbol at all?

    HUMAN WITNESS ONLY. `Q.KEYSIG_MARKER` names no glyph of its own
    (`gather._gather_keysig_markers` files it on the STAFF), so this
    decision's subjects are the `key*` `Q.GLYPH_BOX` rows the marker rows are
    built from — exactly the glyphs a human box-labels in the stage review.
    Its consumer is `header._staff_reading`'s marker-run intake, which rejoins
    a refused glyph to the marker row it produced by frame, class and point
    (the same join `ownership._keysig_marker_row` makes in the opposite
    direction) and drops it before `_marker_run` ever sees it.
    """
    detail, used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused
    return Ruling(value=False, reason="keysig_marker", used=used,
                  detail=detail)


@decision(
    quantity=Q.TUPLET_MARKER_IS_NOT_A_MARKER,
    composed_from=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.TUPLET_MARKER, Q.HUMAN_BOX_VERDICT,
                   Q.GLYPH_BAND_DISTANCE, Q.GLYPH_STROKES, Q.CLAIMED_AREA, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    scope=Kind.GLYPH,
    wants=(Q.STROKE_OWNER, Q.GLYPH_BOX, Q.TUPLET_MARKER, Q.HUMAN_BOX_VERDICT,
           Q.GLYPH_BAND_DISTANCE, Q.GLYPH_STROKES, Q.CLAIMED_AREA, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    subjects_from=Q.TUPLET_MARKER,
    reasons=_human_only_reasons(Q.TUPLET_MARKER_IS_NOT_A_MARKER)
    + INK_CONSULT_REASONS,
    mode=Mode.ADDITIVE,
)
def adjudicate_tuplet_marker_is_not_a_marker(ev: Evidence) -> Ruling:
    """Is this box the detector called a tuplet numeral or bracket a symbol
    at all?

    HUMAN WITNESS ONLY, `subjects_from=Q.TUPLET_MARKER` rather than a
    `Q.GLYPH_BOX` class narrowing — `gather._TUPLET_CLASSES` already files
    exactly `tuplet3`, `tupletBracket` and `fingering3` under it (see the
    module comment above for why the wider `tuplet`/`fingering` FAMILIES are
    not named: most of their classes never reach this quantity at all). Its
    consumer is `rhythm.adjudicate_tuplet`, which must not read a 3:2 ratio
    off a marker a human struck out.
    """
    _ = ev.rows(Q.TUPLET_MARKER)  # the domain's own quantity, declared and read
    detail, used = _class_detail(ev)
    refused = _refused_by_a_human(ev, detail)
    if refused is not None:
        return refused
    ink = _ink_consult_refusal(ev, "tuplet", detail)          # ROADMAP 2.284 r5 (OMR_PAGE_LEDGER_OWNS): the ONE consult
    if ink is not None:
        return ink
    gate = _ink_owner_gate_more(ev, "tuplet", detail)         # ROADMAP 2.383 (OMR_INK_GATE_MORE_DECIDERS): the one gate, by ink
    if gate is not None:
        return gate
    return Ruling(value=False, reason="tuplet_marker", used=used,
                  detail=detail)


#: Every family refusal, and the quantity that names it. ⚠️ DERIVED FROM
#: `_OK`, never typed twice: `export.py` counts by walking this, so a family
#: added above is counted without a second list being remembered.
FAMILY_REFUSALS: Tuple[str, ...] = tuple(_OK)


def _key_tail_reads(ev):
    """ROADMAP 2.187b: the four verdicts the key tail's written key is made of, READ here in the decision's own body (`claimed_by.consult` takes
    them as `tail_reads` and calls it ONLY for a box the cheap look has not already left alone: each verdict read puts its whole ancestry in this
    verdict's basis): the staff's clef, slot and part key, and its margin label rows."""
    staff = ev.subject.at(Kind.STAFF)
    if staff is None:
        return {"staff": None}
    return {"staff": staff, "clef": ev.verdict(Q.CLEF, subject=staff), "slot": ev.verdict(Q.SLOT_INDEX, subject=staff),
            "part_key": ev.verdict(Q.PART_KEY, subject=ev.subject.at(Kind.DOCUMENT)), "labels": ev.rows(Q.MARGIN_LABEL, subject=staff)}
