"""The clef — five readers, a floor, and the ability to say "I don't know".

⚠️ WHAT IS DIFFERENT FROM TODAY, in one list:

  * Today the measure-cell detector argmax WINS AT ANY CONFIDENCE. There is
    no floor anywhere in the chain. Here a contest inside `MARGIN_FLOOR`
    abstains and records the margin.
  * Today the CV locator is silenced by PRESENCE (`transcribe.py:1953`,
    `if read_clef and locate_c_clefs and clef_source is None`) -- a detector
    clef at 0.11 permanently mutes it. Here every reader speaks and the
    scoring decides.
  * Today one crop is chosen for the locator by a boolean
    (`_header_cell_beats_measure_cell`), and on 14 of 14 divergent staves it
    chose the crop the reader COULD NOT READ while the other had already
    been read and thrown away in the same run. Here both crops are rows.
  * Today the losing candidates are recorded (`clef_evidence["contest"]`, 29
    writer references) and read by NOBODY. Here they are the input.

⚠️ AND WHAT IS NOT DIFFERENT: the readers. None is retrained, re-tuned or
rewritten. This is a change to how their opinions are combined.
"""

from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..adjudicate import (Candidate, Checkable, Evidence, Mode, Ruling, Term, decision,
                          tally)
from ..record import Kind, Q, READERS
# ⚠️ The ONE measured answer to "which clef family is this class name",
# imported rather than restated: it collapses both spellings of the
# vocabulary (`clefCAlto` and DeepScoresV2's `cClefAlto`) onto one core, and a
# second copy here is precisely how `_c_family_support` came to be keyed on a
# name the detector never emits.
#
# ⚠️ ROADMAP 3.4f ALSO IMPORTS THE LINE TABLE AND TOLERANCE, for the same
# reason: `CLEF_BY_FAMILY_LINE["C"]` and `DEFAULT_CONFIG.max_residual` are
# the ONE measured answer to "which line does this position name" -- the CV
# locator already trusts them (`clef_geometry.resolve_clef`), and a second
# copy here is exactly how a human's row would drift from the locator's.
#
# ⚠️ AND `_clef_core` / `clef_name_from_class`, for what a human's OWN class
# choice (`clefC` / `clefCAlto` / `clefCTenor`) claims -- manager review of
# the first cut of 3.4f: a specific sub-class is a READING, not a class-only
# guess, and geometry must not silently overrule it. A second name table here
# is exactly how that reading would drift from `clef_geometry`'s.
from ...clef_geometry import (CLEF_BY_FAMILY_LINE, DEFAULT_CONFIG, _clef_core,
                              clef_family, clef_name_from_class)

# ─────────────────────────────────────────────────────────────────────────────
# ⚠️ ASSUMED CONSTANTS. NOT ONE OF THESE IS MEASURED.
#
# They are deliberately coarse and few. The project's standing finding is that
# an uncalibrated probability is worse than none (ECE 0.1277, top bin promising
# 0.989 and delivering 0.692), so a detector's confidence is used as a TIER,
# never as a multiplier. Three tiers, because three is what the evidence can
# plausibly support and a fourth would be invention.
# ─────────────────────────────────────────────────────────────────────────────

CONF_HIGH = 0.60          # (A-CLEF-1)
CONF_LOW = 0.30           # (A-CLEF-1)

W_DETECTOR_HIGH = 3.0     # (A-CLEF-2)
W_DETECTOR_MID = 1.5
W_DETECTOR_LOW = 0.4
W_LOCATOR = 2.0           # the CV C-clef locator, per crop it read
W_SPECIALIST = 1.0
W_CARRY = 1.5             # this part's own reading on another system
W_INSTRUMENT = 1.0        # the instrument's expected clef
W_DOSSIER = 4.0           # external truth, when admitted

#: A contest closer than this abstains. (A-CLEF-3)
#:
#: ⚠️ THE FLOOR IS THE POINT, NOT ITS VALUE. Today there is no floor at all,
#: so the number matters far less than its existence: the reachable change is
#: "a staff whose readers disagree says so" rather than "the winner is
#: better chosen".
#:
#: ⚠️ AND IT CARRIES TWO JOBS (A-CLEF-6). With a single candidate the
#: runner-up is 0, so this is also an ABSOLUTE floor on a lone reading -- a
#: solitary clef at confidence 0.05 with nothing corroborating it does not
#: take a staff. That is deliberate, but a sweep of this constant moves both
#: behaviours at once and the two should be reported apart.
MARGIN_FLOOR = 1.0

_GLYPH_TO_CLEF = {
    "clefG": "treble",
    "clefF": "bass",
    "clefUnpitchedPercussion": "percussion",
}

#: The five clefs that are the SAME GLYPH on different lines.
C_CLEF_NAMES = ("alto", "tenor", "soprano", "mezzosoprano", "baritone")

#: The clefs `key_signature_geometry` has slot tables for. A run fitting all
#: four discriminates nothing.
_SLOT_TABLE_CLEFS = ("treble", "bass", "alto", "tenor")

#: What a `clefC` detection is worth as support for a C clef the LOCATOR
#: named. It cannot name one itself. (A-CLEF-5)
W_C_FAMILY = 1.5

#: What "this glyph is standing ON this staff" is worth. (A-CLEF-8)
#:
#: ⚠️ THE ONE CONSTANT IN THIS FILE THAT SITS ON AN EMPTY GAP RATHER THAN ON
#: AN ASSUMPTION, and the gap is wide. A measure cell is the staff plus four
#: staff spaces of air, so on a conductor's page a NEIGHBOURING staff's clef
#: lands in this staff's cell. Measured over two scanned pages, the six staves
#: whose clef could not decide each hold one glyph at **+3.1 to +3.5 steps**
#: and the rest at **-6.9, -5.8, -4.8, +13.3, +13.6, +14.8** -- nothing
#: between +3.5 and +13.3, nothing between -4.8 and +3.1.
#:
#: It must EXCEED `MARGIN_FLOOR`, because the population it is for is an exact
#: tie: five of those six score 3.0 against 3.0, two clef glyphs at high
#: confidence on one staff, and a term that only matches the floor leaves them
#: abstaining.
W_ON_THIS_STAFF = 1.5

#: A five-line staff spans 0..+8 steps measured DOWN from the top line. The
#: band is widened by one space each way because a clef's BOX centre is not
#: its notated line -- a bass clef reads +3.1..+3.5 here and a treble clef
#: sits lower in its own box.
#:
#: ⚠️ WIDE ON PURPOSE. The separation measured is 8 steps clear on the near
#: side, so nothing here needs a tight band; a tight one would start deciding
#: cases the evidence does not separate.
ON_STAFF_MIN_STEPS = -2.0
ON_STAFF_MAX_STEPS = 10.0

