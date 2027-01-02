"""Ownership — which staff a contested glyph belongs to, and the arcs.

⚠️ THE CHANGE HERE IS NOT A BETTER RULE. IT IS THAT THE DECISION MOVES.

Today `_dedupe_cross_staff_detections` runs 309 lines BEFORE identity, so its
strongest tier -- the instrument's written range -- is unavailable when it
decides. On a scan the tier is additionally vacuous: `_staff_written_ranges`
returns `{}` with no dossier and the scan gate runs dossier-free by protocol,
so all 4,256 duplicates resolve on ladder or distance. Under the split,
ownership is adjudicated AFTER identity and that costs nothing, because
adjudication reads a frozen record.
"""

from __future__ import annotations

import os
from collections import Counter
from dataclasses import dataclass
from typing import Any, Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

from ... import transcribe as _legacy_articulation
from ..adjudicate import Checkable, Evidence, Mode, Ruling, Term, decision, tally
from .. import record as R
from .. import one_ink as _one_ink
from .. import arc_claim as _arc_claim
from .. import arc_named_after as _ANA
from .. import second_on_one_stem as _second_on_one_stem
from .. import far_tie_by_ledger_count as _far_tie
from .. import arc_open_end as _AOE
from .. import hairpin_bind as _hairpin_bind
from .. import accidental_shape as _acc_shape
from .. import accidental_family as _acc_family
from ... import natural_candidate as _natural_candidate
from ..gather import (CONTEST_IOU, HEAD_CUT_MAX_BOX_HEIGHT_SPACES,
                      LEDGER_ROUND_UP, PAGE_EDGE_MARGIN_SPACES, _iou,
                      owner_from_staves_enabled)
from ..record import Kind, Outcome, Q, Scope
# ⚠️ ROADMAP 2.27d: the shared "is this staff one half of a decided brace
# pair" query -- see `structure.grand_staff_partner_staff`'s own docstring.
from . import structure as _structure
from . import neighbour_staff_owner as _neighbour      # ROADMAP 2.641: the neighbouring-staff look (switch built OFF)

# ⚠️ ASSUMED WEIGHTS (A-OWN-1). Ordered to match the tiers the existing code
# already applies in this order; none is measured.
W_LADDER_COMPLETE = 4.0     # an unbroken run of ledger rungs
W_RANGE_IMPOSSIBLE = -6.0   # a veto on the IMPOSSIBLE, never on the unlikely
W_DISTANCE = 0.5            # the tie-break, and only that

# ⚠️ ASSUMED WEIGHT (A-OWN-3), ROADMAP 2.6c (Sean, DECISIONS 2026-09-28: "a
# hairpin sits under its staff"). Sized to be decisive against the range veto
# alone (`7.0 > abs(W_RANGE_IMPOSSIBLE)`), not measured, same as A-OWN-1.
#
# ⚠️⚠️ THERE IS NO `W_LEDGER_DIRECTION` ANY MORE, AND THAT IS THE CHANGE.
# 2.6c's first half made the ledger direction an ADDITIVE +8.0 term; Sean then
# ruled it AUTHORITATIVE ("nearer to the staff is not always going to be right
# but ledger lines will be"), so it is now a GATE ahead of every weight:
# `ledger_direction` below returns before a single term is summed, and no
# accumulation of hairpin + veto + distance can outvote it
# (`test_staged_ledger_direction.TestTheHardGate` pins the case that did).
W_HAIRPIN_SEPARATES = 7.0   # a hairpin sits under its own staff

# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.6c (second half) — WHICH STAFF DO THE RUNGS POINT TO, ANSWERED ONCE
#
# `ledger_direction` is the ONE helper both `glyph_owner` and 2.7b's
# `notehead_precision._belongs_to_a_nearer_staff` ask, so the two decisions
# cannot credit a rung differently. Its inputs are geometry every record
# carries (the head's page box, each candidate staff's lines and spacing, the
# `ledgerLine` boxes with their 3.4g-2 refusal verdicts); GATHER's anonymous
# `Q.GLYPH_LADDER` count is the fallback only where that geometry is absent.
#
# CONVENTION (Sean, 2026-09-28, stated): the ledger lines between a far note
# and a staff name its owner; nearness never overrides them; a far note with
# no rungs either way is a reading gap. The three thresholds below are how a
# LADDER is told from a stray rung, and they are NOT Sean's:
#
#   CONVENTION ASSUMED: a ledger ladder runs from the staff to the note and
#     stops AT the note -- the note stands on its outermost rung or in the
#     space just beyond it (`LADDER_REACH_SPACES`); the detector may miss ONE
#     rung of a real ladder (`LADDER_MAX_MISSING`); a rung within half a space
#     of the head is its own line and names no staff (`OWN_LINE_MAX_SPACES`).
#   WHAT WOULD FALSIFY IT: a print-confirmed far note whose own ladder has two
#     or more rungs missing, or ends a space or more short of it; or a
#     chord-mate's own ledger that is contiguous with and reaches the head
#     from the WRONG staff.
#   NOT CONFIRMED by Sean. Measured on the six 2.7b.8 heads he adjudicated
#     (FINDINGS §2.6c.2): his three G heads have 0 / 1 / 0 missing and reach
#     0.78 / 0.06 / 0.03 spaces; the two wrongly-credited O heads have 2 and 4
#     missing; the `s` of *sempre* (N) ends 1.37 spaces short.
# ─────────────────────────────────────────────────────────────────────────────

#: A kept rung this close to the head's own centre is the head's OWN ledger
#: line: it says the note stands on a ledger, not whose. MOVED here from
#: `notehead_precision.OWN_LEDGER_MAX_SPACES` (2.7b, measured there: of 79 far
#: heads the first cut kept on a rung, 43 were kept by a rung 0.00-0.37 spaces
#: from the head and the rest stood at 0.63+; 0.5 is the empty interval's
#: middle), which now re-exports it -- one number, two readers.
OWN_LINE_MAX_SPACES = 0.5
#: GATHER's own grid tolerance (`gather._observe_ladder`: `abs(ry - want) <=
#: spacing * 0.5`), so a rung this walk matches at step k is the rung GATHER
#: would have counted there.
RUNG_GRID_TOLERANCE_SPACES = 0.5
#: A ladder may be ONE rung short and still be a ladder. Breitkopf brk-02
#: (`glyph/9/0/11/0/1`, Sean: the filed staff) has rungs 2 and 3 and not 1.
LADDER_MAX_MISSING = 1
#: ... and must END at the note: the head within this many spaces of the
#: outermost rung found (0 on the rung, 0.5 in the space beyond it; 1.0 would
#: be the NEXT line, whose rung is then missing between them). Litolff #1
#: (Sean: the filed staff) reaches at 0.78; the `s` at 1.37 does not.
LADDER_REACH_SPACES = 1.0
#: A contest is FAR -- and abstains `far_no_rungs` when no rung is found
#: toward any candidate -- only where EVERY candidate needs at least this many
#: rungs (GATHER's arithmetic: gap >= 1.75 spaces). A candidate needing 0 or 1
#: is a near miss, a hint rather than a claim, and keeps today's tiers.
FAR_MIN_RUNGS = 2

# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.6f -- A RUNG THAT IS ANOTHER CANDIDATE'S OWN STRUCTURE NEVER
# COUNTS TOWARD A FARTHER ONE (Sean, via §2.6c.2/§2.6c.3: "if a ledger answer
# disagrees with the print, the RUNG FINDING is wrong, not the rule")
#
# FINDINGS §2.6c.3 read all 9 Breitkopf `ledger_direction`/`range_veto`
# reversals §2.6c.2 left unadjudicated by eye: 7 of 9 share one shape. The
# note stands right at its NEAR candidate's own first ledger (`anchor_y` within
# 0.003-0.111 spaces of `head_y` in all seven); every one also has a SECOND
# real `ledgerLine` box exactly one more space out, on the far side of the
# head from that near candidate -- §2.7b's own docstring already names this
# shape for its OWN two prior instances (#4/#22, 2026-09-28): "a CHORD-MATE's
# own ledger (the near staff's second rung, beyond the head)". The FAR
# candidate's own multi-step walk (needing 2-3 steps from ITS OWN, much more
# distant edge) reaches that same box too, inside `RUNG_GRID_TOLERANCE_SPACES`
# (0.5 sp -- loose by construction, CLAUDE.md rule 5 and 2.6c.2's own six-head
# fixture reach up to 0.42 sp on a genuine ladder), and because
# `ledger_direction` is a HARD GATE, that one coincidental match decides the
# whole contest before hairpin/ladder/range/distance are ever weighed.
#
# CONVENTION ASSUMED: a rung is toward the candidate whose OWN established
# own-line it continues by an INTEGER number of staff spaces, not the
# candidate whose independent, longer walk merely happens to also reach it.
# Measured against the SAME rung: the near candidate's own-line-anchored
# residual is 0.003-0.111 spaces (mean 0.041) on the seven; the far
# candidate's own edge-anchored residual for the identical box is 0.015-0.39
# spaces -- #1/#2 (0.36/0.39) are not reachable by simply tightening
# `RUNG_GRID_TOLERANCE_SPACES`, which would also refuse real far-note ladders
# elsewhere (2.6c.2's fixture needs up to 0.42). `OWN_STRUCTURE_TOLERANCE_
# SPACES` below is set at 0.2 -- roughly double the worst of the seven
# residuals (0.111) and still well inside the loosest false match (0.36) it
# must catch, while leaving room the tightest TRUE far-ladder step measured
# so far (0.42, 2.6c.2's fixture) does not fall inside.
#
# WHAT WOULD FALSIFY IT, AND WHAT ALREADY DID (repaired, not merely noted):
# Litolff #14 (2.6c.2's own fixture, a positive control) is EXACTLY this
# falsifying shape -- a COMPLETE 3-of-3 ladder from the true far staff whose
# own outermost rung sits 0.08 px from a different, nearer candidate's
# own-line. The guard added because of it: the check never fires on a side
# that is ALREADY complete (`missing >= 1` required first) -- every one of
# the seven §2.6c.3 candidates this lane fixes has `missing == 1`, so the
# guard costs the fix nothing. What would STILL falsify it: an INCOMPLETE
# far ladder (missing >= 1) whose one remaining `toward` rung is genuinely
# its own, print-confirmed, yet also lands within 0.2 spaces of an integer
# number of staff-spaces beyond a nearer candidate's own-line -- none of the
# nine §2.6c.3 contests or the six §2.6c.2/2.7b.8 fixture heads is this; NOT
# CONFIRMED beyond them. This check never compares a side against ITS OWN
# `anchor_y` (a candidate that genuinely needs two rungs for THIS SAME note
# keeps both -- the positive control this lane's tests pin).
OWN_STRUCTURE_TOLERANCE_SPACES = 0.2

#: `glyph_owner` abstentions that mean *we could not read whose this is*.
#: EXPORT refuses such a head under `owner_not_read` rather than writing it on
#: the staff it was cut from (CLAUDE.md rule 8: a fallback never converts
#: "cannot tell" into an answer).
#:
#: ⚠️⚠️ ROADMAP 2.6e. `tied` (line ~306: two candidates score exactly equal)
#: predated this lane and was deliberately left off -- FINDINGS
#: §2.6c.2's open item. Left off, it was worse than `far_no_rungs` ever was:
#: a contested head is detected TWICE, once from each staff's own cell, so
#: BOTH of a `tied` contest's two subjects abstain independently and BOTH
#: fell through `is_relocated_copy(None) == False` to be WRITTEN -- the same
#: printed note on two staves, not one guess but two. `no_evidence` (line
#: ~276, `if not scored`) is the same fall-through by the same construction
#: and is fixed alongside it, though it was measured to occur zero times on
#: the Litolff acceptance record (`benchmarks/omr-owner-domain-2026-09/
#: FINDINGS.md` §2.6e) -- CLAUDE.md rule 8 draws no line at "rare".
#: ROADMAP 2.37 adds `ledger_all_refuted` (Sean, 2026-09-29): every
#: candidate's ladder was cleanly refuted by the ink, not merely unread --
#: a reader failure, held out exactly like a reading gap, but counted
#: apart from `far_no_rungs` so the two are never conflated.
#: ROADMAP 2.37 (Sean's redirect) adds `ledger_witnesses_disagree`: the
#: relative density comparison and the detector-based ladder each have an
#: opinion and they DISAGREE -- neither is trusted alone, held out exactly
#: like a reading gap.
#: ROADMAP 2.58d adds `stem_disagrees`: the stem witness and a ledger
#: witness name DIFFERENT staves -- held out like `ledger_witnesses_disagree`.
#: ROADMAP 2.547 adds `range_impossible_by_part` (flag `OMR_NOTEHEAD_OUT_OF_ITS_PARTS_RANGE_IS_HELD`, OFF): the winner is a notehead the written range of
#: its staff's PART calls impossible -- held out like a reading gap, never written at a guess and never given to the other staff.
OWNER_NOT_READ_REASONS = ("far_no_rungs", "tied", "no_evidence",
                          "ledger_all_refuted", "ledger_witnesses_disagree",
                          "stem_disagrees", "range_impossible_by_part")

#: A candidate's `Q.LEDGER_OWNER_DENSITY` reading must beat the OTHER
#: candidate's own reading by at least this ratio to decide ownership --
#: "clearly more", not merely more. Self-calibrating per plate: the ratio
#: is between the two candidates' OWN readings, never a fixed floor
#: compared across documents (Sean's redirect, 2026-09-29).
LEDGER_OWNER_RATIO_MIN = 2.0
#: ...and the WINNING side's own reading must clear this floor, or two
#: near-empty readings could satisfy the ratio by noise alone.
LEDGER_OWNER_FLOOR = 0.15


def _ink_place_on() -> bool:
    """ROADMAP 2.593 r10: whether a reader in `head_place_ink.INK_READERS` reads the head\'s place from its ink (`Q.NOTEHEAD_STAFF_POSITION_INK`)."""
    from .. import head_place_ink as _hpi_seam
    return _hpi_seam.enabled()


def _place_rows(ink_rows: Any, plain_rows: Any) -> List[Any]:
    """ROADMAP 2.593 landing: a head's place rows through the ONE definition (`head_place_ink.place_rows`): its ink place where the record
    carries one, else -- per head -- the place it read before the lane, exactly as with the flag OFF."""
    from .. import head_place_ink as _hpi_seam
    return _hpi_seam.place_rows(ink_rows, plain_rows)


def _ledger_owner_comparison(ev: Evidence, cand_keys: Sequence[Optional[str]]
                             ) -> Optional[Tuple[str, Dict[str, Any]]]:
    """ROADMAP 2.37 (Sean's redirect, 2026-09-29, quoted at `gather.
    gather_ownership_evidence`'s own note): `Q.LEDGER_OWNER_DENSITY`
    readings for this contest's candidates -- a RATIO comparison, never
    an absolute floor. Returns `(winner_staff, detail)`, or `None` where
    fewer than exactly two candidates have a reading (this mechanism is
    Sean's own two-candidate case, "staff A above, B below"; a contest
    with more sides is left to the existing tiers), where the winning
    side does not clear `LEDGER_OWNER_FLOOR`, or where the two are not
    CLEARLY different (`LEDGER_OWNER_RATIO_MIN`) -- comparable or both
    near-empty is a genuine reading gap, not a guess either way."""
    readings: Dict[str, float] = {}
    for row in ev.rows(Q.LEDGER_OWNER_DENSITY):
        cand = (row.detail or {}).get("candidate")
        if cand in cand_keys and cand not in readings:
            try:
                readings[cand] = float(row.value)
            except (TypeError, ValueError):
                continue
    if len(readings) != 2:
        return None
    (ka, da), (kb, db) = sorted(readings.items())
    if da >= db:
        hi_k, hi_v, lo_v = ka, da, db
    else:
        hi_k, hi_v, lo_v = kb, db, da
    if hi_v < LEDGER_OWNER_FLOOR:
        return None
    ratio = float("inf") if lo_v <= 0 else hi_v / lo_v
    if ratio < LEDGER_OWNER_RATIO_MIN:
        return None
    return hi_k, {
        "readings": {k: round(v, 4) for k, v in readings.items()},
        "ratio": None if ratio == float("inf") else round(ratio, 3),
    }


def _note_first_ledger_owner(ev: Evidence) -> Optional[Tuple[str, Tuple[str, ...], Dict[str, Any]]]:
    """ROADMAP 2.56b. The far head read toward EACH candidate staff by the
    note-first look (`gather._file_owner_ledger_readings`): the note's own line
    first, then the ledgers counted from it to that staff's edge. Sean
    (2026-09-28, CLAUDE.md §10): the ledgers name the owner, nearness is only a
    hint. Returns `(owner staff key, row ids, detail)` where EXACTLY ONE
    candidate's ladder fits, `None` (the witness is silent, the older tiers run
    as they did) where

      * no such row was filed (the flag was off, or the head is not far),
      * a candidate could not be looked at (`unread`: no head size, no staff
        lines) -- it could be the owner, so nothing is concluded, or
      * both fit or neither does -- two answers both fit, or none: a tie is
        never broken by distance here (rule 8).

    A candidate the ledgers did not reach is refuted by an ABSTENTION row
    (`ledger_not_read`, `unread` False); the rows that fit are Observations.
    """
    rows = ev.rows(Q.FAR_HEAD_OWNER_LEDGER)
    refusals = ev.refusals(Q.FAR_HEAD_OWNER_LEDGER)
    if not rows and not refusals:
        return None
    if any((r.detail or {}).get("unread") for r in refusals):
        return None
    fitting = {}
    for r in rows:
        fitting[(r.detail or {}).get("candidate")] = r
    if len(fitting) != 1:
        return None
    owner, row = next(iter(fitting.items()))
    if owner is None:
        return None
    return owner, tuple(r.id for r in rows) + tuple(r.id for r in refusals), {
        "fits": {k: dict(position=v.value, how=(v.detail or {}).get("how"),
                         ledger_reason=(v.detail or {}).get("ledger_reason"))
                 for k, v in fitting.items()},
        "not_fitting": {
            (r.detail or {}).get("candidate"):
                (r.detail or {}).get("ledger_reason") for r in refusals}}



# ─────────────────────────────────────────────────────────────────────────────
# lane-owner-from-staves (Sean, 2026-10-06) -- OWNERSHIP STARTS FROM THE STAVES
# WE KNOW. A notehead lying ON or BETWEEN a known staff's five lines belongs to
# that staff: decided, no contest. Only a head in the GAP between two staves is
# contested and goes on to the ledger witness and the older tiers.
#
# WHY THIS WAS NOT ALREADY SO (measured on the 10-06 records, FINDINGS in
# `benchmarks/omr-local-staff-2026-09/`): `glyph_owner` is only ever asked about
# a head that has `Q.GLYPH_BAND_DISTANCE` rows -- a twin on another staff, or a
# far head walked against its OWN staff alone -- and it then SCORES: a complete
# ladder +4.0, a range veto -6.0, a hairpin +7.0, distance only as a tie-break
# (-0.5 per space; a head INSIDE a band has distance 0 and so no term at all).
# "Inside the band" was therefore never a tier: it was the absence of a penalty,
# and any of the other terms, or the note-first witness's own reading, could
# outvote it. And a head in B's band filed on A with no twin on B had no B
# candidate row, so B was never even asked about.
# ─────────────────────────────────────────────────────────────────────────────

#: `OMR_OWNER_FROM_STAVES` (DEFAULT ON since 2026-10-06, Sean) has ONE reader,
#: `owner_from_staves_enabled` in GATHER (ROADMAP 2.61b); this module imports
#: it and calls it at ADJUDICATE time.


#: ROADMAP 2.58d (lane-stem-owner) -- DEFAULT ON since 2026-10-08 (Sean: "if they
#: pass then implement them"; `out/print/stem_owner/`); a deny-list (CLAUDE.md §7),
#: so only 0 / false / no / off / empty disables it. Read at ADJUDICATE time. The GATHER row (`Q.HEAD_STEM_REACH`) is filed
#: either way: evidence is recorded, this flag only says whether it is read.
STEM_OWNER_ENV = "OMR_STEM_OWNER"


LEDGER_WINS_ENV = "OMR_OWNER_LEDGER_WINS"


def ledger_wins_enabled() -> bool:
    """ROADMAP 2.216, DEFAULT ON since 2026-10-28 (Sean "land 2.216"; explicit
    0/false/no/off disables). On a stem-vs-ledger disagreement the ledger lines decide."""
    return os.environ.get(LEDGER_WINS_ENV, "1").strip().lower() not in (
        "0", "false", "no", "off")


def stem_owner_enabled() -> bool:
    """DEFAULT ON since 2026-10-08 (Sean: "if they pass then implement them"). Deny-list."""
    return os.environ.get(STEM_OWNER_ENV, "1").strip().lower() not in (
        "0", "", "false", "no", "off")


#: A stem "reaches" a staff when its tip stands within this many of THAT
#: staff's spaces of its outer line (or past it): INTO the lines, or ending in
#: the band a space either side of them.
STEM_REACH_BAND_SPACES = 1.0
#: The stem speaks only for a head that is CLEARLY outside every candidate's
#: five lines: its centre at least this many of that staff's spaces beyond the
#: staff's outer line (a head on the first ledger line stands at ~1.0). A head
#: on or between the lines, or in the first space, is `staff_band`'s; its stem
#: may point at the neighbour for reasons that have nothing to do with
#: ownership (a beamed group, a second voice), and the replay found ten such
#: heads on the first draft of this rule -- every one a head sitting ON an edge
#: line -- which the owner-from-staves control forbids to move.
STEM_MIN_OUTSIDE_SPACES = 0.9


def _stem_owner(ev: Evidence, cand_keys: Sequence[Optional[str]]):
    """ROADMAP 2.58d. The STEM witness: `(owner staff key, row ids, detail)`
    or `None` (silent).

    THE RULE (stated before any count; Sean, 2026-10-08: *"the stem should make
    it obvious"*; CLAUDE.md §10 stems: up -> right, down -> left, and the
    middle-line convention: a head far below its staff stems UP toward it, a
    head far above stems DOWN toward it):

      * the head's stem leaves it `down` or `up` (`Q.HEAD_STEM_REACH`; `both`
        and `none` are silent -- a barline, a hidden stem and a whole note are
        not an answer);
      * a candidate staff is POINTED AT when it lies on the stem's side of the
        head (its near edge beyond the head's centre in that direction) and
        the stem's tip stands in its band: at or past its outer line less
        `STEM_REACH_BAND_SPACES` of that staff's spaces;
      * exactly ONE candidate pointed at -> it owns the head. Toward neither
        or toward both -> silent.

    It does not decide against a ledger witness: `adjudicate_glyph_owner`
    abstains (`stem_disagrees`) where the two name different staves.
    """
    # ROADMAP 2.204 (flag `OMR_STEMS_FROM_STROKES`): the ruler is RETIRED -- the stem is the vertical stroke the head's blob touches on the
    # engraving side, read off the stroke map (`rhythm.stem_reach_equivalent`); with the flag on `Q.HEAD_STEM_REACH` is not read.
    from . import rhythm as _rhythm
    if _rhythm.stems_from_strokes_enabled():
        # ROADMAP 2.205 (`OMR_STROKE_OWNER`): a stroke another mark owns is never this head's stem
        so_cell = ev.subject.at(Kind.CELL)
        so_mask = _rhythm._owner_mask(ev.verdict(Q.STROKE_OWNER, subject=so_cell)) if _rhythm._owner_on() else {}
        eq = _rhythm.stem_reach_equivalent(ev, ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=so_cell), so_mask)
        if eq is None:
            return None
        way, tip, box = eq["way"], eq["tip_y_page"], eq["head_box_page"]
        det = {f"{way}_ext": eq["ext"]}
        used_rows = list(eq["rows"])
    else:
        rows = ev.rows(Q.HEAD_STEM_REACH)
        if not rows:
            return None
        row = rows[-1]
        way = row.value
        if way not in ("down", "up"):
            return None
        det = row.detail or {}
        tip = det.get(f"{way}_tip_y")
        box = det.get("head_box_page")
        used_rows = [row.id]
    if tip is None or not box or len(box) != 4:
        return None
    cy = (float(box[1]) + float(box[3])) / 2.0
    sign = 1.0 if way == "down" else -1.0
    pointed, per, used = [], {}, used_rows
    for k in cand_keys:
        if k is None:
            continue
        st = R.Subject.from_key(k)
        geo = staff_geometry(ev, st)
        if geo is None:
            continue
        ys, sp, ids = geo
        top, bot = min(ys), max(ys)
        if max(top - cy, cy - bot) < STEM_MIN_OUTSIDE_SPACES * sp:
            return None            # on, between or beside a staff's lines: not a far head
        near, far_edge = (top, bot) if sign > 0 else (bot, top)
        on_side = (near - cy) * sign >= 0.0
        reach = float(tip) * sign >= (near - sign * STEM_REACH_BAND_SPACES * sp) * sign
        per[k] = dict(on_the_stems_side=on_side, tip_reaches=bool(reach))
        if on_side and reach:
            pointed.append(k)
            used += list(ids)
    if len(pointed) != 1:
        return None
    return pointed[0], tuple(used), {
        "stem": {"direction": way, "tip_y": float(tip), "head_cy": cy,
                 "ext_spaces": det.get(f"{way}_ext"), "per_candidate": per}}


#: ROADMAP 2.59 (lane-dot-not-a-note, Sean 2026-10-07) -- DEFAULT OFF, so a
#: typo leaves it off (allow-list, CLAUDE.md §7). One switch for the three
#: dot rules: (a) a notehead-class box of dot size is refused as a dot, (b) a
#: dot belongs to the note immediately to its LEFT and so to THAT note's
#: owner (never to the strip that happened to box it), (c) a dot-sized box
#: sharing ink with a dot takes that dot's owner. Read at ADJUDICATE time.
DOT_FOLLOWS_NOTE_ENV = "OMR_DOT_FOLLOWS_NOTE"


def dot_follows_note_enabled() -> bool:
    """DEFAULT ON since 2026-10-07 (Sean: "switch it on"). Deny-list."""
    return os.environ.get(DOT_FOLLOWS_NOTE_ENV, "1").strip().lower() not in (
        "0", "", "false", "no", "off")


#: `gather.PAGE_EDGE_MARGIN_SPACES` (0.8, MEASURED: the page-wide position of a
#: head can sit up to 0.775 sp (Litolff) / 0.73 sp (Breitkopf) from its local
#: one). Where a head's position against a staff is known only from the
#: page-wide `Q.STAFF_LINES`, it counts as inside only this far INSIDE the
#: band; nearer an edge that reading is not evidence and the tier is silent.

#: a staff's x extent, plus this many spaces for a cell's pad, is "beside" it
STAFF_BESIDE_SLACK_SPACES = 2.0


def _staff_band(geo, skew_rows):
    """`(top, bottom, spacing, half_thickness_px, row ids)` of a staff in page
    pixels from its `staff_geometry` and its `Q.STAFF_SKEW` rows (read by the
    caller, at the staff, where they are filed); `None` -- DECLINED, never
    defaulted -- without geometry."""
    if geo is None:
        return None
    ys, sp, ids = geo
    th = 0.0
    if skew_rows:
        t = (skew_rows[-1].detail or {}).get("thickness_px")
        if isinstance(t, (list, tuple)):
            t = sorted(float(v) for v in t)[len(t) // 2] if t else None
        try:
            th = float(t) if t else 0.0
        except (TypeError, ValueError):
            th = 0.0
        ids = ids + [skew_rows[-1].id]
    return min(ys), max(ys), sp, th / 2.0, ids


def _head_page_box(ev: Evidence):
    """This head's own page box `(x0, y0, x1, y1)` and its row id, or `None`."""
    rows = ev.rows(Q.GLYPH_BOX)
    if not rows:
        return None
    bb = (rows[0].detail or {}).get("bbox_page_px")
    if not bb or len(bb) != 4:
        return None
    return tuple(float(v) for v in bb), rows[0].id


def _twin_on(ev: Evidence, staff: R.Subject, box):
    """The notehead box on `staff` that is the SAME ink as `box` -- the
    contest's own test (`gather.CONTEST_IOU`, strict) over the same bar's cell
    on that staff. `(glyph subject, row id, iou)` or `None`."""
    me = ev.subject
    cell = R.cell(me.page, me.system, staff.staff, me.cell)
    best = None
    for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                       subject=cell):
        v = row.value
        if not isinstance(v, (list, tuple)) or not v \
                or not str(v[0]).startswith("notehead"):
            continue
        bb = (row.detail or {}).get("bbox_page_px")
        if not bb or len(bb) != 4:
            continue
        iou = _iou(box, tuple(float(x) for x in bb))
        if iou > CONTEST_IOU and (best is None or iou > best[2]):
            best = (row.subject, row.id, iou)
    return best


def _holds(ev: Evidence, staff: R.Subject, box, cy: float, own: bool, band):
    """Does `staff`'s five-line band hold this head? `(True|False|None, how,
    row ids, detail)`; `None` = cannot tell (rule 8), never "no".

    The band is the top line to the bottom line plus half a line thickness
    (Sean, 2026-10-06). The head's centre is measured, in this order, by

      1. its OWN `Q.NOTEHEAD_STAFF_POSITION` against its own staff's local grid
         (`own`), or the SAME INK's position in the candidate's own cell (the
         twin's) -- both LOCAL, in that cell's own canonical frame (CLAUDE.md
         §10: measure against the staff locally);
      2. the page-wide lines, only where the head is at least
         `PAGE_EDGE_MARGIN_SPACES` inside the band -- nearer an edge the
         page-wide reading is silent, because a scanned staff wanders more
         than that."""
    if band is None:
        return None, "no_staff_geometry", (), {}
    top, bottom, sp, half_th, ids = band
    half = sp / 2.0
    tol = half_th / half if half else 0.0
    pos_rows = ev.rows(Q.NOTEHEAD_STAFF_POSITION) if own else ()
    how, pos, used = None, None, tuple(ids)
    if own and pos_rows:
        pos, how, used = float(pos_rows[-1].value), "local_own_cell", used + (pos_rows[-1].id,)
    elif not own:
        twin = _twin_on(ev, staff, box)
        if twin is not None:
            tp = ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=twin[0])
            if tp:
                pos, how = float(tp[-1].value), "local_twin_cell"
                used = used + (tp[-1].id, twin[1])
    if pos is None and not own:
        # GATHER's own measure of the head against THIS candidate's cell grid
        # at its x (flag ON): `local_position_in_candidate`, same unit
        for row in ev.rows(Q.GLYPH_BAND_DISTANCE):
            if (row.detail or {}).get("candidate") == staff.to_key() \
                    and (row.detail or {}).get("local_position_in_candidate") is not None:
                pos, how = float(row.detail["local_position_in_candidate"]), "local_candidate_grid"
                used = used + (row.id,)
                break
    if pos is not None:
        return (-tol <= pos <= 8.0 + tol), how, used, {"position": round(pos, 3)}
    # page-wide, with the measured margin
    m = PAGE_EDGE_MARGIN_SPACES * sp
    if top + m <= cy <= bottom - m:
        return True, "page_wide_margin", used, {
            "inside_by_spaces": round(min(cy - top, bottom - cy) / sp, 3)}
    if cy < top - m or cy > bottom + m:
        return False, "page_wide_margin", used, {}
    return None, "page_wide_edge", used, {}


def _page_owner_ruling(ev: Evidence) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.240 step 3: this glyph's page mark's owner (`Q.PAGE_MARK` -> its first member's `Q.PAGE_MARK_OWNER`), with every member
    box ADJUDICATE refused as not a head taken out of its witnesses (`page_owner.consumer_owner`), or None (flag off, no page mark, no
    owner row)."""
    from .. import page_owner as _po
    if not _po.read_enabled():
        return None
    pm = ev.rows(Q.PAGE_MARK)
    if not pm:
        return None
    pdet = dict(pm[-1].detail or {})
    members = list(pdet.get("members") or [])
    if not members:
        return None
    first = R.Subject.from_key(members[0])
    rows = ev.rows(Q.PAGE_MARK_OWNER, subject=first)
    if rows:
        row = rows[-1]
        det = dict(row.detail or {})
        status, owner, reason, used = det.get("status") or "decided", row.value, det.get("reason") or "", (pm[-1].id, row.id)
    else:
        refs = ev.refusals(Q.PAGE_MARK_OWNER, subject=first)
        if not refs:
            return None
        det = dict(refs[-1].detail or {})
        status, owner, reason, used = "abstain", None, refs[-1].reason, (pm[-1].id,)
    det.setdefault("members", members)
    refused = []
    if det.get("family") == "head":
        for m in members:
            v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=R.Subject.from_key(m))
            if v is not None and v.outcome is Outcome.DECIDED and v.value is True and v.reason not in _po.COPY_CHOICE_REFUSALS:
                refused.append(m)
    r = _po.consumer_owner(status, owner, reason, det, refused)
    r["used"], r["page_mark"], r["refused_members"] = used, pdet.get("page_mark", pm[-1].value), refused
    return r


def _owner_from_staves(ev: Evidence):
    """Ruling for a head lying in a known staff's band, or `None` where it
    does not (the gap, an edge the page-wide lines cannot settle, two staves
    claiming it): then the older tiers run as before."""
    hb = _head_page_box(ev)
    if hb is None:
        return None
    box, box_id = hb
    cx, cy = (box[0] + box[2]) / 2.0, (box[1] + box[3]) / 2.0
    me = ev.subject
    own_staff = me.at(Kind.STAFF)
    holders, undecided, used, per = [], [], [box_id], {}
    for st in ev.subjects(Kind.STAFF):
        if st.page != me.page or st.system != me.system:
            continue
        ext = ev.rows(Q.STAFF_EXTENT, subject=st)
        geo = staff_geometry(ev, st)
        if not ext or geo is None:
            continue
        x0, x1 = float(ext[-1].value[0]), float(ext[-1].value[1])
        slack = STAFF_BESIDE_SLACK_SPACES * geo[1]
        if not (x0 - slack <= cx <= x1 + slack):
            continue
        band = _staff_band(geo, ev.rows(Q.STAFF_SKEW, subject=st))
        ok, how, ids, det = _holds(ev, st, box, cy, st.to_key() == own_staff.to_key(), band)
        per[st.to_key()] = dict(holds=ok, how=how, **det)
        if ok:
            holders.append(st)
            used += list(ids)
        elif ok is None:
            undecided.append(st)
    # exactly one staff holds the head and no other staff is undecided about it
    if len(holders) != 1 or undecided:
        return None
    owner = holders[0]
    detail = {"staff_band": per, "measured": per[owner.to_key()]["how"]}
    if owner.to_key() == own_staff.to_key():
        return Ruling(value=owner.to_key(), reason="staff_band",
                      used=tuple(used), detail=detail)
    # ⚠️ A COPY OF THE SAME HEAD found by a NEIGHBOUR's padded cell (Sean,
    # 2026-10-06). If the owning staff has its own box of this ink the copy is a
    # duplicate and EXPORT drops it (`owned_by_another_staff`); if it has none,
    # the head is NAMED here (`staff_band_no_box`) and no box is invented --
    # relocation is Sean's call, never this tier's.
    twin = _twin_on(ev, owner, box)
    detail["owner_box"] = twin[0].to_key() if twin else None
    return Ruling(value=owner.to_key(),
                  reason="staff_band" if twin else "staff_band_no_box",
                  used=tuple(used), detail=detail)


@decision(
    quantity=Q.GLYPH_OWNER,
    checkable=Checkable.MIXED,
    checked_by=(
        "a spurious or missing notehead breaks the OWNING bar's duration sum -- so rhythm_sum_warning's group includes OWNERSHIP, not only duration and meter",
        "the owned glyph's implied pitch must fall in the owner's written range",
    ),
    implicates=(Q.GLYPH_OWNER, Q.DURATION, Q.METER, Q.INSTRUMENT),
    # ⚠️ ROADMAP 2.14. `Q.LEDGER_IS_NOT_A_LEDGER` joins the composition: the
    # ladder tier's reliability now depends on a rung's own refusal verdict,
    # not only on GATHER's anonymous count.
    # ⚠️ ROADMAP 2.6c adds `Q.GLYPH_BOX` (this glyph's own page box) and
    # `Q.WEDGE_BOX`/`Q.STAFF_LINES` (a candidate's hairpins and staff lines,
    # both read off ITS subject) for the hairpin-separator term.
    # ⚠️ ROADMAP 2.6c (second half) adds `Q.STAFF_SPACING`: the ledger walk
    # (`ladder_side`) steps one staff space at a time off each candidate's
    # own outer line, and the `ledgerLine` boxes it walks are `Q.GLYPH_BOX`
    # rows of the head's cell and each candidate's same-index cell.
    # ⚠️ ROADMAP 2.6d adds `Q.LEDGER_RUNG_INK`: a SECOND reader of the same
    # ladder, for a step the detector drew no `ledgerLine` box on
    # (`cv_rungs`).
    # ⚠️ ROADMAP 2.37 (Sean's redirect) adds `Q.LEDGER_OWNER_DENSITY`: the
    # RELATIVE ownership witness (`_ledger_owner_comparison`), read BEFORE
    # the completeness-based `ledger_direction` -- see that function's own
    # note on how the two combine.
    composed_from=(Q.GLYPH_BAND_DISTANCE, Q.GLYPH_LADDER, Q.INSTRUMENT, Q.CLEF, Q.SLOT_INDEX,
                   Q.HUMAN_BOX_VERDICT, Q.LEDGER_IS_NOT_A_LEDGER, Q.GLYPH_BOX,
                   Q.WEDGE_BOX, Q.STAFF_LINES, Q.STAFF_SPACING,
                   Q.LEDGER_RUNG_INK, Q.LEDGER_OWNER_DENSITY,
                   Q.FAR_HEAD_OWNER_LEDGER, Q.STAFF_EXTENT, Q.STAFF_SKEW,
                   Q.HEAD_STEM_REACH, Q.STROKE, Q.STROKE_OWNER,
                   Q.PAGE_MARK, Q.PAGE_MARK_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    scope=Kind.GLYPH,
    # ⚠️ ROADMAP 2.56b adds `Q.FAR_HEAD_OWNER_LEDGER`: the note-first ledger
    # look toward each candidate staff, read AHEAD of distance and of the older
    # ladder tiers (`_note_first_ledger_owner`).
    wants=(Q.GLYPH_LADDER, Q.GLYPH_BAND_DISTANCE, Q.GLYPH_CONF,
           Q.NOTEHEAD_STAFF_POSITION, Q.INSTRUMENT, Q.CLEF, Q.SLOT_INDEX,     # ROADMAP 2.547: a candidate's part (`_range_veto`)
           Q.HUMAN_BOX_VERDICT, Q.LEDGER_IS_NOT_A_LEDGER, Q.GLYPH_BOX,
           Q.WEDGE_BOX, Q.STAFF_LINES, Q.STAFF_SPACING, Q.LEDGER_RUNG_INK,
           Q.LEDGER_OWNER_DENSITY, Q.FAR_HEAD_OWNER_LEDGER, Q.STAFF_EXTENT,
           Q.STAFF_SKEW, Q.HEAD_STEM_REACH, Q.STROKE, Q.STROKE_OWNER,
           Q.PAGE_MARK, Q.PAGE_MARK_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    reasons=("human_owner", "staff_band", "staff_band_no_box",
             "ledger_note_first", "ledger_owner_density", "ledger_witnesses_disagree",
             "stem_toward_staff", "stem_disagrees", "ledger_over_stem",
             "ledger_direction", "ledger_refuted", "hairpin_separates",
             "far_no_rungs", "ledger_all_refuted", "ladder", "range_veto", "range_impossible_by_part",
             "distance", "no_contest", "no_evidence", "tied", "page_owner", "page_owner_guessed"),
    mode=Mode.ADDITIVE,
    # ⚠️ The domain is the CONTESTED population. A glyph nobody disputes has
    # nothing to arbitrate, and a verdict per detection would bury 4,521 real
    # contests under tens of thousands of no-ops.
    subjects_from=Q.GLYPH_BAND_DISTANCE,
)
def adjudicate_glyph_owner(ev: Evidence) -> Ruling:
    """Which staff owns a contested glyph.

    ⚠️ THE CHANGE IS NOT A BETTER RULE. IT IS THAT THE DECISION MOVES. Today
    this runs 309 lines BEFORE identity, so its strongest tier -- the
    instrument's written range -- is structurally unavailable; on a scan it is
    doubly so, because `_staff_written_ranges` returns `{}` with no dossier
    and the scan gate is dossier-free by protocol. All 4,256 duplicates
    resolve on ladder or distance, 94.1% of them on distance alone.

    Here identity is ALREADY DECIDED when this runs, and that costs nothing,
    because adjudication reads a frozen record. This function is the test of
    the architecture's central ordering claim (A-ORDER-2).
    """
    # ⚠️⚠️ ROADMAP 3.4c, AND IT IS FIRST — BEFORE THE CONTEST IS EVEN READ.
    # Ladder, range and distance are three ways of GUESSING which staff a
    # piece of ink stands on; a human read the plate. Putting this test after
    # the contest would make his answer a fourth term beside three that are
    # assumed weights (A-OWN-1, none of them measured), which is exactly the
    # inversion `notehead_precision._human_not_a_symbol` refuses one file
    # along.
    human = _human_owner(ev)
    if human is not None:
        row, owner = human
        return Ruling(value=owner, reason="human_owner", used=(row.id,),
                      detail={"human_reader": row.reader,
                              "human_row": row.id,
                              "human_says": row.value,
                              # ⚠️ REPORTED, NEVER REPAIRED. CLAUDE.md §10: a
                              # resolved contest DROPS the loser and never
                              # relocates it, so if the staff he named holds
                              # no box of this ink, this refuses the note HERE
                              # and adds none THERE. `ingest` measured whether
                              # the twin exists; the answer travels on his row.
                              "twin_on_the_named_staff":
                                  (row.detail or {}).get(
                                      "twin_on_the_named_staff"),
                              **{k: (row.detail or {})[k]
                                 for k in ("sidecar", "review_action", "note")
                                 if k in (row.detail or {})}})

    bands = ev.rows(Q.GLYPH_BAND_DISTANCE)
    if not bands:
        # Uncontested: the glyph belongs to the staff whose cell it was cut
        # from, and there is nothing to arbitrate.
        own = ev.subject.at(Kind.STAFF)
        return Ruling(value=own.to_key(), reason="no_contest")

    # ⚠️⚠️ ROADMAP 2.240 step 3 (flag OMR_PAGE_OWNER_READ, default ON since 2026-11-02): the page owner, AHEAD of every per-copy tier. GATHER settled
    # "whose mark is this?" ONCE, of the page mark both padded cells' copies are views of (staff lines, ledger lines, stem -- never
    # nearness); this CONNECTS that answer (rule 6). Decided -> it; GUESSED -> it, written blue with both staves; abstain -> the old
    # tiers below decide as before (counted by `page_owner compare`).
    po = _page_owner_ruling(ev)
    if po is not None and po["status"] in ("decided", "guessed"):
        det = {"page_owner": po["reason"], "page_mark": po.get("page_mark"), "page_owner_candidates": po["candidates"]}
        if po["status"] == "decided":
            return Ruling(value=po["owner"], reason="page_owner", used=po["used"], detail=det)
        return Ruling(value=po["owner"], reason="page_owner_guessed", used=po["used"], detail=det,
                      candidates=tuple(R.Candidate(value=k, support=(1.0 if k == po["owner"] else 0.5))
                                       for k in po["candidates"]))

    # ⚠️⚠️ lane-owner-from-staves (Sean, 2026-10-06), AHEAD OF EVERY LEDGER
    # TIER. A head ON or BETWEEN a known staff's five lines belongs to that
    # staff -- decided, no contest. Only a head in the GAP goes on. Default OFF.
    if owner_from_staves_enabled():
        banded = _owner_from_staves(ev)
        if banded is not None:
            return banded

    ladders = {r.detail.get("candidate"): r for r in ev.rows(Q.GLYPH_LADDER)}

    # ⚠️⚠️ ROADMAP 2.56b, AHEAD OF EVERY OLDER LEDGER TIER AND OF DISTANCE.
    # Sean (2026-09-28): the ledger lines name the owner and are
    # authoritative; nearness never overrides them. The note-first look reads
    # the NOTE'S OWN line and counts the ledgers from it to each candidate's
    # edge, so it needs no complete walk from the staff outward. A resolved
    # contest DROPS the loser (the exporter refuses the copy), it never
    # relocates it.
    # ⚠️ ROADMAP 2.58d, THE STEM WITNESS (read here, applied below). Where it
    # and a ledger witness name DIFFERENT staves the head ABSTAINS
    # (`stem_disagrees`) -- neither is trusted alone, rule 8 -- and the
    # group rule (`reconcile_group_owners`) takes the owner from the copy that
    # did not abstain.
    stem = None
    if stem_owner_enabled():
        stem = _stem_owner(ev, [r.detail.get("candidate") for r in bands])

    def _stem_clash(owner):
        if ledger_wins_enabled():
            # (Sean 2026-10-28, option B: the ledger lines decide outright --
            # plain, DECIDED, not blue. His 8 tiles: ledger right 8/8, stem
            # 0/8. Reconsider after a lot of measuring on different scores.)
            # The other staff's copy is dropped as any resolved contest's
            # loser is (it names no owner, the exporter refuses it).
            return Ruling(value=owner, reason="ledger_over_stem",
                          used=tuple(r.id for r in bands),
                          detail={"stem_owner": stem[0], "ledger_owner": owner,
                                  **stem[2]})
        return Ruling.abstain("stem_disagrees",
                              stem_owner=stem[0], ledger_owner=owner,
                              **stem[2])

    nf = _note_first_ledger_owner(ev)
    if nf is not None:
        owner, used, detail = nf
        if stem is not None and stem[0] != owner:
            return _stem_clash(owner)
        return Ruling(value=owner, reason="ledger_note_first", used=used,
                      detail={"ledger_note_first": detail,
                              **({"stem_agrees": True} if stem is not None else {})})

    # ⚠️⚠️ ROADMAP 2.37 (Sean's redirect, 2026-09-29, quoted): pitch is
    # already geometric and never reads a ledger; the ledger reader is
    # needed ONLY for OWNERSHIP, and for that one RELATIVE comparison
    # (which candidate has more ink at the ONE informative rung position)
    # is enough -- self-calibrating per plate, never an absolute floor
    # read against every rung. Asked FIRST: the detector-based ladder
    # (`ledger_direction`, below) is kept as a CORROBORATING witness --
    # where it also has an opinion and DISAGREES, that is not evidence
    # either way and this glyph declines outright, rather than trusting
    # either witness alone.
    ledger = _contest_ledger_reading(ev, bands, ladders)
    density = _ledger_owner_comparison(
        ev, [r.detail.get("candidate") for r in bands])
    if density is not None:
        winner, detail = density
        if (ledger is not None and ledger.winner is not None
                and ledger.winner != winner):
            return Ruling.abstain("ledger_witnesses_disagree",
                                  ledger_owner_density=detail,
                                  ledger=ledger.summary())
        if stem is not None and stem[0] != winner:
            return _stem_clash(winner)
        return Ruling(value=winner, reason="ledger_owner_density",
                      used=tuple(r.id for r in bands),
                      detail={"ledger_owner_density": detail})
    if ledger is not None and ledger.winner is not None:
        # ⚠️ ROADMAP 2.37: an ELIMINATED winner (every rival's ladder
        # cleanly refuted, never merely broken) is named apart from a
        # completeness-decided one -- the two are different evidence and
        # `trace`/a count must be able to tell them apart.
        reason = ("ledger_refuted" if ledger.word == "ledger_refuted"
                  else "ledger_direction")
        if stem is not None and stem[0] != ledger.winner:
            return _stem_clash(ledger.winner)
        return Ruling(value=ledger.winner, reason=reason,
                      used=tuple(r.id for r in bands) + ledger.row_ids,
                      detail={"ledger": ledger.summary()})

    # ⚠️ ROADMAP 2.6c, this glyph's own PAGE box. `Q.GLYPH_BAND_DISTANCE`
    # carries only the CANDIDATE-relative position (`position_in_candidate`),
    # never a page coordinate, so the hairpin term -- which compares this
    # head against a candidate's hairpins in the SAME page frame -- needs its
    # own read of `Q.GLYPH_BOX`, the one row that carries `y_center_page`.
    head_box = _own_glyph_box(ev)
    head_y = head_box.get("y_center_page") if head_box else None

    scored = []
    hairpins = 0
    ladder_discounts: Dict[str, Tuple[str, ...]] = {}
    for row in bands:
        cand_key = row.detail.get("candidate")
        if cand_key is None:
            continue
        terms = []

        # ── tier 0: a hairpin under this staff (2.6c, additive) ─────────────
        # ⚠️ KEPT ADDITIVE, NOT A GATE (FINDINGS §2.6c.2): it can no longer
        # override a ledger answer (that returned above), its 7.0 beats a
        # lone range veto and any distance, and the one mix that outvotes it
        # -- a veto on its side PLUS a rival's genuinely complete ladder --
        # pits it against ledger evidence no crop has adjudicated.
        hairpin = _hairpin_separates(ev, cand_key, head_y, head_box.get("x_center_page") if head_box else None)
        if hairpin is not None:
            terms.append(hairpin)
            hairpins += 1

        # ── tier 1: the ledger ladder ───────────────────────────────────────
        lad = ladders.get(cand_key)
        if lad is not None:
            complete, discounted = _ladder_complete(ev, lad)
            if discounted:
                ladder_discounts[cand_key] = discounted
            if complete:
                terms.append(Term("ladder_complete", W_LADDER_COMPLETE,
                                  (lad.id,)))
        # ⚠️ A BROKEN ladder contributes NOTHING -- not a negative. Two broken
        # ladders are not evidence either way: a found rung can belong to the
        # other staff's note exactly as a gap can, and on the Beethoven
        # bassoon pair the ghost's one rung WAS the real C4's own ledger.

        # ── tier 2: the written range, a veto on the IMPOSSIBLE ────────────
        veto = _range_veto(ev, cand_key, row)
        if veto is not None:
            terms.append(veto)

        # ── tier 3: distance, and ONLY as the tie-break ────────────────────
        try:
            spaces = float(row.value)
        except (TypeError, ValueError):
            spaces = 0.0
        terms.append(Term("distance", -W_DISTANCE * spaces, (row.id,)))

        # ⚠️ CONFIDENCE IS DECLARED AND DELIBERATELY NOT WEIGHTED. Measured
        # over 4,521 contested pairs: P(winner conf > loser conf) = 0.545
        # against a 0.500 null, and a |Δconf| > 0 tie-break would OVERTURN
        # DISTANCE ON 45.5% OF CONTESTS. It is in `wants` so a future hand has
        # to decline it deliberately rather than never see it.

        distance_only = [t for t in terms if t.name == "distance"]
        scored.append((tally(terms, correlated=ev.correlated_groups()),
                       cand_key, terms, tally(distance_only)))

    if not scored:
        return Ruling.abstain("no_evidence")

    # ⚠️ ROADMAP 2.58d, THE STEM WHERE NO LEDGER WITNESS DECIDED. It stands in
    # for the three places the sum below ends on NOTHING a witness decided --
    # `far_no_rungs`, `ledger_all_refuted`, `tied` -- and for `distance`, which
    # is the tie-break and nothing more (`distance` is "before" it, the brief's
    # words). It never overrules a hairpin or a complete ladder: where the sum
    # was decided by one of those and the stem names the OTHER staff, the head
    # abstains (`stem_disagrees`). A candidate the written range calls
    # IMPOSSIBLE cannot be named by a stem: the stem is then SILENT (`None`) and
    # the sum stands as it did -- the first draft abstained here and turned 185
    # decided Litolff heads into unread ones.
    def _stem_ruling():
        owner, used, detail = stem
        if any(t.name == "range_impossible"
               for _s, k, ts, _d2 in scored if k == owner for t in ts):
            return None
        return Ruling(value=owner, reason="stem_toward_staff",
                      used=tuple(r.id for r in bands) + used, detail=detail)

    # ⚠️⚠️ ROADMAP 2.6c (second half): A FAR NOTE WITH NO RUNGS EITHER WAY IS
    # A READING GAP, NOT A DISTANCE TIE-BREAK (Sean, 2026-09-28). Every
    # candidate needs `FAR_MIN_RUNGS` or more and not one rung was found
    # toward any: the ladder that would name the owner was not read, and
    # nearness may not stand in for it. A hairpin is a witness of its own
    # and still speaks. EXPORT counts the head `owner_not_read`
    # (`OWNER_NOT_READ_REASONS`) and never writes it at a guess.
    if ledger is not None and ledger.word == "far_no_rungs" and not hairpins:
        if stem is not None and _stem_ruling() is not None:
            return _stem_ruling()
        return Ruling.abstain("far_no_rungs", ledger=ledger.summary())

    # ⚠️ ROADMAP 2.37 (Sean, 2026-09-29): every candidate this glyph could
    # belong to had its ladder CLEANLY refuted (not merely unread) -- a
    # READER FAILURE (a missed rung, a misread head, or a note that is not
    # really this far), never a legitimate "no ledger printed" gap. Kept
    # apart from `far_no_rungs` in `OWNER_NOT_READ_REASONS` so the count
    # never conflates the two.
    if ledger is not None and ledger.word == "ledger_all_refuted" \
            and not hairpins:
        if stem is not None and _stem_ruling() is not None:
            return _stem_ruling()
        return Ruling.abstain("ledger_all_refuted", ledger=ledger.summary())

    scored.sort(key=lambda t: (-t[0], t[1]))
    top_score, top_key, top_terms, _d = scored[0]
    runner = scored[1][0] if len(scored) > 1 else None

    # ⚠️ THE REASON MUST NAME WHAT MADE THE DIFFERENCE, NOT WHAT THE WINNER
    # HAPPENS TO CARRY. A veto acts on the LOSER, so the winning candidate
    # holds no veto term -- reading the reason off the winner's own terms
    # reported "distance" for a contest that distance would have lost. The
    # honest test is whether the distance-only ranking disagrees with the
    # final one.
    by_distance = max(scored, key=lambda t: (t[3], [-ord(c) for c in t[1]]))
    vetoed = any(t.name == "range_impossible"
                 for _s, _k, ts, _d2 in scored for t in ts)

    if runner is not None and top_score == runner:
        # ⚠️ Two equal-cost mappings that disagree carry literally zero
        # information. Saying so beats breaking the tie on something measured
        # to be a coin flip.
        if stem is not None and _stem_ruling() is not None:
            return _stem_ruling()
        return Ruling.abstain("tied")

    # ⚠️ ROADMAP 2.547 (`OMR_NOTEHEAD_OUT_OF_ITS_PARTS_RANGE_IS_HELD`, OFF): the winner is a notehead the written range of its staff's PART calls impossible.
    # The part CONTRADICTS the reading and the head abstains; it never names the other staff (the veto above weighs nothing, rule 6).
    if any(t.name == RANGE_IMPOSSIBLE_BY_PART for t in top_terms):
        return Ruling.abstain("range_impossible_by_part", candidate=top_key,
                              scores={k: sc for sc, k, _t, _d2 in scored})

    # ⚠️ ROADMAP 2.6c: checked FIRST because it can carry a contest a
    # genuinely complete ladder's own +4.0 cannot (`W_LADDER_COMPLETE` alone
    # does not outweigh a range veto's -6.0).
    if any(t.name == "hairpin_separates" for t in top_terms):
        reason = "hairpin_separates"
    elif any(t.name == "ladder_complete" for t in top_terms):
        reason = "ladder"
    elif vetoed and by_distance[1] != top_key:
        reason = "range_veto"
    else:
        reason = "distance"

    stem_says = _stem_ruling() if stem is not None else None   # None: silent or vetoed
    if stem_says is not None:
        if reason == "distance":
            return stem_says
        if stem[0] != top_key:
            return Ruling.abstain("stem_disagrees", stem_owner=stem[0],
                                  against=reason, **stem[2])

    detail = {"scores": {k: sc for sc, k, _t, _d2 in scored},
              "would_win_on_distance": by_distance[1]}
    if ledger is not None:
        # ⚠️ FOR `trace`: what the rungs said where they did not decide.
        detail["ledger"] = ledger.summary()
    if ladder_discounts:
        # ⚠️ ROADMAP 2.14, FOR `trace`. Per candidate, the rung glyph keys a
        # refused `Q.LEDGER_IS_NOT_A_LEDGER` verdict removed from this
        # contest's ladder count -- present whether or not that candidate
        # won, so a losing candidate's discount is visible too.
        detail["ladder_discounted_rungs"] = ladder_discounts

    return Ruling(value=top_key, reason=reason,
                  margin=(top_score - runner) if runner is not None else None,
                  used=tuple(r.id for r in bands),
                  detail=detail)


def _ladder_complete(ev: Evidence, lad_row) -> Tuple[bool, Tuple[str, ...]]:
    """`(is the ladder complete, the named rungs a refusal discounted)`.

    ⚠️⚠️ ROADMAP 2.14 — THE JOIN `adjudicate_ledger_is_not_a_ledger`'s OWN
    DOCSTRING SAYS DOES NOT EXIST, BUILT. `gather._observe_ladder` now names,
    in `detail["rungs"]`, the ledger glyph subject that matched each counted
    step, in the same order `found` was counted — so a rung's OWN refusal
    verdict can be read back and discounted from THIS contest's completeness,
    which GATHER's anonymous `found`/`expected` count never allowed.

    A named rung whose `Q.LEDGER_IS_NOT_A_LEDGER` verdict is DECIDED `True`
    (refused — a staff-line fragment, a barline, ink with no boxed head) no
    longer counts. One the ledger decision ABSTAINED on (`rung_without_
    boxed_head` — CLAUDE.md rule 8, *cannot tell* may never become *not a
    rung*), one it never ran on at all, or one it DECIDED `False` (a real
    rung) all keep their place.

    ⚠️ NO CYCLE: `adjudicate_ledger_is_not_a_ledger` runs BEFORE `glyph_owner`
    in `adjudicate.ORDER`, and its own declared evidence is `Q.GLYPH_BOX`,
    `Q.STAFF_LINES`, `Q.STAFF_SPACING`, `Q.CELL_STAFF_SPACE`,
    `Q.HUMAN_BOX_VERDICT`, `Q.GLYPH_BAND_DISTANCE` and `Q.LEDGER_INK_UNDER` —
    `Q.GLYPH_OWNER` is nowhere in its ancestry, so reading its verdict back
    here closes nothing.

    ⚠️ AN OLD RECORD (no `rungs` named, pre-2.14) IS UNCHANGED: falls back to
    the row's own `value`, exactly as `glyph_owner` read it before this lane.
    An EMPTY `rungs` list (a genuinely named ladder with `found == 0`) has
    nothing to discount either, so it takes the same path.
    """
    detail = lad_row.detail or {}
    names = detail.get("rungs")
    expected = detail.get("expected")
    if not names or not isinstance(expected, int):
        return bool(lad_row.value), ()

    kept = 0
    discounted: List[str] = []
    for key in names:
        try:
            subject = R.Subject.from_key(key)
        except ValueError:
            kept += 1                # cannot even ask -- never guess a refusal
            continue
        verdict = ev.verdict(Q.LEDGER_IS_NOT_A_LEDGER, subject=subject)
        if verdict is not None and verdict.outcome == Outcome.DECIDED \
                and verdict.value is True:
            discounted.append(key)
            continue
        kept += 1
    return kept == expected, tuple(discounted)


@dataclass(frozen=True)
class Rung:
    """One `ledgerLine` box in PAGE pixels, with its 3.4g-2 verdict.

    `refused` is the refusal REASON where `ledger_is_not_a_ledger` DECIDED
    `True` (a staff-line fragment, a barline...), else `None` -- an
    ABSTAINED verdict, or none at all, keeps the rung (CLAUDE.md rule 8:
    *cannot tell* may never become *not a rung*)."""
    key: str
    x0: float
    x1: float
    y: float
    refused: Optional[str] = None
    row_id: str = ""
    #: ROADMAP 2.6d. `"detector"` (a boxed `ledgerLine`, `Q.GLYPH_BOX`) or
    #: `"cv_ink"` (`Q.LEDGER_RUNG_INK`, a step the detector never boxed) --
    #: two readers of the SAME fact, named so `trace` can say which one
    #: spoke for a step.
    source: str = "detector"


@dataclass(frozen=True)
class LadderSide:
    """What the rungs say about ONE candidate staff.

    `frame` is `page` when read off geometry, `count` when only GATHER's
    anonymous `Q.GLYPH_LADDER` count was available (an old record, or a
    fixture with no page box) -- then the own line cannot be told apart and
    only a COMPLETE ladder points, exactly the pre-2.6c `ladder_complete`."""
    staff: str
    expected: int
    found: int                          # kept rungs matched, own line included
    toward: Tuple[str, ...] = ()        # found rungs that are NOT the own line
    n_toward: int = 0
    stands_on: Optional[str] = None     # the rung the head stands on
    reach: bool = True
    #: spaces from the head to the outermost rung found (or the staff's outer
    #: line if none): what `reach` thresholds, kept for `trace`
    reach_spaces: Optional[float] = None
    refused: Tuple[Tuple[str, int], ...] = ()
    frame: str = "page"
    row_ids: Tuple[str, ...] = ()
    #: ROADMAP 2.6d. `{rung key: "detector" | "cv_ink"}` for every rung
    #: counted TOWARD this side (never the own line) -- so `trace` can say
    #: which reader named a step that decided a contest.
    sources: Tuple[Tuple[str, str], ...] = ()
    #: ROADMAP 2.6f. This side's own staff spacing and the head's own line's
    #: Y (page pixels), carried so a DIFFERENT side can ask "is this rung an
    #: integer number of MY spaces beyond MY own line" without re-querying
    #: geometry -- `None` unless `frame == "page"`.
    spacing: Optional[float] = None
    anchor_y: Optional[float] = None
    #: ROADMAP 2.6f. `(rung key, y)` for every `toward` rung (own line
    #: excluded), so a cross-candidate check can ask the same question
    #: without redoing the walk.
    toward_ys: Tuple[Tuple[str, float], ...] = ()
    #: ROADMAP 2.6f. `toward` rungs this side's SECOND walk excluded because
    #: another candidate's own-line explains them more precisely (`trace`).
    discounted: Tuple[str, ...] = ()

    @property
    def missing(self) -> int:
        return max(0, self.expected - self.found)

    @property
    def points(self) -> bool:
        """Do the ledger lines join the note to THIS staff?

        A note needing no rung at all (within 0.75 spaces of the band) is
        joined by nearness the convention does not dispute. Otherwise: at
        least one rung that is not the note's own line, no more than
        `LADDER_MAX_MISSING` missing, and the ladder ENDS at the note."""
        if self.expected <= 0:
            return True
        return (self.n_toward >= 1 and self.missing <= LADDER_MAX_MISSING
                and self.reach)

    def summary(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {
            "expected": self.expected, "found": self.found,
            "toward": self.n_toward, "missing": self.missing,
            "reach": self.reach, "points": self.points, "frame": self.frame}
        if self.reach_spaces is not None:
            out["reach_spaces"] = round(self.reach_spaces, 3)
        if self.stands_on:
            out["stands_on"] = self.stands_on
        if self.refused:
            out["refused"] = dict(self.refused)
        if self.sources:
            out["sources"] = dict(self.sources)
        if self.discounted:
            out["discounted_own_structure"] = list(self.discounted)
        return out


@dataclass(frozen=True)
class LedgerReading:
    """`ledger_direction`'s answer: a `winner` staff key, or `None` with
    `word` saying why -- `silent` (not evidence either way) or
    `far_no_rungs` (every candidate far, no rung toward any: a reading gap)."""
    winner: Optional[str]
    word: str
    sides: Tuple[LadderSide, ...]

    def summary(self) -> Dict[str, Any]:
        return {"winner": self.winner, "word": self.word,
                "sides": {s.staff: s.summary() for s in self.sides}}

    @property
    def row_ids(self) -> Tuple[str, ...]:
        return tuple(dict.fromkeys(i for s in self.sides for i in s.row_ids))


def ladder_side(staff: str, head_y: float, head_x0: float, head_x1: float,
                line_ys: Sequence[float], spacing: float,
                rungs: Iterable[Rung],
                excluded_keys: FrozenSet[str] = frozenset()) -> LadderSide:
    """Walk the ladder from `staff`'s outer line toward the head, one step
    per staff space, exactly as `gather._observe_ladder` does (same
    `LEDGER_ROUND_UP`, same half-space grid tolerance, same x-overlap test)
    -- but on NAMED, verdict-carrying rungs, so it can say which rung is the
    head's own line and whether the ladder reaches it.

    ⚠️ ONE RUNG PER STEP, NEAREST FIRST, KEPT BEFORE REFUSED. A refused box
    at a step is reported (`refused`) and never counted; a physical rung
    boxed in two cells is two boxes at one step and counts once.

    `excluded_keys` (ROADMAP 2.6f, `ladder_sides_with_discount`'s second
    pass): rungs dropped from the pool entirely, as if the detector never
    drew them -- a full re-walk, so `missing`/`reach`/`reach_spaces` all
    recompute honestly rather than being patched after the fact.
    """
    ys = [float(v) for v in line_ys]
    sp = float(spacing)
    top, bottom = min(ys), max(ys)
    if top <= head_y <= bottom:
        return LadderSide(staff=staff, expected=0, found=0)
    above = head_y < top
    edge = top if above else bottom
    gap = (edge - head_y) if above else (head_y - edge)
    expected = int(gap / sp + LEDGER_ROUND_UP)
    if expected <= 0:
        return LadderSide(staff=staff, expected=0, found=0)
    tol = RUNG_GRID_TOLERANCE_SPACES * sp
    pool = [r for r in rungs if r.x0 <= head_x1 and r.x1 >= head_x0
            and r.key not in excluded_keys]
    used: set = set()
    found: List[Rung] = []
    refused: Counter = Counter()
    outer = edge
    for k in range(1, expected + 1):
        want = edge - k * sp if above else edge + k * sp
        here = [r for r in pool
                if r.key not in used and abs(r.y - want) <= tol]
        if not here:
            continue
        kept = [r for r in here if r.refused is None]
        if kept:
            best = min(kept, key=lambda r: abs(r.y - want))
            # the same physical rung boxed in another cell is the same rung
            used.update(x.key for x in here if abs(x.y - best.y) <= tol / 2)
            found.append(best)
            outer = best.y
        else:
            for r in here:
                used.add(r.key)
                refused[str(r.refused)] += 1
    own = next((r for r in found
                if abs(r.y - head_y) <= OWN_LINE_MAX_SPACES * sp), None)
    toward = tuple(r.key for r in found if r is not own)
    sources = tuple((r.key, r.source) for r in found if r is not own)
    discounted = tuple(k for k in excluded_keys
                       if any(r.key == k for r in rungs))
    return LadderSide(
        staff=staff, expected=expected, found=len(found), toward=toward,
        n_toward=len(toward), stands_on=own.key if own else None,
        reach=abs(head_y - outer) / sp < LADDER_REACH_SPACES,
        reach_spaces=abs(head_y - outer) / sp,
        refused=tuple(sorted(refused.items())),
        row_ids=tuple(r.row_id for r in found if r.row_id),
        sources=sources, spacing=sp, anchor_y=(own.y if own else None),
        toward_ys=tuple((r.key, r.y) for r in found if r is not own),
        discounted=discounted)


def ladder_side_from_count(staff: str, expected: int, found: int,
                           row_ids: Tuple[str, ...] = ()) -> LadderSide:
    """GATHER's anonymous count, where no geometry can be read. The own line
    cannot be told apart, so only a COMPLETE ladder points (`reach` is
    completeness) -- 2.6c's first-half `clean` reading, unchanged."""
    expected = max(0, int(expected))
    found = max(0, min(int(found), expected))
    return LadderSide(staff=staff, expected=expected, found=found,
                      n_toward=found, reach=(found >= expected),
                      frame="count", row_ids=row_ids)


def _shared_own_structure_exclusions(
        sides: Sequence[LadderSide]) -> Dict[str, FrozenSet[str]]:
    """ROADMAP 2.6f. Per candidate STAFF, which of its OWN `toward` rung
    keys are better read as a DIFFERENT candidate's own ledger structure --
    within `OWN_STRUCTURE_TOLERANCE_SPACES` of an INTEGER number of that
    other candidate's own staff-spaces beyond ITS `anchor_y`.

    Never checked against a side's own `anchor_y` (only `other.staff !=
    s.staff`): a candidate that genuinely needs two rungs for THIS note
    keeps both -- this is the exclusion set `ladder_sides_with_discount`
    re-walks with, not a verdict on its own.

    ⚠️ ONLY where `s` is not ALREADY complete (`s.missing >= 1`). Litolff
    #14 (`test_staged_ledger_direction.py`, positive control) is the
    falsifying case this guard exists for: staff/12/0/11's ladder is
    COMPLETE (3 of 3, tight residuals) and its OWN outermost rung happens
    to sit within 0.08 px of staff/12/0/10's own-line -- without this
    guard the discount fires on staff/12/0/11's genuine 2nd/3rd rungs and
    breaks a real far note. All seven §2.6c.3 candidates this lane fixes
    have `missing == 1` (never 0) at the point of discount, so the guard
    costs the fix nothing.
    """
    out: Dict[str, set] = {}
    for s in sides:
        if s.spacing is None or s.missing < 1:
            continue
        for key, y in s.toward_ys:
            for other in sides:
                if other.staff == s.staff or other.anchor_y is None \
                        or other.spacing is None:
                    continue
                steps = abs(y - other.anchor_y) / other.spacing
                k = round(steps)
                if k < 1:
                    continue
                if abs(steps - k) <= OWN_STRUCTURE_TOLERANCE_SPACES:
                    out.setdefault(s.staff, set()).add(key)
                    break
    return {staff: frozenset(keys) for staff, keys in out.items()}


#: One build spec per candidate: the exact positional args `ladder_side`
#: takes, before its trailing `excluded_keys`.
LadderSpec = Tuple[str, float, float, float, Sequence[float], float,
                   Sequence[Rung]]


def ladder_sides_with_discount(specs: Sequence[LadderSpec]
                               ) -> Tuple[LadderSide, ...]:
    """Build one `LadderSide` per spec (`ladder_side(*spec)`), then re-walk
    any side whose `toward` rung is §2.6f's shared-structure shape, with
    that rung excluded.

    `glyph_owner` and 2.7b's `belongs_to_a_nearer_staff` both call this
    instead of `ladder_side` directly -- the SAME two-pass discount, so the
    two decisions cannot discount a rung differently (the property 2.6c
    itself was built to hold, ROADMAP 2.6c.2/§4c)."""
    sides = tuple(ladder_side(*spec) for spec in specs)
    excluded = _shared_own_structure_exclusions(sides)
    if not excluded:
        return sides
    rebuilt = []
    for spec, side in zip(specs, sides):
        keys = excluded.get(spec[0])
        if not keys:
            rebuilt.append(side)
            continue
        # ⚠️ ROADMAP 2.6f: the SAME physical rung is routinely boxed TWICE --
        # once per cell the pad reaches (`cell_rungs`'s own precedent) -- and
        # the first walk's own dedup (`ladder_side`'s `used.update`, radius
        # `tol / 2`) only picks ONE of the two as `best` to report. Excluding
        # only that reported key leaves its physical twin, under a different
        # subject id, still in the pool for the second walk to re-find at
        # the SAME step -- widen the exclusion to every rung within the same
        # dedup radius of each discounted rung's Y, not only its own key.
        y_by_key = dict(side.toward_ys)
        spacing = spec[5]
        dedup_tol = RUNG_GRID_TOLERANCE_SPACES / 2.0 * spacing
        full = set(keys)
        for key in keys:
            y = y_by_key.get(key)
            if y is None:
                continue
            full.update(r.key for r in spec[6] if abs(r.y - y) <= dedup_tol)
        rebuilt.append(ladder_side(*spec, excluded_keys=frozenset(full)))
    return tuple(rebuilt)


def ledger_direction(sides: Sequence[LadderSide],
                     refuted: Optional[Dict[str, bool]] = None
                     ) -> LedgerReading:
    """Sean's convention (DECISIONS 2026-09-28): the ledger lines name the
    owner -- *rungs toward one staff, none toward the other*.

    `winner` is the ONE side the ledger lines join the note to, when no
    other side's do. Two sides both joined (a vacuous near staff and a
    complete ladder from the far one, say) is not evidence either way:
    `silent`, and the caller's own tiers decide. Every side FAR
    (`FAR_MIN_RUNGS`) with no rung toward any: `far_no_rungs`, a reading
    gap the caller must not paper over with distance.

    `refuted` (ROADMAP 2.37, Sean 2026-09-29, optional -- `None` reproduces
    every caller from before this parameter existed, byte for byte):
    `{staff: is this side REFUTED}`, from `_ink_refutes_side`. Asked only
    where completeness left the reading unresolved (never overrides
    `points`, which a refuted side can never itself satisfy -- see that
    function's own note): where it eliminates every side but one, that
    side FOLLOWS (`ledger_refuted`, a DECIDED winner, not a guess); where
    it eliminates every side, that is a READER FAILURE, not a legitimate
    gap (`ledger_all_refuted`) -- kept apart from `far_no_rungs` so the two
    are never confused in a count."""
    sides = tuple(sides)
    if len(sides) < 2:
        return _eliminate(sides, refuted, LedgerReading(None, "silent", sides))
    pointing = [s for s in sides if s.points]
    if len(pointing) == 1:
        return LedgerReading(pointing[0].staff, "points", sides)
    if (not pointing and all(s.expected >= FAR_MIN_RUNGS for s in sides)
            and all(s.n_toward == 0 for s in sides)):
        return _eliminate(sides, refuted,
                          LedgerReading(None, "far_no_rungs", sides))
    return _eliminate(sides, refuted, LedgerReading(None, "silent", sides))


def _eliminate(sides: Sequence[LadderSide], refuted: Optional[Dict[str, bool]],
              fallback: LedgerReading) -> LedgerReading:
    """ROADMAP 2.37. `fallback` unless `refuted` narrows the field to
    exactly one survivor (decide it) or none (abstain, a reader failure) --
    see `ledger_direction`'s own note for the two new words. A side with
    `expected == 0` needs no rung at all and cannot be tested either way
    (and would already have satisfied `points` above, so it never reaches
    here with company still undecided); it is left out of the count."""
    if not refuted:
        return fallback
    testable = [s for s in sides if s.expected >= 1]
    if not testable:
        return fallback
    survivors = [s for s in testable if not refuted.get(s.staff, False)]
    if len(testable) == 1:
        # No rival at all (ROADMAP 2.37's own-staff-only walk). Refuted:
        # a reader failure with nothing else to decide TO. Not refuted:
        # nothing new to say -- the caller's ordinary (no-contest) scoring
        # already decides this the way it always has.
        return (LedgerReading(None, "ledger_all_refuted", sides)
                if not survivors else fallback)
    if len(survivors) == 1:
        return LedgerReading(survivors[0].staff, "ledger_refuted", sides)
    if not survivors:
        return LedgerReading(None, "ledger_all_refuted", sides)
    return fallback


def cell_rungs(ev: Evidence, cells: Iterable[R.Subject],
               extra_keys: Iterable[str] = ()) -> List[Rung]:
    """Every `ledgerLine` box with a PAGE frame in `cells` (and at the named
    subjects `extra_keys`), with its refusal verdict.

    ⚠️ THE SAME CELL INDEX ON EVERY STAFF IS THE SAME BAR (a cell index
    restarts per system, CLAUDE.md §10), so the head's own cell plus each
    candidate's same-index cell holds every rung a ladder between them can
    have -- the pad that put the head in two cells put its rungs there too.
    A box with no `bbox_page_px` is DECLINED, never placed at a guess."""
    out: Dict[str, Rung] = {}

    def _take(row) -> None:
        v = row.value
        if not isinstance(v, (list, tuple)) or not v \
                or str(v[0]) != "ledgerLine":
            return
        lb = (row.detail or {}).get("bbox_page_px")
        if not lb or len(lb) != 4:
            return
        key = row.subject.to_key()
        if key in out:
            return
        lv = ev.verdict(Q.LEDGER_IS_NOT_A_LEDGER, subject=row.subject)
        why = (str(lv.reason) if lv is not None
               and lv.outcome is Outcome.DECIDED and lv.value is True
               else None)
        out[key] = Rung(key=key, x0=float(lb[0]), x1=float(lb[2]),
                        y=(float(lb[1]) + float(lb[3])) / 2.0,
                        refused=why, row_id=row.id)

    for cell in cells:
        for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                           subject=cell):
            _take(row)
    for key in extra_keys:
        try:
            sub = R.Subject.from_key(key)
        except ValueError:
            continue
        if sub.to_key() in out:
            continue
        for row in ev.rows(Q.GLYPH_BOX, subject=sub):
            _take(row)
    return list(out.values())


def cv_rungs(ev: Evidence) -> List[Rung]:
    """ROADMAP 2.6d. `Q.LEDGER_RUNG_INK` rows on THIS glyph (the contested
    head, `ev.subject`) as `Rung`s -- the SECOND reader `cell_rungs` above
    has none of, for a step the detector drew no `ledgerLine` box on.

    Each found row already carries the exact window `gather.
    _observe_ledger_rung_ink` tested, in PAGE pixels, so it needs no lookup
    of its own: `ladder_side`'s step arithmetic will match it to the SAME
    step the GATHER-side reader tested it at, by construction (the window is
    centred on the head's own x-span, which is what the x-overlap test in
    `ladder_side` asks for). A row the CV reader ABSTAINED on, or one that
    tested and found nothing, contributes no `Rung` -- `cannot tell` and
    `not there` are both silent here, exactly as a missing `ledgerLine` box
    is silent to `cell_rungs`."""
    out: List[Rung] = []
    for row in ev.rows(Q.LEDGER_RUNG_INK):
        if row.value is not True:
            continue
        d = row.detail or {}
        win = d.get("window_page_px")
        y = d.get("want_y_page")
        if not win or len(win) != 4 or y is None:
            continue
        out.append(Rung(key=f"cv:{row.id}", x0=float(win[0]),
                        x1=float(win[2]), y=float(y), refused=None,
                        row_id=row.id, source="cv_ink"))
    return out


def _ink_clean_negative_ys(ev: Evidence, cand_key: str) -> List[float]:
    """ROADMAP 2.37. Every `want_y_page` `Q.LEDGER_RUNG_INK` read as a
    CLEAN `False` (an OBSERVATION, never a decline) for `cand_key` -- CV's
    own definite *no thin run here*, never a *cannot tell*. Used both to
    veto a detector box at the same Y (`_ink_overridden_rungs`) and to
    test a whole side for Sean's elimination (`_ink_refutes_side`)."""
    out: List[float] = []
    for row in ev.rows(Q.LEDGER_RUNG_INK):
        d = row.detail or {}
        if d.get("candidate") != cand_key or row.value is not False:
            continue
        y = d.get("want_y_page")
        if y is not None:
            out.append(float(y))
    return out


def _ink_overridden_rungs(rungs: Sequence[Rung], ev: Evidence, cand_key: str,
                          spacing: float) -> List[Rung]:
    """ROADMAP 2.37 (Sean, 2026-09-29): *"where a box landed but the ink
    says no thin run, the ink wins"*. `rungs` with every DETECTOR-sourced
    entry dropped that sits within one grid step (`RUNG_GRID_TOLERANCE_
    SPACES`, the SAME tolerance `ladder_side` itself matches a step with)
    of a Y this candidate's own ink cleanly read as NOT a thin run --
    regardless of what `Q.LEDGER_IS_NOT_A_LEDGER` said or never ran. A
    `cv_ink`-sourced Rung is never dropped here: it is ALREADY only ever
    built from a clean `True` (`cv_rungs`), so it cannot contradict
    itself."""
    refuted = _ink_clean_negative_ys(ev, cand_key)
    if not refuted:
        return list(rungs)
    tol = RUNG_GRID_TOLERANCE_SPACES * spacing
    return [r for r in rungs
            if r.source != "detector"
            or all(abs(r.y - ry) > tol for ry in refuted)]


def _ink_refutes_side(ev: Evidence, cand_key: str, expected: int) -> bool:
    """ROADMAP 2.37 (Sean, 2026-09-29, quoted at `gather.
    gather_ownership_evidence`): every notehead past the exempt first
    space ALWAYS has every one of its `expected` rungs printed toward its
    TRUE staff -- so `cand_key` is REFUTED as that staff only when EVERY
    step 1..`expected` was read CLEANLY (an observation, never a decline)
    and NONE of them found a rung. A missing or declined step leaves the
    question open (CLAUDE.md rule 8: *cannot tell* never becomes *not
    there*) -- refutation needs FULL coverage of the ladder, not merely no
    hits among however much of it happened to be asked, or an untested
    step would count as proof of absence."""
    if expected <= 0:
        return False
    read: Dict[int, bool] = {}
    for row in ev.rows(Q.LEDGER_RUNG_INK):
        d = row.detail or {}
        if d.get("candidate") != cand_key:
            continue
        step = d.get("step")
        if isinstance(step, int):
            read[step] = bool(row.value)
    if any(read.get(k) for k in range(1, expected + 1)):
        return False
    return all(k in read for k in range(1, expected + 1))


def staff_geometry(ev: Evidence, staff: R.Subject
                   ) -> Optional[Tuple[List[float], float, List[str]]]:
    """`(line ys, spacing, row ids)` in page pixels, or `None` -- DECLINED,
    never defaulted."""
    lines = ev.rows(Q.STAFF_LINES, subject=staff)
    spacing = ev.rows(Q.STAFF_SPACING, subject=staff)
    if not lines or not spacing:
        return None
    try:
        ys = sorted(float(v) for v in lines[-1].value)
        sp = float(spacing[-1].value)
    except (TypeError, ValueError):
        return None
    if len(ys) < 2 or sp <= 0:
        return None
    return ys, sp, [lines[-1].id, spacing[-1].id]


def _contest_ledger_reading(ev: Evidence, bands, ladders: Dict[str, Any]
                            ) -> Optional[LedgerReading]:
    """The ledger reading for `glyph_owner`'s contest, or `None` where the
    contested glyph is not a notehead (a ledger line joins a NOTE to a
    staff; an accidental or a dynamic has no ladder to read).

    Per candidate: off the page geometry where the head's page box and that
    staff's lines are on the record (`ladder_side`; rungs from the head's
    cell, each candidate's same-index cell, and every rung GATHER's own
    ladder rows named); off GATHER's count otherwise
    (`ladder_side_from_count`; a candidate with no `Q.GLYPH_LADDER` row is
    one GATHER asked nothing of -- no crossing needed)."""
    box_rows = ev.rows(Q.GLYPH_BOX)
    box = box_rows[-1] if box_rows else None
    if box is not None:
        v = box.value
        if not (isinstance(v, (list, tuple)) and v
                and str(v[0]).startswith("notehead")):
            return None
    elif not ladders:
        return None

    head = None
    if box is not None:
        bb = (box.detail or {}).get("bbox_page_px")
        if bb and len(bb) == 4:
            head = (float(bb[0]), float(bb[2]),
                    (float(bb[1]) + float(bb[3])) / 2.0)

    cands = [r.detail.get("candidate") for r in bands
             if r.detail.get("candidate") is not None]
    rungs: Optional[List[Rung]] = None
    # ⚠️ ROADMAP 2.6f: page-frame candidates are built TOGETHER via
    # `ladder_sides_with_discount` (its second pass needs every side's
    # `anchor_y` at once), so their specs are collected first and the
    # anonymous-count sides are slotted back in afterward, in order.
    sides: List[Optional[LadderSide]] = []
    page_specs: List[LadderSpec] = []
    page_positions: List[int] = []
    for cand_key in cands:
        geo = (staff_geometry(ev, R.Subject.from_key(cand_key))
               if head is not None else None)
        lad = ladders.get(cand_key)
        if geo is not None:
            if rungs is None:
                me = ev.subject
                cells = [me.at(Kind.CELL)] + [
                    R.cell(me.page, me.system, R.Subject.from_key(k).staff,
                           me.cell) for k in cands]
                named = [k for r in ladders.values()
                         for k in ((r.detail or {}).get("rungs") or ())]
                # ⚠️ ROADMAP 2.6d: `cv_rungs` is the SECOND reader of this
                # same fact -- a step the detector never boxed, read off the
                # ink instead. One pool, both readers; `ladder_side`'s own
                # step arithmetic decides which candidate and step a rung
                # (of either source) speaks to.
                rungs = (cell_rungs(ev, list(dict.fromkeys(cells)), named)
                        + cv_rungs(ev))
            page_positions.append(len(sides))
            # ⚠️⚠️ ROADMAP 2.37 (manager review of `baaf3f23`): "ink wins"
            # (`_ink_overridden_rungs`, ROADMAP 2.37 round 2) is UNWIRED
            # here, not merely unused -- kept defined for a future round
            # with a reader that has earned the veto, per CLAUDE.md rule
            # 7. The absolute-threshold ink reader (`ledger_rung_ink`)
            # this override trusted to overrule a DETECTOR box was
            # measured (this same branch, rounds 2-4) to MISS roughly half
            # of Sean-CONFIRMED real ledgers on Brahms and ~90% on
            # Litolff -- a reader that wrong that often has not earned a
            # veto over a detector-boxed rung; wiring it dropped real
            # ledgers on the strength of a false "clean negative". A
            # detector-sourced `Rung` now survives an ink clean-negative
            # unconditionally (`test_staged_ledger_cv_first_2_37.py::
            # TestInkOverrideIsUnwired`).
            page_specs.append((cand_key, head[2], head[0], head[1],
                               geo[0], geo[1], rungs))
            sides.append(None)
        elif lad is None:
            sides.append(LadderSide(staff=cand_key, expected=0, found=0,
                                    frame="count"))
        else:
            d = lad.detail or {}
            complete, discounted = _ladder_complete(ev, lad)
            exp = d.get("expected")
            if not isinstance(exp, int):
                exp, fnd = 1, (1 if complete else 0)
            else:
                fnd = int(d.get("found") or 0) - len(discounted)
            sides.append(ladder_side_from_count(cand_key, exp, fnd, (lad.id,)))
    if page_specs:
        for pos, built in zip(page_positions,
                              ladder_sides_with_discount(page_specs)):
            sides[pos] = built
    # ⚠️⚠️ ROADMAP 2.37 (Sean's redirect, 2026-09-29): the all-rungs
    # elimination rule (`_ink_refutes_side`, built in an earlier round on
    # this same branch) is left OFF/unwired here -- `refuted` is not
    # computed and not passed, so `_eliminate` (still defined below, for a
    # future round) never fires (`if not refuted: return fallback`). Sean's
    # own redirect: the ledger reader is needed for OWNERSHIP only, and for
    # that a RELATIVE comparison (`_ledger_owner_comparison`, asked earlier
    # in `adjudicate_glyph_owner`) replaces reading every rung against an
    # absolute floor.
    return ledger_direction(sides)


def _own_glyph_box(ev: Evidence) -> Optional[Dict[str, float]]:
    """This contested glyph's own box, in PAGE pixels.

    ⚠️ DECLINED, NEVER DEFAULTED, exactly as `adjudicate_wedge_anchor` and
    `gather_glyph_families` already refuse a canonical-only box: a glyph
    whose page position is unknown and one measured at page y 1841 are
    different facts, and only the second may answer a cross-staff question
    (CLAUDE.md §10). Returns `None` if `Q.GLYPH_BOX` has no page frame for
    this subject.
    """
    rows = ev.rows(Q.GLYPH_BOX)
    if not rows:
        return None
    y = (rows[0].detail or {}).get("y_center_page")
    if y is None:
        return None
    x = (rows[0].detail or {}).get("x_center_page")
    return {"y_center_page": float(y), "x_center_page": None if x is None else float(x)}


def _hairpin_separates(ev: Evidence, cand_key: str,
                       head_y: Optional[float], head_x: Optional[float] = None) -> Optional[Term]:
    """Sean's second convention (DECISIONS 2026-09-28): a hairpin always
    sits UNDER its staff, so a note between a staff and the hairpin beneath
    it belongs to that staff — *"if the note is above the hairpin ... it
    belongs to the staff that's between the hairpin and that staff"*.

    A witness from a different glyph family than the notehead reading it
    arbitrates, so it is never correlated with the notehead's own band-
    distance or ladder rows (`Evidence.correlated_groups` buckets by
    `(reader, frame, quantity)`, and a `Q.WEDGE_BOX` row shares none of the
    three with a `Q.GLYPH_BAND_DISTANCE` or `Q.GLYPH_LADDER` row) — it forms
    its own correlated group and is never discounted against them.

    ⚠️ PAGE PIXELS ONLY. `gather_wedge_boxes`' DETECTOR reader files a
    cell-frame box with no page coordinate at all (CLAUDE.md §10: a
    canonical cell frame cannot answer a cross-staff question); only the
    `cv_hairpins` reader, which searches one staff's band in page pixels,
    carries `y_center_page`. A wedge row without it is DECLINED, not
    defaulted to the candidate's own frame.

    ⚠️ DIRECTIONAL BY CONSTRUCTION, and that is why this never has to ask
    which staff sits above which. `gather._band_offset_spaces` and
    `_in_hairpin_band` search only BELOW a staff's own bottom line for its
    hairpins, so "a hairpin filed under `cand_key`" and "a hairpin further
    down the page than `cand_key`'s own bottom line" are the same fact by
    construction, and the only geometry this needs is: is the head below
    `cand_key`'s bottom line, and above that hairpin's own centre.
    """
    if head_y is None:
        return None
    cand = R.Subject.from_key(cand_key)
    lines = ev.rows(Q.STAFF_LINES, subject=cand)
    if not lines or not lines[0].value:
        return None
    bottom = max(float(y) for y in lines[0].value)
    if head_y <= bottom:
        return None                         # the head is not below cand
    from .. import hairpin_reach as _hairpin_reach
    local = _hairpin_reach.enabled()
    for w in ev.rows(Q.WEDGE_BOX, subject=cand, scope=Scope.SELF_AND_DESCENDANTS):
        wy = (w.detail or {}).get("y_center_page")
        if wy is None:
            continue                        # DECLINED: no page frame here
        if local:
            # ROADMAP 2.254 (flag OMR_HAIRPIN_REACH): the rule is LOCAL (page-facts, Sean 2026-10-31: "any notes NEXT TO a hairpin");
            # a hairpin elsewhere under the staff says nothing about this glyph. Found when the reach read a Vc hairpin at Brahms p25
            # bars 473-474 and this term gave the K.-B.'s flats two bars to its right (y only) to the Vc.
            wb = (w.detail or {}).get("bbox_page_px")
            if head_x is None or not wb or not (float(wb[0]) <= head_x <= float(wb[2])):
                continue
        if bottom < head_y < float(wy):
            return Term("hairpin_separates", W_HAIRPIN_SEPARATES, (w.id,))
    return None


def _human_owner(ev: Evidence):
    """`(row, staff key)` where a human said this ink belongs to that staff.

    ⚠️⚠️ ROADMAP 3.4c — THE SECOND PLACE IN THE PIPELINE THAT ACTS ON A REVIEW
    ROW, and the first that acts on one by DECIDING rather than refusing.
    `review/human_evidence.py` files `Q.HUMAN_BOX_VERDICT = owner:<staff>` on
    the glyph subject the detector already owns; the machine's own rows stay
    exactly where they were and this reads his beside them.

    ⚠️ DELIBERATELY ITS OWN FUNCTION AND NOT A BRANCH IN THE BODY, for the
    reason `_human_not_a_symbol` is one: the three measured-or-assumed tiers
    below it are a contest, and a human's reading of the print is not a term
    in a contest. It is the ground the contest is trying to approximate.

    ⚠️ IT WEIGHS NOTHING AND IT CHECKS NOTHING. In particular it does NOT ask
    whether the named staff is one of the contest's own candidates: a human
    who names a staff the contest never offered is telling us the contest's
    candidate set is wrong, which is a finding, not an error to swallow.
    `review/rerun.py` measures what the award did to the note count.

    ⚠️ ONLY THE LAST ROW COUNTS if he labelled the same box twice — the same
    rule `_human_not_a_symbol` applies, because a sidecar is append-only and
    the later click is the later reading.

    ⚠️⚠️ `owner:other` IS SKIPPED BY NAME, AND THAT IS NOT A GAP. ROADMAP
    3.4g adds the answer *another staff, and I cannot say which* (Sean,
    2026-09-23: *"'belongs to violin' were about the fact that they belonged
    to a different staff"*). This decision's value is a STAFF KEY — every
    consumer parses it as one — so awarding `other` would put a word where a
    subject belongs and `A.is_relocated_copy` would compare it against real
    staff keys forever after. The claim is a REFUSAL, not an award, and it is
    read where refusals live: `notehead_precision._human_not_a_symbol` and
    every per-family refusal in `family_precision.py`, reason
    `human_other_staff`. Dropped here, relocated nowhere — CLAUDE.md §10.
    """
    from ..review.human_evidence import (OWNER_OTHER as _OTHER,
                                         human_says as _says)
    hit = None
    for row in ev.rows(Q.HUMAN_BOX_VERDICT):
        verb, arg = _says(getattr(row, "value", None))
        if verb == "owner" and arg and arg != _OTHER:
            hit = (row, arg)
    return hit


def _range_veto(ev: Evidence, cand_key: str, band_row):
    """A veto on the IMPOSSIBLE, never on the unlikely.

    ⚠️ ITS INPUT IS POSITION + CLEF, NOT A RESOLVED PITCH (A-OWN-2). Today the
    tier reads `det["pitch"]`, which is downstream of the clef -- fine while
    nothing feeds ownership back into the clef, and a cycle the moment
    anything does. Reading the position and the clef VERDICT separately means
    the basis records both, so the harness can SEE the loop if it is ever
    closed.
    """
    from ...pitch_resolver import _pitch_from_position, pitch_to_midi
    from ..record import Subject

    cand = Subject.from_key(cand_key)
    instrument = ev.verdict(Q.INSTRUMENT, subject=cand)
    by_part = None
    if instrument is None or not isinstance(instrument.value, dict):
        # ROADMAP 2.547 (`OMR_NOTEHEAD_OUT_OF_ITS_PARTS_RANGE_IS_HELD`, OFF -> None, the old answer): a staff that prints no name of its own is the part it
        # continues. Its range speaks ONLY about a notehead and ONLY through a part resting on a printed name (or a lineup carried from one);
        # the term carries no weight -- it makes the winner a head the part calls impossible ABSTAIN (`adjudicate_glyph_owner`), it never
        # picks the other staff. NEVER: a staff with a name of its own, a part decided by count or position, a clef that differs from the part's.
        by_part = _part_range(ev, cand, band_row)
        if by_part is None:
            return None                 # no identity: the tier cannot speak
        lo_hi, part_ids = by_part
    else:
        lo_hi = instrument.value.get("written_range")
        if not lo_hi or instrument.value.get("unpitched"):
            return None

    clef = ev.verdict(Q.CLEF, subject=cand)
    if clef is None or clef.value is None:
        # ⚠️ A staff whose clef abstained gets NO veto. Vetoing on a guessed
        # clef would be the "guessing twice" fault the key-signature reader
        # already refuses -- and it would be worse here, because a veto
        # DISCARDS ink.
        return None

    pos = band_row.detail.get("position_in_candidate")
    if pos is None:
        return None
    name = _pitch_from_position(int(round(float(pos))), str(clef.value))
    midi = pitch_to_midi(name) if name else None
    if midi is None:
        return None

    lo, hi = int(lo_hi[0]), int(lo_hi[1])
    if lo <= midi <= hi:
        return None                     # possible: the veto says nothing
    if by_part is not None:
        return Term(RANGE_IMPOSSIBLE_BY_PART, 0.0, tuple(part_ids) + (clef.id, band_row.id))
    return Term("range_impossible", W_RANGE_IMPOSSIBLE,
                (instrument.id, clef.id, band_row.id))


#: ROADMAP 2.547: the term name a part's range gives (weight 0: it sums to nothing, it only makes the head abstain).
RANGE_IMPOSSIBLE_BY_PART = "range_impossible_by_part"


def _own_is_a_notehead(ev: Evidence) -> bool:
    """True where this contested glyph is a NOTEHEAD (its detector box's category): a pitch range says nothing about a beam, a flag, an
    accidental, a dynamic or a speck."""
    rows = ev.rows(Q.GLYPH_BOX)
    return bool(rows) and (rows[0].detail or {}).get("category") == "notehead"


def _part_range(ev: Evidence, cand: Any, band_row):
    """ROADMAP 2.547: `(written_range, ids of the verdicts it read)` of the instrument a candidate staff's PART names, or None. Flag off, a glyph
    that is not a notehead, a staff with its own name, a name the part's decided slot does not back, a clef that differs from the part's, or an
    instrument with no pitched range: None. `staff_family.name_backed_part_on_evidence`'s answer; read here, in this decision's own body."""
    from .. import staff_family as SF
    if not SF.range_held_enabled() or not _own_is_a_notehead(ev):
        return None
    part = SF.name_backed_part_on_evidence(ev, cand)
    if not part.get("name"):
        return None
    from ... import instruments as _I
    inst = _I.instrument_named(part["name"])
    if inst is None or inst.unpitched or not inst.written_range:
        return None
    sv = ev.verdict(Q.SLOT_INDEX, subject=cand)
    return list(inst.written_range), tuple(i for i in (getattr(sv, "id", None),) if i)
@decision(
    quantity=Q.ARC_OWNER,
    composed_from=(Q.ARC_BOX, Q.GLYPH_BOX, Q.STAFF_SPACING, Q.PAGE_SPAN),
    scope=Kind.GLYPH,
    # ⚠️ `Q.NOTEHEAD_STAFF_POSITION` is NOT declared: this decision needs each
    # head's page BOX, not its step, and a declaration nothing reads is inert
    # -- `Evidence` fills `missing`/`declined` only for quantities actually
    # queried, so it would record nothing and could not be told from one that
    # is read and always present. Ten decisions in this pipeline carry such a
    # declaration; this one does not add an eleventh.
    wants=(Q.ARC_BOX, Q.GLYPH_OWNER, Q.GLYPH_BOX, Q.STAFF_SPACING, Q.PAGE_SPAN),
    # ⚠️ THE DOMAIN IS THE ARCS, NOT EVERY GLYPH ON THE PAGE. Until the arc
    # rows existed there was nothing to name here, so this stub abstained once
    # per DETECTION -- 2,728 rows on one page, burying its own 199 real
    # subjects in 2,529 no-ops. `subjects_from` is what makes an abstention
    # mean "I could not read THIS arc".
    subjects_from=Q.ARC_BOX,
    reasons=("hugs_noteheads", "no_better_staff", "no_page_frame",
             "no_rival_staff", "no_evidence", "ends_on_noteheads", "page_span_owner"),
    mode=Mode.ADDITIVE,
)
def adjudicate_arc_owner(ev: Evidence) -> Ruling:
    """Which staff does this arc belong to — the one whose NOTEHEADS IT HUGS.

    `OMR_ARC_ATTRIBUTION`'s rule, moved, with its measured constants IMPORTED
    from `tools/omr/export.py` rather than restated so the two cannot drift.

    ⚠️ AN ARC NEED NOT BE DETECTED TWICE FOR THIS TO MATTER, which is what
    makes it different from the notehead contest. A measure cell is padded
    above and below, so where two staves are far apart the upper cell reaches
    ink the lower one does not and the arc exists ONLY in the wrong staff --
    no duplicate-resolution rule can see it. On `brahms-sym1-mvt1` the Timpani
    exported 4 slurs and 1 tie against a truth of ZERO; they are Violin 1's,
    drawn over ITS four-ledger-line notes in the 7.7-space gap.

    ⚠️ DISTANCE TO THE STAFF LINES IS THE TRAP, exactly as it was for notes:
    an engraver opens the gap above a staff *precisely so* its ledger notes
    and their slurs can live there, which puts them nearer the staff above.
    The evidence is the arc's own job instead — it binds a run of noteheads
    and is drawn just clear of them. Measured over the 11-work engraved
    benchmark, 204 of 237 arcs on arc-bearing parts sit under HALF A SPACE
    from the nearest head they cover.

    ⚠️ THE RULE IS COMPARATIVE, and that is not a detail: the clearance tail
    is not clean enough to threshold on. An arc leaves a staff only where
    another staff of the same system explains it BETTER, so this cannot fire
    at all on a one-staff page.

    ⚠️ IT MOVES, IT NEVER DELETES. `drop` was measured at 2,388 edits against
    `move`'s 2,371 -- better arm-for-arm -- and REFUSED, because it gets there
    by emitting 20 fewer slurs, 12 of them REAL: the metric's under-prediction
    reward. Keeping the loser addressable is what lets a later identity
    correction reach it.

    ⚠️ PAGE PIXELS, and the input was in the wrong frame until 2026-09-09.
    `gather_glyph_families` emitted canonical coordinates only -- measured
    inside ONE cell -- so this decision's declared input was present and could
    not answer its own cross-staff question. A row with no page box ABSTAINS
    `no_page_frame`; it is never compared in the cell frame.
    """
    from ...export import (_ARC_RIVAL_MARGIN_SPACES, _ARC_RIVAL_MIN_COVERED,
                           _ARC_RIVAL_NEAR_SPACES, _SLUR_ARC_PAD_NOTEHEADS)

    arcs = ev.rows(Q.ARC_BOX)
    if not arcs:
        return Ruling.abstain("no_evidence")
    arc = arcs[0]
    # ROADMAP 2.240 step 3 (flag OMR_PAGE_OWNER_READ, default ON since 2026-11-02): the arc READ PAGE-WIDE (`Q.PAGE_SPAN`, Sean 2026-10-30) takes the staff
    # its END notes are owned by (GATHER, `page_owner.arc_owner`; Sean's s3 tiles 7/7 arcs right). Decided -> that staff, the same for
    # every box the span holds; GUESSED (one end) or abstain -> the rule below decides, as before.
    span = _page_span_owner(ev)
    if span is not None:
        return Ruling(value=span["owner"], reason="page_span_owner", used=(arc.id, span["row"]),
                      detail={"page_span": span["subject"], "page_span_reason": span["reason"],
                              **({"moved_from": ev.subject.at(Kind.STAFF).to_key()}
                                 if span["owner"] != ev.subject.at(Kind.STAFF).to_key() else {})})
    arc_box = arc.detail.get("bbox_page_px")
    own = ev.subject.at(Kind.STAFF).to_key()
    if not arc_box or len(arc_box) != 4:
        return Ruling.abstain("no_page_frame",
                              frame_note=arc.detail.get("frame_note"))

    system = ev.subject.at(Kind.SYSTEM)
    heads: Dict[str, List[Tuple[float, float, float, float]]] = {}
    all_heads: List[Tuple[str, float, float, float, float]] = []
    for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                       subject=system):
        if row.detail.get("category") != "notehead":
            continue
        box = row.detail.get("bbox_page_px")
        if not box or len(box) != 4:
            continue
        # ⚠️⚠️ GROUPED BY THE HEAD'S OWNER, NOT BY THE STAFF ITS CELL WAS CUT
        # FROM, and the legacy rule says why in one line: the noteheads "have
        # already been arbitrated across staves and each staff's head set is
        # the one a READER would see". A cross-staff duplicate is filed on the
        # staff that DETECTED it, so grouping by subject would ask "whose
        # heads does this arc hug" against head sets that ownership has
        # already corrected -- comparing the arc against a page nobody sees.
        #
        # This is also what makes A-ORDER-2 pay here: `glyph_owner` is decided
        # BEFORE this runs, so its answer is simply available. On the legacy
        # path the same information exists only because `_dedupe_cross_staff_
        # detections` has already physically moved the detection.
        owner = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
        staff_key = (owner.value if owner is not None and owner.value
                     else row.subject.at(Kind.STAFF).to_key())
        heads.setdefault(str(staff_key), []).append(
            (float(box[0]), float(box[1]), float(box[2]), float(box[3])))
        all_heads.append((str(staff_key), float(box[0]), float(box[1]),
                          float(box[2]), float(box[3])))

    spacing: Dict[str, float] = {}
    for row in ev.rows(Q.STAFF_SPACING, scope=Scope.SELF_AND_DESCENDANTS,
                       subject=system):
        try:
            spacing[row.subject.at(Kind.STAFF).to_key()] = float(row.value)
        except (TypeError, ValueError):
            continue

    def clearance(staff_key):
        """`(spaces to the nearest covered head, n covered)` for one staff."""
        hs = heads.get(staff_key) or []
        sp = spacing.get(staff_key)
        if not hs or not sp:
            return None, 0
        # ⚠️ THE SAME PADDED x TEST the pairing makes, for the same reason: the
        # arc is drawn BETWEEN its outer heads, so its ink stops inside both
        # centres and an unpadded test loses the note at each end.
        pad = _SLUR_ARC_PAD_NOTEHEADS * (
            sum(h[2] - h[0] for h in hs) / len(hs))
        covered = [h for h in hs
                   if arc_box[0] - pad <= (h[0] + h[2]) / 2.0 <= arc_box[2] + pad]
        if not covered:
            return None, 0
        gaps = [max(arc_box[1] - h[3], h[1] - arc_box[3], 0.0) for h in covered]
        return min(gaps) / sp, len(covered)

    own_gap, own_n = clearance(own)
    ends = _arc_end_owner(arc_box, all_heads, spacing)
    rivals = []
    for staff_key in heads:
        if staff_key == own:
            continue
        gap, n = clearance(staff_key)
        if gap is None or n < _ARC_RIVAL_MIN_COVERED:
            continue
        rivals.append((gap, n, staff_key))
    rivals.sort()

    detail = {"own_clearance_spaces": own_gap, "own_covered": own_n,
              "rivals": [{"staff": k, "clearance_spaces": g, "covered": n}
                         for g, n, k in rivals[:4]]}

    ruling = _comparative_arc_ruling(arc, own, own_gap, rivals, detail,
                                     _ARC_RIVAL_MARGIN_SPACES,
                                     _ARC_RIVAL_NEAR_SPACES)
    # ⚠️ THE ARC IS DRAWN OVER THE TWO NOTES IT CONNECTS (CLAUDE.md §10; Sean,
    # 2026-10-07, `brahms 5/0/6/5/11`: *"both arcs belong to the horn"*). When
    # the nearest head at each END belongs to ONE staff, that staff owns the
    # arc -- whatever else lies under its middle. The comparative rule counts
    # EVERY covered head, so one head in the middle owned by another staff
    # tied the clearance at 0.0 and the arc stayed on the staff it was cut
    # from. It speaks only where it DISAGREES with the comparative answer;
    # ends that disagree with each other, or no two end heads near the arc,
    # leave that answer exactly as it was.
    if ends is not None and ends != ruling.value:
        return Ruling(value=ends, reason="ends_on_noteheads", used=(arc.id,),
                      detail={**detail, "end_owner": ends,
                              "comparative": {"value": ruling.value,
                                              "reason": ruling.reason},
                              **({"moved_from": own} if ends != own else {})})
    return ruling


def _page_span_owner(ev: Evidence) -> Optional[Dict[str, Any]]:
    """The DECIDED owner of the page-wide arc this arc box is a piece of, or None (flag off, no span, owner not decided)."""
    from .. import page_owner as _po
    if not _po.read_enabled():
        return None
    me = ev.subject.to_key()
    page = R.page(ev.subject.page)
    for row in ev.rows(Q.PAGE_SPAN, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        d = row.detail or {}
        if row.value != "arc" or me not in (d.get("pieces") or ()):
            continue
        ow = d.get("owner") or {}
        if ow.get("status") == "decided" and ow.get("owner"):
            return {"owner": ow["owner"], "reason": ow.get("reason"), "row": row.id, "subject": row.subject.to_key()}
        return None
    return None


def _comparative_arc_ruling(arc, own, own_gap, rivals, detail, margin, near):
    if not rivals:
        # ⚠️ NOT AN ABSTENTION. "No other staff of this system explains this
        # arc better" is a DECISION that it stays where it was found, and the
        # comparative rule cannot say more than that. A one-staff page always
        # lands here, by construction.
        return Ruling(value=own, reason="no_rival_staff",
                      used=(arc.id,), detail=detail)

    best_gap, _best_n, best_key = rivals[0]
    if best_gap > near:
        return Ruling(value=own, reason="no_better_staff",
                      used=(arc.id,), detail=detail)
    # ⚠️ An arc covering NOTHING in this staff is claimed outright: it binds no
    # note here, so there is nothing for it to be.
    if own_gap is not None and (own_gap - best_gap) < margin:
        return Ruling(value=own, reason="no_better_staff",
                      used=(arc.id,), detail=detail)
    return Ruling(value=best_key, reason="hugs_noteheads", used=(arc.id,),
                  detail={**detail, "moved_from": own})


def _arc_end_owner(arc_box, heads, spacing):
    """The staff that owns the heads at BOTH ends of an arc, or None.

    `heads` is `[(owner key, x0, y0, x1, y1)]` for the whole system, already
    grouped by the OWNER `glyph_owner` decided. An end head is one whose
    centre lies under the arc's x extent (the same padded test the clearance
    makes), whose box is at least `TOO_NARROW_MIN_SPACES` wide (an edge sliver
    is not a note: on `brahms 5/0/6/5/11` the right end held two 7 px slivers
    of the NEXT bar's heads, one for each staff) and that sits within
    `_ARC_RIVAL_NEAR_SPACES` of the arc's box in its owner's staff spaces. The
    left end is the leftmost such head and the right end the rightmost, a
    half head width of slack for a duplicated mark. ONE owner at each end, the
    SAME owner at both, or nothing: it never picks between two.
    """
    from ...export import _ARC_RIVAL_NEAR_SPACES, _SLUR_ARC_PAD_NOTEHEADS
    from .notehead_precision import TOO_NARROW_MIN_SPACES

    if not heads:
        return None
    mean_w = sum(h[3] - h[1] for h in heads) / len(heads)
    pad = _SLUR_ARC_PAD_NOTEHEADS * mean_w
    near = []
    for owner, x0, y0, x1, y1 in heads:
        sp = spacing.get(owner)
        if not sp or (x1 - x0) < TOO_NARROW_MIN_SPACES * sp:
            continue
        cx = (x0 + x1) / 2.0
        if not (arc_box[0] - pad <= cx <= arc_box[2] + pad):
            continue
        gap = max(arc_box[1] - y1, y0 - arc_box[3], 0.0)
        if gap / sp > _ARC_RIVAL_NEAR_SPACES:
            continue
        near.append((cx, owner, x1 - x0))
    if len(near) < 2:      # one head cannot be both ends of an arc
        return None
    lo = min(c for c, _o, _w in near)
    hi = max(c for c, _o, _w in near)
    slack = 0.5 * mean_w
    left = {o for c, o, _w in near if c <= lo + slack}
    right = {o for c, o, _w in near if c >= hi - slack}
    if hi - lo > slack and len(left) == 1 and left == right:
        return next(iter(left))
    return None


def _median(xs):
    xs = sorted(xs)
    n = len(xs)
    return xs[n // 2] if n % 2 else (xs[n // 2 - 1] + xs[n // 2]) / 2.0


def _boxes_overlap(a, b) -> bool:
    """`rhythm._boxes_overlap`, IMPORTED — the measured attachment rule.

    ⚠️ IT IS IMPORTED AND NOT RESTATED. Box overlap with NO tolerance is not
    a choice here: 819 heads take exactly one stem and where none overlaps the
    nearest is 94 px away but for three pairs at 1-2 px. Two spellings of that
    number is how the two drift.
    """
    from .rhythm import _boxes_overlap as _impl
    return _impl(a, b)


def _s4_stem_view(arc_box, heads, stems):
    """S4: where along its STEM does this arc's near edge sit? — RECORDED.

    Sean, 2026-09-11: *"if it connects to the stem near the note it could be
    either but if it is connected to the stems edge away from the notehead
    then it is a slur."*

    ⚠️⚠️ IT READS GEOMETRY AND NEVER A RESOLVED PITCH, and that is the whole
    reason it is allowed here at all. The pitch-reading half of this grammar
    is `OMR_ARC_RECLASS`, measured on both families and REFUSED at +149 scan
    edits *because a scan's resolved pitch at an arc's ends is downstream of
    exactly what scans get wrong*. A stem's box and an arc's box are read off
    the same ink the arc itself is. If this function ever grows a pitch, it
    has become the refused thing.

    ⚠️ AN ARC BOX DOES NOT SAY WHICH EDGE ITS ENDPOINTS ARE ON, and assuming
    is how a frame error looks like a result. A slur drawn OVER its notes is a
    `∩` whose endpoints sit at the bbox's LOWER edge; one drawn under is a `∪`
    whose endpoints sit at the UPPER edge. The side is read off the flanked
    heads.

    ⚠️ NO CONSTANT, BY CONSTRUCTION. `t` is the fraction along the stem from
    the HEAD end (0.0) to the FAR end (1.0) — unit-free, so there is nothing
    here to tune. `same_side` is the test Sean's words actually name: an arc
    on the far side of the head from its stem is CONNECTED TO NO STEM and his
    rule is silent about it. Both are RECORDED, never thresholded, so a later
    session can price any cut from the record alone.

    ⚠️⚠️ AND THE MEASUREMENT SAYS IT SHOULD NOT BE PROMOTED — **NARROW AND
    WIDE, WHICH ARE TWO SEPARATE REFUTATIONS AND THE WIDE ONE IS THE REAL
    ONE.** NARROW (`t`, endpoint on stem ink, 137-143 of 779): the two
    readings' distributions overlap completely (tie 0.057-1.044, slur
    0.213-1.048, widest empty interval **-0.83**, i.e. none) and the one-sided
    sweep is non-monotonic at n=30. That could have been a POWER problem, so
    the rule was re-measured at full width (Sean, 2026-09-15: *the convention
    is not the operationalisation*). WIDE (`t_axis`, contact dropped, **420 of
    779**, one-sided with an explicit abstain population of 359):

      * **SIDE ALONE IS FLAT.** 225 arcs lie on the stem's side and read slur
        **0.4933** against a base of 0.5571 — a lift of **-0.064**. Within
        confidence band, where the detector's class mix cannot confound it,
        the lift is **-0.001** (low) and **-0.030** (high). Sean's cleanest
        binary reading of his own sentence carries no signal on this document.
      * **The distance sweep never reaches significance.** Within band the
        best cell is 13 of 13 at `t_axis >= 2.0`, p = **0.079** — an arc whose
        near edge sits more than twice the head-to-tip distance beyond the
        head, which is barely a stem-connected arc at all.
      * **And conditioned on either other witness S4 adds nothing**: the
        difference in slur share between firing and silent is **negative in
        all four strata** at `t_axis >= 0` and changes sign thereafter.

    ⚠️ Worse, the availability gradient INVERTS the one this family already
    records: the arcs the NARROW form can speak about sit at median confidence
    **0.4196** against **0.5409** for the ones it cannot — so where the
    grammar merely goes quiet on bad ink, S4 goes quiet on GOOD ink and speaks
    preferentially about the weakest readings.
    """
    if not heads:
        return None
    ax0, ay0, ax1, ay1 = arc_box
    head_yc = _median([h[2] for h in heads])
    above = (ay0 + ay1) / 2.0 < head_yc
    near_edge = ay1 if above else ay0

    out = []
    for (_xc, head_box, h_yc, _step), ex in ((heads[0], ax0), (heads[-1], ax1)):
        for sx, sy, sw, sh in [s for s in stems
                               if _boxes_overlap(s, head_box)]:
            sy1 = sy + sh
            head_end, far_end = ((sy, sy1) if abs(sy - h_yc) < abs(sy1 - h_yc)
                                 else (sy1, sy))
            span = far_end - head_end
            if abs(span) < 1e-6:
                continue
            # ⚠️ `t_axis` IS THE WIDENED FORM AND IS RECORDED BESIDE `t`, not
            # instead of it, because they answer different questions and the
            # narrow one was measured first. `t` is the fraction along the
            # STEM's own span and needs the arc's endpoint to lie on stem ink;
            # `t_axis` runs from the NOTEHEAD CENTRE (0.0) to the STEM TIP
            # (1.0) with NO contact requirement, so it is defined for every
            # stemmed head — 420 arcs against 137. A scan breaks ink
            # constantly, and demanding contact is our limitation rather than
            # the engraver's (Sean, 2026-09-15). ⚠️ SIDE is `sign(t_axis)`, so
            # the two widenings are ONE quantity rather than two rules that
            # could drift.
            axis_span = far_end - h_yc
            out.append(dict(
                t=round((near_edge - head_end) / span, 4),
                t_axis=(round((near_edge - h_yc) / axis_span, 4)
                        if abs(axis_span) > 1e-6 else None),
                # `far_end < head_end` in canonical (y-down) coordinates is a
                # stem pointing UP.
                same_side=bool(above == (far_end < head_end)),
                dx_widths=round(abs(ex - (sx + sw / 2.0))
                                / max(head_box[2], 1.0), 4)))
    if not out:
        return None
    # ⚠️ `t_axis` GETS NO SUMMARY FIELD, DELIBERATELY, where `t` has
    # `t_median`. An arc has TWO ends and *"connected to the stem's edge away
    # from the notehead"* is EXISTENTIAL, so `max` and `median` are different
    # readings of Sean's sentence — both were scored (`probe/widen.py`) and
    # neither is chosen. Recording a summary would be this function making
    # that choice for every consumer; the per-endpoint values are raw and a
    # consumer aggregates them the way it can defend.
    return {"endpoints": out, "arc_above_heads": bool(above),
            "t_median": round(_median([e["t"] for e in out]), 4),
            "any_endpoint_on_a_stem": any(
                e["same_side"] and 0.0 <= e["t"] <= 1.0 for e in out)}


def _s6_stack_view(arc_id, arc_box, siblings):
    """S6: is a SECOND arc stacked over or under this one? — RECORDED.

    Sean, 2026-09-11: *"If there are 2 arcs on top of each other then the
    lower is a tie and the upper is a slur."*

    ⚠️ A STACK IS NOT A DUPLICATE, and this document is recorded as full of
    the second: `_place_arcs` has no dedupe and 48 pairs sit in one cell at
    IoU >= 0.7, several disagreeing about their own kind. So the pair's OWN
    geometry travels with it — `y_gap`, `x_overlap_frac`, `iou` — and NOTHING
    here thresholds any of them. A consumer separates the populations by
    measurement; this only says what was seen.

    ⚠️ IT READS ONLY BOXES — no pitch, no step, no duration.

    ⚠️⚠️ AND UNLIKE S4 THE MEASUREMENT SUPPORTS IT, on a narrow and thin
    population. Litolff Beethoven 5 p1-4: **502 arcs get a row here** (any
    x-overlapping sibling, duplicates included), of which 442 have a sibling
    that is also DISJOINT IN Y — a stack candidate; **181 pairs read DIFFERENT
    kinds**, which is the
    only population S6 addresses. Over those, *the lower one is the tie*
    agrees with the detector **0.630** (p = 3e-4) and the agreement is a
    clean DOSE-RESPONSE in the pair's separation — **0.889 / 0.750 / 0.708**
    at 0-1 / 1-2 / 2-3 staff spaces (**0.740 pooled over the 73 pairs inside
    3 spaces, p = 3e-5**) decaying to 0.561 and 0.548 beyond, exactly as an
    engraving rule must. ⚠️ The informative end is the THIN end (n = 9 and
    16) and the numbers are quoted with their n for that reason.

    ⚠️ IT IS NOT THE HUGGING RULE RESTATED — checked, because on arcs above
    the staff the lower arc is also the nearer one. An independent arm
    predicting *the arc nearer the noteheads is the tie* scores **0.517** on
    the same 3-space band where S6 scores 0.740, and the two arms make the
    same prediction on only **43.7%** of pairs. ⚠️ A first version of that
    control was DEGENERATE — it classified each arc against its cell's median
    arc height, which for a same-cell pair IS S6 restricted to an easier
    subset — and reported a flattering 0.702; recorded rather than quietly
    replaced.

    ⚠️ The `arc_owner` split is the positive control that could have failed
    and did not: pairs whose two arcs the record gives to the SAME staff score
    0.655, and the 10 pairs given to DIFFERENT staves score **0.200** — the
    measure-cell padding reaching into the neighbour, which is not a stack.

    ⚠️⚠️ **IT SURVIVED EVERY RELAXATION OF WHAT COUNTS AS A STACK** (2026-09-15,
    `probe/widen_s6.py`): an x GAP of up to 1.0 arc widths, a y OVERLAP of up
    to half the shallower box, and `arc_owner` as the pairing rather than
    geometry. Candidate pairs move only **428 -> 463 (+8%)** and agreement
    holds at **0.62-0.66**; the tight band is **73 -> 77 pairs at 0.740**, and
    the dose-response is if anything sharper on the loosest relaxation (0-1
    space **10 of 11**, p = 0.006). So the widening buys almost no reach and
    costs no agreement — the result is robust to how a stack is defined rather
    than fitted to one definition. **Restricting to a shared `arc_owner` is
    the one relaxation that IMPROVES it (0.663, p = 1e-5).**

    ⚠️⚠️ **AND THE JOINT RESULT IS BIGGER THAN EITHER WITNESS.** Over the 83
    arcs where S6 and the position grammar (S2/S5) both speak they CONCUR on
    only 40 — near-independent — and where they concur, agreement with the
    reading is **0.750** against S2/S5 alone at 0.602 and S6 alone at 0.639 on
    that same population. ⚠️ **Conditioning on two noisy predictors agreeing
    raises measured accuracy even when one is pure noise**, so a permutation
    null was run before this was believed: shuffling S2/S5's labels 20,000
    times within the joint population gives a median of 0.625 and a p95 of
    0.711, and the observed 0.750 lands at **p = 0.010**. ⚠️ The finding is
    stranger than it looks — S2/S5 is MARGINALLY UNINFORMATIVE (0.5043 over
    345 arcs, against a majority-class baseline of 0.5275, i.e. worse than
    always saying slur) and JOINTLY informative.
    """
    ax0, ay0, ax1, ay1 = arc_box
    out = []
    for sid, box in siblings:
        if sid == arc_id:
            continue
        bx0, by0, bx1, by1 = box
        ox = min(ax1, bx1) - max(ax0, bx0)
        if ox <= 0:
            continue
        oy = min(ay1, by1) - max(ay0, by0)
        inter = max(0.0, ox) * max(0.0, oy)
        union = (ax1 - ax0) * (ay1 - ay0) + (bx1 - bx0) * (by1 - by0) - inter
        out.append(dict(
            other=sid,
            x_overlap_frac=round(ox / max(1.0, min(ax1 - ax0, bx1 - bx0)), 4),
            y_gap=round(-oy, 2),
            iou=round(inter / union, 4) if union > 0 else 0.0,
            # ⚠️ `this_is_upper` is the fact S6 turns on, and it is stated
            # about THIS arc so the row reads without the sibling's own row.
            this_is_upper=bool((ay0 + ay1) < (by0 + by1))))
    return out


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.75 -- TIE OR SLUR BY SEAN'S TWO-NOTE RULE (2026-10-09)
#
#   *"If an arc only goes from one note to the next and they are both on the
#   same pitch it can only be a tie - never a slur. A slur requires different
#   notes if only 2 are involved."*
#   *"If there are 2 arcs - one over the other - then the tie will always be
#   the bottom and the slur on top."*
#
# THE HISTORY THIS MUST RESPECT. The same comparison existed as
# `OMR_ARC_RECLASS` (an export-time veto) and was REFUSED on OMR-NED: +130 scan
# edits, ALL in the tie->slur half, because a scan's pitch at an arc's ends
# was unreliable. OMR-NED is retired as evidence (DECISIONS 2026-09-08) and
# positions are now read LOCALLY, but the risk is the same: a misread end
# position turns a real tie into a slur. So the rule below DECIDES only where
# every fact it needs was READ, and says what it could not read:
#
#   * the arc's two END HEADS are the ones `_flank_search` finds (the pairing
#     `adjudicate_tie_pair` uses) -- a single head at each end, none between;
#   * each end's staff step is `Q.NOTEHEAD_POSITION` where GATHER read a far
#     head's ledgers (an abstained far head is UNREAD, never its geometry), the
#     geometry step for a head on or beside the staff -- and the step must
#     AGREE with the heads' vertical offset in the page (two instruments, one
#     question; a disagreement is `conflict`, not an answer);
#   * "the same sounding accidental" is proved only as "no printed accidental
#     on the stop head" (same bar) -- an arc whose stop head wears a printed
#     accidental, or has an unclaimed accidental glyph beside it, is not
#     proved a tie;
#   * a tie across a barline is two half-arcs; each is judged by the heads
#     across the barline it names (the last head before it, the first after)
#     -- and the far head does not restate its accidental, so a crossing
#     pair is "unchanged" only when NEITHER end wears one;
#   * an arc cut at BOTH barlines, a chord or second voice at an end, or an
#     end with no head near it is not judged (`why` says which).
# ─────────────────────────────────────────────────────────────────────────────

#: Two stacked arcs are "one over the other" only if the gap between their
#: boxes is under this many staff spaces. NOT swept; the S6 dose-response
#: (benchmarks/omr-arc-grammar-2026-09) decays past 3 spaces, and the number
#: is recorded with every decision so it can be priced from the record.
STACK_MAX_GAP_SPACES = 4.0

#: How much arc there must be to say what it joins: an arc that is not cut by
#: a barline must be at least this many head widths wide, and each of its two
#: ends within `ARC_END_MAX_DX_HEADS` head widths of the head it is read as
#: leaving / reaching. NOT swept: chosen by eye on the two small re-gathers'
#: slivers (0.45 and 0.66 widths -- staff-line ink, not arcs) and recorded with
#: every decision (`arc_width_widths`, `start_dx_widths`, `stop_dx_widths`).
ARC_MIN_WIDTH_HEADS = 1.5

#: A head box taller than this many average head heights is two heads fused
#: (a second a step apart, merged by a thick scan): its centre is neither
#: head's, so its two head-sized ends are offered as candidate partners.
#: NOT swept; the two tiles Sean judged (litolff_02 / litolff_03) have boxes
#: 1.5 and 1.65 head heights tall, single heads 0.9-1.1.
TALL_BOX_HEAD_HEIGHTS = 1.4
ARC_END_MAX_DX_HEADS = 1.5

#: ROADMAP 2.75b. A refused "duplicate" box SMALLER THAN A HEAD that overlaps a
#: kept head by at least half of its own height is a PIECE of that head -- Sean,
#: 2.73: *half notes, especially ones on lines, get split up into two smaller
#: boxes instead of one large box around the notehead* -- and the pieces plus
#: the kept box tile the head. "Smaller than a head" is the 2.73 reader's own
#: line (`gather.HEAD_CUT_MAX_BOX_HEIGHT_SPACES`, 0.95 spaces: a whole box is
#: never a candidate there). A refused box the size of a head or taller is NOT a
#: piece: a copy of the head offset by a few pixels, or a fused chord box (c.f.
#: `TALL_BOX_HEAD_HEIGHTS`), and says nothing about where THIS head's centre is.
_DUPLICATE_REASONS = ("stacked_head_duplicate", "notehead_is_a_duplicate_box")

#: A printed accidental glyph with no owner counts as "possibly this head's"
#: when its right edge stands within this many head widths LEFT of the head and
#: within this many head heights of its centre -- a looser READ of "something
#: stands there" than the owner decision's own window, on purpose: an
#: unclaimed accidental is an UNREAD one, and unread must not read as absent.
ACC_NEAR_DX_HEAD_WIDTHS = 3.0
ACC_NEAR_DY_HEAD_HEIGHTS = 1.5

_ACC_NOT_AN_ACCIDENTAL = ("refused_not_an_accidental",
                          "is_a_key_signature_marker",
                          "head_belongs_to_a_nearer_staff")


def _local_position(ev: Evidence, head_row: Any) -> Optional[float]:
    """ROADMAP 2.260b r3: a head's staff position in half-steps from its own bar's top line, as the geometry reader measured it against the lines
    of THAT bar (`Q.NOTEHEAD_STAFF_POSITION.value`, float; the line-cut or ink-centre placement where one was made). Used to ask whether two
    heads stand at ONE position -- never to name a pitch (a far head's pitch stays its ledger reading, page-facts s1)."""
    for p in _place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=head_row.subject), ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=head_row.subject)):
        if (p.detail or {}).get("rounded") is not None and isinstance(p.value, (int, float)):
            return float(p.value)
    return None


def _head_step(ev: Evidence, head_row: Any) -> Tuple[Optional[int], str]:
    """`(half-step from the top line, how it was read)` or `(None, why not)`.

    A far head's position is its LEDGER reading (`Q.NOTEHEAD_POSITION`, ROADMAP
    2.56) and nothing else: where that reader abstained the geometry's
    extrapolation is NOT substituted (CLAUDE.md rule 8) -- the head is unread.
    """
    from ...annotate.ledger_grid import far_head_needs_ledger_read
    v = ev.verdict(Q.NOTEHEAD_POSITION, subject=head_row.subject)
    if v is not None:
        if v.outcome is Outcome.DECIDED and v.value is not None:
            return int(v.value), "ledger"
        return None, "far_head_ledger_unread"
    # ROADMAP 2.614 (flag OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM, ON; no verdict without it): a half-note head's place read from the ink along its stem,
    # the place `restate_pitch` writes -- so a tie is asked of the steps the file will hold
    hn = ev.verdict(Q.HALF_NOTE_HEAD_PLACE, subject=head_row.subject) if Q.HALF_NOTE_HEAD_PLACE in ev._spec.wants else None
    if hn is not None:
        # r7: also where only an unbound accidental beside it held the PITCH back -- a tie or slur asks the place, not the alteration
        from .position import half_note_place_for_arcs
        place = half_note_place_for_arcs(hn.outcome, hn.value, hn.reason, hn.detail)
        if place is not None:
            return place, "half_note_head_ink"
    for p in _place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=head_row.subject), ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=head_row.subject)):
        r = (p.detail or {}).get("rounded")
        if r is None:
            continue
        if far_head_needs_ledger_read(float(r)):
            return None, "far_head_no_ledger_reading"
        return int(r), "geometry"
    return None, "no_position"


def _guessed_steps(ev: Evidence, head_row: Any) -> Optional[List[int]]:
    """ROADMAP 2.593 r5 (flag `OMR_HEAD_PLACE_FROM_INK`; the detail is filed only with it ON): the steps a head's place was GUESSED among
    (`head_place_candidates`: its own ink allowed more than one, or no reading passed and its ink bounds it), or None for a head whose place
    was read. A guessed head's first candidate is only its first guess: a decision about an arc at it holds only if EVERY candidate gives it."""
    for p in _place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=head_row.subject), ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=head_row.subject)):
        hc = (p.detail or {}).get("head_place_candidates")
        if hc:
            return [int(v) for v in hc]
    return None


def _ink_end_step(ev: Evidence, head_row: Any) -> Optional[int]:
    """ROADMAP 2.593 r14 (`head_place_ink.ARC_ENDS_FROM_INK_PLACE`, rides `OMR_HEAD_PLACE_FROM_INK`): the step a head's place was READ from
    its own ink (`head_place_from_ink`, a passed reading -- the place the note is written at), or None where its place was not read from ink."""
    for p in ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=head_row.subject):
        v = (p.detail or {}).get("head_place_from_ink")
        if v is not None:
            return int(v)
    return None


def _relation_over_guesses(relate: Any, ga: Optional[List[int]], gb: Optional[List[int]], sa: Optional[int], sb: Optional[int]
                           ) -> Tuple[Optional[str], Optional[bool]]:
    """ROADMAP 2.593 r5: the arc's relation under EVERY candidate of its guessed end(s) -- `(relation, tie_would_settle)`: the one relation all
    of them give, else "unread" (never the first candidate's). `tie_would_settle`: one end read, the other guessed, and the read end's step is
    among the guesses (a "same pitch" tie would then name the guessed head's step -- a count for the owner, never applied here: 2.586/2.591).
    `(None, None)` where neither end is guessed."""
    if not ga and not gb:
        return None, None
    rels = {relate(x, y) for x in (ga or [sa]) for y in (gb or [sb])}
    settle = None
    if bool(ga) != bool(gb):
        settle = (sb in ga) if ga else (sa in gb)
    return (rels.pop() if len(rels) == 1 else "unread"), settle


def one_end_contested(lk: str, rk: str, sa: int, sb: int, pa: Tuple[Any, Any], pb: Tuple[Any, Any]) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.252 r6: of two tie ends reading adjacent steps `sa`/`sb` at one height, the ONE end whose own readings disagree and
    whose other reading is the other end's step (`{..., end}`), or None (neither, both, or an alternative elsewhere)."""
    from .. import head_hole_position as _hhp
    ca, cb = _hhp.contested_position(*pa), _hhp.contested_position(*pb)
    if (ca is None) == (cb is None):
        return None
    c_, other, end = (ca, sb, lk) if ca is not None else (cb, sa, rk)
    return dict(c_, end=end) if c_["alternative"] == other else None


def _position_detail(ev: Evidence, head_row: Any) -> Tuple[Optional[Dict[str, Any]], Any]:
    """ROADMAP 2.252 r6: the head's `Q.NOTEHEAD_STAFF_POSITION` (detail, value) -- its own readings, for
    `head_hole_position.contested_position`; `(None, None)` where there is none."""
    for p in _place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=head_row.subject), ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=head_row.subject)):
        return dict(p.detail or {}), p.value
    return None, None


def _half_step_from_rows(cell_rows: Any, box_rows: Any, h: float) -> Optional[float]:
    """Page pixels per half-step IN THIS HEAD'S OWN BAR from the rows the CALLER read (`Q.CELL_STAFF_SPACE` of its cell, `Q.GLYPH_BOX` of
    the head): the cell's staff space is canonical, the head's box is on the record in both frames, so page px per canonical unit is this
    bar's. Factored out of `_head_extent` (ROADMAP 2.250) so the tall-end reader uses the same unit; the READS stay in the callers (the
    inventory's `wants` check follows helpers only to depth 3)."""
    half_canon = ((cell_rows[0].detail or {}).get("half_step") if cell_rows else None)
    canon_h = None
    if box_rows and isinstance(box_rows[0].value, (list, tuple)) and len(box_rows[0].value) >= 5:
        canon_h = float(box_rows[0].value[4])
    if not half_canon or not canon_h or h <= 0:
        return None
    return float(half_canon) * (h / canon_h)


def _tall_end_step(ev: Evidence, row: Any, cy: float, h: float, end_y: float) -> Tuple[Optional[int], str]:
    """ROADMAP 2.250: the step of the head standing at the head-sized END of a fused (tall) box, `end_y` in page px: the kept row's position
    shifted by the offset in this bar's half-steps, the way `_head_extent` places a union. A far head is its ledger reading or unread
    (`_head_step`), never an ink position (page-facts: a far head is placed by its ledger lines only)."""
    step, src = _head_step(ev, row)
    if src != "geometry":
        return step, src
    pr = next((p for p in _place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=row.subject), ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=row.subject)) if (p.detail or {}).get("rounded") is not None), None)
    half_page = _half_step_from_rows(ev.rows(Q.CELL_STAFF_SPACE, subject=row.subject.at(Kind.CELL)),
                                     ev.rows(Q.GLYPH_BOX, subject=row.subject), h)
    if pr is None or half_page is None or (pr.detail or {}).get("from_head_cut") is not None:
        return None, "tall_box_end"
    return int(round(float(pr.value) + (end_y - cy) / half_page)), "geometry_tall_end"


def _head_extent(ev: Evidence, heads: Any, usable: Any, avg_h: float,
                 t: Tuple) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.75b -- where ONE HEAD is, when the detector drew it in pieces.

    `None` = nothing to say: the head has no refused PIECE (see
    `_DUPLICATE_REASONS`), is a far head read from its ledgers, was placed by the
    line-cut reader already, is itself a tall (fused) box, or the bar's staff
    space is not on the record (a piece cannot be told from a head without it).
    Otherwise the head's extent is the UNION of the kept box and its pieces;
    `yc` is that union's centre in page pixels and `pos` its half-step position
    in the head's OWN bar's grid (the kept row's position shifted by the offset
    in that bar's half-steps -- the grid every position reading on the page uses).

    litolff_06 (Sean: a TIE) is the shape: one half note ON the fourth line,
    boxed three times (a whole box and its two halves). The pipeline keeps one
    box and refuses the others, and the kept box sat 3-4 px below the head's
    centre, so it read step 7 against its partner's 6. The kept box and the two
    halves tile the head; the union's centre reads 6.0-6.3.
    """
    row, i, xc, yc, w, h = t
    if h > TALL_BOX_HEAD_HEIGHTS * avg_h:
        return None                       # a tall box is `half`-candidate territory
    step, src = _head_step(ev, row)
    if src != "geometry":
        return None                       # a far head is read from its ledgers
    pr = next((p for p in _place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=row.subject), ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=row.subject))
               if (p.detail or {}).get("rounded") is not None), None)
    if pr is None or (pr.detail or {}).get("from_head_cut") is not None:
        return None
    # the bar's own unit: the cell's staff space is canonical, the head's box is
    # on the record in both frames, so page px per canonical unit is THIS bar's.
    half_page = _half_step_from_rows(ev.rows(Q.CELL_STAFF_SPACE, subject=row.subject.at(Kind.CELL)),
                                     ev.rows(Q.GLYPH_BOX, subject=row.subject), h)
    if half_page is None:
        return None
    piece_max = HEAD_CUT_MAX_BOX_HEIGHT_SPACES * 2.0 * half_page
    tol = w * TIE_FLANK_MAX_OVERLAP_HEAD_WIDTHS * 0.5
    members = [t]
    for u in heads:
        if (u[0].id == row.id or u[1] != i or abs(u[2] - xc) > tol
                or usable(u[0]) or u[5] > piece_max):
            continue
        nv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=u[0].subject)
        if not (nv is not None and nv.outcome is Outcome.DECIDED
                and nv.value is True and nv.reason in _DUPLICATE_REASONS):
            continue
        if (min(yc + h / 2.0, u[3] + u[5] / 2.0)
                - max(yc - h / 2.0, u[3] - u[5] / 2.0)) >= 0.5 * u[5]:
            members.append(u)
    if len(members) == 1:
        return None
    y0 = min(m[3] - m[5] / 2.0 for m in members)
    y1 = max(m[3] + m[5] / 2.0 for m in members)
    yc_ext = (y0 + y1) / 2.0
    pos = float(pr.value) + (yc_ext - yc) / half_page
    return {"members": len(members), "kept_step": step, "yc": yc_ext,
            "union_spaces": round((y1 - y0) / (2.0 * half_page), 3),
            "pos": round(pos, 3), "step": int(round(pos))}


def _step_with_extent(ev: Evidence, row: Any, extent: Optional[Dict[str, Any]]) -> Tuple[Optional[int], str]:
    """The one place a tie/slur reader takes a head's step (ROADMAP 2.250, factored out of `_two_note_reading._step_of`): the head's
    EXTENT step (`_head_extent`, source `geometry_extent`) where the detector drew the head in pieces, else `_head_step` -- a far head
    stays its ledger reading or unread, never an ink centre (page-facts: a far head is placed by its ledger lines only)."""
    if extent is not None:
        return extent["step"], "geometry_extent"
    return _head_step(ev, row)


def _hears_both_sign_readers(ev: Evidence) -> bool:
    """ROADMAP 2.734 (`OMR_ARC_BOUND_FIRST_THEN_NAMED`): the page arc pass asks both sign readers whether a note prints a sign, and takes a box whose ink reads as no sign for none."""
    return _ANA.enabled() and Q.SIGN_BEFORE_NOTE in ev._spec.wants


def _accidental_state(ev: Evidence, head: Tuple) -> str:
    """`printed` / `unknown` / `none` -- is a printed accidental on this head?

    `printed`: an accidental glyph's owner verdict DECIDED this head. `unknown`:
    an accidental glyph the owner decision did NOT place stands where this
    head's would (an unread accidental is not an absent one). `none`: neither.
    """
    row, _i, xc, yc, w, h = head
    key = row.subject.to_key()
    cell = row.subject.at(Kind.CELL)
    state = "none"
    both = _hears_both_sign_readers(ev)
    if both:
        state = _ANA.second_reading(ev.verdicts(Q.SIGN_BEFORE_NOTE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell), key)[0]
        if state == "printed":
            return state
    for a in ev.rows(Q.ACCIDENTAL_STAFF_POSITION,
                     scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        ow = ev.verdict(Q.ACCIDENTAL_OWNER, subject=a.subject)
        if ow is not None and ow.outcome is Outcome.DECIDED:
            if ow.value == key:
                return "printed"
            continue
        if ow is not None and ow.reason in _ACC_NOT_AN_ACCIDENTAL:
            continue
        if both and _ANA.box_is_no_sign(ev.verdict(Q.SIGN_BY_ITS_INK, subject=a.subject)):
            continue
        for b in ev.rows(Q.GLYPH_BOX, subject=a.subject):
            pb = (b.detail or {}).get("bbox_page_px")
            if not pb or len(pb) != 4:
                continue
            bx1, bc = float(pb[2]), (float(pb[1]) + float(pb[3])) / 2.0
            if (xc - ACC_NEAR_DX_HEAD_WIDTHS * w <= bx1 <= xc
                    and abs(bc - yc) <= ACC_NEAR_DY_HEAD_HEIGHTS * h):
                state = "unknown"
    return state


def _printed_alteration(ev: Evidence, head: Tuple) -> Optional[str]:
    """What the accidental PRINTED on this head says (`natural` / `sharp` / `flat` ...), or None where none is printed on it, two disagree, or its
    alteration was not read. The owner verdict carries the alteration (`adjudicate_accidental_owner`: it travels with the owner).

    ROADMAP 2.344 (Sean 2026-11-24, DECISIONS: an arc between the same notes is a tie): two notes at one position are one pitch when the accidental at
    each end says the same thing, and two pitches when it says two things; where an end prints none this is None and the rule has no opinion."""
    row = head[0]
    key = row.subject.to_key()
    cell = row.subject.at(Kind.CELL)
    seen = set()
    for a in ev.rows(Q.ACCIDENTAL_STAFF_POSITION, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        ow = ev.verdict(Q.ACCIDENTAL_OWNER, subject=a.subject)
        if ow is not None and ow.outcome is Outcome.DECIDED and ow.value == key:
            seen.add((ow.detail or {}).get("alteration"))
    if not seen and _hears_both_sign_readers(ev):
        return _ANA.second_reading(ev.verdicts(Q.SIGN_BEFORE_NOTE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell), key)[1]
    return next(iter(seen)) if len(seen) == 1 and None not in seen else None


def _two_note_reading(ev: Evidence, arc: Any, fs: "_Flank") -> Dict[str, Any]:
    """What the arc JOINS: its two end heads, their steps, and the accidental
    state -- or why that could not be read. Records only; `_two_note_verdict`
    says what Sean's rule makes of it."""
    if fs.abstain is not None:
        return {"evaluated": False, "why": fs.abstain[0]}
    cut_l, cut_r = fs.counts["cut_left"], fs.counts["cut_right"]
    if cut_l and cut_r:
        return {"evaluated": False, "why": "arc_cut_at_both_barlines"}
    # ⚠️ A HALF-ARC OF A TIE CUT BY A BARLINE (the canonical tie): one end is
    # the barline, so its head is the NEAREST head across it -- the last head
    # of the bar before / the first of the bar after -- and the flank search
    # has offered every head of that bar. The other half of the same tie
    # names the same two heads, so both halves get one answer.
    lefts = ([t for t in fs.lefts if t[3] == fs.cell_index - 1]
             if cut_l else fs.lefts)
    rights = ([t for t in fs.rights if t[3] == fs.cell_index + 1]
              if cut_r else fs.rights)
    if not lefts or not rights:
        return {"evaluated": False, "why": "no_head_across_the_barline"}
    S = min(lefts, key=lambda t: abs(t[0]))
    E = min(rights, key=lambda t: abs(t[0]))
    head_of = {h[0].id: h for h in fs.heads}
    hs, he = head_of[S[2].id], head_of[E[2].id]
    out: Dict[str, Any] = {"evaluated": True, "start": S[2].subject.to_key(),
                           "stop": E[2].subject.to_key(),
                           "crosses_barline": S[3] != E[3],
                           "half_arc": ("left" if cut_l else
                                        "right" if cut_r else None)}
    # ⚠️ AN END IS A COLUMN, AND THE ARC JOINS ITS EXTREME NOTE ON ITS OWN SIDE
    # (Sean, 2026-10-09, twice). First, on the litolff_02 / litolff_03 tiles --
    # two-note chords tied across a barline that the first version read as
    # slurs -- *"if they are close to note heads that are the same it is a
    # tie"*; the version that took ANY same-pitch pairing in the two columns
    # was REJECTED: *"It is possible for the notes to switch up and have a tie
    # on one end and a slur on another ... if the arc is above it needs to
    # match the notes at the top; if it is below it needs to match the notes
    # on the bottom."* So: an arc ABOVE the chords joins the TOP note of each
    # end, an arc BELOW joins the BOTTOM note of each, and tie vs slur is
    # decided on THAT pair only. The column machinery only FINDS those notes
    # where the detector fused a chord into one tall box (its top / bottom
    # head-sized end) or refused a member as a duplicate of a head; an extreme
    # note with no staff step (a tall box's end) is unreadable and the rule
    # has no opinion -- the detector's class stands.
    #: head id -> `_head_extent`'s reading, for every head of these columns that
    #: the detector drew in more than one box (ROADMAP 2.75b)
    ext: Dict[Any, Dict[str, Any]] = {}

    def _with_extent(t):
        e = _head_extent(ev, fs.heads, fs.usable, fs.avg_h, t)
        if e is None:
            return t
        ext[t[0].id] = e
        return (t[0], t[1], t[2], e["yc"], t[4], t[5])

    def _column(chosen):
        """Every candidate partner at one end: the usable heads in its column
        (`head`), the boxes refused as a DUPLICATE of a head (`dup` -- the ink
        is a real head's, only its box was a second drawing of it), and the
        two head-sized ends of a box TALLER than a head (`half` -- two heads
        a step apart fused into one box, so its centre is neither head's).
        A `dup` carries its own position row; a `half` has none, so it can
        PROVE a same-pitch pairing (by height alone) and never a different
        one."""
        tol = chosen[4] * TIE_FLANK_MAX_OVERLAP_HEAD_WIDTHS
        out_c = []
        boxed = {}                 # head id -> its detector box, before any extent
        for t in fs.heads:
            if t[1] != chosen[1] or abs(t[2] - chosen[2]) > tol * 1.5:
                continue
            if t[0].id == chosen[0].id or fs.usable(t[0]):
                if abs(t[2] - chosen[2]) <= tol:
                    boxed[t[0].id] = t
                    out_c.append((_with_extent(t), "head"))
                if t[5] > TALL_BOX_HEAD_HEIGHTS * fs.avg_h:
                    for yc in (t[3] - t[5] / 2.0 + fs.avg_h / 2.0,
                               t[3] + t[5] / 2.0 - fs.avg_h / 2.0):
                        out_c.append(((t[0], t[1], t[2], yc, t[4], fs.avg_h),
                                      "half"))
                continue
            nv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=t[0].subject)
            if (nv is not None and nv.outcome is Outcome.DECIDED
                    and nv.value is True
                    and nv.reason in ("stacked_head_duplicate",
                                      "notehead_is_a_duplicate_box")):
                out_c.append((t, "dup"))
        # ⚠️ A DUPLICATE THAT SITS ON A USABLE HEAD IS THAT HEAD, DRAWN TWICE
        # (litolff_06: two boxes 2 px apart on one head, the refused one
        # lower, read as a lower NOTE a step below the head across the
        # barline). Only a refused box standing clear of every usable head is
        # a member of its own -- the stacked second note of a chord.
        heads_ = [boxed.get(c[0][0].id, c[0]) for c in out_c if c[1] == "head"]
        kept = []
        for c in out_c:
            if c[1] == "dup":
                t = c[0]
                if any(min(t[3] + t[5] / 2.0, u[3] + u[5] / 2.0)
                       - max(t[3] - t[5] / 2.0, u[3] - u[5] / 2.0)
                       >= 0.5 * min(t[5], u[5]) for u in heads_):
                    continue
            kept.append(c)
        return kept

    col_s, col_e = _column(hs), _column(he)
    out["start_column"] = sum(1 for c in col_s if c[1] == "head")
    out["stop_column"] = sum(1 for c in col_e if c[1] == "head")
    out["start_dx_widths"] = (None if cut_l else round(S[0] / hs[4], 2))
    out["stop_dx_widths"] = (None if cut_r else round(E[0] / he[4], 2))
    out["arc_width_widths"] = round((fs.ax1 - fs.ax0) / hs[4], 2)
    # ⚠️ THE ARC MUST ACTUALLY REACH ITS HEADS. The flank windows are the tie
    # pairing's (a head up to 3 widths past an end), loose enough to find a
    # tie's partner and far too loose to say what an arc JOINS: a sliver of
    # ink 0.5 head widths long, or an arc ending 2 widths from the nearest
    # head, joins nothing. A cut end is the barline's and is not measured.
    if not cut_l and not cut_r and out["arc_width_widths"] < ARC_MIN_WIDTH_HEADS:
        out.update(evaluated=False, why="arc_narrower_than_a_head_and_a_half")
        return out
    for name, dx, cut in (("start", out["start_dx_widths"], cut_l),
                          ("stop", out["stop_dx_widths"], cut_r)):
        if not cut and abs(dx) > ARC_END_MAX_DX_HEADS:
            out.update(evaluated=False, why="arc_end_far_from_its_head")
            return out
    out["between"] = bool(fs.head_between(S[3], hs[2], E[3], he[2],
                                          (S[2].id, E[2].id)))
    limit = _legacy_articulation.TIE_SAME_POSITION_MAX_SPACES

    def _step_of(c):
        if c[1] == "half":
            return None, "tall_box_end"
        return _step_with_extent(ev, c[0][0], ext.get(c[0][0].id))

    def _ext_note(c):
        e = ext.get(c[0][0].id)
        return None if e is None else {k: v for k, v in e.items() if k != "yc"}

    def _side(col):
        ys = [c[0][3] for c in col]
        if fs.arc_yc < min(ys):
            return "above"
        if fs.arc_yc > max(ys):
            return "below"
        return "between"

    side_s, side_e = _side(col_s), _side(col_e)
    out["chord"] = len(col_s) > 1 or len(col_e) > 1
    if side_s != side_e or "between" in (side_s, side_e):
        # an arc inside a chord's extent, or above one end and below the
        # other, joins no extreme note the rule can name
        out.update(relation="side_unclear", arc_side=[side_s, side_e],
                   dy_spaces=None)
        out["_heads"] = (hs[3], he[3], hs[4])
        return out
    side = side_s
    pick = min if side == "above" else max
    ca = pick(col_s, key=lambda c: c[0][3])
    cb = pick(col_e, key=lambda c: c[0][3])
    a, b = ca[0], cb[0]
    sa, sb = _step_of(ca)[0], _step_of(cb)[0]
    dy = abs(a[3] - b[3]) / fs.avg_h
    near = dy <= limit
    def _rel(x, y):
        if x is None or y is None:
            return "unread"
        if x == y:
            return "same" if near else "conflict"
        return "different" if not near else "conflict"
    relation = _rel(sa, sb)
    # ROADMAP 2.593 r5: an end whose place is GUESSED decides nothing its other candidates would not decide too
    g_rel, g_settle = _relation_over_guesses(_rel, _guessed_steps(ev, a[0]), _guessed_steps(ev, b[0]), sa, sb)
    if g_rel is not None:
        out["guessed_end"] = True
        if g_settle is not None:
            out["tie_same_pitch_would_settle"] = g_settle
        if g_rel != relation:
            out["first_guess_relation"] = relation
        relation = g_rel
    out.update(start=a[0].subject.to_key(), stop=b[0].subject.to_key(),
               start_step=sa, stop_step=sb,
               start_step_source=_step_of(ca)[1],
               stop_step_source=_step_of(cb)[1],
               start_candidate=ca[1], stop_candidate=cb[1], arc_side=side,
               dy_spaces=round(dy, 3), relation=relation)
    for name, c in (("start_extent", ca), ("stop_extent", cb)):
        note = _ext_note(c)
        if note is not None:
            out[name] = note
    if relation == "same":
        acc_b = _accidental_state(ev, b)
        acc_a = acc_b if a[1] == b[1] else _accidental_state(ev, a)
        if a[1] == b[1]:
            out["accidental"] = ("unchanged" if acc_b == "none" else
                                 "printed" if acc_b == "printed" else "unknown")
        else:
            out["accidental"] = ("unchanged" if acc_b == acc_a == "none" else
                                 "printed" if "printed" in (acc_b, acc_a)
                                 else "unknown")
        out["stop_accidental"] = acc_b
        if out["accidental"] == "printed" and acc_b == "printed" and _arc_claim.tie_same_notes_enabled():
            # ROADMAP 2.344 (Sean 2026-11-24: "The rule should be as simple as the same notes"): the stop prints an accidental. Where the start prints one too
            # and the two SAY the same, the stop restates the pitch (a courtesy) and the arc joins the same notes; where they say two things the pitch
            # changes and it does not. Where the start prints none (its pitch is the key's or the bar's) nothing here says which, and the rule has no opinion.
            alt_a, alt_b = _printed_alteration(ev, a), _printed_alteration(ev, b)
            out["start_alteration"], out["stop_alteration"] = alt_a, alt_b
            if alt_a is not None and alt_b is not None:
                out["accidental"] = "restated" if alt_a == alt_b else "changed"
        if _arc_claim.tie_same_sounding_enabled() and out["accidental"] in ("printed", "unknown"):
            # ROADMAP 2.344 round 2 (Sean 2026-11-24: "there may or may not be an accidental but if there is not one, it is implied"): the two notes are one pitch when each SOUNDS the same.
            #   the stop prints none, the start prints one (across a barline)  -> the tie carries it (page-facts, 2026-10-30): the same note, so a tie            (`carried`)
            #   the stop prints one, the start none (or its own alteration unread) -> what each sounds is EVALUATE's to say (key, an earlier accidental in the bar)  (`pending_sounding`)
            #   an accidental glyph stands by either head and nobody read it          -> unread: nothing is decided here                                           (`unknown`, kept)
            out["start_accidental"] = acc_a
            if "unknown" not in (acc_a, acc_b):
                if acc_b == "none" and acc_a == "printed":
                    out["accidental"] = "carried"
                elif acc_b == "printed" and out["accidental"] == "printed":
                    # the stop's glyph was owned but its alteration not read: nothing about what it says is known
                    out["accidental"] = "pending_sounding" if out.get("stop_alteration") is not None else "unknown"
    out["_heads"] = (a[3], b[3], a[4])
    return out


def _two_note_verdict(kind: str, tn: Dict[str, Any]
                      ) -> Tuple[Optional[str], Optional[str]]:
    """Sean's two-note rule on one arc: `(kind | "abstain" | None, rule)`.
    `None` = the rule has no opinion and the detector's class stands."""
    if not tn.get("evaluated"):
        return None, None
    rel = tn["relation"]
    if tn["between"]:
        # ⚠️ THREE OR MORE ONSETS. Different ends make a tie impossible
        # (a tie joins one pitch); SAME ends prove nothing -- C D C under a
        # slur, or a tie with another voice's note between -- so the detector
        # stands. A slur over three notes is a slur already.
        if rel == "different" and kind == "tie":
            return "slur", "three_or_more_notes_ends_differ"
        return None, None
    if rel == "different":
        return "slur", "two_notes_different_pitch"
    if rel == "same":
        if tn["accidental"] == "unchanged":
            return "tie", "two_notes_same_pitch"
        if tn["accidental"] == "restated":
            return "tie", "two_notes_same_pitch_restated"          # ROADMAP 2.344
        if tn["accidental"] == "changed":
            return "slur", "two_notes_pitch_changed_by_accidental"  # ROADMAP 2.344: never a tie between notes of different pitch
        if tn["accidental"] == "carried":
            return "tie", "two_notes_same_pitch_carried"            # ROADMAP 2.344 r2: the stop prints none; the tie carries the start's accidental
        if tn["accidental"] == "pending_sounding":
            return "abstain", _arc_claim.AWAITS_SOUNDING             # ROADMAP 2.344 r2: what each note SOUNDS is filed at EVALUATE (`consequences.settle_arc_by_sounding`)
        if tn["accidental"] == "unknown" and (kind == "slur" or _arc_claim.tie_same_sounding_enabled()):
            # ⚠️ RULE 8. Two notes at one step cannot be a slur, and whether
            # they are one PITCH needs an accidental nobody could read.
            return "abstain", "same_pitch_accidental_unread"
    return None, None


def _stack_reading(ev: Evidence, arc: Any, fs: "_Flank",
                   tn: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Is exactly ONE other arc stacked over/under this one's two notes?

    Same staff, same two end heads (ends within a head width), the boxes
    DISJOINT in y (overlapping boxes are a duplicate detection, not a stack),
    both on the same side of the heads. `role` is `nearer` / `farther` than the
    other arc to the heads. Sean: above the notes the lower is the tie; below
    them the tie is the one nearer the heads (CONFIRMED by Sean 2026-10-09 on
    the two stacked-below tiles: "A tie, B slur" -- the arc NEARER the
    noteheads is the tie, the other the slur).

    A chord at either end is not a stack (tied chords print one arc per note,
    each its own tie).
    """
    if not tn.get("evaluated") or tn.get("chord"):
        return None
    y_s, y_e, w = tn["_heads"]
    head_yc = (y_s + y_e) / 2.0
    mine_above = fs.arc_yc < head_yc
    cell = ev.subject.at(Kind.CELL)
    sibs = []
    for r in ev.rows(Q.ARC_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell):
        if r.subject == ev.subject:
            continue
        pb = (r.detail or {}).get("bbox_page_px")
        if not pb or len(pb) != 4:
            continue
        nv = ev.verdict(Q.ARC_IS_NOT_AN_ARC, subject=r.subject)
        if (nv is not None and nv.outcome is Outcome.DECIDED
                and nv.value is True):
            continue
        # ⚠️ THE SIBLING MUST BE THIS STAFF'S, AND SAID SO. A measure cell is
        # padded into the neighbour (CLAUDE.md §10), so the cell holds the
        # next staff's arcs too -- the first crops of "stacked below" pairs
        # were an arc under one staff and the arc over the staff beneath it.
        # No owner verdict is not "same staff"; it is not a stack partner.
        ow = ev.verdict(Q.ARC_OWNER, subject=r.subject)
        if (ow is None or ow.outcome is not Outcome.DECIDED
                or ow.value != fs.home):
            continue
        bx0, by0, bx1, by1 = (float(v) for v in pb)
        if abs(bx0 - fs.ax0) > w or abs(bx1 - fs.ax1) > w:
            continue
        gap = max(by0 - fs.ay1, fs.ay0 - by1)
        if gap <= 0 or gap / fs.avg_h > STACK_MAX_GAP_SPACES:
            continue
        sib_c = (by0 + by1) / 2.0
        if (sib_c < head_yc) != mine_above:
            continue
        # the arc's own window (`_flank_search`): within 3 head heights of
        # the heads it joins, with the legacy pixel floor
        if abs(sib_c - head_yc) > max(
                fs.avg_h * TIE_FLANK_MAX_DY_HEAD_HEIGHTS,
                TIE_FLANK_MIN_DY_PX):
            continue
        sibs.append((r, sib_c, gap))
    if not sibs:
        return None
    if len(sibs) > 1:
        return {"role": None, "why": "more_than_two_arcs_stacked",
                "n_siblings": len(sibs)}
    r, sib_c, gap = sibs[0]
    nearer = abs(fs.arc_yc - head_yc) < abs(sib_c - head_yc)
    return {"role": "nearer" if nearer else "farther",
            "side": "above" if mine_above else "below",
            "gap_spaces": round(gap / fs.avg_h, 3),
            "other": r.subject.to_key()}


def _kind_with_rules(kind: str, tn: Dict[str, Any],
                     stack: Optional[Dict[str, Any]]
                     ) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """`(kind | None for abstain, rule, conflict)` -- the detector's class
    `kind` after Sean's two rules. Positions outrank the stack: "can only be a
    tie / never a slur" is stated as a law, the stack as the usual layout."""
    pos_kind, rule = _two_note_verdict(kind, tn)
    if pos_kind == "abstain":
        return None, rule, None
    role = (stack or {}).get("role")
    if role is None:
        return (pos_kind or kind), rule, None
    want = "tie" if role == "nearer" else "slur"
    if pos_kind is None:
        if want == "tie" and (not tn.get("evaluated") or tn.get("between")):
            return kind, None, "stacked_nearer_but_not_a_two_note_arc"
        return want, ("stacked_nearer_is_tie" if want == "tie"
                      else "stacked_farther_is_slur"), None
    if pos_kind == want:
        return want, rule, None
    # the two rules disagree
    if pos_kind == "slur":
        return "slur", rule, "stack_says_tie_notes_differ"
    # positions say tie (two notes, one pitch), the stack says slur
    if kind == "tie":
        return "tie", rule, "stack_says_slur_two_same_pitch_notes"
    return (None, "stack_slur_over_two_same_pitch_notes",
            "stack_says_slur_two_same_pitch_notes")


def _system_arc_row(ev: Evidence):
    """ROADMAP 2.166: the `Q.SYSTEM_ARC` row whose joined curve holds THIS arc box as one of its pieces, or None.

    Filed (flag `OMR_SYSTEM_ARCS`, default ON) on the curve's leftmost piece, so a later piece is found through the
    staff: the row's `pieces` name every box the curve joined. Flag off: no rows, None, decision unchanged."""
    staff = ev.subject.at(Kind.STAFF)
    if staff is None:
        return None
    me = ev.subject.to_key()
    for r in ev.rows(Q.SYSTEM_ARC, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
        if me in (r.detail.get("pieces") or ()):
            return r
    return None


#: ROADMAP 2.223: two heads of one staff this far apart in y (spaces) are at two positions -- the top of the empty interval page-facts s1
#: records between one position (<= 0.168) and two (>= 0.435), `benchmarks/omr-arc-grammar-2026-09/FINDINGS.md`
BIND_DIFFERENT_POSITION_SPACES = 0.435


def _joins_not_at_a_barline(ev: Evidence, pieces: Sequence[str], sp: float,
                            joins: Optional[Sequence[Dict[str, Any]]] = None,
                            piece_strokes: Optional[Dict[str, Sequence[int]]] = None) -> List[str]:
    """ROADMAP 2.223: the junctions of a joined curve that are NOT a barline's cut. Pieces in x order; a junction is a barline's only
    where the left piece ends at its cell's right edge AND the right piece begins at its (another) cell's left edge (2.166's
    `CUT_EDGE_SPACES`). Anything else -- two whole arcs meeting end to start at a shared note, twin boxes of one arc -- is returned as
    `"left>right"`. A piece with no box or cell box makes its junctions unprovable, so they are returned too.

    ROADMAP 2.258 (`OMR_ARC_ONE_CURVE`, `joins` = the curve row's measured pair joins, GATHER): a junction the TRACE proved is no junction -- the
    two boxes' traces AGREE in y over at least `ONE_STROKE_MIN_SPACES`, i.e. ONE STROKE boxed twice (a twin, a partial box inside another, a box
    that begins 3 sp inside the next cell after a barline's cut): 109 of the 129 flagged junctions on Litolff p1-16 were twin boxes in one
    cell, 18 a cut whose second box began inside its cell. Two arcs that MEET at a note share no columns and are returned as before. (A junction
    by the traces' END-to-start meeting alone is never accepted: that is the tie-then-slur at one note.)"""
    from ..arcs_system import CUT_EDGE_SPACES
    tol = CUT_EDGE_SPACES * sp
    info = []
    for key in pieces:
        sub = R.Subject.from_key(key)
        rows = ev.rows(Q.ARC_BOX, subject=sub)
        box = (rows[0].detail or {}).get("bbox_page_px") if rows else None
        cb = None
        for row in ev.rows(Q.CELL_BOX, subject=sub.at(Kind.CELL)):
            if isinstance(row.value, (list, tuple)) and len(row.value) == 4:
                cb = tuple(float(x) for x in row.value)
                break
        info.append((float(box[0]) if box else float("inf"), key, box, cb, sub.cell))
    info.sort(key=lambda t: t[0])
    bad = []
    for (_xa, ka, ba, ca, ia), (_xb, kb, bb, cbb, ib) in zip(info, info[1:]):
        ok = (ba and bb and ca and cbb and ia != ib and abs(ca[2] - float(ba[2])) <= tol
              and abs(float(bb[0]) - cbb[0]) <= tol)
        if not ok and piece_strokes:
            # ROADMAP 2.260b M3: the PAGE map says both pieces' traces run along one and the same page stroke -- one stroke boxed twice, or one
            # stroke the cell edge cut. Two arcs that MEET at a note are two page strokes (a gap between them), so the guard stands for them.
            if set(piece_strokes.get(ka) or ()) & set(piece_strokes.get(kb) or ()):
                ok = True
        if not ok and joins:
            jr = next((j for j in joins if j.get("a") in (ka, kb) and j.get("b") in (ka, kb) and j.get("a") != j.get("b")), None)
            if jr is not None:
                if int(jr.get("agree_cols") or 0) >= _arc_claim.ONE_STROKE_MIN_SPACES * sp:
                    ok = True
        if not ok:
            bad.append(ka + ">" + kb)
    return bad


def _closest_sides(ev: Evidence, sysarc: Any, d: Dict[str, Any], sp: float, staff: Any) -> Tuple[Dict[str, bool], Dict[str, str], Dict[str, List[Tuple[float, float]]]]:
    """ROADMAP 2.271 (`OMR_ARC_CLOSEST_HEAD`; page-facts, Sean 2026-11-05): which ends of THIS ONE traced curve may bind to the closest head, and why not.

    Sean's tiles 7 and 11: the c of 'cresc.' and a hairpin were boxed as arcs and the closest-note rule wrote them as slurs. A curve whose trace lies at
    least `ON_TRACE_SHARE_MIN` inside a printed direction word or a hairpin box is that mark's ink (claim order, CLAUDE s3: words and hairpins claim first)
    and binds nothing here. And Sean's tiles 2, 4, 5, 9, 10, 12: a curve that stops short where ANOTHER curve of the staff begins (its end within the
    BEGINS nearer this end than the closest head stands) is HALF of one arc: `arc_claim.bind_end` leaves that end unbound (`continues_in_another_curve`;
    the join of the two curves is not built here). Returns the sides allowed, why not, and the other curves' facing ends."""
    why: Dict[str, str] = {}
    tr = d.get("trace") or ()
    if tr:
        cx0, cy0 = min(t[0] for t in tr), min(t[1] for t in tr)
        cx1, cy1 = max(t[0] for t in tr), max(t[2] for t in tr)
        area = max(1.0, (cx1 - cx0) * (cy1 - cy0))
        page = ev.subject.at(Kind.PAGE)
        for q in (Q.DIRECTION_WORD, Q.WEDGE_BOX):
            for r in ev.rows(q, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
                b = (r.detail or {}).get("bbox_page_px")
                if not b or len(b) != 4:
                    continue
                w, h = min(cx1, b[2]) - max(cx0, b[0]), min(cy1, b[3]) - max(cy0, b[1])
                if w > 0 and h > 0 and w * h / area >= _arc_claim.ON_TRACE_SHARE_MIN:
                    why["left"] = why["right"] = "inside_a_word_or_wedge"
                    break
            if why:
                break
    others: Dict[str, List[Tuple[float, float]]] = {"left": [], "right": []}
    for r in ev.rows(Q.SYSTEM_ARC, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
        if r.id == sysarc.id:
            continue
        o = r.detail or {}
        if o.get("x_right_page") is not None and o.get("x_left_page") is not None:
            others["left"].append((float(o["x_right_page"]), float(o["y_right_page"])))      # a curve ENDING near this one's left end
            others["right"].append((float(o["x_left_page"]), float(o["y_left_page"])))       # a curve BEGINNING near this one's right end
    return {s_: s_ not in why for s_ in ("left", "right")}, why, others


def _page_head_groups(ev: Evidence, heads: List[Dict[str, Any]], rows: Dict[str, Any], usable: Any) -> Dict[str, Dict[str, Any]]:
    """ROADMAP 2.305 (the page arc pass, `OMR_PAGE_ARC_WRITE`): which notehead BOXES of the staff are ONE head by 2.290's one identity (`Q.MARK_GROUP` rows whose
    `identity` is page_head; `page_heads.read_one`). Returns `{box key: {head, members}}` for every box whose head was boxed more than once; each such head dict
    also gets `head_id`. A record with no page-head identity returns {} and nothing changes.

    THE RULE THAT OWNS THE VALUE: 2.290 (landed ON) "two boxes on the same head ink are ONE head" -- read once on the page ink; the arc pass only reads it. It
    decides no position: the step is read off the box the end bound, as before."""
    gid: Dict[str, str] = {}
    for h in heads:
        mg = ev.rows(Q.MARK_GROUP, subject=rows[h["key"]].subject)
        if mg and (mg[-1].detail or {}).get("identity") == "page_head":
            gid[h["key"]] = str(mg[-1].value)
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for h in heads:
        if h["key"] in gid:
            groups.setdefault(gid[h["key"]], []).append(h)
    out: Dict[str, Dict[str, Any]] = {}
    for g, mem in groups.items():
        if len(mem) < 2:
            continue
        for m in mem:
            m["head_id"] = g
            out[m["key"]] = {"head": g, "members": [x["key"] for x in mem]}
    return out


_UNREAD_MEMO: Dict[str, Any] = {"log": None, "pages": {}}
_WITHHELD_MEMO: Dict[str, Any] = {"log": None, "pages": {}}
#: ROADMAP 2.603: `page_own_hollow_heads.SOURCE` (a head found by its likeness to the page's own half-note heads), restated (no import cycle)
_PAGE_OWN_HOLLOW_SOURCE = "page_own_hollow_head"


def _found_heads_withheld_from_arcs(ev: Evidence, page: Optional[int]) -> Dict[str, Dict[str, Any]]:
    """ROADMAP 2.603 round 3 (the rule and its never: `page_own_hollow_heads.WHY_SECOND_ARCS_AS_READ`): the notehead boxes of page `page` that a
    FOUND head filed (source `page_own_hollow_head`, only with `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` on) and that make a SECOND -- read steps one
    apart -- with a READ head of their own bar on the stem whose ink both heads touch (`page_own_hollow_heads.second_on_one_stem`, the cell's
    stroke map). Each is withheld from the arc binding (its candidate ends, its columns, the heads a run dips to, the read head ink at an end),
    so the arcs there bind as they do with the switch off. `{glyph key: {mate, stem stroke, steps}}`; empty where no head was found. The heads
    are read once per page through the page decision's own declared reads, the stroke map at the found head (`Q.HEAD_STEM`'s glyph-scope
    reads, round 4); memoised on the log."""
    from ..adjudicate import Evidence as _Ev, REGISTRY
    log = getattr(ev, "log", None)
    if log is None:
        return {}                      # an evidence that holds no log (a test's stand-in) has no page to read
    if _WITHHELD_MEMO["log"] is not log:
        _WITHHELD_MEMO["log"] = log
        _WITHHELD_MEMO["pages"] = {}
    if page in _WITHHELD_MEMO["pages"]:
        return _WITHHELD_MEMO["pages"][page]
    out: Dict[str, Dict[str, Any]] = {}
    _WITHHELD_MEMO["pages"][page] = out
    psub = R.Subject(Kind.PAGE, page)
    pev = _Ev(log, psub, REGISTRY[Q.PAGE_ARC_BINDING])
    by_cell: Dict[str, List[Any]] = {}
    for r in pev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
        if (r.detail or {}).get("category") == "notehead" and r.subject.cell is not None:
            by_cell.setdefault(r.subject.at(Kind.CELL).to_key(), []).append(r)
    from .. import page_own_hollow_heads as _POH
    from . import rhythm as _R
    from .stem_value import _ink_join_views
    for ck, rows_ in by_cell.items():
        found = [r for r in rows_ if (r.detail or {}).get("source") == _PAGE_OWN_HOLLOW_SOURCE and _head_usable(pev, r.subject.to_key())]
        if not found:
            continue
        mates = [r for r in rows_ if (r.detail or {}).get("source") != _PAGE_OWN_HOLLOW_SOURCE and _head_usable(pev, r.subject.to_key())
                 and _head_read(pev, r.subject.to_key())]
        if not mates:
            continue
        views = None

        def step_of(row: Any) -> Optional[int]:
            # a found head: the place its own reader read on its ink (`page_own.step_read`); a read head: the place its own ink read
            # (`_ink_end_step`, 2.593 r14's arc-end rule), else the binder's own step. Litolff p10 Horn bar 294: at a second the two heads'
            # ink runs together and the ink-place reader put the found D at the read E's place; the found head's own reading is a step apart
            own = _POH.found_head_step(row.detail)
            if own is not None:
                return own
            ink_step = _ink_end_step(pev, row)
            return ink_step if ink_step is not None else _head_step(pev, row)[0]
        for f in found:
            fs = step_of(f)
            fb = _R._xywh_head(f.value)
            if fs is None or fb is None:
                continue
            for m in mates:
                ms = step_of(m)
                mb = _R._xywh_head(m.value)
                # round 4: a mate whose step is UNREAD may be a second -- "cannot tell" is not "not a second" (`WHY_STEM_MATE_STEP_UNREAD`)
                if mb is None or not _POH.may_be_a_second(fs, ms):
                    continue
                if views is None:
                    # ROADMAP 2.603 r4: the stroke map is read where every other reader of it reads it -- at the HEAD, through the decision that
                    # asks which stem a head's ink touches (`Q.HEAD_STEM`, glyph scope, which declares `Q.STROKE` / `Q.STROKE_OWNER`); the cell
                    # holding them is the head's own ancestor, so the read lines up with where the strokes are filed (never at the page)
                    hev = _Ev(log, f.subject, REGISTRY[Q.HEAD_STEM])
                    views = _ink_join_views(hev, R.Subject.from_key(ck))
                if not views:
                    break
                why, st = _POH.arcs_withheld_why(views, fb, fs, mb, ms)
                if st is not None:
                    if why == _POH.WHY_STEM_MATE_STEP_UNREAD:
                        # the mate's place is unread: withheld from the arc ends only -- no `mate`, so EXPORT joins nothing to it by beat
                        out[f.subject.to_key()] = {"why": _POH.WHY_STEM_MATE_STEP_UNREAD, "stem_mate_step_unread": m.subject.to_key(),
                                                   "stem_stroke": st.ordinal, "steps": [int(fs), None]}
                        continue                   # a read mate a step away, later in the list, still makes it a second
                    out[f.subject.to_key()] = {"why": _POH.WHY_SECOND_ARCS_AS_READ, "mate": m.subject.to_key(), "stem_stroke": st.ordinal,
                                               "steps": [int(fs), int(ms)]}
                    break
    return out


def _head_read(ev: Evidence, key: str) -> bool:
    """ROADMAP 2.305 r7 (the ends rule only): a notehead box ADJUDICATE READ as a note -- not refused, and not held in doubt (`narrowed`: Sean's r6 tile 5,
    Litolff p15 `15/0/0/0/5`, a box on the key signature the key's claim narrowed; binding an arc to it turned "cannot tell" into a note, rule 8)."""
    v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=R.Subject.from_key(key))
    if v is None:
        return True
    if v.outcome is Outcome.DECIDED:
        return v.value is not True
    if v.outcome is Outcome.NARROWED and str(v.reason or "") == "claim_narrowed:word":
        # ROADMAP 2.305 r10 (Sean's r7b tile 4 "the notes are correct" and r9 tile 5 "tie, connected to the right notes", Brahms p0 9/0/7 -> 9/0/9): a
        # note a WORD's claimed area happens to cover is held in doubt only because the word was read first; its own head reading stands, and EXPORT
        # writes it (`guessed_by_rule:claim_narrowed:word`). An arc may end at it. A head a KEY's or another mark's claim narrowed stays no note.
        return True
    if v.outcome is Outcome.NARROWED and str(v.reason or "") == "stem_end_ink_only":
        # ROADMAP 2.358 (i) (`OMR_ARC_END_AT_INK_HEAD`, default ON; the rule and its cause: `page_arc_bind`'s 2.358 block): a head the page ink alone
        # read at a stem end is written (blue) by EXPORT; an arc may end at it, and its ink is no "unread" second head at the arc's end
        from .. import page_arc_bind as _PB
        return _PB.end_at_ink_head_enabled()
    return v.outcome is not Outcome.NARROWED


def _claim_of_a_withheld_head(ev: Evidence, d: Dict[str, Any], withheld: Dict[str, Dict[str, Any]]) -> bool:
    """ROADMAP 2.603 round 7 (round 6's leak; Litolff p10 Oboe `10/1/1/5/9`, bars 293-294; Litolff p3 Oboes bar 49): a notehead we keep out of the arc
    reader's hands stays, for the arc reader, exactly the unread ink it was before we found it -- never a blank, never a head. A found head withheld from the
    arcs (`_found_heads_withheld_from_arcs`) still claims its oval's page ink at GATHER (2.290's head claim, `page_head_one`, members = the found head); that
    claim hid the ink from the "unread ink at the arc's end" guard, so the binder took the NEXT head (the stem mate: a tie, or a plain slur). True where `d`
    is a head claim (`Q.CLAIMED_AREA` detail) every READ member of which is withheld: the guard then reads its ink as unread. The never: a claim that also
    holds a read head the arcs may end at is that head's and stays claimed."""
    if not withheld or d.get("owner") != "head" or not d.get("members"):
        return False
    read = [str(m) for m in d["members"] if _head_read(ev, str(m))]
    return bool(read) and all(m in withheld for m in read)


def _withheld_from_the_staff_beside(key: str, withheld: Dict[str, Dict[str, Any]]) -> bool:
    """ROADMAP 2.603 round 7: a found head withheld from the arcs is no note of the staff beside either ("never to a note on another staff", the guard's
    other-staff list) -- with the switch off it is not there at all, and its ink is its own staff's unread ink."""
    return bool(withheld) and key in withheld


def _unread_head_ink(ev: Evidence, home: Any, sp: float) -> List[Dict[str, Any]]:
    """ROADMAP 2.305 r6 (`arc_claim.unread_head_ink`): the head-shaped page ink no detector box stands on, on the staff `home` (`Q.PAGE_STROKE` rows are
    GATHER's, filed per page whatever the arc flags; `staff` = [system, staff] each stroke is read against). Read once per page through the page decision's
    own declared reads (`Q.PAGE_ARC_BINDING` wants both) and memoised on the log; the decision that abstains on one names that row in its `considered`."""
    from ..adjudicate import Evidence as _Ev, REGISTRY
    log = ev.log
    if _UNREAD_MEMO["log"] is not log:
        _UNREAD_MEMO["log"] = log
        _UNREAD_MEMO["pages"] = {}
    pg = home.page
    if pg not in _UNREAD_MEMO["pages"]:
        psub = R.Subject(Kind.PAGE, pg)
        pev = _Ev(log, psub, REGISTRY[Q.PAGE_ARC_BINDING])
        strokes = []
        for r in pev.rows(Q.PAGE_STROKE, subject=psub):
            if r.value in ("blob", "vertical"):
                strokes.append(dict(r.detail or {}, kind=r.value, id=r.id))
        boxes, head_boxes, ledger_boxes = [], [], []
        withheld = _found_heads_withheld_from_arcs(ev, pg)
        for r in pev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
            b = (r.detail or {}).get("bbox_page_px")
            cls = r.value[0] if isinstance(r.value, (list, tuple)) and r.value else r.value
            if not b or len(b) != 4:
                continue
            bb = tuple(float(v) for v in b)
            st = [r.subject.system, r.subject.staff]
            if str(cls or "").lower() == "ledgerline":
                ledger_boxes.append({"box": bb, "key": r.subject.to_key(), "id": r.id, "staff": st})
            if (r.detail or {}).get("category") == "notehead":
                # r7 (Sean's r6 tile 1, Litolff p13 `13/0/10/11/3`: the tie's stop note boxed in part, refused `too_narrow`): a box ADJUDICATE refused as a note
                # did not read its ink as a note -- that ink stays unread; a box held in doubt (narrowed) is no read note either
                if not _head_read(pev, r.subject.to_key()):
                    continue
                if r.subject.to_key() in withheld:
                    continue          # ROADMAP 2.603 r3: a found head withheld from the arcs leaves its ink as it was with the switch off
                head_boxes.append((bb, st))
            if _arc_claim.reads_ink(cls):
                boxes.append(bb)
        claimed = set()
        for r in pev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
            v, dd = r.value, (r.detail or {})
            if dd.get("owner") == "head" and dd.get("members") and not any(_head_read(pev, str(m)) for m in dd["members"]):
                # r7 (Sean's r6 tile 1): 2.290's claim on a head's ink, made for boxes ADJUDICATE then refused as notes, is no reading of a note
                pass
            elif _claim_of_a_withheld_head(pev, dd, withheld):
                continue          # ROADMAP 2.603 r7: neither its strokes nor its area are claimed -- the ink stays unread, as with the switch off
            elif dd.get("page_strokes"):
                # a page-ink claim (a rest, a head's oval, a tremolo, an accidental) and an arc's or hairpin's traced ink (`page_strokes` on its ink claim)
                claimed.update(int(o[0] if isinstance(o, (list, tuple)) else o) for o in dd["page_strokes"])
            if dd.get("unit") == "area" and isinstance(v, (list, tuple)) and len(v) == 4 and all(isinstance(t, (int, float)) for t in v):
                boxes.append(tuple(float(t) for t in v))
        lines_of = {}
        for r in pev.rows(Q.STAFF_LINES, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
            if r.subject.kind is Kind.STAFF and isinstance(r.value, (list, tuple)) and len(r.value) == 5:
                lines_of[(r.subject.system, r.subject.staff)] = list(r.value)
        for lb in ledger_boxes:
            lb["lines"] = lines_of.get(tuple(lb["staff"]))
        _UNREAD_MEMO["pages"][pg] = _arc_claim.unread_head_ink(strokes, boxes, sp, claimed, head_boxes, ledger_boxes)
    return [u for u in _UNREAD_MEMO["pages"][pg] if list(u.get("staff") or ()) == [home.system, home.staff]]


def second_flag_holds_the_refusal(between: Sequence[str], between_full: Sequence[str], by: Dict[str, Dict[str, Any]], d: Dict[str, Any], side: Any) -> bool:
    """ROADMAP 2.369 r2 (a), `OMR_ARC_SECOND_IS_NOT_BETWEEN`: the flag took every "between" head for an end's second, but a head the arc does NOT pass over (it stands on the arc's
    far side, or the side is unknown) was never "a note under a slur" -- the OFF path refused that arc and the flag may not turn the refusal into a tie (Litolff tile 2, Sean:
    ledger lines). True = keep the refusal `same_pitch_heads_between`."""
    return bool(between_full) and not between and not (side in ("above", "below") and _heads_under_the_arc(between_full, by, d, side))


def _heads_under_the_arc(keys: Sequence[str], by: Dict[str, Dict[str, Any]], d: Dict[str, Any], side: str) -> bool:
    """ROADMAP 2.305 r9: every head of `keys` stands on the arc's NOTES' side of the straight line joining its two ink ends (a cup, `below`: above that line;
    a cap, `above`: below it) -- the arc is drawn over those notes. False where any stands on the far side, or the ends are not known. No number."""
    try:
        xl, yl, xr, yr = (float(d[k]) for k in ("x_left_page", "y_left_page", "x_right_page", "y_right_page"))
    except (KeyError, TypeError, ValueError):
        return False
    if xr <= xl or not keys:
        return False
    for k in keys:
        h = by.get(k)
        if h is None:
            return False
        line_y = yl + (float(h["cx"]) - xl) / (xr - xl) * (yr - yl)
        if (side == "below" and not float(h["cy"]) < line_y) or (side == "above" and not float(h["cy"]) > line_y):
            return False
    return True


def _page_arc_bind_mod():
    from .. import page_arc_bind
    return page_arc_bind


def _header_right(ev: Evidence, staff: Any) -> Optional[float]:
    """ROADMAP 2.422: the page x where the system's header ends on `staff` -- the right edge of the area its FIRST cell's header claims hold (the leading
    column, clef, key and meter, `page_arc_bind.HEADER_OWNERS`, each read on the page-wide pass at GATHER), or None where none is filed."""
    owners = _page_arc_bind_mod().HEADER_OWNERS
    right = None
    for r in ev.rows(Q.CLAIMED_AREA, subject=staff):
        v, dd = r.value, (r.detail or {})
        if dd.get("owner") in owners and dd.get("unit") == "area" and dd.get("cell") == 0 and isinstance(v, (list, tuple)) and len(v) == 4:
            try:
                x1 = float(v[2])
            except (TypeError, ValueError):
                continue
            right = x1 if right is None else max(right, x1)
    return right


_KEPT_MEMO: Dict[str, Any] = {"log": None, "pages": {}}


def _kept_by_ledger_ink(ev: Evidence, page: Optional[int]) -> frozenset:
    """ROADMAP 2.604 r2: the notehead boxes of page `page` ADJUDICATE kept by their printed ledger ink (`Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` detail
    `stem_end_ledger_ink.KEPT_DETAIL`; only with `OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK` on). Read through the page decision's declared reads."""
    from .. import stem_end_ledger_ink as _SLI
    from ..adjudicate import Evidence as _Ev, REGISTRY
    log = getattr(ev, "log", None)
    if log is None or page is None or not _SLI.enabled():
        return frozenset()
    if _KEPT_MEMO["log"] is not log:
        _KEPT_MEMO["log"], _KEPT_MEMO["pages"] = log, {}
    if page in _KEPT_MEMO["pages"]:
        return _KEPT_MEMO["pages"][page]
    psub = R.Subject(Kind.PAGE, page)
    pev = _Ev(log, psub, REGISTRY[Q.PAGE_ARC_BINDING])
    out = set()
    for r in pev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
        if (r.detail or {}).get("source") not in _SLI.SOURCES:
            continue
        v = pev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
        if v is not None and _SLI.KEPT_DETAIL in (v.detail or {}):
            out.add(r.subject.to_key())
    _KEPT_MEMO["pages"][page] = frozenset(out)
    return _KEPT_MEMO["pages"][page]


def _ink_second_mates(ev: Evidence, ends: Sequence[str], pool: Sequence[Dict[str, Any]]) -> FrozenSet[str]:
    """ROADMAP 2.625: of `pool` (the binder's head dicts), the boxes of the same one-stem second as either end (`Q.HALF_NOTE_HEAD_PLACE`
    decided with `second_on_one_stem`, the unit GATHER's walk read along the stem's ink); the ends themselves excepted. Empty with the switch off.
    r2: also every box of the end's own bar that holds the INK centre of exactly one of the unit's two heads as the walk read them
    (`second_on_one_stem.boxes_on_its_heads`) -- a head boxed again outside the walk's unit (full-size p9 Horn 294: the second's D5 boxed once
    half and twice whole, the two whole boxes counted as notes the 293 -> 294 E5 tie passes, so it was written a slur and his tie was lost)."""
    def verdict(k):
        v = ev.verdict(Q.HALF_NOTE_HEAD_PLACE, subject=R.Subject.from_key(k))
        u = _second_on_one_stem.unit_of(v.outcome, v.reason, v.detail) if v is not None else None
        return (u[0], (v.detail or {}).get("second_heads_ink") or []) if u is not None else None
    def bar(k):
        return tuple(str(k).split("/")[1:5])
    units = {}
    for k in ends:
        got = verdict(k) if k else None
        if got is not None:
            units.setdefault(got[0], (bar(k), got[1]))
    if not units:
        return frozenset()
    out = set()
    for h in pool:
        k = h["key"]
        if k in ends:
            continue
        got = verdict(k)
        if got is not None and got[0] in units:
            out.add(k)
            continue
        for uid, (b_, ink) in units.items():
            if bar(k) == b_ and _second_on_one_stem.boxes_on_its_heads(
                    ink, {k: (h["cx"] - h["w"] / 2.0, h["cy"] - h["h"] / 2.0, h["cx"] + h["w"] / 2.0, h["cy"] + h["h"] / 2.0)}):
                out.add(k)
                break
    return frozenset(out)


def _tall_box_ends_to_their_heads(ev: Evidence, b: Dict[str, Any], heads: List[Dict[str, Any]], rows: Dict[str, Any], sp: float, usable: Any) -> None:
    """ROADMAP 2.626 round 3 (`OMR_ARC_END_ON_A_TALL_BOX_TAKES_ITS_HEAD`, LANDED ON 2026-12-24, default ON; the rule and its nevers: `arc_claim.head_for_a_tall_box_end`). Each
    bound end of `b` on a notehead box too tall to be one head is moved to the one head-sized box of the same page head (2.290 `Q.MARK_GROUP`
    page_head) on this staff; the moved end keeps the box it was bound to as `from_tall_box`. Reads the record only; changes nothing else of `b`."""
    from .. import head_ink as _HIt          # the least a head-sized box measures, never restated
    by_key = {h["key"]: h for h in heads if "key" in h}
    if not by_key:
        return
    max_h = TALL_BOX_HEAD_HEIGHTS * sum(float(h["h"]) for h in by_key.values()) / len(by_key)          # the binder's own "taller than a head" (`tall`)
    for side_ in ("left", "right"):
        k = b.get(side_, {}).get("head")
        if not k or k not in rows:
            continue
        mg = ev.rows(Q.MARK_GROUP, subject=rows[k].subject)
        md = (mg[-1].detail or {}) if mg else {}
        if md.get("identity") != "page_head":
            continue
        to = _arc_claim.head_for_a_tall_box_end(k, by_key, [str(m) for m in md.get("members") or ()], usable, max_h, float(_HIt.MIN_SPACES) * sp)
        if to is not None:
            b[side_] = dict(b[side_], head=to, from_tall_box=k)


def _page_binding(ev: Evidence, arc: Any, page_run: Any = None) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.223 (`OMR_ARC_BIND_PAGEWIDE`): the CURVE this arc box is a piece of, bound at both ends to notes AFTER the heads are read,
    and the kind Sean's tie rule makes of the two bound heads. None where GATHER traced no curve through this box (the OFF path stands).

    The binding itself is `arc_claim.bind_curve` (pure; its block says why each window is GATHER's). Here: the heads of the arc's OWNER
    staff in the system (`Q.GLYPH_BOX` notehead rows), usable only where ADJUDICATE left them a notehead of that staff (not refused, not a
    copy `glyph_owner` relocated), and Sean's rule on the bound pair:

      different staff step (geometry AND step agree)       -> slur   (`page_binding_different_pitch`)
      one step, nothing between, accidental unchanged      -> tie    (`page_binding_same_pitch_adjacent`)
      ... a printed accidental on the stop that says what the start's says (ROADMAP 2.344) -> tie (`page_binding_same_pitch_restated`); one that says another thing -> slur
      one step with heads between, an accidental printed or unread, a step unread or the two witnesses disagreeing,
      an end unbound or at the system's edge               -> no kind here (`kind` None, `why` says which); the consumer keeps its OFF path.

    ⚠️ CONVENTION ASSUMED (not yet asked of Sean): ACROSS A BARLINE the far head of a tie never restates the accidental, so a printed
    accidental on the START head and none on the STOP head is "unchanged" (the OFF reading, `_two_note_reading`, required none on both).
    WHAT WOULD FALSIFY IT: a same-step arc across a barline Sean reads as a slur to the natural note.

    ROADMAP 2.274 step 2: `page_run` = `(d, home, curve_key, curve_id, binder)` binds a PAGE-INK run (`adjudicate_page_arc_binding`) by this very body -- `d` is the run as a curve
    detail (`space_page_px`, `trace`, the four end coordinates), `home` the staff, `binder(heads, sp, usable, end_pitch, alt)` the ends' rule; `arc` is then None and the
    detector's class (read only by the 2.252 r2 tie rule below) is not an input. With `page_run` None this is the function it was."""
    if page_run is not None:
        d, home, curve_key, curve_id, binder = page_run
        arc_class = ""
    else:
        sysarc = _system_arc_row(ev)
        if sysarc is None:
            return None
        staff_of_arc = ev.subject.at(Kind.STAFF)
        d = sysarc.detail or {}
        owner = ev.verdict(Q.ARC_OWNER, subject=ev.subject)          # (the same read as before; `subject=` says its reach, which is the arc's own glyph)
        home = (owner.value if owner is not None and isinstance(owner.value, str) and owner.value
                else ev.subject.at(Kind.STAFF).to_key())

        def binder(heads_: List[Dict[str, Any]], sp_: float, usable_: Any, end_pitch_: bool, alt_: Any, unread: Any = None) -> Dict[str, Any]:
            closest_sides, closest_why, closest_others = (_closest_sides(ev, sysarc, d, sp_, staff_of_arc)
                                                          if (_arc_claim.closest_head_enabled() or _arc_claim.rule_enabled()) else (None, {}, None))
            b_ = _arc_claim.bind_curve(d, heads_, sp_, usable_, by_height=end_pitch_, alt_ends=alt_, closest_sides=closest_sides, other_ends=closest_others,
                                       unread=unread)
            if closest_why:
                b_["closest_refused"] = closest_why
            return b_
        arc_class = str(getattr(arc, "value", ""))
        curve_key, curve_id = sysarc.subject.to_key(), sysarc.id
    sp = float(d.get("space_page_px") or 0.0)
    staff = R.Subject.from_key(home)
    rows: Dict[str, Any] = {}
    heads: List[Dict[str, Any]] = []
    stems: List[Tuple[float, float, float, float]] = []
    withheld = _found_heads_withheld_from_arcs(ev, staff.page)          # ROADMAP 2.603 r3: a found head a second from its read stem mate is no arc end
    for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
        cat = (row.detail or {}).get("category")
        if cat == "stem":
            sb = row.detail.get("bbox_page_px")
            if sb and len(sb) == 4:
                stems.append(tuple(float(v) for v in sb))
            continue
        if cat != "notehead":
            continue
        if withheld and row.subject.to_key() in withheld:
            continue
        b = row.detail.get("bbox_page_px")
        if not b or len(b) != 4:
            continue
        x0, y0, x1, y1 = (float(v) for v in b)
        if x1 <= x0 or y1 <= y0:
            continue
        key = row.subject.to_key()
        if key in rows:
            continue
        rows[key] = row
        heads.append({"key": key, "cx": (x0 + x1) / 2.0, "cy": (y0 + y1) / 2.0, "w": x1 - x0, "h": y1 - y0,
                      "cell": row.subject.cell or 0})
    memo: Dict[str, bool] = {}

    def usable(key: str) -> bool:
        if key not in memo:
            row = rows[key]
            own = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
            memo[key] = not (own is not None and _is_relocated_copy(row.subject, own.value)) and _head_usable(ev, key)
            if memo[key] and _arc_claim.rule_enabled():
                memo[key] = _head_read(ev, key)          # r7: a head held in doubt is no note an arc ends at (rule 8)
        return memo[key]

    folded: Dict[str, Dict[str, Any]] = {}
    if page_run is not None:
        # ROADMAP 2.305 (job 2; the page pass only, so the 2.223 detector-curve path is unchanged): an end attaches to a KNOWN HEAD, and since 2.290 a head is the
        # page head (`Q.MARK_GROUP` identity page_head), not a detector box: two boxes of one head are never two chord members, a head "between" or two heads
        # (`head_id`, read by `page_arc_bind.closest_binder`), and an end on such a head names the box the file writes for it. Measured on the merged tree (2.305
        # step 0, Litolff p5/8/13/15): 69 of 174 written runs and 47 of 120 abstained ones had an end or a candidate on a head boxed twice.
        folded = _page_head_groups(ev, heads, rows, usable)

    # ⚠️ AN ARC IS DRAWN TO A STEM, NOT TO A NOTEHEAD (`benchmarks/omr-arc-recovery-2026-09/FINDINGS.md` s6): a slur over stemmed notes
    # ends at the stem's free end, 2-3 spaces from the head, outside the head window. Each detector STEM box (a GATHER row) joined to
    # heads adds its free end as a candidate position FOR THE HEAD AT THAT END (the extreme head on the tip's side -- the 2.75 rule).
    # The CV stems (`Q.STEM`, GATHER, filed per CELL in its canonical frame -- the detector boxes few stems: 16 on Brahms p0) are put
    # in page pixels with a head of the same cell as the ruler (its canonical and page boxes), `export._stem_probes`' method.
    rulers: Dict[int, Tuple[Tuple[float, ...], Tuple[float, ...]]] = {}
    for key, row in rows.items():
        v = row.value
        ci = row.subject.cell or 0
        if ci in rulers or not isinstance(v, (list, tuple)) or len(v) < 5 or float(v[3]) <= 0:
            continue
        rulers[ci] = (tuple(float(x) for x in v[1:5]), tuple(float(x) for x in row.detail["bbox_page_px"]))
    for srow in ev.rows(Q.STEM, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
        sv = srow.value
        ru = rulers.get(srow.subject.cell or 0)
        if ru is None or not isinstance(sv, (list, tuple)) or len(sv) < 4:
            continue
        (cx, cy, cw, _ch), (px0, py0, px1, _py1) = ru
        k = (px1 - px0) / cw
        sx, sy, sw, sh = (float(x) for x in sv[:4])
        stems.append((px0 + (sx - cx) * k, py0 + (sy - cy) * k, px0 + (sx + sw - cx) * k, py0 + (sy + sh - cy) * k))
    # ROADMAP 2.260b r3 (OMR_PAGE_CLAIMS): a tip more than a stem length from its head names no head (`arc_claim.TIP_MAX_SPACES`)
    tips = _arc_claim.stem_tips(heads, stems, sp if _arc_claim.page_claims_enabled() else 0.0)
    far_tip_heads = {t["key"] for t in tips if t.get("far")}
    end_pitch = _arc_claim.end_pitch_enabled()          # ROADMAP 2.250 (OMR_BIND_END_PITCH, default ON)
    if end_pitch and heads:
        # a box taller than a head is two heads fused (the two-note rule's `half`): marked so the end binder stands it at a head-sized end
        # and the step below stays unread -- the SAME bound the extent reader uses (`TALL_BOX_HEAD_HEIGHTS`), no new number
        mean_h = sum(h["h"] for h in heads) / len(heads)
        for h in heads:
            h["hh"] = mean_h
            h["tall"] = h["h"] > TALL_BOX_HEAD_HEIGHTS * mean_h
    alt = None
    if _arc_claim.page_claims_enabled() and d.get("stroke_left_page") and d.get("stroke_right_page"):
        alt = {"left": d["stroke_left_page"], "right": d["stroke_right_page"]}
    if _arc_claim.rule_enabled():
        # ROADMAP 2.305 r6 (`arc_claim._bind_end_by_rule`): the ends rule measures each head at its INK (2.290's page head, where it found head ink), and
        # guards the end with the unread head ink of this staff; the binder then binds the closest note, with no reach window
        for h in heads:
            mg = ev.rows(Q.MARK_GROUP, subject=rows[h["key"]].subject)
            md = (mg[-1].detail or {}) if mg else {}
            ic = md.get("ink_centre")
            if md.get("identity") == "page_head" and ic and len(ic) == 2 and float(md.get("head_ink_px") or 0) > 0:
                h["ink_cx"], h["ink_cy"] = float(ic[0]), float(ic[1])
        unread = list(_unread_head_ink(ev, staff, sp))
        if page_run is not None and _page_arc_bind_mod().piece_at_system_edge_enabled():
            # ROADMAP 2.422 (CLAUDE s4, "Only a clef stands before the key accidentals"): note-like ink nobody read inside the system's header -- the
            # clef, key and meter its first cell claims -- is no note (Brahms p5 Flute: the top of the treble clef above the staff, outside the clef's
            # own claimed box). Marked, never dropped: only the 2.422 piece-at-the-edge test reads the mark (`page_arc_bind.nothing_beyond`)
            hdr = _header_right(ev, staff)
            if hdr is not None:
                unread = [dict(u, header=True) if float(u["cx"]) <= hdr else u for u in unread]
        # r7: a head ADJUDICATE held in doubt (narrowed) is no candidate, but it is still note-like ink at the end -- "cannot tell" where it stands as near as the
        # closest read note (Sean's r6 tile 2: his stop note `13/0/3/14/7` narrowed `stem_end_ink_only`; tile 5: a box on the key signature narrowed by its claim)
        for h in heads:
            hv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=rows[h["key"]].subject)
            if hv is not None and hv.outcome is Outcome.NARROWED and not _head_read(ev, h["key"]):          # (r10: a word's claim leaves the note read)
                unread.append({"id": hv.id, "ordinal": "narrowed:" + h["key"], "cx": h["cx"], "cy": h["cy"], "w": h["w"], "h": h["h"],
                               "staff": [staff.system, staff.staff]})
        # "never to a note on another staff": the neighbouring staves' notes of the system, for the guard only (never candidates)
        for nb in (staff.staff - 1, staff.staff + 1) if staff.staff is not None else ():
            if nb < 0:
                continue
            nsub = R.Subject(Kind.STAFF, staff.page, staff.system, nb)
            for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=nsub):
                if (row.detail or {}).get("category") != "notehead":
                    continue
                nbx = row.detail.get("bbox_page_px")
                if not nbx or len(nbx) != 4 or not _head_usable(ev, row.subject.to_key()):
                    continue
                if _withheld_from_the_staff_beside(row.subject.to_key(), withheld):
                    continue          # ROADMAP 2.603 r7: as with the switch off
                nov = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
                if nov is not None and nov.value == home:
                    continue          # a box of the neighbour's cell that ADJUDICATE gave to THIS staff is this staff's note
                x0, y0, x1, y1 = (float(v) for v in nbx)
                unread.append({"key": row.subject.to_key(), "cx": (x0 + x1) / 2.0, "cy": (y0 + y1) / 2.0, "w": x1 - x0, "h": y1 - y0,
                               "other_staff": True})
        b = binder(heads + tips, sp, usable, end_pitch, alt, unread)
        for side_ in ("left", "right"):
            if b[side_].get("unbound") == _arc_claim.UNREAD_INK_AT_END and b[side_].get("unread_row"):
                ev.considered_from_another_frame([b[side_]["unread_row"]])
    else:
        b = binder(heads + tips, sp, usable, end_pitch, alt)
    b.update(curve=curve_key, home=home, kind=None, sysarc_id=curve_id)
    for side_ in ("left", "right"):
        if b[side_].get("via_stem_tip"):
            b.setdefault("stem_tip_ends", []).append(side_)
    pieces = list(d.get("pieces") or ())
    if len(pieces) > 1:
        # ⚠️ A JOINED CURVE IS ONLY AS GOOD AS ITS JOIN. 2.166 joins a box cut at a barline to its continuation -- and also, where two
        # printed arcs meet end to start at one note (slur, tie, slur along Brahms p0 staff 12, bars 0-4: four ties bound as one slur
        # in the first build), boxes that were each a WHOLE arc. A curve with a junction that is not a barline's cut is not trusted as
        # ONE arc: no binding for any of its pieces (the OFF path decides each), recorded.
        bad = _joins_not_at_a_barline(ev, pieces, sp, d.get("joins") if _arc_claim.one_curve_enabled() else None,
                                       d.get("piece_strokes") if _arc_claim.page_claims_enabled() else None)
        if bad:
            b["why"] = "joined_not_at_a_barline"
            b["junctions"] = bad
            return b
    if _arc_claim.tall_box_end_enabled():
        _tall_box_ends_to_their_heads(ev, b, heads, rows, sp, usable)
    lk, rk = b["left"].get("head"), b["right"].get("head")
    if lk is None or rk is None:
        b["why"] = ("system_edge" if b["left"].get("edge") or b["right"].get("edge") else "end_unbound")
        return b
    between_pool = heads
    if folded and (lk in folded or rk in folded):
        # ROADMAP 2.305: an end on a head boxed more than once (`_page_head_groups`). The same head at both ends is one head, not two notes; its other boxes are
        # never heads "between". The step is still read off the box the end bound (r1 measured naming the box the file writes instead: Litolff p5 run 89, a
        # printed tie, became a slur -- the written box's pitch is the head's own unsure reading, not a second witness).
        b["page_head_ends"] = {s_: folded[k_]["members"] for s_, k_ in (("left", lk), ("right", rk)) if k_ in folded}
        if lk in folded and rk in folded and folded[lk]["head"] == folded[rk]["head"]:
            b["left"] = b["right"] = {"unbound": "one_head_both_ends", "candidates": [lk, rk], "margin_spaces": None}
            b["why"] = "end_unbound"
            return b
        mine =set((folded.get(lk) or {}).get("members") or ()) | set((folded.get(rk) or {}).get("members") or ())
        between_pool = [h for h in heads if h["key"] not in mine or h["key"] in (lk, rk)]
    by = {h["key"]: h for h in heads}
    hl, hr = by[lk], by[rk]
    between = _arc_claim.heads_between(hl, hr, between_pool, usable)
    # ROADMAP 2.369 r2 (a): `OMR_ARC_SECOND_IS_NOT_BETWEEN` only turns "a slur over notes" into the tie it is; a refusal never becomes a write by it (Litolff tile 2, Sean: ledger lines)
    between_full = _arc_claim.heads_between(hl, hr, between_pool, usable, seconds=False) if _arc_claim.second_not_between_enabled() else between
    if (between or between_full) and _second_on_one_stem.enabled() and Q.HALF_NOTE_HEAD_PLACE in ev._spec.wants:
        # ROADMAP 2.625 (`OMR_SECOND_ON_ONE_STEM_SOUNDS_TOGETHER`, LANDED ON 2026-12-23, default ON): the other head of an end's second, found along ONE stem's ink on
        # the other side of it, sounds WITH that end (one chord at the stem: Sean 2026-10-26) -- it is never a note the arc passes, whatever
        # its box's centre (2.369 r2's box test misses a head boxed a place off or twice: full-size p2 Horns 49 D5 -> 50 D5, his tie)
        mates = _ink_second_mates(ev, (lk, rk), heads)
        if mates:
            n0 = len(between) + len(between_full)
            between = [k for k in between if k not in mates]
            between_full = [k for k in between_full if k not in mates]
            if len(between) + len(between_full) != n0:
                b["ink_second_not_between"] = sorted(mates)
    if _page_arc_bind_mod().other_voice_not_between_enabled() and (between or between_full):
        # ROADMAP 2.465 (`OMR_ARC_OTHER_VOICE_IS_NOT_BETWEEN`): the other voice's head is not a note the arc passes (page-facts, Sean 2026-12-12)
        _dirs = _page_arc_bind_mod().stem_directions([h for h in heads if not h.get("tip")], stems)
        between = _page_arc_bind_mod().drop_other_voice(between, lk, rk, b.get("side"), _dirs, by, d, sp)
        between_full = _page_arc_bind_mod().drop_other_voice(between_full, lk, rk, b.get("side"), _dirs, by, d, sp)
    cya, cyb = hl["cy"], hr["cy"]
    ea = eb = None
    if end_pitch:
        # ROADMAP 2.250: read the end note's step the way the two-note rule does (the head EXTENT where the box is a piece or a tall
        # union), not the box centre -- the value existed (`_head_extent`) and this binder never read it. The same extent centre
        # stands in for the box centre in the "one position" test, as `_two_note_reading._with_extent` does.
        tuples = [(rows[h["key"]], h["cell"], h["cx"], h["cy"], h["w"], h["h"]) for h in heads]
        avg_h = sum(t[5] for t in tuples) / len(tuples)
        used = lambda row: usable(row.subject.to_key())         # noqa: E731
        ea = _head_extent(ev, tuples, used, avg_h, next(t for t in tuples if t[0].subject.to_key() == lk))
        eb = _head_extent(ev, tuples, used, avg_h, next(t for t in tuples if t[0].subject.to_key() == rk))
        sa, src_a = _step_with_extent(ev, rows[lk], ea)
        sb, src_b = _step_with_extent(ev, rows[rk], eb)
        # a FUSED box (an arc end beyond a box taller than a head) has no step at its centre -- the two-note rule leaves it unread (`half`); here
        # the head is read at the head-sized END the arc stands at, in the bar's own half-steps (`_tall_end_step`), or stays unread
        if b["left"].get("tall"):
            sa, src_a = _tall_end_step(ev, rows[lk], hl["cy"], hl["h"], b["left"]["end_y"])
            cya = b["left"]["end_y"]
        if b["right"].get("tall"):
            sb, src_b = _tall_end_step(ev, rows[rk], hr["cy"], hr["h"], b["right"]["end_y"])
            cyb = b["right"]["end_y"]
        if ea is not None:
            cya = ea["yc"]
            b["start_extent"] = {k: v for k, v in ea.items() if k != "yc"}
        if eb is not None:
            cyb = eb["yc"]
            b["stop_extent"] = {k: v for k, v in eb.items() if k != "yc"}
    else:
        sa, src_a = _head_step(ev, rows[lk])
        sb, src_b = _head_step(ev, rows[rk])
    if _ink_place_on():
        from .. import head_place_ink as _hpi_end
        if _hpi_end.ARC_ENDS_FROM_INK_PLACE:
            # ROADMAP 2.593 r14: an end whose note's place was read from its own ink is at that place (the place the note is written at),
            # not at its box's extent, tall end or centre; an end whose place was not read from ink is as before
            box_steps = (sa, sb)
            ia, ib = _ink_end_step(ev, rows[lk]), _ink_end_step(ev, rows[rk])
            # ROADMAP 2.614 r6 (only with its switch): a half-note head whose place was read along its stem is WRITTEN at that place (`restate_pitch`);
            # the arc is asked of the place the file holds, never of another reader's (full-size p2 Horns 67-68: G4 written, A4 asked)
            if src_a == "half_note_head_ink":
                ia = None
            if src_b == "half_note_head_ink":
                ib = None
            if ia is not None:
                sa, src_a = ia, _hpi_end.ARC_END_INK_SOURCE
            if ib is not None:
                sb, src_b = ib, _hpi_end.ARC_END_INK_SOURCE
            if (sa, sb) != box_steps:
                b["end_steps_box"] = list(box_steps)
            _hpi_end.note_arc_end_steps(b, box_steps, (sa, sb), (lk, rk))
    from ..arcs_system import SAME_POSITION_SPACES
    from .. import page_arc_bind as PB
    # ROADMAP 2.260b r3 (OMR_PAGE_CLAIMS; Sean 2026-11-03, page-facts s1: *same pitch is read from POSITION*): where a step is unread, the two
    # heads' positions are compared as each was MEASURED AGAINST ITS OWN BAR'S STAFF (`Q.NOTEHEAD_STAFF_POSITION`, the cell's frame: local
    # to the head's x, tilt and all), never as two box centres in page pixels -- a box drawn tall or short moves its centre by half a space
    # (Brahms p0 staff 5, bars 1-2: boxes 0.57 sp apart, positions 10.09 and 10.10, a tie written as a slur). Fused ends and extents keep their own measure.
    local_dy = None
    if _arc_claim.page_claims_enabled() and ea is None and eb is None and not b["left"].get("tall") and not b["right"].get("tall"):
        pa_, pb_ = _local_position(ev, rows[lk]), _local_position(ev, rows[rk])
        if pa_ is not None and pb_ is not None:
            local_dy = abs(pa_ - pb_) / 2.0          # half-steps -> spaces
            b["local_dy_spaces"] = round(local_dy, 3)

    def _relation(sa_, sb_, ya, yb, sra, srb):
        dy_ = abs(ya - yb) / sp
        near_ = dy_ <= SAME_POSITION_SPACES
        if end_pitch and sa_ is not None and sb_ is not None and "geometry_tall_end" in (sra, srb):
            # a fused box's head-sized END is a box edge, not the head's centre: its `dy` is good to a few pixels, not to 0.25 sp, so the
            # two STEPS are the witness here (the box-grain position cannot contradict a half-step it was used to compute)
            near_ = sa_ == sb_
        if sa_ is not None and sb_ is not None and ("ink_place" in (sra, srb) or "half_note_head_ink" in (sra, srb)) and sa_ == sb_:
            # ROADMAP 2.593 r14: two notes whose ink places are the same are at one place, however far apart their boxes' centres sit; where
            # the ink places differ and the notes still sit at one height it stays a contradiction (no kind) -- the ink never makes a slur alone.
            # ROADMAP 2.614 r7 (only with `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`): a place read along its stem is a place read from the ink too
            # (pocket p4 Clarinet 84-85, his D5 tie: both ends read at one place, their boxes' centres 0.74 space apart)
            near_ = True
        if sa_ is None or sb_ is None:
            # ⚠️ A STEP UNREAD (a far head whose ledgers the reader could not count) is not a POSITION unread: whether two heads of ONE
            # staff sit at one position is read off their boxes, which is what `adjudicate_tie_pair` has always paired on (page-facts s1:
            # the empty interval between one position and two is 0.168 vs 0.435 spaces). Inside the interval it stays unread.
            if local_dy is not None:
                return (("same" if local_dy <= SAME_POSITION_SPACES else "different" if local_dy >= BIND_DIFFERENT_POSITION_SPACES
                         else "unread"), "positions_local", local_dy)
            return ("same" if near_ else "different" if dy_ >= BIND_DIFFERENT_POSITION_SPACES else "unread"), "boxes_only", dy_
        if sa_ == sb_:
            if not near_ and PB.equal_steps_one_position_enabled() and PB.equal_steps_one_position(sa_, sb_, dy_, local_dy, BIND_DIFFERENT_POSITION_SPACES):
                # ROADMAP 2.460 (`OMR_ARC_EQUAL_STEPS_ONE_POSITION`): one step at both ends, the positions not shown to be two -- one note (the interval between 0.25 and
                # 0.435 sp is not a contradiction of an equal step, it is a position that does not say)
                return "same", "equal_steps_positions_not_two", dy_
            return ("same" if near_ else "conflict"), None, dy_
        return ("different" if not near_ else "conflict"), None, dy_

    relation, rsrc, dy = _relation(sa, sb, cya, cyb, src_a, src_b)
    if page_run is not None and sa is not None and sb is not None and abs(sa - sb) <= 1 and "ledger" not in (src_a, src_b) \
            and not b["left"].get("tall") and not b["right"].get("tall"):
        # ROADMAP 2.305 r2 (page-facts s1, Sean 2026-11-03: same pitch is read from POSITION, measured against each head's own bar; the empty interval between
        # one position (<= 0.168 sp) and two (>= 0.435 sp)). The page pass compares the two heads' LOCAL positions, not their box/extent centres:
        #   * one step, local positions within `SAME_POSITION_SPACES` -> the same position, whatever the boxes say (Litolff p8 m69-70: the unison's twin box
        #     drawn half a space high made `step_conflict`; positions 0.00 and 0.08);
        #   * two steps read, local positions LESS than `BIND_DIFFERENT_POSITION_SPACES` apart -> the heads are not shown to be at two positions: the kind is
        #     NOT read (Sean's 2.305 r1 tiles 9 and 11, two ties written as slurs: positions 7.50 / 6.82 and 4.76 / 3.96, one end's position misread upstream).
        #     The binder does not move a pitch to make a tie (that is the position reader's fault, reported); it refuses the slur.
        pa_l, pb_l = _local_position(ev, rows[lk]), _local_position(ev, rows[rk])
        if pa_l is not None and pb_l is not None:
            ldy = abs(pa_l - pb_l) / 2.0
            b["local_positions"] = [round(pa_l, 2), round(pb_l, 2)]
            if sa == sb and ldy <= SAME_POSITION_SPACES:
                relation, rsrc = "same", "positions_local"
            elif sa != sb and ldy < BIND_DIFFERENT_POSITION_SPACES:
                relation, rsrc = "between", "positions_local"
    if rsrc:
        b["relation_source"] = rsrc
    if relation == "different" and rsrc in ("positions_local", "boxes_only"):
        # ROADMAP 2.604 r2 (Litolff p2 Flutes 44-45: his tie E flat to E flat written as a slur): a head kept by its printed ledger ink has its STEP unread
        # (the ledger-box reader abstained), and its position is its box's. Page-facts (Sean 2026-11-03): two heads at one position are one note whether or not a ledger count was read;
        # an unread pitch is DOUBT where the positions differ, never evidence of a different pitch. So positions that differ at a kept head whose step is
        # unread leave the kind unread (marked, as with the switch off), never a slur; positions that agree still make the tie.
        from .. import stem_end_ledger_ink as _SLI_k
        r_ = _SLI_k.arc_relation_at_kept_head(relation, rsrc, (lk, sa), (rk, sb), _kept_by_ledger_ink(ev, staff.page))
        if r_ != relation:
            relation, b["relation_source"], b["positions_relation"] = r_, _SLI_k.KEPT_HEAD_POSITIONS_DIFFER, "different"
    lone = [s_ for s_ in ("left", "right") if b[s_].get("tall_lone")]
    if end_pitch and lone:
        # ROADMAP 2.250 round 2: a LONE tall box (no second box in its column) may be one head (its centre is the head: the plain reading
        # above) or a fused chord (the head at the end the arc stands at). Where the two readings give the SAME relation it stands. Where
        # they disagree the end cannot tell which member (rule 8): the plain reading's TIE stays (a tie claim rests on the box reading,
        # as before 2.250), anything else is no kind. Sean's round-1 tiles: 3 such ties (p9-10) read right on the plain reading and
        # wrong on the end reading; 3 slurs the plain reading wrote were ties (p2) -- both are this case.
        sa2, sb2, src2a, src2b, ya2, yb2 = sa, sb, src_a, src_b, cya, cyb
        if "left" in lone:
            sa2, src2a = _tall_end_step(ev, rows[lk], hl["cy"], hl["h"], b["left"]["end_y"])
            ya2 = b["left"]["end_y"]
        if "right" in lone:
            sb2, src2b = _tall_end_step(ev, rows[rk], hr["cy"], hr["h"], b["right"]["end_y"])
            yb2 = b["right"]["end_y"]
        alt, _asrc, _ady = _relation(sa2, sb2, ya2, yb2, src2a, src2b)
        b["tall_lone_readings"] = {"plain": relation, "at_the_end": alt, "end_steps": [sa2, sb2]}
        if alt != relation and relation != "same":
            relation, b["relation_source"] = "unread", "tall_lone_readings_disagree"
    # ROADMAP 2.593 r5: an end whose place is GUESSED (its ink allowed several steps) decides nothing its other candidates would not decide too:
    # the relation must hold under every candidate, else the kind is unread and the ends are marked (never a tie broken or a slur written from a
    # first guess). Whether a tie may choose the guessed head's step is the owner's open question (2.586/2.591): only counted here.
    g_rel, g_settle = _relation_over_guesses(lambda x, y: _relation(x, y, cya, cyb, src_a, src_b)[0],
                                             _guessed_steps(ev, rows[lk]), _guessed_steps(ev, rows[rk]), sa, sb)
    follows_guess = None
    if g_rel is not None:
        b["guessed_end"] = True
        if g_settle is not None:
            b["tie_same_pitch_would_settle"] = g_settle
        if g_rel != relation:
            b["first_guess_relation"] = relation
            from .. import head_place_ink as _hpi
            if _hpi.arc_follows_guess_enabled() and relation in ("same", "different"):
                # ROADMAP 2.593 r7 (`OMR_ARC_KIND_FOLLOWS_GUESSED_HEAD`, ON since 2026-12-19): the kind the WRITTEN (first-candidate, blue) pitch implies is read by
                # the rules below, as a guess that follows a guess (written blue, `kind_follows_guessed_head`); where the rules give no kind it is unread (r5)
                follows_guess = g_rel
            else:
                relation, b["relation_source"] = g_rel, "head_place_guessed"
    far_tie = None
    if relation == "conflict" and _far_tie.enabled():
        # ROADMAP 2.651 (`OMR_FAR_TIE_ACROSS_BARLINE_BY_LEDGER_COUNT`, LANDED ON 2026-12-24; page-facts s3, Sean 2026-10-27: a far head is placed by its ledger lines
        # only): two notes beyond the staff joined by an arc across the barline stand at one line or space when counting each note's own ledger lines puts
        # them there; the boxes' heights never overrule that count. NEVER inside one bar, never where the two counts differ, never a count found at the box
        # (`far_tie_by_ledger_count.judge`). The binder then binds as it does for agreeing places.
        def _pv(k_):
            v_ = ev.verdict(Q.NOTEHEAD_POSITION, subject=rows[k_].subject)
            return None if v_ is None else dict(outcome=v_.outcome, value=v_.value, reason=v_.reason, detail=v_.detail)
        far_tie, _ft_why = _far_tie.judge(sa, sb, src_a, src_b, _pv(lk), _pv(rk), hl["cell"], hr["cell"],
                                          tall=bool(b["left"].get("tall") or b["right"].get("tall") or lone), guessed=g_rel is not None)
        if far_tie is not None:
            relation, rsrc = "same", _ft_why
            b["relation_source"], b["far_tie_by_ledger_count"] = _ft_why, far_tie
        else:
            b["far_tie_by_ledger_count_refused"] = _ft_why
    contested = None
    if relation == "conflict" and sa is not None and sb is not None and abs(sa - sb) == 1:
        from .. import head_hole_position as _hhp
        if _hhp.r6_enabled():
            # ROADMAP 2.252 r6 (rides `OMR_HEAD_HOLE_POSITION`, default ON): the two ends stand at ONE height but read two adjacent
            # steps, and exactly one end's OWN readings disagree (its single hole stands at the other end's step; Sean's r5 tile 3:
            # `11/1/1/0/8` box on the top line, hole 0.59, tied to a head whose hole reads the top space). Which head is wrong is not
            # read here and the tie is not a witness (never move a head to match its partner): the arc is written as NEITHER kind and
            # the contested end is named -- no slur by the detector's class where our own reading says one position.
            contested = one_end_contested(lk, rk, sa, sb, _position_detail(ev, rows[lk]), _position_detail(ev, rows[rk]))
    b.update(start=lk, stop=rk, start_step=sa, stop_step=sb, start_step_source=src_a, stop_step_source=src_b,
             dy_spaces=round(dy, 3), relation=relation, between=len(between), head_ids=[rows[lk].id, rows[rk].id],
             crosses_barline=hl["cell"] != hr["cell"])
    if _arc_claim.rule_enabled() and between:
        b["between_heads"] = list(between[:6])          # ROADMAP 2.305 r6 (job 2): which heads stand between, for the cause of `same_pitch_heads_between`
    if contested is not None:
        b.update(why="step_conflict_one_end_contested", contested_end=contested)
    elif relation == "different" and tie_arc_side_enabled() and arc_class == "tie" and b.get("stem_tip_ends"):
        # ROADMAP 2.252 r2 (flag `OMR_TIE_PAIR_ARC_SIDE`): a TIE is drawn head to head; only a slur ends at a stem's free end (2.75). A box
        # the detector called a tie, made a SLUR only by an end that reached a head through a stem tip, has its own head unread there
        # (Sean's 2.252 tile 2: the lower note before the dyad is not boxed; the end bound to the UPPER note's stem wrote a slur where he
        # reads a tie). No kind: the evidence for "different" is an end a tie does not use. (Same-pitch bindings through a tip stand:
        # tile 5's lower tie binds its stop head that way and is right.)
        b["why"] = "tie_box_end_only_at_a_stem_tip"
    elif relation == "different" and any(b[s_].get("via_stem_tip") and b[s_].get("head") in far_tip_heads for s_ in ("left", "right")):
        # ROADMAP 2.260b r3: an end bound through a stem tip a stem length and more from its head stands over a head the detector never boxed
        # (tiles 2, 9): the other chord member's position says nothing about THIS arc's end. No kind; the OFF path decides.
        b["why"] = "far_stem_tip_end"
    elif relation == "different":
        b.update(kind="slur", rule="page_binding_different_pitch")
    elif relation != "same":
        b["why"] = "step_" + relation
    elif between and _arc_claim.rule_enabled() and b.get("side") in ("above", "below") and _heads_under_the_arc(between, by, d, b["side"]):
        # ROADMAP 2.305 r9 (page-facts, Sean 2026-10-29: "a tie only ever happens between 2 adjacent notes of the same pitch ... spanning multiple notes is
        # always slur"; his P179 / P254, Brahms p0: one slur under six repeated notes, refused here and left to the old box path): same pitch at both ends
        # and every head between stands on the arc's NOTES' side (a cup's notes above the line joining its two ends, a cap's below) -- the arc spans those
        # notes, so it is a slur. A head between on the far side (a notehead box on a dynamic under a cup, r6) is not under the arc: still refused below.
        b.update(kind="slur", rule="page_binding_same_pitch_notes_between")
    elif between:
        b["why"] = "same_pitch_heads_between"
    elif second_flag_holds_the_refusal(between, between_full, by, d, b.get("side")):
        b["why"] = "same_pitch_heads_between"          # 2.369 r2 (a): the head taken for a chord's second stands off the arc's notes' side -- not this flag's case; the refusal stands
    else:
        def acc(h):
            return _accidental_state(ev, (rows[h["key"]], h["cell"], h["cx"], h["cy"], h["w"], h["h"]))
        # Only the STOP head is asked: in one bar a printed start accidental holds to the barline; across one the tie carries it
        # (CONVENTION ASSUMED, docstring). A printed or unread accidental on the stop head stops the call.
        acc_b = acc(hr)
        state = "unchanged" if acc_b == "none" else acc_b
        b["accidental"] = state
        alt_l = alt_r = None
        if state == "printed" and _arc_claim.tie_same_notes_enabled():
            # ROADMAP 2.344 (Sean 2026-11-24: "The rule should be as simple as the same notes"): a printed accidental on the stop that says what the start's
            # printed accidental says restates the pitch; one that says another thing changes it (never a tie). No printed accidental on the start: no opinion.
            def alt_of(h):
                return _printed_alteration(ev, (rows[h["key"]], h["cell"], h["cx"], h["cy"], h["w"], h["h"]))
            alt_l, alt_r = alt_of(hl), alt_of(hr)
            b["start_alteration"], b["stop_alteration"] = alt_l, alt_r
        if state == "unchanged":
            b.update(kind="tie", rule="page_binding_same_pitch_adjacent")
        elif alt_l is not None and alt_r is not None and alt_l == alt_r:
            b.update(kind="tie", rule="page_binding_same_pitch_restated", accidental="restated")
        elif alt_l is not None and alt_r is not None:
            b.update(kind="slur", rule="page_binding_pitch_changed_by_accidental", accidental="changed")
        elif state == "printed" and _arc_claim.tie_same_sounding_enabled() and alt_r is not None:
            # ROADMAP 2.344 r2: the stop's printed accidental is READ and the start's is not (none printed, or its alteration unread): the arc is a tie when the start already SOUNDS what
            # the stop prints (a courtesy) and a slur when it does not -- what each sounds is filed at EVALUATE (`consequences.settle_arc_by_sounding`), not here
            b.update(why=_arc_claim.AWAITS_SOUNDING, accidental="pending_sounding")
        else:
            b["why"] = "same_pitch_accidental_" + state
    if follows_guess is not None:
        if b.get("kind") in ("tie", "slur") and contested is None:
            # ROADMAP 2.593 r7: GUESSED -- the kind the written pitch implies, the other kind its candidate (export writes both notes blue)
            b["kind_follows_guessed_head"] = {"chosen": b["kind"], "candidates": [b["kind"], "slur" if b["kind"] == "tie" else "tie"]}
        else:
            # no kind from the written pitch either: unread, as with the switch OFF (r5)
            for k_ in ("kind", "rule", "why", "accidental", "start_alteration", "stop_alteration"):
                b.pop(k_, None)
            b.update(relation=follows_guess, relation_source="head_place_guessed", why="step_" + follows_guess)
    if (b.get("kind") in ("tie", "slur") and not b.get("kind_follows_guessed_head") and contested is None
            and any((getattr(rows[k_], "detail", None) or {}).get("source") == _PAGE_OWN_HOLLOW_SOURCE for k_ in (lk, rk))):
        # ROADMAP 2.603 r3 (Litolff p6 Bassoon bar 168: the found A-flat's tie to bar 169 was written plain between two blue notes): an arc at a
        # head the page's own picture found is a guess that follows a guess -- the head's existence is one -- so it is written blue with the other
        # kind its candidate, by the 2.593 r7 carrier (`kind_follows_guessed_head`); never plain. Only with `OMR_HOLLOW_HEAD_LIKE_THE_PAGES_OWN` on
        # (no head is found with it off).
        b["kind_follows_guessed_head"] = {"chosen": b["kind"], "candidates": [b["kind"], "slur" if b["kind"] == "tie" else "tie"],
                                          "why": "an_arc_at_a_head_the_page_found"}
    if far_tie is not None and b.get("kind") == "tie" and not b.get("kind_follows_guessed_head") and _far_tie.mode() == _far_tie.MODE_GUESSED:
        b["kind_follows_guessed_head"] = _far_tie.guessed_carrier()          # ROADMAP 2.651, the manager's choice: written blue
    return b


@decision(
    quantity=Q.ARC_KIND,
    checkable=Checkable.MIXED,
    checked_by=(
        "a TIE joins two heads of the SAME staff step; an arc whose flanked heads sit on different steps is a SLUR (Sean, 2026-10-09: two notes of one pitch can only be a tie, two of different pitch only a slur) -- decided where both ends' steps were READ",
        "of two arcs STACKED over the same notes the lower is a tie and the upper a slur (Sean, 2026-09-11 and 2026-10-09)",
    ),
    implicates=(Q.ARC_KIND, Q.NOTEHEAD_STAFF_POSITION, Q.NOTEHEAD_POSITION,
                Q.ACCIDENTAL_OWNER, Q.CLEF),
    composed_from=(Q.ARC_BOX, Q.NOTEHEAD_STAFF_POSITION, Q.GLYPH_BOX, Q.STEM,
                   Q.NOTEHEAD_POSITION, Q.ACCIDENTAL_OWNER,
                   Q.CELL_STAFF_SPACE),
    scope=Kind.GLYPH,
    # ⚠️ `Q.GLYPH_BOX` is declared because a notehead's STEP row carries no x:
    # the step is joined to a position through the box on the SAME glyph. The
    # harness refused the read until it was declared (`UndeclaredEvidence`),
    # which is `Evidence` doing its job -- a decision may only read what it
    # says it reads, so `missing` and `declined` can mean something.
    #
    # ROADMAP 2.75 adds what `_flank_search` (the tie pairing's own head
    # search) reads, plus the two verdicts the two-note rule needs that were
    # decided AFTER this one until `adjudicate.ORDER` moved them up:
    # `Q.NOTEHEAD_POSITION` (a far head's ledger-read position) and
    # `Q.ACCIDENTAL_OWNER` (which head a printed accidental alters).
    wants=(Q.ARC_BOX, Q.NOTEHEAD_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION_INK, Q.GLYPH_BOX, Q.STEM,
           Q.ARC_OWNER, Q.ARC_IS_NOT_AN_ARC, Q.GLYPH_OWNER,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.CELL_BOX, Q.NOTEHEAD_POSITION, Q.HALF_NOTE_HEAD_PLACE,
           Q.ACCIDENTAL_STAFF_POSITION, Q.ACCIDENTAL_OWNER,
           Q.CELL_STAFF_SPACE, Q.SYSTEM_ARC, Q.DIRECTION_WORD, Q.WEDGE_BOX,
           # ROADMAP 2.305 r6 (read only with `OMR_PAGE_ARC_WRITE` ON, `arc_claim.rule_enabled`): a head's ink centre (2.290) and the unread head ink
           Q.MARK_GROUP, Q.PAGE_STROKE),
    subjects_from=Q.ARC_BOX,
    # ⚠️ A DECIDED arc's reason stays `tie` / `slur`; WHICH rule decided it
    # (`two_notes_same_pitch`, `two_notes_different_pitch`,
    # `three_or_more_notes_ends_differ`, `stacked_nearer_is_tie`,
    # `stacked_farther_is_slur`, or None where the detector's class stood) is
    # `detail["grammar"]["tie_slur_rule"]["rule"]`. Only the two ABSTENTIONS
    # carry a reason of their own, as literals at their Ruling sites, so
    # `brakes` can still resolve this decision's vocabulary.
    reasons=("tie", "slur", "no_arc_box", "no_evidence", "arc_ends_unread",
             "same_pitch_accidental_unread", "same_pitch_awaits_sounding",
             "stack_slur_over_two_same_pitch_notes"),
    mode=Mode.ADDITIVE,
)
def adjudicate_arc_kind(ev: Evidence) -> Ruling:
    """Is this arc a TIE or a SLUR — the reading decides, the grammar RECORDS.

    ⚠️⚠️ THIS DECISION SHIPS WITH A MEASURED REFUSAL ATTACHED AND MUST NOT
    QUIETLY UNDO IT. The position-grammar veto exists as `OMR_ARC_RECLASS`
    and is default-OFF for a priced reason: engraved 0.1306 -> 0.1306
    (+2 edits, 24 firings) but scan 0.8387 -> 0.8391, **+130 edits, ALL of
    them in the tie->slur half** -- because a scan's resolved pitch at an
    arc's ends is downstream of exactly what scans get wrong. Turning the
    grammar into a GATE here would enable half a refused flag by the back
    door, on the path with the least measurement behind it.

    So the DETECTOR'S CLASS DECIDES and the grammar is recorded beside it.
    That is this project's governing principle applied literally -- additive
    evidence, never a gate (A-GROUP-3) -- and it is the strictly more useful
    of the two, because until now NOTHING on this path recorded either. The
    disagreement rate between reading and grammar is a number no arm has ever
    produced; `detail["grammar"]` is where it accumulates, and a later session
    can price the veto on this path from the record alone.

    ⚠️ STAFF STEPS, NEVER SPELLED PITCHES. The far head of a cross-barline tie
    does not restate its accidental and the resolver spells it plain, so a
    spelled-pitch key breaks truth-matched ties (+21 engraved edits, every
    loss a same-step `F#4 -> F4` pair). `Q.NOTEHEAD_STAFF_POSITION` is a
    STEP -- measured off the staff lines, clef-free -- which is why it and not
    `Q.PITCH` is the input.

    ⚠️ THE FLANKED HEADS ARE READ IN THE CELL'S OWN CANONICAL FRAME, and here
    that is CORRECT rather than a lapse: both the arc and the heads it flanks
    were cut from ONE cell, so they share a frame by construction. It is
    `arc_owner` -- which asks about OTHER staves -- that needs page pixels.
    """
    arcs = ev.rows(Q.ARC_BOX)
    if not arcs:
        return Ruling.abstain("no_arc_box")
    arc = arcs[0]
    kind = "tie" if str(arc.value).lower().startswith("tie") else "slur"

    # ⚠️ AN ARC IS NARROWER THAN THE RUN IT BINDS -- it is drawn BETWEEN its
    # outer noteheads, so its ink stops inside both outer centres. The legacy
    # pairing pads the box by a notehead width for exactly this reason;
    # unpadded, the Contrabass read `n1 -> n4` in every bar whose truth is
    # `n0 -> n5`. Here the pad is expressed in the arc's own height, which is
    # the only size this row carries.
    arc_y0 = float(arc.detail.get("y0", 0))
    arc_y1 = float(arc.detail.get("y1", 0))
    pad = max(arc_y1 - arc_y0, 1.0)
    x0 = float(arc.detail.get("x0", 0)) - pad
    x1 = float(arc.detail.get("x1", 0)) + pad

    cell = ev.subject.at(Kind.CELL)
    boxes = {r.subject.to_key(): r for r in
             ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell)}
    flanked = []
    #: `(x_centre, (x, y, w, h), y_centre, step)` for S4 — the SAME heads, in
    #: the SAME order, so the two witnesses can never be reading different
    #: populations of one arc.
    geom = []
    for row in _place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=cell),
                           ev.rows(Q.NOTEHEAD_STAFF_POSITION, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)):
        box = boxes.get(row.subject.to_key())
        if box is None:
            continue
        value = box.value
        if not isinstance(value, (list, tuple)) or len(value) < 5:
            continue
        hx, hy = float(value[1]), float(value[2])
        hw, hh = float(value[3]), float(value[4])
        xc = hx + hw / 2.0
        if x0 <= xc <= x1:
            flanked.append((xc, row.detail.get("rounded"), row.id))
            geom.append((xc, (hx, hy, hw, hh), hy + hh / 2.0,
                         row.detail.get("rounded")))
    flanked.sort()
    geom.sort(key=lambda g: g[0])

    grammar = {"flanked_heads": len(flanked), "reading": kind}

    # ⚠️ TWO MORE WITNESSES, RECORDED AND NEVER ACTED ON — Sean's S4 and S6.
    # Both read BOXES ONLY. The docstring says why that distinction is what
    # lets them be here at all while `OMR_ARC_RECLASS`'s pitch half stays
    # refused, and each helper carries its own measurement.
    stems = [tuple(float(v) for v in r.value[:4])
             for r in ev.rows(Q.STEM, scope=Scope.SELF_AND_ANCESTORS,
                              subject=cell)
             if isinstance(r.value, (list, tuple)) and len(r.value) >= 4]
    s4 = _s4_stem_view((x0 + pad, arc_y0, x1 - pad, arc_y1), geom, stems)
    if s4 is not None:
        grammar["s4_stem_position"] = s4
    siblings = [(r.subject.to_key(),
                 (float(r.detail.get("x0", 0)), float(r.detail.get("y0", 0)),
                  float(r.detail.get("x1", 0)), float(r.detail.get("y1", 0))))
                for r in ev.rows(Q.ARC_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                                 subject=cell)]
    s6 = _s6_stack_view(ev.subject.to_key(),
                        (x0 + pad, arc_y0, x1 - pad, arc_y1), siblings)
    if s6:
        grammar["s6_stacked_with"] = s6

    # ⚠️ ROADMAP 2.166 -- THE SYSTEM-LEVEL CURVE, RECORDED AND NEVER ACTED ON (the same rule as S4/S6 above: the
    # tie->slur half of any grammar veto measured +130 edits on a scan). Its ends' shape is a measurement of the
    # joined stroke on page pixels; it is filed beside the reading so the disagreement rate can be priced.
    sysarc = _system_arc_row(ev)
    if sysarc is not None:
        shape = str(sysarc.value)
        grammar["system_arc"] = {
            "shape": shape, "anchor_left": sysarc.detail.get("anchor_left"),
            "anchor_right": sysarc.detail.get("anchor_right"),
            "cut_at_barline": sysarc.detail.get("cut_at_barline"),
            "agrees_with_reading": (None if shape not in ("two_heads_one_position_adjacent", "two_positions")
                                    else ((kind == "tie") == (shape == "two_heads_one_position_adjacent")))}

    if len(flanked) >= 2:
        first, last = flanked[0], flanked[-1]
        same_step = (first[1] is not None and first[1] == last[1])
        grammar.update(
            first_step=first[1], last_step=last[1],
            says="tie" if same_step else "slur",
            # ⚠️ RECORDED, NOT ACTED ON. See the docstring: the tie->slur
            # half of this comparison measured +130 edits on a scan.
            agrees_with_reading=((kind == "tie") == bool(same_step)))
    else:
        grammar["says"] = None
        grammar["why"] = ("fewer than two noteheads under the arc's padded "
                          "span -- no pair to compare steps across")

    # ⚠️ ROADMAP 2.75 -- SEAN'S TWO-NOTE AND STACK RULES (see the block
    # above `_head_step`). A box the arc-not-an-arc decision refused (a staff
    # line, a barline) is not judged: the refusal stands, the class is the
    # detector's and no rule runs on it.
    detector = kind
    rule = None
    extra_used: Tuple[str, ...] = ()
    refused = ev.verdict(Q.ARC_IS_NOT_AN_ARC)
    if (refused is not None and refused.outcome is Outcome.DECIDED
            and refused.value is True):
        grammar["tie_slur_rule"] = {
            "two_note": {"evaluated": False, "why": "refused_not_an_arc"},
            "rule": None, "detector_class": detector}
    else:
        if _arc_claim.bind_enabled():
            # ROADMAP 2.223 (OMR_ARC_BIND_PAGEWIDE): the CURVE's two ends bound to notes after the heads are read; where that gives the
            # kind (Sean's tie rule on the bound pair) every piece of the curve takes it. Otherwise the binding is RECORDED and the OFF
            # path below decides, unchanged.
            pb = _page_binding(ev, arc)
            if pb is not None and pb.get("kind") in ("tie", "slur"):
                grammar["page_binding"] = pb
                fg = pb.get("kind_follows_guessed_head")
                return Ruling(value=pb["kind"], reason=pb["kind"],
                              used=(arc.id, pb["sysarc_id"]) + tuple(pb.get("head_ids") or ()),
                              # ROADMAP 2.593 r7: a kind that follows a guessed head carries the other kind as its candidate
                              candidates=tuple(R.Candidate(value=k_, support=1.0) for k_ in fg["candidates"]) if fg else (),
                              detail={"grammar": grammar, "detector_class": str(arc.value), "page_binding": pb})
            if pb is not None:
                grammar["page_binding"] = pb
            if pb is not None and pb.get("why") == _arc_claim.AWAITS_SOUNDING and pb.get("start") and pb.get("stop"):
                # ROADMAP 2.344 r2: the curve's two bound heads stand at one position and the stop prints an accidental the start does not -- EVERY piece of the printed arc waits for what
                # the two notes sound (`consequences.settle_arc_by_sounding`), whatever its own cell's two-note reading could see; never the detector's class of a piece
                return Ruling(value=None, reason="same_pitch_awaits_sounding", used=(arc.id, pb["sysarc_id"]) + tuple(pb.get("head_ids") or ()),
                              detail={"grammar": grammar, "detector_class": str(arc.value), "page_binding": pb,
                                      "pending_sounding": {"start": pb["start"], "stop": pb["stop"]}})
            if pb is not None and pb.get("relation_source") == "head_place_guessed" and pb.get("start") and pb.get("stop"):
                # ROADMAP 2.593 r5: an end's place is GUESSED and its candidates do not all give one relation -- the kind is unread (written as
                # neither, the notes marked), never the detector's class of a piece nor a tie broken from a first guess
                return Ruling(value=None, reason="arc_ends_unread", used=(arc.id,),
                              detail={"grammar": grammar, "detector_class": str(arc.value), "page_binding": pb, "guessed_end": True})
            if pb is not None and pb.get("why") in ("tie_box_end_only_at_a_stem_tip", "step_conflict_one_end_contested"):
                # ROADMAP 2.252 r2: the end's own head is unread, so the two-note reading below would pair the same wrong head (it takes
                # the column's extreme head); the arc is still an arc and is written as neither kind -- counted, never a guessed slur
                return Ruling(value=None, reason="arc_ends_unread", used=(arc.id,),
                              detail={"grammar": grammar, "detector_class": str(arc.value), "page_binding": pb})
        fs = _flank_search(ev, arc)
        two_note = _two_note_reading(ev, arc, fs)
        stack = _stack_reading(ev, arc, fs, two_note)
        if two_note.get("guessed_end") and "first_guess_relation" in two_note:
            # ROADMAP 2.593 r5: the same on the cell's two-note reading -- a guessed end whose candidates disagree decides no kind
            grammar["tie_slur_rule"] = {"two_note": {k: v for k, v in two_note.items() if k != "_heads"}, "rule": None, "detector_class": detector}
            return Ruling(value=None, reason="arc_ends_unread", used=(arc.id,),
                          detail={"grammar": grammar, "detector_class": str(arc.value), "guessed_end": True})
        if _arc_claim.kind_enabled():
            # lane-arcs-claim-1029 (OMR_ARC_KIND_FROM_ENDS): Sean's tie rule on the two end heads; the detector's class is a PRIOR, recorded, never an
            # input. Each exit the class used to take is replaced: no opinion from the ends -> the system curve's anchored shape -> else ABSTAIN
            # (`arc_ends_unread`: the arc is still an arc, it is written as neither kind). `kind` below is then never the detector's by default.
            final, rule, conflict = _arc_claim.kind_from_ends(
                two_note, stack, None if sysarc is None else str(sysarc.value)
                if sysarc.detail.get("anchor_left") and sysarc.detail.get("anchor_right") else None)
            if sysarc is not None and final is not None and sysarc.detail.get("anchor_left") and sysarc.detail.get("anchor_right"):
                used_sys = (sysarc.id,)
            else:
                used_sys = ()
            extra_used = extra_used + used_sys
            if final is None and rule == _arc_claim.ENDS_UNREAD:
                return Ruling(value=None, reason="arc_ends_unread", used=(arc.id,),
                              detail={"grammar": grammar, "detector_class": str(arc.value), "prior_only": True,
                                      "two_note": {k: v for k, v in two_note.items() if k != "_heads"}})
        else:
            final, rule, conflict = _kind_with_rules(kind, two_note, stack)
        if two_note.get("evaluated"):
            extra_used = tuple(
                t[2].id for t in list(fs.lefts) + list(fs.rights)
                if t[2].subject.to_key() in (two_note["start"],
                                             two_note["stop"]))
        grammar["tie_slur_rule"] = {
            "two_note": {k: v for k, v in two_note.items() if k != "_heads"},
            "stack": stack, "rule": rule, "conflict": conflict,
            "detector_class": detector}
        if final is None:
            if rule == "same_pitch_accidental_unread":
                return Ruling(value=None, reason="same_pitch_accidental_unread",
                              used=(arc.id,) + extra_used,
                              detail={"grammar": grammar,
                                      "detector_class": str(arc.value)})
            if rule == _arc_claim.AWAITS_SOUNDING:
                # ROADMAP 2.344 r2: two heads at one position, the stop prints an accidental the start does not; the detector's class is NOT the answer. The two heads are named so
                # EVALUATE can read what each sounds (`consequences.settle_arc_by_sounding`).
                # the curve's own bound heads where the page binding named them (every piece of one printed arc then names one pair), else the two-note reading's
                gpb = grammar.get("page_binding") or {}
                ends = ((gpb.get("start"), gpb.get("stop")) if gpb.get("why") == _arc_claim.AWAITS_SOUNDING and gpb.get("start") and gpb.get("stop")
                        else (two_note.get("start"), two_note.get("stop")))
                return Ruling(value=None, reason="same_pitch_awaits_sounding",
                              used=(arc.id,) + extra_used,
                              detail={"grammar": grammar, "detector_class": str(arc.value),
                                      "pending_sounding": {"start": ends[0], "stop": ends[1]}})
            return Ruling(value=None,
                          reason="stack_slur_over_two_same_pitch_notes",
                          used=(arc.id,) + extra_used,
                          detail={"grammar": grammar,
                                  "detector_class": str(arc.value)})
        kind = final

    return Ruling(value=kind, reason=kind,
                  used=(arc.id,) + tuple(f[2] for f in flanked) + extra_used,
                  detail={"grammar": grammar,
                          "detector_class": str(arc.value),
                          "confidence": arc.score})


#: How far past an arc's end a flanking head's CENTRE may sit, in that head's
#: own widths. RESTATED from `transcribe._pair_ties_in_staff` (the legacy
#: reference reader), whose "3x notehead width" window is what lets a tie
#: crossing a barline reach the first head of the next bar. Not re-measured
#: here: it is the window the legacy tie count has always been produced under.
TIE_FLANK_MAX_DX_HEAD_WIDTHS = 3.0

#: How far INSIDE an arc's end a flanking head's centre may sit, in that
#: head's own widths. ⚠️ THE ONE NUMBER THE LEGACY RULE DOES NOT HAVE, and it
#: is a SCAN fact: the legacy window starts at the arc's edge (`0 <= dx`),
#: which holds on an engraved page (7 of 7 heads outside) and fails on a scan,
#: where the detector's tie box begins OVER the start head -- measured on
#: Litolff `984073` p3: start-head centres 0.37-0.54 widths inside the box.
#: One width admits those with room and cannot admit the far head of any arc
#: longer than two widths. NOT swept; recorded in
#: `benchmarks/omr-tie-pairing-2026-09/FINDINGS.md` §3.2b as assumed.
TIE_FLANK_MAX_OVERLAP_HEAD_WIDTHS = 1.0

#: How far a flanking head's centre may sit from the arc's own y-centre, in
#: average notehead heights (one staff space), with the legacy floor of 30 px.
#: RESTATED from the same function (`y_tol = max(avg_nh_h * 3, 30)`).
TIE_FLANK_MAX_DY_HEAD_HEIGHTS = 3.0
TIE_FLANK_MIN_DY_PX = 30.0


@dataclass
class _Flank:
    """The heads an arc's two ends reach -- ONE search, read by both
    `adjudicate_tie_pair` (which heads a tie joins) and `adjudicate_arc_kind`
    (ROADMAP 2.75: how many notes an arc joins, and at what pitch).

    MOVED, NOT REWRITTEN, out of `adjudicate_tie_pair` so the kind decision
    and the pairing can never be reading different heads of one arc (the
    reason `geom` exists inside `adjudicate_arc_kind` for S4). `abstain` is
    `(reason, detail)` when the search cannot run; otherwise every field is
    the tie pairing's own local of the same name.
    """
    abstain: Optional[Tuple[str, Dict[str, Any]]] = None
    ax0: float = 0.0
    ay0: float = 0.0
    ax1: float = 0.0
    ay1: float = 0.0
    arc_yc: float = 0.0
    home: str = ""
    cell_index: int = 0
    heads: Any = None
    avg_h: float = 0.0
    lefts: Any = None
    rights: Any = None
    counts: Any = None
    head_between: Any = None
    usable: Any = None


def _flank_search(ev: Evidence, arc: Any) -> "_Flank":
    """The flank search of `adjudicate_tie_pair`, unchanged (its docstring
    carries the reasoning for every window)."""
    box = arc.detail.get("bbox_page_px")
    if not box or len(box) != 4:
        return _Flank(abstain=("no_page_frame", {}))
    ax0, ay0, ax1, ay1 = (float(v) for v in box)
    arc_yc = (ay0 + ay1) / 2.0

    owner = ev.verdict(Q.ARC_OWNER)
    home = (owner.value if owner is not None and isinstance(owner.value, str)
            and owner.value else ev.subject.at(Kind.STAFF).to_key())
    staff = R.Subject.from_key(home)
    cell_index = ev.subject.cell or 0

    def cell_subject(i: int) -> "R.Subject":
        return R.Subject(Kind.CELL, page=staff.page, system=staff.system,
                         staff=staff.staff, cell=i)

    def cell_box(i: int):
        if i < 0:
            return None
        for row in ev.rows(Q.CELL_BOX, subject=cell_subject(i)):
            v = row.value
            if isinstance(v, (list, tuple)) and len(v) == 4:
                return tuple(float(x) for x in v)
        return None

    own_box = cell_box(cell_index)
    has_prev = cell_box(cell_index - 1) is not None
    has_next = cell_box(cell_index + 1) is not None

    heads = []
    for i in (cell_index - 1, cell_index, cell_index + 1):
        if i < 0:
            continue
        for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                           subject=cell_subject(i)):
            if (row.detail or {}).get("category") != "notehead":
                continue
            b = row.detail.get("bbox_page_px")
            if not b or len(b) != 4:
                continue
            x0, y0, x1, y1 = (float(v) for v in b)
            if x1 <= x0 or y1 <= y0:
                continue
            heads.append((row, i, (x0 + x1) / 2.0, (y0 + y1) / 2.0,
                          x1 - x0, y1 - y0))
    if not heads:
        return _Flank(abstain=("no_start_head", {"heads_in_reach": 0}))
    avg_h = sum(h[5] for h in heads) / len(heads)
    y_tol = max(avg_h * TIE_FLANK_MAX_DY_HEAD_HEIGHTS, TIE_FLANK_MIN_DY_PX)

    # ⚠️ A TIE CUT BY A BARLINE IS DETECTED AS TWO ARCS, and the half that
    # begins AT the barline has its start head a whole first-half away -- past
    # any fixed reach. `_legacy._SLUR_BOUNDARY_SPACES` (0.5 spaces, IMPORTED,
    # measured for the legacy merge) says when an arc's end sits ON its bar's
    # edge; such an end searches the WHOLE adjacent bar instead of 3 widths.
    # Where there is no adjacent bar the arc is cut by the SYSTEM's edge.
    from ...export import _SLUR_BOUNDARY_SPACES
    edge_tol = _SLUR_BOUNDARY_SPACES * avg_h
    cut_left = own_box is not None and abs(ax0 - own_box[0]) <= edge_tol
    cut_right = own_box is not None and abs(ax1 - own_box[2]) <= edge_tol
    # ⚠️ DECISIONS 2026-10-01 (Sean, on the 2.52 sheet): "the notes have to be
    # next to each other regardless of measures/barlines" -- a tied whole or
    # half note that FILLS its own bar, tying to the next bar's first note,
    # is drawn edge-to-edge of its own bar and is a REAL tie, not a refusal.
    # The earlier rule ("can never cross a whole bar") conflated two
    # different things: an arc cut at both of ITS OWN bar's edges with a note
    # of its own inside that bar (the filled-whole-note case, real) and an
    # arc cut at both edges of a bar that holds NO notehead AT ALL (the
    # staff-line-read-as-a-tie case the first Litolff crop found, `3.2b`
    # FINDINGS). Only the second is refused here; the first falls through to
    # the ordinary flank search below, which already extends across a cut
    # edge into the adjacent bar.
    if cut_left and cut_right and not any(h[1] == cell_index for h in heads):
        return _Flank(abstain=("spans_a_whole_bar",
                                {"own_bar_heads": 0}))

    def usable(row) -> bool:
        # ⚠️ Asked only of a head already inside a window, so the verdicts
        # this decision reads -- and the ids it files as considered -- are the
        # handful that could matter, not every head of three bars.
        own = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
        if own is not None and _is_relocated_copy(row.subject, own.value):
            return False
        np_ = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=row.subject)
        return not (np_ is not None and np_.outcome is Outcome.DECIDED
                    and np_.value is True)

    lefts, rights = [], []
    for row, i, xc, yc, w, _h in heads:
        if abs(yc - arc_yc) > y_tol:
            continue
        reach = w * TIE_FLANK_MAX_DX_HEAD_WIDTHS
        inside = -w * TIE_FLANK_MAX_OVERLAP_HEAD_WIDTHS
        dxl = ax0 - xc
        dxr = xc - ax1
        # ⚠️ A head can be a start only LEFT of the arc's middle and a stop
        # only right of it, so one head is never both ends of one arc.
        mid = (ax0 + ax1) / 2.0
        if xc < mid and dxl >= inside and (
                dxl < reach or (cut_left and i == cell_index - 1)) \
                and usable(row):
            lefts.append((dxl, yc, row, i))
        if xc > mid and dxr >= inside and (
                dxr < reach or (cut_right and i == cell_index + 1)) \
                and usable(row):
            rights.append((dxr, yc, row, i))

    counts = {"lefts": len(lefts), "rights": len(rights),
              "cut_left": cut_left, "cut_right": cut_right}
    # ⚠️ "THE SYSTEM STARTS/ENDS HERE" IS A FACT ABOUT THE STAFF, NOT ABOUT
    # THE ARC: nothing on this staff precedes the arc in the system's first
    # bar (a continuation is engraved after the clef and key, which are not
    # heads), or nothing follows it in the system's last bar. It bounds the
    # cross-system population from above; the partner is on another system
    # and this decision cannot see it.
    starts_system = not has_prev and not any(
        h[1] == cell_index and h[2] < ax0 for h in heads)
    ends_system = not has_next and not any(
        h[1] == cell_index and h[2] > ax1 for h in heads)
    if not lefts and starts_system:
        return _Flank(abstain=("enters_from_previous_system", dict(counts)))
    if not rights and ends_system:
        return _Flank(abstain=("runs_off_the_system", dict(counts)))
    if not lefts and not rights:
        # ⚠️ Usually the TWIN of a tie filed on the NEXT staff: a measure
        # cell is padded into its neighbour, and `arc_owner` asks which heads
        # an arc COVERS -- a tie covers none, so it cannot move one. Its twin
        # on the right staff pairs there; this copy says so and stops.
        return _Flank(abstain=("no_head_near_the_arc", dict(counts)))
    if not lefts:
        return _Flank(abstain=("no_start_head", dict(counts)))
    if not rights:
        return _Flank(abstain=("no_stop_head", dict(counts)))

    # ⚠️ DECISIONS 2026-10-01: "the notes have to be next to each other" --
    # ADJACENT in time, nothing of the arc's own voice/staff between them,
    # whichever position it sits at. `_between` reads the full three-bar
    # head population (not just the ones already windowed into `lefts`/
    # `rights`) because the intervening note may sit at a THIRD position,
    # outside either flank window, and still break adjacency.
    def order_key(i: int, xc: float) -> Any:
        return (i, xc)

    def head_between(il: int, xl: float, ir: int, xr: float,
                      exclude_ids: tuple) -> bool:
        lo, hi = order_key(il, xl), order_key(ir, xr)
        if lo > hi:
            lo, hi = hi, lo
        for row, i, xc, _yc, w, _h in heads:
            if row.id in exclude_ids or not usable(row):
                continue
            if not (lo < order_key(i, xc) < hi):
                continue
            # ⚠️ A head at (near enough) the SAME x as one of the pair's own
            # endpoints is that endpoint's OWN CHORD -- a simultaneous note,
            # not one "between" it in time. Same overlap tolerance the flank
            # search itself uses (`TIE_FLANK_MAX_OVERLAP_HEAD_WIDTHS`), so a
            # chord's stacked onsets never read as intervening notes. Found
            # on Litolff p3 (`glyph/3/0/0/0/5`): the stop head's own chord
            # partners, ~1-2 px apart in x, were read as notes between it
            # and the start before this exemption.
            tol = w * TIE_FLANK_MAX_OVERLAP_HEAD_WIDTHS
            if i == il and abs(xc - xl) <= tol:
                continue
            if i == ir and abs(xc - xr) <= tol:
                continue
            return True
        return False

    return _Flank(ax0=ax0, ay0=ay0, ax1=ax1, ay1=ay1, arc_yc=arc_yc,
                  home=home, cell_index=cell_index, heads=heads, avg_h=avg_h,
                  lefts=lefts, rights=rights, counts=counts,
                  head_between=head_between, usable=usable)

def _head_usable(ev: Evidence, key: str) -> bool:
    """A head glyph key that no decision has refused as a notehead."""
    sub = R.Subject.from_key(key)
    refused = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
    return not (refused is not None and refused.outcome is Outcome.DECIDED and refused.value is True)


@decision(
    quantity=Q.TIE_PAIR,
    checkable=Checkable.MIXED,
    checked_by=(
        "a TIE's two heads sound ONE pitch -- EXPORT compares the two placed "
        "pitches and refuses (and counts) a pair that differs",
    ),
    implicates=(Q.TIE_PAIR, Q.PITCH, Q.ACCIDENTAL, Q.ARC_KIND),
    composed_from=(Q.ARC_BOX, Q.GLYPH_BOX),
    scope=Kind.GLYPH,
    wants=(Q.ARC_BOX, Q.ARC_KIND, Q.ARC_OWNER, Q.ARC_IS_NOT_AN_ARC,
           Q.GLYPH_BOX, Q.GLYPH_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
           Q.CELL_BOX, Q.SYSTEM_ARC),
    subjects_from=Q.ARC_BOX,
    reasons=("paired", "paired_by_system_arc", "paired_by_page_binding", "paired_by_arc_side", "more_than_one_pair",
             "not_a_tie", "not_an_arc",
             "no_page_frame", "no_start_head", "no_stop_head",
             "no_head_near_the_arc", "spans_a_whole_bar",
             "enters_from_previous_system", "runs_off_the_system",
             "no_pair_at_one_position", "not_adjacent", "no_evidence"),
    mode=Mode.ADDITIVE,
)
def adjudicate_tie_pair(ev: Evidence) -> Ruling:
    """WHICH two noteheads this tie joins -- ROADMAP 3.2b.

    CONVENTION (CLAUDE.md §10, measured): *a tie's two heads are at one staff
    position* (empty interval 0.168 vs 0.435 spaces over every paired link of
    the eleven engraved fixtures), and a tie FLANKS its heads -- it spans the
    gap between them -- so it is found by the heads just OUTSIDE its two ends,
    not by the heads under it (which is slur coverage, `_noteheads_under`, and
    the wrong question: the staged exporter asked it of ties until this
    decision existed and bound 1 of 22 decided ties on the engraved page).

    The rule is `transcribe._pair_ties_in_staff`'s, the legacy reference
    reader: a start head whose centre sits at or left of the arc's left edge
    within 3 of its own widths, a stop head likewise on the right, both within
    3 average head heights of the arc in y; and among the pairs those windows
    admit, the ones whose two heads sit at ONE STAFF POSITION
    (`transcribe.TIE_SAME_POSITION_MAX_SPACES`, IMPORTED).

    ⚠️⚠️ TWO DELIBERATE DIFFERENCES FROM THE LEGACY RULE, BOTH REFUSALS TO
    GUESS (CLAUDE.md rule 6):

    * where NO admitted pair sits at one position the legacy rule falls
      through to the nearest heads in x and ties two different notes. Here it
      ABSTAINS `no_pair_at_one_position`: a tie between two positions is not
      a tie, and which of the arc, the class or a head is wrong is not
      something this decision can tell;
    * where MORE THAN ONE pair sits at one position (a tied chord's members,
      a duplicate detection) the legacy rule takes the nearest in x. Here it
      NARROWS to all of them (`more_than_one_pair`) and EXPORT refuses to
      argmax a narrowing.

    CONVENTION (Sean, DECISIONS 2026-10-01, on the 2.52 sheet): *"whenever
    there are 2 notes of the same pitch next to each other in a bar or
    across barlines and there is an arched line between them it is a tie.
    The notes have to be next to each other regardless of measures/
    barlines and they have to have the same pitch."* Two consequences,
    both measured against the OLD rule below and fixed under 2.54:

    * ADJACENCY is in TIME, not in x-reach alone: a candidate pair is
      refused `not_adjacent` if any OTHER usable head of this bar/voice --
      at ANY staff position, not only the pair's own -- sits strictly
      between the two paired heads. A tie never skips a note;
    * an arc cut at BOTH edges of its own bar is a real tie when that bar
      HOLDS a note of its own (a tied whole/half note filling the bar,
      flanked by the next bar's first head) -- `spans_a_whole_bar` now
      abstains only when the own bar holds NO notehead at all (the
      staff-line-read-as-a-tie case the first Litolff crop found).

    ⚠️ ACROSS A BARLINE, NEVER ACROSS A SYSTEM. The search runs over the
    arc's own bar and the one on either side, on the arc's OWNER staff, in
    page pixels -- the only frame two cells share. A tie cut in two by a
    barline is detected as two arcs and each half names the SAME pair; EXPORT
    writes it once. A half whose search runs into the edge of the system
    abstains `runs_off_the_system` / `enters_from_previous_system`: the other
    head is on another system and this decision cannot see it (the chain
    FINDINGS measured 2 of 632 Breitkopf links crossing a system break).

    ⚠️ THE HEAD SET IS THE ONE EXPORT WRITES: heads filed on the owner staff,
    minus a copy `glyph_owner` gives to another staff (it has a twin there by
    construction -- `adjudicate.is_relocated_copy`) and minus a box a human
    refused as a notehead. Its pitch is NOT read here: the same-position test
    reads BOXES, and the pitch check is EXPORT's, after EVALUATE has restated
    every pitch (see `checked_by`).
    """
    arcs = ev.rows(Q.ARC_BOX)
    if not arcs:
        return Ruling.abstain("no_evidence")
    arc = arcs[0]
    refused = ev.verdict(Q.ARC_IS_NOT_AN_ARC)
    if (refused is not None and refused.outcome is Outcome.DECIDED
            and refused.value is True):
        return Ruling.abstain("not_an_arc")
    kind = ev.verdict(Q.ARC_KIND)
    if kind is None or kind.outcome is not Outcome.DECIDED \
            or kind.value != "tie":
        return Ruling.abstain("not_a_tie",
                              kind=None if kind is None else kind.value)
    pb = (getattr(kind, "detail", None) or {}).get("page_binding") if _arc_claim.bind_enabled() else None
    if pb and pb.get("kind") == "tie" and pb.get("start") and pb.get("stop"):
        # ROADMAP 2.223 (OMR_ARC_BIND_PAGEWIDE): the kind was decided ON the curve's two bound heads, so the pair IS those heads -- every
        # piece of the curve names the same pair and EXPORT writes it once.
        return Ruling(value={"start": pb["start"], "stop": pb["stop"]}, reason="paired_by_page_binding",
                      used=(arc.id, kind.id),
                      detail={"curve": pb.get("curve"), "dy_spaces": pb.get("dy_spaces"),
                              "crosses_barline": pb.get("crosses_barline"), "home_staff": pb.get("home")})
    fs = _flank_search(ev, arc)
    sysarc = _system_arc_row(ev)
    if fs.abstain is not None and fs.abstain[0] in ("no_start_head", "no_stop_head", "no_head_near_the_arc"):
        # ⚠️ ROADMAP 2.166 -- CONNECT, NEVER GUESS. The local flank search found no head at one end (the bar's pad
        # stops at the barline the tie crosses). The joined curve's two ends were anchored on page pixels; where
        # BOTH landed on two DIFFERENT heads at one staff position with nothing between (page-facts 1, Sean
        # 2026-10-01) that pair is the answer already measured, and it is taken. Any other shape stays abstained.
        if (sysarc is not None and str(sysarc.value) == "two_heads_one_position_adjacent"
                and sysarc.detail.get("anchor_left") and sysarc.detail.get("anchor_right")):
            ends = (sysarc.detail["anchor_left"], sysarc.detail["anchor_right"])
            if all(_head_usable(ev, k) for k in ends):
                return Ruling(
                    value={"start": ends[0], "stop": ends[1]}, reason="paired_by_system_arc",
                    used=(arc.id, sysarc.id),
                    detail={"local_abstain": fs.abstain[0], "system_arc_shape": str(sysarc.value),
                            "dy_spaces": sysarc.detail.get("anchor_dy_spaces"),
                            "cut_at_barline": sysarc.detail.get("cut_at_barline")})
    if fs.abstain is not None:
        # ⚠️ ONE LITERAL `Ruling.abstain` SITE PER REASON, as before the search
        # moved into `_flank_search`: `brakes` resolves a decision's declared
        # vocabulary by finding each reason as a literal at a Ruling site, and
        # a reason passed through a variable made `tie_pair` UNRESOLVED (a new
        # open finding) for no change in what it returns.
        why, extra = fs.abstain
        if why == "no_page_frame":
            return Ruling.abstain("no_page_frame", **extra)
        if why == "no_start_head":
            return Ruling.abstain("no_start_head", **extra)
        if why == "no_stop_head":
            return Ruling.abstain("no_stop_head", **extra)
        if why == "spans_a_whole_bar":
            return Ruling.abstain("spans_a_whole_bar", **extra)
        if why == "enters_from_previous_system":
            return Ruling.abstain("enters_from_previous_system", **extra)
        if why == "runs_off_the_system":
            return Ruling.abstain("runs_off_the_system", **extra)
        return Ruling.abstain("no_head_near_the_arc", **extra)
    ax0, ay0, ax1, ay1, arc_yc = fs.ax0, fs.ay0, fs.ax1, fs.ay1, fs.arc_yc
    home, heads, avg_h = fs.home, fs.heads, fs.avg_h
    lefts, rights, counts = fs.lefts, fs.rights, fs.counts
    head_between = fs.head_between

    limit = _legacy_articulation.TIE_SAME_POSITION_MAX_SPACES

    def one_position(ya: float, yb: float) -> bool:
        return abs(ya - yb) / avg_h <= limit

    # ⚠️ A TIE JOINS CONSECUTIVE NOTES. Of two heads at the partner's position
    # on one side, the nearer is the tied one -- a farther one has the nearer
    # between it and the arc -- so only the nearest at that position is a
    # candidate. That is forced, not preferred; what remains ambiguous (two
    # DIFFERENT positions each with a pair -- a tied chord -- or two heads at
    # one x) is NARROWED, never argmaxed.
    #
    pairs = []
    blocked_by_intervening = 0
    for dxl, yl, rl, il in lefts:
        for dxr, yr, rr, ir in rights:
            if rl.subject == rr.subject or not one_position(yl, yr):
                continue
            if any(d < dxl for d, y, r, _i in lefts
                   if r is not rl and one_position(y, yr)):
                continue
            if any(d < dxr for d, y, r, _i in rights
                   if r is not rr and one_position(y, yl)):
                continue
            xl_c, xr_c = ax0 - dxl, ax1 + dxr
            if head_between(il, xl_c, ir, xr_c, (rl.id, rr.id)):
                blocked_by_intervening += 1
                continue
            pairs.append(((dxl + dxr) / avg_h, abs(yl - yr) / avg_h,
                          rl, rr, il, ir, yl, yr))
    if not pairs:
        nearest = min(((abs(yl - yr) / avg_h) for _a, yl, _b, _c in lefts
                       for _d, yr, _e, _f in rights), default=None)
        if blocked_by_intervening:
            return Ruling.abstain(
                "not_adjacent", **counts,
                candidates_blocked=blocked_by_intervening)
        return Ruling.abstain(
            "no_pair_at_one_position", **counts,
            nearest_dy_spaces=None if nearest is None else round(nearest, 3))
    pairs.sort(key=lambda p: (p[0], p[1]))

    # ⚠️ NOT a tied-chord disambiguator by the arc's own y-centre: `3.2c`
    # (ROADMAP) already tried resolving a stacked-tie chord this way and
    # measured it DEAD AT ZERO on both scan corpora -- real stacked ties
    # are two SEPARATE arcs each already outside the other's `y_tol` flank
    # band in practice, not one arc ambiguous between two close positions.
    # Where this decision genuinely cannot tell (two positions equally
    # plausible for ONE arc) it still narrows, unchanged from 3.2b.

    def value_of(p) -> Dict[str, Any]:
        return {"start": p[2].subject.to_key(), "stop": p[3].subject.to_key()}

    if len(pairs) > 1 and tie_arc_side_enabled():
        side = _pair_on_the_arcs_side(pairs, arc_yc)
        if side is not None:
            dx, dy, rl, rr, il, ir, _yl, _yr = side
            return Ruling(
                value=value_of(side), reason="paired_by_arc_side",
                used=(arc.id, rl.id, rr.id),
                detail={**counts, "dy_spaces": round(dy, 3), "dx_spaces": round(dx, 3),
                        "pairs_at_one_position": len(pairs), "arc_yc": round(arc_yc, 1),
                        "candidates": [value_of(p) for p in pairs],
                        "crosses_barline": il != ir, "home_staff": home})
    if len(pairs) > 1:
        return Ruling.narrow(
            [R.Candidate(value_of(p), -round(p[0], 3)) for p in pairs],
            "more_than_one_pair", used=(arc.id,), **counts,
            pairs_at_one_position=len(pairs))
    dx, dy, rl, rr, il, ir, _yl, _yr = pairs[0]
    return Ruling(
        value=value_of(pairs[0]), reason="paired",
        used=(arc.id, rl.id, rr.id),
        detail={**counts, "dy_spaces": round(dy, 3),
                "dx_spaces": round(dx, 3),
                # ⚠️ ROADMAP 2.166, RECORDED NOT ACTED ON: whether the joined system curve's anchors name this pair
                "system_arc": (None if sysarc is None else {
                    "shape": str(sysarc.value),
                    "agrees": [sysarc.detail.get("anchor_left"), sysarc.detail.get("anchor_right")]
                              == [rl.subject.to_key(), rr.subject.to_key()]}),
                # ⚠️ RECORDED, NOT GATED: how far the arc sits from its pair
                # in y. The window is the legacy 3 head heights; the Litolff
                # crops show false `tie` boxes on a staff line 2-3 spaces from
                # the pair they flank, so this is what a tighter window would
                # be priced from.
                "arc_dy_spaces": round(abs(
                    arc_yc - (_head_yc(heads, rl) + _head_yc(heads, rr)) / 2)
                    / avg_h, 3),
                "crosses_barline": il != ir,
                "home_staff": home})


#: ROADMAP 2.252 r2 (flag `OMR_TIE_PAIR_ARC_SIDE`, default ON since 2026-11-02): a tie over a DYAD whose flank search admits one same-position pair
#: per chord member (Sean's 2.252 tiles 3, 7, 10, 12: the narrowing `more_than_one_pair`, nothing written) is the pair on the ARC'S OWN
#: SIDE -- Sean 2.75 (page-facts): an arc ABOVE its notes joins the top note at each end, an arc BELOW joins the bottom note; each
#: member's tie is its own arc (2.252: two printed arcs, two ties). Decided only where the arc's centre lies outside the pairs'
#: positions (above the highest pair or below the lowest) and that extreme position holds exactly one pair; anything else still narrows.
TIE_ARC_SIDE_ENV = "OMR_TIE_PAIR_ARC_SIDE"


def tie_arc_side_enabled() -> bool:
    """`OMR_TIE_PAIR_ARC_SIDE` (ROADMAP 2.252 r2), default ON since 2026-11-02; an explicit 0/false/no/off disables."""
    return os.environ.get(TIE_ARC_SIDE_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def _pair_on_the_arcs_side(pairs: Sequence[tuple], arc_yc: float) -> Optional[tuple]:
    """Of `adjudicate_tie_pair`'s same-position pairs `(dx, dy, rl, rr, il, ir, yl, yr)`, the one at the extreme position on the
    arc's side (page y grows downward), or None where the arc is not wholly to one side or two pairs share that position."""
    ys = [((p[6] + p[7]) / 2.0, p) for p in pairs]
    top, bottom = min(y for y, _ in ys), max(y for y, _ in ys)
    if bottom - top <= 0:
        return None
    tol = 0.25 * (bottom - top)
    if arc_yc < top:
        pick = [p for y, p in ys if y - top <= tol]
    elif arc_yc > bottom:
        pick = [p for y, p in ys if bottom - y <= tol]
    else:
        return None
    return pick[0] if len(pick) == 1 else None


def _head_yc(heads, row) -> float:
    return next(h[3] for h in heads if h[0] is row)


def _is_relocated_copy(subject, owner_value) -> bool:
    from ..adjudicate import is_relocated_copy
    return is_relocated_copy(subject, owner_value)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.27 — a candidate `glyph_owner` has already handed to the
# neighbour is not this staff's to attach a mark to.
#
# The measure cell is padded 4-6 staff spaces (CLAUDE.md §10) and on a
# conductor's page that reaches the next staff's ink, so `articulation_
# owner`, `fermata_owner` and `ornament_owner` each pick their carrier from
# EVERY `Q.GLYPH_BOX` row in the mark's own cell -- including a notehead (or
# rest) whose ink is really the neighbour staff's, caught in this cell's pad.
# `adjudicate_glyph_owner` already asks "whose is this" for exactly that
# population (`subjects_from=Q.GLYPH_BAND_DISTANCE`, the CONTESTED glyphs
# only) and stamps a DECIDED verdict on it -- these three decisions simply
# never read it (`grep GLYPH_OWNER` on their old `wants=` returned nothing).
# That is CLAUDE.md's "value existed and nothing read it" class, not a new
# rule: `adjudicate_dynamic` (`adjudicators/text.py`) already reads
# `Q.GLYPH_OWNER` this same way for a margin-label letter, and this mirrors
# its exact test (`owned_by` compared against `home`, an uncontested
# candidate's missing verdict falling through unchanged).
# ─────────────────────────────────────────────────────────────────────────────


def _owned_by_a_different_staff(ev: Evidence, row: Any, home: str) -> bool:
    """A DECIDED `Q.GLYPH_OWNER` verdict on this candidate names a staff
    other than `home`.

    NEVER relocates a glyph and never decides ownership from pad position
    alone (CLAUDE.md §10) -- it only refuses to treat a candidate `glyph_
    owner` has already DECIDED belongs elsewhere as if it were this staff's.
    Only a DECIDED value moves a candidate out of consideration (CLAUDE.md
    rule 6, connect never guess): a NARROWED or ABSTAINED ownership contest,
    or a candidate never contested at all (no verdict, `owner is None`), is
    left exactly as before -- `owned_by` then falls back to `home`, the same
    fallback `adjudicate_dynamic` uses.
    """
    owner = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
    owned_by = owner.value if owner is not None and owner.value else home
    return owned_by != home


#: ROADMAP 2.12f ROUND 2. Two heads whose edge gaps to a mark differ by less than
#: this many NOTEHEAD HEIGHTS are "about equally near", and the geometry cannot
#: choose between them.
#:
#: DERIVED, NOT SWEPT: the smallest legitimate difference between two stacked
#: heads' gaps is ONE STAFF STEP (half a staff space) -- 0.38 of a head height at
#: the ~1.3 heights-per-space the detector's boxes measure (Brahms, whole
#: movement). A tolerance under half of that never turns a real chord step into a
#: tie, and sits above the detector's own box noise.
ARTIC_TIE_HEAD_HEIGHTS = 0.25

#: ROADMAP 2.12f ROUND 2. Heads within this many NOTEHEAD WIDTHS of one another
#: in x are ONE COLUMN, for deciding whether two voices share it (opposite stems).
#: DERIVED: a second's two heads touch and stand exactly one head width apart, and
#: the next column is two or more away; 1.1 allows 10 % for box noise.
ARTIC_COLUMN_HEAD_WIDTHS = 1.1


def _artic_vertical(my: float, y0: float, y1: float,
                    head_y: float, head_h: float) -> Tuple[str, float]:
    """`(side, gap)` of an articulation against ONE notehead, in the cell's own
    canonical frame -- a mark and the head beside it were cut from ONE cell, so
    the difference of two y values is a LOCAL measurement (CLAUDE.md §10), no
    staff-wide value involved.

    `side` is `"above"`, `"below"` or `"level"`: level when the mark's centre
    stands inside the head's own vertical extent, which an articulation never
    does (it is printed against the head, not on it) -- so neither side is
    claimed. `gap` is the signed edge-to-edge distance in canonical pixels
    (negative where the two boxes overlap).

    ⚠️ LARGER CANONICAL y IS LOWER ON THE PAGE, so ABOVE has the smaller y.
    """
    head_bottom = head_y + head_h
    if my < head_y:
        return "above", head_y - y1
    if my > head_bottom:
        return "below", y0 - head_bottom
    # inside the head's extent: report the gap towards the nearer edge
    if my < head_y + head_h / 2.0:
        return "level", head_y - y1
    return "level", y0 - head_bottom


#: ROADMAP 2.12f ROUND 2. Two detections of ONE physical glyph (a mark standing in
#: the gap between two staves is cut into BOTH staves' padded cells) share most
#: of their page box; two different marks of one bar are at least a mark-width
#: apart in x, so their boxes do not overlap at all.
ARTIC_TWIN_IOU_MIN = 0.3


def _boxes_are_one_ink(a, b) -> bool:
    """Same physical glyph, two detections: page-pixel boxes `[x0, y0, x1, y1]`
    that overlap by `ARTIC_TWIN_IOU_MIN`, or whose centres sit within half the
    larger box's size on each axis. PAGE pixels, because a canonical cell
    coordinate cannot answer a cross-staff question (CLAUDE.md §10)."""
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1])
             - inter)
    if union > 0 and inter / union >= ARTIC_TWIN_IOU_MIN:
        return True
    w = max(a[2] - a[0], b[2] - b[0])
    h = max(a[3] - a[1], b[3] - b[1])
    return (abs((a[0] + a[2]) / 2.0 - (b[0] + b[2]) / 2.0) <= 0.5 * w
            and abs((a[1] + a[3]) / 2.0 - (b[1] + b[3]) / 2.0) <= 0.5 * h)


def _same_ink_twins(ev: Evidence, mark: Any) -> List[str]:
    """Glyph keys of the OTHER articulation marks of this system, in OTHER cells,
    whose page box is the same ink as this mark's.

    ⚠️ A GATHER FACT AND NOT A VERDICT, and it is recorded rather than searched
    on. A measure cell is padded ~4 staff spaces and reaches the neighbour
    staff's ink (CLAUDE.md §10), so a mark in the gap is routinely detected a
    SECOND time in the neighbour's cell. Where that twin is DECIDED the mark IS
    owned -- via the neighbour's cell -- and the `no_notehead` in this cell is the
    TRUE statement. Nothing here searches across staves, and nothing relocates a
    mark: a resolved cross-staff contest DROPS the loser (§10). Measured on Brahms
    1 (whole movement): 328 of the 461 abstained marks, and 110 of the 127 with a
    head on the declared side in another staff, have a DECIDED twin.
    """
    box = (mark.detail or {}).get("bbox_page_px")
    if not box:
        return []
    mine = ev.subject.at(Kind.CELL).to_key()
    twins = []
    for r in ev.rows(Q.ARTICULATION_MARK, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=ev.subject.at(Kind.SYSTEM)):
        if r.subject.at(Kind.CELL).to_key() == mine:
            continue
        other = (r.detail or {}).get("bbox_page_px")
        if other and _boxes_are_one_ink(box, other):
            twins.append(r.subject.to_key())
    return sorted(twins)


#: ── ROADMAP 2.12m, the articulation at the TIP of a long chord stem ──────────
#:
#: Sean (DECISIONS 2026-10-10, on 2.12f tile 6): the notehead-side rule fails
#: *"if ... the stem is very long because it has multiple notes and one of the
#: notes is far away from the staff - then it will go closer to the notes"*. The
#: mark then sits at the stem's TIP, on the stem side, near the staff.
#:
#: A head "far from the staff" is one on a LEDGER position on the notehead side:
#: in `Q.NOTEHEAD_STAFF_POSITION`'s half-steps (top line 0, bottom line 8) the
#: first ledger below is 10 and above is -2, so the cut is half a step inside
#: each -- a head in the first space outside the staff (9 / -1) needs no ledger
#: and its chord's stem is an ordinary one. DERIVED from the grid, not swept.
ARTIC_LEDGER_POSITION_BELOW = 9.5
ARTIC_LEDGER_POSITION_ABOVE = -1.5

#: How far beyond the stem's tip the mark's NEAR edge may stand, in STAFF SPACES
#: (`Q.CELL_STAFF_SPACE`, the cell's own unit). CONVENTION ASSUMED, NOT MEASURED:
#: LilyPond pads a script 0.20 spaces off its support (`default-script-alist`,
#: `padding . 0.20`) and 0.25 off the staff (`Script.staff-padding`); a small
#: articulation is quantised into the next free space (Dorico, registry C51's
#: neighbour). One space is twice the larger padding plus a half-space quantum
#: and is still less than the 2-space gap at which a mark reads as unattached.
#: WHAT WOULD FALSIFY IT: Sean's tile-6 class of marks measured on the plates
#: (Mac readjudicate) standing beyond 1 space of a read tip.
ARTIC_STEM_TIP_MAX_GAP_SPACES = 1.0

#: The mark's x-centre within this many NOTEHEAD WIDTHS of the stem's centre.
#: A stem-side mark is centred on the stem (staccato: Dorico, LilyPond
#: `toward-stem-shift 1.0`) or on the head, whose centre stands half a head from
#: its stem -- both inside one head width.
ARTIC_STEM_TIP_MAX_DX_HEAD_WIDTHS = 1.0


def _note_stems_join() -> bool:
    from .. import note_stems as _NST_          # read at call time: `note_stems` is imported by the readers this module serves
    return _NST_.join_enabled()


def _long_chord_stem_tip(ev: Evidence, head, direction: str, heads, *,
                         mx: float, y0: float, y1: float, my: float,
                         nh_width: float, cell):
    """ROADMAP 2.12m: is this mark at the TIP of `head`'s stem, a long CHORD stem
    reaching a ledger head on the notehead side? Returns `(ok, why, detail)`;
    `why` names the first condition that failed (or `"ok"`).

    POSITIVE EVIDENCE ONLY (CLAUDE.md rules 6 and 8): every condition is a READ
    row -- the stem's extent (`Q.STEM`, attached exactly as `Q.STEM_DIRECTION`
    attaches it, by `rhythm._stems_on`), each chord head's own position
    (`Q.NOTEHEAD_STAFF_POSITION`), the unit (`Q.CELL_STAFF_SPACE`). A missing
    row is a failed condition, never a default.

    ⚠️ THE CELL'S CANONICAL FRAME, as the rest of this decision: the mark, the
    stem and the heads were cut from ONE cell, so the tip-to-mark distance is a
    local difference of two y values (CLAUDE.md §10). The far head's position is
    the cell's own staff grid, which is what `Q.NOTEHEAD_STAFF_POSITION` reads.
    """
    # Imported here: `rhythm` imports this module at load time.
    from . import rhythm as _rhythm

    sp_rows = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS,
                      subject=cell)
    space = float(sp_rows[-1].value) if sp_rows else 0.0
    if space <= 0.0:
        return False, "no_staff_space", {}
    hbox = _rhythm._xywh_head(head.value)
    stems = ev.rows(Q.STEM, scope=Scope.SELF_AND_ANCESTORS, subject=cell)
    mine = _rhythm._stems_on(hbox, stems) if hbox else []
    if len(mine) != 1:
        return False, ("no_stem_row" if not mine else "several_stems"), {}
    stem = mine[0]
    sx, sy, sw, sh = _rhythm._xywh(stem)
    chord = [h for h in heads if _rhythm._xywh_head(h.value) is not None
             and _rhythm._boxes_overlap(_rhythm._xywh_head(h.value),
                                        (sx, sy, sw, sh))]
    detail = {"stem_row": stem.id, "chord_heads": len(chord)}
    if len(chord) < 2:
        return False, "not_a_chord", detail
    far, far_pos = None, None
    for h in chord:
        pr = ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=h.subject)
        if not pr:
            continue
        pos = float(pr[-1].value)
        beyond = (pos >= ARTIC_LEDGER_POSITION_BELOW if direction == "up"
                  else pos <= ARTIC_LEDGER_POSITION_ABOVE)
        if beyond and (far_pos is None or abs(pos - 4.0) > abs(far_pos - 4.0)):
            far, far_pos = h, pos
    if far is None:
        return False, "no_ledger_head_on_stem", detail
    detail.update(far_head=far.subject.to_key(), far_head_position=far_pos)
    # ⚠️ LARGER CANONICAL y IS LOWER: an up stem's tip is its TOP.
    if direction == "up":
        tip = sy
        beyond_tip = my < tip
        gap = tip - y1
    else:
        tip = sy + sh
        beyond_tip = my > tip
        gap = y0 - tip
    gap_spaces = gap / space
    dx_stem = abs(mx - (sx + sw / 2.0))
    detail.update(tip_gap_spaces=gap_spaces,
                  dx_stem_head_widths=(dx_stem / nh_width) if nh_width else None)
    if (not beyond_tip or gap_spaces > ARTIC_STEM_TIP_MAX_GAP_SPACES
            or dx_stem > ARTIC_STEM_TIP_MAX_DX_HEAD_WIDTHS * nh_width):
        return False, "mark_not_at_stem_tip", detail
    return True, "ok", detail


#: ── ROADMAP 2.12m, the OTHER staff's bar is empty ───────────────────────────
#:
#: Sean (DECISIONS 2026-10-10): *"when the other system in question has an empty
#: measure then it has to belong to the one with notes in it"*. The other staff
#: is the one on the mark's declared side. EMPTY IS READ, NEVER DEFAULTED (rule
#: 8): no notehead in that bar is that staff's, AND its own cell holds the
#: measure rest. A bar with nothing read, or only a shorter rest, is "cannot
#: tell" -- a missed head reads exactly like an empty bar.
ARTIC_EMPTY_BAR_REST = "restWhole"


def _other_staff_bar(ev: Evidence, suffix_side: str, cell) -> Tuple[str, str]:
    """`(state, staff_key)` for the bar, in the staff on the mark's declared
    side, at this cell's bar: `empty`, `has_notes` or `no_measure_rest`.

    A notehead is that staff's when a DECIDED `Q.GLYPH_OWNER` names it, or --
    undecided -- when it is filed in that staff's cell (an open contest is not
    proof the head is elsewhere). The measure rest counts only in that staff's
    own cell and only if no decided owner moves it away.
    """
    st = cell.staff + (-1 if suffix_side == "above" else 1)
    if st < 0:
        return "no_measure_rest", ""
    key = R.staff(cell.page, cell.system, st).to_key()
    rest = False
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell.at(Kind.SYSTEM)):
        if r.subject.cell != cell.cell or not isinstance(r.value, (list, tuple)):
            continue
        if (r.detail or {}).get("category") == "notehead":
            ov = ev.verdict(Q.GLYPH_OWNER, subject=r.subject)
            owner = (ov.value if ov is not None and ov.outcome is Outcome.DECIDED
                     and ov.value else r.subject.at(Kind.STAFF).to_key())
            if owner == key:
                return "has_notes", key
        elif (r.subject.staff == st and str(r.value[0]) == ARTIC_EMPTY_BAR_REST
              and not _owned_by_a_different_staff(ev, r, key)):
            rest = True
    return ("empty" if rest else "no_measure_rest"), key


@decision(
    quantity=Q.ARTICULATION_OWNER,
    composed_from=(Q.ARTICULATION_MARK, Q.GLYPH_BOX, Q.GLYPH_OWNER,
                   Q.STEM_DIRECTION, Q.STEM, Q.NOTEHEAD_STAFF_POSITION,
                   Q.CELL_STAFF_SPACE,
                   # ROADMAP 2.641 (`OMR_MARK_OWNER_LOOKS_AT_THE_NEIGHBOURING_STAFF`, LANDED ON 2026-12-24): read only by the neighbouring-staff look
                   Q.STAFF_LINES, Q.GLYPH_STROKES, Q.PAGE_MARK, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
                   Q.NOTEHEAD_STAFF_POSITION_INK, Q.FAR_HEAD_LEDGER_POSITION),
    scope=Kind.GLYPH,
    wants=(Q.ARTICULATION_MARK, Q.GLYPH_BOX, Q.GLYPH_OWNER, Q.STEM_DIRECTION,
           Q.STEM, Q.NOTEHEAD_STAFF_POSITION, Q.CELL_STAFF_SPACE,
           Q.STAFF_LINES, Q.GLYPH_STROKES, Q.PAGE_MARK, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD,
           Q.NOTEHEAD_STAFF_POSITION_INK, Q.FAR_HEAD_LEDGER_POSITION),
    subjects_from=Q.ARTICULATION_MARK,
    reasons=("nearest_on_notehead_side", "heads_about_equally_near",
             "no_notehead", "no_side_declared", "no_evidence",
             "owned_by_another_staff", "level_with_head",
             "stem_direction_unread", "stem_contradicts_class_side",
             "stem_tip_of_long_chord", "other_staff_bar_empty",
             "note_on_the_neighbouring_staff"),
    mode=Mode.ADDITIVE,
)
def adjudicate_articulation_owner(ev: Evidence) -> Ruling:
    """Which notehead a staccatissimo, accent, marcato or tenuto is printed
    against: the NEAREST head whose NOTEHEAD side faces the mark.

    THE RULE (Sean, DECISIONS 2026-10-09 -- confirmed, not assumed): an
    articulation sits on the notehead side, opposite the stem. Stem up -> the mark
    is below the head; stem down -> above. With two voices on one staff (opposite
    stems in one column) it goes on the STEM side instead. The mark's owner is the
    nearest head, measured locally, for which that holds.

    TWO READERS, BOTH RECORDED. The class SUFFIX (the detector: the side the mark
    is printed on) and the STEM direction (the CV rung: `Q.STEM_DIRECTION`) are
    different readers. The suffix still GATES the candidates -- only a head the
    mark stands on the declared side of is considered -- because Sean found it
    right on every real articulation (10 of 10), and because where it excludes
    every head in the cell the head is in the NEIGHBOUR staff and `no_notehead` is
    the true statement. The stem convention SELECTS among the candidates. Where
    the two readers disagree, or the stem is unread, or two heads qualify about
    equally, the mark abstains or narrows with a reason word and is never given to
    the head nearest in x (CLAUDE.md rule 8):

      `stem_contradicts_class_side`  every candidate's stem is read and puts the
                                     mark on its STEM side (a single voice);
                                     `detail.long_chord_stem` names why 2.12m's
                                     exception did not apply
      `stem_tip_of_long_chord`       DECIDED (ROADMAP 2.12m, Sean 2026-10-10,
                                     tile 6): that stem side IS the convention
                                     -- the nearest candidate's stem is a chord
                                     stem reaching a LEDGER head on the notehead
                                     side and the mark stands at its tip
                                     (`_long_chord_stem_tip`)
      `stem_direction_unread`        the nearest candidates' stems are unread
      `heads_about_equally_near`     NARROWED: two candidates within
                                     `ARTIC_TIE_HEAD_HEIGHTS` of one another

    THE X WINDOW IS A GATE, NOT THE SELECTOR. `_ARTIC_MAX_DX_NOTEHEAD_WIDTHS` is
    imported (swept over eight engraved works onto a flat plateau); it bounds
    which heads are in the mark's column. WHICH head of the column is decided by
    edge gap -- the old pick was nearest in x and took the head ~3 heights away
    in 126 of 802 decided Brahms marks (Sean, tiles 7, 9, 10: all wrong, the mark
    belongs to the head it touches).

    ⚠️ THE UNIT IS A NOTEHEAD, NOT THE MARK'S OWN BOX: the median width for x and
    the median height for y, so one merged or clipped detection does not set the
    limit for the whole cell.

    ⚠️ THE CELL'S OWN CANONICAL FRAME IS CORRECT HERE. An articulation and the head
    it names were cut from ONE cell, so a difference of two y values is a LOCAL
    measurement (CLAUDE.md §10). It is `arc_owner`, which asks about OTHER staves,
    that needs page pixels. A mark whose head is in the neighbour staff is
    detected a second time in that staff's cell: `same_ink_twins` records it.

    ⚠️ `Q.STEM_DIRECTION` IS READ AS A VERDICT, so it must precede this decision in
    `adjudicate.ORDER` (it does since 2.12f round 2); decided later it would read
    as a hole on every head.

    ⚠️ `no_side_declared` HAS ZERO REACH on both plates: the coarse spellings
    `class_aliases.COARSER_THAN_CANONICAL` records carry no side and never appear.
    """
    marks = ev.rows(Q.ARTICULATION_MARK)
    if not marks:
        return Ruling.abstain("no_evidence")
    mark = marks[0]
    kind = _legacy_articulation.articulation_kind(str(mark.value))
    if kind is None:
        # The class names no side, or names a mark outside the five MusicXML
        # articulations the legacy rule exports. Recorded as its own reason:
        # "I could not read this mark" and "there was no notehead for it" send
        # the next reader to different places.
        return Ruling.abstain("no_side_declared",
                              detector_class=str(mark.value))
    name, above = kind
    suffix_side = "above" if above else "below"
    twins = _same_ink_twins(ev, mark)

    cell = ev.subject.at(Kind.CELL)
    home = ev.subject.at(Kind.STAFF).to_key()

    def neighbour_or(reason: str, **today):
        """ROADMAP 2.641 (`OMR_MARK_OWNER_LOOKS_AT_THE_NEIGHBOURING_STAFF`, LANDED ON 2026-12-24): before abstaining because nothing of THIS staff
        stands in the column on the mark's side, ask the neighbouring staff on that side for the note the mark's own ink stands at
        (`neighbour_staff_owner.articulation_on_the_neighbouring_staff`). A mark the neighbour boxed itself (a same-ink twin) is that
        cell's to decide and is never looked for here. Unset: today's abstention, byte for byte."""
        if not _neighbour.enabled() or twins:
            return Ruling.abstain(reason, **today)

        def stem(h):
            v = ev.verdict(Q.STEM_DIRECTION, subject=h.subject)
            return v.value if (v is not None and v.outcome is Outcome.DECIDED and v.value in ("up", "down")) else None
        me = ev.subject
        line_rows = {k: ev.rows(Q.STAFF_LINES, subject=R.staff(me.page, me.system, k))
                     for k in (me.staff - 1, me.staff, me.staff + 1) if k >= 0}
        look = _neighbour.articulation_on_the_neighbouring_staff(
            ev, mark, suffix_side, name, stem_of=stem,
            max_dx_widths=_legacy_articulation._ARTIC_MAX_DX_NOTEHEAD_WIDTHS, staff_line_rows=line_rows)
        h = look.pop("head")
        if h is None:
            return Ruling.abstain(reason, **today, neighbouring_staff=look)
        return Ruling(
            value=h.subject.to_key(), reason="note_on_the_neighbouring_staff",
            used=(mark.id, h.id),
            detail={"articulation": name, "suffix_side": suffix_side,
                    "measured_side": suffix_side, "stem_direction": look.get("stem_direction"),
                    "notehead_side": suffix_side, "stem_rule": "neighbouring_staff",
                    "two_voice": False, "shared_head": False,
                    "same_ink_twins": twins, "detector_class": str(mark.value),
                    "confidence": mark.score, "home_reason": reason,
                    "neighbouring_staff": look})

    all_heads = [r for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                                    subject=cell)
                 if (r.detail or {}).get("category") == "notehead"
                 and isinstance(r.value, (list, tuple)) and len(r.value) >= 5]
    if not all_heads:
        return neighbour_or("no_notehead", articulation=name,
                            suffix_side=suffix_side, same_ink_twins=twins)
    # ⚠️ ROADMAP 2.27: a candidate `glyph_owner` already DECIDED belongs to the
    # neighbour staff is dropped BEFORE the side/distance test ever sees it --
    # reported apart from `no_notehead` so a mark with nothing of its own in this
    # cell can be told from one whose only candidates are the neighbour's ink.
    heads = [r for r in all_heads if not _owned_by_a_different_staff(ev, r, home)]
    if not heads:
        return neighbour_or("owned_by_another_staff", articulation=name,
                            n_candidates=len(all_heads), same_ink_twins=twins)

    # ⚠️ THE MEDIAN NOTEHEAD WIDTH, exactly as the legacy pass takes it -- one
    # clipped or merged detection must not set the limit for the whole cell --
    # and the median HEIGHT in the other axis.
    widths = sorted(float(h.value[3]) for h in heads)
    nh_width = widths[len(widths) // 2] or 1.0
    limit = nh_width * _legacy_articulation._ARTIC_MAX_DX_NOTEHEAD_WIDTHS
    heights = sorted(float(h.value[4]) for h in heads)
    nh_height = heights[len(heights) // 2] or 1.0

    mx = (float(mark.detail.get("x0", 0.0))
          + float(mark.detail.get("x1", 0.0))) / 2.0
    y0 = float(mark.detail.get("y0", 0.0))
    y1 = float(mark.detail.get("y1", 0.0))
    my = (y0 + y1) / 2.0

    # Every head in the mark's column, with where the mark stands against it.
    # ⚠️ LARGER CANONICAL y IS LOWER ON THE PAGE (`_artic_vertical`).
    window = []                                  # (dx, head, side, gap)
    for h in heads:
        _cls, hx, hy, hw, hh = h.value[:5]
        dx = abs(mx - (float(hx) + float(hw) / 2.0))
        if dx > limit:
            continue
        side, gap = _artic_vertical(my, y0, y1, float(hy), float(hh))
        window.append((dx, h, side, gap))
    near_any = min(window, key=lambda w: abs(w[3]), default=None)

    base = {"articulation": name, "suffix_side": suffix_side,
            "same_ink_twins": twins, "detector_class": str(mark.value)}

    def empty_bar_owner(row, was, ob, okey):
        """Sean 2026-10-10: the other staff's bar is EMPTY, so the mark is this
        staff's -- given to the head the stem reason was about."""
        g, dx, h, side, sd, tv = row[:6]
        return Ruling(
            value=h.subject.to_key(), reason="other_staff_bar_empty",
            used=(mark.id, h.id),
            detail={"articulation": name, "suffix_side": suffix_side,
                    "measured_side": side, "stem_direction": sd,
                    "notehead_side": (None if sd is None else
                                      "below" if sd == "up" else "above"),
                    "stem_rule": "other_staff_bar_empty", "two_voice": tv,
                    "shared_head": False, "was": was,
                    "other_staff": okey, "other_staff_bar": ob,
                    "gap_head_heights": g / nh_height,
                    "dx_canonical_px": dx,
                    "dx_notehead_widths": (dx / nh_width) if nh_width else None,
                    "same_ink_twins": twins,
                    "detector_class": str(mark.value),
                    "confidence": mark.score})
    if near_any is not None:
        base.update(nearest_head=near_any[1].subject.to_key(),
                    measured_side=near_any[2],
                    gap_head_heights=near_any[3] / nh_height)
        if near_any[2] == "level":
            # ⚠️ A mark centred inside a head's own vertical extent is neither
            # above nor below it, and an articulation never overlaps the head it
            # is printed against. It abstains; no farther head is given it.
            return Ruling(value=None, reason="level_with_head",
                          used=(mark.id, near_any[1].id), detail=base)

    # THE CLASS GATES the candidates: heads the mark stands on the declared side
    # of. None in this cell -> the head is not in this cell (Sean, tiles 1, 2, 5,
    # 11: the class was right and the head is in the NEXT staff), and the old,
    # true `no_notehead` stands. The measurement stays in the detail.
    cands = [w for w in window if w[2] == suffix_side]
    if not cands:
        return neighbour_or("no_notehead", notehead_width=nh_width,
                            limit_canonical_px=limit, **base)

    def stem_of(h):
        v = ev.verdict(Q.STEM_DIRECTION, subject=h.subject)
        if v is not None and v.outcome is Outcome.DECIDED \
                and v.value in ("up", "down"):
            return v.value
        return None

    def other_voice(h, direction) -> bool:
        """Another head in this head's column whose stem points the OTHER way."""
        cx = float(h.value[1]) + float(h.value[3]) / 2.0
        for o in heads:
            if o is h:
                continue
            ox = float(o.value[1]) + float(o.value[3]) / 2.0
            if abs(ox - cx) <= ARTIC_COLUMN_HEAD_WIDTHS * nh_width:
                od = stem_of(o)
                if od is not None and od != direction:
                    return True
        return False

    def both_ways(h) -> bool:
        """ONE head carrying a stem UP and a stem DOWN (`Q.STEM_DIRECTION`
        abstained `stems_disagree` on exactly those two answers). Sean,
        DECISIONS 2026-10-10: *"When one note has stems going up and down it is
        always 2 voices"* -- so each side of the head is a stem side, and a mark
        on either side is that head's (2.12m, tile 7)."""
        v = ev.verdict(Q.STEM_DIRECTION, subject=h.subject)
        if v is None or v.outcome is not Outcome.ABSTAINED:
            return False
        if _note_stems_join() and v.reason == "no_one_note_stem":
            # ROADMAP 2.687 round 5: with the join ON the same fact is said by the stems' own ink -- an up stem and a down stem both leave this head
            # (`note_stems.head_stem_ruling`). NEVER two stems at a head for any other reason. Brahms p14 Horns bar 263, 267: his accents were lost.
            return (v.detail or {}).get("note_stems") == "unison_two_voices"
        return (v.reason == "stems_disagree"
                and set((v.detail or {}).get("answers") or ()) == {"up", "down"})

    rows = []                         # (gap, dx, head, side, stem, two_voice, state)
    shared = set()                    # heads carrying both voices' stems
    for dx, h, side, gap in cands:
        sd = stem_of(h)
        if sd is None and both_ways(h):
            # The voice whose stem points AT the mark: its stem side.
            shared.add(id(h))
            rows.append((gap, dx, h, side, "up" if suffix_side == "above"
                         else "down", True, "ok"))
            continue
        if sd is None:
            rows.append((gap, dx, h, side, None, False, "unread"))
            continue
        tv = other_voice(h, sd)
        notehead_side = "below" if sd == "up" else "above"
        required = (("above" if sd == "up" else "below") if tv
                    else notehead_side)
        rows.append((gap, dx, h, side, sd, tv,
                     "ok" if suffix_side == required else "against"))

    if _note_stems_join() and rows:
        # ROADMAP 2.687 round 5 (built OFF): A HEAD WHOSE STEM IS UNREAD, FARTHER FROM THE MARK THAN A NEAREST HEAD WHOSE STEM IS READ, DOES NOT SILENCE
        # IT -- the mark at the tip of a chord's stem is asked of that chord (2.12m).  Brahms page 5, Violin II bar 89: his accent at the stem's tip was
        # silenced by a "head" box on an augmentation dot four heads away.  NEVER an unread head nearer than, or about as near as, the nearest.
        near0 = min(rows, key=lambda r: r[0])
        if near0[6] == "against" and not any(r[6] == "ok" for r in rows):
            rows = [r for r in rows if r[6] != "unread" or r[0] <= near0[0] + ARTIC_TIE_HEAD_HEIGHTS * nh_height]
    live = sorted((r for r in rows if r[6] != "against"), key=lambda r: r[0])
    if not live:
        g, _dx, h, _s, sd, tv, _st = min(rows, key=lambda r: r[0])
        # ⚠️ ROADMAP 2.12m (Sean, DECISIONS 2026-10-10, case (b)): the mark is
        # on the STEM side of a single voice. Where the NEAREST candidate's stem
        # is a long CHORD stem reaching a ledger head on the notehead side and
        # the mark stands at that stem's TIP, the mark is the chord's. Two
        # voices (case (a)) never reach here as "against" on the stem side --
        # `required` above already puts their mark there. Every failed
        # condition keeps the old abstention and is named.
        why, chord_detail = "two_voice", {}
        if not tv:
            ok, why, chord_detail = _long_chord_stem_tip(
                ev, h, sd, heads, mx=mx, y0=y0, y1=y1, my=my,
                nh_width=nh_width, cell=cell)
            if ok:
                return Ruling(
                    value=h.subject.to_key(), reason="stem_tip_of_long_chord",
                    used=(mark.id, h.id, chord_detail["stem_row"]),
                    detail={"articulation": name,
                            "suffix_side": suffix_side,
                            "measured_side": suffix_side,
                            "stem_direction": sd,
                            "notehead_side": "below" if sd == "up" else "above",
                            "stem_rule": "long_chord_stem",
                            "two_voice": False,
                            "gap_head_heights": g / nh_height,
                            "dx_canonical_px": _dx,
                            "dx_notehead_widths": (_dx / nh_width) if nh_width else None,
                            "same_ink_twins": twins,
                            "detector_class": str(mark.value),
                            "confidence": mark.score,
                            **chord_detail})
        ob, okey = _other_staff_bar(ev, suffix_side, cell)
        tol0 = ARTIC_TIE_HEAD_HEIGHTS * nh_height
        if ob == "empty" and sum(1 for r in rows if r[0] <= g + tol0) == 1:
            return empty_bar_owner(min(rows, key=lambda r: r[0]),
                                   "stem_contradicts_class_side", ob, okey)
        return Ruling(
            value=None, reason="stem_contradicts_class_side",
            used=(mark.id, h.id),
            detail={**base, "nearest_head": h.subject.to_key(),
                    "other_staff_bar": ob, "other_staff": okey,
                    "measured_side": suffix_side,
                    "gap_head_heights": g / nh_height,
                    "stem_direction": sd,
                    "notehead_side": "below" if sd == "up" else "above",
                    "two_voice": tv,
                    "long_chord_stem": why,
                    **{f"long_chord_{k}": v for k, v in chord_detail.items()}})

    # Heads about as near as the nearest live one: the geometry cannot separate
    # them. A nearer head whose stem is UNREAD is among them -- it may be the
    # owner, and giving the mark to a farther head that qualifies is the far pick
    # Sean found wrong.
    tol = ARTIC_TIE_HEAD_HEIGHTS * nh_height
    near = [r for r in live if r[0] <= live[0][0] + tol]
    if not any(r[6] == "ok" for r in near):
        g, _dx, h, _s, _sd, _tv, _st = near[0]
        ob, okey = _other_staff_bar(ev, suffix_side, cell)
        if ob == "empty" and len(near) == 1:
            return empty_bar_owner(near[0], "stem_direction_unread", ob, okey)
        return Ruling(
            value=None, reason="stem_direction_unread",
            used=(mark.id, h.id),
            detail={**base, "nearest_head": h.subject.to_key(),
                    "other_staff_bar": ob, "other_staff": okey,
                    "measured_side": suffix_side,
                    "gap_head_heights": g / nh_height,
                    "n_unread_nearest": len(near)})
    if len(near) > 1:
        return Ruling.narrow(
            [R.Candidate(r[2].subject.to_key(), -r[0] / nh_height)
             for r in near],
            "heads_about_equally_near",
            used=(mark.id,) + tuple(r[2].id for r in near),
            **{**base, "unread_in_tie": [r[2].subject.to_key() for r in near
                                         if r[6] == "unread"]})

    g, dx, head, side, sd, tv, _st = near[0]
    return Ruling(
        value=head.subject.to_key(), reason="nearest_on_notehead_side",
        used=(mark.id, head.id),
        # ⚠️ THE KIND TRAVELS WITH THE OWNER. The quantity names the NOTEHEAD, and
        # an exporter holding only that would have to re-read the mark's class to
        # know whether to write `<staccato/>` or `<accent/>` -- the re-derivation
        # this stage exists to remove. BOTH READERS TRAVEL TOO: the class's side
        # and the stem's, so a disagreement is countable downstream.
        detail={"articulation": name,
                "suffix_side": suffix_side,
                "measured_side": side,
                "stem_direction": sd,
                "notehead_side": "below" if sd == "up" else "above",
                "stem_rule": "stem_side" if tv else "notehead_side",
                "two_voice": tv,
                "shared_head": id(head) in shared,
                "gap_head_heights": g / nh_height,
                "dx_canonical_px": dx,
                "dx_notehead_widths": (dx / nh_width) if nh_width else None,
                "same_ink_twins": twins,
                "detector_class": str(mark.value),
                "confidence": mark.score})


#: ── ROADMAP 2.12m, one printed mark with two owners ─────────────────────────
#:
#: Sean (2026-10-11): *"Drop the losing owner."* A mark between two staves is
#: detected once in each staff's padded cell, and each copy is decided on its
#: own cell; where both decide on DIFFERENT heads the mark is written twice.
#: The order in which a copy's rule outranks its twin's: the more specific rule
#: was decided on more evidence about that column. CONVENTION ASSUMED / WHAT
#: WOULD FALSIFY IT: a contest Sean gives to the lower-ranked copy / NOT
#: CONFIRMED beyond his tiles 1 (long chord stem beat notehead side) and 7
#: (shared head beat long chord stem) of `out/print/2.12m-review/`.
def _twin_rank(v) -> int:
    d = v.detail or {}
    rule = d.get("stem_rule")
    if rule == "other_staff_bar_empty" or d.get("shared_head"):
        return 3                      # Sean: "has to" / "always"
    if rule == "stem_side":
        return 2                      # two voices (2.12f round 2)
    if rule == "long_chord_stem":
        return 1
    return 0                          # the notehead-side default


def _page_box(log: R.Log, quantity: str, sub) -> Optional[List[float]]:
    for r in log.rows(quantity, sub):
        bb = (r.detail or {}).get("bbox_page_px")
        if bb and len(bb) == 4:
            return [float(x) for x in bb]
    return None


def reconcile_articulation_twins(log: R.Log) -> Dict[str, int]:
    """One printed mark, two decided owners: DROP the loser (CLAUDE.md §10 --
    never relocate). Run by `adjudicate.run` right after
    `Q.ARTICULATION_OWNER`. The loser's verdict is SUPERSEDED by an
    abstention naming the winner, never overwritten.

      * the two owners are ONE printed head (page boxes one ink,
        `_boxes_are_one_ink`) -> keep the copy whose head is its own staff's
        (no decided `glyph_owner` elsewhere), the other `duplicate_of_twin`;
      * both owners on the SAME side of the mark -> the nearer, by more than
        the tie tolerance, wins (`lost_to_twin`); else both
        `twin_owners_disagree`;
      * OPPOSITE sides -> the higher `_twin_rank` wins; equal -> the copy
        whose owner is BELOW the mark (Sean 2026-10-11, CONVENTION CONFIRMED:
        between two staves the mark is the lower staff's).

    PAGE pixels throughout: two cells' canonical frames cannot be compared.
    A pair without a page box on the mark or either owner is left as it was
    and counted (`no_page_box`).
    """
    census: Counter = Counter()
    done = set()

    def decided(sub):
        v = log.verdict(Q.ARTICULATION_OWNER, sub)
        return v if v is not None and v.outcome is Outcome.DECIDED else None

    def drop(v, reason, other, **detail):
        log.record(R.Verdict(
            id=log._next_id("vrd"), subject=v.subject,
            quantity=Q.ARTICULATION_OWNER, outcome=Outcome.ABSTAINED,
            value=None, decider="reconcile_articulation_twins", reason=reason,
            considered=(v.id, other.id), basis=(v.id, other.id),
            supersedes=v.id,
            detail={"was": v.value, "twin": other.subject.to_key(),
                    "was_rule": (v.detail or {}).get("stem_rule"),
                    "same_ink_twins": (v.detail or {}).get("same_ink_twins"),
                    **detail}))
        census[reason] += 1

    def own_staffs(v) -> bool:
        head = R.Subject.from_key(v.value)
        ov = log.verdict(Q.GLYPH_OWNER, head)
        return not (ov is not None and ov.outcome is Outcome.DECIDED
                    and ov.value and ov.value != head.at(Kind.STAFF).to_key())

    for sub in log.subjects(Kind.GLYPH):
        a = decided(sub)
        if a is None:
            continue
        for tk in (a.detail or {}).get("same_ink_twins") or ():
            pair = tuple(sorted((sub.to_key(), tk)))
            if pair in done:
                continue
            done.add(pair)
            a = decided(sub)
            b = decided(R.Subject.from_key(tk))
            if a is None or b is None or a.value == b.value:
                continue
            census["pairs"] += 1
            mb = _page_box(log, Q.ARTICULATION_MARK, a.subject)
            ha = _page_box(log, Q.GLYPH_BOX, R.Subject.from_key(a.value))
            hb = _page_box(log, Q.GLYPH_BOX, R.Subject.from_key(b.value))
            if mb is None or ha is None or hb is None:
                census["no_page_box"] += 1
                continue
            if _boxes_are_one_ink(ha, hb):
                keep, lose = sorted(
                    (a, b), key=lambda v: (not own_staffs(v),
                                           v.subject.to_key()))
                drop(lose, "duplicate_of_twin", keep,
                     winner=keep.subject.to_key())
                continue
            my = (mb[1] + mb[3]) / 2.0

            def side(h):
                return "below" if (h[1] + h[3]) / 2.0 > my else "above"

            def gap(h):
                return (h[1] - mb[3]) if side(h) == "below" else (mb[1] - h[3])
            sa, sb = side(ha), side(hb)
            if sa == sb:
                tol = ARTIC_TIE_HEAD_HEIGHTS * max(ha[3] - ha[1], hb[3] - hb[1])
                ga, gb = gap(ha), gap(hb)
                if abs(ga - gb) <= tol:
                    drop(a, "twin_owners_disagree", b, same_side=True)
                    drop(b, "twin_owners_disagree", a, same_side=True)
                else:
                    win, lose = (a, b) if ga < gb else (b, a)
                    drop(lose, "lost_to_twin", win,
                         winner=win.subject.to_key(), by="nearer_same_side")
                continue
            ra, rb = _twin_rank(a), _twin_rank(b)
            if ra == rb:
                # Sean 2026-10-11, CONVENTION CONFIRMED: between two staves,
                # with nothing more specific, the mark is the LOWER staff's.
                win, lose = (a, b) if sa == "below" else (b, a)
                drop(lose, "lost_to_twin", win, winner=win.subject.to_key(),
                     by="lower_staff_convention")
            else:
                win, lose = (a, b) if ra > rb else (b, a)
                drop(lose, "lost_to_twin", win, winner=win.subject.to_key(),
                     by="more_specific_rule", winner_rule=(
                         win.detail or {}).get("stem_rule"))
    return dict(census)


#: ── ROADMAP 2.473, the signs of one column (flag `OMR_SIGN_COLUMN`, default ON since 2026-12-14) ──────────────────────────
#:
#: THE RULE, as a musician says it: before a chord or a second, signs that would collide are set side by side; every
#: sign still belongs to the note at ITS OWN height, and reaches it across the signs set between them. One note takes one
#: sign. A sign stands immediately before its note: a later note at the same height takes it by the bar rule, never
#: instead. Where a sign's ink runs into a neighbour (another sign, a barline, a dynamic), its height is read from the
#: part the size of one sign, never from the joined ink.
#: NEVER: reach across a notehead, a word, a dynamic or a barline (only accidental signs chain); never an owner two notes
#: at different heights could both claim (then abstain, as before); never a key-signature sign in a chain.
#: CONVENTION ASSUMED (engraving practice for chord accidentals; Sean 2026-12-13 confirmed only that the 12 boxed notes
#: carry naturals). WHAT WOULD FALSIFY IT: a column sign Sean names as belonging to a note not at its height.
#: NOT CONFIRMED as a page fact; the numbers below are measurements on Sean's 12 (benchmarks/natural-beside-a-sign-2026-12).
SIGN_COLUMN_ENV = "OMR_SIGN_COLUMN"

#: two signs are side by side when the right one starts no further than this from the left one's right edge (spaces) and
#: their boxes overlap in height. Sean's 12: the gaps between the column's signs measured 0.1-0.3 sp.
COLUMN_GAP_MAX_SP = 0.5

#: a sign's ink taller than this share of its glyph's height holds a neighbour's ink (the page reader's `GLYPH_H_MAX_FRAC`,
#: 1.3: Breitkopf prints ~10% over the font); the detector's own box is used only when it is at most `COLUMN_BOX_MAX_FRAC` of it
#: (`accidental_family.class_sign_stands`' 1.5).
COLUMN_INK_MAX_FRAC = 1.3
COLUMN_BOX_MAX_FRAC = 1.5


def sign_column_enabled() -> bool:
    """`OMR_SIGN_COLUMN` (ROADMAP 2.473), default ON (landed 2026-12-14): off only for 0/false/no/off/empty."""
    return os.environ.get(SIGN_COLUMN_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")


def _column_signs(ev: Evidence, cell: Any, me: str) -> List[Dict[str, Any]]:
    """The other in-bar signs of this cell, as plain dicts (canonical cell frame): key, x0, x1, y0, y1, position, class.
    An absorbed box, a refused accidental and a key-signature class are not signs here."""
    out = []
    for r in ev.rows(Q.ACCIDENTAL_STAFF_POSITION, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        k = r.subject.to_key()
        d = r.detail or {}
        if k == me or d.get("one_ink_absorbed") or str(d.get("detector_class") or "").lower().startswith("key"):
            continue
        if d.get("x0") is None or d.get("x1") is None or not isinstance(r.value, (int, float)):
            continue
        rv = ev.verdict(Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL, subject=r.subject)
        if rv is not None and rv.outcome is Outcome.DECIDED and rv.value is True:
            continue
        out.append({"key": k, "x0": float(d["x0"]), "x1": float(d["x1"]), "y0": float(d.get("y0", 0.0)),
                    "y1": float(d.get("y1", 0.0)), "position": float(r.value), "class": str(d.get("detector_class"))})
    return out


def column_right_edge(x0: float, x1: float, y0: float, y1: float, others: Sequence[Dict[str, Any]], space: float,
                      heads: Sequence[Tuple[float, float]] = ()) -> Tuple[float, List[str]]:
    """ROADMAP 2.473: the right edge of the column a sign stands in -- the sign's own right edge, moved past every sign set
    side by side to its right (starting within `COLUMN_GAP_MAX_SP` of the edge, overlapping it in height, with no note standing between),
    chained. Pure. `heads` = the (x0, x1) of the bar's noteheads.
    Returns (edge, keys of the signs passed)."""
    edge, passed = float(x1), []
    left = float(x0)
    moved = True
    while moved:
        moved = False
        for o in others:
            if o["key"] in passed or o["x0"] <= left + 0.3 * space:
                continue
            if o["x0"] - edge > COLUMN_GAP_MAX_SP * space or o["x1"] <= edge:
                continue
            if min(o["y1"], y1) - max(o["y0"], y0) <= 0:
                continue
            if any(hx0 < o["x1"] and hx1 > edge for hx0, hx1 in heads):
                continue            # a note stands between: that sign is the note's own, past it -- a column holds no note
            edge, left = o["x1"], o["x0"]
            passed.append(o["key"])
            moved = True
    return edge, passed


def own_part_position(detail: Dict[str, Any], det_box: Optional[Sequence[float]], frac: float, space: float) -> Optional[float]:
    """ROADMAP 2.473: the sign's height read from the part one sign tall, where its filed ink holds a neighbour's. `detail` = the
    `Q.ACCIDENTAL_STAFF_POSITION` row detail (its ink box y0/y1, anchor fraction), `det_box` = the detector's (x, y, w, h) in the same
    canonical frame, `frac` = the anchor fraction of the sign's kind. None where the filed ink is one sign's size, or the detector's box is
    not one sign's size either (nothing better to read: the filed position stands). Pure."""
    from .. import accidental_family as AF
    if det_box is None or space <= 0:
        return None
    g = AF._GLYPH_H_SP.get(str(detail.get("detector_class") or "").lower())
    fam = detail.get("family") or {}
    if g is None:
        g = AF._GLYPH_H_SP.get(str(AF.class_of_type(fam.get("type") or "") or "").lower())
    if g is None:
        return None
    y0, y1 = float(detail.get("y0", 0.0)), float(detail.get("y1", 0.0))
    if (y1 - y0) / space <= COLUMN_INK_MAX_FRAC * g:
        return None
    dy, dh = float(det_box[1]), float(det_box[3])
    if dh / space > COLUMN_BOX_MAX_FRAC * g:
        return None
    half = space / 2.0
    filed_frac = float(detail.get("anchor_fraction") or 0.5)
    top_y = (y0 + (y1 - y0) * filed_frac) - float(detail["_value"]) * half
    return (dy + dh * frac - top_y) / half


#: ── ROADMAP 2.7, the printed in-bar accidental ──────────────────────────────
#:
#: How far to the RIGHT of an accidental its notehead may stand, in STAFF
#: SPACES, measured from the glyph's right edge to the head's left edge.
#:
#: ⚠️⚠️ MEASURED, NOT INHERITED. The legacy pair rule
#: (`transcribe._pair_accidentals_to_noteheads`) puts NO bound on x at all --
#: it scores `x_dist + 3 * y_dist` over every head in the cell and takes the
#: argmax -- so a glyph whose own head the detector missed claims a note four
#: beats away and calls it a reading. The geometry is copied; the missing
#: bound is not.
#:
#: The window is the histogram's own MINIMUM, on both documents
#: (`benchmarks/omr-accidental-2026-09/probe/gap_histogram.py`, run over the
#: two whole-movement records). Litolff, per 0.25-space bin from 0:
#: 500 · 519 · 116 · 30 · 15 · 14 · 14 · **4** · 8 · 6 · 9 · 4 · 15 …
#: Breitkopf: 2269 · 2949 · 212 · 74 · 77 · 117 · 76 · **51** · 54 · 69 · 41 …
#: Both fall to their lowest bin at **[1.75, 2.0)** and then flatten onto a
#: roughly uniform background -- the population with no accidental of its own,
#: which has no window because it is not a pairing. 1.75 keeps 89 % of the
#: Litolff pairs and cuts at the gap rather than at a round number.
_ACC_MAX_DX_SPACES = 1.75

#: How far in STAFF POSITIONS (half-spaces) the head's centre may sit from the
#: accidental's own anchored position.
#:
#: ⚠️ THE UNIT IS THE POSITION AND NOT THE GLYPH'S OWN BOX, which is the
#: correction `adjudicate_articulation_owner` states one function up: a mark's
#: bounding box is small and mostly detector noise, so a threshold derived
#: from it moves with the noise. The legacy rule's `0.6 * the accidental's own
#: height` is exactly that mistake, and one diatonic step is 1.0 of THIS unit
#: -- so this is the number that says whether the next step could also fit.
#:
#: Measured inside the x window above, per 0.1-position bin, the offset falls
#: off a cliff at the same place on both plates: Litolff … 1.2:58 · 1.3:32 ·
#: **1.4:10** · 1.5:12; Breitkopf … 1.2:277 · 1.3:189 · **1.4:67** · 1.5:25.
#: A 3.2x and a 2.8x drop at the same bin, on two publishers whose failure
#: modes are opposite (Litolff MERGES, Breitkopf SHATTERS).
_ACC_MAX_DY_POSITIONS = 1.4

#: Two heads are INDISTINGUISHABLE in height when their offsets differ by less
#: than this, in staff positions.
#:
#: ⚠️ HALF A DIATONIC STEP, AND IT IS DERIVED RATHER THAN SWEPT: two heads one
#: step apart differ by 1.0 position, so a glyph standing exactly between them
#: is 0.5 from each and the difference is 0 -- the case this abstention exists
#: for. A glyph sitting ON one of them is 0.0 and 1.0, a difference of 1.0.
#: Anything under half a step means the geometry does not separate them, and
#: an argmax there would be a coin flip recorded as a reading.
_ACC_AMBIGUOUS_MARGIN_POSITIONS = 0.5


#: ── ROADMAP 2.622, a sign goes with its note (flag `OMR_SIGN_GOES_WITH_ITS_NOTE`, default ON; deny-list) ───────────────
#:
#: THE RULE, as a musician says it (Sean 2026-12-22: *"accidentals should go with notes not proximity to staff lines"*; page-facts
#: §3): a sign belongs to the note it stands before, and so to that note's staff. NEVER to a staff because its box lies nearer.
#: Where no note stands directly after the sign, at its line or space, the sign is moved to no staff: today's answer stands. A
#: neighbouring staff's copy of the same sign never becomes a second owner: where the other staff ALSO has a note directly after
#: its copy (a note of each of two staves at the sign's place: two readings both fit), the sign abstains as today and the case
#: is counted (`sign_goes_with_its_note.why = "a note of each staff at the sign"`).
#: WHERE IT ACTS: only on a sign whose own staff lost it on nearness alone (`glyph_owner` reason in `NEARNESS_ONLY_OWNER_REASONS`);
#: every other sign is read exactly as before.
#: READ FROM THE INK, the box only says where to look: the sign's right edge and the note's left and right edges are the strokes
#: each mark owns (`Q.STROKE_OWNER`, `Q.STROKE`); a note beyond the staff stands at the line or space its ledger lines name
#: (`Q.FAR_HEAD_LEDGER_POSITION`); the note's staff is its own `glyph_owner` (the page owner: its ledger lines and stem). Where any
#: of these is not read for a note the box puts within reach, the sign abstains as today (rule 8).
#: "DIRECTLY AFTER" is the reader's own reach (`_ACC_MAX_DX_SPACES`, `_ACC_MAX_DY_POSITIONS`), the number beside the rule and
#: never in it. Measured (Probe BF, ledger FINDINGS): sign to note on the right cases, Breitkopf median 0.37 of a space, widest
#: 1.70; full-size Litolff median 0.41, widest 0.96; the five lost 0.16-0.37.
SIGN_GOES_WITH_ITS_NOTE_ENV = "OMR_SIGN_GOES_WITH_ITS_NOTE"


def sign_goes_with_its_note_enabled() -> bool:
    """`OMR_SIGN_GOES_WITH_ITS_NOTE` (ROADMAP 2.622), default ON (deny-list): off only for 0/empty/false/no/off."""
    return os.environ.get(SIGN_GOES_WITH_ITS_NOTE_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _own_ink_extents(ev: Evidence, cell: Any) -> Tuple[Dict[str, Tuple[float, float, float, float]], Dict[str, List[str]], Optional[str]]:
    """ROADMAP 2.622: each box's OWN ink in this cell -- the union of the strokes the cell's stroke owner gave it (decided, or merged
    with its copies) -- as (x0, y0, x1, y1) in the cell's canonical frame; the stroke rows used per box; the owner verdict's id.
    Empty where the cell has no stroke-owner verdict (flag off, no strokes)."""
    so = ev.verdict(Q.STROKE_OWNER, subject=cell)
    strokes = ((getattr(so, "detail", None) or {}).get("strokes") or {}) if so is not None else {}
    if not strokes:
        return {}, {}, None
    rows = {}
    for r in ev.rows(Q.STROKE, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        g = getattr(r.subject, "glyph", None)
        box = (r.detail or {}).get("stroke_box")
        if g is None or not (R.STROKE_GLYPH_BASE <= g < 400_000) or not box or len(box) < 4:
            continue
        rows[g - R.STROKE_GLYPH_BASE] = r
    ext: Dict[str, Tuple[float, float, float, float]] = {}
    used: Dict[str, List[str]] = {}
    for o, w in strokes.items():
        if not isinstance(w, (list, tuple)) or len(w) < 3 or w[0] not in ("decided", "merged"):
            continue
        r = rows.get(int(o))
        if r is None:
            continue
        x, y, bw, bh = (float(v) for v in r.detail["stroke_box"][:4])
        for k in w[2] or ():
            k = str(k)
            if not k.startswith("glyph/"):
                continue
            e = ext.get(k)
            ext[k] = (x, y, x + bw, y + bh) if e is None else (min(e[0], x), min(e[1], y), max(e[2], x + bw), max(e[3], y + bh))
            used.setdefault(k, []).append(r.id)
    return ext, used, str(so.id)


def _note_place_by_ink(pos_row: Any, led: Sequence[Any]) -> Tuple[Optional[float], str, Optional[str]]:
    """ROADMAP 2.622: the line or space a note stands at, for the sign rule -- (place, where it was read from, row id). A note beyond
    its staff (a ledger-line note) stands where its ledger lines name (page-facts: a far head is placed by its ledger lines only);
    where they were not read it has no place here (None). A note on or by the staff keeps its filed place."""
    if pos_row is None or not isinstance(pos_row.value, (int, float)):
        return None, "no place filed", None
    rounded = int(round(float(pos_row.value)))
    if -1 <= rounded <= 9:
        return float(pos_row.value), "its filed place (on or by the staff)", pos_row.id
    if led and isinstance(led[-1].value, (int, float)):
        return float(led[-1].value), "its ledger lines", led[-1].id
    return None, "its ledger lines were not read", None


def _notes_after_the_sign(ev: Evidence, cell: Any, staff_key: str, sign_key: str, apos: float, space: float,
                          ink: Dict[str, Tuple[float, float, float, float]]) -> Dict[str, Any]:
    """ROADMAP 2.622: the notes of `staff_key` in `cell` standing directly after the sign `sign_key` at its line or space, read from
    the ink. Returns {"found": [(dpos, gap, key, (x0, x1), place, place_from, place_row, refused_as)], "unread": [(key, why)]}:
    `unread` a note the box puts within reach whose ink or place was not read (the caller abstains as today)."""
    out: Dict[str, Any] = {"found": [], "unread": []}
    sign = ink.get(sign_key)
    if sign is None:
        out["unread"].append((sign_key, "the sign's own ink is not claimed"))
        return out
    sx1 = sign[2]
    pos_of = {r.subject.to_key(): r for r in ev.rows(Q.NOTEHEAD_STAFF_POSITION, scope=Scope.SELF_AND_DESCENDANTS, subject=cell)}
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if (r.detail or {}).get("category") != "notehead" or not isinstance(r.value, (list, tuple)) or len(r.value) < 5:
            continue
        sub = r.subject
        key = sub.to_key()
        refused_as = None
        npv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
        if npv is not None and npv.outcome is Outcome.DECIDED and npv.value is True:
            if npv.reason != "belongs_to_a_nearer_staff":
                continue                    # not a note at all
            refused_as = "belongs_to_a_nearer_staff"
        owner = ev.verdict(Q.GLYPH_OWNER, subject=sub)
        if owner is not None and owner.outcome is Outcome.DECIDED and isinstance(owner.value, str) and owner.value != staff_key:
            continue                        # another staff's note: its own staff's copy speaks for it
        # the box only says where to look: within reach of the sign by the box, the note is then read from its ink
        _c, bx, _by, bw, _bh = r.value[:5]
        box_near = float(bx) + float(bw) >= sx1 and max(0.0, float(bx) - sx1) / space <= _ACC_MAX_DX_SPACES
        place, place_from, place_row = _note_place_by_ink(pos_of.get(key), ev.rows(Q.FAR_HEAD_LEDGER_POSITION, subject=sub))
        box_place = pos_of.get(key)
        box_level = box_place is not None and isinstance(box_place.value, (int, float)) \
            and abs(float(box_place.value) - apos) <= _ACC_MAX_DY_POSITIONS
        h = ink.get(key)
        if h is None or place is None:
            if box_near and box_level:
                out["unread"].append((key, "the note's own ink is not claimed" if h is None else place_from))
            continue
        if h[2] < sx1:
            continue                        # the note's ink does not reach past the sign
        gap = max(0.0, h[0] - sx1) / space
        if gap > _ACC_MAX_DX_SPACES:
            continue
        dpos = abs(place - apos)
        if dpos > _ACC_MAX_DY_POSITIONS:
            continue
        out["found"].append((dpos, gap, key, (h[0], h[2]), place, place_from, place_row, refused_as))
    out["found"].sort(key=lambda t: (t[0], t[1]))
    return out


def _sign_goes_with_its_note(ev: Evidence, cell: Any, acc: Any, alteration: Any, apos: float, space: float,
                             gown: Any) -> Tuple[Optional[Dict[str, Any]], Dict[str, Any]]:
    """ROADMAP 2.622 (the rule above `SIGN_GOES_WITH_ITS_NOTE_ENV`): for a sign its own staff lost on nearness alone, the note it
    stands before, read from the ink. Returns (the decided note's facts, or None; the record of what the rule saw, for the verdict)."""
    me = ev.subject.to_key()
    own_staff = ev.subject.at(Kind.STAFF).to_key()
    seen: Dict[str, Any] = {"nearness_said": gown.value, "owner_verdict": gown.id}
    ink, ink_rows, so_id = _own_ink_extents(ev, cell)
    if so_id is None:
        seen["why"] = "no stroke owner in this cell"
        return None, seen
    got = _notes_after_the_sign(ev, cell, own_staff, me, apos, space, ink)
    if got["unread"]:
        seen["why"] = "not read: " + "; ".join("%s (%s)" % u for u in got["unread"])
        return None, seen
    found = got["found"]
    if not found:
        seen["why"] = "no note directly after the sign"
        return None, seen
    best = found[0]
    if best[7] is not None:
        seen["why"] = "the note after it is another staff's"
        seen["note"] = best[2]
        return None, seen
    widths = sorted(f[3][1] - f[3][0] for f in found) or [1.0]
    nh_width = widths[len(widths) // 2] or 1.0
    for other in found[1:]:
        if other[0] - best[0] >= _ACC_AMBIGUOUS_MARGIN_POSITIONS:
            break
        same_column = abs((other[3][0] + other[3][1]) / 2.0 - (best[3][0] + best[3][1]) / 2.0) <= nh_width
        if same_column and abs(other[4] - best[4]) < 0.5:
            continue                        # one note boxed twice, or a unison: the sign governs that pitch either way
        seen["why"] = "two notes fit"
        seen["notes"] = [best[2], other[2]]
        return None, seen
    # A COPY IS NEVER A SECOND OWNER (2.186 / 2.201): the other staves' boxes of this same sign (its page mark's members). Where one
    # of them also has a note of its own staff directly after it, two readings both fit: abstain as today, counted.
    pm = ev.rows(Q.PAGE_MARK)
    if not pm:
        seen["why"] = "the sign's copies are not known (no page mark)"
        return None, seen
    twins = [m for m in ((pm[-1].detail or {}).get("members") or ()) if m != me]
    for t in twins:
        tsub = R.Subject.from_key(t)
        tstaff = tsub.at(Kind.STAFF).to_key()
        if tstaff == own_staff:
            continue
        trow = ev.rows(Q.ACCIDENTAL_STAFF_POSITION, subject=tsub)
        tcell = tsub.at(Kind.CELL)
        tunit = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS, subject=tcell)
        if not trow or not isinstance(trow[0].value, (int, float)) or not tunit or not tunit[0].value:
            seen["why"] = "a copy of the sign could not be read (%s)" % t
            return None, seen
        tink, _tr, _tso = _own_ink_extents(ev, tcell)
        tgot = _notes_after_the_sign(ev, tcell, tstaff, t, float(trow[0].value), float(tunit[0].value), tink)
        if tgot["unread"] and not tgot["found"]:
            # the copy's staff may have a note there and its ink or place was not read: two readings may fit, so it abstains as today
            seen["why"] = "a copy of the sign, or a note after it, not read: " + "; ".join("%s (%s)" % u for u in tgot["unread"])
            seen["copy"] = t
            return None, seen
        if tgot["found"]:
            seen["why"] = "a note of each staff at the sign"
            seen["copy"] = t
            seen["copy_notes"] = [f[2] for f in tgot["found"]] + [u[0] for u in tgot["unread"]]
            return None, seen
    dpos, gap, key, (hx0, hx1), place, place_from, place_row, _r = best
    seen.update({"note": key, "gap_spaces": round(gap, 3), "dy_positions": round(dpos, 3), "note_place": place,
                 "note_place_from": place_from, "sign_ink_right": round(ink[me][2], 1), "note_ink": [round(hx0, 1), round(hx1, 1)],
                 "copies": twins, "stroke_owner": so_id})
    used = [acc.id] + list(ink_rows.get(me) or ()) + list(ink_rows.get(key) or ()) + ([place_row] if place_row else [])
    return {"key": key, "dx": gap, "dpos": dpos, "used": tuple(used)}, seen


@decision(
    quantity=Q.ACCIDENTAL_OWNER,
    composed_from=(Q.ACCIDENTAL_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION,
                   Q.GLYPH_BOX, Q.CELL_STAFF_SPACE,
                   Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL,
                   Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.GLYPH_OWNER,
                   Q.KEYSIG_MARKER,
                   # ROADMAP 2.187b: `header.marker_run_members` judges the run's markers against the fixed order for THIS staff's clef
                   Q.CLEF,
                   # ROADMAP 2.238 (`OMR_OWNER_SHAPE`): the reworked stroke owner's box verdict -- `stroke_owner.box_says`
                   Q.STROKE_OWNER),
    scope=Kind.GLYPH,
    # ⚠️ THREE VERDICTS BESIDE THE FOUR GATHER ROWS, added when 2.7 was
    # MERGED onto the tree that had grown them overnight (2026-09-27). Each is
    # a fact the ADJUDICATE order has already settled by the time this runs
    # (`adjudicate.ORDER` puts the per-family refusals and `glyph_owner`
    # first), so reading them is connecting a decision, never guessing one.
    wants=(Q.ACCIDENTAL_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION,
           Q.GLYPH_BOX, Q.CELL_STAFF_SPACE,
           Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.GLYPH_OWNER,
           Q.KEYSIG_MARKER, Q.REST_IS_NOT_A_REST, Q.CLEF, Q.STROKE_OWNER,
           Q.CLAIMED_AREA,       # ROADMAP 2.556 r3: `own_sign_marks` reads the clef's own-ink claim and the key object's pieces (flag OMR_KEY_OWN_SIGNS)
           # ROADMAP 2.622 (flag OMR_SIGN_GOES_WITH_ITS_NOTE, default ON): the strokes each mark owns, a ledger-line note's place by its ledger
           # lines, and the sign's copies in other staves -- read only for a sign its own staff lost on nearness alone
           Q.STROKE, Q.FAR_HEAD_LEDGER_POSITION, Q.PAGE_MARK,
           # ROADMAP 2.669 rule 3 (switch OMR_SIGN_HEIGHT_FROM_INK, built OFF): the sign's own ink reading (2.653) and the page's learned places
           Q.SIGN_BEFORE_NOTE_INK),
    subjects_from=Q.ACCIDENTAL_STAFF_POSITION,
    reasons=("immediately_right_same_position", "ambiguous_height",
             "no_candidate", "no_unit", "no_evidence",
             "refused_not_an_accidental", "is_a_key_signature_marker",
             "head_belongs_to_a_nearer_staff", "owned_by_another_staff",
             "ownership_undecided", "one_ink_absorbed", "on_a_rest", "owner_refused"),
    checked_by=(
        "L32: an accidental stands BEFORE its note, at the same staff "
        "position -- SIDE and HEIGHT, two constraints and not one",
        "C21: the alteration it states holds for that letter and octave to "
        "the end of the bar, so a glyph owned by the wrong head is wrong for "
        "every later note of that pitch in the bar and not only for one",
    ),
    # ⚠️ THE GROUP CONTAINS THIS DECISION ITSELF. A check that implicates only
    # its inputs has quietly decided the reading is innocent and the ruler is
    # to blame -- which is exactly the move `implicates` exists to forbid.
    implicates=(Q.ACCIDENTAL_OWNER, Q.ACCIDENTAL_STAFF_POSITION,
                Q.NOTEHEAD_STAFF_POSITION, Q.GLYPH_BOX, Q.CELL_STAFF_SPACE,
                Q.MEASURE_PARTITION),
    checkable=Checkable.MIXED,
    mode=Mode.ADDITIVE,
)
def adjudicate_accidental_owner(ev: Evidence) -> Ruling:
    """Which notehead a PRINTED sharp, flat, natural or double alters.

    The rule is the engraving's, and it is TWO constraints rather than one
    (L32): the head stands to the accidental's RIGHT, and it stands at the
    accidental's own HEIGHT. `docs/engraving-conventions.md` puts the reason
    in one sentence -- *"the height constraint alone rules out most
    mis-attachments in a dense chord"* -- and a chord is exactly where the
    side constraint alone has nothing to say, because every member of it is to
    the right of the glyph.

    ⚠️⚠️ THE GEOMETRY IS THE LEGACY PAIR RULE'S AND THE BOUNDS ARE NOT.
    `transcribe._pair_accidentals_to_noteheads` is copied rather than imported
    (the legacy path is FROZEN and its flags may not be read from here), and
    what is copied is the shape: candidates reach to or past the glyph's right
    edge, and the nearer in height wins. What is NOT copied is its unbounded x
    and its `0.6 * the accidental's own height` -- an argmax over the whole
    cell against a threshold taken from the mark's own box. Both bounds here
    are measured off the two whole-movement records and both are stated with
    the histogram they came from.

    ⚠️ IT ABSTAINS WHERE TWO HEADS FIT, and that is the difference between
    this and the rule it replaces. The legacy pass always answers: its score
    orders every head in the cell and something always wins. Here, two heads
    whose offsets differ by less than half a diatonic step are not separated
    by the geometry, and `ambiguous_height` says so. An accidental with no
    head in the window at all is `no_candidate` -- which on these plates is
    not rare and is not a defect: 195 of the 1,531 Litolff glyphs have no
    notehead to their right in their own cell at all.

    ⚠️ A CHORD'S UNISON IS NOT AN AMBIGUITY. Two heads at ONE x and one
    position are one note detected twice, or two voices sounding it; the
    accidental governs the pitch either way, so the test for ambiguity also
    requires the two heads to stand in DIFFERENT COLUMNS -- more than a
    notehead's width apart in x. Without that clause every doubled detection
    on a scan would abstain, which is a refusal manufactured by the detector
    rather than by the page.

    ⚠️ THE CELL IS THE BAR AND THE SCOPE STOPS THERE. This decision names one
    head; C21's carry to the end of the bar is an EVALUATE consequence
    (`apply_printed_accidental`) and not this rule's business, because what
    FOLLOWS from an owned glyph is forced and what a glyph OWNS is weighed.
    """
    rows = ev.rows(Q.ACCIDENTAL_STAFF_POSITION)
    if not rows:
        return Ruling.abstain("no_evidence")
    acc = rows[0]
    detail = acc.detail or {}
    alteration = detail.get("alteration")
    if alteration is None:
        return Ruling.abstain("no_evidence")

    # ⚠️⚠️ A REFUSED ACCIDENTAL OWNS NOTHING (roadmap 3.4g, merged before this
    # item landed). `adjudicate_accidental_is_not_an_accidental` refuses a box
    # a human marked *nothing* or *belongs to another staff*; once it has, the
    # ink is not an accidental of THIS staff, and handing it a notehead here
    # would put the alteration Sean struck out back into the file one stage
    # later. An ABSTENTION and not a decision of "no owner": the glyph's
    # meaning was settled elsewhere, and this decision says so by name
    # rather than filing it under `no_candidate`, which would read as a
    # geometry failure.
    refusal = ev.verdict(Q.ACCIDENTAL_IS_NOT_AN_ACCIDENTAL)
    if (refusal is not None and refusal.outcome is Outcome.DECIDED
            and refusal.value is True):
        return Ruling.abstain("refused_not_an_accidental",
                              alteration=alteration,
                              refusal=refusal.id,
                              refusal_reason=refusal.reason)

    # ⚠️⚠️ ROADMAP 2.7b — A KEY-SIGNATURE MARKER IS NEVER AN IN-BAR
    # ACCIDENTAL, AND THAT IS NOW A STATED RULE RATHER THAN A GEOMETRY
    # ACCIDENT. 2.9/2.12a admit accidental-SHAPED header boxes into the key
    # signature's marker run (`gather._gather_keysig_markers`: the detector
    # does not always spell a signature flat `keyFlat`), so one box is read
    # twice — once as a marker, once here. Sean's crop 7 (2026-09-27) is
    # exactly that box: *"the glyph is a KEY-SIGNATURE flat"*; the reader
    # abstained on it, but for `no_candidate`, a geometry reason that would
    # have become a pairing the day a head stood at its height. Only a
    # marker the key reader COUNTED in its run is one (see
    # `_keysig_marker_row`: a marker past the run's gap is Sean's confirmed
    # in-bar natural of crop 12, boxed twice). Checked BEFORE the pairing
    # geometry: it says what the glyph IS.
    marker = _keysig_marker_row(ev)
    if marker is not None:
        return Ruling.abstain("is_a_key_signature_marker",
                              alteration=alteration,
                              marker=marker.id,
                              marker_shape=marker.value,
                              marker_role=(marker.detail or {}).get(
                                  "detector_role"))

    # ⚠️⚠️ ROADMAP 2.186 (flag `OMR_ONE_INK_ONE_MARK`; Sean 2026-10-21: "each cell should claim its own and the one it belongs to should
    # decide what it is, not the other staff"). OWNERSHIP FIRST, before any head is looked at. A neighbouring staff's crop boxes the same
    # accidental ink again; `glyph_owner` is the existing cross-staff contest (ledger lines, range, distance) and decides which staff the
    # ink belongs to. The copy in the OTHER staff's cell is the same raster read twice, never a witness: it owns no head here. Where the
    # contest has NOT decided, the glyph abstains and is counted -- the stronger box of either cell never wins by confidence alone.
    # Uncontested glyphs carry no verdict or `no_contest` for their own staff and pass.
    nearness_lost = None                    # ROADMAP 2.622: (today's abstention, the owner verdict) for a sign lost on nearness alone

    def _today(r: Ruling) -> Ruling:
        """ROADMAP 2.622: a sign lost on nearness that another rule refuses on the way keeps today's answer, saying why."""
        if nearness_lost is None:
            return r
        return Ruling.abstain("owned_by_another_staff", **nearness_lost[0],
                              sign_goes_with_its_note={"nearness_said": nearness_lost[1].value, "why": r.reason})

    if _one_ink.enabled():
        if detail.get("one_ink_absorbed"):
            # the merge kept this box (its glyph index is unchanged) but a stronger class of the SAME ink in this cell stands for it
            return Ruling.abstain("one_ink_absorbed", alteration=alteration, detector_class=detail.get("detector_class"))
        gown = ev.verdict(Q.GLYPH_OWNER)
        if gown is not None:
            if gown.outcome is Outcome.DECIDED and isinstance(gown.value, str):
                if gown.value != ev.subject.at(Kind.STAFF).to_key():
                    today = dict(alteration=alteration, owner=gown.value, owner_verdict=gown.id, owner_reason=gown.reason)
                    if not (sign_goes_with_its_note_enabled() and gown.reason in NEARNESS_ONLY_OWNER_REASONS):
                        return Ruling.abstain("owned_by_another_staff", **today)
                    # ROADMAP 2.622: nearness alone said another staff. The sign goes with the note it stands before, read below
                    # (`_sign_goes_with_its_note`); every refusal on the way keeps today's answer.
                    nearness_lost = (today, gown)
            else:
                return Ruling.abstain("ownership_undecided", alteration=alteration, owner_verdict=gown.id,
                                      owner_outcome=gown.outcome.value)

    # ⚠️⚠️ ROADMAP 2.190 (flag `OMR_ACCIDENTAL_SHAPE`, on top of 2.186): where the merge left TWO OR MORE of the detector's own classes for this
    # ink, the shape of the ink itself (`gather._accidental_shape_detail`, classified here from the filed corner densities so a cut-off
    # change needs no re-gather) may CHOOSE AMONG THEM -- never a class the detector did not offer. A clear shape that names a candidate
    # replaces the confidence winner (alteration AND the staff position that class anchors at); an unclear / unread / unoffered shape leaves
    # the 2.186 winner and the candidates stand. Always GUESSED (the merge's `one_ink` detail is what export reads); the shape is a second
    # reader of the detector's own raster, not a second witness. Singles (no rival) are only recorded, never moved.
    apos_override = None
    shape_choice = None
    # ⚠️⚠️ ROADMAP 2.201 (flag `OMR_ACCIDENTAL_FAMILY`; the row carries `family` only then): the mark's TYPE was read from its own strokes at GATHER
    # (`accidental_family.read_type`) and the row's alteration, anchor and x1 already come from it, so a CLEAR family type replaces 2.190's corner check
    # (which read the same ink through a box that can cut it). An unclear / unread type leaves the detector's candidates and 2.190's check to stand.
    family = detail.get("family")
    family_clear = bool(family) and family.get("type") in _acc_family.TYPES
    if _acc_shape.enabled() and detail.get("shape") is not None and not family_clear:
        shape_row = detail["shape"]
        shape_now = _acc_shape.classify(shape_row if shape_row.get("bl") is not None else None)
        pbc = detail.get("position_by_class") or {}
        oi = detail.get("one_ink")
        cands = ([str((oi.get("winner") or {}).get("class"))] + [str(r.get("class")) for r in oi.get("rivals") or ()]) if oi else \
            [str(detail.get("detector_class"))]
        # ROADMAP 2.193 (flag `OMR_NATURAL_CANDIDATE`): the detector's sub-floor NATURAL score for THIS ink (filed at GATHER, a candidate and never a
        # box) joins the candidates the shape may choose among -- only an ink that already holds a flat/sharp box has one. Its confidence is its own
        # (low) score; the choice is GUESSED like every shape choice.
        nat = detail.get("natural_candidate") if _natural_candidate.enabled() else None
        nat_injected = False
        if nat and nat.get("conf") is not None and float(nat["conf"]) >= _natural_candidate.LOWER_BOUND \
                and not any(c.lower() == _natural_candidate.CLASS_NAME for c in cands):
            cands = cands + ["accidentalNatural"]
            pbc = {**pbc, "accidentalNatural": {"alteration": "natural", "position": nat["position"], "anchor_fraction": nat["anchor_fraction"]}}
            nat_injected = True
        shape_choice = _acc_shape.choose(cands, shape_now)
        shape_choice = {**shape_choice, "measured": shape_now["shape"], "bl": shape_row.get("bl"), "tr": shape_row.get("tr"),
                        "margin": shape_now["margin"], "candidates": cands}
        pick = shape_choice.get("pick")
        if nat_injected and pick == "accidentalNatural":
            # the natural exists only as a sub-floor score: it enters the merge record as a rival with its own score, and only because the shape chose it
            oi = ({**oi, "rivals": list(oi.get("rivals") or ()) + [{"class": "accidentalNatural", "conf": nat["conf"]}]} if oi else
                  {"rivals": [{"class": "accidentalNatural", "conf": nat["conf"]}], "margin": None, "natural_candidate": True,
                   "winner": {"class": str(detail.get("detector_class")), "conf": detail.get("confidence")}})
        if oi and pick and pick in pbc and str(pick) != str((oi.get("winner") or {}).get("class")):
            was = oi.get("winner") or {}
            rivals = [r for r in oi.get("rivals") or () if str(r.get("class")) != str(pick)] + [dict(was)]
            conf_of = {str(r.get("class")): r.get("conf") for r in oi.get("rivals") or ()}
            oi = {**oi, "winner": {"class": str(pick), "conf": conf_of.get(str(pick))}, "rivals": rivals, "chosen_by": "shape",
                  "confidence_winner": str(was.get("class"))}
            detail = {**detail, "one_ink": oi, "detector_class": str(pick)}
            alteration = pbc[pick]["alteration"]
            apos_override = float(pbc[pick]["position"])
            shape_choice["switched_from"] = str(was.get("class"))
        elif oi and pick:
            shape_choice["agrees_with_winner"] = True

    # ⚠️⚠️ ROADMAP 2.192 (flag `OMR_ACCIDENTAL_ON_A_REST`, default ON). An accidental box that CONTESTS the ink of a KEPT rest box in its own cell
    # (IoU >= `ON_REST_IOU`) is refused -- it owns no head -- unless its own ink is accidental-shaped, of the shape its class names (2.190's reader).
    # Never deletes the rest (it is not touched); never refuses an accidental that merely touches a rest (the overlap must be one ink). Where the
    # shape cannot tell, the accidental is NOT applied and the refusal records why (counted: reason `on_a_rest`), never a silent drop.
    # ROADMAP 2.238 (`OMR_OWNER_SHAPE`, default ON): the reworked stroke owner (2.192's shape test moved into it as a veto) decides ONCE:
    # refused -> not applied (`owner_refused`, counted); owns -> the 2.192 test below does not decide; contested / silent -> it decides as
    # before (the owner cannot tell; rule 8).
    from . import stroke_owner as _stroke_owner
    owner_says, owner_lost, owner_vid = _stroke_owner.box_says(
        ev, ev.subject.to_key(), ev.verdict(Q.STROKE_OWNER, subject=ev.subject.at(Kind.CELL)) if _stroke_owner.SO.owner_shape_enabled() else None)
    if owner_says == "refused" and _stroke_owner.veto_rule(ev, ev.subject.to_key()) == "acc_on_a_rest":
        return _today(Ruling.abstain("on_a_rest", alteration=alteration, detector_class=detail.get("detector_class"), lost=owner_lost,
                                     owner=owner_vid, decided_by="stroke_owner"))
    if owner_says == "refused":
        return _today(Ruling.abstain("owner_refused", alteration=alteration, detector_class=detail.get("detector_class"), lost=owner_lost,
                                     owner=owner_vid))
    if _acc_shape.on_rest_enabled() and str(detail.get("detector_class") or "").lower() in _acc_shape.ON_REST_CLASSES \
            and owner_says != "owns":
        mine = ev.rows(Q.GLYPH_BOX)
        if mine and isinstance(mine[-1].value, (list, tuple)) and len(mine[-1].value) >= 5:
            cellsub = ev.subject.at(Kind.CELL)
            mybox = tuple(float(v) for v in mine[-1].value[1:5])
            contested = None
            for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cellsub):
                if (r.detail or {}).get("category") != "rest" or not isinstance(r.value, (list, tuple)) or len(r.value) < 5:
                    continue
                rv = ev.verdict(Q.REST_IS_NOT_A_REST, subject=r.subject)
                if rv is not None and rv.outcome is Outcome.DECIDED and rv.value is True:
                    continue                        # a refused rest box is not a rest
                ov = _one_ink.iou(mybox, tuple(float(v) for v in r.value[1:5]))
                if ov >= _acc_shape.ON_REST_IOU and (contested is None or ov > contested[0]):
                    contested = (ov, r)
            if contested is not None:
                srow = detail.get("shape")
                srow = srow if isinstance(srow, dict) else {}
                sh = _acc_shape.classify(srow if srow.get("bl") is not None else None)
                vd = _acc_shape.on_rest_verdict(str(detail.get("detector_class")), sh)
                if not vd["keep"]:
                    return _today(Ruling.abstain("on_a_rest", alteration=alteration, detector_class=detail.get("detector_class"),
                                                 rest=contested[1].subject.to_key(), rest_class=contested[1].value[0],
                                                 iou=round(contested[0], 3), why=vd["why"], measured=sh["shape"],
                                                 bl=srow.get("bl"), tr=srow.get("tr")))

    cell = ev.subject.at(Kind.CELL)
    unit_rows = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS,
                        subject=cell)
    if not unit_rows or not unit_rows[0].value:
        # ⚠️ THE UNIT IS NOT DEFAULTED. `_ACC_MAX_DX_SPACES` is expressed in
        # staff spaces precisely so it survives a rescaled cell; substituting
        # a constant would make the bound mean a different distance on every
        # staff, which is the frame fault `Q.ONSET_COLUMN` paid for.
        return _today(Ruling.abstain("no_unit"))
    space = float(unit_rows[0].value)

    # ROADMAP 2.669 rule 3 (switch `OMR_SIGN_HEIGHT_FROM_INK`, built OFF: `acc_value` is the filed box height and `height_from` empty switched off).
    # A sign alters the note at whose height its OWN INK stands: where a 2.653 ink reading is tied to this box, its height is the middle of the
    # sign's fitted whole shape against where this page prints that sign beside its note (`sign_height_ink`); where none is, today's height (the
    # box top plus the font's share of its height) stands and the decision says it came from the box.
    acc_value, height_from = _sign_height_of(ev, acc, detail, space)

    if nearness_lost is not None:
        # ⚠️⚠️ ROADMAP 2.622 (flag OMR_SIGN_GOES_WITH_ITS_NOTE): a sign belongs to the note it stands before, and so to that note's
        # staff -- NEVER to a staff because its box lies nearer. Read from the ink (`_sign_goes_with_its_note`); where no note of this
        # staff stands directly after it, or a copy's staff has one too, today's answer stands and says why.
        today, gown_v = nearness_lost
        papos = acc_value if apos_override is None else apos_override
        took, seen = _sign_goes_with_its_note(ev, cell, acc, alteration, papos, space, gown_v)
        if took is None:
            return Ruling.abstain("owned_by_another_staff", **today, sign_goes_with_its_note=seen)
        return Ruling(
            value=took["key"], reason="immediately_right_same_position", used=took["used"],
            detail={"alteration": alteration,
                    "detector_class": detail.get("detector_class"),
                    "dx_spaces": round(took["dx"], 3),
                    "dy_positions": round(took["dpos"], 3),
                    "accidental_position": round(papos, 3),
                    "anchor_fraction": detail.get("anchor_fraction"),
                    "confidence": detail.get("confidence"),
                    "heads_excluded": None,
                    **({"one_ink": detail["one_ink"]} if detail.get("one_ink") else {}),
                    **({"shape_check": shape_choice} if shape_choice else {}),
                    **({"family": family} if family else {}),
                    **height_from,
                    "sign_goes_with_its_note": seen})

    own_staff = ev.subject.at(Kind.STAFF).to_key()
    heads = {}
    elsewhere = {}
    excluded: Dict[str, str] = {}
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell):
        if (r.detail or {}).get("category") != "notehead":
            continue
        if not isinstance(r.value, (list, tuple)) or len(r.value) < 5:
            continue
        # ⚠️⚠️ A HEAD THE RECORD HAS ALREADY SAID IS NOT A HEAD OF THIS STAFF
        # IS NOT A CANDIDATE (merge onto 3.4A/C + 2.6, 2026-09-27). Two
        # settled facts, both upstream in `adjudicate.ORDER`:
        #   * `notehead_is_not_a_notehead` DECIDED True -- a clef fragment, a
        #     barline sliver, a box a human struck out. The exporter refuses
        #     to write it; an accidental owned onto it would be decided and
        #     never written, and worse, it would have WON the height contest
        #     against the real head beside it.
        #   * `glyph_owner` names ANOTHER staff -- the contest DROPS the loser
        #     here (CLAUDE.md §10) and the note is written from the winner's
        #     own detection, never from this cell.
        # This is not a fallback converting "cannot tell" into an answer: the
        # excluded boxes are not noteheads of this staff by a verdict, and the
        # ambiguity test below runs over what is left exactly as before.
        sub = r.subject
        npv = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
        if (npv is not None and npv.outcome is Outcome.DECIDED
                and npv.value is True):
            if npv.reason == "belongs_to_a_nearer_staff":
                # ⚠️ ROADMAP 2.7b: a NOTE, and another staff's. Kept aside,
                # not dropped from sight: see `elsewhere` below.
                excluded[sub.to_key()] = "belongs_to_a_nearer_staff"
                elsewhere[sub.to_key()] = r
                continue
            excluded[sub.to_key()] = "not_a_notehead"
            continue
        owner = ev.verdict(Q.GLYPH_OWNER, subject=sub)
        if (owner is not None and owner.outcome is Outcome.DECIDED
                and isinstance(owner.value, str)
                and owner.value != own_staff):
            excluded[sub.to_key()] = "owned_by_another_staff"
            continue
        heads[sub.to_key()] = r
    if not heads and not elsewhere:
        return Ruling.abstain("no_candidate", alteration=alteration,
                              why="no notehead in this cell",
                              heads_excluded=excluded or None)

    # ⚠️ THE HEAD'S POSITION IS READ, NOT RE-DERIVED. `Q.NOTEHEAD_STAFF_POSITION`
    # is the same measurement off the same grid that this glyph's own row was
    # taken from, so comparing them is a subtraction. Re-deriving it here from
    # the box and a line list would be a second spelling of one arithmetic --
    # the fault `positions.py` imports `gather.py`'s predicates to avoid.
    pos_of = {}
    for r in ev.rows(Q.NOTEHEAD_STAFF_POSITION, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=cell):
        if isinstance(r.value, (int, float)):
            pos_of[r.subject.to_key()] = (float(r.value), r)

    ax1 = float(detail.get("x1", 0.0))
    apos = acc_value if apos_override is None else apos_override

    # ROADMAP 2.473 (flag `OMR_SIGN_COLUMN`): the sign's height from its own part where its ink ran into a neighbour; its reach measured
    # from the right edge of the column of signs it stands in; and below, one note one sign, and the nearer of two notes at its height.
    column = None
    own_pos: Optional[float] = None
    others: List[Dict[str, Any]] = []
    if sign_column_enabled():
        others = _column_signs(ev, cell, ev.subject.to_key())
        if apos_override is None and str(alteration) in ("natural", "#"):
            # only a sign centred on its note (a sharp or a natural: the font's anchor is its middle, whichever of the two it is); a
            # flat's bowl sits low and a wrong kind would move it -- a merged flat keeps its filed height (Sean's tiles 8/9: two
            # naturals in one column, boxed as flats)
            mine = ev.rows(Q.GLYPH_BOX)
            det = tuple(float(v) for v in mine[-1].value[1:5]) if mine and isinstance(mine[-1].value, (list, tuple)) \
                and len(mine[-1].value) >= 5 else None
            frac = _acc_family.anchor_fraction({"b": "flat", "natural": "natural", "#": "sharp"}.get(str(alteration), "")) or 0.5
            own_pos = own_part_position({**detail, "_value": acc_value}, det, frac, space)
        head_spans = [(float(r.value[1]), float(r.value[1]) + float(r.value[3])) for r in heads.values()]
        edge, passed = column_right_edge(float(detail.get("x0", ax1)), ax1, float(detail.get("y0", 0.0)), float(detail.get("y1", 0.0)),
                                         others, space, heads=head_spans)
        if passed:
            # every sign of a column stands at the height of a note of the chord after it; a sign with no note at its height beyond the
            # column is a key signature's (or another note's), never a column -- the reach stays the sign's own
            beyond = [pos_of[k][0] for k, r in heads.items() if k in pos_of and float(r.value[1]) + float(r.value[3]) >= edge
                      and max(0.0, float(r.value[1]) - edge) / space <= _ACC_MAX_DX_SPACES]
            by_key = {o["key"]: o for o in others}
            if all(any(abs(h - by_key[k]["position"]) <= _ACC_MAX_DY_POSITIONS for h in beyond) for k in passed):
                column = {**(column or {}), "column_edge": round(edge, 1), "reached_past": passed}
                ax1 = edge

    def _candidates(apos: float) -> List[Any]:
        found = []
        for key, row in list(heads.items()) + list(elsewhere.items()):
            _cls, hx, hy, hw, hh = row.value[:5]
            if float(hx) + float(hw) < ax1:
                continue                    # the head does not reach past the glyph
            dx = max(0.0, float(hx) - ax1) / space
            if dx > _ACC_MAX_DX_SPACES:
                continue
            got = pos_of.get(key)
            if got is None:
                continue                    # no clef-free position: nothing to compare
            hpos, hrow = got
            dpos = abs(hpos - apos)
            if dpos > _ACC_MAX_DY_POSITIONS:
                continue
            found.append((dpos, dx, key, row, hrow, float(hx), float(hw), hpos))
        return found

    cands = _candidates(apos)
    if not cands and own_pos is not None:
        # ROADMAP 2.473: the sign's own part is read only where its filed (merged) height finds no note at all -- never to move a sign
        # that already stands at a note's height (the print check of round 1: four signs moved off their right note)
        cands = _candidates(own_pos)
        column = {**(column or {}), "own_part_position": round(own_pos, 3), "filed_position": round(apos, 3)}
        apos = own_pos

    if not cands:
        return Ruling.abstain(
            "no_candidate", alteration=alteration,
            detector_class=detail.get("detector_class"),
            heads_in_cell=len(heads),
            heads_excluded=excluded or None,
            max_dx_spaces=_ACC_MAX_DX_SPACES,
            max_dy_positions=_ACC_MAX_DY_POSITIONS,
            **height_from,
            **({"sign_column": column} if column else {}))

    cands.sort(key=lambda t: (t[0], t[1]))
    # ⚠️⚠️ ROADMAP 2.7b — THE ACCIDENTAL FOLLOWS ITS HEAD. A head refused
    # `belongs_to_a_nearer_staff` is still a NOTE, and the glyph printed at
    # its height immediately left of it is that note's accidental — on the
    # other staff, with it. Where it is this glyph's BEST candidate the glyph
    # abstains by name rather than falling through to the next head in the
    # cell: the other refusals (`clipped_fragment`, `too_narrow`, a human's
    # *nothing*) say the ink is no note at all, so a second-best head may
    # well be the glyph's own; this one says the glyph's note is elsewhere.
    if cands[0][2] in elsewhere:
        return Ruling.abstain("head_belongs_to_a_nearer_staff",
                              alteration=alteration, head=cands[0][2],
                              heads_excluded=excluded or None)
    cands = [c for c in cands if c[2] not in elsewhere]
    taken_by: Dict[str, str] = {}
    if sign_column_enabled() and len(cands) > 1:
        # ROADMAP 2.473: ONE NOTE, ONE SIGN. A head another sign of this bar fits clearly better (at its height within half a step, and
        # better than this sign by `_ACC_AMBIGUOUS_MARGIN_POSITIONS`) is that sign's note, not a candidate here.
        for o in others:
            oedge, _p = column_right_edge(o["x0"], o["x1"], o["y0"], o["y1"], [x for x in others if x is not o], space,
                                          heads=head_spans)
            for c in cands:
                _cls, hx, _hy, hw, _hh = c[3].value[:5]
                if float(hx) + float(hw) < o["x1"] or max(0.0, float(hx) - oedge) / space > _ACC_MAX_DX_SPACES:
                    continue
                od = abs(c[7] - o["position"])
                if od <= _ACC_AMBIGUOUS_MARGIN_POSITIONS and od + _ACC_AMBIGUOUS_MARGIN_POSITIONS <= c[0]:
                    taken_by[c[2]] = o["key"]
        left = [c for c in cands if c[2] not in taken_by]
        if left:
            cands = left
        else:
            taken_by = {}
        # ROADMAP 2.473: A SIGN STANDS IMMEDIATELY BEFORE ITS NOTE. Of the notes at the best one's height (one staff position), the
        # nearest to the sign is its note; a later note at that height takes it by the bar rule (EVALUATE), never instead.
        b0 = cands[0]
        same = [c for c in cands if abs(c[7] - b0[7]) < 0.5 and c[0] - b0[0] < _ACC_AMBIGUOUS_MARGIN_POSITIONS]
        nearest = min(same, key=lambda c: c[1])
        if nearest is not b0:
            cands = [nearest] + [c for c in cands if c is not nearest]
            column = {**(column or {}), "nearer_note_at_its_height": nearest[2]}
        if taken_by:
            column = {**(column or {}), "heads_taken_by_another_sign": taken_by}
    best = cands[0]
    widths = sorted(float(r.value[3]) for r in heads.values())
    nh_width = widths[len(widths) // 2] or 1.0
    for other in cands[1:]:
        if other[0] - best[0] >= _ACC_AMBIGUOUS_MARGIN_POSITIONS:
            break
        if sign_column_enabled() and abs(other[7] - best[7]) < 0.5 and other[5] > best[5]:
            continue                    # ROADMAP 2.473: a later note at the sign's height (above)
        # ⚠️ THE ONE EXEMPTION, AND IT IS NARROW ON PURPOSE: the two boxes are
        # THE SAME NOTE -- one column AND one staff position -- so they are a
        # unison in two voices, or one head the detector drew twice. The
        # accidental governs that pitch either way. A CHORD whose two heads
        # share an x and stand a STEP apart is NOT exempt and must abstain,
        # which is the case the first draft of this clause swallowed.
        same_column = abs((other[5] + other[6] / 2.0)
                          - (best[5] + best[6] / 2.0)) <= nh_width
        same_position = abs(other[7] - best[7]) < 0.5
        if same_column and same_position:
            continue
        return Ruling.abstain(
            "ambiguous_height", alteration=alteration,
            candidates=[best[2], other[2]],
            offsets_positions=[round(best[0], 3), round(other[0], 3)],
            margin_positions=_ACC_AMBIGUOUS_MARGIN_POSITIONS,
            **height_from,
            **({"sign_column": column} if column else {}))

    dpos, dx, key, _row, hrow, _hx, _hw, _hp = best
    return Ruling(
        value=key, reason="immediately_right_same_position",
        used=(acc.id, hrow.id) + tuple(height_from.get("height_rows") or ()),
        # ⚠️ THE ALTERATION TRAVELS WITH THE OWNER, the rule
        # `Q.ARTICULATION_OWNER` states: a consumer holding only the notehead
        # would have to re-read the glyph's class to know what to write.
        detail={"alteration": alteration,
                "detector_class": detail.get("detector_class"),
                "dx_spaces": round(dx, 3),
                "dy_positions": round(dpos, 3),
                "accidental_position": round(apos, 3),
                "anchor_fraction": detail.get("anchor_fraction"),
                "confidence": detail.get("confidence"),
                "heads_excluded": excluded or None,
                # ROADMAP 2.186: the classes this glyph's box chose between at the merge; absent (and no key) when it chose none
                **({"one_ink": detail["one_ink"]} if detail.get("one_ink") else {}),
                # ROADMAP 2.190: what the shape check said about this ink (flag ON, a measured box only)
                **({"shape_check": shape_choice} if shape_choice else {}),
                # ROADMAP 2.201: the family reading of this ink (type from its strokes, the detector's label as a fact); export writes it GUESSED
                **({"family": family} if family else {}),
                # ROADMAP 2.473 (flag OMR_SIGN_COLUMN): what the column rules did for this sign
                **({"sign_column": column} if column else {}),
                # ROADMAP 2.669 rule 3 (switch OMR_SIGN_HEIGHT_FROM_INK): where the height was read -- the sign's ink, or the box (absent switched off)
                **height_from})


def _sign_height_of(ev: Evidence, acc: Any, detail: Dict[str, Any], space: float) -> Tuple[float, Dict[str, Any]]:
    """ROADMAP 2.669 rule 3 (switch `OMR_SIGN_HEIGHT_FROM_INK`, built OFF). (the sign's height in staff positions, what to file about it): the
    height from the sign's own ink where a 2.653 reading is tied to this box (`sign_height_ink`), else the filed box height with `height_from`
    "box". Switched off: (the filed value, {}) -- nothing read, nothing filed."""
    from .. import sign_height_ink as _SH
    filed = float(acc.value)
    if not _SH.enabled():
        return filed, {}
    system = ev.subject.at(Kind.SYSTEM)       # the sign's ink reading is filed on the head it stands before, which may be another crop's box
    row = _SH.ink_reading_of_box(ev.rows(Q.SIGN_BEFORE_NOTE_INK, scope=Scope.SELF_AND_DESCENDANTS, subject=system), ev.subject.to_key(),
                                 _SH.KIND_OF_ALTERATION.get(str(detail.get("alteration")), "no kind"))
    if row is None:
        return filed, {"height_from": "box", "height_why": "no ink reading is tied to this box"}
    kind = str((row.detail or {}).get("kind"))
    page = ev.subject.at(Kind.PAGE)
    census = [r for r in ev.rows(Q.SIGN_BEFORE_NOTE_INK, subject=page) if r.value == "census"] if page is not None else []
    dy = _SH.place_dy(census, kind, row)
    boxes = ev.rows(Q.GLYPH_BOX)
    got = _SH.height(filed, detail, boxes[-1], row, dy, space) if (dy is not None and boxes) else None
    if got is None:
        return filed, {"height_from": "box", "height_why": "the ink reading tied to this box has no place learned or no page frame"}
    return got, {"height_from": "ink", "height_box_position": round(filed, 3), "height_ink_position": round(got, 3), "height_ink_kind": kind,
                 "height_place_dy": round(dy, 3), "height_rows": [row.id] + [c.id for c in census[:1]], "height_rule": _SH.RULE_WORDS}


def _keysig_marker_row(ev: Evidence):
    """The `Q.KEYSIG_MARKER` row this accidental glyph IS, or None.

    ⚠️ ONLY A ROW THE KEY READER COUNTED (`header.marker_run_members`): a
    marker past the run's gap, or in a run of mixed kinds the reader refused,
    is not a signature member and the glyph is judged on its geometry.

    ⚠️ A JOIN BY FRAME, CLASS AND POINT, because the marker row names no
    glyph (`gather._gather_keysig_markers` files it on the STAFF with the
    detection's `detector_class`, canonical `x` and `y_center`, frame
    `cell:N`). The glyph's own `Q.GLYPH_BOX` is the same detection, so the
    class and the integer `x` agree exactly and `y + h/2` to the detector's
    rounding. The CLASS is not optional: Litolff p3 Violino I boxes one ink
    twice at x 1007/1008, once `accidentalFlat` (admitted as a marker) and
    once `accidentalNatural` (Sean's crop 12, a confirmed in-bar natural).
    """
    from .header import marker_run_members, own_sign_marks, own_signs_enabled
    boxes = ev.rows(Q.GLYPH_BOX)
    if not boxes or not isinstance(boxes[-1].value, (list, tuple)) \
            or len(boxes[-1].value) != 5:
        return None
    name, x, y, _w, h = boxes[-1].value
    frame = f"cell:{ev.subject.cell}"
    marks = [r for r in ev.rows(Q.KEYSIG_MARKER,
                                scope=Scope.SELF_AND_ANCESTORS)
             if str(r.frame) == frame]
    if not marks:
        return None
    unit = ev.rows(Q.CELL_STAFF_SPACE, scope=Scope.SELF_AND_ANCESTORS,
                   subject=ev.subject.at(Kind.CELL))
    try:
        space = float(unit[0].value) if unit else 0.0
    except (TypeError, ValueError):
        space = 0.0
    clef = ev.verdict(Q.CLEF, subject=ev.subject.at(Kind.STAFF))
    # ROADMAP 2.556 (flag `OMR_KEY_OWN_SIGNS`): a sign the key reader refused as not this staff's key is the NOTE's accidental, so it is not a member
    # ROADMAP 2.556 r4: this decision READS the staff's `Q.CLAIMED_AREA` rows itself (the clef's own ink, the key object's pieces) and hands them to the
    # key rule, so the `wants` entry is read here on the staff's own subject, in the open, rather than inside the helper
    claims = ev.rows(Q.CLAIMED_AREA, subject=ev.subject.at(Kind.STAFF)) if own_signs_enabled() else None     # flag off: no new read, the record is as before
    marks, _own_refused = own_sign_marks(ev, ev.subject.at(Kind.STAFF), marks, space, claims=claims)
    for r in marker_run_members(marks, space, clef.value if clef is not None and isinstance(clef.value, str) else None):
        d = r.detail or {}
        try:
            mx, my = float(d["x"]), float(d["y_center"])
        except (KeyError, TypeError, ValueError):
            continue
        cls = d.get("detector_class")
        if cls is not None and str(cls) != str(name):
            continue
        if abs(mx - float(x)) < 0.5 \
                and abs(my - (float(y) + float(h) / 2.0)) <= 1.0:
            return r
    return None


#: How far either side of a hairpin's own cell a notehead may stand and still
#: anchor it. ⚠️ NOT A NEW CONSTANT: it is `_wedge_anchors`' own `+1` measure
#: window, which that function's docstring justifies ("the truth's own
#: crescendo on that page runs `m5 -> m6`, ending on the next bar's downbeat")
#: and which is enforced there by `lo, hi = first_m - 1, last_m + 1`. Stated
#: as a name here because the staged path has no `measures` list to slice.
_WEDGE_WINDOW_CELLS = 1


@decision(
    quantity=Q.WEDGE_ANCHOR,
    composed_from=(Q.WEDGE_BOX, Q.GLYPH_BOX),
    scope=Kind.GLYPH,
    wants=(Q.WEDGE_BOX, Q.GLYPH_BOX, Q.GLYPH_OWNER, Q.VOICES,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.CELL_BOX, Q.STAFF_LINES, Q.CLAIMED_AREA, Q.DIRECTION_WORD),
    subjects_from=Q.WEDGE_BOX,
    reasons=("nearest_either_side", "no_anchor", "no_page_frame",
             "no_evidence", "bound_page_wide", "tip_unbound",
             "not_between_staves", "inside_a_word", "one_note_wedge"),
    mode=Mode.ADDITIVE,
)
def adjudicate_wedge_anchor(ev: Evidence) -> Ruling:
    """The two notes one hairpin opens and closes on.

    ⚠️ A SLUR IS DRAWN OVER ITS NOTES; A HAIRPIN BETWEEN THEM, which is where
    these two spanners stop being one problem. `_noteheads_under` -- the
    obvious reuse, and the first thing tried when the legacy rule was built --
    returns NOTHING: measured on the Mahler 5 fixture, the Trumpet's
    diminuendo spans page x 5922-6068 in a bar whose only notehead spans
    5817-5897, not one pixel of overlap, and an overlap test scores 0 of 4. So
    the edges are POINTERS, and `_WEDGE_START_RULE` is `nearest` rather than
    the "last note at or before the edge" that looks right -- measured, the
    ink begins 26 px LEFT of the note it starts on, so `before` reaches back
    past the answer and pairs 1 of 8 against `nearest`'s 4 of 4 exact.

    ⚠️⚠️ THE RULE IS `export._wedge_anchors_from_candidates`, IMPORTED AND
    CALLED, NOT PORTED -- and that was the one design decision this wiring
    needed. Its three constants (`_WEDGE_ANCHOR_PAD_NOTEHEADS`,
    `_WEDGE_START_RULE`, `_WEDGE_STOP_REACH_NOTEHEADS`) are each MEASURED and
    each carries a paragraph of justification; restating them here would give
    this project two copies of numbers it paid to measure once, which is the
    drift `LETTER_METERS`, `rhythm._REST_DURATIONS` and the arc-attribution
    constants are all imported to prevent. The alternative -- calling the
    whole legacy function from the EXPORTER, the `_pair_arcs` precedent --
    was refused for a different reason: it would leave this decision with
    nothing to decide, and the point of the stage is that the answer and the
    evidence for it are on the record. So the legacy function was SPLIT: the
    half that knows about `measures` shims stayed, the RULE moved into a pure
    core taking page-pixel candidates, and the legacy path is byte-identical
    (`benchmarks/omr-staged-wedge-2026-09/probe/legacy_identity.py`).

    ⚠️ PAGE PIXELS, AND A ROW WITHOUT THEM ABSTAINS. `gather_wedge_boxes`
    emits from two readers: `cv_hairpins`, which searches one staff's band at
    a time in page pixels and carries `bbox_page_px`, and the DETECTOR, whose
    row carries a cell-frame box and no page box at all. Two staves' canonical
    frames coincide by construction, so comparing a cell-frame wedge against a
    page-frame notehead is the frame error that made `Q.ONSET_COLUMN` report
    1,062 columns of nothing. `no_page_frame` is therefore a REAL branch and
    not a defensive one -- on the Breitkopf Brahms 1 record it is exactly 1 row
    of 47.

    ⚠️ NO MERGE ACROSS BARLINES, and that is a property of the READER rather
    than a simplification. `_merge_arcs_across_barlines` exists because cells
    are cut per measure and an arc crossing a barline is DETECTED AS TWO;
    `hairpin_detection` reads the WHOLE PAGE one staff-band at a time, so a CV
    hairpin is never cut. One row is one hairpin, and `segments` collapses to
    the single box this subject carries.

    ⚠️ THE HEADS ARE THE OWNER'S, NOT THE CELL'S -- `arc_owner`'s rule, for
    its reason: a cross-staff duplicate is filed on the staff that DETECTED
    it, so grouping by subject would anchor a hairpin against a page nobody
    sees. `glyph_owner` is decided before this runs (A-ORDER-2), so its answer
    is simply available.

    ⚠️ A NOTE NO `Q.VOICES` VERDICT MENTIONS IS VOICE 0, which is not a guess:
    it is the identical default `_paired_spans` and `_voice_of_notehead`
    already apply, so a bar whose voices were never decided behaves exactly as
    the legacy path does. `voices_read` is recorded on the verdict so a reader
    can tell "one voice" from "voices unknown" -- the two are the same NUMBER
    and different FACTS.
    """
    from ...export import _wedge_anchors_from_candidates

    wedges = ev.rows(Q.WEDGE_BOX)
    if not wedges:
        return Ruling.abstain("no_evidence")
    wedge = wedges[0]
    box = wedge.detail.get("bbox_page_px")
    if not box or len(box) != 4:
        return Ruling.abstain("no_page_frame",
                              reader=wedge.reader,
                              kind=str(wedge.value),
                              note=("this reader files a cell-frame box; "
                                    "comparing it to a page-frame notehead "
                                    "is the Q.ONSET_COLUMN frame error"))
    if wedge.detail.get("under_the_floor"):
        # ROADMAP 2.698 round 5 (switch OMR_HAIRPIN_READ_BY_TWO_STROKES): a wedge under the three-space floor that no accent box holds -- an accent
        # or a hairpin ("Hairpins can be one note in length also", page-facts). Neither is written, whichever notes its tips stand at.
        return Ruling.abstain("one_note_wedge", candidates=["hairpin", "accent"], kind=str(wedge.value), reader=wedge.reader)
    # ⚠️ CORNERS, NOT WIDTH. `bbox_page_px` is `[x0, y0, x1, y1]` and the
    # legacy `segments` are `[x, y, w, h]`; both conventions live in this repo
    # and confusing them does not raise -- it silently reads a 140px hairpin
    # as a 1190px one, which is the mutation that survived every assertion in
    # the arc export's first battery. The pure core takes `left` and `right`
    # outright so neither caller has to spell a width.
    left, right = float(box[0]), float(box[2])

    if _hairpin_bind.bind_enabled():
        return _wedge_page_binding(ev, wedge, [float(v) for v in box])

    cell = ev.subject.at(Kind.CELL)
    here = cell.cell if cell is not None else None
    own = ev.subject.at(Kind.STAFF).to_key()
    system = ev.subject.at(Kind.SYSTEM)

    candidates: List[Tuple[int, float, str]] = []
    widths: List[float] = []
    voice_of: Dict[str, int] = {}
    for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                       subject=system):
        if row.detail.get("category") != "notehead":
            continue
        hbox = row.detail.get("bbox_page_px")
        if not hbox or len(hbox) != 4:
            continue
        head_cell = row.subject.at(Kind.CELL)
        if head_cell is None or here is None:
            continue
        if abs(int(head_cell.cell) - int(here)) > _WEDGE_WINDOW_CELLS:
            continue
        owner = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
        staff_key = (owner.value if owner is not None and owner.value
                     else row.subject.at(Kind.STAFF).to_key())
        if str(staff_key) != str(own):
            continue
        x0, _y0, x1, _y1 = (float(v) for v in hbox)
        candidates.append((int(head_cell.cell), (x0 + x1) / 2.0,
                           row.subject.to_key()))
        widths.append(x1 - x0)

    if not candidates:
        return Ruling.abstain("no_anchor", kind=str(wedge.value),
                              window_cells=_WEDGE_WINDOW_CELLS,
                              note="no notehead this staff owns in the "
                                   "hairpin's own bar or either neighbour")

    voices_read = 0
    seen_cells = {c[0] for c in candidates}
    for c_index in sorted(seen_cells):
        sub = R.cell(ev.subject.page, ev.subject.system,
                     ev.subject.staff, c_index)
        v = ev.verdict(Q.VOICES, subject=sub)
        if not v or v.outcome != Outcome.DECIDED:
            continue
        value = v.value or {}
        if int(value.get("n_voices") or 1) < 2:
            continue
        voices_read += 1
        in_both = set(value.get("rests_in_every_voice") or ())
        for number, glyphs in enumerate(value.get("voices") or (), start=1):
            for gi in set(glyphs) - in_both:
                voice_of[R.glyph(ev.subject.page, ev.subject.system,
                                 ev.subject.staff, c_index, gi).to_key()] = \
                    number

    anchors = _wedge_anchors_from_candidates(
        candidates, widths, left, right, lambda key: voice_of.get(key, 0))
    if anchors is None:
        # ⚠️ The core returns None only where the stop would precede the
        # start, which its own comment calls impossible; reported as
        # `no_anchor` with the reason named rather than silently.
        return Ruling.abstain("no_anchor", kind=str(wedge.value),
                              note="the rule found a stop before its start")

    (start_cell, start_x), (stop_cell, stop_x), start_key, stop_key = anchors
    return Ruling(
        value=[str(start_key), str(stop_key)],
        reason="nearest_either_side",
        used=(wedge.id,),
        # ⚠️ THE KIND TRAVELS WITH THE ANCHOR, as it does for an articulation:
        # `<wedge type="crescendo">` needs the direction, and an exporter
        # holding only the two note keys would have to re-read the hairpin's
        # class to get it -- the re-derivation this stage exists to remove.
        detail={"kind": str(wedge.value),
                "start_cell": int(start_cell), "stop_cell": int(stop_cell),
                "start_x_page": float(start_x), "stop_x_page": float(stop_x),
                "left_page": left, "right_page": right,
                "n_candidates": len(candidates),
                "reader": wedge.reader,
                # ⚠️ "one voice" and "voices unknown" are the same number and
                # different facts; the second is what a later reader needs to
                # know before trusting a cross-voice refusal that never fired.
                "voices_read": voices_read,
                "degenerate": (start_cell, start_x) == (stop_cell, stop_x)})


def _voice_map(ev: Evidence, page: int, system: int, staff: int, cells: Iterable[int]) -> Tuple[Dict[str, int], int]:
    """`{glyph key: voice number}` for the decided multi-voice bars among `cells` of one staff (a head no `Q.VOICES` verdict names is
    voice 0, `_paired_spans`' default), and how many bars had voices read. Factored out of `adjudicate_wedge_anchor` (2.223)."""
    voice_of: Dict[str, int] = {}
    voices_read = 0
    for c_index in sorted(set(cells)):
        sub = R.cell(page, system, staff, c_index)
        v = ev.verdict(Q.VOICES, subject=sub)
        if not v or v.outcome != Outcome.DECIDED:
            continue
        value = v.value or {}
        if int(value.get("n_voices") or 1) < 2:
            continue
        voices_read += 1
        in_both = set(value.get("rests_in_every_voice") or ())
        for number, glyphs in enumerate(value.get("voices") or (), start=1):
            for gi in set(glyphs) - in_both:
                voice_of[R.glyph(page, system, staff, c_index, gi).to_key()] = number
    return voice_of, voices_read


def _wedge_page_binding(ev: Evidence, wedge: Any, box: List[float]) -> Ruling:
    """ROADMAP 2.223 (`OMR_HAIRPIN_BIND_PAGEWIDE`): the hairpin's two tips bound to places in the bars of the staff ABOVE it, page-wide,
    after the heads are read. The rule and its convention are `hairpin_bind`'s docstring; here only the candidates, all GATHER's:
    the staff's notehead boxes in the hairpin's system that ADJUDICATE left usable (not refused as a notehead, not a copy
    `glyph_owner` relocated, owned by this staff), its cell boxes (the bars), its own bottom line and the next staff's top line.
    An unbound tip ABSTAINS (`tip_unbound`) with its candidates and margin; the hairpin stays a read `Q.WEDGE_BOX`."""
    page, system, staff = ev.subject.page, ev.subject.system, ev.subject.staff
    own = R.staff(page, system, staff)
    nxt = R.staff(page, system, staff + 1)

    def lines(sub):
        rows = ev.rows(Q.STAFF_LINES, subject=sub)
        v = rows[0].value if rows else None
        return [float(y) for y in v] if isinstance(v, (list, tuple)) and len(v) >= 2 else None

    own_lines, next_lines = lines(own), lines(nxt)
    why = _hairpin_bind.between_staves(box, own_lines[-1] if own_lines else None,
                                       next_lines[0] if next_lines else None)
    if why is not None:
        return Ruling.abstain("not_between_staves", kind=str(wedge.value), why=why, box=box)
    words = [r.value for r in ev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_ANCESTORS)
             if (r.detail or {}).get("owner") == "word" and (r.detail or {}).get("unit") == "area"
             and isinstance(r.value, (list, tuple)) and len(r.value) == 4]
    word = _hairpin_bind.inside_a_word(box, words)
    if word is None:
        # 2.223 fix (Sean's tile 11, Litolff p16 'Bassi'): the words reader FOUND a text candidate here but its OCR returned no
        # reading, so no word claim was filed -- the candidate's box (a GATHER refusal row, `no_reading`) is still word ink seen.
        unread = [list(r.detail["bbox_page_px"]) for r in
                  ev.refusals(Q.DIRECTION_WORD, scope=Scope.SELF_AND_DESCENDANTS, subject=ev.subject.at(Kind.SYSTEM))
                  if str(getattr(r, "reason", "")) == "no_reading" and len((r.detail or {}).get("bbox_page_px") or ()) == 4]
        word = _hairpin_bind.inside_a_word(box, unread)
        if word is not None:
            word["source"] = "unread_word_candidate"
    else:
        word["source"] = "word_claim"
    if word is not None:
        return Ruling.abstain("inside_a_word", kind=str(wedge.value), box=box, **word)
    sp = ((own_lines[-1] - own_lines[0]) / (len(own_lines) - 1)) if own_lines else 0.0
    bars: List[Tuple[int, float, float]] = []
    heads: List[Dict[str, Any]] = []
    sys_sub = ev.subject.at(Kind.SYSTEM)
    for row in ev.rows(Q.CELL_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=own):
        v = row.value
        if isinstance(v, (list, tuple)) and len(v) == 4 and row.subject.cell is not None:
            bars.append((int(row.subject.cell), float(v[0]), float(v[2])))
    seen = set()
    unusable: List[Dict[str, Any]] = []
    for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=sys_sub):
        if (row.detail or {}).get("category") != "notehead":
            continue
        hb = row.detail.get("bbox_page_px")
        if not hb or len(hb) != 4:
            continue
        key = row.subject.to_key()
        if key in seen:
            continue
        seen.add(key)
        owner = ev.verdict(Q.GLYPH_OWNER, subject=row.subject)
        staff_key = (owner.value if owner is not None and owner.value else row.subject.at(Kind.STAFF).to_key())
        x0, y0, x1, y1 = (float(t) for t in hb)
        if x1 <= x0 or y1 <= y0:
            continue
        ok = (str(staff_key) == own.to_key() and not (owner is not None and _is_relocated_copy(row.subject, owner.value))
              and _head_usable(ev, key))
        if not ok:
            # an unusable box filed on THIS staff still blocks an "under" guess at a tip it stands at (hairpin_bind step 4a)
            # ROADMAP 2.589 (flag OMR_HAIRPIN_TIP_NOT_BLOCKED_BY_BARLINE_INK, ON): a box whose ink the barline owns is no note, so it blocks nothing
            _barline_ink = False
            if _hairpin_bind.tip_ignores_barline_ink():
                _nh = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=row.subject)
                _barline_ink = (_nh is not None and _nh.outcome is Outcome.DECIDED and _nh.value is True
                                and str(_nh.reason) == _hairpin_bind.BARLINE_REFUSAL)
            if row.subject.staff == staff and not _barline_ink:
                c_ = _hairpin_bind.bar_of((x0 + x1) / 2.0, bars)
                if c_ is not None:
                    unusable.append({"key": key, "cx": (x0 + x1) / 2.0, "cy": (y0 + y1) / 2.0, "w": x1 - x0, "h": y1 - y0,
                                     "cell": int(c_)})
            continue
        # a head another staff's cell boxed but `glyph_owner` gave to THIS staff keeps its own cell index, which is a bar of the
        # other staff: its bar on THIS staff is the one whose box holds its x
        cell = _hairpin_bind.bar_of((x0 + x1) / 2.0, bars)
        heads.append({"key": key, "cx": (x0 + x1) / 2.0, "cy": (y0 + y1) / 2.0, "w": x1 - x0, "h": y1 - y0,
                      "cell": int(cell) if cell is not None else int(row.subject.cell or 0),
                      "staff": row.subject.staff, "gcell": int(row.subject.cell or 0)})
    if not bars or sp <= 0:
        return Ruling.abstain("tip_unbound", kind=str(wedge.value), why="no_bars_or_staff_space")
    voice_of: Dict[str, int] = {}
    voices_read = 0
    by_staff: Dict[int, List[int]] = {}
    for h in heads:
        by_staff.setdefault(int(h["staff"]), []).append(h["gcell"])
    for st, cells in by_staff.items():
        vm, n = _voice_map(ev, page, system, st, cells)
        voice_of.update(vm)
        voices_read += n
    b = _hairpin_bind.bind_hairpin(box, heads, bars, sp, lambda k: voice_of.get(k, 0), unusable)
    start, stop = b["start"], b["stop"]
    detail = {"kind": str(wedge.value), "left_page": box[0], "right_page": box[2], "start": start, "stop": stop,
              "n_candidates": len(heads), "heads_below_the_hairpin": len(b["below"]), "reader": wedge.reader,
              "voices_read": voices_read, "rule": "page_wide_tips"}
    if not (start.get("head") and stop.get("head")):
        return Ruling.abstain("tip_unbound", **detail)
    detail.update(start_cell=int(start["cell"]), stop_cell=int(stop["cell"]), start_x_page=float(start["x"]),
                  stop_x_page=float(stop["x"]), start_how=start["how"], stop_how=stop["how"],
                  degenerate=start["head"] == stop["head"])
    from .. import hairpin_reach as _hairpin_reach
    if _hairpin_reach.enabled() and start["head"] == stop["head"] and sp \
            and (float(box[2]) - float(box[0])) / float(sp) < _hairpin_reach.ACCENT_MAX_W_SP:
        # ROADMAP 2.254 (flag OMR_HAIRPIN_REACH): both tips on ONE note and no longer than an accent glyph -- an accent or a hairpin
        # (Sean 2026-11-02, page-facts "Accent or hairpin by length"). Position does not decide it, so neither is written (CLAUDE s4).
        return Ruling.abstain("one_note_wedge", candidates=["hairpin", "accent"],
                              width_spaces=round((float(box[2]) - float(box[0])) / float(sp), 2), **detail)
    return Ruling(value=[str(start["head"]), str(stop["head"])], reason="bound_page_wide", used=(wedge.id,), detail=detail)


#: Detector categories a fermata can hang over. ⚠️ BOTH, AND THE REST IS THE
#: POINT: on a conductor's page the commonest carrier of a pause is a
#: whole-bar rest, not a note. `export.annotate_fermatas` says so in its own
#: docstring and pairs against notes and rests alike; a notehead-only rule
#: would miss the case the mark exists for.
_FERMATA_CARRIERS = ("notehead", "rest")


@decision(
    quantity=Q.FERMATA_OWNER,
    composed_from=(Q.FERMATA_MARK, Q.GLYPH_BOX, Q.GLYPH_OWNER,
                   Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),     # ROADMAP 2.641 (switch OFF): read only to refuse a refused box as the carrier
    scope=Kind.GLYPH,
    wants=(Q.FERMATA_MARK, Q.GLYPH_BOX, Q.GLYPH_OWNER, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    subjects_from=Q.FERMATA_MARK,
    reasons=("contains_the_mark", "nearest_in_bar", "no_carrier",
             "no_evidence", "owned_by_another_staff"),
    mode=Mode.ADDITIVE,
)
def adjudicate_fermata_owner(ev: Evidence) -> Ruling:
    """What a fermata hangs over — a notehead or a rest, in its own bar.

    ⚠️ THE RULE IS `export.annotate_fermatas`'s AND IS NOT RE-DERIVED. A
    fermata belongs to whatever is SOUNDING under it, so the pairing is BY X
    ALONE and never by pitch: the mark's centre inside a carrier's x-span, or
    failing that the nearest carrier centre in the bar. That reading was paid
    for when the sixth export gap was closed -- Beethoven 5 detects 36
    fermatas against a truth of 36 -- and the `<fermata>` element it produces
    is already emitted by `_mxl_note`.

    ⚠️ THE FALLBACK IS LOAD-BEARING, NOT SLOPPY, and the legacy docstring says
    why: a fermata over a bar's only rest is engraved at the BAR's middle
    while the rest glyph sits at its own centre, so a containment-only rule
    misses the commonest case of all. The two branches are reported APART
    (`contains_the_mark` / `nearest_in_bar`) so a reader can tell a mark that
    stood over its carrier from one that merely stood nearest it -- the
    distinction a single reason would destroy.

    ⚠️ IT IS NOT AN ARTICULATION AND THE SIDE IS NOT A CONSTRAINT. The sibling
    decision above requires the notehead to be on the side the mark's own class
    names; that rule is wrong here, because a `fermataAbove` over a whole-bar
    rest stands above ink it belongs to. The side is recorded on
    `Q.FERMATA_MARK` and read by nothing -- `_mxl_note` writes
    `type="upright"` unconditionally -- rather than being pressed into service
    as a test it cannot pass.

    ⚠️ THE CELL'S CANONICAL FRAME IS CORRECT HERE, for the same reason it is
    correct for an articulation and WRONG for `arc_owner`: the mark and its
    carrier were cut from ONE cell, so they share a frame by construction.
    This decision never looks at another staff -- ⚠️ which is also its known
    limit. A fermata is printed above the staff and a measure cell is padded
    above, so a mark can land in the cell of the staff ABOVE the one that
    prints it, exactly as a hairpin does. Nothing arbitrates that here; it is
    recorded as a limit rather than guessed at.

    ⚠️ NO DISTANCE CONSTANT, deliberately. The legacy rule has none -- the bar
    bounds the search -- and inventing one would be tuning a family on its
    first day against one document, which is what the wiring pass exists to
    avoid. What the record gets instead is `dx_canonical_px` on every verdict,
    so a constant can be read off a measured population later.
    """
    marks = ev.rows(Q.FERMATA_MARK)
    if not marks:
        return Ruling.abstain("no_evidence")
    mark = marks[0]

    cell = ev.subject.at(Kind.CELL)
    home = ev.subject.at(Kind.STAFF).to_key()
    all_carriers = [r for r in ev.rows(Q.GLYPH_BOX,
                                       scope=Scope.SELF_AND_DESCENDANTS,
                                       subject=cell)
                    if (r.detail or {}).get("category") in _FERMATA_CARRIERS
                    and isinstance(r.value, (list, tuple)) and len(r.value) >= 5]
    if not all_carriers:
        # ⚠️ A REAL POPULATION, NOT A DEFENSIVE BRANCH: 9 of the 46 cells
        # holding a fermata on Litolff `984073` p1-3 carry neither a notehead
        # nor a rest. The mark was read and there is nothing in that bar for it
        # to hang on, which is a gap in the READING and is reported as one.
        return Ruling.abstain("no_carrier", detector_class=str(mark.value))
    # ⚠️ ROADMAP 2.27: the notehead-side sibling above says why this is
    # dropped before the containment/nearest test, not folded into
    # `no_carrier` -- a bar whose only ink is the neighbour staff's is not
    # the same reading gap as a bar with nothing in it at all.
    carriers = [r for r in all_carriers
                if not _owned_by_a_different_staff(ev, r, home)]
    if not carriers:
        return Ruling.abstain("owned_by_another_staff",
                              detector_class=str(mark.value),
                              n_candidates=len(all_carriers))

    mx = (float(mark.detail.get("x0", 0.0))
          + float(mark.detail.get("x1", 0.0))) / 2.0

    def _span(row):
        _cls, x, _y, w, _h = row.value[:5]
        return float(x), float(x) + float(w)

    # ⚠️ DETERMINISTIC ORDER. A chord's members share an x by definition, so
    # several carriers can contain the mark; the exporter HOISTS a fermata to
    # its event's first note either way, but a verdict that moved between runs
    # would make every A/B on this family unreadable.
    carriers.sort(key=lambda r: (_span(r)[0], r.subject.glyph or 0))

    hit = next((r for r in carriers
                if _span(r)[0] <= mx <= _span(r)[1]), None)
    if hit is not None:
        reason = "contains_the_mark"
    else:
        hit = min(carriers,
                  key=lambda r: (abs(sum(_span(r)) / 2.0 - mx),
                                 r.subject.glyph or 0))
        reason = "nearest_in_bar"

    # ⚠️ ROADMAP 2.641 (`OMR_MARK_OWNER_LOOKS_AT_THE_NEIGHBOURING_STAFF`, LANDED ON 2026-12-24): A PAUSE HANGS OVER A NOTE THAT IS WRITTEN. Where the
    # pick above is a box the notehead reader already REFUSED (the second box of one head: a cut piece, a stacked duplicate), the pick is
    # made again among the cell's notes and rests by the same x rule, kept only where the mark stands on the side its class names
    # (`neighbour_staff_owner.fermata_carrier_refused`); otherwise today's pick stands.
    repicked = None
    if _neighbour.enabled():
        repicked = _neighbour.fermata_carrier_refused(ev, mark, hit, carriers, span=_span, vertical=_artic_vertical)
        if repicked is not None:
            hit, reason, repicked = repicked

    lo, hi = _span(hit)
    # ⚠️ ROADMAP 2.12f, THE FERMATA HALF -- RECORD-ONLY, AND THAT IS THE POINT.
    # Where the mark stands against the carrier it was given to, measured the
    # way an articulation's is (`_artic_vertical`, the cell's own frame), set
    # beside the side its class names. NOTHING READS EITHER: the side is not a
    # constraint on a fermata (the docstring above says why), `_mxl_note`
    # writes `type="upright"` unconditionally, and wiring this into the pick
    # would press into service a test the family cannot pass. It is written on
    # the verdict so the disagreement is countable before anything consumes it.
    suffix_side = (mark.detail or {}).get("side")
    try:
        fy0 = float(mark.detail.get("y0", 0.0))
        fy1 = float(mark.detail.get("y1", 0.0))
        _c, _x, cy, _w, ch = hit.value[:5]
        measured_side, _gap = _artic_vertical((fy0 + fy1) / 2.0, fy0, fy1,
                                              float(cy), float(ch))
    except (TypeError, ValueError):
        measured_side = None
    return Ruling(
        value=hit.subject.to_key(), reason=reason,
        used=(mark.id, hit.id),
        # ⚠️ THE CARRIER'S KIND TRAVELS WITH THE OWNER, the same rule
        # `articulation_owner` follows for its mark's kind: an exporter holding
        # only a subject key would have to re-read the glyph to know whether it
        # is hanging the pause on a note or on a rest.
        detail={"carrier": (hit.detail or {}).get("category"),
                "carrier_class": str(hit.value[0]),
                "dx_canonical_px": abs((lo + hi) / 2.0 - mx),
                "n_carriers": len(carriers),
                "suffix_side": suffix_side,
                "measured_side": measured_side,
                "side_agrees": (None if suffix_side is None
                                or measured_side is None
                                else suffix_side == measured_side),
                "detector_class": str(mark.value),
                "confidence": mark.score,
                **({"carrier_refused_repicked": repicked} if repicked else {})})


@decision(
    quantity=Q.ORNAMENT_OWNER,
    composed_from=(Q.ORNAMENT_MARK, Q.GLYPH_BOX, Q.GLYPH_OWNER),
    scope=Kind.GLYPH,
    wants=(Q.ORNAMENT_MARK, Q.GLYPH_BOX, Q.GLYPH_OWNER),
    subjects_from=Q.ORNAMENT_MARK,
    reasons=("nearest_on_declared_side", "nearest_either_side", "no_notehead",
             "no_evidence", "owned_by_another_staff"),
    mode=Mode.ADDITIVE,
)
def adjudicate_ornament_owner(ev: Evidence) -> Ruling:
    """Which notehead a trill, turn, mordent or tremolo is printed against.

    ⚠️ THE RULE IS `transcribe._attach_ornaments_in_cell`'S AND THE CONSTANT
    IS IMPORTED: the nearest notehead in x on the side the mark's class names,
    within `_ORNAMENT_MAX_DX_NOTEHEAD_WIDTHS`. The unit is a NOTEHEAD WIDTH and
    not the mark's own box, which is the mistake the augmentation-dot gate paid
    193 edits for.

    ⚠️⚠️ THAT CONSTANT IS DECLARED UNMEASURED BY ITS OWN AUTHOR AND IS
    IMPORTED ANYWAY. Unlike the articulation limit it sits on no swept
    plateau, because there is no corpus to sweep it on -- across 7,090
    committed artifacts there is not ONE `tremolo1`-`5` detection and the 33
    trill/turn/mordent detections carry no per-mark truth. Importing it keeps
    ONE unmeasured number in the tree instead of two that can drift; it does
    not make it measured, and a sweep is still owed.

    ⚠️ A NOTEHEAD, NEVER A REST -- the one place this differs from
    `fermata_owner`, whose shape it otherwise shares. A trill is played ON a
    note. `_mxl_note` says the same from the other side: it refuses
    `<ornaments>` on a rest (`if not is_rest`) while emitting `<fermata>`
    regardless.

    ⚠️ A TREMOLO'S SIDE IS `None` AND THE GEOMETRY TEST IS THEN SKIPPED, not
    guessed -- it rides the STEM and sits on whichever side that is, which the
    legacy rule states explicitly (`above is None`). The two branches are
    reported apart (`nearest_on_declared_side` / `nearest_either_side`) so a
    reader can tell a placement that satisfied a side constraint from one that
    had none to satisfy.

    ⚠️ ZERO REACH ON BOTH DOCUMENTS IN HAND at the time of writing, and this
    quantity closes NO detection gap: `export_coverage.KNOWN_GAPS` records the
    eleven-work truth's only ornaments as twelve `<tremolo>` against a detector
    that produces ZERO tremolo detections. Measure REACH before accuracy.
    """
    marks = ev.rows(Q.ORNAMENT_MARK)
    if not marks:
        return Ruling.abstain("no_evidence")
    mark = marks[0]
    detail = mark.detail or {}
    kind = detail.get("kind")
    side = detail.get("side")

    cell = ev.subject.at(Kind.CELL)
    home = ev.subject.at(Kind.STAFF).to_key()
    all_heads = [r for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                                    subject=cell)
                 if (r.detail or {}).get("category") == "notehead"
                 and isinstance(r.value, (list, tuple)) and len(r.value) >= 5]
    if not all_heads:
        return Ruling.abstain("no_notehead", ornament=kind)
    # ⚠️ ROADMAP 2.27, same connection as `articulation_owner`/`fermata_
    # owner` above.
    heads = [r for r in all_heads if not _owned_by_a_different_staff(ev, r, home)]
    if not heads:
        return Ruling.abstain("owned_by_another_staff", ornament=kind,
                              n_candidates=len(all_heads))

    widths = sorted(float(h.value[3]) for h in heads)
    nh_width = widths[len(widths) // 2] or 1.0
    limit = nh_width * _legacy_articulation._ORNAMENT_MAX_DX_NOTEHEAD_WIDTHS

    mx = (float(detail.get("x0", 0.0)) + float(detail.get("x1", 0.0))) / 2.0
    my = (float(detail.get("y0", 0.0)) + float(detail.get("y1", 0.0))) / 2.0

    best: Optional[Tuple[float, object]] = None
    for h in heads:
        _cls, hx, hy, hw, hh = h.value[:5]
        hyc = float(hy) + float(hh) / 2.0
        # ⚠️ LARGER CANONICAL y IS LOWER ON THE PAGE, so a mark printed ABOVE
        # its notehead has the SMALLER y. Stated because the sign is the whole
        # of the side test and reads backwards.
        if side == "above" and my >= hyc:
            continue
        if side == "below" and my <= hyc:
            continue
        dx = abs(mx - (float(hx) + float(hw) / 2.0))
        if dx > limit:
            continue
        if best is None or dx < best[0]:
            best = (dx, h)
    if best is None:
        return Ruling.abstain("no_notehead", ornament=kind, side=side,
                              notehead_width=nh_width,
                              limit_canonical_px=limit)

    dx, head = best
    # ⚠️ ROADMAP 2.12f ROUND 2: ONE LITERAL REASON PER RETURN SITE, behaviour
    # unchanged. This was `reason=("nearest_on_declared_side" if side else
    # "nearest_either_side")`; `brakes` section 5 resolves a declared reason by
    # reading the string at a `Ruling` site, and the articulation owner (which
    # used to return `nearest_on_declared_side` as a literal) is no longer the
    # site that made a conditional here read as resolved.
    ornament_detail = {
        # ⚠️ THE KIND AND THE STROKE COUNT TRAVEL WITH THE OWNER, so an
        # exporter holding only the subject key need not re-read the mark's
        # class to know whether to write `<trill-mark/>` or a `<tremolo>` of
        # three strokes -- the re-derivation this stage exists to remove.
        "ornament": kind, "strokes": detail.get("strokes"),
        "side": side, "dx_canonical_px": dx,
        "dx_notehead_widths": (dx / nh_width) if nh_width else None,
        "detector_class": str(mark.value),
        "confidence": mark.score}
    if side:
        return Ruling(value=head.subject.to_key(),
                      reason="nearest_on_declared_side",
                      used=(mark.id, head.id), detail=ornament_detail)
    return Ruling(value=head.subject.to_key(), reason="nearest_either_side",
                  used=(mark.id, head.id), detail=ornament_detail)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.27d — pedal marks and octave brackets, gated on a decided brace.
#
# Neither family has a `record.Q` of its own to gather into
# (`gather_coverage.FAMILY_TO_Q["keyboard"] = None`, `["ottava"] = None`), so
# each declares its domain the way `family_precision.py`'s ledger/accidental/
# arpeggiato decisions already do for the same reason: `subjects_from=
# Q.GLYPH_BOX` narrowed by `subjects_classed`, the raw detector class rather
# than a named quantity. Both are OWNERSHIP questions, not "is this real"
# questions, so they belong here beside `articulation_owner`/`fermata_
# owner`/`ornament_owner` rather than in `family_precision.py`.
#
# ⚠️ EXPORT DOES NOT YET READ EITHER VERDICT -- see `Q.PEDAL_OWNER`/
# `Q.OTTAVA_OWNER`'s own docstrings in `record.py` and FINDINGS SS2.27d in
# `benchmarks/omr-owner-domain-2026-09/FINDINGS.md`. Neither family fires on
# this project's acceptance set (no keyboard/harp movement, no ottava
# bracket measured yet), so leaving the `<pedal>`/`<octave-shift>` emission
# unbuilt costs nothing there; building the OWNERSHIP half now means the
# export gap is the ONLY thing left when a keyboard work enters the corpus,
# rather than a fresh nearest-staff guess as well.
# ─────────────────────────────────────────────────────────────────────────────


@decision(
    quantity=Q.PEDAL_OWNER,
    checkable=Checkable.UNCHECKABLE,
    # ⚠️ `Q.GLYPH_BOX` IS NOT HERE. It sets this decision's DOMAIN
    # (`subjects_from`/`subjects_classed`, below) but its content -- the
    # box's own x/y/w/h -- answers no question this decision asks; unlike
    # `adjudicate_ottava_owner`, a pedal mark's OWN geometry is not read,
    # only which staff it was filed on.
    composed_from=(Q.GROUP_SYMBOL, Q.STAFF_GROUP),
    scope=Kind.GLYPH,
    subjects_from=Q.GLYPH_BOX,
    subjects_classed=("keyboardpedal",),
    wants=(Q.GROUP_SYMBOL, Q.STAFF_GROUP),
    reasons=("grand_staff_lower_staff", "no_brace"),
    mode=Mode.ADDITIVE,
)
def adjudicate_pedal_owner(ev: Evidence) -> Ruling:
    """A `keyboardPedalPed`/`keyboardPedalUp` glyph belongs to the LOWER
    staff of the grand-staff pair it was detected on -- never to whichever
    cell's pad happened to catch the ink, because the mark sits BELOW the
    whole pair, not between its two hands (`PLACEMENT-CONVENTIONS.md`,
    "Pedal marks": *"below the entire grand staff... never attributed to
    the nearer one by distance"*).

    Off a decided brace this ABSTAINS `no_brace` rather than guessing a
    staff -- inert on every orchestral system, where no group's own
    instrument family is ever keyboard/harp and `Q.GROUP_SYMBOL` never
    decides "brace" at all.
    """
    home_sub = ev.subject.at(Kind.STAFF)
    home = home_sub.to_key()
    # ⚠️ ROADMAP 2.27d, READ DIRECTLY (not only through `structure`'s own
    # query) so `wants`' declaration of both quantities is true of THIS
    # body -- see `text._canonical_grand_staff_owner`'s identical note.
    brace = ev.verdict(Q.GROUP_SYMBOL, subject=home_sub.at(Kind.SYSTEM))
    if brace is None or brace.value != "brace":
        return Ruling.abstain("no_brace")
    own_group = ev.verdict(Q.STAFF_GROUP, subject=home_sub)
    if own_group is None or own_group.value is None:
        return Ruling.abstain("no_brace")
    partner = _structure.grand_staff_partner_staff(ev, home)
    if partner is None:
        return Ruling.abstain("no_brace")
    a, b = R.Subject.from_key(home), R.Subject.from_key(partner)
    lower = home if a.staff >= b.staff else partner
    return Ruling(value=lower, reason="grand_staff_lower_staff",
                  used=(brace.id, own_group.id),
                  detail={"pair": sorted([home, partner])})


@decision(
    quantity=Q.OTTAVA_OWNER,
    checkable=Checkable.UNCHECKABLE,
    composed_from=(Q.GLYPH_BOX, Q.STAFF_LINES),
    scope=Kind.GLYPH,
    subjects_from=Q.GLYPH_BOX,
    subjects_classed=("ottavabracket",),
    wants=(Q.GLYPH_BOX, Q.STAFF_LINES),
    reasons=("above", "below", "no_staff_lines"),
    mode=Mode.ADDITIVE,
)
def adjudicate_ottava_owner(ev: Evidence) -> Ruling:
    """Which staff an `ottavaBracket` shifts, and which direction: the
    bracket belongs to the staff it hugs, never to a neighbour across the
    gap it is drawn in (`PLACEMENT-CONVENTIONS.md`, "Brace, bracket, ottava
    bracket": *"an ottava bracket sits above (8va) or below (8vb) the
    staff whose octave it shifts"*).

    Geometry only, off THIS glyph's OWN cell -- an `ottavaBracket` box
    whose vertical centre stands above this staff's own top line is an
    8va for THIS staff (`"above"`); below the bottom line is an 8vb
    (`"below"`). A box that falls inside the five-line band (a misread,
    the class this decision's own domain never expects) abstains rather
    than guessing a side.

    ⚠️ THE MusicXML SIDE IS NOT THE SAME WORD AS THIS VALUE. An `above`
    bracket is written `<octave-shift type="down" size="8">` and a
    `below` one `type="up"` -- MusicXML's `type` names the direction of
    the shift AWAY FROM the true (sounding) pitch, which is the OPPOSITE
    of the printed line's side (verified 2026-09-29,
    `usermanuals.musicxml.com/MusicXML/Content/EL-MusicXML-octave-
    shift.htm`: *"up: ... such as 8va bassa"*, *"down: ... such as
    8va"*). Written pitch is untouched: an `<octave-shift>` is a
    `<direction>`, not a pitch rewrite, so nothing here or at EXPORT may
    change a note's `<pitch>` for this reason -- see `Q.OTTAVA_OWNER`'s
    own docstring in `record.py`.
    """
    # ⚠️ `ev.rows(Q.GLYPH_BOX)` DEFAULTS TO `subject=ev.subject`, so every
    # row returned already names THIS glyph -- the last is taken as the
    # freshest reading, the same convention `adjudicate_system_membership`
    # and its siblings in `structure.py` use for a single-reader quantity.
    rows = ev.rows(Q.GLYPH_BOX)
    if not rows or not isinstance(rows[-1].value, (list, tuple)) or len(rows[-1].value) < 5:
        return Ruling.abstain("no_staff_lines")
    _cls, _x, y, _w, h = rows[-1].value[:5]
    yc = float(y) + float(h) / 2.0

    home = ev.subject.at(Kind.STAFF)
    lines = ev.rows(Q.STAFF_LINES, scope=Scope.SELF_AND_ANCESTORS,
                    subject=home)
    if not lines or not lines[-1].value:
        return Ruling.abstain("no_staff_lines")
    ys = [float(v) for v in lines[-1].value]
    top, bottom = min(ys), max(ys)

    if yc < top:
        return Ruling(value={"staff": home.to_key(), "direction": "above",
                             "musicxml_type": "down"}, reason="above",
                      used=(rows[-1].id, lines[-1].id),
                      detail={"y_center": yc, "staff_top": top})
    if yc > bottom:
        return Ruling(value={"staff": home.to_key(), "direction": "below",
                             "musicxml_type": "up"}, reason="below",
                      used=(rows[-1].id, lines[-1].id),
                      detail={"y_center": yc, "staff_bottom": bottom})
    return Ruling.abstain("no_staff_lines", y_center=yc, staff_top=top,
                          staff_bottom=bottom)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.58b -- ONE OWNERSHIP RULING PER PHYSICAL MARK
# ─────────────────────────────────────────────────────────────────────────────


#: ROADMAP 2.58c (Sean, 2026-10-08 brief; the rule is CLAUDE.md §10 as Sean
#: stated it on 2026-09-28: *"the ledger lines name the owner, and they are
#: authoritative ... nearness is only a hint and never overrides them"*).
#: The reasons a `glyph_owner` verdict rests on the LEDGER witness, and the one
#: that rests on nearness alone. Every other deciding reason (`staff_band`,
#: `range_veto`, `ladder`, `hairpin_separates`) is neither and is never ranked.
LEDGER_OWNER_REASONS = ("ledger_note_first", "ledger_direction",
                        "ledger_owner_density")
NEARNESS_ONLY_OWNER_REASONS = ("distance",)


def _refused_as_a_note(log: R.Log, sub: R.Subject) -> bool:
    v = log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
    return bool(v is not None and v.outcome is Outcome.DECIDED
                and v.value is True)


def reconcile_group_owners(log: R.Log) -> Dict[str, int]:
    """`glyph_owner` rules ONCE per `Q.MARK_GROUP` (Sean, 2026-10-06).

    Every box of one mark gets the SAME owner. The members were ruled one by
    one from their own cells -- each looked at a different padded crop -- and
    the measured outcomes disagree in a way that loses ink: one copy decided
    and the other abstained (the abstained copy was then written NOWHERE as
    `owner_not_read`), or no copy was contested at all.

    ⚠️ IT CONNECTS A DECISION AND NEVER LETS ONE GUESS (CLAUDE.md rule 6).
    THE RULES, in the order they are tried (ROADMAP 2.58c states 3-5):

      1. every member that DECIDED names the same staff -> the members that
         abstained, or that never entered the contest, take that staff; the
         new verdict names the decided members' verdicts as its BASIS and
         SUPERSEDES the member's own, so both stay on the record;
      2. no member decided -> nothing is filed. The census says WHY, because
         the two cases are not the same thing: `owned_by_filing_staff` (no
         member was ever contested and all were cut from ONE staff -- nobody
         disputes it, there is no verdict to file) is an owner;
         `unowned_abstained` (a contested copy looked and could not tell:
         `far_no_rungs`, `tied`) and `unowned_split_uncontested` (never
         contested but filed on DIFFERENT staves) are not, and stay counted
         under `owner_not_read`, never silently assigned (rule 8);
      3. A REFUSED BOX DOES NOT VOTE. A member whose
         `notehead_is_not_a_notehead` verdict is DECIDED True is not a note;
         its `glyph_owner` is not evidence about the mark's staff (that
         decision does not read the refusal), so it neither supplies an owner
         nor blocks one (`refused_ignored`);
      4. the decided members DISAGREE and exactly ONE staff rests on the
         LEDGER witness (`LEDGER_OWNER_REASONS`) while every dissenter rests
         on nearness alone (`NEARNESS_ONLY_OWNER_REASONS`) -> the ledger
         staff is the group's owner and the nearness verdicts are SUPERSEDED
         (`conflict_resolved_by_ledger`). Ledger lines name the owner; a
         silent ledger look from the other copy's crop is the absence of
         evidence, not a refutation;
      5. any other disagreement -- two ledger readings, a ledger reading
         against `staff_band`/`ladder`/`range_veto`, a swap -- files nothing
         and is counted (`conflict`); each member keeps its own ruling. A swap
         is not resolved by a vote.
    A DECIDED verdict is overturned ONLY by rule 4.

    Returns the census. Runs only where `Q.MARK_GROUP` rows exist, so a record
    gathered without `OMR_MARK_GROUPS` is untouched.
    """
    groups: Dict[str, List[R.Subject]] = {}
    for sub in log.subjects(Kind.GLYPH):
        for row in log.rows(Q.MARK_GROUP, sub):
            groups.setdefault(row.value, []).append(sub)
    census: Counter = Counter()
    for gid in sorted(groups):
        members = groups[gid]
        if len(members) < 2:
            continue
        census["groups"] += 1
        verdicts = {m: log.verdict(Q.GLYPH_OWNER, m) for m in members}
        refused = {m for m in members if _refused_as_a_note(log, m)}
        decided_all = {m: v for m, v in verdicts.items()
                       if v is not None and v.outcome is Outcome.DECIDED
                       and isinstance(v.value, str)}
        decided = {m: v for m, v in decided_all.items() if m not in refused}
        if len(decided) != len(decided_all):
            census["refused_ignored"] += 1
        owners = {v.value for v in decided.values()}
        if not decided:
            census["all_silent"] += 1
            if any(v is not None for v in verdicts.values()):
                census["unowned_abstained"] += 1
            else:
                homes = {m.at(Kind.STAFF).to_key() for m in members
                         if m.at(Kind.STAFF) is not None}
                census["owned_by_filing_staff" if len(homes) == 1
                       else "unowned_split_uncontested"] += 1
            continue
        if len(owners) > 1:
            ledger_owners = {v.value for v in decided.values()
                             if v.reason in LEDGER_OWNER_REASONS}
            dissent_is_nearness = len(ledger_owners) == 1 and all(
                v.reason in NEARNESS_ONLY_OWNER_REASONS
                for v in decided.values() if v.value not in ledger_owners)
            if not dissent_is_nearness:
                census["conflict"] += 1
                continue
            owners = ledger_owners
            decided = {m: v for m, v in decided.items()
                       if v.value in ledger_owners}
            census["conflict_resolved_by_ledger"] += 1
        owner = next(iter(owners))
        basis = tuple(sorted(v.id for v in decided.values()))
        for m in members:
            if m in decided:
                continue
            prior = verdicts[m]
            own = m.at(Kind.STAFF)
            if prior is None and own is not None and own.to_key() == owner:
                continue                 # never contested and already home
            if prior is not None and prior.outcome is Outcome.DECIDED \
                    and (m in refused or prior.value == owner):
                continue                 # a refused box's ruling is left alone
            out = R.Verdict(
                id=log._next_id("vrd"), subject=m, quantity=Q.GLYPH_OWNER,
                outcome=Outcome.DECIDED, value=owner,
                decider="reconcile_group_owners",
                reason="group_owner", considered=basis, basis=basis,
                supersedes=prior.id if prior is not None else None,
                detail=({"overruled": prior.value, "by": "ledger"}
                        if prior is not None
                        and prior.outcome is Outcome.DECIDED else {}))
            log.record(out)
            census["adopted_after_abstaining" if prior is not None
                   and prior.outcome is not Outcome.DECIDED
                   else "overruled_by_ledger" if prior is not None
                   else "adopted_uncontested"] += 1
    return dict(census)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.59 -- A DOT BELONGS TO THE NOTE TO ITS LEFT (Sean, 2026-10-07)
# ─────────────────────────────────────────────────────────────────────────────

#: A box of notehead class counts as THE SAME INK as a dot box where at least
#: this share of the SMALLER box lies inside the other, and it is no larger
#: than DOT_TWIN_MAX_RATIO x the dot box on either side. ⚠️ Containment, not
#: the group rule's IoU 0.3: a dot clipped by the cell edge is a fragment of
#: the whole dot (Brahms `7/1/0/9/9` against `7/1/1/9/10`: 54% of the
#: fragment inside the dot, IoU 0.295 -- under the group rule's bar by 0.005).
DOT_TWIN_OVERLAP_MIN = 0.5
DOT_TWIN_MAX_RATIO = 1.35


#: ROADMAP 2.59 round 2 (Sean, 2026-10-07). THE GEOMETRIC TESTS, stated before
#: any count, in staff spaces (sp), all in the PAGE frame.
#:
#: STACKED UNDER A NOTE (a staccato-placed dot): the dot's centre x lies within
#: DOT_STACK_CENTRED_MAX_SPACES of the centre of a notehead -- of ANY staff,
#: owned by anyone (the staccato window's own centring figure) -- and the dot's
#: centre y lies OUTSIDE that head's y-extent, no farther from its nearest
#: edge than DOT_STACK_MAX_SPACES. MEASURED on the 10-07 night records before
#: it was fixed: the dots this separated from true staccati sit at 0.0-0.5 sp
#: from the centre (99% under 0.42), while a lengthening dot beside the
#: shifted head of a chord's second sits at 0.5-0.76 sp -- the span's EDGE. A lengthening dot sits to the RIGHT of its
#: head at the head's own height (in the space, or the space above for a line
#: note: CLAUDE.md §10); a staccato sits directly above or below a head,
#: within its x span. A dot that fits the second is never read as the first.
DOT_STACK_MAX_SPACES = 2.0
DOT_STACK_CENTRED_MAX_SPACES = 0.5
#: ON A BARLINE: a mark's page x-extent reaches the barline column, i.e. comes
#: within BARLINE_COLUMN_TOL_SPACES of its cell's left or right page edge --
#: cells are cut AT the barlines (`Q.CELL_BOX` edges; the cells of a staff
#: are contiguous, Brahms p5 staff 1: 1330 | 1804 | 2271), the precedent is
#: `unread_mark._touches_a_barline`. Tighter than that rule's 0.5 sp so a dot
#: printed close before a barline is not taken for ink on it.
BARLINE_COLUMN_TOL_SPACES = 0.15


def dot_stacked_under_a_note(dot_page, notes_page, sp_page) -> bool:
    if not dot_page or not sp_page:
        return False
    cx, cy = (dot_page[0] + dot_page[2]) / 2.0, (dot_page[1] + dot_page[3]) / 2.0
    for b in notes_page:
        if abs(cx - (b[0] + b[2]) / 2.0) > DOT_STACK_CENTRED_MAX_SPACES * sp_page:
            continue
        if b[1] <= cy <= b[3]:
            continue
        gap = (b[1] - cy) if cy < b[1] else (cy - b[3])
        if gap <= DOT_STACK_MAX_SPACES * sp_page:
            return True
    return False


def mark_on_a_barline(mark_page, cell_page, sp_page) -> bool:
    if not mark_page or not cell_page or not sp_page:
        return False
    tol = BARLINE_COLUMN_TOL_SPACES * sp_page
    return any(mark_page[0] <= edge + tol and mark_page[2] >= edge - tol
               for edge in (cell_page[0], cell_page[2]))


def _decided_str(v) -> Optional[str]:
    if v is not None and v.outcome is Outcome.DECIDED \
            and isinstance(v.value, str):
        return v.value
    return None


def reconcile_dot_owners(log: R.Log) -> Dict[str, int]:
    """A dot's owner is its NOTE's owner (`OMR_DOT_FOLLOWS_NOTE`, default ON since 2026-11-02).

    Run after `Q.DOT_ROLE`, whose augmentation verdict names the note the dot
    trails (`detail.head`). CONNECTS, NEVER GUESSES (rule 6): it only reads
    two verdicts that already exist and files the dot's owner as the note's
    -- the note's DECIDED `glyph_owner`, or, where the note was never
    contested, its own filing staff. A note whose owner is not decided files
    nothing (`head_owner_undecided`). The dot's own verdict is superseded,
    never overwritten.

    Second half: a notehead-class box that is the SAME INK as such a dot (a
    dot clipped by the cell edge and boxed as a head -- Brahms `glyph/7/1/0/
    9/9`) takes the dot's final owner; it was given to whichever strip cut it.
    """
    if not dot_follows_note_enabled():
        return {}
    census: Counter = Counter()
    dots: Dict[str, Tuple[R.Subject, str]] = {}
    for sub in log.subjects(Kind.GLYPH):
        role = log.verdict(Q.DOT_ROLE, sub)
        if role is None or role.outcome is not Outcome.DECIDED \
                or role.value != "augmentation":
            continue
        head = (role.detail or {}).get("head")
        if not head:
            census["no_head_named"] += 1
            continue
        if (role.detail or {}).get("head_refused"):
            census["head_is_a_refused_fragment"] += 1
            continue
        hsub = R.Subject.from_key(head)
        hv = log.verdict(Q.GLYPH_OWNER, hsub)
        target = _decided_str(hv)
        if target is None and hv is None:
            hs = hsub.at(Kind.STAFF)
            target = hs.to_key() if hs is not None else None
        if target is None:
            census["head_owner_undecided"] += 1
            continue
        census["dots"] += 1
        dv = log.verdict(Q.GLYPH_OWNER, sub)
        home = sub.at(Kind.STAFF)
        cur = _decided_str(dv) if dv is not None else (
            home.to_key() if home is not None else None)
        dots[sub.to_key()] = (sub, target)
        if cur == target:
            census["already_with_its_note"] += 1
            continue
        basis = tuple(x.id for x in (role, hv, dv) if x is not None)
        out = R.Verdict(
            id=log._next_id("vrd"), subject=sub, quantity=Q.GLYPH_OWNER,
            outcome=Outcome.DECIDED, value=target,
            decider="reconcile_dot_owners", reason="dot_follows_note",
            considered=basis, basis=basis,
            supersedes=dv.id if dv is not None else None,
            detail={"head": head, "was": cur})
        log.record(out)
        census["moved_to_its_note" if cur else "filed"] += 1
    # --- the dot-shaped notehead-class box that is a dot's own ink ----------
    page_dots: Dict[Tuple[int, int], List[Tuple[Any, str]]] = {}
    for key, (sub, target) in dots.items():
        for r in log.rows(Q.GLYPH_BOX, sub):
            bb = (r.detail or {}).get("bbox_page_px")
            if bb and len(bb) == 4:
                page_dots.setdefault((sub.page, sub.system), []).append(
                    (tuple(bb), target))
    if page_dots:
        for sub in log.subjects(Kind.GLYPH):
            npv = log.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, sub)
            if npv is None or npv.outcome is not Outcome.DECIDED \
                    or npv.value is not True:
                continue
            for r in log.rows(Q.GLYPH_BOX, sub):
                bb = (r.detail or {}).get("bbox_page_px")
                cls = (r.value[0] if isinstance(r.value, (list, tuple))
                       and r.value else "")
                if not bb or len(bb) != 4 \
                        or not str(cls).lower().startswith("notehead"):
                    continue
                for db, target in page_dots.get((sub.page, sub.system), ()):
                    if _box_overlap_of_smaller(tuple(bb), db) < DOT_TWIN_OVERLAP_MIN:
                        continue
                    if (bb[2] - bb[0]) > DOT_TWIN_MAX_RATIO * (db[2] - db[0]) \
                            or (bb[3] - bb[1]) > DOT_TWIN_MAX_RATIO \
                            * (db[3] - db[1]):
                        continue
                    census["dot_twin_boxes"] += 1
                    ov = log.verdict(Q.GLYPH_OWNER, sub)
                    ohome = sub.at(Kind.STAFF)
                    cur = _decided_str(ov) if ov is not None else (
                        ohome.to_key() if ohome is not None else None)
                    if cur == target:
                        break
                    basis = tuple(x.id for x in (npv, ov) if x is not None)
                    log.record(R.Verdict(
                        id=log._next_id("vrd"), subject=sub,
                        quantity=Q.GLYPH_OWNER, outcome=Outcome.DECIDED,
                        value=target, decider="reconcile_dot_owners",
                        reason="dot_follows_note", considered=basis,
                        basis=basis,
                        supersedes=ov.id if ov is not None else None,
                        detail={"twin_of_a_dot": True, "was": cur}))
                    census["dot_twin_moved"] += 1
                    break
    return dict(census)


def _box_overlap_of_smaller(a, b) -> float:
    ix0, iy0 = max(a[0], b[0]), max(a[1], b[1])
    ix1, iy1 = min(a[2], b[2]), min(a[3], b[3])
    if ix1 <= ix0 or iy1 <= iy0:
        return 0.0
    small = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
    return ((ix1 - ix0) * (iy1 - iy0)) / small if small > 0 else 0.0


# ───────────────────────────── ROADMAP 2.274 step 2: the witnessed page-ink arc runs, bound to notes ─────────────────────────────
# (in THIS module so that the wiring / inventory checks' AST walk follows `_page_binding` and its helpers as the decision's own reads, as they do for `adjudicate_arc_kind`)

def _witness_by_ink(ev: Evidence, page: Any, items: Sequence[Tuple[Any, Dict[str, Any]]], rows: Sequence[Any]) -> Dict[int, List[str]]:
    """ROADMAP 2.305 r2 (Sean's r1 tile 5, Brahms p11 staff 12 bar 3: "no arc between those two notes; one arc goes from the second note into the next measure").
    A detector arc box is cut by its CELL: the box drawn for an arc that leaves a bar starts at the cell's left edge, where there is no arc ink, so GATHER's
    witness test (the run covers half the box's WIDTH, `page_arcs.WITNESS_SHARE`) fails, the real run stays unwitnessed and the old path pairs the box with the
    first head under its width (the wrong note). Here a box that witnesses NO run is measured against its INKED width instead: the union of every run's ink
    inside it. Where that is at least `page_arc_bind.MIN_PIECE_SP` and ONE run covers `page_arcs.WITNESS_SHARE` of it, the box witnesses that run (the run then
    binds its own ends; the box's own old-path arc is replaced if the run is written). Same share, no new number; it only ADDS a witness to ink that is there.
    Returns {item index: [box subjects]}."""
    from .. import page_arc_bind as PB
    from ..page_arcs import WITNESS_SHARE
    witnessed = set()
    for r in rows:
        witnessed.update(str(w) for w in ((r.detail or {}).get("witnesses") or ()))
    out: Dict[int, List[str]] = {}
    seen = set()
    for arow in ev.rows(Q.ARC_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        key = arow.subject.to_key()
        if key in witnessed or key in seen:
            continue
        seen.add(key)
        gb = ev.rows(Q.GLYPH_BOX, subject=arow.subject)
        box = ((gb[-1].detail or {}).get("bbox_page_px") if gb else None)
        if not box or len(box) != 4:
            continue
        sp = float(items[0][1].get("space_page_px") or 0.0) if items else 0.0
        best = PB.inked_witness([float(v) for v in box], [dt.get("points") or () for _r, dt in items], sp, WITNESS_SHARE)
        if best is not None:
            out.setdefault(best, []).append(key)
    return out


def _seen_by(binder: Any, ctx: Dict[str, Any]) -> Any:
    """ROADMAP 2.474: the binder, remembering the staff's heads and the `usable` test it was handed (what the run's own binding saw; read by `_chord_note_own_ties`)."""
    def f(heads_, sp_, usable_, end_pitch_, alt_, d_, unread_=None):
        ctx.update(heads=heads_, usable=usable_)
        return binder(heads_, sp_, usable_, end_pitch_, alt_, d_, unread_)
    return f


def _open_ends_after_all(ev: Evidence, page: Any, ctx: Dict[int, Dict[str, Any]], used: List[str]) -> None:
    """ROADMAP 2.608 (`OMR_ARC_OPEN_END_FROM_ITS_LINE`, default ON (landed 2026-12-22); the rule is `arc_open_end`'s): AFTER every run of the page is bound and the chord's own ties
    are asked (`_chord_note_own_ties`), a run still left with an OPEN end (`unbound`, never the system's edge) is bound again with the same binder, its open ends
    read from the arc's own line: its tip on one note's ink (head, stem, beam); else the note its tip has only just passed (round 4, GUESSED); else the first ink
    its curve carried on meets, if one note's (no reach chooses between two notes; ink two heads share names neither). A TIE IS NOT THIS READER'S (round 4): a
    run witnessed by a box read as a tie, or that re-binds to one pitch on neighbouring notes, is left as the binder left it. The
    re-bound run is written only where `_page_binding` (unchanged) reads its kind on the two notes it now binds; otherwise it stays as it was (`open_end_tried`).
    An end bound only by the carried curve is written GUESSED (blue), carrying its candidates. A run any earlier rule wrote is never asked."""
    from .. import page_arc_bind as PB
    taken = {(c["entry"].get("start"), c["entry"].get("stop")) for c in ctx.values() if c.get("entry") and c["entry"].get("status") == PB.WRITTEN}
    for i, c in ctx.items():
        e = c.get("entry")
        if e is None or c.get("binder") is None or e.get("status") != PB.ABSTAINED:
            continue
        if not any(((e.get(s_) or {}).get("unbound") and not (e.get(s_) or {}).get("edge")) for s_ in ("left", "right")):
            continue
        if e.get("kind_unread") or e.get("kind") == "tie" or _witnesses_a_tie(ev, e):
            # round 4: A TIE IS NOT THIS READER'S. A run one of whose witnessing boxes is a tie (`_witnesses_a_tie`: the detector's class, filed at
            # GATHER), or whose kind is already the binder's, is left exactly as the binder left it (Breitkopf p1 Viola 17,
            # Flute 12: round 2 re-bound a tie's run to another head and EXPORT wrote it as a slur in place of the detector's tie)
            e["open_end_tried"] = {"refused": "a_tie_is_not_this_readers"}
            continue
        d, r = c["d"], c["row"]
        wit = _open_end_witness(ev, page, r.detail or {}, c.get("run") or d, float(d.get("space_page_px") or (c.get("run") or {}).get("space_page_px") or 0.0))
        if not wit:
            continue
        orig = c["binder"]

        def filled(heads_, sp_, usable_, end_pitch_, alt_, d_, unread_=None, _o=orig, _w=wit):
            return _o(heads_, sp_, usable_, end_pitch_, alt_, dict(d_, open_ends=_w), unread_)
        b = _page_binding(ev, None, page_run=(d, c["home"], "page_arc/%s" % r.id, r.id,
                                              lambda heads_, sp_, usable_, end_pitch_, alt_, unread_=None, _b=filled, _d=d: _b(heads_, sp_, usable_, end_pitch_, alt_, _d, unread_)))
        if not b:
            continue
        got = {s_: (b.get(s_) or {}).get("open_end") for s_ in ("left", "right") if (b.get(s_) or {}).get("open_end")}
        if not got:
            ref = {s_: (b.get(s_) or {}).get("open_end_refused") for s_ in ("left", "right") if (b.get(s_) or {}).get("open_end_refused")}
            if ref:
                e["open_end_tried"] = {"refused": ref}
            continue
        if b.get("kind") == "tie":
            # round 4: the re-bound run's two notes are one pitch and neighbours -- a tie, and a tie is not this reader's: left as the binder left it
            e["open_end_tried"] = {"bound": got, "kind": "tie", "refused": "a_tie_is_not_this_readers", "start": b.get("start"), "stop": b.get("stop")}
            continue
        if not (b.get("kind") in ("tie", "slur") and b.get("start") and b.get("stop") and b["start"] != b["stop"]) or (b["start"], b["stop"]) in taken:
            e["open_end_tried"] = {"bound": got, "kind": b.get("kind"), "why": b.get("why"), "start": b.get("start"), "stop": b.get("stop")}
            continue
        was = e.get("why")
        for k in ("rule", "relation", "closest", "why", "unbound", "kind_unread", "kind_evidence", "guessed_end", "local_positions"):
            e.pop(k, None)
        e.update(status=PB.WRITTEN, kind=b["kind"], start=b["start"], stop=b["stop"], relation=b.get("relation"), crosses_barline=b.get("crosses_barline"),
                 rule=b.get("rule"), left=b.get("left"), right=b.get("right"), was=was, open_end=got)
        if b.get("kind_follows_guessed_head"):
            e["kind_follows_guessed_head"] = b["kind_follows_guessed_head"]
        carried = _AOE.guessed_sides(e)
        if carried:
            # the guess carries its candidates: the note bound, and the other -- the next note outward where the tip had just passed its note (round 4),
            # else the end left open as before
            e["open_end_guessed"] = {"sides": carried, "kind": b["kind"], "word": _AOE.guess_word(e),
                                     "candidates": [x for s_ in carried for x in (b[s_]["head"], (("note:" + str(b[s_]["open_end_other"]))
                                                    if b[s_].get("open_end_other") else "open:" + str(b[s_].get("was"))))]}
        taken.add((b["start"], b["stop"]))
        used.extend(b.get("head_ids") or ())


def _file_refused_binding(ev: Evidence, entry: Dict[str, Any], b: Dict[str, Any], why: str, dt: Dict[str, Any], sp: float, home: str) -> None:
    """What a run whose binding (`b`, `_page_binding` on staff `home`) wrote nothing files on its entry: the reason, each unbound end with its candidates and margin, the
    system's edge the join across systems picks up, and what each end read. One body for the page pass and for a run bound again on another staff (ROADMAP 2.726)."""
    from .. import page_arc_bind as PB
    entry.update(status=PB.ABSTAINED, why=why)
    if kind_unread_drawn(why, b):
        # ROADMAP 2.614 r6 (only with `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, whose places are the `half_note_head_ink` source): an end's
        # place read along its stem, but the boxes or a tall end's readings do not agree with it -- the kind is unread and the arc is drawn
        # and marked, never dropped (full-size p8 Horn 251-252: the dashed arc was lost; p2 Horns 67-68: the arc left unmarked)
        # ROADMAP 2.593 r5: an end whose place is GUESSED and whose candidates do not all give one kind -- the same: the kind is unread and the
        # notes are marked (`arc: tie or slur unread`), never a tie broken or a slur written from a first guess
        # ROADMAP 2.305 r2: both ends name two heads, and their positions do not tell tie from slur: the arc is this ink's and its KIND is unread. Its
        # witnessing boxes write nothing either (rule 8: the old path's slur is the guess this refusal is) -- counted by EXPORT, never a slur.
        entry.update(kind_unread=True, start=b["start"], stop=b["stop"], local_positions=b.get("local_positions"))
        if b.get("relation_source") == "head_place_guessed":
            entry["guessed_end"] = True
    for s_ in ("left", "right"):
        if b[s_].get("unbound"):
            entry.setdefault("unbound", {})[s_] = {k: v for k, v in b[s_].items() if k in ("unbound", "candidates", "margin_spaces")}
    if why == "system_edge":
        side = "left" if b["left"].get("edge") else "right"
        other = b["right"] if side == "left" else b["left"]
        if other.get("head") and not (b["left"].get("edge") and b["right"].get("edge")):
            e = (dt.get("core_ends") or dt["ends"])[0 if side == "left" else 1]
            entry.update(edge=side, edge_head=str(other["head"]), x_end=float(e[0]), sp=sp, staff_key=home)
            if PB.join_by_height_enabled() and b.get("side") in ("above", "below") and sp > 0:
                # ROADMAP 2.358 (iii): the piece's curve and the height of its edge end below its own staff's top line -- what the join across
                # the break compares (`page_arc_bind.pair_by_height`)
                sl = [r_ for r_ in ev.rows(Q.STAFF_LINES, subject=R.Subject.from_key(home))
                      if isinstance(r_.value, (list, tuple)) and len(r_.value) == 5]
                if sl:
                    entry.update(shape=b["side"], y_end_spaces=round((float(e[1]) - float(sl[-1].value[0])) / sp, 3))
    if b.get("relation") is not None:
        entry["relation"] = b.get("relation")
    if b.get("start") and b.get("stop"):
        # ROADMAP 2.305 r6 (job 2, measurement): both ends bound and the KIND refused -- what each end's step and position read, so the cause of the
        # refusal can be traced to the reader that left it (a step unread, two readings in conflict, a head between, an accidental)
        entry["kind_evidence"] = {k: b.get(k) for k in ("start", "stop", "start_step", "stop_step", "start_step_source", "stop_step_source", "dy_spaces",
                                                         "local_dy_spaces", "local_positions", "relation_source", "between", "between_heads",
                                                         "crosses_barline", "accidental", "contested_end")
                                  if b.get(k) is not None}


def _arc_neighbour_reads(ev: Evidence, page: Any) -> Dict[str, Any]:
    """What ROADMAP 2.726's rule three and 2.728's four rules ask of the page beside the curves and heads (`arc_with_its_neighbours`, `arc_whole_curve`), each read at its own subject."""
    return {"signs": lambda: ev.verdicts(Q.ACCIDENTAL_OWNER, scope=Scope.SELF_AND_DESCENDANTS, subject=page),
            "signs_before": lambda: ev.verdicts(Q.SIGN_BEFORE_NOTE, scope=Scope.SELF_AND_DESCENDANTS, subject=page) if _hears_both_sign_readers(ev) else (),
            "clef": lambda staff: ev.verdict(Q.CLEF, subject=staff),
            "key": lambda staff: ev.verdict(Q.KEY_SIGNATURE, subject=staff),
            "slot": lambda staff: ev.verdict(Q.SLOT_INDEX, subject=staff),
            "slots": lambda: ev.verdicts(Q.SLOT_INDEX, scope=Scope.SELF_AND_DESCENDANTS, subject=page),
            "part": lambda document: ev.verdict(Q.PART_PARTITION, subject=document),
            "note_marks": lambda: ev.rows(Q.NOTE_MARK, subject=page)}


def _arcs_to_the_staff_of_their_notes(ev: Evidence, page: Any, out: List[Dict[str, Any]], items: Sequence[Tuple[Any, Dict[str, Any]]],
                                      peers: Sequence[Dict[str, Any]], ctx: Optional[Dict[int, Dict[str, Any]]], used: List[str], skip: int) -> None:
    """ROADMAP 2.726 rule ONE (`OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES`, default ON 2026-12-31 (Sean); the rule, its nevers and ink-or-box are `arc_with_its_neighbours`'): after every run is
    bound on its own staff, a run the binder REFUSED there whose two ink tips both stand at the notes of ONE neighbouring staff is bound on that staff, by the same binder.
    The later steps of the pass (the chord's own ties, the open ends, the ink's last word) then see it there. `skip`: the entries of `out` before the first of `items`."""
    from .. import arc_with_its_neighbours as AWN
    from .. import page_arc_bind as PB
    from .. import chord_tie_pair as CTP
    ink = None
    for i, (r, dt) in enumerate(items):
        e = out[skip + i]
        if e.get("status") != PB.ABSTAINED or not e.get("home") or e.get("kind_unread") or (e.get("start") and e.get("stop")) or e.get("why") == "no_ends":
            continue          # a run bound on its own staff, or whose kind only is open there, is that staff's
        if ink is None:
            ink = CTP._PageInk(ev, page, out, items)
        if not ink.notes:
            return
        sp = float(dt["space_page_px"])
        rd = r.detail or {}
        own_strokes = {int(o) for o in ((rd.get("tip_ink") or {}).get("own") or ())}
        tips = AWN.ink_tips(rd, dt)
        home = str(e["home"])
        hs = R.Subject.from_key(home)

        def look(key, beside=()):
            return [AWN.tip_to_heads(t, ink.heads(key, own_strokes), ink.staff_of(key)["boxes"], sp, beside) for t in tips]
        others, beside = {}, []
        for nb in (hs.staff - 1, hs.staff + 1):
            if nb >= 0:
                k = R.Subject(Kind.STAFF, hs.page, hs.system, nb).to_key()
                if ink.staff_of(k)["boxes"]:
                    others[k] = look(k)
                    beside += ink.heads(k, own_strokes)
        got = AWN.staff_of_both_ends(look(home, beside), others)
        if not got.get("to"):
            if got.get("refused"):
                e[AWN.STAFF_KEY] = got
            continue
        near = str(got["to"])
        cells = {}
        for crow in ev.rows(Q.CELL_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=R.Subject.from_key(near)):
            if isinstance(crow.value, (list, tuple)) and len(crow.value) == 4:
                cells[crow.subject.cell or 0] = (float(crow.value[0]), float(crow.value[2]))
        ns = R.Subject.from_key(near)
        binder = PB.closest_binder(PB.facing_ends(peers, i, [ns.system, ns.staff]), cells, ink_ends=not e.get("witnesses"))
        c: Dict[str, Any] = {}
        binder = _seen_by(binder, c)
        d = PB.curve_detail(dt, sp)
        b = _page_binding(ev, None, page_run=(d, near, "page_arc/%s" % r.id, r.id,
                                              lambda heads_, sp_, usable_, end_pitch_, alt_, unread_=None, _b=binder, _d=d: _b(heads_, sp_, usable_, end_pitch_, alt_, _d, unread_)))
        if b.get("start") and b.get("stop") and any(o is not e and o.get("status") == PB.WRITTEN and (o.get("start"), o.get("stop")) == (b["start"], b["stop"]) for o in out):
            e[AWN.STAFF_KEY] = dict(got, to=None, refused="another_curve_already_joins_those_notes", candidates=[{"staff": near}])
            continue          # the curve stays where it was filed: seen there, never written twice
        was = {k: e.pop(k) for k in ("why", "unbound", "kind_evidence", "relation", "edge", "edge_head", "x_end", "sp", "staff_key", "shape", "y_end_spaces", "owner_far_side") if k in e}
        e.update(home=near, home_from=AWN.RULE_WHOSE_NOTES, left=b.get("left"), right=b.get("right"))
        e[AWN.STAFF_KEY] = dict(got, was=home, was_why=was.get("why"))
        if b.get("kind") in ("tie", "slur") and b.get("start") and b.get("stop") and b["start"] != b["stop"]:
            e.update(status=PB.WRITTEN, kind=b["kind"], start=b["start"], stop=b["stop"], relation=b.get("relation"), crosses_barline=b.get("crosses_barline"), rule=b.get("rule"),
                     closest=[s_ for s_ in ("left", "right") if b[s_].get("outside_window")])
            if b.get("kind_follows_guessed_head"):
                e["kind_follows_guessed_head"] = b["kind_follows_guessed_head"]
            used.extend(b.get("head_ids") or ())
        else:
            why = b.get("why") or next((b[s_].get("unbound") for s_ in ("left", "right") if b[s_].get("unbound")), None) or "no_kind"
            _file_refused_binding(ev, e, b, why, dt, sp, near)
        if ctx is not None:
            ctx.setdefault(i, {}).update(c, entry=e, d=d, home=near, row=r, binder=binder, side=b.get("side"), b=b, run=dt)


def _chord_note_own_ties(ev: Evidence, ctx: Dict[int, Dict[str, Any]], used: List[str]) -> None:
    """ROADMAP 2.474 (`OMR_ARC_CHORD_NOTE_OWN_TIE`; the rule is `page_arc_bind.chord_twin`'s block): after every run of the page is bound ALONE, an arc whose end the binder
    refused for "which note" (`page_arc_bind.TWIN_ANSWERS`), or a slur that binds the very note its twin binds, is bound again with its TWIN -- the arc on the other side
    of the same two two-note chords -- as the second witness: the upper arc to the upper note, the lower to the lower. The re-bound arc is written only where Sean's tie
    rule on the two notes it now binds reads a TIE (`_page_binding`, unchanged); any other reading leaves the arc as its own binding left it (`chord_twin_tried` records
    what was asked). Where the chord shows only one read note at an end, a SLUR that took the twin's note there is held unread (kind unread, nothing written) unless
    the twin is itself a slur (two slurs on one chord pair stay slurs)."""
    from .. import page_arc_bind as PB

    def bound(c):
        e = c["entry"]
        ke = e.get("kind_evidence") or {}
        return (e.get("start") or ke.get("start")), (e.get("stop") or ke.get("stop"))

    def view(c):
        d = c["d"]
        st, sp_ = bound(c)
        return {"side": c.get("side"), "ends": [(float(d["x_left_page"]), float(d["y_left_page"])), (float(d["x_right_page"]), float(d["y_right_page"]))],
                "start": st, "stop": sp_, "heads": c.get("heads") or (), "usable": c.get("usable")}

    ready = {i: c for i, c in ctx.items() if c.get("entry") is not None and c.get("heads") is not None}
    for i, c in ready.items():
        e = c["entry"]
        unb = [((e.get(s_) or {}).get("unbound")) for s_ in ("left", "right")]
        refused = (e.get("status") == PB.ABSTAINED and e.get("why") == "end_unbound" and any(unb)
                   and all(u in PB.TWIN_ANSWERS for u in unb if u))
        if refused:
            for s_ in ("left", "right"):
                en = e.get(s_) or {}
                m_ = en.get("margin_spaces")
                if en.get("unbound") == "end_far_beyond_head" and (m_ is None or float(m_) < -PB.TWIN_REACH_SPACES):
                    refused = False          # hangs well past the note: another staff's or another note's arc, not this chord's (Brahms p1 bar 11)
                if en.get("head") and (en.get("outside_window") or en.get("via_stem_tip")):
                    refused = False          # its other end reached its note from afar: not a tie hanging at its chord
        slur = e.get("status") == PB.WRITTEN and e.get("kind") == "slur"
        # ROADMAP 2.595 way 2 (a) (`OMR_ARC_TWO_AT_ONE_NOTE`, ON): a written TIE bound to the very two notes another written tie on the OTHER side binds -- a cap and a
        # cup on one note pair, the two ties of a two-note chord read onto one note -- is asked again with its twin (the arc away from its own note is re-bound)
        dup_tie = (PB.two_at_one_note_enabled() and e.get("status") == PB.WRITTEN and e.get("kind") == "tie" and c.get("side") in ("above", "below")
                   and any(o is not c and o["entry"].get("status") == PB.WRITTEN and o["entry"].get("kind") == "tie" and o.get("side") in ("above", "below")
                           and o.get("side") != c.get("side") and bound(o) == bound(c) for o in ready.values()))
        if not (refused or slur or dup_tie):
            continue
        me = view(c)
        got, twin = None, None
        for j, t in ready.items():
            if j == i or t["home"] != c["home"]:
                continue
            tv = view(t)
            if slur and me["start"] != tv["start"] and me["stop"] != tv["stop"]:
                continue          # a written slur is asked again only where it binds a note its twin binds
            if dup_tie and not slur and not refused and (me["start"], me["stop"]) != (tv["start"], tv["stop"]):
                continue          # 2.595 (a): only against the tie bound to the same two notes
            got = PB.chord_twin(me, tv)
            if got is not None:
                twin = t
                break
        if got is None:
            continue
        if got.get("unread"):
            # one note read where the twin stands: this arc's note is the other one, which nobody read. A SLUR written there read its kind off the twin's note: where the
            # twin is not itself a slur (a tie, or a kind unread), the pair may be two ties -- this arc's kind is unread, nothing written (rule 8; Sean's tied dyads
            # Litolff p3 Clarinets 50-51 and 54-55 were written as slurs across the two pitches). Two slurs on one chord pair stay slurs (a slur is the chord's).
            twin_slur = twin["entry"].get("status") == PB.WRITTEN and twin["entry"].get("kind") == "slur"
            if slur and not twin_slur and me["start"] and me["stop"] and me["start"] != me["stop"]:
                for k in ("kind", "rule", "relation", "closest"):
                    e.pop(k, None)
                e.update(status=PB.ABSTAINED, why=got["why"], unread_end=got["unread"], was="slur", chord_twin=twin["row"].id,
                         kind_unread=True, start=me["start"], stop=me["stop"])          # its first note says "arc: tie or slur unread"
            continue
        lk, rk = got["left"], got["right"]
        if any(o is not c and o["entry"].get("status") == PB.WRITTEN and o["entry"].get("kind") == "tie" and bound(o) == (lk, rk) for o in ready.values()):
            continue              # those two notes already carry their tie: never a second tie where one arc's ink is printed
        orig = c["binder"]

        def forced(heads_, sp_, usable_, end_pitch_, alt_, d_, unread_=None, _o=orig, _l=lk, _r=rk, _t=twin["row"].id):
            b_ = _o(heads_, sp_, usable_, end_pitch_, alt_, d_, unread_)
            for s_, k_ in (("left", _l), ("right", _r)):
                if b_[s_].get("head") != k_:
                    b_[s_] = {"head": k_, "by_rule": True, "chord_twin": _t, "was": b_[s_].get("unbound") or b_[s_].get("head")}
            return b_
        d = c["d"]
        r = c["row"]
        b = _page_binding(ev, None, page_run=(d, c["home"], "page_arc/%s" % r.id, r.id,
                                              lambda heads_, sp_, usable_, end_pitch_, alt_, unread_=None, _b=forced, _d=d: _b(heads_, sp_, usable_, end_pitch_, alt_, _d, unread_)))
        if not (b.get("kind") == "tie" and b.get("start") and b.get("stop") and b["start"] != b["stop"]):
            # the rule binds TIES: re-bound, the two notes do not read one pitch (or the kind is refused) -- the arc stays as its own binding left it (a slur over two
            # different notes is not re-read from its twin; the notes' positions are not this rule's)
            e["chord_twin_tried"] = {"twin": twin["row"].id, "left": lk, "right": rk, "kind": b.get("kind"), "why": b.get("why")}
            continue
        was = e.get("kind") or e.get("why")
        for k in ("rule", "relation", "closest", "why", "unbound", "kind_unread", "kind_evidence"):
            e.pop(k, None)
        e.update(status=PB.WRITTEN, kind="tie", start=b["start"], stop=b["stop"], relation=b.get("relation"), crosses_barline=b.get("crosses_barline"),
                 rule=b.get("rule"), left=b.get("left"), right=b.get("right"), was=was, chord_twin=twin["row"].id)
        used.extend(b.get("head_ids") or ())


#: ROADMAP 2.595 way 2 (b): a slur over the same two notes as the tie under it ends over those notes -- each end of its ink within this many spaces (the page's own
#: space) of the tie's end. Ours, from one case each side: Brahms p1 Bassoon bar 11 (left 0.6 sp: the same note; right 2.2 sp: Sean's slur goes one note on).
#: NOT CONFIRMED beyond Brahms.
STACKED_SAME_NOTES_SPACES = 1.0


def _stacked_tie_and_slur(ctx: Dict[int, Dict[str, Any]]) -> None:
    """ROADMAP 2.595 way 2 (b) (`OMR_ARC_TWO_AT_ONE_NOTE`, ON; the rule is `page_arc_bind.ENV_TWO_AT_ONE_NOTE`'s block): two written TIES bound to the same two notes, on
    the same side, whose INK runs apart all along their common stretch (blank paper wider than the thicker stroke between them: `stacked_apart`, on each run's own traced
    points and thickness) are a tie and a slur over one pair of notes -- the nearer the notes stays the tie (page-facts, ROADMAP 2.75), the farther becomes a slur over
    the same two notes. Read from the ink: which is nearer is the side of the gap (above: the lower curve is nearer). Two runs whose ink touches are left as they are
    (one curve read twice is one arc); three or more on one pair are not this rule."""
    from .. import page_arc_bind as PB
    groups: Dict[Tuple[Any, Any, str], List[Dict[str, Any]]] = {}
    for c in ctx.values():
        e = c.get("entry")
        if not e or e.get("status") != PB.WRITTEN or e.get("kind") != "tie" or c.get("side") not in ("above", "below") or not e.get("start") or not e.get("stop"):
            continue
        groups.setdefault((e["start"], e["stop"], c["side"]), []).append(c)
    for (_st, _sp, side), cs in groups.items():
        if len(cs) != 2:
            continue
        a, b = cs
        da, db = a.get("run") or a["d"], b.get("run") or b["d"]          # the run's own traced points and stroke thickness
        sp = float(da.get("space_page_px") or 0.0)
        if sp <= 0 or not da.get("points") or not db.get("points"):
            continue
        thick = sp * max(float(da.get("thickness_spaces") or 0.0), float(db.get("thickness_spaces") or 0.0))
        apart = PB.stacked_apart(da["points"], db["points"], max(thick, 1.0))
        if apart is None:
            continue
        _gap, mean_b_minus_a = apart
        # above the notes the nearer curve is the LOWER one (larger y); below, the upper one
        b_lower = mean_b_minus_a > 0
        outer = (a if b_lower else b) if side == "above" else (b if b_lower else a)
        inner = b if outer is a else a
        oe = outer["entry"]
        po = sorted(float(p[0]) for p in (outer.get("run") or outer["d"])["points"])
        pi = sorted(float(p[0]) for p in (inner.get("run") or inner["d"])["points"])
        past = max(abs(po[0] - pi[0]), abs(po[-1] - pi[-1])) / sp
        if past > STACKED_SAME_NOTES_SPACES:
            # the farther arc's ink ends well past where the tie's ends (Brahms p1 Bassoon bar 11: 2.2 sp past, and Sean's slur runs one note further than the tie):
            # it was bound short, to the tie's notes -- which notes it joins is not read. Kind and notes unread, MARKED on its first note; never written as a slur
            # on the tie's notes and never merged silently into the tie (before, the file counted it as a second arc naming the tie's pair)
            for k in ("rule", "relation", "closest"):
                oe.pop(k, None)
            oe.update(status=PB.ABSTAINED, why="stacked_outer_ends_past_the_tie", was="tie", kind_unread=True, stacked_over=inner["row"].id,
                      stacked_past_spaces=round(past, 3))
            continue
        oe.update(kind="slur", was="tie", rule="stacked_outer_is_slur", stacked_over=inner["row"].id,
                  stacked_gap_spaces=round(_gap / sp, 3))


_OPEN_END_MEMO: Dict[str, Any] = {"log": None, "pages": {}}


def _witnesses_a_tie(ev: Evidence, entry: Dict[str, Any]) -> bool:
    """ROADMAP 2.608 round 4: one of the run's witnessing boxes is a TIE by the detector's class on its `Q.ARC_BOX` row -- filed at GATHER, the one kind
    fact this pass may read: `Q.ARC_KIND` and `Q.TIE_PAIR` are decided before the page binding, but `settle_page_arc_by_sounding` (EVALUATE, caused by
    this binding) overturns `Q.ARC_KIND`, so reading either would close a loop (`test_staged_cause_reads_effect_2_356`). A tie the detector called a
    slur (Breitkopf p1 Flute 12) is not seen here: the re-bound run's own kind (one pitch, neighbours) is the second guard."""
    for w in entry.get("witnesses") or ():
        try:
            sub = R.Subject.from_key(str(w))
        except Exception:
            continue
        if any(str(r_.value) == "tie" for r_ in ev.rows(Q.ARC_BOX, subject=sub)):
            return True
    return False


def _open_end_notes(ev: Evidence, page: Any) -> Dict[str, Any]:
    """ROADMAP 2.608: the page's note ink (`arc_open_end.notes_of_page`) from the page stroke map (`Q.PAGE_STROKE`) and the page's heads -- the head
    claims' own strokes and the notehead boxes no claim holds, `adjudicators/tremolo_binding`'s construction (the box is where to look, the ink decides).
    Memoised per log and page."""
    from .. import arc_open_end as AOE
    if _OPEN_END_MEMO["log"] is not ev.log:
        _OPEN_END_MEMO["log"] = ev.log
        _OPEN_END_MEMO["pages"] = {}
    pk = page.to_key()
    if pk in _OPEN_END_MEMO["pages"]:
        return _OPEN_END_MEMO["pages"][pk]
    heads: List[Dict[str, Any]] = []
    for r in ev.rows(Q.CLAIMED_AREA, subject=page):
        dd = r.detail or {}
        if dd.get("standing", "READ") != "READ":
            continue
        if dd.get("owner") == "head" and dd.get("page_strokes") and dd.get("members"):
            heads.append({"strokes": [int(o) for o in dd["page_strokes"]], "members": [str(k) for k in dd["members"]], "rep": dd.get("rep"), "box": dd.get("oval")})
    strokes: Dict[int, Dict[str, Any]] = {}
    for r in ev.rows(Q.PAGE_STROKE, subject=page):
        dd = r.detail or {}
        if dd.get("ordinal") is None or not dd.get("bbox_page_px"):
            continue
        strokes[int(dd["ordinal"])] = {"kind": r.value, "box": [float(v) for v in dd["bbox_page_px"]], "touches": dd.get("touches") or (),
                                       "thickness": float(dd.get("thickness_spaces") or 0.0), "component": dd.get("component")}
    gbox: Dict[str, List[float]] = {}
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        dd = r.detail or {}
        bb = dd.get("bbox_page_px")
        if dd.get("category") == "notehead" and bb and len(bb) == 4:
            gbox[r.subject.to_key()] = [float(v) for v in bb]
    claimed = {k for h in heads for k in h["members"]}
    for h in heads:
        bs = [bb for bb in [h.get("box")] + [gbox.get(k) for k in h["members"]] if bb]
        h["box"] = [min(x[0] for x in bs), min(x[1] for x in bs), max(x[2] for x in bs), max(x[3] for x in bs)] if bs else None
    heads = [h for h in heads if h["box"]]
    for k, bb in sorted(gbox.items()):
        if k not in claimed:
            heads.append({"strokes": [], "members": [k], "rep": k, "box": bb})
    notes = AOE.notes_of_page(strokes, heads) if strokes else None
    _OPEN_END_MEMO["pages"][pk] = notes
    return notes


def _open_end_witness(ev: Evidence, page: Any, run: Dict[str, Any], piece: Dict[str, Any], sp: float) -> Optional[Dict[str, Any]]:
    """ROADMAP 2.608: the witness of the run's own two tips, for the sides where this piece's end IS the run's end (a cut piece's inner end has no tip)."""
    from .. import arc_open_end as AOE
    tips, ink = run.get("tip_ends"), run.get("tip_ink")
    if not tips or not ink or len(tips) != 2:
        return None
    notes = _open_end_notes(ev, page)
    if not notes:
        return None
    rp, pp = run.get("points") or [], piece.get("points") or []
    sides = {}
    for k, s_ in enumerate(("left", "right")):
        # a cut piece keeps only the run's own outer end(s): its points end where the run's do
        if not piece.get("trimmed") or (rp and pp and abs(float(rp[-k][0]) - float(pp[-k][0])) < 0.5):
            sides[s_] = ink.get(s_)
    if not sides:
        return None
    sides["own"] = ink.get("own") or []          # round 2: the strokes the slur's own line lies on (a gather before round 2 has none)
    return AOE.witness_of_run(sides, notes, {"left": tips[0], "right": tips[1]}, sp)


def kind_unread_drawn(why: Optional[str], b: Dict[str, Any]) -> bool:
    """Whether a page-arc run whose kind was not read is still DRAWN, with its kind unread and its notes marked (`arc: tie or slur unread`),
    never dropped: both ends are bound notes, and the kind was refused because the two places do not tell tie from slur -- a step between
    (2.305 r2), an end whose place is only guessed (2.593 r5), or (ROADMAP 2.614 r6, only with `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, whose
    places are the `half_note_head_ink` source) an end whose place was read along its stem while the boxes or another reading disagree.
    NEVER: an end not bound to a note; any other refusal (an end off the system, one head at both ends ...)."""
    if not (b.get("start") and b.get("stop")):
        return False
    if why == "step_between":
        return True
    if why == "step_unread" and b.get("relation_source") == "head_place_guessed":
        return True
    return why in ("step_conflict", "step_unread") and "half_note_head_ink" in (b.get("start_step_source"), b.get("stop_step_source"))


def _plain_ink_place(ev: Evidence, key: str) -> Tuple[Optional[int], bool]:
    """ROADMAP 2.637 rule 2 (`tie_or_slur_by_ink`): `(the line or space the head's own ink reads plainly, or None; whether its place was left between two
    readings)`. The far-head ledger count where one is filed (an unread count is NO place: page-facts, a far head is placed by its ledger lines only); else
    the half-note place read along its stem (2.614, the accessor `position.half_note_place_for_arcs`); else the first look at the head's own ink where it
    reads one place and its box agrees (`head_place_second.plain_step_of`). NEVER the raw row of the ink place reader, never the rounded box position."""
    from .. import head_place_second as _HPS
    from .position import half_note_place_for_arcs
    sub = R.Subject.from_key(key)
    narrowed = False
    for p in ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=sub):
        d = p.detail or {}
        if "head_place_from_ink" in d and ("head_place_box_disagrees" in d or d.get("head_place_candidates")):
            narrowed = True
    v = ev.verdict(Q.NOTEHEAD_POSITION, subject=sub)
    if v is not None:
        return (int(v.value) if v.outcome is Outcome.DECIDED and v.value is not None else None), narrowed
    hn = ev.verdict(Q.HALF_NOTE_HEAD_PLACE, subject=sub)
    if hn is not None:
        place = half_note_place_for_arcs(hn.outcome, hn.value, hn.reason, hn.detail)
        if place is not None:
            return int(place), narrowed
    for p in ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=sub):
        d = p.detail or {}
        if "head_place_from_ink" in d:
            return _HPS.plain_step_of(d), narrowed
    return None, narrowed


def _written_place(ev: Evidence, key: str) -> Optional[int]:
    """ROADMAP 2.744: the line or space `restate_pitch` will write this note at (ledger count, half note read along its stem, else its place row)."""
    sub = R.Subject.from_key(key)
    for q in (Q.NOTEHEAD_POSITION, Q.HALF_NOTE_HEAD_PLACE):
        v = ev.verdict(q, subject=sub)
        if v is not None and v.outcome is Outcome.DECIDED and v.value is not None:
            return int(v.value)
    rows = _place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=sub), ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=sub))
    return int(round(float(rows[0].value))) if rows and rows[0].value is not None else None


def _name_ties_by_both_heads_ink(ev: Evidence, page: Any, out: List[Dict[str, Any]]) -> None:
    """ROADMAP 2.744 (under `OMR_ARC_BOUND_FIRST_THEN_NAMED`; the rule is `arc_named_after`'s docstring). A printed head boxed twice (one page head, or one claimed area) takes the
    one place its boxes' ink agrees on, as 2.637 reads it (`tie_or_slur_by_ink.place_of_group`)."""
    from .. import tie_or_slur_by_ink as TSI
    members: Dict[str, set] = {}
    for crow in ev.rows(Q.CLAIMED_AREA, subject=page):
        cd = crow.detail or {}
        if cd.get("standing", "READ") == "READ" and cd.get("owner") == "head" and cd.get("members"):
            mem = {str(k) for k in cd["members"]}
            for k in mem:
                members.setdefault(k, set()).update(mem)
    heads_of: Dict[str, Dict[str, set]] = {}

    def group(key: str) -> set:
        staff = R.Subject.from_key(key).at(Kind.STAFF)
        sk = staff.to_key()
        if sk not in heads_of:
            gid: Dict[str, List[str]] = {}
            for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=staff):
                if (row.detail or {}).get("category") != "notehead":
                    continue
                mg = ev.rows(Q.MARK_GROUP, subject=row.subject)
                if mg and (mg[-1].detail or {}).get("identity") == "page_head":
                    gid.setdefault(str(mg[-1].value), []).append(row.subject.to_key())
            heads_of[sk] = {k: set(mem) for mem in gid.values() for k in mem}
        return heads_of[sk].get(key, set()) | members.get(key, set())

    def ink_of(key: str) -> Optional[int]:
        own = _plain_ink_place(ev, key)[0]
        return TSI.place_of_group(own, [_plain_ink_place(ev, m)[0] for m in group(key) if m != key])[0]

    def boxes_read(key: str) -> List[Tuple[str, int]]:
        return [(m, q) for m, q in ((m, _plain_ink_place(ev, m)[0]) for m in sorted(group(key)) if m != key) if q is not None]

    _ANA.name_ties_by_ink(out, lambda k: _written_place(ev, k), ink_of, boxes_read)


def _ties_and_slurs_judged_by_ink(ev: Evidence, page: Any, out: List[Dict[str, Any]], items: Sequence[Tuple[Any, Dict[str, Any]]]) -> None:
    """ROADMAP 2.637 (`OMR_TIE_OR_SLUR_JUDGED_BY_INK`, LANDED ON 2026-12-24; THE RULE AND ITS NEVERS ARE `tie_or_slur_by_ink`'s docstring). The page pass's LAST step:
    every run the binder WROTE (rule 5: no other run is asked) is judged by its ink --
      1. each end of the curve belongs to the note whose head's own ink the curve's ink end reaches (`tie_or_slur_by_ink.end_by_ink`, the head's ink from
         2.608's `notes_of_page`, the curve's own strokes left out); where the ink does not name the binder's head, the curve has no ink ends;
      2. each head's line or space is the one its own ink reads plainly (`_plain_ink_place`); a head boxed twice takes the place its boxes agree on;
      3. same line or space, neighbouring notes, same accidental: a tie; another accidental or notes between: a slur; different places: a slur;
      4. only where a head is in trouble -- its BOX overlaps another head's box by a third (a box test that only says when to ask), or its place was left
         between two readings -- is the curve asked: a tie's ends stand level, a slur's between two places do not; where it disagrees: BLUE;
      6. no plain place, or no ink ends (the ink is silent): the run keeps today's answer and stays plain; its `ink_judged` says its kind still comes
         from the boxes because its ink was silent (`source: box`, `silence: no_ink_end | no_plain_place`, the words in `evidence`), and the page verdict
         counts them (`detail["kind_from_box"]`, `tie_or_slur_by_ink.box_counts`). The blue version is one named option in the code
         (`tie_or_slur_by_ink.SILENT_IS_BLUE`, no environment variable); a run already written GUESSED (blue) stays so.
    BLUE (a troubled head the curve disagrees with) is GUESSED: the run stays written with today's kind and carries `ink_judged_guessed` (both kinds, the words, the reason); EXPORT draws it blue.
    Rule 7: today's kind and the ink's are both kept in `ink_judged` on the run, whatever is written."""
    from .. import tie_or_slur_by_ink as TSI
    from .. import page_arc_bind as PB
    dts: Dict[Tuple[Any, Any], Tuple[Any, Dict[str, Any]]] = {}
    for r, dt in items:
        dts[(r.id, dt.get("piece") if dt.get("trimmed") else None)] = (r, dt)
    # a page with no stroke map (a record from before the page's ink was mapped) holds no head's ink at all: the rule is not asked there -- nothing on
    # the page is judged, and nothing is changed (the switch has no evidence to read; this is not rule 6's silent head, which is a head on a mapped page)
    notes = _open_end_notes(ev, page) if getattr(ev, "log", None) is not None else None
    if not notes:
        return
    ink_of: Dict[str, List[int]] = {}
    for o, who in (notes.get("owner") or {}).items():
        for i in who:
            for k in (notes["heads"][i].get("members") or ()):
                ink_of.setdefault(str(k), []).append(int(o))
    strokes = notes.get("strokes") or {}
    # the stem each head's ink is joined to (`notes_of_page`: a vertical stroke whose ink touches the head's): its strokes, for a slur on the stem side
    stem_strokes_of: Dict[str, List[int]] = {}
    by_sid: Dict[int, List[int]] = {}
    for o, sid in (notes.get("stem_of") or {}).items():
        by_sid.setdefault(int(sid), []).append(int(o))
    for sid, his in (notes.get("stem_heads") or {}).items():
        for i in his:
            for k in (notes["heads"][i].get("members") or ()):
                stem_strokes_of.setdefault(str(k), []).extend(by_sid.get(int(sid), ()))
    # a head's own ink where 2.290's head claim measured it: the claim's OVAL (the head's ink extent, or a head's size on its own ink centre) and its
    # members (one printed head boxed twice); a head no claim holds keeps the strokes centred in it (`page_stems.head_ink`)
    oval_of: Dict[str, List[float]] = {}
    claim_of: Dict[str, Tuple[str, ...]] = {}
    for crow in ev.rows(Q.CLAIMED_AREA, subject=page):
        cd_ = crow.detail or {}
        if cd_.get("standing", "READ") != "READ" or cd_.get("owner") != "head" or not cd_.get("members"):
            continue
        ov = cd_.get("oval")
        mem_ = tuple(sorted(str(k) for k in cd_["members"]))
        for k in mem_:
            claim_of[k] = mem_
            if ov and len(ov) == 4:
                oval_of[k] = [float(v) for v in ov]
    staff_memo: Dict[str, Dict[str, Any]] = {}
    place_memo: Dict[str, Tuple[Optional[int], bool]] = {}

    def staff_of(home: str) -> Dict[str, Any]:
        if home in staff_memo:
            return staff_memo[home]
        st = R.Subject.from_key(home)
        boxes: Dict[str, Tuple[Any, List[float]]] = {}
        for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=st):
            bb = (row.detail or {}).get("bbox_page_px")
            if (row.detail or {}).get("category") == "notehead" and bb and len(bb) == 4 and row.subject.to_key() not in boxes:
                boxes[row.subject.to_key()] = (row, [float(v) for v in bb])
        group: Dict[str, Tuple[str, ...]] = {}
        gid: Dict[str, List[str]] = {}
        for k, (row, _b) in boxes.items():
            mg = ev.rows(Q.MARK_GROUP, subject=row.subject)
            if mg and (mg[-1].detail or {}).get("identity") == "page_head":
                gid.setdefault(str(mg[-1].value), []).append(k)
        for mem in gid.values():
            for k in mem:
                group[k] = tuple(sorted(mem))
        for k in boxes:
            if k in claim_of:
                group[k] = tuple(sorted(set(group.get(k, (k,))) | set(claim_of[k])))
        read = {k for k in boxes if _head_usable(ev, k) and _head_read(ev, k)}
        lines = [r_ for r_ in ev.rows(Q.STAFF_LINES, subject=st) if isinstance(r_.value, (list, tuple)) and len(r_.value) == 5]
        staff_memo[home] = dict(boxes=boxes, group=group, read=read, lines=[float(v) for v in lines[-1].value] if lines else None)
        return staff_memo[home]

    for e in out:
        if not TSI.asked(e):
            continue
        got = dts.get((e.get("row"), e.get("piece")))
        if got is None or not e.get("home"):
            continue
        r, dt = got
        sp = float(dt.get("space_page_px") or 0.0)
        S = staff_of(str(e["home"]))
        if sp <= 0:
            continue
        own = {int(o) for o in (((r.detail or {}).get("tip_ink") or {}).get("own") or ())}
        heads = []
        Ls = S["lines"]
        half = (Ls[4] - Ls[0]) / 8.0 if Ls else None
        for k in sorted(S["read"]):
            if k in oval_of:
                ink = [oval_of[k]]
            else:
                ink = [strokes[o]["box"] for o in ink_of.get(k, ()) if o in strokes and o not in own]
                if not ink and k in S["boxes"]:
                    # the head's ink is one piece with the curve's own line (the tie printed touching its head, one stroke on the page map): that
                    # stroke's ink AT the head -- its extent within the head's box (STILL BOX: the box says how much of the fused stroke is the head)
                    bb = S["boxes"][k][1]
                    for o in ink_of.get(k, ()):
                        if o in strokes and o in own:
                            sb = strokes[o]["box"]
                            cut = [max(sb[0], bb[0]), max(sb[1], bb[1]), min(sb[2], bb[2]), min(sb[3], bb[3])]
                            if cut[2] > cut[0] and cut[3] > cut[1]:
                                ink.append(cut)
            if k not in place_memo:
                place_memo[k] = _plain_ink_place(ev, k)
            pk_ = place_memo[k][0]
            stem_end = None
            sb_ = [strokes[o]["box"] for o in stem_strokes_of.get(k, ()) if o in strokes and o not in own]
            if sb_ and ink:
                # the stem's free end: its last space away from the head (stem up: its top; stem down: its bottom)
                x0_, y0_ = min(b[0] for b in sb_), min(b[1] for b in sb_)
                x1_, y1_ = max(b[2] for b in sb_), max(b[3] for b in sb_)
                hy = (min(b[1] for b in ink) + max(b[3] for b in ink)) / 2.0
                stem_end = [x0_, y0_, x1_, min(y1_, y0_ + sp)] if hy > (y0_ + y1_) / 2.0 else [x0_, max(y0_, y1_ - sp), x1_, y1_]
            heads.append({"key": k, "group": S["group"].get(k, (k,)), "ink": ink, "stem_end": stem_end,
                          "level_y": (Ls[0] + pk_ * half) if (half and pk_ is not None) else None})
        cd = PB.curve_detail(dt, sp)
        side = _arc_claim.curve_side(cd.get("trace"), sp) if cd else None
        core = dt.get("core_ends") or [dt["points"][0][:2], dt["points"][-1][:2]]
        ends_ok: List[Optional[str]] = []
        ends_rec: List[Any] = []
        for k_, key in ((0, e["start"]), (1, e["stop"])):
            g, why = TSI.end_by_ink(core[k_], side, heads, sp, stem_side=(e.get("kind") == "slur"))
            mine = set(S["group"].get(str(key), (str(key),))) | {str(key)}
            # the evidence: what ink the binder's own head has on the map (an end the ink does not give to it says why)
            hk = next((h for h in heads if h["key"] in mine and h["ink"]), None)
            ink_note = dict(read=str(key) in S["read"], oval=str(key) in oval_of, strokes=len(ink_of.get(str(key), ())),
                            ink=bool(hk), d_spaces=(round(min(TSI._dist_box(float(core[k_][0]), float(core[k_][1]), b) for b in hk["ink"]) / sp, 3) if hk else None))
            if g is None:
                ends_ok.append(TSI.NO_INK_END)
                ends_rec.append({"none": why, "binder": str(key), "binder_ink": ink_note})
            elif mine & set(g["group"]):
                ends_ok.append(None)
                ends_rec.append({"head": g["head"], "d_spaces": g["d_spaces"]})
            else:
                ends_ok.append(TSI.INK_END_ANOTHER_HEAD)
                ends_rec.append({"head": g["head"], "d_spaces": g["d_spaces"], "binder": str(key), "binder_ink": ink_note})
        places, pwhy, trouble, trouble_why = [], [], False, []
        for key in (e["start"], e["stop"]):
            mem = [m for m in S["group"].get(str(key), (str(key),)) if m != str(key)]
            own_p, nar = _plain_ink_place(ev, str(key))
            others = []
            for m in mem:
                pm, nm = _plain_ink_place(ev, m)
                others.append(pm)
                nar = nar or nm
            p_, w_ = TSI.place_of_group(own_p, others)
            places.append(p_)
            pwhy.append(w_)
            if nar:
                trouble = True
                trouble_why.append([str(key), "place_between_two_readings"])
            # BOX (when to ask only): a box of this head overlapping another head's box of its bar by a third
            cell = "/".join(str(key).split("/")[:5]) + "/"
            mine = set(mem) | {str(key)}
            for m in mine:
                if m not in S["boxes"]:
                    continue
                for o, (_row, ob) in S["boxes"].items():
                    if o not in mine and o.startswith(cell) and TSI.boxes_overlap_a_third(S["boxes"][m][1], ob):
                        trouble = True
                        trouble_why.append([str(key), "box_overlaps", o])
        # the curve's two ends for its level: the line's own tips where this piece's end is the run's end, else where the piece's ink stops
        rd = r.detail or {}
        te = rd.get("tip_ends")
        tips = []
        for k_ in (0, 1):
            pp, rp = dt.get("points") or [], rd.get("points") or []
            run_end = (not dt.get("trimmed")) or (pp and rp and abs(float(rp[-k_][0]) - float(pp[-k_][0])) < 0.5)
            tips.append(te[k_] if (te and len(te) == 2 and run_end) else core[k_])
        apart = TSI.curve_steps_apart(tips, S["lines"])
        between = acc = None
        if e["kind"] == TSI.SLUR and e.get("rule") not in TSI.SAME_PLACE_RULES and places[0] is not None and places[0] == places[1]:
            # rule 3 asked here: today's binder read two places; the ink reads one -- notes between (today's count, BOX identifies them) and the accidental
            hd = {}
            for k, (row, bb) in S["boxes"].items():
                hd[k] = {"key": k, "cx": (bb[0] + bb[2]) / 2.0, "cy": (bb[1] + bb[3]) / 2.0, "w": bb[2] - bb[0], "h": bb[3] - bb[1], "cell": row.subject.cell or 0}
            if e["start"] in hd and e["stop"] in hd:
                ends_g = set(S["group"].get(e["start"], ())) | set(S["group"].get(e["stop"], ()))
                pool = [h for k, h in hd.items() if k in S["read"] and (k not in ends_g or k in (e["start"], e["stop"]))]
                between = len(_arc_claim.heads_between(hd[e["start"]], hd[e["stop"]], pool, lambda k: k in S["read"]))
                if not between:
                    def t(k):
                        h = hd[k]
                        return (S["boxes"][k][0], h["cell"], h["cx"], h["cy"], h["w"], h["h"])
                    st_ = _accidental_state(ev, t(e["stop"]))
                    if st_ == "none":
                        acc = "none"
                    elif st_ == "printed":
                        al, ar = _printed_alteration(ev, t(e["start"])), _printed_alteration(ev, t(e["stop"]))
                        acc = "restated" if (al is not None and al == ar) else ("changed" if (al is not None and ar is not None) else "unread")
                    else:
                        acc = "unread"
        res = TSI.judge(e["kind"], e.get("rule"), (ends_ok[0], ends_ok[1]), (places[0], places[1]), (pwhy[0], pwhy[1]), trouble, apart, between, acc)
        already_blue = bool(e.get("kind_follows_guessed_head") or e.get("open_end_guessed"))
        rec = dict(res, today=e["kind"], today_rule=e.get("rule"), ends=ends_rec, ink_places=places, trouble=trouble, trouble_why=trouble_why[:4],
                   curve_steps_apart=None if apart is None else round(apart, 3))
        if res.get("silent") and already_blue and res["verdict"] == TSI.BLUE:
            rec.update(verdict=TSI.KEEP, why="already_written_guessed")
        e["ink_judged"] = rec
        v = rec["verdict"]
        if v in (TSI.TIE, TSI.SLUR) and v != e["kind"]:
            e.update(kind=v, was=e["kind"], rule="tie_or_slur_by_ink")
            for fk in ("kind_follows_guessed_head", "open_end_guessed"):
                if e.get(fk):
                    e[fk] = dict(e[fk], chosen=v, kind=v, candidates=[v, TSI.SLUR if v == TSI.TIE else TSI.TIE])
        elif v == TSI.BLUE:
            # GUESSED: the run stays written with today's kind, its element and notes blue, carrying both kinds as candidates (EXPORT's
            # `_arc_follows_guess_index`). Not withdrawn: measured on the truth pages (2.637 build), a tie taken out of the file and drawn only as the 2.621
            # seen curve lost the accidental it carries into the next bar -- his B4 written Bb4 with nothing marked
            e["ink_judged_guessed"] = TSI.guessed_carrier(e["kind"], rec["why"])


@decision(
    quantity=Q.PAGE_ARC_BINDING,
    checkable=Checkable.MIXED,
    checked_by=(
        "a TIE's two bound heads sound ONE pitch -- EXPORT compares the two placed pitches and refuses (and counts) a pair that differs",
        "the two ends of one run are two DIFFERENT heads of the run's own staff, in one voice (EXPORT refuses one head at both ends and two voices)",
    ),
    implicates=(Q.PAGE_ARC_BINDING, Q.ARC_KIND, Q.TIE_PAIR, Q.NOTEHEAD_STAFF_POSITION),
    composed_from=(Q.PAGE_ARC, Q.GLYPH_BOX, Q.NOTEHEAD_STAFF_POSITION),
    scope=Kind.PAGE,
    wants=(Q.PAGE_ARC, Q.ARC_BOX, Q.NOTEHEAD_STAFF_POSITION, Q.NOTEHEAD_STAFF_POSITION_INK, Q.GLYPH_BOX, Q.STEM, Q.ARC_OWNER, Q.ARC_IS_NOT_AN_ARC, Q.GLYPH_OWNER,
           Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, Q.CELL_BOX, Q.NOTEHEAD_POSITION, Q.HALF_NOTE_HEAD_PLACE, Q.ACCIDENTAL_STAFF_POSITION, Q.ACCIDENTAL_OWNER,
           Q.CELL_STAFF_SPACE, Q.MARK_GROUP, Q.PAGE_STROKE, Q.CLAIMED_AREA, Q.STAFF_LINES,
           Q.CLEF, Q.KEY_SIGNATURE, Q.SLOT_INDEX, Q.PART_PARTITION,          # ROADMAP 2.726 rule three
           Q.NOTE_MARK,          # ROADMAP 2.728 rule A: a note's own staccato, its ink
           Q.SIGN_BEFORE_NOTE, Q.SIGN_BY_ITS_INK),          # ROADMAP 2.734: the second sign reader, and whether a box called a sign reads as one
    subjects_from=Q.PAGE_ARC,
    reasons=("bound", "none_bound", "no_witnessed_run"),
    mode=Mode.ADDITIVE,
)
def adjudicate_page_arc_binding(ev: Evidence) -> Ruling:
    """ROADMAP 2.274 step 2 (flag `OMR_PAGE_ARC_WRITE`, default ON; the rule is `page_arc_bind`'s docstring): ONE page-wide pass, AFTER the heads are read, over the page's
    `Q.PAGE_ARC` runs that a detector arc box WITNESSES. Each run's two ends are bound to notes by the SAME code as a detector curve (`_page_binding`, 2.223's, with `page_run`), with the
    closest-note rule (`page_arc_bind.closest_binder`), measured from the ink's own end, and the kind follows by Sean's tie rule on the two bound heads. The detector's class is not
    an input. A run that binds both ends to two different heads and reads a kind is `written`; any other is `abstained` with the reason (an end unbound, two columns about equally
    near, a chord end that cannot choose, one head at both ends, same pitch with heads between, a step unread ...), and the old path keeps the mark. A run with one end bound and
    the other off the system's edge is `abstained` with `edge` set: EXPORT may join it to the run that picks up on the next system. One verdict per page; `detail["runs"]` one
    entry per run (see `Q.PAGE_ARC_BINDING`)."""
    from .. import page_arc_bind as PB
    page = ev.subject
    rows = [r for r in ev.rows(Q.PAGE_ARC, scope=Scope.SELF_AND_DESCENDANTS, subject=page)
            if r.value == "run" and (r.detail or {}).get("ends") and (r.detail or {}).get("space_page_px")]
    # round 2 (cause b): a run is cut at every bridged gap of 2 spaces or more (`page_arc_bind.pieces_of`): a stretch of columns with no ink seen is where two arcs meet at a note
    # or where a tail of the next arc was carried on through a blanked head. Each stretch of 3 spaces or more is a piece bound ALONE; a shorter one is a tail and is dropped.
    items: List[Tuple[Any, Dict[str, Any]]] = []
    no_ink: List[Tuple[Any, Dict[str, Any]]] = []
    # ROADMAP 2.305 r2: the page's notehead boxes not refused as heads -- where one traced run dips to a head between its ends, it is two arcs meeting there
    head_boxes = []
    withheld = _found_heads_withheld_from_arcs(ev, page.page)          # ROADMAP 2.603 r3 (`page_own_hollow_heads.WHY_SECOND_ARCS_AS_READ`)
    for hrow in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        hb = (hrow.detail or {}).get("bbox_page_px")
        if (hrow.detail or {}).get("category") == "notehead" and hb and len(hb) == 4 and _head_usable(ev, hrow.subject.to_key()) \
                and hrow.subject.to_key() not in withheld:
            head_boxes.append([float(v) for v in hb])
    for r in rows:
        dt0 = dict(r.detail or {})
        sp0 = float(dt0["space_page_px"])
        ps = [q for pc in PB.pieces_of(dt0, sp0) for q in PB.split_at_meeting_heads(pc, head_boxes, sp0)]
        if not ps:
            no_ink.append((r, dt0))
        if len(ps) > 1:
            ps = [dict(pc, piece=k) for k, pc in enumerate(ps)]
        for pc in ps:
            items.append((r, pc))
    details = [dt for _r, dt in items]
    extra_w = _witness_by_ink(ev, page, items, rows)
    peers =[dict(ends=dt.get("core_ends") or dt.get("ends"), staff=dt.get("staff") or [0, 0]) for dt in details]          # the ink's own ends, as the binder uses
    out: List[Dict[str, Any]] = []
    used: List[str] = []
    twin_on = PB.chord_note_own_tie_enabled()          # ROADMAP 2.474 (`OMR_ARC_CHORD_NOTE_OWN_TIE`, default ON since 2026-12-14)
    twin_ctx: Dict[int, Dict[str, Any]] = {}
    for r, dt0 in no_ink:
        out.append({"ordinal": dt0.get("ordinal"), "row": r.id, "status": PB.ABSTAINED, "witnesses": [], "why": "no_stretch_of_ink"})
    for i, (r, dt) in enumerate(items):
        entry: Dict[str, Any] = {"ordinal": dt.get("ordinal"), "row": r.id, "status": PB.NOT_WITNESSED, "witnesses": []}
        if dt.get("trimmed"):
            entry["piece"] = dt.get("piece")
            entry["x_range"] = [float(dt["points"][0][0]), float(dt["points"][-1][0])]
        out.append(entry)
        sp = float(dt["space_page_px"])
        ws = []
        if extra_w.get(i):
            entry["witness_by_ink"] = list(extra_w[i])
        for w in list(dt.get("witnesses") or ()) + list(extra_w.get(i) or ()):
            try:
                wsub = R.Subject.from_key(str(w))
            except Exception:
                continue
            anv = ev.verdict(Q.ARC_IS_NOT_AN_ARC, subject=wsub)
            if anv is not None and anv.outcome is Outcome.DECIDED and anv.value is True:
                continue          # a box ADJUDICATE refused as an arc (a staff line, a barline) witnesses nothing
            ws.append(str(w))
        if not ws:
            if not PB.needs_no_detector_box():
                entry["why"] = "no_usable_witness" if dt.get("witnesses") else "no_detector_box"
                continue
            # ROADMAP 2.369 (1): a detector box is only a witness -- the run is bound on its own ink, as a witnessed one is (the rule: `page_arc_bind.needs_no_detector_box`)
            entry["unwitnessed"] = "no_usable_witness" if dt.get("witnesses") else "no_detector_box"
        entry["witnesses"] = ws
        # the staff: the witnessing boxes' decided owner where they agree, else the staff nearest the run's middle (the row's own `staff`)
        owners = []
        for w in ws:
            ov = ev.verdict(Q.ARC_OWNER, subject=R.Subject.from_key(w))
            if ov is not None and ov.outcome is Outcome.DECIDED and isinstance(ov.value, str) and ov.value:
                owners.append(ov.value)
        st = dt.get("staff") or [0, 0]
        own_row = R.Subject(Kind.STAFF, page.page, int(st[0]), int(st[1])).to_key()
        disagree = False
        if owners and len(set(owners)) == 1:
            home = owners[0]
            entry["home_from"] = "witness_owner"
            disagree = home != own_row          # arcs-r2 fix 4, judged after the binding below
        else:
            home = own_row
            entry["home_from"] = "run_staff" if not owners else "witnesses_disagree"
        entry["home"] = home
        d = PB.curve_detail(dt, sp)
        if d is None:
            entry.update(status=PB.ABSTAINED, why="no_ends")
            continue
        cells_ = {}
        for crow in ev.rows(Q.CELL_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=R.Subject.from_key(home)):
            if isinstance(crow.value, (list, tuple)) and len(crow.value) == 4:
                cells_[crow.subject.cell or 0] = (float(crow.value[0]), float(crow.value[2]))
        binder = PB.closest_binder(PB.facing_ends(peers, i, st), cells_, ink_ends=not ws)
        if twin_on:
            binder = _seen_by(binder, twin_ctx.setdefault(i, {}))
        b = _page_binding(ev, None, page_run=(d, home, "page_arc/%s" % r.id, r.id,
                                              lambda heads_, sp_, usable_, end_pitch_, alt_, unread_=None, _b=binder, _d=d: _b(heads_, sp_, usable_, end_pitch_, alt_, _d, unread_)))
        # ROADMAP 2.305 r9 (page-facts: an arc is OVER its notes): which ends name no note of this staff because this staff's notes stand on the arc's far side
        # (`page_arc_bind.far_side_ends`, the rule in its docstring; Sean's P184/P186/P195 cups under staff 5, P205/P209 caps over staff 9, Brahms p0)
        def _box_of(key):
            gb_ = ev.rows(Q.GLYPH_BOX, subject=R.Subject.from_key(str(key)))
            return (gb_[-1].detail or {}).get("bbox_page_px") if gb_ else None
        far = PB.far_side_ends(b, d, _box_of)
        hs_ = R.Subject.from_key(home)
        near = None
        if len(far) == 2 and b.get("side") in ("above", "below") and hs_.staff is not None:
            # a cap's notes are BELOW it, a cup's ABOVE: the neighbouring staff on the arc's own side
            near = R.Subject(Kind.STAFF, hs_.page, hs_.system, hs_.staff + (1 if b["side"] == "above" else -1)).to_key()
        cells2 = {}
        if near is not None:
            for crow in ev.rows(Q.CELL_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=R.Subject.from_key(near)):
                if isinstance(crow.value, (list, tuple)) and len(crow.value) == 4:
                    cells2[crow.subject.cell or 0] = (float(crow.value[0]), float(crow.value[2]))
        if cells2:
            # ROADMAP 2.305 (the staff of an arc is where its INK lies; page-facts: an arc is OVER its notes): BOTH ends' heads on the staff taken from the witnessing
            # box's owner (or the run's own nearest-staff row) stand on the arc's FAR side -- that staff's notes are not this ink's (Litolff p13 run 31: the cup under
            # the upper staff's tie bound to the lower staff's twin-tie heads, 3.4 sp below its ends). The arc's own side names the other staff: bind there, ONCE; the
            # same binder decides or abstains. Only detector boxes owned by that staff are this run's witnesses (a box of the first staff keeps its own arc).
            binder2 = PB.closest_binder(PB.facing_ends(peers, i, st), cells2, ink_ends=not ws)
            if twin_on:
                binder2 = _seen_by(binder2, twin_ctx.setdefault(i, {}))
                binder = binder2
            b2 = _page_binding(ev, None, page_run=(d, near, "page_arc/%s" % r.id, r.id,
                                                   lambda heads_, sp_, usable_, end_pitch_, alt_, unread_=None, _b=binder2, _d=d: _b(heads_, sp_, usable_, end_pitch_, alt_, _d, unread_)))
            entry["owner_far_side"] = {"home": home, "ends": far}
            ws_own = []
            for w in ws:
                ov = ev.verdict(Q.ARC_OWNER, subject=R.Subject.from_key(w))
                if ov is not None and ov.outcome is Outcome.DECIDED and ov.value == near:
                    ws_own.append(w)
            b, home, disagree = b2, near, False
            entry.update(home=home, home_from="arc_side_after_far_side", witnesses=ws_own)
        entry["left"], entry["right"] = b.get("left"), b.get("right")
        if twin_on:
            twin_ctx.setdefault(i, {}).update(entry=entry, d=d, home=home, row=r, binder=binder, side=b.get("side"), b=b, run=dt)          # run: the traced ink (2.595)
        used.append(r.id)
        if disagree and b.get("kind") in ("tie", "slur") and any(float((b[s_] or {}).get("distance_spaces") or 0.0) > PB.END_REACH_SPACES for s_ in ("left", "right")):
            # arcs-r2 fix 4 (the staff is where the INK lies): the run's own staff (nearest its middle) and the witnessing box's owner disagree AND the owner's heads stand farther than the ink's reach
            # from an end (Brahms p18 run 7: both ends bound through stem tips 6.5 sp off, on the neighbouring staff). The ink decides, the owner is a second witness: UNREAD, the old path keeps its
            # arc. Where the owner's heads ARE reached (64 written runs on the hold-out pages disagree; the 5 crops looked at are right on the owner's staff) the binding stands.
            entry.update(status=PB.ABSTAINED, why="staff_ink_vs_owner", ink_staff=own_row)
            continue
        by_ink = {s_: (b[s_] or {}).get("reached") for s_ in ("left", "right") if (b[s_] or {}).get("by_ink")}
        if by_ink:
            entry["by_ink"] = by_ink          # ROADMAP 2.338: which ends the ink rule bound, and what ink each reached
        if b.get("kind") in ("tie", "slur") and b.get("start") and b.get("stop") and by_ink and PB.any_end_by_ink():
            # ROADMAP 2.338 (the rule's boundary, named both ways: a tie sits beside the ONE head it ties, level with it; a slur covers the chord):
            #  * an end the ink rule bound by a chord member no reader read is no tie's end -- the tie's ONE head is the unread one, and the read member
            #    it is written on may read "same" while the arc is a slur over the chord;
            #  * an end that reached a chord member nobody read is written on a READ member of that chord, so its kind was read from the wrong member: a
            #    slur stands only where the member the ink reached and the other end's note stand at clearly different positions (the binder's own
            #    `BIND_DIFFERENT_POSITION_SPACES`, measured from the two boxes); else the two members could be one pitch (a tie) -- unread.
            # Either way the kind is UNREAD, marked; never a tie, never a guessed slur (rule 8).
            # MEASURED, NOT ASSUMED: a tie whose ink ends at the STEM of its chord's outer member is a real tie (Brahms p5 run 174: two up-stem dyads tied
            # over their top heads, the ink ending at the stems; the OFF path wrote it and the crop agrees) -- the binder's side rule already names the outer
            # member, so a stem end is held only where the member it names was not read
            hold = b.get("kind") == "tie" and any(v == "unread_member" for v in by_ink.values())
            if not hold and b.get("kind") == "slur":
                for s_, v in by_ink.items():
                    if v != "unread_member":
                        continue
                    other = b["right" if s_ == "left" else "left"].get("head")
                    mb, ob = _box_of((b[s_] or {}).get("reached_member")), _box_of(other)
                    sp_ = float(d.get("space_page_px") or 0.0)
                    if not (mb and ob and sp_ > 0 and abs((mb[1] + mb[3]) - (ob[1] + ob[3])) / 2.0 / sp_ >= BIND_DIFFERENT_POSITION_SPACES):
                        hold = True
            if hold:
                entry.update(status=PB.ABSTAINED, why="tie_end_not_beside_its_head" if b.get("kind") == "tie" else "kind_read_off_another_member",
                             kind_unread=True, start=b["start"], stop=b["stop"])
                continue
        if b.get("kind") in ("tie", "slur") and b.get("start") and b.get("stop") and b["start"] != b["stop"]:
            entry.update(status=PB.WRITTEN, kind=b["kind"], start=b["start"], stop=b["stop"], relation=b.get("relation"),
                         crosses_barline=b.get("crosses_barline"), rule=b.get("rule"),
                         closest=[s_ for s_ in ("left", "right") if b[s_].get("outside_window")])
            if b.get("kind_follows_guessed_head"):
                entry["kind_follows_guessed_head"] = b["kind_follows_guessed_head"]          # ROADMAP 2.593 r7: written GUESSED (blue)
            used.extend(b.get("head_ids") or ())
        else:
            why = b.get("why") or next((b[s_].get("unbound") for s_ in ("left", "right") if b[s_].get("unbound")), None) or "no_kind"
            _file_refused_binding(ev, entry, b, why, dt, sp, home)
    from .. import arc_with_its_neighbours as _AWN
    from .. import chord_tie_pair as _CTP
    held = _CTP.HeldInk(ev, page, out, items)          # ROADMAP 2.759 (`OMR_ARC_NEVER_WRITTEN_ON_INK_HELD_UNREAD`, default ON 2027-01-01): every later curve rule runs through it
    if _AWN.whose_notes_enabled():
        held.run(_arcs_to_the_staff_of_their_notes, ev, page, out, items, peers, twin_ctx if twin_on else None, used, len(no_ink))          # ROADMAP 2.726 rule one (default ON 2026-12-31 (Sean))
    if twin_on:
        _chord_note_own_ties(ev, twin_ctx, used)
        if _AOE.enabled():
            _open_ends_after_all(ev, page, twin_ctx, used)          # ROADMAP 2.608: after every other rule, the chord's own ties included
        if PB.two_at_one_note_enabled():
            _stacked_tie_and_slur(twin_ctx)          # ROADMAP 2.595 way 2 (b): after every arc is bound, the chord's own ties included
    from .. import tie_or_slur_by_ink as _TSI
    if _TSI.enabled():
        held.run(_ties_and_slurs_judged_by_ink, ev, page, out, items)          # ROADMAP 2.637 (built OFF): the LAST step -- every written run judged by its ink
    if _CTP.enabled():
        held.run(_CTP.read_chords, ev, page, out, items)          # ROADMAP 2.697 (built OFF), after every other rule: a chord's two ties read as a pair
    if _AWN.pair_enabled():
        held.run(_AWN.write_pairs, ev, page, out, items)          # ROADMAP 2.726 rule two (default ON 2026-12-31 (Sean))
    if _AWN.changed_sign_enabled():
        held.run(_AWN.name_changed_signs, ev, page, out, items, _arc_neighbour_reads(ev, page))          # ROADMAP 2.726 rule three (default ON 2026-12-31 (Sean)): the kind is settled at EVALUATE
    from .. import arc_whole_curve as _AWC          # ROADMAP 2.728, four rules (C, D default ON 2026-12-31 (Sean); A, the tip, and B, pieces, still OFF), in this order: whole curves, then their ends, then what stands inside them
    if _AWC.pieces_enabled():
        held.run(_AWC.join_pieces, ev, page, out, items, _arc_neighbour_reads(ev, page))          # rule B
    if _AWC.tip_enabled():
        held.run(_AWC.ends_by_tips, ev, page, out, items, _arc_neighbour_reads(ev, page))          # rule A
    if _AWC.one_end_enabled():
        held.run(_AWC.never_only_one_end, ev, page, out, items, _arc_neighbour_reads(ev, page))          # rule C
    if _AWC.outer_enabled():
        held.run(_AWC.same_outer_note, ev, page, out, items, _arc_neighbour_reads(ev, page))          # rule D
    if _ANA.enabled():
        _ANA.leave_blue_where_a_sign_is_not_read(out)          # ROADMAP 2.734 (default ON 2027-01-01): after every rule that could name it
        held.run(_name_ties_by_both_heads_ink, ev, page, out)          # ROADMAP 2.744: one line or space only where both heads' ink says so
    if _AWN.whose_notes_enabled():
        _AWN.finish(out)          # ROADMAP 2.726: what these rules wrote is GUESSED (blue)
    n_w = sum(1 for e in out if e["status"] == PB.WRITTEN)
    n_a = sum(1 for e in out if e["status"] == PB.ABSTAINED)
    if not any(e["witnesses"] or e.get("unwitnessed") for e in out):
        return Ruling.abstain("no_witnessed_run", runs=out)
    value = {"runs": len(out), "written": n_w, "abstained": n_a, "not_witnessed": len(out) - n_w - n_a}
    det: Dict[str, Any] = {"runs": out}
    if withheld:
        det["found_heads_withheld"] = {"why": "a_found_head_a_second_from_its_stem_mate_arcs_left_as_read", "count": len(withheld),
                                       "by_reason": dict(Counter(str(v.get("why")) for v in withheld.values())),     # round 4
                                       "heads": {k: dict(v) for k, v in sorted(withheld.items())}}
    if _TSI.enabled():
        kfb = _TSI.box_counts(out)          # ROADMAP 2.637 rule 6: the written runs whose kind still comes from the boxes because their ink was silent
        if kfb:
            det["kind_from_box"] = kfb
    if n_w:
        return Ruling(value=value, reason="bound", used=tuple(dict.fromkeys(used)), detail=det)
    return Ruling(value=value, reason="none_bound", used=tuple(dict.fromkeys(used)), detail=det)