# ─────────────────────────────────────────────────────────────────────────────
# ⚠️ ROADMAP 2.11b -- A DETECTOR CLEF BOX WAY OFF THIS BAND IS DISCOUNTED, NOT
# JUST DENIED THE BONUS.
#
# 2.11 found a `clefG` box on Brahms 1 p.6 `staff/6/1/3` at `Q.CLEF_POSITION`
# 19.36 (~5.7 staff spaces below the bottom line -- a neighbour's clef
# bleeding into this staff's padded cell) deciding `treble` UNOPPOSED at
# `W_DETECTOR_HIGH` alone: `_stands_on_this_staff` already answered False for
# it (19.36 is nowhere near [-2, 10]), which correctly withheld the
# `stands_on_this_staff` BONUS -- but the base `detector@score` term below was
# unconditional, so the same reading that failed the on-staff test still won
# the staff by itself. The value existed and nothing read it.
#
# ⚠️ MEASURED FIRST, PER FAMILY, OFF THE THREE ACCEPTANCE RECORDS
# (`probe/price_position_bands.py`, `out/position-bands.json`), by matching
# every DETECTOR `Q.CLEF_GLYPH` row to its `Q.CLEF_POSITION` row (the same
# `y_center` join `_on_staff_rows` performs per-staff) and histogramming the
# position by family, over all three documents (n=1,482 matched):
#
#     G  (n=1,063, Litolff+Breitkopf+engraved): on-staff cluster 2.60..7.58;
#        off-staff clusters below -4.19 and above 12.92 -- gaps of 7.68-8.15
#        and 5.34-5.74 steps EACH SIDE of the on-staff cluster.
#     F  (n=322): on-staff cluster 1.42..3.74 (Litolff), 2.01..3.58
#        (Breitkopf), 3.35..3.40 (engraved); off-staff below -7.02 and above
#        12.98 -- gaps of >9 steps each side.
#     C  (n=97): TWO valid on-staff clusters, not one -- tenor's line (~2.0)
#        and alto's (~4.0..4.3), confirming 3.4f's own table
#        (`CLEF_BY_FAMILY_LINE["C"]`) rather than a single peak "on its
#        line"; off-staff only above 13.97 (Breitkopf) -- a 7.74-step gap.
#
# ⚠️ THE CUT IS NOT A NEW NUMBER. Every document's every family gap
# straddles the ALREADY-SHIPPED `ON_STAFF_MIN_STEPS`/`ON_STAFF_MAX_STEPS`
# band above (-2.0 falls inside every negative-side gap measured; 10.0 falls
# inside every positive-side gap measured) and no genuine on-staff reading of
# any family, on any of the three documents, sits outside it. A second,
# narrower definition of "on this staff" here would drift from the one two
# lines up the moment either is retuned -- so the DISCOUNT below reuses
# `_stands_on_this_staff`, the same predicate the bonus already trusted,
# rather than restating the band a third time.
OFF_STAFF_REASON = "clef_box_off_the_staff"


#: What "the measured accidental run fits this clef's slot table" is worth.
#: (A-CLEF-7) ⚠️ Contributed only when the fit DISCRIMINATES -- a run that fits
#: every candidate says nothing, and a 0-accidental key fits them all.
W_KEYSIG_FIT = 1.5


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.481 (flag `OMR_CLEF_UNSEEN_GUESS`, default ON since 2026-12-14, Sean "Land anything that is finished..."; deny-list: only 0/false/no/off or empty disables) -- A CLEF NOBODY SAW IS A GUESS.
#
# Sean 2026-12-13, asked whether a clef taken only from the instrument's name should be written blue instead of plain:
# *"Clef blue from instrument name"* (page-facts s2). In a musician's words: a clef is READ only where a clef mark was
# read on this staff's line. The instrument's usual clef and a key-signature fit are priors: they may choose among the
# clefs a mark offers and may confirm a mark; ALONE they make a GUESS -- the same clef, written, flagged blue with its
# candidates. Ours, one level up and not yet put to him: a key-signature fit alone, or the two together, is the same.
# NEVER a change in which clef is chosen, its margin or its candidates; NEVER a clef a mark supports (a weak mark plus
# the instrument is still a reading -- the boundary: any term below that is not a prior, even a C-clef mark whose
# line the instrument named, keeps the verdict as it was).
#
# WHY A PRIOR COULD DECIDE ALONE: `W_INSTRUMENT` (1.0) equals `MARGIN_FLOOR` (1.0), so a lone instrument term against
# no rival clears the floor by exactly its weight (A-CLEF-6 meant the floor to stop a lone reading, not a prior). When
# this file was written (2026-09-07) the instrument abstained on 22 of 22 and 27 of 27 scanned staves, so the term
# almost never spoke; once identity began deciding, the prior began deciding staves the page reader had missed.
# ─────────────────────────────────────────────────────────────────────────────
CLEF_UNSEEN_ENV = "OMR_CLEF_UNSEEN_GUESS"
#: The reason word a DECIDED clef carries when it rests on priors only; EXPORT writes it blue (`staged.export`).
CLEF_UNSEEN_REASON = "no_clef_mark_read"
#: The term names that are priors, never a reading of ink on this staff.
PRIOR_TERMS = ("instrument", "keysig_slot_fit")


def clef_unseen_guess_on() -> bool:
    return os.environ.get(CLEF_UNSEEN_ENV, "1").strip().lower() not in ("0", "false", "no", "off", "")


def rests_on_priors_only(terms: Sequence[Term]) -> bool:
    """True where every term behind a clef is a prior (the instrument's usual clef, a key-signature fit) -- no clef
    mark, no carried reading, no supplied sheet. An empty list is not "priors only": nothing stands behind it."""
    return bool(terms) and all(t.name in PRIOR_TERMS for t in terms)


def _clef_of(glyph_name: str) -> Optional[str]:
    """⚠️ A CLASS NAME CANNOT NAME A C CLEF. Every C clef returns None, on
    purpose -- `clefC` AND the fine `clefCAlto` / `clefCTenor`.

    Alto, tenor, soprano, mezzo and baritone are THE SAME GLYPH on different
    lines, so `clefC` says a C clef is present and nothing about WHICH -- only
    geometry can, which is exactly why `clef_geometry.py` exists.

    ⚠️⚠️ AND THE FINE SPELLINGS LOOK LIKE AN EXCEPTION AND ARE NOT, WHICH IS
    THE ONE THING A READER IS MOST LIKELY TO GET WRONG HERE. `clefCAlto` and
    `clefCTenor` are separate trained classes that DO appear to name the
    line, so adding them to `_GLYPH_TO_CLEF` reads like a free repair.

    Measured, it is not -- and THE FIRST DRAFT OF THIS PARAGRAPH OVERCLAIMED
    HOW, which the mutation battery caught and review did not. It said the
    class name would "flip a staff that is right today to wrong". On Brahms 1
    p3/s1/st11 the detector fires `clefCTenor` where the locator measures
    ALTO on TWO crops at 0.91 -- staff 11 of a 14-staff system whose staff 12
    reads tenor, i.e. viola over cello -- and naming the clef does NOT flip
    it: two crops are two signals, so alto holds 2.0 + 2.0 + 1.5 = 5.5
    against tenor's 3.0 + 1.5 = 4.5. What it does is take that staff from
    UNCONTESTED to a margin of exactly `MARGIN_FLOOR` (1.0), one crop or one
    confidence tier from a NARROWED verdict -- i.e. one step from losing its
    clef altogether.

    ⚠️ AND THE CORRECTION OVERCLAIMED TOO, WHICH IS WHY THE ARM EXISTS. It
    then said the class name flips any staff whose locator read ONE crop. Run
    over all nine affected staves with their real evidence
    (`benchmarks/omr-staged-c-clef-2026-09/clef_flip_arm.py`): **0 FLIP, 2
    margins eroded**. `staff/1/1/10` does have one crop and does NOT flip,
    because it also carries two `clefCAlto` detections that AGREE. No staff on
    either document has the shape that flips; 4.5-against-3.5 is a synthetic
    demonstration of the mechanism. Twice now a claim about this contest was
    reasoned instead of run, and twice it was wrong: a weighted contest is
    decided by how many INDEPENDENT rows a candidate has, which is a property
    of the page and not of the weight table.

    ⚠️ The class could not express the answer anyway: DeepScoresV2 annotates
    only alto and tenor, so a soprano, mezzo or baritone clef can arrive only
    under one of those two names. They are admitted as FAMILY support instead
    (`_c_family_support`), which is what the detector can honestly claim.

    ⚠️ THE FIRST CUT OF THIS MODULE MAPPED `clefC -> alto` AND CALLED IT A
    PLACEHOLDER. That was worse than it looked: the detector's weight (3.0 at
    high confidence) would have BEATEN the locator's measured name (2.0), so
    the placeholder would have outvoted the only reader that can actually
    answer the question -- and any measurement taken then would have priced
    the placeholder rather than the mechanism.

    So a `clefC` detection now contributes FAMILY SUPPORT to whichever C clef
    the locator named, and names none on its own. With no locator reading, the
    clef abstains rather than guessing alto.
    """
    return _GLYPH_TO_CLEF.get(glyph_name)


def _c_family_support(ev: Evidence):
    """C-clef detections, as support for a C clef somebody else named.

    ⚠️⚠️ THIS MATCHED THE LITERAL STRING `"clefC"`, WHICH FIRES ZERO TIMES.
    `clefC` is the COARSE spelling (id 142) and `class_aliases` records the
    whole coarse block firing zero times on every document measured; the
    detector emits the FINE `clefCAlto` / `clefCTenor` instead. So the one
    mechanism built to let a detector's C clef contribute was keyed on a name
    that never arrives, and the names that do arrive reached neither this
    function nor `_clef_of`. Measured over both shared records: 16 C-clef
    detections on 9 staves, every one silent.

    ⚠️ THE FAMILY, NOT THE NAME, AND THE DISTINCTION IS THE WHOLE POINT. A
    `clefCAlto` detection is admitted here as evidence that a C clef IS
    PRESENT -- which is all `_clef_of` will let any class name claim, and
    this measurement is why that refusal stands rather than being relaxed for
    the fine spellings. On Brahms 1 p3/s1/st11 the detector fires
    `clefCTenor` and the locator measures ALTO, twice, at 0.91; the staff is
    staff 11 of a 14-staff system with `clefCTenor`/tenor on staff 12 below
    it, which is viola-in-alto over cello-in-tenor. ⚠️ Letting the fine name
    into `_GLYPH_TO_CLEF` does NOT flip that particular staff -- two locator
    crops outweigh it 5.5 to 4.5 -- but it takes the staff from UNCONTESTED
    to a margin of exactly `MARGIN_FLOOR` -- one step from a NARROWED
    verdict. Measured over all nine affected staves, the naming mutation
    flips **none** of them and erodes **two** margins; see `_clef_of`, which
    records that BOTH earlier statements of this cost were reasoned rather
    than run, and what caught each. One disagreement in nine is still enough:
    the class names the family, geometry names the line -- and DeepScoresV2
    has no soprano, mezzo or baritone class at all, so the name could not
    carry the answer even when it is right.
    """
    out = []
    for row in ev.rows(Q.CLEF_GLYPH):
        if clef_family(str(row.value)) == "C":
            out.append(row)
    return out


# ─────────────────────────────────────────────────────────────────────────────
# ⚠️ ROADMAP 3.4f -- A HUMAN'S OWN C-CLEF BOX MAY NAME ITS LINE.
#
# `_clef_of` and `_c_family_support` above are right for the DETECTOR: a
# class name cannot say WHICH C clef, only geometry can. They are wrong for a
# PERSON, who did not classify a glyph -- he read which line the clef is
# printed on, and `review/human_evidence.py` files that reading as the SAME
# `Q.CLEF_POSITION` row `gather_clef` files for a detected clef (measured on
# Sean's own `act-0001`, `benchmarks/omr-stage-review-2026-09/FINDINGS.md`
# §C7a: a relabel to `clefCAlto` filed a position 0.083 of a step off the
# printed middle line, and the clef stayed ABSTAINED `no_candidates` because
# nothing named a candidate at all). Everything below is ONE branch on
# `_c_family_support`'s population, keyed on the row's READER -- see the call
# site in `adjudicate_clef`.
# ─────────────────────────────────────────────────────────────────────────────

#: Readers `review/human_evidence.py` may stamp on a box a person drew --
#: `record.READERS`'s own closed "THE HUMAN (roadmap 3.4)" section.
#:
#: ⚠️ SESSION_TEST COUNTS TOO, AND THAT IS NOT A RELAXATION. `record.READERS`
#: says SESSION_TEST rows are "NOT A HUMAN WITNESS" and must never be read as
#: evidence ABOUT THE PRINT -- true, and irrelevant to what this tuple gates.
#: This gates which rows may exercise the REVIEW WIRING, not which rows are
#: admissible as measurement: `ownership._human_owner` and
#: `notehead_precision._human_not_a_symbol` already treat SEAN and
#: SESSION_TEST identically for the same reason -- a session standing in for
#: a person exercises the IDENTICAL mechanism a real reading would -- and
#: this lane's own real-case artefact
#: (`benchmarks/omr-stage-review-2026-09/out/relabel-clefCAlto.sidecar.json`,
#: `staff/3/0/9`) is itself stamped `"session-test"`, not `"sean"`. A reader
#: outside this closed section can never reach a `Q.CLEF_GLYPH` row in the
#: first place -- `human_evidence.py` refuses an unrecognised reader at
#: ingest -- so widening this tuple is never silent; it is a one-line,
#: reviewed change beside the vocabulary it mirrors.
_HUMAN_CLEF_READERS = (READERS.SEAN, READERS.SESSION_TEST)


def _is_human_clef_reader(reader: Optional[str]) -> bool:
    return reader in _HUMAN_CLEF_READERS


#: `Q.CLEF_POSITION` counts HALF-spaces down from a staff's TOP line
#: (`gather_clef`, `_on_staff_rows` below): a five-line staff's own lines
#: fall at steps 0, 2, 4, 6, 8 -- `test_staged_c_clef.py`'s fixture: a 40px
#: line spacing, `half_step` 20px, the middle line at position 4.0.
#: `clef_geometry.DEFAULT_CONFIG.max_residual` is in units of one FULL line
#: spacing, i.e. two of these steps -- the conversion below is that ratio,
#: not a second calibration.
_STEPS_PER_LINE_SPACING = 2.0

#: What a human's OWN C-clef reading is worth once it names a candidate --
#: whether the name comes from his measured POSITION (the unplaced `clefC`
#: case), from his CLASS confirmed by that position, or from his CLASS alone
#: where the position can't confirm or contradict it. (A-CLEF-9) ⚠️ NOT
#: MEASURED, like every weight in this file (line 38ff). Set equal to
#: `W_LOCATOR` because it plays the IDENTICAL functional role -- naming a C
#: clef's LINE from something more than a bare class label -- not because a
#: measurement has shown them equal; none has. A lone human reading clears
#: `MARGIN_FLOOR` on its own -- the same absolute floor a lone detector or
#: locator reading must clear (line 66ff).
W_HUMAN_C_LINE = W_LOCATOR


def _human_clef_position(ev: Evidence, glyph_row: Any) -> Optional[Any]:
    """The `Q.CLEF_POSITION` row `review/human_evidence.py` filed beside this
    SAME box -- matched by reader and `y_center`, the one key the two rows
    share (see `_on_staff_rows`). Both come from one ingest of one review
    action, so an exact float match is the same value computed twice, not a
    coincidence to guard against.
    """
    y_center = (glyph_row.detail or {}).get("y_center")
    if y_center is None:
        return None
    for row in ev.rows(Q.CLEF_POSITION):
        if row.reader != glyph_row.reader:
            continue
        row_y = (row.detail or {}).get("y_center")
        if row_y is not None and float(row_y) == float(y_center):
            return row
    return None


def _snap_c_clef_position(position: float) -> Optional[Tuple[str, float]]:
    """Which of the five staff lines this measured position sits on, read as
    a C clef -- `(name, residual_in_line_spacings)`, or `None` where the
    position will not snap within tolerance.

    CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: this reuses
    `clef_geometry.CLEF_BY_FAMILY_LINE["C"]` and `DEFAULT_CONFIG.
    max_residual` rather than restating either, on the assumption that a
    cell's recovered grid always places a staff's five lines at steps
    0/2/4/6/8 in `Q.CLEF_POSITION`'s own units -- true of every grid measured
    so far (`test_staged_c_clef.py`). It would be falsified by a grid
    recovered from other than 5 visible staff lines; `Q.CLEF_POSITION`
    carries no line count to check that against, so this cannot detect that
    case and does not try to.
    """
    nearest_step = round(position / _STEPS_PER_LINE_SPACING) * _STEPS_PER_LINE_SPACING
    if not (0.0 <= nearest_step <= 8.0):
        return None
    residual = abs(position - nearest_step) / _STEPS_PER_LINE_SPACING
    if residual > DEFAULT_CONFIG.max_residual:
        return None
    line_from_bottom = 5 - int(nearest_step // _STEPS_PER_LINE_SPACING)
    name = CLEF_BY_FAMILY_LINE["C"].get(line_from_bottom)
    if name is None:
        return None
    return name, residual


#: Reason word filed in `detail` (not returned as the verdict's own `reason`
#: -- the verdict may still be `scored` on OTHER evidence) when a human's own
#: two witnesses -- the class he clicked, the position he drew -- disagree.
CONTRADICTION_REASON = "human_class_contradicts_position"


def _human_class_name(value: str) -> Optional[str]:
    """The alto/tenor name a human's OWN class choice claims, or `None` where
    he left it UNPLACED.

    `review/static/labels.js` offers three C-clef choices: `clefC` ("C clef
    (alto or tenor -- unplaced)"), `clefCAlto` ("alto clef") and `clefCTenor`
    ("tenor clef"). Clicking one of the latter two is a READING -- he looked
    at the print and said which one -- and is treated as evidence in its own
    right below; clicking the first is exactly as unplaced as a detector's
    `clefC` box would be, and geometry is the only thing that can name it.

    ⚠️ `clef_geometry.clef_name_from_class` answers `"alto"` for EVERY
    C-family class, including the unplaced one -- that is ITS fallback
    default for when geometry cannot run at all, not a signal that the class
    was specific. Telling "unplaced" apart from "specifically alto" needs
    `_clef_core`: the unplaced class's core is the bare family letter, `"c"`,
    and a specific one's is longer (`"calto"`, `"ctenor"`).
    """
    core = _clef_core(value)
    if not core or core == "c":
        return None
    return clef_name_from_class(value)


def _human_named_c_clef(ev: Evidence, glyph_row: Any
                         ) -> Tuple[Optional[Tuple[str, Term]], Optional[str]]:
    """Does this human's C-clef box name a candidate -- and where his own two
    witnesses (the class he clicked, the position he drew) disagree, say so
    rather than letting one silently overrule the other.

    Returns `(named, contradiction)`. `named` is `(clef_name, Term)` to add
    to the contest, or `None`. `contradiction` is `CONTRADICTION_REASON`, or
    `None`. Manager review of the first cut of this function (it let geometry
    decide unconditionally): four cases, by `_human_class_name`.

      **UNPLACED** (`clefC`) -- he named a C clef and nothing more; geometry
      alone may name the line, exactly as it does for the CV locator. Citing
      the POSITION row only, exactly as the retired CV locator's terms did
      -- citing the glyph row too would put the term in the wrong correlated
      group and risk double-counting against `_c_family_support`'s own
      (glyph-row) citation for a row that falls through instead. Unsnappable
      -> `(None, None)`: the pre-existing family-support-only path.

      **SPECIFIC CLASS** (`clefCAlto` / `clefCTenor`), **geometry AGREES** --
      two of his own witnesses corroborate one answer. Cites BOTH rows: the
      glyph row is now itself evidence (the class IS the reading), and the
      position confirms it.

      **SPECIFIC CLASS, geometry NAMES A DIFFERENT LINE** -- a contradiction
      between two things ONE PERSON said. Geometry does not get to overrule
      the class he read, and the class does not get to overrule the position
      he measured either: name NOTHING (CLAUDE.md rule 8, a fallback never
      turns "cannot tell" into an answer), fall through to plain family
      support, and say why via `CONTRADICTION_REASON` so `trace` shows it.

      **SPECIFIC CLASS, position does not snap within tolerance** (a loosely
      drawn box, or no recoverable position at all) -- geometry has nothing
      to contradict him with, so his reading of the CLASS stands alone,
      citing the glyph row.
    """
    class_name = _human_class_name(str(glyph_row.value))
    pos_row = _human_clef_position(ev, glyph_row)
    snapped = (_snap_c_clef_position(float(pos_row.value))
               if pos_row is not None else None)

    if class_name is None:
        # UNPLACED: geometry alone may name the line.
        if snapped is None:
            return None, None
        name, _residual = snapped
        return (name, Term("human_c_clef_line", W_HUMAN_C_LINE,
                            (pos_row.id,))), None

    if snapped is None:
        # A loose box, or an unrecoverable grid: nothing to contradict him
        # with. His reading of the CLASS stands alone.
        return (class_name, Term("human_c_clef_class_name_only",
                                  W_HUMAN_C_LINE, (glyph_row.id,))), None

    geom_name, _residual = snapped
    if geom_name == class_name:
        return (class_name, Term("human_c_clef_line_confirmed",
                                  W_HUMAN_C_LINE,
                                  (glyph_row.id, pos_row.id))), None

    return None, CONTRADICTION_REASON


def _on_staff_rows(ev: Evidence) -> Dict[float, Any]:
    """`{y_center: position row}` for the clef glyphs the GRID could place.

    ⚠️ Keyed on `y_center` because that is what the two readers share: the
    detector's row records where it saw the glyph, and the geometry row
    records what that y means on this staff's own lines. Nothing else pairs
    them, and inventing a shared index would put an ordering assumption
    between two readers.
    """
    return {float(r.detail.get("y_center", -1e9)): r
            for r in ev.rows(Q.CLEF_POSITION)}


def _stands_on_this_staff(row) -> Optional[bool]:
    """Is this clef glyph standing on THIS staff, or on a neighbour?

    ⚠️ `None` WHERE THE CELL HAD NO GRID, not False. A staff whose lines were
    never measured cannot answer the question, and treating "unmeasured" as
    "off the staff" would silently withdraw the detector's evidence on exactly
    the pages whose geometry is worst.
    """
    if row is None:
        return None
    return ON_STAFF_MIN_STEPS <= float(row.value) <= ON_STAFF_MAX_STEPS


def _off_staff_discount_applies(row: Any, on_staff: Optional[bool]) -> bool:
    """Whether THIS detector clef row's off-staff position should discount
    its base term (roadmap 2.11b).

    ⚠️ FACTORED OUT, NOT INLINED, SO A MEASUREMENT CAN DISABLE EXACTLY THIS
    RULE. `on_staff is False` and the human-reader exemption both matter to
    the answer and NEITHER may drift out of step with the other -- a
    measurement that wants the pre-2.11b base arm (`benchmarks/
    omr-clef-geometry-2026-09/probe/readjudicate_offstaff.py`) monkeypatches
    this ONE function to `lambda row, on_staff: False` rather than a new
    flag (CLAUDE.md rule 9) or a broader patch that would also touch the
    `stands_on_this_staff` bonus or the C-clef reader gate.
    """
    return on_staff is False and not _is_human_clef_reader(row.reader)


MID_SYSTEM_CLEF_X_PX = 1000.0     # 45 staff spaces in the cell frame (22.4 px a space)


def _c_clef_read_on() -> bool:
    return os.environ.get("OMR_C_CLEF_READ", "").strip().lower() not in ("0", "false", "no", "off")


def _detector_terms(ev: Evidence
                     ) -> Tuple[Dict[str, List[Term]], List[Dict[str, Any]]]:
    """Returns `(terms_by_name, discounted)`.

    ⚠️ ROADMAP 2.11b REVISES THE COMMENT THIS ONE REPLACES, WHICH SAID
    "ADDITIVE, NOT A FILTER" AND ARGUED THAT REMOVING AN OFF-STAFF GLYPH'S
    TERM WOULD BE WRONG WHERE IT IS A STAFF'S ONLY CANDIDATE. That reasoning
    was sound the day it was written and is now measurably wrong: on Brahms 1
    p.6 `staff/6/1/3` the off-staff glyph WAS the only candidate, and being
    "the best evidence there is" was not good enough -- it decided `treble`
    at `W_DETECTOR_HIGH` alone against a plate that prints a C clef there
    (`benchmarks/omr-clef-geometry-2026-09/FINDINGS.md` Sec.4c). What makes
    the reversal safe now and not then is roadmap 2.10: a staff this
    discount empties is not left silent, it ABSTAINS `no_candidates` and
    `infer.fill_clef_gap` (same part's clef on another system, then the
    instrument's conventional header clef) picks it up -- machinery that did
    not exist when "additive, not a filter" was the only option on the
    table. CLAUDE.md rule 8: a fallback must never convert "cannot tell"
    into an answer, and an off-staff box deciding a staff alone was doing
    exactly that.
    """
    out: Dict[str, List[Term]] = {}
    discounted: List[Dict[str, Any]] = []
    placed = _on_staff_rows(ev)
    for row in ev.rows(Q.CLEF_GLYPH):
        name = _clef_of(str(row.value))
        if name is None:
            continue
        pos_row = placed.get(float(row.detail.get("y_center", -1e9)))
        on_staff = _stands_on_this_staff(pos_row)

        # ROADMAP 2.257 (flag OMR_C_CLEF_READ, default ON since 2026-11-03, deny-list): this verdict is the staff's HEADER clef. A detector clef box far
        # to the right of the header (cell frame, staff span constant: 22.4 px a space; header clef at 15-18 sp, key and
        # meter end before ~40 sp) is a clef CHANGE inside the system -- 2.251 claims and carries it -- and must not vote
        # on the header: Litolff p6 staff 3 read tenor at the header (locator 2 x 0.95, detector clefCTenor) and was tied
        # 5.5 : 5.5 with the bassoon's later bass clef, then filled bass from the other systems.
        if _c_clef_read_on() and float(row.detail.get("x_center", 0.0) or 0.0) > MID_SYSTEM_CLEF_X_PX:
            discounted.append({
                "glyph_row": row.id, "family": name, "x_center": row.detail.get("x_center"),
                "reason": "clef_box_beyond_the_header_window"})
            continue

        # ⚠️ DISCOUNTED ONLY WHERE WE CAN TELL. `on_staff is False` means a
        # GRID measured this box's position and it falls outside
        # [ON_STAFF_MIN_STEPS, ON_STAFF_MAX_STEPS] -- the band measured
        # above, per family, across the three acceptance documents.
        # `on_staff is None` (no grid) stays on the pre-2.11b path
        # unchanged: an unmeasured position is not evidence of anything,
        # and discounting it would be the SAME fallback rule 8 forbids, in
        # the opposite direction.
        #
        # ⚠️ AND NEVER A HUMAN'S ROW (roadmap 3.4f's population). A G/F clef
        # box `review/human_evidence.py` files reaches THIS function, not
        # `_c_family_support` (`_clef_of` names G/F/percussion by class,
        # which a human's box also is) -- and a human at an unusual position
        # is a person reading an unusual print, not a neighbour's clef
        # bleeding into the cell. Geometry discounting a witness is exactly
        # the "does not get to overrule" question 3.4f's own manager review
        # already answered for the C-clef case; the answer does not change
        # because the glyph is a G or an F.
        if _off_staff_discount_applies(row, on_staff):
            discounted.append({
                "glyph_row": row.id, "position_row": pos_row.id,
                "family": name, "position_steps": pos_row.value,
                "reason": OFF_STAFF_REASON,
            })
            continue

        score = row.score if row.score is not None else 0.0
        if score >= CONF_HIGH:
            w = W_DETECTOR_HIGH
        elif score >= CONF_LOW:
            w = W_DETECTOR_MID
        else:
            # ⚠️ NOT dropped. A low-confidence reading is weak evidence, not
            # no evidence -- and dropping it is how the incumbent chain ends
            # up with an argmax over one survivor.
            w = W_DETECTOR_LOW
        out.setdefault(name, []).append(
            Term(f"detector@{score:.2f}", w, (row.id,)))

        # ⚠️ AND IT CITES THE GEOMETRY ROW, NOT THE GLYPH ROW. Citing the
        # glyph would put this term in the detector's own correlated group,
        # where `tally` counts the group once and 1.5 beside 3.0 is 3.0.
        if on_staff:
            out[name].append(
                Term("stands_on_this_staff", W_ON_THIS_STAFF, (pos_row.id,)))
    return out, discounted


#: ROADMAP 2.324: a start-of-staff clef the page-wide pass READ -- two witnesses of its own (the C clef's bar and bowls; the F clef's box
#: and the dots on its line; the G clef's box and its ink past the staff) AND it stands on this staff's own lines: the weight a confident
#: detector box standing on this staff carries today (`W_DETECTOR_HIGH` + `W_ON_THIS_STAFF`), so a page that spoke decides as it did
W_PAGEWIDE = W_DETECTOR_HIGH + W_ON_THIS_STAFF


def _pagewide_terms(ev: Evidence) -> Tuple[Dict[str, List[Term]], List[Any]]:
    """ROADMAP 2.324: the page-wide pass's HEADER reads of this staff (`Q.CLAIMED_AREA`, source `clef_pagewide`,
    `change: False`) -- the only page evidence `Q.CLEF` takes with the flag ON. Returns (terms by name, the C reads whose line was not
    read: they support every C clef another source names, and name none themselves, like a `clefC` box)."""
    from .. import clef_pagewide as CP
    out: Dict[str, List[Term]] = {}
    c_unread: List[Any] = []
    for row in CP.header_reads(ev.rows(Q.CLAIMED_AREA)):
        d = row.detail or {}
        kind = d.get("kind")
        if kind:
            out.setdefault(str(kind), []).append(Term(f"clef_pagewide:{d.get('family')}", W_PAGEWIDE, (row.id,)))
        elif d.get("family") == "C":
            c_unread.append(row)
    return out, c_unread


def _carry_terms(ev: Evidence, *,
                 page_spoke: bool) -> Tuple[Dict[str, List[Term]], int]:
    """This part's own clef on another system, and the SUPPLIED one.

    ⚠️ The carry is `clef_continuity`'s mechanism, which is the ONE carry in
    the existing pipeline that survives -- it is keyed on the staff's ROLE
    within its system rather than on `(page, system, staff)`, which is
    exactly why it inherits across systems while the three key/clef/meter
    carry dicts can never hit. Same idea, expressed as evidence rather than
    as a seed. It is UNTOUCHED by the gap rule below.

    ⚠️⚠️ THE `dossier` TIER IS ADMITTED **GAPS ONLY**, AND THAT IS THE WHOLE
    OF WHAT MAKES IT AN OPTION RATHER THAN AN OVERRIDE. A supplied clef is
    the one term here that did not come off this page at all, and
    `W_DOSSIER = 4.0` stands ABOVE `W_DETECTOR_HIGH = 3.0` -- so on any staff
    where the page WAS read it did not corroborate the reading, it replaced
    it, silently, including where the reading was right and the sheet was a
    typo. Sean, 2026-09-21: *"redo our work tonight to be an option to turn
    on when we can't get the info we need"*; the information we could not get
    is the only place it may speak.

    ⚠️ The precedent is `adjudicate_key_signature`, whose template reader
    answers GAPS ONLY for the identical reason and whose own measurement
    refused letting the fuller reading win. Inherited rather than
    re-litigated.

    ⚠️ It is a REFUSAL TO SPEAK, not a weight change. Lowering `W_DOSSIER`
    below the detector would still let a supplied clef out-vote a *pair* of
    weak read terms, and would make the honest case -- a staff nothing was
    read on -- weaker for no reason. The two questions are *may it speak
    here* and *how loud*, and only the first one is in doubt.

    Returns the terms, and how many supplied rows were WITHHELD, so the
    verdict can carry the count rather than the rule being silent.
    """
    out: Dict[str, List[Term]] = {}
    withheld = 0
    for row in ev.rows(Q.CLEF_SEED):
        name = str(row.value)
        if row.detail.get("tier") == "dossier":
            if page_spoke:
                withheld += 1
                continue
            out.setdefault(name, []).append(
                Term("supplied", W_DOSSIER, (row.id,)))
            continue
        out.setdefault(name, []).append(Term("carry", W_CARRY, (row.id,)))
    return out, withheld


#: ⚠️ ROADMAP 2.61c. The `detail` key naming the clef candidates whose
#: key-signature fit THREW (an Abstention on `Q.KEYSIG_CLEF_FIT`): unknown,
#: neither eliminated nor supported.
UNKNOWN_FIT_KEY = "keysig_fit_unknown"


def _unknown_fit_candidates(ev: Evidence, fits: Sequence[Any],
                            subject=None) -> Tuple[str, ...]:
    """The slot-table clefs whose fit is an ABSTENTION, not a reading.

    A refusal naming a `candidate` makes that clef unknown; one naming none
    makes every clef without a fit row unknown (we cannot say which it was).
    A clef with a fit ROW is read and is never unknown.

    `subject` is the staff to ask, for `header._staff_reading` (ROADMAP
    2.61d), whose system-key caller reads every staff of its system.
    """
    read = {str(r.value) for r in fits}
    unknown: List[str] = []
    for refusal in ev.refusals(Q.KEYSIG_CLEF_FIT, subject=subject):
        named = refusal.detail.get("candidate")
        names = ([str(named)] if named is not None
                 else [c for c in _SLOT_TABLE_CLEFS])
        for name in names:
            if (name in _SLOT_TABLE_CLEFS and name not in read
                    and name not in unknown):
                unknown.append(name)
    return tuple(unknown)


def _worst_case_margin(candidates: Dict[str, List[Term]],
                       scored: Sequence[Tuple[float, str]],
                       unknown: Sequence[str],
                       fits: Sequence[Any]) -> float:
    """The read winner's margin if every unknown fit had gone the worst way.

    Two worst cases, taken together: an unknown candidate gains the most its
    fit could have given it (`W_KEYSIG_FIT`); and if the fitters plus the
    unknowns could cover every slot-table clef, the fit would have
    discriminated nothing, so the winner's own fit term is not safe to count.
    """
    top_score, top_name = scored[0]
    discriminating = {str(r.value) for r in fits
                      if (r.detail.get("n_accidentals") or 0) > 0}
    top = top_score
    if (top_name in discriminating
            and len(discriminating | set(unknown)) >= len(_SLOT_TABLE_CLEFS)):
        top -= W_KEYSIG_FIT
    rivals = [score + (W_KEYSIG_FIT if name in unknown else 0.0)
              for score, name in scored[1:]]
    rivals += [W_KEYSIG_FIT for name in unknown if name not in candidates]
    return top - (max(rivals) if rivals else 0.0)


@decision(
    quantity=Q.CLEF,
    checkable=Checkable.MIXED,
    checked_by=(
        "implied pitches: this staff's own measured positions under this candidate must fall in the instrument's written range (clef_correction.propose_clef) -- ⚠️ DECLARED AND NOT IMPLEMENTED, and it cannot be here: it needs the INSTRUMENT, which abstains on 22 of 22 and 27 of 27 staves of the two scanned pages measured. `inventory --check` lists it",
        "the glyph stands ON this staff: a measure cell is the staff plus four staff spaces of air, so a neighbour's clef lands in it -- and unlike the range test this needs NO identity",
        "key-signature slot fit: the measured accidental RUN fits this candidate's slot table and not another's -- needs NO identity",
        "continuity: a part's clef is stable across systems unless a change is printed",
    ),
    implicates=(Q.CLEF, Q.INSTRUMENT, Q.NOTEHEAD_STAFF_POSITION, Q.KEY_SIGNATURE),
    composed_from=(Q.CLEF_GLYPH, Q.CLEF_POSITION, Q.CLEF_SEED),
    scope=Kind.STAFF,
    wants=(Q.CLEF_GLYPH, Q.CLEF_POSITION, Q.CLEF_SEED,
           Q.NOTEHEAD_STAFF_POSITION, Q.INSTRUMENT, Q.KEYSIG_CLEF_FIT,
           Q.CLAIMED_AREA, Q.SLOT_INDEX),   # ROADMAP 2.547: a part's name, to CONTRADICT a clef (flag OMR_THREE_READERS_OF_THE_PART)       # ROADMAP 2.324: the page-wide pass's header reads
    reasons=("scored", "no_candidates", "margin_below_floor",
             "all_candidates_excluded", CLEF_UNSEEN_REASON, "clef_outside_its_instrument"),
    mode=Mode.COMPETITIVE,
    margin_floor=MARGIN_FLOOR,
    # ⚠️ A QUALITY hold-out, NOT a circularity one, and kept separate on
    # purpose. `roster` identity's basis is a catalog row, not a clef
    # descendant, so the circularity filter would ADMIT it -- correctly. The
    # reason it is held out is a measured judgement about the tier
    # (`OMR_ROSTER_CLEF=0`), and folding a measured judgement into a
    # structural safety rule is how one of them goes silently missing.
    excludes_tiers=("roster",),
)
def adjudicate_clef(ev: Evidence) -> Ruling:
    candidates: Dict[str, List[Term]] = {}
    # ⚠️ ROADMAP 3.4f. A human's two witnesses (his class, his position)
    # disagreeing on ONE box is recorded here rather than silently resolved
    # either way -- see `_human_named_c_clef`.
    contradictions: List[Dict[str, Any]] = []
    # ⚠️ ROADMAP 2.11b. A detector clef box discounted `clef_box_off_the_staff`
    # (see `_detector_terms`) never enters `detector_terms`, so it counts
    # toward neither `candidates` nor `page_spoke` below -- a staff whose only
    # detector evidence is off-staff is, correctly, a staff the page did not
    # usefully speak on, exactly as if nothing had been detected there at all.
    detector_terms, discounted = _detector_terms(ev)
    # ⚠️ THE GAP TEST IS THE READ EVIDENCE ONLY, and `page_spoke` is computed
    # BEFORE the supplied terms are built so it can never see them. A staff
    # the page said nothing about is the supplied clef's entire domain.
    #
    # ROADMAP 2.324: ON, the page evidence is the page-wide pass's header read ONLY -- the detector's cell-0
    # read and the locator do not run (a human's `Q.CLEF_GLYPH` row still reaches `_detector_terms`: it is not a reader of ink).
    pagewide_terms, pagewide_c_unread = _pagewide_terms(ev)
    read = (detector_terms, pagewide_terms)
    page_spoke = any(bool(source) for source in read)
    carried, seeds_withheld = _carry_terms(ev, page_spoke=page_spoke)
    for source in (*read, carried):
        for name, terms in source.items():
            candidates.setdefault(name, []).extend(terms)

    # The instrument's expected clef, IF identity was admitted. The
    # circularity filter has already refused a deduced identity by this point
    # -- this function contains no provenance code at all, which is the point.
    instrument = ev.verdict(Q.INSTRUMENT)
    if instrument is not None and isinstance(instrument.value, dict):
        expected = instrument.value.get("expected_clef")
        if expected:
            candidates.setdefault(str(expected), []).append(
                Term("instrument", W_INSTRUMENT, (instrument.id,)))

    # ⚠️ THE IMPLICATION TEST THAT NEEDS NO IDENTITY. The run's positions are
    # clef-free; the slot table is chosen by the clef. So which clefs the run
    # FITS is evidence about the clef -- and it reaches exactly the staves the
    # written-range test cannot, because on a scan 29 of 29 unresolved
    # non-treble staves print no label at all.
    fits = ev.rows(Q.KEYSIG_CLEF_FIT)
    discriminating = [r for r in fits if (r.detail.get("n_accidentals") or 0) > 0]
    if discriminating and len(discriminating) < len(_SLOT_TABLE_CLEFS):
        for row in discriminating:
            candidates.setdefault(str(row.value), []).append(
                Term("keysig_slot_fit", W_KEYSIG_FIT, (row.id,)))
    elif fits:
        # ⚠️ THE TEST RAN AND SAID NOTHING, AND THAT MUST READ AS AN
        # ABSTENTION RATHER THAN AS AGREEMENT. A run fitting every candidate
        # discriminates nothing, and a 0-ACCIDENTAL KEY FITS THEM ALL -- so on
        # a page in C major this contributes exactly zero and must not appear
        # to have contributed. Recording it in `declined` is what stops a
        # later reader counting silence as support.
        ev._declined.add(Q.KEYSIG_CLEF_FIT)
    unknown_fit = _unknown_fit_candidates(ev, fits)

    # ⚠️ A `clefC` detection supports every C clef a reader NAMED, and names
    # none itself. If nothing named one, it supports nothing -- which is the
    # honest outcome, not a fallback to alto.
    #
    # ⚠️ ROADMAP 3.4f -- THE ONE BRANCH, KEYED ON THE READER. A human witness
    # did not classify a glyph; he read the clef -- as a placed sub-class, a
    # specific line, or both -- and `_human_named_c_clef` reconciles his own
    # class choice against his own measured position (manager review: a
    # contradiction between his two witnesses names NOTHING and falls
    # through here rather than letting either overrule the other). Every
    # other reader's row falls straight through to the existing
    # support-only treatment below, unchanged -- and so does a human's row
    # this reconciliation could not name (unplaced and unsnappable, or
    # contradictory), which is the SAME "supports nothing" honest outcome
    # the comment above already describes, not a new fallback.
    for row in _c_family_support(ev):
        if _is_human_clef_reader(row.reader):
            named, contradiction = _human_named_c_clef(ev, row)
            if named is not None:
                name, term = named
                candidates.setdefault(name, []).append(term)
                continue
            if contradiction is not None:
                contradictions.append({"glyph_row": row.id,
                                        "reason": contradiction})
        named_c = [n for n in candidates if n in C_CLEF_NAMES]
        for name in named_c:
            candidates[name].append(
                Term("detector_c_family", W_C_FAMILY, (row.id,)))
        if not named_c:
            ev._declined.add(Q.CLEF_LOCATED)
    # 2.324: a C clef the page-wide pass claimed with its line UNREAD supports every C clef another source named, and names none
    for row in pagewide_c_unread:
        for name in [n for n in candidates if n in C_CLEF_NAMES]:
            candidates[name].append(Term("clef_pagewide_c_family", W_C_FAMILY, (row.id,)))

    if not candidates:
        # ⚠️ A contradiction, or an off-staff discount, still belongs in
        # `detail` even where nothing else named a candidate -- an abstention
        # that hides WHY a human's own row named nothing, or why a detector
        # box on the page was not enough, is exactly the silence rule 8
        # forbids. This is the roadmap 2.11b ABSTAIN path: a staff whose only
        # detector clef was discounted `clef_box_off_the_staff` lands here,
        # for the gap machinery (2.10's `clef_from_other_systems`, then
        # `infer.fill_clef_gap`) to take over -- never a default to treble.
        extra: Dict[str, Any] = {}
        if contradictions:
            extra[CONTRADICTION_REASON] = contradictions
        if discounted:
            extra[OFF_STAFF_REASON] = discounted
        if unknown_fit:
            extra[UNKNOWN_FIT_KEY] = list(unknown_fit)
        if extra:
            return Ruling.abstain("no_candidates", **extra)
        return Ruling.abstain("no_candidates")

    correlated = ev.correlated_groups()
    scored = sorted(
        ((tally(terms, correlated=correlated), name)
         for name, terms in candidates.items()),
        reverse=True)

    top_score, top_name = scored[0]
    runner_up = scored[1][0] if len(scored) > 1 else 0.0
    margin = top_score - runner_up

    # ⚠️ ROADMAP 2.61c, RULE 8. A candidate whose key-signature fit THREW is
    # UNKNOWN -- not "does not fit". It is neither eliminated nor supported;
    # but it may have fitted, so the winner must clear the floor over the MOST
    # that fit could have given each unknown (`W_KEYSIG_FIT`), and must not
    # have leaned on a fit that the unknown candidate's own fit could have
    # made non-discriminating. Where it cannot, the margin recorded is the
    # worst-case one, below the floor, and the harness NARROWS -- with the
    # unknown among the candidates -- instead of deciding against it.
    if unknown_fit:
        worst = _worst_case_margin(candidates, scored, unknown_fit, fits)
        if worst < MARGIN_FLOOR:
            margin = worst
            for name in unknown_fit:
                if name not in candidates:
                    candidates[name] = []
                    scored.append((0.0, name))
            scored.sort(reverse=True)

    # ⚠️ EVERY id a term cites, not just the first. `_human_named_c_clef`'s
    # CONFIRMED case is this file's first multi-row term (`(glyph_row.id,
    # pos_row.id)`) -- every other term here has always carried exactly one,
    # so `rows[0]` alone happened to mean "all of them" until now.
    used = tuple(rid for terms in candidates.values() for t in terms
                 for rid in t.rows)
    # ⚠️ THE CONTEST TRAVELS WITH THE VERDICT, and it costs nothing: `scored`
    # was already computed and thrown away. Where the margin clears the floor
    # this rides along on a DECIDED verdict so a consumer can see the winner
    # was close; where it does not, the harness turns it into a NARROWED one
    # instead of the old bare `margin_below_floor` -- which reported
    # "the readers disagreed between alto and tenor" and "nothing was read"
    # as the same answer.
    cands = tuple(Candidate(value=n, support=sc) for sc, n in scored)
    detail: Dict[str, Any] = {"scores": {n: s for s, n in scored}}
    if unknown_fit:
        detail[UNKNOWN_FIT_KEY] = list(unknown_fit)
    if seeds_withheld:
        # ⚠️ RECORDED, NOT DISCARDED. A supplied clef that was refused is a
        # fact about this run -- it is how a human reading the record can see
        # that the sheet disagreed with a page that spoke, which is the one
        # signal a GAPS-ONLY rule would otherwise throw away.
        detail["supplied_clefs_withheld_because_the_page_spoke"] = seeds_withheld
    if contradictions:
        detail[CONTRADICTION_REASON] = contradictions
    if discounted:
        # ⚠️ ROADMAP 2.11b. The winner may still be `scored` on OTHER
        # evidence even where a detector box was discounted -- e.g. the
        # locator or another detector box on the same staff decided it. The
        # discount is recorded regardless, so `trace` shows every box this
        # staff's clef did NOT let vote, not only the ones that mattered to
        # the final margin.
        detail[OFF_STAFF_REASON] = discounted
    # ⚠️ ROADMAP 2.547 / 2.548 (`OMR_THREE_READERS_OF_THE_PART`, OFF): a clef read OUTSIDE the clefs its instrument prints at the start of a line
    # does not stand. The instrument (the staff's printed name, or the name of the part it continues where that part rests on a printed name or a
    # lineup carried from one) may CONTRADICT the reading: the staff is held out with both candidates, written unread. It never SUPPLIES a clef
    # (the weak instrument term above is unchanged), never works through a part decided by count or position, and never touches a human's reading.
    # A clef that changes inside a line is a different row and is not asked here: this is the clef a line STARTS with.
    # the staff's own part slot is read HERE, in this decision's own body (the part's mates are read by `staff_family` through `ev`)
    own_slot = ev.verdict(Q.SLOT_INDEX) if _three_readers_on() else None
    held = _held_by_instrument(ev, top_name, candidates, cands, own_slot)
    if held is not None:
        return held
    if clef_unseen_guess_on() and rests_on_priors_only(candidates.get(top_name, ())):
        # ROADMAP 2.481: same value, margin and candidates; only how sure it is said to be changes. The word is spelled
        # here (== CLEF_UNSEEN_REASON, pinned by its test) so `brakes`' vocabulary check can read every reason statically.
        detail["clef_rests_on"] = sorted({t.name for t in candidates[top_name]})
        return Ruling(value=top_name, reason="no_clef_mark_read", margin=margin, used=used,
                      candidates=cands, detail=detail)
    return Ruling(value=top_name, reason="scored", margin=margin, used=used,
                  candidates=cands, detail=detail)


def _three_readers_on() -> bool:
    from .. import staff_family as SF
    return SF.three_readers_enabled()


def _held_by_instrument(ev: Evidence, top_name: str, candidates: Dict[str, List[Term]], cands: Sequence[Candidate], own_slot: Any = None) -> Optional[Ruling]:
    """ROADMAP 2.547: see the call. None = the reading stands (flag off, no instrument to ask, a set that holds the clef, a human's reading)."""
    from .. import staff_family as SF
    if not SF.three_readers_enabled():
        return None
    if any(t.name.startswith("human") or "human" in t.name for t in candidates.get(top_name, ())):
        return None
    got = SF.instrument_for_clef(ev, ev.subject)
    allowed = SF.clef_set_of(got.get("name"))
    if not allowed or top_name in allowed:
        return None
    keep = list(cands)
    have = {c.value for c in keep}
    keep += [Candidate(value=n, support=0.0) for n in allowed if n not in have]
    return Ruling.narrow(keep, "clef_outside_its_instrument", instrument=got["name"], instrument_from=got["source"],
                         slot_reason=got["slot_reason"], read_clef=top_name, clefs_it_prints=list(allowed))
