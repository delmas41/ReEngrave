"""The record — three row types and one append-only log.

Stdlib only, and it imports nothing from `tools.omr`. Every other module may
import this one without a cycle.

⚠️ THE POINT OF THIS MODULE IS THAT ABSENCE IS A VALUE.

Four mechanisms, and none of them is a convention someone has to remember:

  1. A measurement is a ROW, not a key on a dict, so there is no
     `.get(key, default)` to write. `Log.rows()` returns a tuple and `()` is
     not a reading.
  2. `Abstention` is a distinct row type, so THREE states are distinguishable:
     READ (a reader spoke), DECLINED (a reader looked and refused, with a
     reason), ABSENT (no reader ran). A sentinel collapses all three.
  3. The harness -- not the decision -- fills `Verdict.missing` / `.declined`
     from the difference between what was declared and what the log held.
  4. `Observation.value` has no sentinel. `score=None` means "this reader
     produces no score", which is NOT `score=0.0`.

The live faults that motivate it, all in the existing tree:

  * `system_grouping._assign_groups` writes `group_index = 0` on FOUR
    branches -- three abstentions (`:596` system too small, `:611` no column
    evidence, `:672` no system) and one real reading (`:620`). On the record
    "I declined to partition" and "I read one family" are byte-identical.
  * The three carry dicts (`transcribe.py:4851/4873/4885` read, `:5232-5234`
    written) can never hit, and nothing noticed because a dead `.get()` with
    a good default is indistinguishable from a live one that agrees.
  * `contextual.py:1298` and `:1451` read the provenance tag that guards all
    three circularity refusals as `instrument_source.get(slot, "label")` --
    defaulting to the one tier the refusals admit.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import (Any, Iterator, Mapping, Sequence,
                    Union)

# ─────────────────────────────────────────────────────────────────────────────
# Addressing
# ─────────────────────────────────────────────────────────────────────────────


#: ROADMAP 2.195/2.198: glyph ordinals from here (below `human_evidence.HUMAN_GLYPH_BASE`, 400,000) number the STROKES of a cell (`Q.STROKE`).
#: `Log.subjects(Kind.GLYPH)` does not list them (see there). One constant: `gather._STROKE_GLYPH_BASE` is this.
STROKE_GLYPH_BASE = 375_000
HUMAN_GLYPH_BASE_FLOOR = 400_000


class Kind(str, Enum):
    """What a row is ABOUT. Ordered coarse to fine."""

    DOCUMENT = "document"
    PAGE = "page"
    SYSTEM = "system"
    STAFF = "staff"
    CELL = "cell"
    GLYPH = "glyph"


_KIND_DEPTH = {
    Kind.DOCUMENT: 0,
    Kind.PAGE: 1,
    Kind.SYSTEM: 2,
    Kind.STAFF: 3,
    Kind.CELL: 4,
    Kind.GLYPH: 5,
}

# The field that each depth consumes, in order.
_KIND_FIELDS = ("page", "system", "staff", "cell", "glyph")


@dataclass(frozen=True, order=True)
class Subject:
    """The address a row is filed under.

    ⚠️ `staff` is the index WITHIN ITS SYSTEM, never the page-wide running
    index. The project has been bitten by exactly that ambiguity:
    `draft_windows` records that `staff_index` is numbered across the PAGE
    (system 1's staves continue the count) while every join must be by
    position within the system. One number, two meanings, and the wrong one
    joins a staff to another instrument's part.
    """

    kind: Kind
    page: int | None = None
    system: int | None = None
    staff: int | None = None
    cell: int | None = None
    glyph: int | None = None

    def __post_init__(self) -> None:
        depth = _KIND_DEPTH[self.kind]
        for i, name in enumerate(_KIND_FIELDS):
            value = getattr(self, name)
            if i < depth and value is None:
                raise ValueError(
                    f"{self.kind.value} subject needs {name}; got None")
            if i >= depth and value is not None:
                raise ValueError(
                    f"{self.kind.value} subject must not carry {name}={value}")

    # ── navigation ──────────────────────────────────────────────────────────

    def parent(self) -> "Subject | None":
        depth = _KIND_DEPTH[self.kind]
        if depth == 0:
            return None
        parent_kind = [k for k, d in _KIND_DEPTH.items() if d == depth - 1][0]
        kw = {name: getattr(self, name) for name in _KIND_FIELDS[: depth - 1]}
        return Subject(parent_kind, **kw)

    def ancestors(self) -> tuple["Subject", ...]:
        # ROADMAP 2.770, SPEED ONLY: a frozen address has one line of ancestors; kept on the instance, like its key.
        kept = self.__dict__.get("_ancestors")
        if kept is None:
            out: list[Subject] = []
            node = self.parent()
            while node is not None:
                out.append(node)
                node = node.parent()
            kept = self.__dict__["_ancestors"] = tuple(out)
        return kept

    def contains(self, other: "Subject") -> bool:
        """True if `other` is this subject or lies underneath it."""
        if _KIND_DEPTH[other.kind] < _KIND_DEPTH[self.kind]:
            return False
        depth = _KIND_DEPTH[self.kind]
        return all(getattr(other, n) == getattr(self, n)
                   for n in _KIND_FIELDS[:depth])

    def at(self, kind: Kind) -> "Subject | None":
        """This subject's ancestor at `kind`, or itself, or None if finer."""
        if _KIND_DEPTH[kind] > _KIND_DEPTH[self.kind]:
            return None
        if kind == self.kind:
            return self
        kw = {n: getattr(self, n) for n in _KIND_FIELDS[: _KIND_DEPTH[kind]]}
        return Subject(kind, **kw)

    # ── serialisation ───────────────────────────────────────────────────────

    def to_key(self) -> str:
        # ROADMAP 2.770, SPEED ONLY: a frozen address spells one key; it is kept on the instance (not a field, so
        # equality, order, hash and repr do not see it).
        key = self.__dict__.get("_key")
        if key is None:
            parts = [self.kind.value] + [
                str(getattr(self, n)) for n in _KIND_FIELDS[:_KIND_DEPTH[self.kind]]
            ]
            key = self.__dict__["_key"] = "/".join(parts)
        return key

    @staticmethod
    def from_key(key: str) -> "Subject":
        head, *rest = key.split("/")
        kind = Kind(head)
        kw = {n: int(v) for n, v in zip(_KIND_FIELDS, rest)}
        return Subject(kind, **kw)


def meter_at(value, cell_index):
    """The meter in force at one BAR, out of a `Q.METER` verdict's value.

    ⚠️⚠️ A METER IS A PROPERTY OF A RANGE OF BARS, NOT OF A SYSTEM, and this
    helper is where that is expressed. The value carries `segments` -- one
    entry per stretch, each with the `from_cell` it starts at -- so a system
    holding a printed meter CHANGE says so in ONE fact rather than in two that
    can drift apart. Sean, 2026-09-09: *"I don't want the dichotomy of it's a
    system or a group of notes surrounding it. It is both."*

    ⚠️ THE ALTERNATIVE WAS REFUSED ON THIS PROJECT'S OWN HISTORY. Keeping the
    system meter as it was and adding a separate "there is a change at bar N"
    fact is less work and leaves TWO RECORDS OF ONE THING that nothing forces
    to agree -- the shape that let one accuracy figure go stale in three of
    four places, and that made an `instrument_label` audit unable to disagree
    with itself.

    ⚠️ Top-level `numerator`/`denominator` remain and describe the FIRST
    segment, so an unchanged single-meter system serialises exactly as before.
    They are deliberately NOT the thing consumers should read -- a bar past a
    change would get the wrong answer -- which is why every consumer goes
    through here and a test asserts it.
    """
    if not value:
        return None
    segments = value.get("segments")
    if not segments:
        return value
    chosen = None
    for seg in segments:
        if int(seg.get("from_cell") or 0) <= int(cell_index or 0):
            chosen = seg
    # ⚠️ None where NO segment covers this bar, which is a real answer and not
    # a gap: a system may print a meter change at bar 8 while never stating
    # what bars 0-7 were in. "3/4 from bar 8, unknown before" is exactly what
    # a range-scoped fact can say and a system-scoped one cannot.
    return chosen


DOCUMENT = Subject(Kind.DOCUMENT)


def page(p: int) -> Subject:
    return Subject(Kind.PAGE, page=p)


def system(p: int, s: int) -> Subject:
    return Subject(Kind.SYSTEM, page=p, system=s)


def staff(p: int, s: int, st: int) -> Subject:
    return Subject(Kind.STAFF, page=p, system=s, staff=st)


def cell(p: int, s: int, st: int, c: int) -> Subject:
    return Subject(Kind.CELL, page=p, system=s, staff=st, cell=c)


def glyph(p: int, s: int, st: int, c: int, g: int) -> Subject:
    return Subject(Kind.GLYPH, page=p, system=s, staff=st, cell=c, glyph=g)


class Scope(str, Enum):
    """How wide a query reaches from its subject."""

    EXACT = "exact"
    SELF_AND_ANCESTORS = "self_and_ancestors"
    SELF_AND_DESCENDANTS = "self_and_descendants"


class State(str, Enum):
    """⚠️ THREE states, not two. This is the module's reason to exist."""

    READ = "read"          # >= 1 Observation
    DECLINED = "declined"  # 0 Observations, >= 1 Abstention -- a reader looked
    ABSENT = "absent"      # nothing at all -- no reader ran on this subject


class Outcome(str, Enum):
    DECIDED = "decided"
    #: ⚠️ "It is one of these, and I cannot choose between them."
    #:
    #: The state most of a reading is in most of the time, and the one a
    #: decide-or-abstain pipeline cannot express. Narrowing five candidates to
    #: two IS progress, and until this existed it was indistinguishable from
    #: knowing nothing.
    NARROWED = "narrowed"
    ABSTAINED = "abstained"


@dataclass(frozen=True)
class Candidate:
    """One surviving possibility, with the support the decision found for it.

    ⚠️⚠️ `support` IS NOT A PROBABILITY AND MUST NEVER BE TREATED AS ONE.

    It is a sum of signed terms in the deciding function's OWN units. It is not
    normalised, it does not sum to 1 across candidates, and a value of 3.0 does
    not mean "twice as likely" as 1.5. **The ORDER is the claim; the numbers
    are how the order was reached.**

    This project measured what happens when an uncalibrated number is treated
    as evidence: ECE 0.1277, with the top bin promising 0.989 and delivering
    0.692 — failing WORST exactly where a consumer would set its bar. An
    uncalibrated probability is worse than none, because it launders a guess
    into something that reads as evidence.

    ⚠️ If you find yourself wanting `P(correct)` here, stop. Relative support,
    ordered, is enough for every consumer written so far.
    """

    value: Any
    support: float

    def to_json(self) -> dict:
        return {"value": self.value, "support": self.support}


# ─────────────────────────────────────────────────────────────────────────────
# The closed vocabularies
#
# ⚠️ Closed on purpose. An open string space reintroduces exactly the typo
# class that a `.get(key, default)` hides: a quantity nobody emits and a
# quantity misspelled look identical to a consumer, and both read as ABSENT.
# `Log.observe` raises on an unknown quantity.
# ─────────────────────────────────────────────────────────────────────────────


class _Vocab:
    """A closed set of string constants, with membership derived from the
    class body so the list cannot drift from the constants."""

    @classmethod
    def all(cls) -> frozenset[str]:
        return frozenset(
            v for k, v in vars(cls).items()
            if not k.startswith("_") and isinstance(v, str))

    @classmethod
    def check(cls, value: str, what: str) -> str:
        # ROADMAP 2.770, SPEED ONLY: the vocabulary was rebuilt from the class body for every row filed. It is kept
        # per class, and rebuilt before anything is refused.
        known = cls.__dict__.get("_known")
        if known is None or value not in known:
            known = cls.all()
            setattr(cls, "_known", known)
        if value not in known:
            raise ValueError(
                f"{value!r} is not a known {what}. "
                f"Add it to {cls.__name__} deliberately -- an open vocabulary "
                f"makes a typo indistinguishable from an absent reading.")
        return value


class Q(_Vocab):
    """Every quantity the staged pipeline knows about.

    ⚠️ The distinction that runs through this list is MEASUREMENT vs VERDICT,
    and it is not cosmetic -- it decides which stage owns the quantity.

    A MEASUREMENT's only ancestor is the raster. A VERDICT has other facts in
    its ancestry, which is what the circularity filter reads.
    """

    # ── page geometry (measurements) ────────────────────────────────────────
    STAFF_LINES = "staff_lines"              # 5 y positions, page px
    STAFF_SPACING = "staff_spacing"          # px between lines
    #: One staff SPACE in a CELL's own canonical frame, in that frame's px.
    #:
    #: ⚠️⚠️ IT IS NOT A CONSTANT AND ASSUMING IT IS WOULD BE WRONG ON HALF THE
    #: CELLS OF A CONDUCTOR'S PAGE. `CANONICAL_STAFF_SPAN_PX / 4 = 100` is the
    #: NOMINAL, but `_upscale_to_canonical` scales a too-wide cell by WIDTH
    #: instead, so its staff stays smaller than canonical. Measured over the
    #: engraved Beethoven 5 iv fixture, the half-step reads **50 px on 84 cells
    #: and 28, 23 or 19 px on 67 more** -- less than half the nominal.
    #:
    #: ⚠️ It is a DIFFERENT FACT from `STAFF_SPACING`, which is the page's, and
    #: is kept apart rather than folded in for the reason `Q.GLYPH_BOX`'s
    #: canonical x had to be: two frames under one name is how a consumer comes
    #: to compare lengths that were never in the same units.
    CELL_STAFF_SPACE = "cell_staff_space"
    #: One measure CELL's own rectangle on the page, `[x0, y0, x1, y1]` in
    #: page pixels -- CORNERS, like every other `bbox_page_px` here.
    #:
    #: ⚠️⚠️ IT IS THE FRAME THE ARC MERGE HAPPENS IN, AND NOTHING ELSE CAN
    #: STAND IN FOR IT. Cells are cut per measure, so a slur crossing a
    #: barline is DETECTED AS TWO ARCS, and the join asks whether an arc ends
    #: ON its cell's right edge and the next begins on its left. That question
    #: is about the CELL's boundary, not about its contents -- deriving the
    #: box from the glyphs inside it would put the edge wherever the outermost
    #: detection happens to fall, so an arc that genuinely reaches the barline
    #: would test as ending in open space, and the wider the empty margin the
    #: more certainly the two halves stay two slurs.
    #:
    #: ⚠️ `gather_detections` has read this off the cell since the day page
    #: boxes arrived (`_page_box` opens with `getattr(cell, "bbox_page_px")`)
    #: and threw it away after converting one glyph -- the value existed and
    #: nothing carried it, this project's own named anti-pattern, and it is
    #: why `Q.ARC_KIND` and `Q.ARC_OWNER` could decide 199 arcs a page with no
    #: route to a file.
    CELL_BOX = "cell_box"
    STAFF_EXTENT = "staff_extent"            # (x_start, x_end)
    STAFF_SKEW = "staff_skew"                # measured tilt/bow
    GAP_BRIDGING = "gap_bridging"            # ink crossing an inter-staff gap
    SYSTEMIC_COLUMN = "systemic_column"      # a column crossing every gap
    BRACKET_BLOCK = "bracket_block"          # the block index _assign_groups read
    #: ⚠⚠ A PER-STAFF **COUNT OF CELLS CUT**, NOT a fitted barline and NOT
    #: an x. This line said *"a fitted barline, x per staff"* until
    #: 2026-09-21. `gather.py:238` writes `last + 1` with the note
    #: `"n_cells cut for this staff"` — read the producer, not this name.
    #: ASSUMPTIONS.md A-DUR-6 recorded the correction on 2026-09-09 and it
    #: never reached the vocabulary, which is the file a reader meets first;
    #: that entry also records the consequence — the repo has **no
    #: barline-type classification at all** (NOTES.md item 5, which is why
    #: `<repeat>` is dropped on export), so a double barline is NOT the cheap
    #: independent reader A-DUR-6 once called it. Correct the estimate before
    #: budgeting for it.
    BARLINE_COLUMN = "barline_column"        # per-staff COUNT of cells cut

    # ── detection (measurements) ────────────────────────────────────────────
    GLYPH_BOX = "glyph_box"                  # class + bbox, one row per detection
    GLYPH_CONF = "glyph_conf"                # the detector's own score
    GLYPH_BAND_DISTANCE = "glyph_band_distance"   # to each candidate staff
    #: ROADMAP 2.6d. A ledger rung `Q.GLYPH_LADDER` counts from a BOXED
    #: `ledgerLine` -- but the detector does not always draw that box, and
    #: 2.6c.2's own crops showed printed rungs it never boxed. One row per
    #: (head glyph, candidate staff, step): a thin horizontal ink run at the
    #: step's expected y, crossing the head's x-span and reaching past it on
    #: both sides, read off the staff-erased raster (CLAUDE.md §9) -- the
    #: SAME fact a boxed `ledgerLine` witnesses, from a SECOND reader
    #: (`READERS.CV_LEDGER`). `value` is whether the run was found; `detail`
    #: carries the three window densities, the adjacent-band guard and the
    #: page window, so a crop can be cut from it. ABSTAINS, never defaults,
    #: where the raster or the staff unit is missing.
    LEDGER_RUNG_INK = "ledger_rung_ink"
    #: ROADMAP 2.37 (Sean's redirect, 2026-09-29, quoted): pitch is already
    #: geometric (line vs space, staff spacing -- `restate_pitch` never
    #: reads a ledger), so the ledger reader is needed ONLY for OWNERSHIP
    #: of a note contested between two staves -- and for THAT question one
    #: RELATIVE comparison (which candidate has more ledger ink at the ONE
    #: informative rung position adjacent to the head) is enough, never an
    #: absolute density floor read against every rung. One row per (head
    #: glyph, candidate staff): the raw ink density (`value`, a float, NOT
    #: a found/not-found bool -- `adjudicate_glyph_owner` compares the TWO
    #: candidates' own rows against EACH OTHER, self-calibrating per plate,
    #: rather than against a fixed threshold). ABSTAINS where the geometry
    #: names no informative step (the candidate needs no ledger, or the
    #: only one coincides with the head's own row) or the raster is
    #: missing.
    LEDGER_OWNER_DENSITY = "ledger_owner_density"
    GLYPH_LADDER = "glyph_ladder"            # ledger rung completeness
    NOTEHEAD_STAFF_POSITION = "notehead_staff_position"   # pos_float, CLEF-FREE
    #: ROADMAP 2.593 r10 (flag `OMR_HEAD_PLACE_FROM_INK`, ON since 2026-12-19): the head's place READ FROM ITS OWN INK, in `NOTEHEAD_STAFF_POSITION`'s
    #: unit, filed beside it (never over it). Read only by the readers that eight rounds measured -- the pitch and the tie/slur kind that
    #: follows it (`head_place_ink.INK_READERS`, via `head_place_ink.place_q()`); every other reader keeps `NOTEHEAD_STAFF_POSITION`, which
    #: with the flag ON is filed exactly as with it OFF.
    NOTEHEAD_STAFF_POSITION_INK = "notehead_staff_position_ink"
    #: ROADMAP 2.593 r16 (rides `OMR_HEAD_PLACE_FROM_INK`, ON since 2026-12-19): THE SECOND LOOK's gathered facts at a head whose ink place carries
    #: two or more steps -- value: the steps looked at; detail: the step each witness names (`line_entry`, `page_heads`) or None. Filed on
    #: the page-wide pass after every head of the page has its ink place (`gather.gather_head_place_second_look`); read only by
    #: `consequences._stacked_upper_verdict` (which carried step is written first). Decides nothing.
    HEAD_PLACE_SECOND_LOOK = "head_place_second_look"
    #: ROADMAP 2.610 r2 (flag `OMR_BOXED_HOLLOW_HEAD_LIKE_THE_PAGES_OWN`, ON; filed only with it ON, the default): where this page's own hollow-head
    #: picture (2.603) fits on the head's ink at its box's step or a neighbour -- value: [[step, find x, find y, likeness, share of the
    #: head's own ink inside the find, own ink px inside], ...]; detail `writes`: the step the head is written at where already known.
    #: Filed by `gather.gather_head_place_second_look`; read only by `notehead_precision._one_head_by_the_pages_own_pictures` (one head
    #: boxed twice is written once). Decides nothing.
    HOLLOW_HEAD_PICTURE_FINDS = "hollow_head_picture_finds"
    #: ROADMAP 2.638 (flag `OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE`, LANDED ON 2026-12-24; filed only with it ON): what an in-bar sign's OWN INK read
    #: (sharp, flat or natural, or nothing), filed for every `accidental*` box, refused or not -- a reader that refuses files what it read and why.
    #: value: [[kind, line-or-space its body stands at on the five lines at its own x], ...] (empty where the ink names no kind); detail: the
    #: family reading of the whole mark, the pieces the ink parts into, `refused_by_its_class`, `absorbed`. Filed by `gather.gather_sign_own_ink`;
    #: read only by `adjudicators.sign_by_its_ink`. Decides nothing.
    SIGN_OWN_INK = "sign_own_ink"
    #: ROADMAP 2.653 (switch `OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, LANDED ON 2026-12-25; filed unless switched off): the sign standing BEFORE A NOTE, read from
    #: the page's raw ink against this page's own shapes -- the first kind of the ink layer. Subject: the NOTE (a head found by its ink); one
    #: census row on the page (value "census"). value: [kind, tier] (tier `plain`, `joined to other ink`, or the lacking-shape guess), or []
    #: where no kind is named; detail: the candidates, the sign's ink centre and extent, its ink count, the ink an earlier reader already holds
    #: (`held_by_earlier`) and what is left to claim (`claims_px`), each kind's fit against the page's own bars, the signs another reader
    #: already has on this ink (`signs_on_this_ink`), and every refusal's words. Filed by `sign_before_note_ink.gather_signs_before_notes` (GATHER, after the page-wide pass);
    #: read only by `adjudicators.sign_before_note_ink`. Decides nothing.
    SIGN_BEFORE_NOTE_INK = "sign_before_note_ink"
    #: ROADMAP 2.751 (switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`, nothing filed when off): WHERE A SIGN'S UPRIGHTS FIT AT ONE CHORD NOTE'S OWN HEIGHT, on the
    #: page's raw ink with the staff lines in. Subject: a note of a column of two or more heads; one census row on the page (value "census": the
    #: page's own sign shapes). value: how many of the note's three places (its line or space, one step up, one down) hold a fit; detail: `fits`
    #: {place: {`page` | `print` shapes: {kind: [[how far off, left upright px, right upright px], ...]}}}, the five lines' `top` and `space` at the
    #: note's x, the notes just `before` it and those of its `column`. Filed by `sign_at_notes_height.gather_signs_at_notes_height`; read only by
    #: `adjudicators.sign_at_notes_height`. Decides nothing.
    SIGN_AT_NOTES_HEIGHT_INK = "sign_at_notes_height_ink"
    #: ROADMAP 2.687 move 1 (switch `OMR_NOTE_STEMS_BY_INK`, default ON; filed only with it ON): ONE ROW PER STEM of the page, on the page's
    #: subject, read from the page's ink by `note_ink` (`note_stems.file_page`): value = the stem's number on the page; detail: where its ink
    #: stands (`stem_box`, `x`, `thick`, how its pieces were joined `through`), the heads its ink touches and how (`heads`: key, side, `by` =
    #: touch / hair / rim / end / break, the rows that answer), its free end (`free`), what hangs there (`tip`: a beam to another stem with
    #: its levels / a hook / nothing / cannot tell, with why and each band read), the boxes drawn on its own ink (`boxes`), the page strokes
    #: that are its ink (`page_strokes`), the page's own line, stem and beam thickness.  Decides nothing.  Read by nothing but its sibling
    #: rows' readers: ADJUDICATE asks `Q.NOTE_STEM_AT`.
    NOTE_STEM = "note_stem"
    #: ROADMAP 2.687 move 1 (same switch): what a detector box is to the page's stems, on the BOX's subject.  A head box (`role` = head):
    #: value = the stems whose ink touches the head's ink; detail `joins` -- each with the stem's number, the side the head stands on, how they
    #: meet (`by`), how far the stem runs past the head each way, and the cell's `Q.STEM` row that IS that ink (`cell_stem`; a view filed by
    #: this reader, with move 2 ON, where the cell reader has none) -- or an ABSTENTION where no stem's ink touches the head (never "no stem,
    #: so a whole note").  `crowded` where three boxes stand on the ink of two heads (the count by ink, the boxes; which box is one too many is
    #: not said).  Any other box whose own ink is mostly ONE joined stem's (`role` = ink_of_a_stem): value = that stem; detail: what the box was
    #: called (`cls`), the share of its ink that is the stem's, the ink left beside the stem, the stem's heads -- a MARK on the box, never a taking.
    #: Read by `adjudicate_head_stem` (move 2, `OMR_HEAD_STEM_FROM_THE_NOTE_STEM`) and by the rest / sign refusals (move 4,
    #: `OMR_BOX_ON_A_STEM_IS_THE_STEMS`).
    NOTE_STEM_AT = "note_stem_at"
    #: ROADMAP 2.604 (flag `OMR_STEM_END_HEAD_KEPT_BY_ITS_LEDGER_INK`, ON since 2026-12-21; filed only with it ON): at a head the stem-end reader found
    #: beyond its staff, the PRINTED ledger rungs between the staff's outer line and the head, counted outward from the ink at the head's own
    #: x (`stem_end_ledger_ink.read`), the lines and the space measured locally. value: rungs printed (int); detail: rungs the ink distance
    #: needs, side, each rung's cover / far ink / length, the weakest rung's length, why the count stopped. Filed by
    #: `gather.gather_stem_end_ledger_ink`; read only by `notehead_precision.adjudicate_notehead_is_not_a_notehead` (the
    #: `stem_end_ink_unladdered` refusal). Never a step; it only ADDS.
    STEM_END_HEAD_LEDGER_INK = "stem_end_head_ledger_ink"
    #: ROADMAP 2.614 (flag `OMR_HALF_NOTE_HEAD_READ_ALONG_ITS_STEM`, ON since 2026-12-22; filed only with it ON): on each head box of a HALF-NOTE unit
    #: (head boxes of one cell joined by their ink), the half-note heads read along the unit's stems at each line and space against this
    #: page's own half-note pictures (`half_note_heads_along_stem.read_page`). value: the step of the read head this box is (0 = the top
    #: line, counted at the stem's own x), or None (left as it is); detail: the unit, every head read (step, side, x, y, margin over the
    #: cut, contested neighbour), why the reader was silent, refusals with how close they came. Filed by
    #: `gather.gather_half_note_heads_along_stem`; read only by `adjudicate_half_note_head_place`. Decides nothing.
    HALF_NOTE_HEADS_ALONG_STEM = "half_note_heads_along_stem"
    #: ROADMAP 2.685 (switch `OMR_FAR_CHORD_STEM_WALK`, ON since landing run 11, 2026-12-27; filed only with it ON): on each notehead box of a column of boxes with a box
    #: beyond its staff, what a walk along the column's stem saw (`far_chord_stem_walk.read_page`): the stem (found straight, or followed
    #: through a lean or a worn break at the heads), the staff's edge line re-read on the walk, every head along the stem (its middle, the
    #: lines the bare stem crosses before it, on a line / in a space / silent, its place), which head this box lies on, whether the heads are
    #: one blot of touching ink. value: the place (half-steps from the top line) of the head this box lies on, or `NO_PLACE` (-1000) where
    #: the walk is silent (detail `why` / `box_why`). Filed by `far_chord_stem_walk.gather_far_chord_stem_walk`; read only by
    #: `adjudicate_notehead_position`. Decides nothing.
    FAR_CHORD_STEM_WALK = "far_chord_stem_walk"
    #: ROADMAP 2.752 (switch `OMR_NOTE_PRINTED_LIKE_ITS_NEIGHBOURS`, default ON 2027-01-01; filed only with it ON): on each notehead box beyond its staff, the other
    #: notes of the same staff whose print is like it (`same_print.read_page`). value: how many; detail: `like` {box: how alike, 0 to 1}, the
    #: heads of its own column on that side (`unit`), the box that stands for its mark (`stands_for`), the staff's edge line read at the note
    #: (`edge_y`). Filed by `same_print.gather_same_print`; read only by `adjudicate_notehead_position`. Decides nothing.
    SAME_PRINT = "same_print"
    #: ROADMAP 2.719 (switch `OMR_NOTE_MARKS_BY_INK`, default ON; filed only with it ON), on the PAGE: every staccato, wedge, accent and trill read from its own ink.
    #: value: the kind, or `census`; detail: `standing` (READ | GUESSED, doubtful, with `candidates` | REFUSED, with `reason`: what the ink is instead | CENSUS),
    #: `mark` (its number on the page, surest first), its ink outline and measures, the page strokes it holds, the detector boxes on it, `near` (the notes it could
    #: belong to, by number; the census names each: its heads and stems, from ink). Filed by `note_mark_ink.gather_note_marks`; read by
    #: `adjudicate_note_mark_binding` and EXPORT. Says nothing about which note a mark belongs to.
    NOTE_MARK = "note_mark"
    #: ROADMAP 2.56. A head OUTSIDE its staff's first space, read from its own
    #: printed LEDGERS (`tools/omr/annotate/far_head_reader.py`: round 8 + the
    #: exclusion rules + the template-sized head box, Sean's accepted arm E3).
    #: An INTEGER half-step position from the staff's top line -- exactly
    #: `NOTEHEAD_STAFF_POSITION`'s unit -- filed as a SECOND witness under its
    #: own reader, never over the geometry row (which stays on the record).
    #: A reading that could not be made is an ABSTENTION with a reason word.
    FAR_HEAD_LEDGER_POSITION = "far_head_ledger_position"
    #: ROADMAP 2.635 (A) (flag `OMR_OFF_STAFF_BY_THE_NOTES_OWN_INK`, landed ON 2026-12-24; filed unless the switch is 0): at a head whose BOX puts it in the first
    #: space or on the first ledger line (either side of the staff), whether its own ink says it is ON THE FIRST LEDGER LINE (a short line runs
    #: through the head and shows past it) or IN THE FIRST SPACE (no such line). value: "ledger_1" / "first_space"; an ABSTENTION where the ink
    #: cannot say (detail `why`). detail: the place in half-steps, the finder's place `q`, the line-against-head calls and how close each came.
    #: Filed by `gather._file_off_staff_own_ink` inside `gather_far_head_ledger_positions` (a head read "ledger_1" is also asked of the
    #: ledger reader); read only by `adjudicate_notehead_position`. Decides nothing.
    OFF_STAFF_BY_OWN_INK = "off_staff_by_own_ink"
    #: ROADMAP 2.644 (switch `OMR_DYNAMIC_SPELLED_FROM_ITS_LETTERS_INK`, landed ON 2026-12-25): what ONE dynamic's own ink shows, per run of its letter
    #: boxes on the cell -- value {"f": f strokes, "p": p strokes, "s": an s or not} (each None where the ink is silent); detail: the letter
    #: boxes (`letters`, glyph keys), how close each call came, the nevers that fired, the page's own clear-letter heights and the line
    #: thickness measured at the dynamic. Filed by `dynamic_letters_ink.gather_dynamic_letters_ink` (GATHER, after the word reader); read
    #: only by `adjudicate_dynamic` with the switch ON. Decides nothing.
    DYNAMIC_LETTERS_INK = "dynamic_letters_ink"
    #: ROADMAP 2.665 (switch `OMR_DYNAMIC_READ_ONCE_FROM_THE_PAGE`, default ON, landed 2026-12-26): ONE printed dynamic read once, whole, from the page's own ink
    #: (`dynamic_page_read.file_page`, called from `gather.gather_page_claims`, the page-wide pass): one row per read on its SYSTEM -- an
    #: observation whose value is the spelling (kind `dynamic`, detail `owner` = the bar it is printed under) or "" (kind `word`: letters of
    #: a word, no dynamic); an abstention (kind `silent`, `why`) where the ink cannot be read. detail `letters` = the glyph keys of every
    #: letter box of its place (every crop). Read only by `adjudicate_dynamic` with the switch ON. Decides nothing.
    DYNAMIC_PAGE_READ = "dynamic_page_read"
    #: ROADMAP 2.710 (switch `OMR_LETTER_MOLDS_FILL`, ON since landing run 16): a dynamic or word the readers left unread, read whole from its own ink against this
    #: score's own clean copies of the same shape (`letter_molds`; `gather.gather_letter_mold_fills`, after the page loop): one row per fitted shape on
    #: its SYSTEM -- an observation (value = the spelling or the word; detail `kind` dynamic / word, `owner` = the bar it is printed under, the fit's
    #: R / O / free share and the copies it was made from; `standing` GUESSED) where every never holds, an abstention with its `why` where one does
    #: not. A dynamic is handed on as a `Q.DYNAMIC_PAGE_READ` row (reader `letter_molds`, `fill_row` = this row); a word is read by
    #: `adjudicators/text._letter_mold_words` (GUESSED, blue). Decides nothing. Kind `players` (r3, switch `OMR_LETTER_MOLDS_TWO_PLAYERS`, ON since landing run 16;
    #: `gather.gather_letter_mold_players`): an "a 2" printed over a note, with the head and what stands with it; read by `_letter_mold_players`.
    LETTER_MOLD_FILL = "letter_mold_fill"
    #: ROADMAP 2.694 (switch `OMR_ONE_DYNAMIC_READ_WHOLE`, ON since landing run 13): a dynamic printed in the GAP between two staves, filed on the bar of the
    #: staff BELOW at the mark's ink centre (`dynamic_mark.file_page`, GATHER, the page-wide pass) -- value the spelling; detail the page-read
    #: row it is (`page_read_row`), the bar above it belongs to by where it is printed (`owner`), its ink box. Decides nothing; it is the
    #: domain of `adjudicate_dynamic_gap_owner`.
    #: ROADMAP 2.757: per f or p letter box, the ink box of the printed mark it stands on and (`slot_x_page_px`) which of that mark's letters it is,
    #: told by comparing the mark's ink with the score's own f, ff, sf, p, pp (switch OMR_DYNAMIC_LETTERS_COUNTED_BY_THEIR_INK, default ON 2027-01-02)
    DYNAMIC_LETTER_INK = "dynamic_letter_ink"
    DYNAMIC_IN_A_GAP = "dynamic_in_a_gap"
    #: ROADMAP 2.694: which gap dynamics over this bar are its TOP VOICE's (Sean 2026-12-26 "it belongs to the top voice of the measure
    #: below"; 2026-12-27 "all of the other factors do apply") -- value the list of their page-read row ids. DECIDED `[]` where every one
    #: stays with the staff above; NARROWED {`[]`, those ids} where `dynamic_mark.gap_owner` finds both owners fit, for INFER
    #: (`gap_dynamic_to_the_part_coming_in`) to choose and EXPORT to write blue.
    DYNAMIC_GAP_OWNER = "dynamic_gap_owner"
    #: ADJUDICATE's decision of a far head's staff position
    #: (`adjudicate_notehead_position`): the ledger reading where the ledger
    #: reader made one, and ABSTAINED where it could not -- the geometry
    #: position is not silently substituted for a head that needed a ledger
    #: read (CLAUDE.md §2 rule 8). Only far heads are in its domain.
    NOTEHEAD_POSITION = "notehead_position"
    #: ROADMAP 2.614: a half-note head box's place, read from the ink along its stem (`adjudicate_half_note_head_place`, from
    #: `Q.HALF_NOTE_HEADS_ALONG_STEM`): value the staff step (0 = the top line) of the head this box is; reason `half_note_head_read` (the
    #: box writes that head) or `half_note_head_seen_again` (another box of the unit writes it; detail `keeper`). `restate_pitch` reads a
    #: decided place ahead of the box's own row; EXPORT writes a head seen again once.
    HALF_NOTE_HEAD_PLACE = "half_note_head_place"
    #: ROADMAP 2.58b (Sean, 2026-10-06: *"give each note or symbol some sort of
    #: identifier that allows us to make sure that it only shows up once"*).
    #: The id of the PHYSICAL MARK a detector box belongs to: boxes of one
    #: family on one printed system whose PAGE-pixel boxes overlap (IoU over
    #: 0.3) are one piece of ink however many padded cells, staves or class
    #: names found it. Filed on EVERY glyph of a grouped family (a singleton
    #: gets a group of one, so "written once" has a denominator). A GROUPING,
    #: never a decision: no box is dropped and no verdict is touched here --
    #: `glyph_owner` rules once per group and EXPORT writes one member
    #: (`mark_group_duplicate` counts the rest).
    MARK_GROUP = "mark_group"
    #: ROADMAP 2.56b. A far head read toward ONE CANDIDATE staff by the note-first
    #: look (the note's own line, then the ledgers counted from it to that
    #: staff's edge): the position it would have ON THAT STAFF, as an integer
    #: half-step from that staff's top line -- or an ABSTENTION where the
    #: ledgers toward that staff do not make a chain (`ledger_not_read`). One
    #: row per candidate (`detail["candidate"]`); a head that
    #: needs no ledger toward a candidate (on its lines or in the first space
    #: outside) files that geometry position under `ledger_reason=
    #: no_ledger_needed`. `adjudicate_glyph_owner` reads it: Sean's rule
    #: (2026-09-28, CLAUDE.md §10) -- the ledgers name the owner.
    FAR_HEAD_OWNER_LEDGER = "far_head_owner_ledger"
    #: ROADMAP 2.58d (lane-stem-owner; Sean, 2026-10-08, on two mark-group tiles:
    #: *"the stem should make it obvious"*). Which way a CONTESTED notehead's
    #: stem leaves it and how far it runs, measured off the page's ORIGINAL
    #: raster in PAGE pixels beside the head's own box: `value` is `down` (a
    #: vertical ink run beneath the head along its LEFT edge), `up` (along its
    #: RIGHT edge, above), `both` (a barline or a through-stem: no stem is
    #: claimed) or `none` (the reader looked and found no run of at least
    #: `HEAD_STEM_MIN_EXT_SPACES` -- a whole note, a missed stem, a stem hidden
    #: by a neighbour: NOT "this head has no stem"). `detail` carries each
    #: side's run `down_tip_y` / `up_tip_y` (page px), its extension past the
    #: head's edge in staff spaces, the head's page box and `sp`. A ruler
    #: reading: it says where vertical ink runs, never that it is THIS head's
    #: stem or which staff it points at (that is `adjudicate_glyph_owner`).
    #: ⚠️ `Q.STEM` was tried first and does NOT hold this head's stem on the
    #: tile that prompted it (the stem is thin where it crosses the next
    #: staff's lines and the CV opening dropped it; the stem it did hold
    #: there is the RIGHT-hand neighbour's), so this is a second reader of the
    #: raster, not a re-reading of those rows.
    HEAD_STEM_REACH = "head_stem_reach"
    #: The PRINTED in-bar accidental's own staff position, CLEF-FREE, on the
    #: same grid and in the same units as `NOTEHEAD_STAFF_POSITION` -- which is
    #: the whole point: the rule that owns it ("the head immediately RIGHT of
    #: the glyph at the SAME staff position", C21/L32) is a comparison between
    #: the two, and a comparison needs one frame.
    #:
    #: ⚠️⚠️ IT DID NOT EXIST UNTIL 2026-09-23, AND THE ABSENCE WAS THE LARGEST
    #: `FAMILY_Q_IS_ELSEWHERE` GAP IN THE TREE: 1,531 accidental glyphs on the
    #: Litolff whole movement, every one filed as an anonymous `Q.GLYPH_BOX`,
    #: reaching no verdict, so every `<alter>` in the file came from the key
    #: signature alone. `Q.ACCIDENTAL` existed and named a DIFFERENT fact --
    #: the pitch respelled once the key settles, an EVALUATE consequence -- and
    #: the two were confused often enough that `NOT_NOTATION["accidental"]`
    #: asserted the glyph was consumed for as long as it was not.
    #:
    #: ⚠️ THE VALUE IS THE POSITION THE GLYPH NAMES, NOT ITS BOX CENTRE, and
    #: the difference is one class deep. A flat carries an ASCENDER above its
    #: bowl, so its bounding box extends UPWARD from the pitch it names; a
    #: sharp, a natural and a double sharp are symmetric about theirs. Bravura
    #: -- the SMuFL reference font, and an external source rather than our own
    #: pairing -- puts a flat's box centre 0.528 staff spaces ABOVE its origin
    #: and its anchor at 0.715 of the box height, against 0.501 / 0.504 / 0.504
    #: for the others. Measured on the two whole-movement records with an
    #: estimator that cannot select on the answer (accidentals with exactly ONE
    #: head in the x window): flat 0.580 on Litolff and 0.692 on Breitkopf,
    #: sharp 0.495 / 0.505, natural 0.501 / 0.502. `detail.box_centre_position`
    #: keeps the uncorrected reading beside it, so a consumer that disagrees
    #: with the anchor can re-derive without a re-gather.
    ACCIDENTAL_STAFF_POSITION = "accidental_staff_position"
    #: ⚠️ ROADMAP 2.128 (Sean 2026-10-14: "open the dot item"). WHERE A DOT
    #: STANDS ON THE STAFF, in `NOTEHEAD_STAFF_POSITION`'s exact unit (half-
    #: steps from the top line, positive DOWN; an even integer is a LINE, an
    #: odd one a SPACE), for every `Q.AUG_DOT` box -- augmentation and staccato
    #: alike, because only this position says which role a dot plays. Filed on
    #: the dot's own glyph by `gather.gather_dot_positions`, measured against
    #: the five lines LOCALLY at the dot's own x (CLAUDE.md Sec.5), against the
    #: nearest staff of the page (a dot cut into one strip may stand on the
    #: next one). `detail`: `step` (rounded), `on` (line/space), `residual`,
    #: `margin` (0.5 - residual: how far from the line/space boundary),
    #: `basis` (`local_ink` | `cell_grid`), `staff`, `home`. An ABSTENTION
    #: says why (`off_staff` with the signed steps outside, or
    #: `no_staff_geometry`) -- never a default.
    DOT_STAFF_POSITION = "dot_staff_position"
    NOTEHEAD_CLASS = "notehead_class"        # black/half/whole, before duration
    #: ⚠️ ROADMAP 2.114 -- A SECOND DETECTOR'S HOLLOW-HEAD BOX, kept as a separate witness. Filed (flag `OMR_SECOND_HOLLOW_DETECTOR`, default
    #: OFF) by `gather.gather_second_hollow` on the glyph it overlaps (a production notehead box: `detail.relation` `agrees` / `disagrees`
    #: with production's class) or on a glyph of its own where production boxed NOTHING there (`detail.relation` `second_only`, the glyph
    #: carries the second detector's `Q.GLYPH_BOX` / `Q.NOTEHEAD_CLASS` under `READERS.SECOND_DETECTOR`). `value` is the second
    #: detector's class; hollow classes only, never a black head or any other class. It overwrites and merges NOTHING.
    SECOND_HOLLOW = "second_hollow"
    #: ⚠️ The REST GLYPH's class -- whole/half/quarter/8th -- before duration,
    #: the exact parallel of `NOTEHEAD_CLASS`.
    #:
    #: ⚠️⚠️ IT WAS ABSENT FROM THIS VOCABULARY UNTIL 2026-09-09, and that made
    #: rests the worst case of the family this architecture exists to kill.
    #: The four starved stubs at least ABSTAIN `not_implemented` and are
    #: therefore accounted for; a rest was detected -- 838 of them over four
    #: real pages, 460 of them `restWhole` -- reached `GLYPH_BOX`, and NOTHING
    #: ANYWHERE DECLARED THE ABSENCE. No gather site, no adjudicator, no stub,
    #: no `wants`. `tools/omr/staged/export.py` found it by asking, per
    #: notation family, which of four different zeros was true.
    #:
    #: ⚠️ `restHBar` / `restHNr` are MULTI-MEASURE REST INDICATORS and carry no
    #: single duration; they are observed here like any other rest and the
    #: adjudicator abstains on them by name. Recording the ink and declining
    #: to read it is the honest pair; dropping it at the gather site is how
    #: this quantity came to be missing in the first place.
    REST = "rest"
    STEM = "stem"                            # CV stem: x, y, w, h (NOT x,y0,y1)
    #: ⚠⚠ THE VALUE IS `[x, y, w, h]`, AND THIS COMMENT SAID `x, y0, y1`
    #: until 2026-09-18. Verified against the record: `detail.x0 == value[0]`
    #: and `detail.x1 - detail.x0 == value[2]` on 400 of 400 rows, and the
    #: h/w distributions land inside the shipped filters exactly (h p05 2.14
    #: / median 3.93 / p95 6.78 spaces against `min_height` 2.0 and
    #: `max_height` 8.0; w median 0.32 against `max_width` 0.6).
    #:
    #: ⚠ THIRD BOX-CONVENTION TRAP IN ONE RECORD, and they disagree:
    #: `Q.GLYPH_BOX.value` is `[name, x, y, w, h]`, `Q.INK.detail.
    #: ink_bbox_canonical` is `[x0, y0, x1, y1]` CORNERS, and this is
    #: `[x, y, w, h]`. Reading one as another gives a NEGATIVE width and a
    #: clean believable zero -- it cost `benchmarks/omr-ink-extent-2026-09`
    #: a run that reported `NO_INK_UNDER_BOX` on 100 of 106 rows. ASSERT
    #: the convention against the row's own stated spans before comparing.
    BEAM_STROKE = "beam_stroke"              # CV beam stroke centre
    #: EVERY vertical run the stem opening produced -- ACCEPTED OR REFUSED --
    #: with which filter first refused it and its extent in page pixels.
    #:
    #: ⚠️⚠️ IT EXISTS BECAUSE `Q.STEM` IS THE SURVIVORS ONLY, AND SEAN ASKED A
    #: QUESTION THE RECORD COULD NOT ANSWER. Asked whether the stages hold what
    #: is needed to tell one kind of vertical line from another, the answer was
    #: no, for two reasons this quantity closes:
    #:
    #:   1. **There was no quantity for "a vertical run."** `detect_stems`
    #:      finds every vertical candidate, applies SIX filters and emits only
    #:      the survivors, so a candidate the pipeline FOUND AND DISCARDED left
    #:      no row at all and the population arrived at every stage already
    #:      named `stem`. Naming and filtering are fused inside GATHER, against
    #:      its own charter that it *decides nothing* --
    #:      `docs/breakthrough-2026-09-18-the-unit-of-enquiry.md`, and Sean
    #:      unprompted: *"NO_INK shows me that we are discarding information
    #:      that should be black and white."*
    #:   2. **The strongest discriminator could not be computed.** Sean's
    #:      barline test is *a barline's two ends sit ON the outer staff lines;
    #:      a stem's do not*, which needs the run's endpoints and the staff
    #:      lines in ONE coordinate system. `Q.STEM` is CELL canonical and its
    #:      row carries no page coordinates at all, while `Q.STAFF_LINES` is
    #:      PAGE px. The two could not be compared, so the test could not be
    #:      asked. Every row here carries `run_bbox_page_px`.
    #:
    #: ⚠️ `run_outcome` IS A FACT ABOUT WHICH FILTER FIRED, NOT A NAME FOR THE
    #: INK. A refused run is not thereby "not a stem" -- the crop pass
    #: adjudicated the width cap's discards **33 of 33 REAL** -- and an accepted
    #: one is not thereby a stem. Recording the fate without asserting the
    #: identity is the whole point; asserting it is what `Q.STEM` already does
    #: and what §9 of `docs/proposal-2026-09-18-boxing-is-a-decision.md` argues
    #: it cannot do by dimension, because *"length is helpful in all of them
    #: except stems."*
    #:
    #: ⚠️ THE UNIT IS THE CELL'S OWN STAFF SPACE, never a flat 100 px.
    #: `_upscale_to_canonical` scales a too-wide cell by WIDTH, which is why
    #: `Q.CELL_STAFF_SPACE` exists -- measured here, 1,167 of 1,180 Litolff
    #: cells sit at exactly 100 and 13 do not, so the flat constant is right
    #: 98.9% of the time and silently wrong on the rest.
    #:
    #: ⚠ THE BOX IS `[x, y, w, h]` CANONICAL, matching `Q.STEM.value` and NOT
    #: `Q.INK`'s canonical box, which is corners. Three conventions disagree in
    #: one record (see `STEM` above); reading one as another gives a NEGATIVE
    #: width and a clean believable zero. The page box is corners, like
    #: `Q.INK`'s and `Q.GLYPH_BOX`'s, and is spelled `run_bbox_page_px` so the
    #: two cannot be confused at a read site.
    #:
    #: ⚠️ NAMED WITHOUT ITS LEAF KEY, DELIBERATELY. `wiring.py`'s DETAIL
    #: question credits a key by its LEAF NAME matched textually anywhere under
    #: `tools/`, so a COMMENT that spells `Q.INK`'s box key closes that key's
    #: open gap entry -- which `--check` caught the first time this comment was
    #: written. A doc mention is not a consumer; the family `wiring.py` already
    #: documents three times, arriving a fourth.
    #:
    #: ⚠️ PRODUCER ONLY, default OFF (`OMR_VERTICAL_RUNS`). Nothing reads it,
    #: deliberately -- the `Q.INK` discipline: a producer and its first consumer
    #: landing together makes the reach measurement circular. Its first
    #: intended consumer is named in `wiring.KNOWN_GAPS`.
    VERTICAL_RUN = "vertical_run"
    #: ROADMAP 2.18c. `benchmarks/omr-missing-notes-2026-09/FINDINGS.md`
    #: SS11.4b: after 2.18b, 53 stemmed black heads on Breitkopf p1 stand at
    #: their head value with no beam and no flag READ, and a by-eye pass
    #: found ~6 of them print a flag nothing on the record witnesses -- a
    #: `cannot tell` the pipeline was writing as `quarter` (rule 8). One row
    #: per (`Q.STEM` row, END) -- GATHER does not know which end of a stem is
    #: its TIP (that is `Q.STEM_DIRECTION`'s question, decided later in
    #: ADJUDICATE), so both the box's top and its bottom are asked.
    #:
    #: ROADMAP 2.83 (Sean, 2026-10-10: *"8th note flags ... not being seen ...
    #: make sure the reader box is big enough"*) REPLACED the window 2.18c
    #: described here (1.0-2.5 spaces back, a 0.30 density cut: it sat on the
    #: thin arm of his flags and read 20 of his 21 as bare). `value` is now
    #: whether the ink CONNECTED to the stem at that end, to its RIGHT, from the
    #: tip itself back to the stem's own head, is FLAG-SHAPED (starts at the tip,
    #: stands out 0.33-1.5 spaces, an arm of 0.4), off the staff-ERASED raster
    #: (CLAUDE.md SS9), sized from his flag boxes (FINDINGS 2.83). `False` is a
    #: positive "nothing hangs from this tip" and nothing else: where ink hangs
    #: there that is not flag-shaped (a beam or slur that runs on, ink on both
    #: sides, a bar across the tip) or the tip cannot be read, the reader
    #: ABSTAINS (`ambiguous`, `detail.why` and the measures) -- cannot tell is
    #: never filed as clean (rule 8). `detail.stem_row_id` joins it back to the
    #: exact `Q.STEM` row it measured; it also ABSTAINS where the raster or the
    #: cell's staff-space unit is missing, where a notehead stands at that end,
    #: or where a beam stroke or ANY other detection already occupies the
    #: window (a neighbour's head, an accidental, text, a slur/tie arc -- ink
    #: this record can already name is not this quantity's to claim).
    #:
    #: ROADMAP 2.83 FIX ROUND (Sean's tiles 4 and 8, eighths the 2.18c window
    #: counted): the shape reader may ADD a witness, never REMOVE one. The 2.18c
    #: density window is still read (`gather.stem_tip_window`, unchanged) as the
    #: SECOND witness and each row says which spoke (`detail.witness`: `shape`,
    #: `window` where the shape reader could not tell and the window saw a hook,
    #: `disputed` where the shape reader saw NOTHING hanging and the window saw
    #: a hook -- those rows carry `detail.tip_disagree`, and ADJUDICATE NARROWS
    #: over them, never deciding level 0). `detail.window_found` is the window's
    #: own answer where it was read.
    STEM_TIP_INK = "stem_tip_ink"
    #: ROADMAP 2.69 follow-up (Sean, 2026-10-09: *"a dot can not fully or
    #: mostly overlap a flag but it can touch it"*). Filed on an
    #: `augmentationDot` DETECTION's glyph subject: the share of the ink in
    #: its own box that lies on an ELONGATED STROKE (a flag, a stem, a beam)
    #: -- ink a line longer than any dot can fit through, off the
    #: staff-erased raster. A round dot, touching a flag or not, scores ~0;
    #: a "dot" that is the curled tip of a flag scores ~1. Overlap, not
    #: contact. ABSTAINS where the raster, the staff-space unit or the box
    #: is missing.
    DOT_STROKE_INK = "dot_stroke_ink"
    #: ROADMAP 2.131 (`OMR_STACCATISSIMO_SHAPE`, default ON; Sean 2026-10-14:
    #: *"make sure that we know the difference between a stacatto dot and a
    #: stacatisso triangle"*). Filed on the glyph of every `augmentationDot` /
    #: `articStaccato*` detection: the SHAPE of the ink inside its own box,
    #: off the staff-erased raster -- value = height / width of the ink, and
    #: `detail` carries `top`/`bot` (the ink's width in the top and bottom
    #: third) so a reader can say which end is the point. A round dot reads
    #: ~1.0 with equal thirds; a staccatissimo wedge ~1.45 with one third
    #: ~0.6 of the other. A ruler, never a role. ABSTAINS where the raster,
    #: the staff-space unit or the box is missing.
    MARK_SHAPE = "mark_shape"
    #: ROADMAP 2.74 (Sean, 2026-10-09: *"A beam never has an arc"* / *"The
    #: thickness on a beam is always more than a hairpin"* / *"A beam must not
    #: only connect to its note but also to another note"*). Filed on a CELL,
    #: one row per `Q.BEAM_STROKE` row (CV and detector alike), keyed by
    #: `detail["beam_row_id"]`: the stroke's median thickness (value, in staff
    #: spaces; `detail.thickness_ratio` against the staff lines' own thickness
    #: AT its columns), how far its centre line bows from straight
    #: (`sagitta_spaces`) and whether a vertical run leaves its band at each
    #: end (`end_stems`), off the UNERASED cell raster. A ruler reading, never
    #: a naming: it says what the ink is like, not that the stroke is or is
    #: not a beam. ABSTAINS where the stroke has too little ink under its box
    #: or the cell has no staff-space unit.
    #: ROADMAP 2.82: `detail.core` -- the longest stretch of the stroke where
    #: the ink is beam-thick (`None` where none is), with its own `x0`/`x1`,
    #: `spaces`, `thickness_ratio`, `band` and `end_stems` read at ITS ends
    #: (each end: `found`, `x`, `through` -- the run leaves the band on BOTH
    #: sides, a barline -- and `side`, "up"/"down", where a stem runs to). The
    #: median above is taken over every column of the stroke's BOX, and a box
    #: wider than its beam reads the bare staff line beside it.
    BEAM_STROKE_INK = "beam_stroke_ink"
    #: ROADMAP 2.140 (Sean 2026-10-15, 2.136 control tile 4: three sixteenths under a double beam decided plain eighths). Filed
    #: on a CELL, one row per `Q.STEM` row (CV), keyed by `detail["stem_row_id"]`: how many strokes stand at the stem's tip,
    #: read down a column just beside the stem on the UNERASED raster (value = the larger of the two ends' best-side counts).
    #: `detail.ends[top|bottom][left|right]` lists each stroke `[y0, y1, spaces thick, reach_spaces]` outermost first; which end
    #: is the tip is the consumer's question. A ruler, never a naming. Only filed under `OMR_BEAM_STEM_LEVELS`.
    BEAM_STEM_LEVELS = "beam_stem_levels"
    #: ROADMAP 2.71 (Sean, 2026-10-09: *"The slash crosses both sides of the
    #: stem with a thick line at an angle ... slashes never [connect to other
    #: notes]"*). Filed on a CELL, one row per `Q.STEM` row the stem-slash
    #: reader ran on, keyed by `detail["stem_row_id"]`: the NUMBER of tremolo
    #: slashes on that stem (value, 0 where the reader ran and found none --
    #: a READ zero, never an absence). `detail["strokes"]` lists every
    #: stroke that crossed the stem, passing or refused, each with its
    #: `reason` (None = a slash; else `one_sided`, `not_at_an_angle`,
    #: `too_thin`, `not_straight`, `joins_another_stem`, `runs_on`,
    #: `at_a_head`), its footprint `box` (canonical cell px, corners), its
    #: `angle_deg`, `thickness_ratio` (against the staff lines' thickness) and
    #: per-side reach in spaces; `detail["head_at_end"]` says whether a
    #: detected notehead box stands at the stem's top / bottom end (a slashed
    #: stem with neither is a head the detector never boxed). A ruler reading:
    #: it says a slash is there, never that a box is or is not a note.
    #: ABSTAINS where the cell has no erased raster or no staff-space unit.
    STEM_SLASH = "stem_slash"
    #: ROADMAP 2.38. `benchmarks/omr-duration-narrowed-2026-09/FINDINGS.md`
    #: SS2: the single biggest `duration_narrowed` class -- `beams_ambiguous`,
    #: certain=0/possible=1, "nothing certainly covers this note, but one
    #: stroke MIGHT" (495 of 1,187 narrowed Litolff notes, 1,003 of 3,211
    #: Brahms) -- had no second witness at all: a first-hand geometric
    #: judgement about ONE stroke's relationship to ONE note
    #: (`rhythm._beam_levels`'s own padded column test), and nothing else on
    #: the record spoke to the same fact from a different angle. This is
    #: that second witness. One row per (`Q.STEM` row, `Q.BEAM_STROKE` row,
    #: END) -- GATHER does not know which end of a stem is its TIP (that is
    #: `Q.STEM_DIRECTION`'s question, decided later in ADJUDICATE), so both
    #: ends are asked, same shape as `Q.STEM_TIP_INK`. `value` is whether the
    #: CANDIDATE STROKE horizontally reaches this stem (⚠️ manager print
    #: check of 3c748f45 on Brahms p1: a far-away DIFFERENT group's beam,
    #: 4-10 staff spaces to the side, shares a y-height with THIS stem's own
    #: real beam often enough that skipping this check let the continuity
    #: scan below credit that OTHER stroke with THIS stem's own ink -- a
    #: stroke that does not cover the stem, within the same measured
    #: tolerance, is NOT JOINED by construction, checked FIRST, before any
    #: pixel is read) AND, if so, whether the stem's OWN ink, in its own
    #: x-range, runs CONTINUOUSLY from that end into ink at or past the
    #: candidate stroke's own near edge -- the stem ending INSIDE the
    #: stroke's own box is joined with no gap to walk; a gap that stays
    #: inked within one measured staff-line thickness is a shattered-plate
    #: junction and still joined. ⚠️ A stroke that reaches the stem
    #: horizontally but neither reaches the tip nor stands cleanly past it
    #: (manager review of 024bdc7c: a SECONDARY beam attaching along the
    #: stem's body just inside the primary, or a `Q.STEM` box that
    #: overshoots its own beam, sit here exactly as a slur/arc crossing
    #: mid-length would, and position cannot tell them apart) ABSTAINS --
    #: it is NOT read as "not joined": rule 8 forbids turning cannot-tell
    #: into an answer, and doing so once dropped a real secondary beam's
    #: only candidate stroke. Also ABSTAINS where the raster or the cell's
    #: staff-space unit is missing, or the stem carries no usable x-range.
    BEAM_STEM_JOIN = "beam_stem_join"
    FLAG = "flag"                            # detected flag
    AUG_DOT = "aug_dot"                      # dot offset from its notehead
    TUPLET_MARKER = "tuplet_marker"          # digit or bracket, with its span
    ARC_BOX = "arc_box"                      # slur/tie ink, before attribution
    ARTICULATION_MARK = "articulation_mark"  # mark + the side its class names
    #: A FERMATA glyph -- the pause sign, `fermataAbove` / `fermataBelow`.
    #:
    #: ⚠️ IT IS ITS OWN FAMILY AND NOT AN ARTICULATION, and the separation is
    #: the engraving's, not a taxonomy preference. An articulation is printed
    #: against ONE NOTEHEAD on the side its class names; a fermata hangs over
    #: whatever is SOUNDING beneath it, which on a conductor's page is most
    #: often a whole-bar REST. `export._mxl_note` already keeps them apart for
    #: exactly that reason -- `<fermata>` is emitted outside the
    #: `<articulations>` block precisely because a rest can carry one and a
    #: staccato cannot.
    #:
    #: ⚠️ The class names a SIDE (`Above` / `Below`) and this quantity records
    #: it, but nothing reads it yet: `_mxl_note` writes `<fermata
    #: type="upright"/>` unconditionally. Recorded rather than dropped, so the
    #: day the renderer learns `inverted` the reading is already on the
    #: record. ⚠️ It is NOT the articulation side test either -- that side
    #: says which notehead a mark may name, and a fermata's does not: a
    #: `fermataAbove` over a bar's only rest stands above ink it belongs to.
    FERMATA_MARK = "fermata_mark"
    #: A TRILL, TURN, INVERTED TURN, MORDENT or TREMOLO glyph.
    #:
    #: ⚠️ THE TENTH EXPORT GAP'S FAMILY, and the one that does NOT close with
    #: this quantity. `export_coverage.KNOWN_GAPS` records the engraved count
    #: as a DETECTION problem: the eleven-work truth's only ornaments are
    #: twelve `<tremolo>`, and the detector produces ZERO `tremolo1`-`5`
    #: detections against a positive control of 34,115 detections over 11
    #: committed transcriptions. So this names the ink where there IS ink and
    #: says nothing about the ink there is not.
    #:
    #: ⚠️ `strokes` IS RECORDED AND IS A TREMOLO'S ONLY. The class states it
    #: (`tremolo3`), no other ornament carries one, and `_mxl_ornament_elements`
    #: needs it -- so it travels on the row rather than being re-derived from
    #: the class name by a second reader.
    #:
    #: ⚠️ THE SIDE IS `None` FOR A TREMOLO, and that is not a gap: a tremolo
    #: rides the STEM and sits on whichever side that is, so its class states
    #: no side and the geometry test is SKIPPED rather than guessed. The other
    #: four are printed above.
    ORNAMENT_MARK = "ornament_mark"
    WEDGE_BOX = "wedge_box"                  # hairpin ink
    DYNAMIC_LETTER = "dynamic_letter"        # one letter, before spelling
    #: ONE CONNECTED PIECE OF INK in a measure cell, named or not.
    #:
    #: ⚠️⚠️ IT IS THE POPULATION THE OTHER MEASUREMENTS ARE A CLASSIFICATION
    #: OF, AND THAT IS THE WHOLE POINT. Every other row in this section starts
    #: from a DETECTION, so GATHER's population has always been the detector's
    #: output rather than the page's ink -- and ink the detector did not fire
    #: on produced no row at all. Sean, 2026-09-17: *"We can only gather what
    #: we see. We may or may not be able to classify it correctly initially -
    #: or at all - but ink is ink. There is nothing that should be classified
    #: as unseen - only unclassified."* A record that holds no row where the
    #: page holds ink says ABSENT where the truth is DECLINED, which is the
    #: one collapse this module exists to prevent, happening to the ink itself.
    #:
    #: ⚠️ MEASURED, AND IT IS NOT REACHABLE FROM THE DETECTION RECORD.
    #: Litolff Beethoven 5 p.62 prints a `3/4` on all seventeen staves at one
    #: bar; the detector fires no `timeSig*` glyph there on ANY of them. There
    #: is no unclassified DETECTION to re-weight -- the ink was never detected
    #: -- so this is a raster pass, and the precedent it reuses is
    #: `direction_text._blank_detections`, which already subtracts every
    #: detection from a page's ink so "find the text" becomes "find the ink".
    #:
    #: ⚠️ A PIECE OF INK IS NOT A MARK, and the row says so rather than
    #: pretending otherwise. Print bleeds: on a scan a notehead merges with
    #: its ledger line and a staff-line remnant can bridge two glyphs, so one
    #: component may be several marks and one mark may be several components.
    #: Which it is belongs to a later stage; GATHER decides nothing.
    #:
    #: ⚠️ NOTHING IS FILTERED. No size gate, no shape gate, no confidence cut
    #: -- staff-line residue, barlines, stems and scanner speckle all get a
    #: row. A threshold here is a DECISION taken in the wrong stage and it is
    #: the one kind that cannot be revisited: a row that was never created is
    #: evidence no later rule can reconsider. `detail` carries the shape and
    #: the detector coverage so a rule can weigh them; this reader applies
    #: neither.
    INK = "ink"

    #: ⚠️⚠️ ROADMAP 2.80 -- THE INK A BAR HOLDS THAT IS STAFF-SIZED, WITH ITS
    #: PAGE BOX, so a later stage can ask "is any of it left unexplained?".
    #: One row per cell (`value` = how many pieces), the pieces in `detail.
    #: pieces` as `[x0, y0, x1, y1, area_in_staff_spaces_squared]` in PAGE
    #: pixels. Not `Q.INK`: its per-piece form is behind `--ink-rows` and costs
    #: a record ~115 MB a page, and its default is a per-cell SUMMARY with no
    #: geometry. This is the middle: only the pieces a rest, a head or a
    #: flag could be (area >= `INK_PIECE_MIN_AREA_SP2`, not wider than a bar's
    #: own furniture, centre inside the staff band +/- 1.5 spaces).
    #: ⚠️ A PIECE IS NOT A MARK (staff-line erasure splits an eighth rest into
    #: a blob and a tail) and GATHER decides nothing: EVALUATE's
    #: `reconcile_duration` subtracts the pieces the standing glyphs explain
    #: and asks whether anything is left (a MISSED rest), because a bar short
    #: by one rest looks exactly like a note one beam too short.
    CELL_INK_PIECES = "cell_ink_pieces"

    #: ⚠️⚠️ ROADMAP 2.80b -- WHAT THE INK UNDER A NARROW NOTEHEAD-CLASSED BOX
    #: LOOKS LIKE. One row per notehead-classed detection narrower than
    #: `notehead_precision.TOO_NARROW_MIN_SPACES` (a head is ~1.3 spaces wide;
    #: Sean's Brahms Contrabass bar 13 tile 1: *"It is an 8th note rest"* --
    #: the detector boxed an eighth rest's blob as `noteheadBlackInSpace`,
    #: 0.67 spaces wide, and ADJUDICATE refused it `too_narrow`). `value` is
    #: the height in staff spaces of the connected ink the box sits in; the
    #: row measures that ink -- the pieces its box overlaps plus the pieces
    #: stacked against them (staff-line erasure splits an eighth rest into a
    #: blob and a tail) -- and which OTHER detections overlap it.
    #: GATHER measures and names nothing: `adjudicate_narrow_box_is_a_rest`
    #: weighs the shape. ⚠️ NO BAR IS CONSULTED -- a bar's length is not
    #: evidence about what a mark IS (two witnesses off one raster fall
    #: silent together, and a bar sum is the one that came from the same
    #: reading).
    NARROW_BOX_SHAPE = "narrow_box_shape"

    #: ROADMAP 2.150b (flag `OMR_REST_STROKE_INTO_HEAD`, default ON since 2026-10-16; filed only while it is ON). One row per
    #: rest-classed glyph box: does the ink under the box run on as one thin stroke into a notehead's ink? The
    #: shape numbers of `rest_ink.measure` (thin stroke length, solid-blob length, ink of the dominant piece that
    #: lies in a standing head box outside the rest box), off the staff-erased raster. GATHER measures and names
    #: nothing; `family_precision._rest_stroke_into_head_refusal` weighs it.
    REST_INK_CONTACT = "rest_ink_contact"

    #: ROADMAP 2.164 (flag `OMR_ARC_TAIL_NOT_A_HEAD`, default ON; filed only while it is ON). One row per notehead-classed
    #: box that starts within `head_oval.LEFT_EDGE_SPACES` of its bar's left edge: does the box hold a head-shaped
    #: OVAL of ink? `head_oval.ring_cover` (inked / readable sectors of a head-sized ring at its best placement, staff
    #: line rows left out) off the PAGE raster. GATHER measures and names nothing;
    #: `notehead_precision._arc_tail_refusal` weighs it with the arc cut at the barline.
    HEAD_OVAL = "head_oval"

    #: ROADMAP 2.220 milestone 1 (flag `OMR_FILL_FROM_STROKES`, default ON; `gather.gather_head_ink` -> `head_ink.read_head_ink`). One
    #: row per notehead-classed detector box, off the PAGE raster (nothing erased): is the box ONE head (trimmed to the head's own oval;
    #: fix A), and that head's fill by 2.148's slit on the TRIMMED box. `value` 'hollow' / 'filled'; an abstention says why
    #: ('not_one_head', 'no_head_ink', 'readers_split'), the measures filed on both. Decides nothing and NOTHING READS IT yet.
    HEAD_INK = "head_ink"

    #: ROADMAP 2.177 / 2.178 step 1 (flag `OMR_METER_OBJECT`, LANDED ON 2026-10-20, default ON; filed only while it is ON). A CLAIMED AREA filed on a STAFF
    #: by an owner (today only `meter`, detail `owner`, `owner_row`, `unit="area"`, `standing`): one row per printed time signature per staff
    #: (detail `cell`: 0 for a system's opening meter, a bar's cell for a change): the AREA (page px box) drawn around the two numerals' own ink, the numerals' pieces, the two numbers read off the object's halves (detector digit
    #: boxes + the template reader, or abstained with candidates), the column it stands in on the system's other staves, and the
    #: ink share inside the area of every other box of the cell. GATHER measures and names no note; `notehead_precision` and
    #: `family_precision` refuse a box whose ink lies inside (`inside_the_meter`).
    #: ROADMAP 2.181 (flag `OMR_CLAIMED_REGISTER`, default ON): the SAME quantity is the shared register -- owners `clef` (a located
    #: clef, or a clef-sized detector box; NARROWED standing away from a bar's start) and `leading_column` (the header column left of
    #: the first clef, `prior=True`) are filed by `gather.gather_claimed_register`; `claims.covering` reads every owner alike.
    #: ROADMAP 2.183 (flag `OMR_KEY_SIGNATURE_CLAIM`, default ON): owner `key_signature` -- the key run (cancelling naturals included) --
    #: is filed by `gather.gather_key_signature_claim`; `boxes_inside[key].named` says the box STANDS in the window (the 2.100 rule).
    CLAIMED_AREA = "claimed_area"

    #: ⚠️⚠️ ROADMAP 3.4g-3 — IS THERE A NOTE ON THIS RUNG, READ OFF THE PAPER
    #: AND NOT OFF THE DETECTOR. One row per `ledgerLine` glyph: the ink
    #: fraction inside a NOTEHEAD-SIZED window (1.3 x 1.0 staff spaces, the
    #: width floor `notehead_precision` measured) centred on the rung, and
    #: the same window half a space above and below it -- a head sits ON its
    #: rung or hangs beside it -- with the rung's own stroke taken out, read
    #: off the cell's STAFF-ERASED raster (`image_no_staff`; CLAUDE.md §9:
    #: erase for the CV consumer, never for the detector). The value is the
    #: best of the three; `detail` carries all three and a BACKGROUND -- the
    #: same window one full space away -- so a consumer can ask "above the
    #: paper around it", not merely "dark".
    #:
    #: ⚠️ WHY IT EXISTS: Sean, 2026-09-27, on the four `no_head_on_the_rung`
    #: crops of 3.4g-2 -- two were REAL rungs whose printed notehead the
    #: detector never boxed. The convention (*"only if there are actual
    #: notes"*, `[C91]`) was being witnessed by the detector's recall alone,
    #: which is exactly the witness that fails where the heads merge with
    #: their rungs. A MEASUREMENT, never a verdict: it names nothing.
    LEDGER_INK_UNDER = "ledger_ink_under"

    #: ⚠️ ROADMAP 2.60 (lane-arc-not-a-line, Sean 2026-10-07: *"it is still
    #: occasionally calling a staff line an arc"*). What is INSIDE a
    #: detector `slur`/`tie` box, read off the PAGE's own raster with EVERY
    #: staff line of the page (the neighbouring staff's included) taken out
    #: of the box: the fraction of the box's columns that hold CURVE-SHAPED
    #: ink (a vertical run no longer than `ARC_INK_CURVE_RUN_SPACES` -- not a
    #: stem, not a head, not a barline), how many staff lines pass through
    #: the box, and how many columns are one tall vertical stroke. A box
    #: that is a staff line (or a barline) holds NOTHING curved once the
    #: lines are out; a real arc's ink survives on nearly every column. A MEASUREMENT filed on the arc glyph, naming nothing --
    #: `adjudicate_arc_is_not_an_arc` reads it.
    ARC_INK_SHAPE = "arc_ink_shape"

    #: ROADMAP 2.166 (flag `OMR_SYSTEM_ARCS`, default ON; filed only while it is ON). One row per tie/slur read ONCE
    #: per staff across the SYSTEM on page pixels (`arcs_system.gather_system_arcs`): the detector's pieces of one
    #: curve (cut at barlines) joined, its two ends and the heads beside them, the head boxes the stroke runs through.
    #: Filed on the curve's leftmost piece; the value is the ends' SHAPE (`two_heads_one_position_adjacent`,
    #: `two_positions`, ...), a measurement naming nothing -- `Q.ARC_KIND` / `Q.TIE_PAIR` are not changed by it.
    SYSTEM_ARC = "system_arc"

    #: ROADMAP 2.195 (flag `OMR_STROKE_MAP`, default ON; `gather_stroke_map`, plan `docs/plan-2026-10-22-shared-ink-map.md` §2.1). ONE ROW PER STROKE of
    #: a cell's staff-erased ink, measured once: `value` is the kind (`vertical` / `horizontal` / `curve` / `blob`), `detail` its measurements (box in both
    #: frames, length / angle / thickness / curvature / fill / hole share, ends in staff steps against the staff measured AT the ends' x, the strokes it
    #: touches). It decides nothing and NOTHING READS IT yet (step 1 of 10; the `Q.INK` discipline). A piece under 0.05 sp^2 is counted on its cell's
    #: rows (`cell_n_below_floor`), not filed.
    STROKE = "stroke"

    #: ROADMAP 2.198 (same flag `OMR_STROKE_MAP`; `gather_glyph_strokes`, plan §2.2): ONE ROW PER DETECTOR BOX of every pass, filed on the box's
    #: glyph subject: `value` is the list of stroke ordinals (of the box's own cell; stroke `i` is the glyph subject `_STROKE_GLYPH_BASE + i`
    #: of that cell, a `Q.STROKE` row) of which at least `detail.cover_min` of the stroke's ink lies inside the box, `shares` those shares,
    #: `partial` the strokes with some ink inside and less. An empty list is a fact (the box stands on no filed stroke); a cell with no stroke
    #: map ABSTAINS per box. A box is a hypothesis over strokes: two boxes of one cell with the same list stand on the same ink. Decides
    #: nothing and NOTHING READS IT yet (`claims.covering`'s `ink` branch is its first reader, called by no stage).
    GLYPH_STROKES = "glyph_strokes"

    #: ROADMAP 2.240 step 1 (flag `OMR_PAGE_MARKS`, default ON; `page_marks.gather_page_marks`): ONE ROW PER DETECTOR BOX of every pass, on the
    #: box's glyph subject: `value` = the PAGE-MARK ordinal (per page). Boxes of one family from two padded cells whose page boxes stand on the
    #: same page ink (shared ink >= `detail.share_min` of the smaller box's, one-to-one per pair of cells, never two boxes of one cell in a mark)
    #: share the ordinal: one mark seen by two views. `detail`: family, members, cells, ink_px, why, pairs (every same-family box of another cell
    #: overlapping it: [key, share, iou, merged, reason]). Decides nothing and NOTHING READS IT yet (step 2, one owner per page mark, is its reader).
    PAGE_MARK = "page_mark"

    #: ROADMAP 2.240 step 2 (flag `OMR_PAGE_OWNER`, default ON; `page_owner.gather_page_owners`): ONE ROW PER PAGE MARK, on its first
    #: member's glyph subject: `value` = the owner staff key, `detail.status` decided | guessed (both staves in `candidates`), `reason`
    #: (inside_staff, ledger, ledger_and_stem, ledger_over_stem, stem, ledger_views_disagree), `witnesses`. An abstention names why no
    #: witness spoke. Never nearness. NOTHING READS IT yet (step 3 retires the cell-copy rules where it agrees with them, on tiles).
    PAGE_MARK_OWNER = "page_mark_owner"

    #: ROADMAP 2.240 step 2 (same flag): ONE ROW PER ARC OR HAIRPIN READ PAGE-WIDE (Sean 2026-10-30), on its first view's subject: `value` =
    #: arc | hairpin; `detail` = extent, staves and cells it was seen from, member boxes / page marks, the joined views, each view's end
    #: candidates (not bound: ROADMAP 2.223). A detector arc/hairpin box no page-wide read holds abstains `span_untraced`. Nothing reads it yet.
    PAGE_SPAN = "page_span"

    #: ROADMAP 2.260a M1 (flag `OMR_BARLINE_COLUMN_FACT`, default ON; `barline_columns.gather_barline_columns`): ONE ROW PER BARLINE COLUMN of a system,
    #: on the system's subject: `value` = [slope, intercept] of the column's TILTED line x = slope * y + intercept (page px; Theil-Sen over the staves
    #: that show the rule, the extractor's own estimator). `detail`: x (the extractor's mean column x), y0 / y1 (the system's span), staves (the
    #: staff indices the rule was seen on), tilt_px (the drift over the span), resid_px (the worst staff's departure from the line). A fact:
    #: it decides nothing, NOTHING READS IT (M2's carve is its first reader), no exported byte changes.
    BARLINE_COLUMN_FIT = "barline_column_fit"

    #: ROADMAP 2.260a M2 (flag `OMR_PAGE_STROKES`, default ON; `page_strokes.gather_page_strokes`): ONE ROW PER STROKE of the PAGE stroke map, on the
    #: page's subject: `value` = the kind (vertical / horizontal / curve / blob / barline). The map is assembled from each staff's own erased band
    #: and the page raster outside the bands, the tilted barline columns carved out first. `detail` mirrors `Q.STROKE` in PAGE px (`bbox_page_px`,
    #: length / thickness / angle in staff spaces, `staff` = [system, staff] whose lines it is read against, `cut` = never, a page stroke is cut by
    #: nothing but the page). Decides nothing and NOTHING READS IT.
    PAGE_STROKE = "page_stroke"

    #: ROADMAP 2.260c M4a (flag `OMR_PAGE_BEAMS`, default OFF; `page_beams.gather_page_beams`): ONE ROW PER horizontal / curve PAGE stroke with a role (a sibling
    #: of `Q.PAGE_STROKE`, filed after the stems exist): `value` = the role (`beam_strokes.role_of`: beam / beam_doubt / beam_stub / span_thin / hook /
    #: hook_or_stub) or `"census"` (one per page, the counts). `detail`: `ordinal` (the `Q.PAGE_STROKE` ordinal), `stems` (vertical stroke ordinals it
    #: joins), `group`, `thickness_spaces`, `head_fused`, `claimed_by`, `spans_columns`, `cut_by_column`. Decides nothing and NOTHING READS IT.
    PAGE_BEAM = "page_beam"
    #: ROADMAP 2.260c M4a: ONE ROW PER END of each stem stroke a `Q.STEM` row lands on: `value` = the number of beam levels at the tip
    #: (`beam_strokes.tip_reading`); `detail`: `stem` (page stroke ordinal), `stem_rows`, `end` ("top" / "bottom"), `beams`, `fused`, `joined`, `joined_gap`,
    #: `hooks`, `stubs`, `doubt`, `stem_beamed`, `tip_clean`. Decides nothing and NOTHING READS IT.
    PAGE_BEAM_TIP = "page_beam_tip"
    #: ROADMAP 2.402 (flag `OMR_BEAMS_READ_ON_THE_PAGE`, LANDED ON 2026-12-10, default ON; `beam_ink.gather_beam_ink`): the BEAMS READ ONCE ON THE PAGE FROM THEIR INK. `value`
    #: "band": one row per band of beam ink a stem end counts (detail `label`, `bbox_page_px`, `ink_px`, `levels_apart`, `stem_ends`); "census": one per page
    #: (the page's measured beam thickness `t` and pitch `p`, counts by reading state, the claimed strokes set aside). Read by nothing (the per-stem readings are).
    PAGE_BEAM_INK = "page_beam_ink"
    #: ROADMAP 2.616 (flag `OMR_PAGE_FILES_ITS_OWN_SIZES`, default ON since 2026-12-22; `page_sizes.gather_page_sizes` / `file_document`): THIS PAGE'S OWN SIZES, read once
    #: from its clean lone heads' own ink. On the PAGE, `value` = the kind ("black" / "half" / "whole"): detail `width_sp` / `height_sp` (median, mad, p10, p95,
    #: p90, n), `n`, `floor`, `values`, `left_out`; an ABSTENTION (`below_threshold`) where fewer than `floor` clean marks stand, with the same detail; and
    #: `value` "staff_line": the staff finder's own line thickness (px and spaces). On the DOCUMENT: the pages' marks of each kind pooled. Read by nothing.
    PAGE_SIZE = "page_size"
    #: ROADMAP 2.402: ONE ROW PER vertical `Q.STROKE` row long enough to be a stem, on that stroke's own glyph subject: `value` = {"top": reading,
    #: "bottom": reading}, a reading = the beams that END carries read off the page's band ink (`beam_ink.read_end`: `state` read | narrowed, `certain`,
    #: `possible`, `why`, `tip_y`, the two sides' stacks `L` / `R`). Read by `adjudicate_duration` (`rhythm._one_beam_count`) with the flag on.
    BEAM_INK_AT_STEM = "beam_ink_at_stem"
    #: ROADMAP 2.306 (flag `OMR_PAGE_STEMS`, default OFF; `page_stems.gather_page_stems`): ONE ROW PER GLYPH KEY of a page head -- the stem the head hangs on,
    #: read ONCE on the page (the page map's vertical stroke at the head's engraving side): `value` = the `Q.STEM` row id of the key's own cell that IS that
    #: stroke (the cell reader's row on it, else a view filed by the page reader); `detail`: `page_stroke`, `direction`, `side`, `tip_y`, `stem_box`, `how`,
    #: `candidates`, `held`, `margin`. An abstention (`no_stroke`, `two_candidates`, `two_voices`) carries the candidates and margin. Read by `adjudicate_head_stem`.
    PAGE_STEM = "page_stem"

    #: ROADMAP 2.274 step 1 (flag `OMR_PAGE_ARCS`, LANDED ON 2026-11-16, default ON; `page_arcs.gather_page_arcs`): ONE ROW PER ARC RUN read from the PAGE ink, whole across barlines /
    #: stems / heads, the detector's arc boxes only its witnesses. `value` = `run` (ink alone) | `seeded` (a detector arc box no run answered, a bounded local
    #: read of its ink found one) | `box_without_run` (a detector arc box, nothing found) | `census` (one per page). `detail`: `points`, `ends` ([x, y, tangent_deg] x2),
    #: `width_spaces`, `sagitta_spaces`, `thickness_spaces`, `page_strokes` ([[Q.PAGE_STROKE ordinal, share]]), `witnesses` (glyph keys), `staff`. Decides nothing,
    #: claims nothing; step 1 filed it and nothing read it, step 2 (`OMR_PAGE_ARC_WRITE`, default ON) binds and writes it.
    PAGE_ARC = "page_arc"

    #: ROADMAP 2.274 step 2 (flag `OMR_PAGE_ARC_WRITE`, LANDED ON 2026-11-16, default ON; `adjudicators/ownership.adjudicate_page_arc_binding`): ONE VERDICT PER PAGE that holds `Q.PAGE_ARC` runs,
    #: AFTER the heads are read: each WITNESSED run's two ends bound to notes (the closest note, page-facts 2026-11-05) and the kind Sean's tie rule makes of the two. `value` =
    #: `{"runs": n, "written": n, "abstained": n}`; `detail["runs"]` = one entry per run: `ordinal`, `row`, `status` (`written` | `abstained` | `not_witnessed`), `kind`, `start`,
    #: `stop` (glyph keys), `why`, `witnesses` (the detector arc boxes this run REPLACES), `left` / `right` (the end bindings), `edge` (`left` | `right` | None). EXPORT writes one
    #: arc per `written` run and drops the detector arcs of its witnesses (one mark, one arc).
    PAGE_ARC_BINDING = "page_arc_binding"

    #: ROADMAP 2.458 (flag `OMR_SLASH_TREMOLO_ON_ITS_NOTE`, default ON; `adjudicators/tremolo_binding.adjudicate_tremolo_binding`, rule in `tremolo_note`): ONE VERDICT
    #: PER PAGE, AFTER the heads are read: each stem's tremolo slashes (the 2.276 page claims, owner `tremolo`) bound BY INK to the head whose ink the stem touches.
    #: `value` = `{"stems": n, "bound": n}`; `detail["stems"]` one entry per stem: `status` (`bound` | `slash_touches_a_head` | `no_head_on_its_stem` |
    #: `heads_refused`), `slashes` (claim row ids), `strokes` (how many slashes), `heads` (every usable glyph key on the stem), `head` (the one key the tremolo
    #: is written on), `stem` (the stem's page stroke ordinals). EXPORT writes `<tremolo type="single">strokes</tremolo>` on `head`. Decides no note, value or pitch.
    TREMOLO_BINDING = "tremolo_binding"
    #: ROADMAP 2.719 (switch `OMR_NOTE_MARKS_BY_INK`, default ON; OFF: nothing filed; `adjudicators/note_mark_binding`, the rule in `note_mark_binding`): ONE VERDICT PER PAGE,
    #: AFTER the heads and stems are read: each `Q.NOTE_MARK` given its one note (Sean 2026-12-22 "Stacato and accents need to be attached to a specific note").
    #: `value` = `{"marks": n, "bound": n}`; `detail["marks"]` one entry per mark: `mark`, `row`, `kind`, `status` (`bound` | `no_note` | `second_mark_on_its_note` | `its_note_was_refused`),
    #: `heads` (the glyph keys of its note, nearest the mark first), `guessed`, `candidates`, the place and gap. EXPORT writes the mark on the first of `heads` it wrote.
    NOTE_MARK_BINDING = "note_mark_binding"
    #: ROADMAP 2.672 (switch `OMR_HELD_CHORD_ON_ONE_STEM_TIES_BOTH`, default ON, landed 2026-12-26; nothing filed with the switch at 0; `adjudicators/held_chord_ties.
    #: adjudicate_held_chord_tie`, the rule in `held_chord_ties`): ONE VERDICT PER PAGE that holds a `Q.PAGE_ARC_BINDING` verdict, AFTER the arc
    #: binding and `Q.HEAD_STEM`: Sean's 2026-12-25 held-chord tie (two notes on one stem, held into the next chord on the same two lines or
    #: spaces, one of them read plainly tied across: the other is tied too, GUESSED). `value` = `{"chords": n, "guessed": n}`; `detail["ties"]`
    #: one entry per written plain tie on a held two-note chord: `status` (`guessed` | the refusal word), `witness` (the plain tie: `run`,
    #: `start`, `stop`), `start` / `stop` (the guessed tie's two notes), `stem` (each chord's stem join: `how` ink | box, the stroke ordinals or
    #: stem rows, the box verdicts beside), `places` (the four heads' lines or spaces and how each was read). Never rewrites the binding's verdict;
    #: EXPORT writes each `guessed` entry as a blue tie (`export._held_chord_tie_pairs`).
    HELD_CHORD_TIE = "held_chord_tie"
    #: ROADMAP 2.638 (flag `OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE`, LANDED ON 2026-12-24): a sign seen and not tied to a note, whose own ink reads a
    #: sharp, flat or natural, goes with the note of its bar level with it, just after it -- NARROWED (the note with the sign, the note without):
    #: never DECIDED, so EVALUATE carries nothing from it and EXPORT writes that note GUESSED (blue) where the sign's kind differs from the written
    #: pitch (`export.sign_by_its_ink_guess_of`). Filed by `adjudicators.sign_by_its_ink.adjudicate_sign_by_its_ink`.
    SIGN_BY_ITS_INK = "sign_by_its_ink"
    #: ROADMAP 2.653 (switch `OMR_EVERY_BOXED_MARK_READ_BY_ITS_INK`, LANDED ON 2026-12-25; nothing filed switched off): the sign before a note, read from the page's
    #: own ink (`Q.SIGN_BEFORE_NOTE_INK`), tied to that note -- ADD-ONLY (silent where another reader already gave the note a sign). Subject:
    #: the note. DECIDED (value: the kind; `detail.alteration`) where the whole shape stands plain: EVALUATE writes the note's alteration and
    #: carries it through the bar (`consequences.apply_sign_read_before_its_note`). NARROWED (the note without a sign, the note with each kind
    #: carried) where the shape is joined to other ink, two shapes both fit, the page lacks one sign's shape, another reader names another kind
    #: or tied this ink to another note: EXPORT writes that note GUESSED (blue) with its candidates (`export.sign_before_note_guess_of`) and
    #: does not move its pitch. Filed by `adjudicators.sign_before_note_ink.adjudicate_sign_before_note`.
    SIGN_BEFORE_NOTE = "sign_before_note"
    #: ROADMAP 2.751 (switch `OMR_SIGN_READ_AT_ITS_OWN_NOTES_HEIGHT`, nothing filed when off): the sign level with one note of a chord, the stem's notes read
    #: together, one sign to one note. Subject: the note. NARROWED (the note with that sign, the note as it stands) or an abstention with why --
    #: never DECIDED (the cut-offs were tuned on two plates, [4.7]). EVALUATE opens the note's spelling (`consequences.narrow_sign_at_notes_height`).
    #: Filed by `adjudicators.sign_at_notes_height.adjudicate_sign_at_notes_height`.
    SIGN_AT_NOTES_HEIGHT = "sign_at_notes_height"
    #: ROADMAP 2.762 (switch `OMR_SIGN_FROM_ANOTHER_PART`, default ON 2027-01-01): another instrument prints clearly, at the same beat and on
    #: the same sounding note, the sign standing on this note. Subject: the note. DECIDED (value: the written sign `#`, `b` or `natural`;
    #: detail: the partners). Filed by `consequences.confirm_sign_by_another_part`; read only by EXPORT, which drops a "which sign is it" doubt
    #: where the note's written sign is that value and a named partner is itself written black. Moves no pitch.
    SIGN_PRINTED_BY_ANOTHER_PART = "sign_printed_by_another_part"

    #: ⚠️ RETIRED READER, KEPT DECLARED (ROADMAP 2.332: no code files or reads it; a record gathered with the old flag on still reloads).
    #: ROADMAP 2.260e M6a (flag `OMR_PAGE_HEADS`, default OFF; `page_heads.file_page_heads`): ONE ROW PER HEAD of the PAGE, notehead boxes of every cell folded to one
    #: (IoU), its ink the page strokes the box stands on: `value` = `box` | `ink_only` (head-shaped ink no detector box stands on, census only: no Glyph, no note)
    #: | `census` (one per page). `detail`: `members` (the folded glyph keys), `strokes`, `stroke_extent` / `trim_extent` (page px), `box_position_float` /
    #: `ink_position_float` (half steps against the head's OWN bar's grid), `far_trigger`, `rung_strokes`, `member_row_positions`. Decides nothing; NOTHING READS IT in M6a.
    PAGE_HEAD = "page_head"

    #: ROADMAP 2.205 (flag `OMR_STROKE_OWNER`, needs `OMR_STROKE_MAP`; `adjudicators/stroke_owner.py`, plan §2.3 / §5 step 5): ONE VERDICT PER
    #: CELL deciding the owner of EVERY stroke of the cell once (a stroke is a measurement, not a subject -- 2.198). `value` = `{"owned":
    #: [ordinals a mark owns], "contested": [ordinals two families claim and the shape cannot settle]}`; the consumers (2.202 beams, 2.204
    #: stems) read only the other strokes. `detail.strokes` = per claimed / refused / contested stroke its state, owner family, owners and
    #: candidates (claim order, fit, the measured fields); `detail.boxes` = the head / rest / accidental boxes that own none of their ink.
    STROKE_OWNER = "stroke_owner"

    #: ⚠️⚠️ ROADMAP 2.23 — A HEAD'S FILL (HOLLOW VS BLACK), READ FROM THE
    #: INK, NOT ONLY FROM THE DETECTOR'S CLASS. One row per notehead-classed
    #: glyph: the ink fraction INSIDE the detector's OWN box, two ways --
    #: `center` (the interior, shrunk 30% every side: dense for a filled
    #: BLACK head, near-empty for a HOLLOW one) and `ring` (the band between
    #: the interior and the full box -- a hollow head's own border, present
    #: on both kinds). `value` is the best of the two; `detail` carries
    #: `ink_raw` (off `cell.binary`, the UNERASED canonical raster) and
    #: `ink_net` (off `cell.image_no_staff`) each as its own `{best,
    #: best_window, windows}`, never one number, because NEITHER raster
    #: alone is safe -- a head standing ON a staff line must not read as
    #: blank because the line was erased; staff-line pixels ALONE crossing
    #: an otherwise blank box must not read as ink either. No staff-space
    #: unit is needed -- every window is a FRACTION of the box's own area,
    #: scale-free by construction.
    #:
    #: ⚠️ WHY IT EXISTS: `benchmarks/omr-bar-sum-holdout-2026-09/FINDINGS.md`
    #: §17b -- on Litolff 1/i the single biggest minimal-fix class over the
    #: whole movement's held bars is `F` (300 bars, 405 released as the sole
    #: fix): "one note's head fill or stem misread", 278 of them a lone
    #: quarter-valued chord in a 2/4 bar -- hollow heads merged black on
    #: this MERGING plate (CLAUDE.md §10). This quantity is the GATHER
    #: measurement `rhythm.adjudicate_duration` reads to NARROW a head's
    #: fill where the ink disagrees with the detector's class, ported
    #: (GATHER half only) from `claude/no-ink-head-2.6h` (`a8394476`) --
    #: its own dead-at-zero refusal (`notehead_precision._no_ink_under_box`)
    #: is NOT part of this port. A MEASUREMENT, never a verdict: it names
    #: nothing.
    NOTEHEAD_INK = "notehead_ink"

    #: ⚠️⚠️ ROADMAP 2.39b — WHERE A REGULAR HEAD'S OWN INK ACTUALLY SITS,
    #: SEPARATE FROM THE DETECTOR'S CENTRE. `geometry.standard_head_box`
    #: (2.39, first half) keeps the detector's centre unconditionally and
    #: only replaces its width/height — sound where the box is merely the
    #: WRONG SIZE (a Litolff merge), unsound where it is a SLIVER (a
    #: Breitkopf shattered fragment): a sliver's own centre sits on the
    #: head's EDGE, not its middle, so a standard box built around it covers
    #: mostly blank paper (`benchmarks/omr-notehead-width-2026-09/
    #: FINDINGS.md` §15/§18, the reverted `c889c700`, `0.914 -> 0.185` on
    #: one measured head). One row per REGULAR notehead
    #: (`geometry.is_regular_notehead`): a MATCHED-WINDOW search slides the
    #: standard box over `cell.image_no_staff` within a bounded offset
    #: (`RECENTRE_MAX_DY_SPACES` vertical, `RECENTRE_MAX_DX_SPACES`
    #: horizontal) and keeps the offset with the highest ink fill, WHERE
    #: that fill is clearly a head (`RECENTRE_MIN_FILL`) and clearly ahead
    #: of the next-best NON-OVERLAPPING offset (`RECENTRE_MIN_MARGIN`) --
    #: both gates a control must be able to fail (CLAUDE.md rule 7): a
    #: hollow head or a tie between two chord noteheads DECLINES rather
    #: than guessing (CLAUDE.md rule 8). `value` is `[dx_spaces,
    #: dy_spaces]`, the shift from the detector's own centre to the
    #: winning window's centre, both in staff spaces (`spacing` the SAME
    #: staff's own measured `Q.STAFF_SPACING`/`Q.CELL_STAFF_SPACE`, never a
    #: fixed constant); `detail` carries `fill` (the winning window's ink
    #: fraction), `margin` (its lead over the next-best non-overlapping
    #: offset) and `runner_up`. A RELATION between a located notehead box
    #: and the paper it actually stands on -- scoreless, same reason as
    #: `NOTEHEAD_INK` -- it says where the ink's own centre is, never that
    #: the head IS there. Read by nothing yet outside `gather_notehead_ink`
    #: (item 2 of the roadmap line's second half); items 3/1/4's other
    #: consumers of `geometry.standard_head_box` are switched to it where
    #: a row exists, falling back to the detector centre where one does
    #: not (declined or off the regular-head gate) -- CLAUDE.md rule 6, a
    #: wiring change may CONNECT a decision, never let one guess.
    NOTEHEAD_RECENTRE = "notehead_recentre"

    #: ⚠️⚠️ ROADMAP 2.42 — HOW MANY HEADS ARE STACKED ON ONE STEM, AND WHERE.
    #: Supersedes 2.40's pair-wise `same_side_second` (widened duplicate-box)
    #: rule and absorbs 2.41's two-head fit (`benchmarks/omr-notehead-width-
    #: 2026-09/probe/measure_2.41.py`'s `two_head_fit`, generalised here to
    #: 1/2/3 heads and wired for real rather than measured off-line).
    #: GATHER, one row per notehead-classed glyph that shares a `Q.STEM` box
    #: with at least one OTHER notehead-classed box on the SAME side of that
    #: stem (a lone head on its own side gets NO row at all — 2.39b's own
    #: convention for "this measurement does not apply here", never a
    #: guessed answer). `value` is `[k, my_slot_index, my_pos_float,
    #: margin]`: `k` the number of heads the GATHER-time fit thinks this
    #: side's ink supports (1, 2 or 3 — the fewest that explain the ink,
    #: gather._fit_stacked_head_count's own margin test), `my_slot_index`
    #: which of the `k` fitted positions (0 = highest on the page) this BOX's
    #: own centre is nearest to, `my_pos_float` that slot's own fitted
    #: position in `Q.NOTEHEAD_STAFF_POSITION`'s exact units (clef-free
    #: half-steps, top line = 0), and `margin` the score gap between `k` and
    #: the next coarser/finer count considered — the SAME "how sure is this"
    #: number 2.39b's `Q.NOTEHEAD_RECENTRE` already carries. `detail` carries
    #: `side` (`"left"`/`"right"` of the shared stem), `stem` (that
    #: `Q.STEM` row's id), `ink` (THIS box's own fill under its matched
    #: slot, `gather.notehead_ink_under`'s `best` — read by ADJUDICATE to
    #: choose which of several boxes mapped to the SAME slot survives,
    #: exactly 2.40's own ink-not-score keep rule, ported rather than
    #: restated) and `candidates` (every `k` this side's own ink was scored
    #: at, so a later session can see what the fit rejected, not only what it
    #: chose). ABSTAINS `ambiguous` where two head-counts are within the
    #: margin of each other (CLAUDE.md §4a: EVALUATE/ADJUDICATE goes silent
    #: where two answers both fit — the row still carries `candidates` so
    #: the case is counted, never silently dropped) and `no_mask`/
    #: `no_staff_geometry` exactly as `Q.NOTEHEAD_RECENTRE`'s own reasons.
    #:
    #: ⚠️ WHOLE NOTES (no stem at all) ARE NOT BUILT HERE — ROADMAP 2.42's own
    #: brief names them but every fixed proof case measured is a stemmed
    #: group; see the roadmap row and `benchmarks/omr-notehead-precision-
    #: 2026-09/FINDINGS.md` "ROADMAP 2.42" for what this leaves open.
    STACKED_HEAD_FIT = "stacked_head_fit"

    #: ⚠️⚠️ ROADMAP 2.49 — DOES THIS NOTEHEAD-CLASSED BOX'S OWN INK STAND ON
    #: BOTH SIDES OF THE ONE `Q.STEM` BOX IT OVERLAPS? Sean, DECISIONS
    #: 2026-10-01: a notehead's ink lies on ONE side of its stem; a stroke
    #: crossing it (ink on both sides, not joined to another stem at THIS
    #: stem's END) is a TREMOLO SLASH, never a notehead. GATHER, one row per
    #: notehead-classed glyph that overlaps a `Q.STEM` box -- a lone measured
    #: fact, not a verdict: `value` is `[left, right]`, the ink fraction
    #: (`gather.notehead_ink_under`'s raster, staff-line-erased) in the
    #: glyph's own box on either side of the stem's own centre x, each
    #: stopped short of the stem's own half-width plus a guard so the
    #: stem's own stroke is never read as "ink on the other side" of
    #: itself (`gather._stem_cross_regions`). `Q.BEAM_STROKE` ink is
    #: EXCLUDED from both sides before the fraction is taken (manager
    #: review, real re-gather: a beam box reaches far past a notehead's own
    #: on both sides whenever it overlaps the box at all, which is the
    #: convention's own named exception -- "a beam may cross, but only
    #: joined to another stem at the stem's end"). `detail["stem"]` names the
    #: `Q.STEM` row it split against. ADJUDICATE's `notehead_precision.
    #: _tremolo_slash_crosses_stem` is the only reader and owns the floor
    #: both sides must clear to call it a slash; this row carries the
    #: measurement whether or not that floor is met, so the tremolo witness
    #: stays on the record even where the box is kept as a real head.
    #:
    #: ⚠️ NO ROW AT ALL where the glyph has no overlapping `Q.STEM` box, or
    #: where the stem's own half-width leaves no area on one side to split
    #: -- not an abstention, the same "this measurement does not apply here"
    #: convention `Q.STACKED_HEAD_FIT` states for a lone head on its own
    #: side.
    NOTEHEAD_STEM_CROSS_INK = "notehead_stem_cross_ink"

    #: ⚠️⚠️ ROADMAP 2.73 -- A HOLLOW HEAD CUT BY A LINE (Sean, 2026-10-09: *"half
    #: notes, especially ones that are on lines or ledger lines, get split up
    #: into two smaller boxes instead of one large box around the notehead"*).
    #: A staff or ledger line through a half note's hole splits the ring into
    #: two half-rings; the detector then boxes ONE of them (about half a head
    #: tall, top or bottom edge ON the line) and calls it `noteheadHalfInSpace`.
    #: GATHER, one row per notehead-classed glyph whose box is about half a
    #: head tall, whose top or bottom edge lies on a horizontal line at the
    #: head's own x, AND across whose line the INK holds the mirror hole: two
    #: enclosed white holes (the head's two half-holes), one above the line and
    #: one below it, of like size, standing point-symmetrically about the
    #: line's own centre. `value` is `[x, y, w, h]`, the STANDARD head box
    #: (`geometry.standard_head_box`) centred on that point in the cell's own
    #: canonical frame; `detail` carries `line_y` (the line's row), `line_half_
    #: step` (that row as a staff half-step, `Q.NOTEHEAD_STAFF_POSITION`'s own
    #: units, rounded), `edge` (`top`/`bottom`: which edge of the detector box
    #: stands on the line), `holes` (both holes' areas and centres), `area_
    #: ratio`, and `line_ink` (the line's own ink either side of the head).
    #: NEVER an edit to `Q.GLYPH_BOX`: the detector's box stays on the record
    #: untouched and this is a second reading beside it, under its own reader.
    #: ⚠️ NO ROW AT ALL where the box is already head-sized, where no line
    #: stands at an edge, or where the ink holds no mirror hole -- "this
    #: measurement does not apply here" (the `Q.STACKED_HEAD_FIT` convention),
    #: never a guessed rebuild. A head genuinely in a space has ONE hole, a
    #: black head none: neither can ever carry this row.
    HEAD_LINE_CUT = "head_line_cut"

    #: ⚠️⚠️⚠️ REMOVED, TWICE — Sean, scope change: the whole-group ink fit
    #: does not decide pitch, AND NEITHER DOES A ROUNDING-RESIDUAL RULE. The
    #: real cause of the wrong pitches above the staff is that printed
    #: LEDGER LINES are not evenly spaced (measured, Litolff p3
    #: staff/3/0/0: ledgers at 18/13/20 px gaps against a 15.75 px staff
    #: spacing — extrapolated staff spacing drifts ~4 px by the third
    #: ledger). That needs positions read from the printed ledgers
    #: themselves — ROADMAP 2.44, a separate item. `Q.STACKED_HEAD_FIT`
    #: stays (2.30's duplicate-box refusal still reads its group/slot/ink
    #: fields); nothing reads its position component any more, and nothing
    #: should until 2.44 builds the real fix.

    # ── EVERY FAMILY'S OWN POSITION (measurements, scoreless) ───────────────
    #
    # ⚠️⚠️ ELEVEN FAMILIES HAD NO POSITION FACT AT ALL, and `capture.py`'s
    # table is what made that sayable: only `note`, `clef` and `key` graded
    # `MEASURED`. Sean, 2026-09-17 -- *"give the families real position
    # information - or if it should be symbol specific then make it so"* --
    # and the second clause is why these are TEN quantities rather than one
    # field. A rest's position is WHICH SIDE OF WHICH LINE it hangs from; a
    # meter's is TWO MARKS, one in each half of the staff; a dynamic's is HOW
    # FAR BELOW the bottom line, because it is not on the grid at all. One
    # schema wide enough for all of those would hold none of them well.
    #
    # ⚠️ ITS OWN QUANTITY, NEVER A FIELD ON THE SHAPE ROW, for the reason
    # `CLEF_POSITION` states below at length: `correlated_groups` treats one
    # reader's rows on one crop as ONE SIGNAL, so a position hung off the
    # glyph's row is absorbed into that glyph's detector term. The `band*`
    # grades `capture.py` reports for `dynamic` and `wedge` are that mistake
    # already made -- a measured, scoreless, staff-relative offset living as
    # a DETAIL of a scored row. Those two are PROMOTED here, not invented.
    #
    # ⚠️⚠️ EVERY ONE OF THESE IS EVIDENCE, NOT A RULE. Sean, 2026-09-17:
    # *"position is an option for helping us determine something but will
    # rarely be a clear rule that determines by itself... Quick rules will
    # give us quick results that could be poor."* They are `Mode.ADDITIVE`
    # inputs to be weighed against the ink, the other staves and whatever
    # else a consumer holds -- never a veto, never a gate. Where a
    # measurement is ambiguous the AMBIGUITY is recorded (`attach_margin`,
    # `centre_steps_from_middle`, `opens: None`) rather than resolved, because
    # a mark that could be one thing or two is precisely what a later stage
    # exists to weigh.
    #
    # ⚠️ TWO UNITS ON PURPOSE. `unit` is on every row: marks ON the grid are
    # in STAFF STEPS from the top line (the `NOTEHEAD_STAFF_POSITION` unit);
    # marks in the row of the page BELOW the staff are in STAFF SPACES below
    # the bottom line (the `_band_offset_spaces` / `hairpin_detection` unit).
    # Giving a `ff` a step coordinate would report it at step 14, a number
    # that composes across documents and means nothing.
    #
    # Produced by `positions.py` behind `OMR_FAMILY_POSITIONS`, default OFF.
    # ⚠️ READ BY NOTHING, DELIBERATELY -- see `reach.KNOWN_GAPS`. A producer
    # and its first consumer landing together makes the reach measurement
    # circular, which is the discipline `gather_ink` shipped under one day
    # earlier.

    #: A rest's attachment: whole and half rests are THE SAME SHAPE and differ
    #: only in which line they touch and on which side. No shape fact can
    #: separate them, which is why the phantom-note census could not and why
    #: `OMR_WHOLE_REST_INK` -- the one staged rule that DELETES notes -- leans
    #: on a shape window plus a slot witness instead.
    REST_POSITION = "rest_position"

    #: The arc's OWN ink. ⚠️ `adjudicate_arc_kind` declares
    #: `notehead_staff_position`: the NOTES' positions, which is the right
    #: evidence for the tie/slur grammar and says nothing about where the
    #: CURVE is. `depth_steps` is what a tie (shallow, hugging its two heads)
    #: and a slur (arcing clear) differ in.
    ARC_POSITION = "arc_position"

    #: Measured above/below/inside for an articulation -- the ruler beside the
    #: class name's own suffix, which is not an independent witness because it
    #: fails together with the classification it is read off.
    ARTICULATION_POSITION = "articulation_position"

    #: The same for a fermata. ⚠️ A DIFFERENT QUANTITY FROM THE ARTICULATION'S
    #: and for the reason `FERMATA_MARK` already gives: an articulation is
    #: printed against ONE notehead on the side its class names, a fermata
    #: hangs over whatever sounds beneath it -- most often a whole-bar rest.
    #: Two populations, two distributions, and pooling them would average
    #: a mark that attaches with one that does not.
    FERMATA_POSITION = "fermata_position"

    #: The same for an ornament. ⚠️ Apart again: a tremolo rides the STEM and
    #: its class states no side at all, so its position is the only thing that
    #: ever says which side it is on.
    ORNAMENT_POSITION = "ornament_position"

    #: ⚠️⚠️ WHERE THE DIGIT STANDS, WHICH FOR A TUPLET IS THE WHOLE QUESTION.
    #: One `numeral` class covers time signatures, tuplet digits, fingerings
    #: AND measure numbers -- a POSITIONAL distinction made by where the digit
    #: stands, which DSv2 splits into `tuplet3` / `fingering3` and reproduces
    #: badly on orchestral pages. `TUPLET_MARKER` records `x0`, `x1`,
    #: `x_center` and NO `y` AT ALL, so a tuplet's vertical position is
    #: nowhere on the record today.
    TUPLET_MARKER_POSITION = "tuplet_marker_position"

    #: Where a meter glyph sits relative to the staff's own middle line. A
    #: printed meter is TWO marks, one in each half, centred on each other,
    #: and nothing anywhere measures that today: `_meter_from_digits` asks
    #: only for two `timeSig*` glyphs at two different `y_center` values, with
    #: no width, height, x or half test -- which is how the Litolff p.62 `3/4`
    #: this project cited for weeks came to be ONE BARLINE BROKEN INTO TWO
    #: FRAGMENTS at the cell's left edge.
    #:
    #: ⚠️⚠️ IT CONTRIBUTES; IT DOES NOT DECIDE. Ink bleed fuses a numerator
    #: and a denominator into one stroke, so `spans` is compatible with a real
    #: meter -- and two fragments in two halves are what a broken barline also
    #: looks like. **Neither reading settles anything alone**, and a rule
    #: treating either as decisive is the quick rule with the poor result.
    #: `centre_steps_from_middle` is recorded FOR that ambiguity, not to
    #: resolve it.
    #:
    #: ⚠️ FILED ON THE STAFF with the bar in `detail["cell"]`, exactly as
    #: `METER_GLYPH` is -- a fixture that files it on a GLYPH tests the test.
    METER_GLYPH_POSITION = "meter_glyph_position"

    #: PROMOTED from `DYNAMIC_LETTER.band_offset_spaces`: the same number, on
    #: a row of its own so it can be a second witness.
    DYNAMIC_BAND_POSITION = "dynamic_band_position"
    #: ROADMAP 2.68 (Sean 2026-10-09: *"When p is by itself it is piano when
    #: it is surrounded by other letter the context solves it"*). Is there
    #: LETTER ink touching this dynamic letter on its own line -- left, right
    #: -- once every detected glyph (dynamics included) is taken out? A
    #: reading of the page's ink (`READERS.CV_INK`), a second witness beside
    #: the detector's own letter, filed on the letter's glyph.
    DYNAMIC_LETTER_NEIGHBOURS = "dynamic_letter_neighbours"
    #: ROADMAP (dynamic-not-a-head, Sean 2026-10-09: tile 10 *"Not a note -
    #: dynamic p"*, tiles 3 and 9 *"two small notes just to the right of SF"*).
    #: For a notehead box lying on a DETECTED dynamic letter's box: is the
    #: head's ink the letter's own stroke or a filled head of its own? Two
    #: ruler readings off the page raster, filed on the HEAD's glyph -- `disc_
    #: spaces` (the widest filled disc inside the head box, in staff spaces: a
    #: head is a filled blob, an `f`'s hook is a stroke) and `letter_ink_share`
    #: (the fraction of the LETTER box's ink that lies inside the head box: a
    #: `p`'s bowl is most of the `p`; a note beside an `sf` is a sliver of
    #: the box). Only filed where the head lies at least 0.2 inside a letter
    #: box; a head clear of every letter has no row, which is not a reading.
    NOTEHEAD_LETTER_INK = "notehead_letter_ink"
    #: ROADMAP 2.107 (Sean 2026-10-13: *"sf should be read as a dynamic - it is
    #: letters"*). For a notehead or rest box whose INK the second look
    #: (`gather.gather_letter_look`) read as dynamic letters the detector never
    #: boxed: the share of the box's own (staff-line-erased) ink that lies inside
    #: the read letters' boxes. Filed on the HEAD's / REST's glyph, only where the
    #: share is at least `letter_look.COVER_SHARE`'s neighbour 0.2; the letters
    #: themselves are `Q.GLYPH_BOX` rows under `READERS.LETTER_LOOK`. A box on no
    #: read letter has no row, which is not a reading.
    LETTER_LOOK_COVER = "letter_look_cover"

    #: PROMOTED from the `CV_HAIRPINS` half of `WEDGE_BOX.band_offset_spaces`,
    #: and MEASURED for the detector half, which never carried one.
    WEDGE_BAND_POSITION = "wedge_band_position"

    #: ⚠️ THE ONE THAT IS GENUINELY NEW, and the family `capture.py` also
    #: grades `shape: NO` -- a direction word is not in the 208-class space,
    #: so it has no detector row to hang a detail off. Its only staff-relative
    #: fact is `placement`, an above/below the reader derives from the band it
    #: searched, graded `coarse_band_only`: too coarse to carry a
    #: distribution. The OFFSET separates a `cresc.` standing in the dynamics
    #: row from an `Allegro con brio` printed clear above the system.
    DIRECTION_BAND_POSITION = "direction_band_position"

    #: ⚠️ THE REFUSAL, NOT A POSITION. A cell with no five-line grid -- a
    #: one-line percussion staff -- can measure nothing, and the abstention is
    #: filed ONCE for the cell rather than once per mark, so the record says
    #: "this cell has no ruler" instead of reporting one fault twenty times.
    CELL_POSITION_BASIS = "cell_position_basis"

    #: WHICH PRINTING THIS IS -- the edition, its publisher, its work and its
    #: scan type, on the DOCUMENT.
    #:
    #: ⚠️⚠️ THE CONDITIONING VARIABLE THAT NEVER REACHED THIS STAGE. Sean,
    #: 2026-09-17: *"it might be helpful to have general information based on
    #: publisher or common practice of where a certain things fall so if we
    #: have an undiagnosed blob or dot, we have gathered a lot of information
    #: on what sorts of things are more likely where."* Where a mark falls is
    #: a property of the PLATE -- this repo has already measured two houses
    #: disagreeing about nearly everything, from ledger pitch (Litolff ~1.10x
    #: the staff spacing, Peters/Breitkopf/Simrock ~0.975x) to dot density
    #: (35 against 656) to whether a family bracket is printed at all. Until
    #: this row, `grep publisher tools/omr/staged/gather.py` returned ONE
    #: COMMENT: the variable everything would be conditioned on was not on the
    #: record.
    #:
    #: ⚠️ `source_kind` IS WHY IT IS ADMISSIBLE. It comes from the COMMITTED
    #: catalog, which reads IMSLP's own work page -- not from the plate -- so
    #: it does not fall silent when the raster is bad. That is the property
    #: `A-INK` and the `source_kind` doctrine both require of a second
    #: witness, and it is the reason the `editions` tier (an OMR output of the
    #: same raster) would NOT be admissible here.
    DOCUMENT_IDENTITY = "document_identity"

    # ── header readings (measurements) ──────────────────────────────────────
    CLEF_GLYPH = "clef_glyph"                # detector's clef, with frame
    CLEF_LOCATED = "clef_located"            # CV locator: shape, line, symmetry
    #: ⚠️ WHERE A CLEF GLYPH STANDS ON THIS STAFF, in half-spaces measured DOWN
    #: from the top line -- the same measurement a notehead gets, from the same
    #: grid, and for the same reason.
    #:
    #: ⚠️⚠️ IT IS A SEPARATE ROW FROM A SEPARATE READER BECAUSE A DETAIL FIELD
    #: ON THE GLYPH ROW CANNOT WORK, and that is structural rather than
    #: stylistic. Every `CLEF_GLYPH` row on a staff shares a reader, a frame
    #: and a quantity, so `Evidence.correlated_groups` calls them ONE SIGNAL
    #: and `tally` counts the group once, taking its strongest term. A term
    #: citing a glyph row is therefore absorbed by that glyph's own detector
    #: term -- measured: a 1.5 added beside a 3.0 left the contest at 3.0
    #: against 3.0. **No refinement of the DETECTOR's evidence can break a
    #: clef contest**; a tie-breaker has to come from another reader, and the
    #: staff's measured line grid is one.
    CLEF_POSITION = "clef_position"
    CLEF_SEED = "clef_seed"                  # the dossier's clef
    KEYSIG_RUN_POSITION = "keysig_run_position"   # accidental positions, NO clef
    KEYSIG_MARKER = "keysig_marker"          # detector keySharp/keyFlat
    #: ⚠️ Which candidate CLEF the measured accidental run fits.
    #:
    #: This is the clef implication test that needs NO identity (ideal-reader
    #: Part 4.6). The run's POSITIONS are clef-free geometry; the SLOT TABLE is
    #: chosen by the clef -- so a run that fits treble's slots and not bass's
    #: is evidence about the CLEF. The evidence that it discriminates is the
    #: documented bug: three flats fitted against a GUESSED clef came back as
    #: TWO SHARPS. A fit that changes that much with the clef is a sensor for
    #: it. Vacuous where no accidentals were found, and a 0-accidental key fits
    #: every clef -- so it covers different staves from the range test.
    KEYSIG_CLEF_FIT = "keysig_clef_fit"
    #: ⚠️ The TEMPLATE reader's answer to the same question, and it is a
    #: SEPARATE quantity rather than more rows under `KEYSIG_CLEF_FIT` for two
    #: reasons, only one of which is tidiness.
    #:
    #: The load-bearing one: `adjudicate_clef` reads `KEYSIG_CLEF_FIT` and
    #: raises one `Term` per row, so filing a second reader's fits there would
    #: silently double the weight of this evidence in the CLEF contest — a
    #: reading change leaking into a decision it was never measured against.
    #: Two readers on one crop are also not two independent signals in the
    #: sense `Evidence.independent` means.
    #:
    #: The second: the two readers fail in opposite directions and this repo
    #: has paid to know it. `key_signature_locator` loses accidentals to
    #: broken ink and under-counts; `key_signature_template` can match
    #: spurious ink and OVER-count, which is why `key_signature_template`
    #: refuses to infer a slot at all. Reported apart, a consumer can express
    #: the measured precedence; pooled, it cannot.
    KEYSIG_TEMPLATE_FIT = "keysig_template_fit"
    METER_GLYPH = "meter_glyph"              # timeSig digits / C / cut-C
    METER_TEMPLATE = "meter_template"        # the template reader's score
    #: The SAME template reader, aimed at a mid-staff BAR HEAD rather than at
    #: the header window — a printed meter CHANGE.
    #:
    #: ⚠️⚠️ A SEPARATE QUANTITY, AND THAT IS THE WHOLE POINT. `adjudicate_meter`
    #: takes every `Q.METER_TEMPLATE` row as a vote on the system's OPENING, so
    #: filing a mid-staff reading there would make a change at bar 9 argue
    #: about what bar 1 prints. The precedent is `Q.KEYSIG_TEMPLATE_FIT`, which
    #: is separate from `Q.KEYSIG_CLEF_FIT` for exactly the same reason:
    #: pooling two readings of two different questions moves the decision that
    #: reads the pool.
    #:
    #: ⚠️ The BAR is in `detail["cell"]`, filed on the STAFF subject, which is
    #: how `Q.METER_GLYPH` already carries it — a mid-staff reading whose bar
    #: is unknown is not a change, it is noise.
    METER_TEMPLATE_AT_BAR = "meter_template_at_bar"
    #: ROADMAP 2.29. A SECOND, INDEPENDENT reader of the header window
    #: `Q.METER_TEMPLATE` reads — Tesseract OCR on the numerator/denominator
    #: halves separately, rather than an NCC template match on the stack —
    #: see `tools.omr.meter_digit_ocr`'s own docstring for why the two fail
    #: independently rather than being two names for one signal. Filed on
    #: the STAFF subject, same as `Q.METER_TEMPLATE`, for the same reason:
    #: this states the system's OPENING, never a change.
    METER_OCR = "meter_ocr"
    #: The SAME OCR reader, aimed at a mid-staff BAR HEAD — a printed meter
    #: CHANGE, including one whose digits the detector boxed as noteheads
    #: (ROADMAP 2.12l's `is_a_meter_digit` witness) and which therefore has
    #: no `Q.METER_GLYPH`/`Q.METER_TEMPLATE_AT_BAR` reading to agree or
    #: disagree with at all. ⚠️ A SEPARATE QUANTITY from `Q.METER_OCR` for
    #: the same reason `Q.METER_TEMPLATE_AT_BAR` is separate from
    #: `Q.METER_TEMPLATE`: pooling the opening and a change would make a
    #: change at bar 9 argue about what bar 1 prints. The bar is in
    #: `detail["cell"]`, filed on the CELL subject (the window is a
    #: per-bar fact, unlike the header window which is per-staff).
    METER_OCR_AT_BAR = "meter_ocr_at_bar"
    #: ROADMAP 2.528 (flag `OMR_METER_CUT_SIGN`, default ON). What the INK shows through the `C` a staff's header window holds: the
    #: plain-`C` match's score and place and the share of its height inked down its centre (a cut-time sign is a `C` with a stroke
    #: through it), filed on the STAFF subject whether or not the match cleared `Q.METER_TEMPLATE`'s floor. ⚠️ A SEPARATE QUANTITY,
    #: NOT A ROW OF `Q.METER_TEMPLATE`: `adjudicate_meter` takes every template row as a vote on the system's reading, and a staff
    #: whose match missed the floor must not vote there -- it is read only by the one rule that asks whether the system's staves
    #: show ONE sign at ONE place. Value `"cut"` (stroke through it) or `"plain"` (no stroke); detail `score`, `fill`, `x_page`,
    #: `space_page_px`, `cleared` (the template reader read it), `best_is_c` (a `C` beats every digit meter here).
    METER_CUT_SIGN = "meter_cut_sign"

    # ── text (measurements) ─────────────────────────────────────────────────
    MARGIN_LABEL = "margin_label"            # the STRING, before the lexicon
    DIRECTION_WORD = "direction_word"        # an OCRed word inside a system
    TEXT_LAYER = "text_layer"                # the PDF's own text, if any
    #: ROADMAP 2.13. The small numeral an engraver prints above a SYSTEM's
    #: first bar -- the OCRed STRING, filed on `Kind.SYSTEM`, before it is
    #: read as an integer. Reused for BOTH stages, the same way
    #: `Q.MOVEMENT_SPANS` is: GATHER files the raw OCR text as an
    #: Observation, and `adjudicate_printed_bar_number` files the parsed
    #: integer (or an abstention) as a Verdict under this same name. A
    #: rehearsal LETTER is not this quantity -- see the adjudicator's own
    #: `not_numeric` reason.
    PRINTED_BAR_NUMBER = "printed_bar_number"
    #: ROADMAP 2.85. A 1st/2nd-ending (volta) bracket above a SYSTEM's top
    #: staff: one row per bracket, value `{x0, x1, y, thickness, left_hook,
    #: right_hook}` in page px / staff spaces (`volta_bracket.find_brackets`,
    #: CV -- the detector has no volta class). GATHER only.
    VOLTA_BRACKET = "volta_bracket"
    #: ROADMAP 2.85. The OCRed STRING inside a bracket's left hook ("1.",
    #: "2."), one row per bracket per reader, `detail["bracket"]` naming the
    #: `VOLTA_BRACKET` row's index. Read AFTER the bracket (it reads its rows).
    VOLTA_NUMERAL = "volta_numeral"
    #: ROADMAP 2.85. Two repeat dots beside a barline on ONE staff, filed on
    #: the SYSTEM with `detail{staff, cell, edge}` -- `edge="end"` is the dots
    #: LEFT of a cell's right barline (`:||`), `"start"` RIGHT of its left one
    #: (`||:`). CV (`repeat_dots.find_pair`): the detector's `repeatDot` class
    #: missed all 28 dots of Brahms p10's repeat.
    REPEAT_DOTS = "repeat_dots"
    #: ROADMAP 2.85. VERDICT: which bars of a system are a 1st and a 2nd
    #: ending (`adjudicate_endings`). EXPORT numbers the 2nd ending with the
    #: 1st ending's bar numbers, the print's way (Sean, 2026-10-11).
    ENDINGS = "endings"
    #: ROADMAP 2.85. VERDICT: which barlines of a system are repeats, and which
    #: way (`adjudicate_repeat_barlines`, voted across the system's staves).
    REPEAT_BARLINE = "repeat_barline"
    #: ROADMAP 2.380 (flag `OMR_KEY_CHANGE_MIDLINE`, ON since 2026-12-02). ONE staff's group of key-shaped marks at the opening of a bar after the
    #: line's first, filed on the SYSTEM with `detail{staff, cell, ...}` (`key_change.read_group`): naturals, kind, count, the clefs whose
    #: fixed order it fits. A measurement; decides nothing.
    KEY_CHANGE_GROUP = "key_change_group"
    #: ROADMAP 2.380. VERDICT (`adjudicate_key_change`, per system): the bars at which the key changes inside the line and, per staff,
    #: the key from there (read / guessed / unread / none_printed).
    KEY_CHANGE = "key_change"

    # ── external facts (measurements, but not from THIS raster) ─────────────
    ROSTER_ENTRY = "roster_entry"            # the catalog's instrumentation
    DOSSIER_FACT = "dossier_fact"            # the work's own meter/clef/key
    #: SCANNED or ENGRAVED, MEASURED off the PDF's own container.
    #:
    #: ⚠️ IT WAS A GHOST FOR MONTHS -- declared here and in the `CLAIM` table
    #: below, produced by nothing and read by nothing, which `reach --check`
    #: reported every run. `OMR_WEIGHT_ROUTING` has classified every document
    #: since 2026-09-03 and the staged path never wrote the answer down;
    #: `gather_input_domain` (2026-09-22) is the producer, and
    #: `adjudicate_key_signature` the first consumer.
    #:
    #: ⚠️⚠️ IT IS A **SEPARATE QUANTITY FROM `DOCUMENT_IDENTITY`** AND THE
    #: MEASUREMENT IS WHY, NOT THE TAXONOMY. The catalog answers by BASENAME
    #: out of the committed score library, and the engraved fixture the
    #: key-signature failure is measured on is a RENDER -- a build product
    #: under `benchmarks/`, in no catalog -- so `gather_document_identity`
    #: ABSTAINS `not_in_catalog` on it while this reader answers `engraved`
    #: (raster coverage 0.000, 1188-1655 drawings, 3 pages of 3). Filed as a
    #: FIELD of that row it would have a reach of ZERO on the one input where
    #: the rule it conditions is proven.
    #:
    #: ⚠️ IT IS A SECOND WITNESS TO the catalog's `image_type`, NOT A
    #: CORRECTION OF IT, and the two are kept apart for the reason `Q.INK`
    #: keeps `ink_detector_coverage` as an attribute: a disagreement is a fact
    #: worth having. Measured over all 289 committed editions they do not in
    #: fact disagree ANYWHERE the label exists -- 272/272 `Normal Scan`
    #: measure scanned, 7/7 `Typeset` measure engraved -- and what the
    #: measurement adds is the 10 editions carrying NO label, split 7 / 3. So
    #: the label's failing is ABSENCE, not error, and the library really is
    #: almost all scans because it is almost all IMSLP.
    INPUT_DOMAIN = "input_domain"            # scan vs engraved (weights, keys)

    #: ROADMAP 4.2. Which PAGE/SYSTEM ranges belong to which MOVEMENT of a
    #: whole work, human-supplied (the CLI's `--movements`, or eventually a
    #: confirmed fact sheet field) -- admissible for the same reason
    #: `DOSSIER_FACT` is: it does not come off THIS raster and does not fall
    #: silent when the raster is bad.
    #:
    #: ⚠️⚠️ FILED ON THE DOCUMENT, NEVER A NEW `Kind`. Inserting a level
    #: between `DOCUMENT` and `PAGE` would change every subject id this repo
    #: has ever saved a record under; a movement is a MEMBERSHIP fact over
    #: the EXISTING page/system space instead (`tools.omr.staged.movements`),
    #: and a record with none of these rows reads exactly as it did before
    #: this quantity existed -- the single-movement default.
    #:
    #: Value: a tuple of spans, each `{"number", "first_page",
    #: "first_system", "last_page", "last_system"}` -- see
    #: `tools.omr.staged.movements.parse_movement_spec`.
    MOVEMENT_SPANS = "movement_spans"

    # ── verdicts ────────────────────────────────────────────────────────────
    SYSTEM_MEMBERSHIP = "system_membership"  # which staves are one system
    STAFF_GROUP = "staff_group"              # which staves are one FAMILY
    GROUP_SYMBOL = "group_symbol"            # brace | bracket | none
    MEASURE_PARTITION = "measure_partition"  # where the bars are
    CLEF = "clef"
    KEY_SIGNATURE = "key_signature"
    #: The CONCERT keys the staves of ONE system read, with their support.
    #:
    #: ⚠️ IT IS NOT A VOTE AND IT IS NOT THE SYSTEM'S ANSWER. A key change is
    #: printed at one bar on EVERY staff of a system (conventions `[C24]`), so
    #: a staff whose concert key stands alone on its own system is a MISREADING
    #: of that staff -- and that is a check which can FAIL, not a majority
    #: entitled to overwrite the minority. The verdict is therefore NARROWED by
    #: construction: it carries every concert value its staves read and how
    #: many read it, and `adjudicate_key_signature` abstains a staff whose
    #: value has no peer. Nothing here writes a key onto any staff.
    #:
    #: ⚠️ ITS SUPPORT COUNTS ONLY THE STAVES THAT CAN SPEAK IN CONCERT PITCH:
    #: an instrument whose transposition the LABEL did not state is excluded
    #: (the lexicon's default is a convention, not a reading -- see
    #: `key_consensus.resolve_label`), and so is one that prints no key
    #: signature at all (`key_consensus.NO_SIGNATURE_CONVENTION`), whose zero
    #: would otherwise stand as a disagreement with the whole page.
    SYSTEM_KEY = "system_key"
    #: The key each PART holds, over the runs of systems it holds it for.
    #:
    #: ⚠️ THE PART, NOT THE SYSTEM, AND THE TWO ANSWER DIFFERENT QUESTIONS.
    #: `Q.SYSTEM_KEY` asks whether one system's staves agree with EACH OTHER
    #: and can only see one header's worth of ink; this asks whether ONE
    #: PART's own systems agree with each other, which is the redundancy
    #: `[C25 + L38]` names -- *a part has many independent readings of one
    #: fact, which a cross-system vote can reconcile*. Measured 2026-09-23:
    #: the system check leaves the Litolff file opening 6 of 12 parts right
    #: because a part took its key from its FIRST system and that system
    #: under-counts on a merging plate.
    #:
    #: ⚠️ ITS VALUES ARE **WRITTEN** FIFTHS AND NEED NO TRANSPOSITION, because
    #: a part is ONE instrument with ONE transposition: normalising to concert
    #: pitch inside a part is a no-op that would cost every staff whose margin
    #: label is not printed on its system. Transposition returns at the only
    #: place it bites -- a key CHANGE, where `[C24]` says the BAR is shared and
    #: the VALUE is not, so the corroboration is on the DELTA.
    #:
    #: ⚠️ IT DECIDES NO STAFF. Like `Q.SYSTEM_KEY` it publishes what the
    #: record holds; `adjudicate_key_signature` abstains a staff that
    #: disagrees with it and INFER fills the abstention, labelled.
    PART_KEY = "part_key"
    METER = "meter"
    DURATION = "duration"                    # ⚠️ a VERDICT, not a measurement
    #: Which glyphs of a bar sound TOGETHER — one event, N noteheads.
    #: ⚠️ A VERDICT, and the distinction matters: the x POSITION is a
    #: measurement (`GLYPH_BOX` carries it), but "these are simultaneous" is
    #: an interpretation of those positions under a tolerance.
    EVENT = "event"
    #: ⚠️ Which events of DIFFERENT STAVES sound at the same instant — the
    #: column through a system. `Q.EVENT` is the same question one scope down
    #: and stops at the staff (`Kind.CELL`); a conductor's page is many staves
    #: reading one stretch of time, so a column is the only place the record
    #: holds REDUNDANT evidence about the same moment.
    #:
    #: ⚠️⚠️ AND THE ALIGNMENT IS ONLY PARTLY INFORMATION — the rest is DENSITY.
    #: Measured through this decision on 51 real bars (Brahms 1 / Breitkopf,
    #: 3,006 events) against a CIRCULAR-SHIFT null that keeps every
    #: within-staff interval and destroys only the phase: the page needs
    #: **1,483 columns where the null needs 2,409** (1.62x) and leaves 744
    #: events standing alone against 1,706 (2.29x). But the corroboration
    #: RATE rises with density while the information falls — sparse bars
    #: 0.437 vs 0.212 (2.06x), dense bars 0.530 vs 0.348 (1.52x) — so the
    #: verdict carries `events_per_space` on every bar: a consumer reading
    #: corroboration without it cannot tell evidence from crowding.
    #:
    #: ⚠️ DO NOT READ THE RESIDUAL AS EVIDENCE. It does not separate (0.0734
    #: real vs 0.0704 null) and cannot: a column is BUILT to lie within the
    #: tolerance. An earlier draft of this docstring said it separated at
    #: every density — that figure came from the nearest-neighbour probe,
    #: which measures an unbounded quantity, and was carried across
    #: definitions. It is a diagnostic only, and a good one: a residual of
    #: exactly 0.0 is what exposed the glyph-ordinal collision bug.
    ONSET_COLUMN = "onset_column"
    #: ROADMAP 2.4c -- a BAR (cell) holds ink no detection explains, sized
    #: like a notehead, at a column another staff of the system corroborates
    #: (`Q.ONSET_COLUMN`). A MARK, never a note: the value is a bare
    #: True/False and carries no pitch, no duration, no class -- only which
    #: `Q.INK` component(s) triggered it. `export.py` holds the whole bar
    #: out, the same mechanism roadmap 2.8 built for a bar whose durations do
    #: not sum to the meter, so "we cannot vouch for this bar" is said one
    #: way. See `adjudicators/unread_mark.py`.
    UNREAD_MARK = "unread_mark"
    GLYPH_OWNER = "glyph_owner"
    ARC_OWNER = "arc_owner"
    ARC_KIND = "arc_kind"                    # tie | slur
    #: ROADMAP 3.2b -- WHICH two noteheads one tie arc joins, filed on the
    #: ARC: `{"start": glyph key, "stop": glyph key}`. Decided only where
    #: exactly one flanking pair sits at ONE staff position; NARROWED where
    #: several do; abstained otherwise (never the legacy nearest-in-x
    #: fall-through). EXPORT writes `<tie>`/`<tied>` from this and nothing
    #: else, so the record and the file cannot pair a tie two ways. It names
    #: a LINK, never a chain: a chain is the links' union, counted by the
    #: exporter over a part. See `adjudicators/ownership.adjudicate_tie_pair`
    #: and `benchmarks/omr-tie-pairing-2026-09/FINDINGS.md` §3.2b.
    TIE_PAIR = "tie_pair"
    #: Which way a notehead's STEM points -- up | down.
    #:
    #: ⚠️ IT BELONGS TO THE STEM AND IS FILED ON THE NOTEHEAD, which is not a
    #: contradiction but the paid-for lesson. `transcribe._stem_direction`
    #: takes ALL the noteheads on one stem at once, because a double stop is
    #: two heads on one physical stem: comparing each head's centre against
    #: the stem's midpoint hands the two members of one chord OPPOSITE
    #: directions for any interval wider than the stem is long, which reads
    #: as divisi and splits the chord into two voices. Measured on Brahms's
    #: Viola, where `C4/C5` came out as `C4` then `C5` at the end of the bar.
    #: The consumers want it per notehead, so it is decided per notehead from
    #: the whole group hanging on the stem.
    #:
    #: ⚠️ `Q.STEM` carries the stem's BOX and says NOTHING about which way it
    #: points -- which is why `gather_coverage.q_covering` is deliberately not
    #: a substring test, and why this is a separate name rather than a detail
    #: field on that row.
    STEM_DIRECTION = "stem_direction"
    #: ⚠️⚠️ ROADMAP 2.78 -- WHICH STEM A NOTEHEAD BOX STANDS ON, FILED ONCE.
    #: Until this verdict NOTHING on the record said "these heads share a
    #: stem": ADJUDICATE re-derived a bare box overlap with `Q.STEM` privately
    #: in `rhythm._stems_on`, `notehead_precision._stem_rows_on` and
    #: `gather._stacked_boxes_overlap`; `Q.EVENT` is an x-cluster (12 of 90 and
    #: 6 of 93 stem groups were split across events, 74 of 154 and 98 of 185
    #: multi-head events stood on no shared stem); and EXPORT mode-votes a
    #: chord's duration. `value` is the canonical `Q.STEM` row id (the tallest
    #: of a set of rows that are the same physical stem), so every head of a
    #: chord carries the SAME string. DECIDED where one stem touches the box (or
    #: one of several is FLUSH with a side of it, CLAUDE.md §10), NARROWED
    #: between stems that are equally plausible, ABSTAINED where none touches.
    #: ⚠️ It is filed for every notehead box, refused or kept: whether the box is
    #: a head is `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD`'s question, which stem it touches
    #: is geometry. See `adjudicators/stem_value.py`.
    HEAD_STEM = "head_stem"
    #: ROADMAP 2.87 (`OMR_STEM_FINDER=head_contact`), Sean 2026-10-11: *"All stems
    #: should be connected to a notehead"* -- used *"to verify later in the
    #: stages"*, so GATHER keeps every stroke and this ADJUDICATE verdict asks.
    #: Filed on the CELL (a `Q.STEM` row has no subject of its own). `value` is the
    #: list of `Q.STEM` row ids that touch NO detected notehead box in the cell;
    #: `detail["meets"]` the ids that do. ABSTAINED where the cell has no notehead
    #: box at all (heads unread: nothing is refused). Read by the consumers that do
    #: not start from a notehead (the beam-joins-N-stems tests, the rest-has-a-stem
    #: refusal) through `stem_value.stems_touching_no_head`. See `stem_value.py`.
    STEM_HEAD_CONTACT = "stem_head_contact"
    #: ⚠️⚠️ ROADMAP 2.78 -- THE WRITTEN VALUE OF THE STEM A NOTEHEAD STANDS ON,
    #: AS IT APPLIES TO THAT HEAD (Sean, DECISIONS 2026-10-09: *"no exceptions"*,
    #: and on the 14 blind tiles of `out/print/2.78-review/`: the value belongs to
    #: the STEM; read it from the stem's own evidence -- beams and flags at its
    #: tip, the hollow heads, the dots -- and a head that disagrees takes it).
    #: `value` is `{beats, written, dots, beam_levels, head_fill, stem}`;
    #: NARROWED where the stem's own evidence cannot say (a hollow head under a
    #: beam certain at the tip, two dot counts, levels unread), ABSTAINED where
    #: no member is read. This DECISION never overturns a head's own
    #: `Q.DURATION` and never refuses a box; EVALUATE's `share_stem_value` is the
    #: consumer that restates a head's duration to a DECIDED stem value (a
    #: NARROWED one fires nothing), before any meter rule runs.
    STEM_VALUE = "stem_value"
    #: Whether a glyph the DETECTOR called a notehead is in fact the ink of a
    #: WHOLE REST -- `True`, `False`, or an abstention where it cannot be told.
    #:
    #: ⚠️ IT EXISTS BECAUSE SEAN READ THE FILE AGAINST THE PRINT AND SAID SO
    #: (2026-09-11): *"in bars where it should be just whole note rest in two
    #: four. It's showing an actual quarter note, not a quarter note rest."*
    #: A pitched note standing where the page prints silence is the worst
    #: SHAPE of error this pipeline makes -- a missing note leaves a visible
    #: gap, an invented one has to be hunted down and deleted -- and that
    #: asymmetry, not the count, is why it is a decision rather than a
    #: tolerated misread. The count is small: 25 of 2,347 noteheads on the
    #: four pages measured.
    #:
    #: ⚠️⚠️ IT IS NOT THE WHOLE OF SEAN'S OBSERVATION AND MUST NOT BE QUOTED
    #: AS IF IT WERE. Of the 26 bars whose entire exported content is one
    #: lone quarter in a 2/4 bar, **5 are this fault and 18 are REAL NOTES**
    #: whose bar-mates were never detected -- a reading shortfall wearing the
    #: costume of an invented note -- with 3 more spurious heads on slur and
    #: stem ink. A rule that emptied all 26 bars would delete real music.
    #:
    #: ⚠️ TWO WITNESSES, AND NEITHER IS ADMISSIBLE ALONE. This is the
    #: structure `_drop_unladdered_noteheads` already states for the same
    #: family of problem, and here it is measured rather than asserted:
    #:   * SHAPE alone fires on 148 of 2,347 noteheads. Most are not whole
    #:     rests -- bled heads, beam residue, letters of the word *cresc.* --
    #:     so shape alone would delete real music.
    #:   * POSITION alone fires on 310 and is nearly uninformative: the band a
    #:     whole rest hangs in is where C5 and D5 live in treble, i.e. where
    #:     ordinary music is.
    #:   * Together they fire on 25, and all 25 were cropped and looked at
    #:     against the print. All 25 are whole rests.
    #:
    #: ⚠️ POSITION IS ESTABLISHED TWO WAYS AND THE SECOND ONE MATTERS. A whole
    #: rest HANGS UNDER THE FOURTH STAFF LINE FROM THE BOTTOM whatever the
    #: clef, key or music -- the engraver has no freedom about it -- so its
    #: centre sits at one staff step. But that step is measured against the
    #: staff's RECORDED lines, and on a warped scan those are up to a step out
    #: (the document's own correctly-read whole rests spread over steps
    #: 2.5-5.9). So a NEIGHBOURING BAR of the same staff holding a detected
    #: `restWhole` at nearly the same height counts too: a tacet part prints
    #: one in EVERY bar, and a shared registration error cancels between two
    #: rows of one staff. It caught `P1 m85`, which the absolute slot missed.
    #:
    #: ⚠️ THE NEIGHBOUR WITNESS IS NOT INDEPENDENT OF THE DETECTOR, only of
    #: THIS GLYPH. That is weaker than CLAUDE.md's *"a second witness must not
    #: come off the same raster"* and it is the strongest thing available
    #: here; it is stated rather than dressed up.
    #:
    #: ⚠️ THE VALUE IS NOT A RECLASSIFICATION. A `True` verdict stops the
    #: exporter writing a NOTE there and is counted; nothing manufactures a
    #: `Q.REST` row, because what ink is on the page is a GATHER fact and this
    #: is an ADJUDICATE decision. The bar then falls to the exporter's padded
    #: measure rest, which says *we read nothing in this bar* -- weaker than
    #: *we read silence*, and true.
    #:
    #: ⚠️ A LOWER BOUND ON THE FAULT, NOT A MEASUREMENT OF IT. Scored against
    #: the document's own correctly-read whole rests these cuts re-describe
    #: only the middle of that population, so a phantom note whose rest is
    #: shaped unlike the median is not caught here.
    NOTEHEAD_IS_A_WHOLE_REST = "notehead_is_a_whole_rest"
    #: ROADMAP 2.52 (Sean/DECISIONS 2026-10-01: *"If a bar has no notes it
    #: should expect to find a whole note rest and look in the middle of the
    #: bar first. If it finds it then the bar is complete."*). A bar with
    #: NO notehead- or rest-class detection box at all -- not a box refused,
    #: a box never drawn -- is otherwise invisible to every other rest
    #: reading in this file, all of which start from a `Q.REST` or
    #: `Q.NOTEHEAD_CLASS` box the detector already filed. This quantity is
    #: GATHER's own targeted ink search of such a bar for a whole-rest
    #: SHAPED, whole-rest POSITIONED blob the detector never boxed: a filled
    #: rectangle hanging directly under the staff's 4th line (2nd from the
    #: top), centred in the bar, found in the bar's own MIDDLE third first
    #: and the rest of the bar's interior second.
    #:
    #: ⚠️ A SEARCH RESULT, NOT A VERDICT. GATHER decides nothing (CLAUDE.md
    #: Sec.4a): this quantity states only whether the shape-and-position test
    #: found a match, where, and by which witness (`middle`/`widened`).
    #: `adjudicate_empty_bar_whole_rest` is the ADJUDICATE decision that
    #: reads it.
    EMPTY_BAR_REST_SEARCH = "empty_bar_rest_search"
    #: ADJUDICATE's own decision over `Q.EMPTY_BAR_REST_SEARCH`
    #: (`adjudicate_empty_bar_whole_rest`): does a found match mean this
    #: BAR is a whole-bar rest? A separate quantity from the GATHER row
    #: it reads, deliberately -- `Q.EMPTY_BAR_REST_SEARCH` is this
    #: raster's own shape-and-position test result (an IDENTIFICATION, can
    #: be wrong about what the ink is); this is the WEIGHING of that
    #: result against CLAUDE.md §2 rule 8 (a miss is never "no rest here",
    #: only "not found"), the same INTERPRETATION claim `Q.UNREAD_MARK` and
    #: `Q.NOTEHEAD_IS_A_WHOLE_REST` make one stage over.
    EMPTY_BAR_WHOLE_REST = "empty_bar_whole_rest"
    #: ⚠️ ROADMAP 2.80b -- IS THIS NARROW "NOTEHEAD" AN EIGHTH REST? ADJUDICATE's
    #: weighing of `Q.NARROW_BOX_SHAPE` on a box already refused `too_narrow`.
    #: `True` only where the ink's own shape (an eighth rest's blob and tail:
    #: about 1.2 x 2.2 spaces, hung on the middle of the staff) says so and no
    #: standing glyph already owns it; `False` where it is a definite
    #: something else; abstains where the shape cannot tell. EVALUATE's
    #: `size_reinstated_rest` gives it its length; EXPORT writes it as a rest.
    NOTEHEAD_IS_AN_EIGHTH_REST = "notehead_is_an_eighth_rest"

    #: ⚠️⚠️ ROADMAP 2.99 -- A CLUSTER OF INK THE DETECTOR NEVER BOXED THAT IS THE
    #: SIZE OF A REST (an eighth or a quarter). Filed on a glyph subject at an
    #: ordinal past every other reader's (`gather._UNBOXED_REST_GLYPH_BASE`), one
    #: row per cluster of staff-sized pieces joined across the hair of gap
    #: staff-line erasure leaves in a rest. `value` is the cluster's height in
    #: staff spaces; the row measures its width, its staff step (the cell's own
    #: local lines), how much of it standing detections cover and which, the
    #: share of its height one pixel column fills (a flat/sharp has a stem; a
    #: rest has none), and the nearest notehead to its right. It NAMES NOTHING
    #: and consults NO BAR (CLAUDE.md §10: two witnesses off one raster fall
    #: silent together, and a bar sum is the one built from the same reading).
    UNBOXED_REST_SHAPE = "unboxed_rest_shape"

    #: ⚠️ ROADMAP 2.99 -- IS THIS UNBOXED INK A REST, AND WHICH? ADJUDICATE's
    #: weighing of `Q.UNBOXED_REST_SHAPE`: `"eighth"` or `"quarter"` only where
    #: the ink's own shape and place on the staff say so and nothing else claims
    #: it (no standing box over it, no stem-like stroke, no head beside it that
    #: it could be the accidental of); `False` where it is decisively something
    #: else; abstains where the shape cannot tell. EVALUATE's
    #: `size_unboxed_rest` gives it its length; EXPORT writes it as a rest.
    UNBOXED_INK_IS_A_REST = "unboxed_ink_is_a_rest"

    #: ⚠️ ROADMAP 2.145 (flag `OMR_HEAD_INK_IS_A_REST`, default ON) -- IS THE INK A
    #: NOTEHEAD BOX STANDS ON A REST? On the `Q.UNBOXED_REST_SHAPE` cluster's subject
    #: (so EXPORT writes the rest at the ink's own box): `"eighth"` / `"quarter"` only
    #: where ADJUDICATE refused the covering head box `is_a_rest_shape` (no stem
    #: touches it; its ink reads, by 2.99's windows, as a rest). EVALUATE's
    #: `size_head_ink_rest` gives it its length; EXPORT writes it as a rest.
    HEAD_INK_IS_A_REST = "head_ink_is_a_rest"

    #: ⚠️ ROADMAP 2.175 (flag `OMR_UNISON_TWO_NOTES`, default ON) -- A HEAD WITH A STEM EACH WAY IS TWO NOTES. On a
    #: notehead `Q.HEAD_STEM` ruled `unison_two_voices`: the value of EACH voice read off its OWN stem (up stem at the
    #: right, down stem at the left), `{"voices": {"up": {...}, "down": {...}}}`, each `{beats, written, dots,
    #: beam_levels, source}` with `source` `flag` / `beam` / `none_seen` / `open_head`. DECIDED only when both voices'
    #: values are read; otherwise abstains with the reason and each voice's reading. `adjudicate_event` then makes
    #: ONE event per voice; EXPORT writes the head twice.
    UNISON_VOICES = "unison_voices"
    #: Is this ink the detector CALLED a notehead actually something else --
    #: a crop-boundary sliver, a barline, a whole rest, a printed letter, a
    #: staff-line gap?
    #:
    #: ⚠️ ROADMAP 2.4a. Ports the legacy path's two notehead-precision
    #: filters (`transcribe._drop_clipped_notehead_fragments`,
    #: `transcribe._drop_unladdered_noteheads`, neither ever called from
    #: `tools/omr/staged/` -- verified 2026-09-22, `git log --all -S` on both
    #: names under `staged/` returns nothing) as an ADJUDICATE refusal
    #: instead of a GATHER drop, plus a third rule measured but never shipped
    #: anywhere: a `noteheadBlack*` box under 1.0 staff spaces wide, which
    #: costs 0 of 103 print-confirmed noteheads on two publishers and catches
    #: 39 of 46 print-confirmed non-noteheads
    #: (`benchmarks/omr-notehead-width-2026-09/FINDINGS.md`).
    #:
    #: ⚠️ THE RECORD KEEPS THE ROW. This is ADJUDICATE saying what the ink
    #: MEANS, not GATHER deciding what existed -- the same boundary
    #: `Q.NOTEHEAD_IS_A_WHOLE_REST` draws. `export._place_notes` refuses to
    #: write a `<note>` for a `True` verdict and counts the refusal under
    #: `not_a_notehead:<reason>`; nothing reclassifies the glyph.
    #:
    #: ⚠️ THREE REASONS, EACH A SEPARATE MEASURED RULE, cf. `NOT_ESTABLISHED`
    #: on the reach of each in the adjudicator's own docstring:
    #: `clipped_fragment` (an edge-touching sliver under 0.6 staff spaces
    #: tall), `too_narrow` (a `noteheadBlack*` box under 1.0 staff spaces
    #: wide), `unladdered` (a low-confidence notehead outside the staff band
    #: with not one ledger rung joining it). A glyph none of the three
    #: condemns decides `False`, reason `notehead` -- not an abstention,
    #: because geometry was available and was tested.
    NOTEHEAD_IS_NOT_A_NOTEHEAD = "notehead_is_not_a_notehead"

    # ── THE SAME QUESTION, ONCE PER GATHERED FAMILY (roadmap 3.4g) ─────────
    #
    # ⚠️⚠️ SEVEN QUANTITIES AND NOT ONE, AND "ONE QUANTITY, ONE OWNER" IS WHY.
    # `adjudicate.decision` refuses a second adjudicator on one quantity, so a
    # single `Q.GLYPH_IS_NOT_ITS_CLASS` would have to be decided by one body
    # over seven families whose evidence has nothing in common -- a ledger
    # line is refused by STAFF GEOMETRY, an arc by nothing anybody has
    # measured -- and `reasons` is a CLOSED VOCABULARY PER DECISION, so the
    # merged decision's vocabulary would be the union and no consumer could
    # tell which family a reason belonged to. Seven quantities keep the
    # accounting per family, which is what `export.coverage` counts in.
    #
    # ⚠️⚠️ WHY THEY EXIST AT ALL, MEASURED: Sean's first stage-review pass
    # (ROADMAP 3.4, 2026-09-23) marked 23 boxes as *nothing* and **18 of them
    # reached no stage** -- `ledgerLine` x11, `arpeggiato` x3,
    # `accidentalFlat` x2, `accidentalNatural`, `restQuarter` -- because
    # `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` was the pipeline's ONLY "is this really
    # one" question and it is asked of noteheads alone. A human witness that
    # reaches nothing is a reader whose reading was filed and dropped, which
    # is the ABSENT/DECLINED collapse this record exists to prevent, happening
    # to the person.
    #
    # ⚠️ REFUSED, NEVER DELETED, exactly as the notehead one: the
    # `Q.GLYPH_BOX` row stays where it is and a consumer declines to USE it,
    # counted under a named reason. And a glyph no rule condemns decides
    # `False` with the family's own name as the reason -- *we looked and found
    # nothing wrong with it* is not *we could not tell*.
    #
    # ⚠️ `human_other_staff` IS A REFUSAL ON **THIS** STAFF AND NOTHING MORE.
    # Sean, 2026-09-23, on his own `own_box` marks: *"'belongs to violin' were
    # about the fact that they belonged to a different staff"* -- the point was
    # NOT THIS STAFF and naming the neighbour was incidental. So
    # `owner:other` refuses the glyph here and relocates nothing; CLAUDE.md
    # §10, a resolved contest DROPS the loser. A NAMED owner still goes to
    # `Q.GLYPH_OWNER` as before.

    #: A `ledgerLine` box that is not a ledger line. ROADMAP 3.4g, the first
    #: family, because 11 of the 18 were this one.
    #:
    #: ⚠️ THE CONVENTION IS SEAN'S, 2026-09-23 (`docs/DECISIONS.md`): what the
    #: detector boxed as `ledgerLine` and he marked as nothing was *"often a
    #: staff line, a bar line or extra ink"*; a LEDGER LINE stands OUTSIDE the
    #: staff, at a whole number of spaces beyond the top or bottom line, short
    #: and horizontal. Reasons: `human_not_a_symbol`, `human_other_staff`,
    #: `on_a_staff_line`, `tall_not_a_rung`, and `not_at_a_rung_step` MEASURED
    #: AND HELD BACK -- see `adjudicators/family_precision.py` for all three
    #: measurements and for which one ships.
    LEDGER_IS_NOT_A_LEDGER = "ledger_is_not_a_ledger"

    #: An `accidental*` box that is not an accidental. HUMAN WITNESS ONLY: no
    #: geometric convention for *this ink is not an accidental* has been
    #: stated or measured, and none is invented. ⚠️ Since roadmap 2.7 landed
    #: (2026-09-27) the glyph has a reading of its own
    #: (`Q.ACCIDENTAL_STAFF_POSITION` -> `Q.ACCIDENTAL_OWNER`), and a refusal
    #: here is READ by `adjudicate_accidental_owner`: a refused glyph owns no
    #: head (`refused_not_an_accidental`).
    ACCIDENTAL_IS_NOT_AN_ACCIDENTAL = "accidental_is_not_an_accidental"

    #: A `rest*` box that is not a rest. ⚠️ A DIFFERENT QUESTION FROM
    #: `Q.NOTEHEAD_IS_A_WHOLE_REST`, which asks whether a NOTEHEAD is really a
    #: rest; this asks whether ink the detector called a rest is a symbol at
    #: all. HUMAN WITNESS ONLY -- the rest's SLOT geometry is lane 2.12b-cal's
    #: and a second copy of it here would be the rival reader this project
    #: keeps paying for.
    REST_IS_NOT_A_REST = "rest_is_not_a_rest"

    #: An `arpeggiato` box that is not an arpeggiato. HUMAN WITNESS ONLY.
    #: ⚠️ `arpeggiato` REACHES NOTHING TODAY -- `gather_coverage.FAMILY_TO_Q`
    #: maps the family to `None` and no exporter writes one -- so this
    #: refusal's only consumer is the EXPORT census, and that is stated rather
    #: than dressed up: what it buys is that a human's *nothing* on one lands
    #: on the record as a verdict instead of on no stage at all.
    ARPEGGIATO_IS_NOT_AN_ARPEGGIATO = "arpeggiato_is_not_an_arpeggiato"

    #: A `slur`/`tie` box that is not an arc. HUMAN WITNESS ONLY. ⚠️ NOT a
    #: second opinion on `Q.ARC_KIND`: *slur or tie* and *a symbol or not* are
    #: different questions and only the second is asked here.
    ARC_IS_NOT_AN_ARC = "arc_is_not_an_arc"

    #: A `dynamic*` LETTER box that is not a dynamic letter. HUMAN WITNESS
    #: ONLY. Its consumer is `adjudicate_dynamic`, which must not spell a
    #: refused letter into a word.
    DYNAMIC_IS_NOT_A_DYNAMIC = "dynamic_is_not_a_dynamic"

    #: An `artic*` box that is not an articulation mark. HUMAN WITNESS ONLY.
    ARTICULATION_IS_NOT_AN_ARTICULATION = "articulation_is_not_an_articulation"

    # ── ROADMAP 3.4g-4 -- the three families 3.4g's first pass did not cover
    #
    # ⚠️ Sean's own second and third stage-review passes (page 12 Clarinet,
    # page 2 Viola) found the remainder: *"the flag and key-marker families
    # have no refusal yet (3.4g covered seven families; flags/keys/tuplets are
    # the remainder)"* (ROADMAP, 09-23/24 session). Each is HUMAN WITNESS ONLY,
    # on the same pattern as the seven above, and each now has a consumer that
    # did not exist for the first seven's `arpeggiato`: a refused box must not
    # reach the READING it would otherwise feed.

    #: A `flag*` box that is not a flag. HUMAN WITNESS ONLY. Its consumer is
    #: `rhythm._attached_flags`: a refused flag must not hand a duration its
    #: hook count -- exactly the way `Q.DYNAMIC_IS_NOT_A_DYNAMIC` stops a
    #: refused letter reaching `adjudicate_dynamic`.
    FLAG_IS_NOT_A_FLAG = "flag_is_not_a_flag"

    #: A `keySharp`/`keyFlat`/`keyNatural` box -- the header's OWN key-
    #: signature glyphs, never an in-bar accidental (`gather.
    #: _KEY_SIGNATURE_PREFIX`) -- that is not a key-signature marker. HUMAN
    #: WITNESS ONLY.
    #:
    #: ⚠️ `Q.KEYSIG_MARKER` NAMES NO GLYPH OF ITS OWN: `gather.
    #: _gather_keysig_markers` files it on the STAFF, one row per detection,
    #: carrying the detection's canonical `x`/`y_center` and its
    #: `detector_class` rather than a glyph subject. So this decision's
    #: SUBJECTS are the `key*` `Q.GLYPH_BOX` rows the marker rows are built
    #: from, and its consumer -- `header._staff_reading`'s marker-run intake
    #: -- rejoins a marker to its glyph by frame, class and point, the same
    #: join `ownership._keysig_marker_row` already makes in the opposite
    #: direction. A refused marker must not count toward the run
    #: `_marker_run` reads a key from, or toward `_marker_ink`'s count of what
    #: the detector saw.
    KEYSIG_MARKER_IS_NOT_A_MARKER = "keysig_marker_is_not_a_marker"

    #: A `tuplet*` or `fingering3` box (`gather._TUPLET_CLASSES` -- the two
    #: families `gather_coverage.FAMILY_TO_Q` maps to `Q.TUPLET_MARKER`) that
    #: is not a tuplet numeral or bracket. HUMAN WITNESS ONLY. Its consumer is
    #: `rhythm.adjudicate_tuplet`, which must not read a 3:2 ratio off a
    #: marker Sean struck out.
    TUPLET_MARKER_IS_NOT_A_MARKER = "tuplet_marker_is_not_a_marker"

    # ── THE HUMAN AS A READER (roadmap 3.4, the stage review) ──────────────
    #
    # ⚠️⚠️ A CORRECTION IS A WITNESS, NEVER AN EDIT. Sean, 2026-09-23:
    # *"corrections as witnesses -- I mainly want this information so that we
    # can then use it to determine how to refine the build, rules and
    # decisions -- structurally."* So a human who looks at the page and says
    # *that box is not a notehead* files a ROW, the stages re-decide over it,
    # and what they do with it is measured. Nothing here mutates a machine
    # row and nothing here overwrites a verdict.

    #: A human looked at a box the detector drew and said what it IS, or what
    #: it is NOT. ROADMAP 3.4; Sean, 2026-09-23: *"I need to be able to select
    #: a box and re-label it ... and to label boxes as nothing or belongs to
    #: another staff etc."*
    #:
    #: Value: ONE WORD, or one word and a colon and its argument. The
    #: vocabulary and its consumers are DERIVED, never re-listed --
    #: `review/human_evidence.HUMAN_BOX_LABELS` is the one table and
    #: `review/human_evidence.human_says` is the one parser:
    #:
    #:   `not_a_symbol`            this ink is not a symbol at all
    #:   `is_a:<canonical class>`  it is a symbol of THIS class instead
    #:   `owner:<staff subject>`   it belongs to that staff, not this one
    #:   `duplicate_of:<glyph>`    one piece of ink, already boxed there
    #:   `confirmed:<class>`       the human agrees with the detector's class
    #:                             (reaches no decision by design; it lands in
    #:                             the notehead refusal's `basis` with `used`
    #:                             empty and in the feedback file — 3.4d)
    #:   `redrawn`                 the box is in the wrong PLACE (a different
    #:                             claim, and today it reaches no consumer;
    #:                             `review/feedback.py` reports that rather
    #:                             than hiding it)
    #:
    #: ⚠️ *He could not tell* is NOT a value here. It is an ABSTENTION on this
    #: quantity, reason `ABSTAIN.HUMAN_UNSURE` -- because a reader who
    #: declined and a reader who answered are exactly what `State.DECLINED`
    #: and `State.READ` keep apart, and spelling "unsure" as a value would
    #: hand every consumer a word it has to remember not to act on.
    #:
    #: ⚠️ FILED ON THE GLYPH SUBJECT THE DETECTOR ALREADY OWNS, so the
    #: machine's own `Q.GLYPH_BOX` row stays exactly where it was and the two
    #: readings sit side by side. A human deleting a box is EVIDENCE ABOUT
    #: that box, not the absence of it -- the same distinction
    #: `Q.NOTEHEAD_IS_NOT_A_NOTEHEAD` draws between refusing to write a glyph
    #: and deleting it in GATHER.
    HUMAN_BOX_VERDICT = "human_box_verdict"

    #: A human read a VERDICT -- its value, its reason, the rows it used --
    #: and said `agree` or `disagree`. `detail.verdict_id` names which.
    #:
    #: ⚠️⚠️ PRODUCER ONLY, AND THAT IS THE DESIGN RATHER THAN AN OMISSION. A
    #: stance is filed AGAINST a verdict and never applied to it: if a stage
    #: read this, a human's agreement would become a term in the decision it
    #: is supposed to be judging, which is the one thing roadmap 3.4 forbids
    #: (*"a disagreement with a verdict is filed against the verdict id, never
    #: applied"*). Its consumer is `review/feedback.py`, a reporting
    #: instrument, and `reach.KNOWN_GAPS` carries the reason.
    #:
    #: ⚠️ FILED ON THE VERDICT'S OWN SUBJECT, not on a subject of its own,
    #: because that is where a later reader will look for it -- and the
    #: verdict id in `detail` is what makes it unambiguous when one subject
    #: carries several verdicts.
    HUMAN_VERDICT_STANCE = "human_verdict_stance"
    #: A bar's 1-2 VOICE STREAMS, as a partition of its glyphs.
    #:
    #: ⚠️ MUSICXML PAIRS `<slur>` WITHIN A `<voice>`, so this is not a
    #: presentation detail: an arc whose ends land in different streams is
    #: UNPAIRED at both, which makes the file invalid rather than merely
    #: wrong. `export._paired_spans` takes a `voice_of` map for exactly that
    #: test, and the staged exporter passed it an EMPTY dict -- so the rule
    #: was present, inert, and indistinguishable from a rule that had been
    #: applied and found nothing.
    #:
    #: ⚠️ A REST IS IN BOTH STREAMS, and that is the engraving's convention
    #: rather than a modelling choice: each voice needs its own bar to sum, so
    #: `<rest>` is written once per voice with its own `<voice>` tag. It makes
    #: this a COVER of the bar's glyphs and not a partition of them, which is
    #: why the exporter's note-accounting control has to count the duplicate.
    VOICES = "voices"
    TUPLET_RATIO = "tuplet_ratio"
    ARTICULATION_OWNER = "articulation_owner"
    #: Whether a small filled dot LENGTHENS its note (an augmentation dot) or
    #: marks it SHORT (a staccato) -- ROADMAP 2.12c, DECISIONS 2026-09-23
    #: "SHAPE FROM THE CLASS, ROLE FROM THE GEOMETRY".
    #:
    #: ⚠️ THE CLASS IS A GUESS AND THIS IS THE ANSWER. `gather_rhythm_marks`
    #: files `Q.AUG_DOT` for BOTH `augmentationDot` and `articStaccato*`
    #: boxes now (`detail.detector_role` carries which), because the two
    #: classes name one shape -- a small filled dot -- and only its POSITION
    #: relative to a notehead says which role it plays. This is the decision
    #: that reads that position: `"augmentation"` when `adjudicate_duration`'s
    #: own asymmetric window (right of the head, level with it) admits it,
    #: `"staccato"` when it sits centred over a head and well clear of it in
    #: y. Neither window fitting is an ABSTENTION, never a default -- CLAUDE.md
    #: rule 8, "a fallback never converts cannot-tell into an answer".
    #:
    #: ⚠️ VALUE IS THE ROLE STRING; THE OWNING GLYPH TRAVELS IN THE DETAIL for
    #: the `"staccato"` case only (`detail["owner"]`), exactly as
    #: `Q.ARTICULATION_OWNER`'s kind rides in its own detail. The
    #: `"augmentation"` case names no owner here: `adjudicate_duration`'s
    #: `_attached_dots` still does that reciprocal assignment itself (a
    #: double stop's two heads cannot both claim one dot), so recomputing an
    #: owner here would be a second, possibly divergent, spelling of the same
    #: fact.
    DOT_ROLE = "dot_role"
    #: Which NOTEHEAD a PRINTED accidental glyph alters (C21, L32).
    #:
    #: ⚠️ THE VALUE IS THE NOTEHEAD'S SUBJECT KEY AND THE ALTERATION TRAVELS
    #: IN THE DETAIL, exactly as `Q.ARTICULATION_OWNER` carries its kind: a
    #: consumer holding only the owner would have to re-read the glyph's class
    #: to know whether to write a sharp or a flat, which is the re-derivation
    #: this stage exists to remove.
    #:
    #: ⚠️⚠️ IT IS NOT `Q.ACCIDENTAL`, AND THE TWO ARE THE SAME CONFUSION THAT
    #: COST `e8cf5b26`. This names the GLYPH THE ENGRAVER DREW and its target.
    #: `Q.ACCIDENTAL` is what the note SOUNDS, which the key can supply with no
    #: glyph on the page at all. `<accidental>` is written only where this
    #: quantity DECIDED; `<alter>` is written from `Q.ACCIDENTAL` whatever its
    #: source. Emitting the second as the first drew a redundant flat on every
    #: note of a three-flat staff and left it sounding natural -- wrong in both
    #: directions at once.
    ACCIDENTAL_OWNER = "accidental_owner"
    #: Which EVENT -- notehead or rest -- a fermata hangs over.
    #:
    #: ⚠️ THE VALUE IS A GLYPH SUBJECT AND THE CONSUMER MUST HOIST IT. A
    #: fermata over a chord is ONE pause over the whole chord, so the exporter
    #: writes it on the chord's FIRST `<note>` (MusicXML's representative for a
    #: span) rather than on each member -- the opposite of
    #: `Q.ARTICULATION_OWNER`, where every member of a chord wears its own
    #: staccato. Naming one glyph and hoisting is how a per-glyph decision
    #: stays a per-glyph decision.
    FERMATA_OWNER = "fermata_owner"
    #: Which NOTEHEAD an ornament is printed against.
    #:
    #: ⚠️ A NOTEHEAD, NEVER A REST -- the one place this differs from
    #: `Q.FERMATA_OWNER`, which shares its shape. A trill is played ON a note;
    #: a pause hangs over whatever is sounding, most often a whole-bar rest.
    #: `_mxl_note` says the same thing from the other side: it refuses
    #: `<ornaments>` on a rest (`if not is_rest`) and emits `<fermata>`
    #: regardless.
    ORNAMENT_OWNER = "ornament_owner"
    WEDGE_ANCHOR = "wedge_anchor"
    #: ROADMAP 2.27d, Sean 2026-09-29 ("build anyway", pedal marks). Which
    #: STAFF a `keyboardPedalPed`/`keyboardPedalUp` glyph belongs to.
    #:
    #: ⚠️ THE VALUE IS THE **LOWER** STAFF OF A DECIDED BRACE PAIR, NEVER
    #: "whichever cell caught the ink" -- a pedal mark sits BELOW the whole
    #: grand staff, not between its two hands, so nearest-staff distance is
    #: structurally wrong here even before it is measured (`benchmarks/
    #: omr-owner-domain-2026-09/PLACEMENT-CONVENTIONS.md`, "Pedal marks").
    #: Off a decided brace this abstains (`no_brace`) rather than guessing a
    #: staff -- inert on every orchestral system, where no group's
    #: instrument family is ever keyboard/harp.
    #:
    #: ⚠️ EXPORT DOES NOT YET READ THIS. `gather_coverage.FAMILY_TO_Q["keyboard"]`
    #: is `None` and no `<pedal>` direction is written anywhere on this path
    #: (staged or legacy) -- this decision answers "whose is it", which is
    #: the ownership half CLAUDE.md rule 6 asks for; the MusicXML `<pedal>`
    #: emission is a separate, named export gap (`reach.KNOWN_GAPS`,
    #: FINDINGS SS2.27d) because no acceptance document is a keyboard part.
    PEDAL_OWNER = "pedal_owner"
    #: ROADMAP 2.27d, Sean 2026-09-29 (octave brackets occur "both above
    #: and below"). Which STAFF an `ottavaBracket` glyph shifts: the staff it
    #: sits ABOVE (8va) or BELOW (8vb) -- never the neighbour on the other
    #: side of that gap, because an ottava is drawn hugging the staff it
    #: shifts, not centred in the pad between two staves.
    #:
    #: ⚠️ VALUE IS `{"staff": <key>, "direction": "above"|"below"}`. The
    #: MusicXML side is the DIRECTION field, not a second guess: an `above`
    #: bracket is `<octave-shift type="down" size="8">` and a `below`
    #: bracket is `type="up"` -- MusicXML's own inversion (the `type`
    #: names the shift FROM the true pitch, not the printed line's side;
    #: `usermanuals.musicxml.com/MusicXML/Content/EL-MusicXML-octave-
    #: shift.htm`, 2026-09-29). Written pitch is untouched either way: an
    #: `<octave-shift>` is a `<direction>`, and `<pitch>` always states what
    #: is printed.
    #:
    #: ⚠️ EXPORT DOES NOT YET READ THIS. The bracket's SPAN (which bars it
    #: covers) and the `<octave-shift>` start/stop emission are a separate,
    #: named export gap (`reach.KNOWN_GAPS`, FINDINGS SS2.27d) -- this
    #: decision answers only "whose ink, which direction".
    OTTAVA_OWNER = "ottava_owner"
    DYNAMIC = "dynamic"                      # the spelled word
    #: ROADMAP 2.68 (Sean 2026-10-09: *"They will still need a single point to
    #: start or end - connected to a note"*; *"If it is on a note, it starts on
    #: the note. If it's between notes, it impacts the next one coming up"*).
    #: Filed per STAFF of a system, not per cell: for each dynamic mark the
    #: staff carries, the ONE note (or rest) it starts on -- the BAR is derived
    #: from that note, never from the padded cell that happened to detect the
    #: box. A list, one entry per mark, each carrying its own anchor or its own
    #: reason for none (`no_following_note_in_system`, `equally_plausible`).
    DYNAMIC_ANCHOR = "dynamic_anchor"
    DIRECTION = "direction"                  # the accepted direction text
    #: ROADMAP 2.68. Which direction word and which dynamic of ONE bar are ONE
    #: marking (`più f`, `p dolce`) -- filed per CELL by EVALUATE's
    #: `pair_word_and_dynamic`, a list of pairings (Sean 2026-10-08: same staff
    #: and bar, same line, nothing between, at most ~1.5 spaces apart; a
    #: dynamic two words could claim stays unpaired).
    MARKING = "marking"
    INSTRUMENT = "instrument"
    SLOT_INDEX = "slot_index"
    PART_PARTITION = "part_partition"
    #: ROADMAP 2.671 (switch `OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, default ON, landed 2026-12-26; nothing filed with the switch at 0): the pitch THIS staff's own printed
    #: name states ("in B", "(Es)", "in F") -- READ TEXT, the staff's last `Q.MARGIN_LABEL` row. Subject: the staff. DECIDED (value:
    #: `{"pitch", "letter", "alter", "register", "instrument", "spelled", "label"}`; `instrument` None for a crook printed alone) or
    #: ABSTAINED with the exit word (`prints_no_pitch`, `no_label_read`, `a_timpani_tuning_is_not_a_transposition`, `pitch_word_not_read`,
    #: `name_read_two_ways`, `pitch_printed_for_a_concert_instrument`). Decides no interval. Filed by
    #: `adjudicators.part_transposition.adjudicate_transposition_named`; read by `consequences.carry_part_transposition`.
    TRANSPOSITION_NAMED = "transposition_named"
    STAFF_ORDINAL = "staff_ordinal"
    SYSTEM_STAFF_COUNT = "system_staff_count"

    # ── evaluate-stage consequences ─────────────────────────────────────────
    PITCH = "pitch"                          # position + clef + key
    ACCIDENTAL = "accidental"                # respelled when the key settles
    PART_NAME = "part_name"
    #: ROADMAP 2.671 (switch `OMR_PART_TRANSPOSITION_FROM_ITS_NAME`, default ON, landed 2026-12-26; nothing filed with the switch at 0): the staff's TRANSPOSITION -- its own
    #: printed pitch, or the pitch last printed for its PART (its decided slot) on an earlier or the same system, with the interval from
    #: `part_transposition.INTERVALS` and Sean's key-signature check for a woodwind. Subject: the staff. DECIDED (value: `{"instrument",
    #: "pitch", "register", "diatonic", "chromatic", "octave_change", "source"}`; a concert-pitch instrument decides all zeros) or
    #: ABSTAINED with the reason (the row is held, the part has printed no pitch yet, name and key disagree, the octave left open by a horn "in C"/"in B" with no word and not closed by the range test ...) and the stored
    #: pitch in `detail`. Filed by `consequences.carry_part_transposition` (EVALUATE); written by EXPORT as `<transpose>` /
    #: `\\transposition`; `part_transposition.sounding_pitch` turns a written note into its sounding pitch with it.
    PART_TRANSPOSITION = "part_transposition"


# ─────────────────────────────────────────────────────────────────────────────
# WHAT KIND OF CLAIM DOES A QUANTITY'S VALUE MAKE?
#
# Sean, 2026-09-17: "yes every fact should carry what kind of claim."
#
# ⚠️⚠️ THE AXIS IS *WHAT WOULD MAKE THIS ROW WRONG*, and it is chosen that way
# because the one fault this field is known to have cost anything is a POOLING
# fault. `positional_store.PositionIndex` pooled a detector's
# `noteheadBlackOnLine` box with the INK BLOB that box merely overlaps and
# reported Litolff's notehead at mean height **3.646 staff spaces**; split on
# the claim, the same rows read `detector_class` **1.316 ± 0.133** and
# `overlaps` **6.872 ± 2.346**, and the two publishers then AGREE on all four
# shared classes. Nothing was re-measured -- the store had been recording the
# distinction all along and the index was not reading it.
#
# ⚠️⚠️ IT IS A SECOND AXIS, NOT A REFINEMENT OF `capture.UNSCORED`, AND THAT IS
# MEASURED RATHER THAN ASSERTED. `UNSCORED` partitions the SCORELESS quantities
# by what kind of scoreless FACT the value is (a unit, a page geometry, a
# staff-grid position). Neither table determines the other:
#
#   * `UNSCORED`'s `not_a_mark` holds `DOCUMENT_IDENTITY`, `ROSTER_ENTRY`,
#     `DOSSIER_FACT` and `CLEF_SEED` -- which come from a CATALOG or a DOSSIER
#     and cannot fall silent when the plate is bad -- BESIDE `MARGIN_LABEL` and
#     `DIRECTION_WORD`, which are OCR readings of this raster and fail exactly
#     when it degrades. That is the `source_kind` doctrine's own distinction,
#     pooled under one word.
#   * `MEASUREMENT` here spans four of `UNSCORED`'s seven words.
#
# So they are kept APART and made unable to CONTRADICT: `CLAIM_OF_UNSCORED`
# below states which claim kinds each `UNSCORED` word admits, and
# `capture.unaccounted()` fails on a violation. One rule, two tables, checked --
# never a fifth hand-written copy.
#
# ⚠️ A CLAIM KIND CONTRIBUTES; IT NEVER DECIDES (`A-INK-4`). Nothing here
# vetoes, gates or thresholds anything. It is a LABEL, so that a consumer that
# wants to weigh an identity claim differently from a coverage claim is able to
# see the difference at all -- which today it is not.
# ─────────────────────────────────────────────────────────────────────────────


class CLAIM(_Vocab):
    """What kind of claim a quantity's value makes -- i.e. what would make it
    wrong. Five words, each naming a distinct failure mode.

    ⚠️ The test for membership is the FAILURE MODE, never the stage that
    produced the value and never the reader. `READERS.DETECTOR` yields a CLASS
    (an argmax, scored) and a BOX (a ruler reading) on one row, so the reader
    cannot tell you which this is -- measured before this vocabulary was
    written, and it is why the declaration is keyed on the QUANTITY.
    """

    #: A ruler applied to THIS raster. A length, a coordinate, a box.
    #:
    #: ⚠️ It asserts NO identity, so it cannot be wrong about what the ink is
    #: -- only about where the ruler was laid (wrong frame, wrong grid, wrong
    #: unit). `score is None` follows from that rather than being a separate
    #: rule: a ruler reading is not a guess, and `Q.NOTEHEAD_STAFF_POSITION`
    #: has carried `score=None` for exactly this reason since it was written.
    MEASUREMENT = "measurement"

    #: THIS raster's ink named from a vocabulary -- an argmax, a template
    #: match, an OCR decode.
    #:
    #: ⚠️ It CAN be wrong about what the ink is, which is the whole of the
    #: difference from `COVERAGE`. It is also the claim that falls silent with
    #: the plate: an identification and a bar-sum arbitration of it are read
    #: off the same ink, which is CLAUDE.md's "the bars are not an independent
    #: umpire over a bad reading".
    IDENTIFICATION = "identification"

    #: One piece of ink OVERLAPS, ENCLOSES or is EXPLAINED BY another.
    #:
    #: ⚠️⚠️ EXPLICITLY NOT AN ASSERTION OF IDENTITY, and this is the word the
    #: measured fault crossed. `positional_store.Membership.kind`'s own
    #: docstring already said so -- "`overlaps` is `ink_explained_by`, which
    #: its own docstring says is coverage and NOT an assertion of identity" --
    #: and the index pooled it with `detector_class` anyway. A coverage claim
    #: is wrong only if the two things do not in fact overlap; it is NOT wrong
    #: when the name is wrong, because it never made the name its own.
    COVERAGE = "coverage"

    #: Asserted by a document that is NOT this raster -- a catalog, a dossier,
    #: the encoding a page was rendered from.
    #:
    #: ⚠️ It is wrong if the external document is wrong or was joined to the
    #: wrong subject, and it CANNOT be wrong because the plate is bad. That is
    #: exactly the property CLAUDE.md's `source_kind` doctrine turns on -- "if
    #: you want a second witness that does not fall silent exactly when it is
    #: needed, it must not come off the same raster" -- and it is why pooling
    #: these with OCR readings under one word loses the distinction the
    #: doctrine is made of. `Observation.derived_from` is the structural half
    #: of the same fact and stays exactly as it is.
    EXTERNAL = "external"

    #: The outcome of weighing other facts already on the record -- a fit, a
    #: vote, an adjudication, a consequence.
    #:
    #: ⚠️ Its ancestry is other rows, not the raster, so it is wrong if the
    #: weighing was wrong OR if anything under it was. It is the one kind
    #: whose error is inherited.
    INTERPRETATION = "interpretation"


#: ⚠️⚠️ EVERY MEMBER OF `Q` DECLARES ONE, and `claims_unaccounted()` fails when
#: a new quantity does not -- so a quantity cannot enter the vocabulary without
#: its author saying what sort of claim it makes. The table lives HERE, beside
#: `Q`, so it cannot drift from the thing it describes.
#:
#: ⚠️ A quantity declares the claim its VALUE makes, not every claim its
#: producer makes in passing. `Q.GLYPH_BOX`'s value is a class AND a box; the
#: class is what a consumer reads it for and what can be wrong about the ink,
#: so it is an IDENTIFICATION -- and its box being a ruler reading is precisely
#: why `Q.GLYPH_CONF` and the family POSITION facts are separate quantities at
#: all. That is `capture`'s own argument for why a position may not be a field
#: on the shape row, arriving here from the other side.
CLAIMS: "dict[str, str]" = {
    # ── page and cell geometry: rulers, all of them ────────────────────────
    "STAFF_LINES": CLAIM.MEASUREMENT,
    "STAFF_SPACING": CLAIM.MEASUREMENT,
    "CELL_STAFF_SPACE": CLAIM.MEASUREMENT,
    "CELL_BOX": CLAIM.MEASUREMENT,
    "CELL_POSITION_BASIS": CLAIM.MEASUREMENT,
    "STAFF_EXTENT": CLAIM.MEASUREMENT,
    "STAFF_SKEW": CLAIM.MEASUREMENT,
    "BARLINE_COLUMN": CLAIM.MEASUREMENT,
    #: ⚠️ A JUDGEMENT CALL, NAMED — a narrow scan at a system's shared left
    #: edge, filed MEASUREMENT because its value is *how much ink stands
    #: there*. `OMR_LEFT_EDGE_SPLIT` then reads it as evidence of a system
    #: break, which is the INTERPRETATION built ON it and not this row.
    "STAFF_ORDINAL": CLAIM.MEASUREMENT,
    "SYSTEM_STAFF_COUNT": CLAIM.MEASUREMENT,

    #: ⚠️ A JUDGEMENT CALL, NAMED — COVERAGE, not measurement, though both are
    #: counts and `UNSCORED` files them as page geometry.
    #: `gap_bridging_counts` is ink CROSSING a
    #: gap and `Q.SYSTEMIC_COLUMN` a column crossing EVERY gap. Both say that
    #: something spans something else and neither says what the something IS
    #: -- `OMR_BRACKET_COLUMNS` exists because that count was read as though
    #: it named brackets, and CLAUDE.md records that nothing detects a bracket
    #: at all.
    "GAP_BRIDGING": CLAIM.COVERAGE,
    "SYSTEMIC_COLUMN": CLAIM.COVERAGE,
    #: ⚠️ A JUDGEMENT CALL, NAMED — INTERPRETATION against `UNSCORED`'s
    #: `page_geometry`. It is the block index `_assign_groups` READ, i.e. the
    #: output of the grouping rule rather than a property of the page, and
    #: CLAUDE.md records that NOTHING DETECTS A BRACKET at all: family
    #: boundaries are INFERRED from where the interior barlines stop.
    "BRACKET_BLOCK": CLAIM.INTERPRETATION,

    # ── detection: the ink, and what we call it ────────────────────────────
    "GLYPH_BOX": CLAIM.IDENTIFICATION,
    "NOTEHEAD_CLASS": CLAIM.IDENTIFICATION,
    "SECOND_HOLLOW": CLAIM.IDENTIFICATION,
    "REST": CLAIM.IDENTIFICATION,
    "FLAG": CLAIM.IDENTIFICATION,
    "AUG_DOT": CLAIM.IDENTIFICATION,
    "TUPLET_MARKER": CLAIM.IDENTIFICATION,
    "ARC_BOX": CLAIM.IDENTIFICATION,
    "ARTICULATION_MARK": CLAIM.IDENTIFICATION,
    "FERMATA_MARK": CLAIM.IDENTIFICATION,
    "ORNAMENT_MARK": CLAIM.IDENTIFICATION,
    "DYNAMIC_LETTER": CLAIM.IDENTIFICATION,
    "WEDGE_BOX": CLAIM.IDENTIFICATION,
    "BEAM_STROKE": CLAIM.IDENTIFICATION,
    "CLEF_GLYPH": CLAIM.IDENTIFICATION,
    "CLEF_LOCATED": CLAIM.IDENTIFICATION,
    "KEYSIG_MARKER": CLAIM.IDENTIFICATION,
    "METER_GLYPH": CLAIM.IDENTIFICATION,
    #: ⚠️ A JUDGEMENT CALL, NAMED, for both template rows: an NCC match
    #: produces a SCORE, which reads like a fit, and `UNSCORED` files the
    #: key-signature template's fit as `derived_fit`. These are filed
    #: IDENTIFICATION because the VALUE is the meter the ink is read AS, and
    #: a template reading `9/4` where the plate prints `9/8` is wrong about
    #: ink — which is the scan-side blocker CLAUDE.md records at length. The
    #: score is how confident that naming is, not a second claim.
    "METER_TEMPLATE": CLAIM.IDENTIFICATION,
    "METER_TEMPLATE_AT_BAR": CLAIM.IDENTIFICATION,
    #: ROADMAP 2.29. Same reasoning as `METER_TEMPLATE` immediately above:
    #: the VALUE is the meter Tesseract read the ink AS, and the confidence
    #: pair is how sure that reading is, not a second claim.
    "METER_OCR": CLAIM.IDENTIFICATION,
    "METER_OCR_AT_BAR": CLAIM.IDENTIFICATION,
    #: ROADMAP 2.528: the VALUE is what the ink through a `C` shows (a stroke or none), the score and fill are how clearly.
    "METER_CUT_SIGN": CLAIM.IDENTIFICATION,
    #: ⚠️ A JUDGEMENT CALL, NAMED. A CV stem is scoreless and is a pair of
    #: endpoints, which reads like a ruler -- but the rung has already decided
    #: the run of ink IS a stem, and `_stem_joined` consumes it as one. It is
    #: filed with the thing it can be wrong about.
    "STEM": CLAIM.IDENTIFICATION,
    #: ⚠️ A MEASUREMENT WHERE `STEM` IS AN IDENTIFICATION, AND THE PAIR IS THE
    #: POINT. `Q.STEM` has already decided the run of ink IS a stem and
    #: `_stem_joined` consumes it as one; this row asserts no identity at all
    #: -- it is a box, an area, and a note of which filter fired. So it cannot
    #: be wrong about what the ink is, only about where the ruler was laid.
    #: `score is None` follows, as it does for `NOTEHEAD_STAFF_POSITION`.
    "VERTICAL_RUN": CLAIM.MEASUREMENT,
    #: ROADMAP 2.195: a measurement of ink, like `VERTICAL_RUN`; names nothing, so it cannot be wrong about what the ink is.
    "STROKE": CLAIM.MEASUREMENT,
    #: ROADMAP 2.198: which strokes lie inside a box -- a measurement of ink under the detector's box, naming nothing.
    "GLYPH_STROKES": CLAIM.MEASUREMENT,
    #: ROADMAP 2.240: two boxes stand on the same page ink -- wrong only if they do not in fact share that ink; it never names the mark.
    "PAGE_MARK": CLAIM.COVERAGE,
    #: ROADMAP 2.260a M1: the tilted line of a barline column -- a measurement of the page raster, naming no bar.
    "BARLINE_COLUMN_FIT": CLAIM.MEASUREMENT,
    #: ROADMAP 2.260a M2: a stroke of the page map -- a measurement of ink, like `STROKE`; names nothing.
    "PAGE_STROKE": CLAIM.MEASUREMENT,
    #: ROADMAP 2.260c M4a: a stroke's beam role / a stem tip's beam levels read off the page map -- measurements of ink, naming no note.
    "PAGE_BEAM": CLAIM.MEASUREMENT,
    "PAGE_BEAM_TIP": CLAIM.MEASUREMENT,
    #: ROADMAP 2.402: bands of beam ink and the beams each stem end carries, read off the page's ink -- measurements, naming no note.
    "PAGE_BEAM_INK": CLAIM.MEASUREMENT,
    #: ROADMAP 2.616: the page's own sizes by kind -- a measurement of the heads' ink, naming no note.
    "PAGE_SIZE": CLAIM.MEASUREMENT,
    "BEAM_INK_AT_STEM": CLAIM.MEASUREMENT,
    "PAGE_ARC": CLAIM.MEASUREMENT,
    "PAGE_ARC_BINDING": CLAIM.INTERPRETATION,
    #: ROADMAP 2.458: which note a tremolo slash belongs to -- a reading of meaning (the stem it crosses, the head that stem touches).
    "TREMOLO_BINDING": CLAIM.INTERPRETATION,
    #: ROADMAP 2.719: which note a staccato, accent or trill belongs to -- a reading of meaning (what stands over or under what).
    "NOTE_MARK_BINDING": CLAIM.INTERPRETATION,
    #: ROADMAP 2.672: the second tie of a held chord on one stem -- a reading of meaning (Sean's convention on a plain tie and a stem join).
    "HELD_CHORD_TIE": CLAIM.INTERPRETATION,
    "SIGN_BY_ITS_INK": CLAIM.INTERPRETATION,
    "SIGN_BEFORE_NOTE": CLAIM.INTERPRETATION,
    "SIGN_AT_NOTES_HEIGHT": CLAIM.INTERPRETATION,        # ROADMAP 2.751
    "SIGN_PRINTED_BY_ANOTHER_PART": CLAIM.INTERPRETATION,  # ROADMAP 2.762
    #: ROADMAP 2.306: which page stroke a head's stem is (engraving side) -- a reading of geometry; the value is decided later.
    "PAGE_STEM": CLAIM.MEASUREMENT,
    "PAGE_HEAD": CLAIM.MEASUREMENT,
    #: ROADMAP 2.240 step 2: which staff a page mark belongs to, read off its ledger lines / stem / the staff's own lines -- a reading of meaning.
    "PAGE_MARK_OWNER": CLAIM.INTERPRETATION,
    #: ROADMAP 2.240 step 2: the page-wide extent of one traced arc / CV wedge -- a measurement of ink, naming no notes.
    "PAGE_SPAN": CLAIM.MEASUREMENT,
    #: ⚠️⚠️ THE ONE QUANTITY WHOSE CLAIM DEPENDS ON ITS READER, and the only
    #: one in the vocabulary. `gather_margin_labels` resolves the rung at
    #: RUNTIME (`_RUNG_READER.get(rung, READERS.TEXT_LAYER)`), and the rungs
    #: do not make the same kind of claim: the PDF's own TEXT LAYER reads no
    #: ink at all, so it cannot be wrong because the plate is bad, while
    #: Surya, Tesseract and the paid Vision rung are OCR of this raster and
    #: fail exactly when it degrades. `MARGIN_LABEL` reading `Tr. Alt.` as a
    #: SINGER is the OCR half being wrong about ink; the text-layer half
    #: cannot make that mistake.
    #:
    #: ⚠️ Declaring one word for both would have to pick the WEAKER claim
    #: (IDENTIFICATION) to stay safe, which silently denies the free rung the
    #: standing `source_kind` doctrine gives it -- exactly the pooling this
    #: whole axis exists to stop, one layer down from the notehead height.
    #:
    #: ⚠️⚠️ IT WAS MISSED BY MEASUREMENT FIRST. A walk of `gather.py`'s AST
    #: reported only TWO reader-split quantities (`BEAM_STROKE`, `WEDGE_BOX`)
    #: and both split on SCORE rather than on claim -- so the first draft of
    #: this table retired the per-reader form as unnecessary. The walker sees
    #: LITERAL reader arguments and this site has none. **An AST measurement
    #: of a runtime-resolved value is a measurement of the AST.**
    "MARGIN_LABEL": {
        "text_layer": CLAIM.EXTERNAL,
        "surya": CLAIM.IDENTIFICATION,
        "tesseract": CLAIM.IDENTIFICATION,
        "vision": CLAIM.IDENTIFICATION,
    },
    #: ⚠️ Reader-split too (`READERS.TESSERACT` / `READERS.SURYA`, resolved at
    #: runtime) and NOT claim-split: both rungs are OCR of this raster, so one
    #: word is the honest answer rather than a simplification.
    "DIRECTION_WORD": CLAIM.IDENTIFICATION,
    #: ROADMAP 2.13. An OCR reading of a printed numeral, wrong exactly when
    #: Tesseract misreads the ink -- the same nature as `DIRECTION_WORD`, one
    #: reader, no claim split.
    "PRINTED_BAR_NUMBER": CLAIM.IDENTIFICATION,
    #: ROADMAP 2.85. A shape read off ink as "a bracket with a hook" and a
    #: numeral/dots read off ink: each is wrong exactly when the reader
    #: mistakes the ink -- identifications, like `PRINTED_BAR_NUMBER`.
    "VOLTA_BRACKET": CLAIM.IDENTIFICATION,
    "VOLTA_NUMERAL": CLAIM.IDENTIFICATION,
    "REPEAT_DOTS": CLAIM.IDENTIFICATION,
    #: ROADMAP 2.85. Weighings of the three rows above -- inherited error.
    "ENDINGS": CLAIM.INTERPRETATION,
    "REPEAT_BARLINE": CLAIM.INTERPRETATION,
    "KEY_CHANGE_GROUP": CLAIM.IDENTIFICATION,
    "KEY_CHANGE": CLAIM.INTERPRETATION,
    #: ⚠️ A JUDGEMENT CALL, NAMED.
    #: ⚠️ THE PDF'S OWN TEXT OBJECTS, not a reading of ink -- "the PDF's own
    #: text, if any", the FREE rung of the identity cascade. It reads no
    #: raster, so it does not degrade with the print, which is the property
    #: `CLAIM.EXTERNAL` names. Filed IDENTIFICATION in this table's first
    #: draft by its neighbours rather than by its source; corrected by
    #: reading the producer.
    "TEXT_LAYER": CLAIM.EXTERNAL,
    #: ⚠️ A JUDGEMENT CALL, NAMED — a SCORE, not a second claim about ink. It
    #: is the detector's own confidence in an identification, carried apart so
    #: a consumer can read it without reading the class, and its failure mode
    #: is that identification's. Filed with the claim it is a confidence IN
    #: rather than given a word of its own, because a claim kind is about what
    #: would make a row WRONG and this row is wrong exactly when the class is.
    "GLYPH_CONF": CLAIM.IDENTIFICATION,

    #: ⚠️ A JUDGEMENT CALL, NAMED, AND THE ONE THE QUANTITY GRAIN CANNOT HOLD.
    #: ⚠️⚠️ RAW INK IS NOT AN IDENTIFICATION AND THAT IS THE POINT OF THE
    #: LAYER. `Q.INK` is one connected piece of ink with a box and no name;
    #: Sean, 2026-09-17: "ink is ink. There is nothing that should be
    #: classified as unseen - only unclassified." Its detector coverage is an
    #: ATTRIBUTE that may be zero -- a COVERAGE claim riding on a MEASUREMENT
    #: row, which is the DETAIL-GRAIN limit `claims_unaccounted` records.
    "INK": CLAIM.MEASUREMENT,
    "CELL_INK_PIECES": CLAIM.MEASUREMENT,
    "NARROW_BOX_SHAPE": CLAIM.MEASUREMENT,
    "REST_INK_CONTACT": CLAIM.MEASUREMENT,
    "HEAD_OVAL": CLAIM.MEASUREMENT,
    #: ROADMAP 2.220: a head box trimmed to its own ink and the slit on it -- a measurement of ink, naming nothing.
    "HEAD_INK": CLAIM.MEASUREMENT,
    "CLAIMED_AREA": CLAIM.MEASUREMENT,
    "NOTEHEAD_IS_AN_EIGHTH_REST": CLAIM.INTERPRETATION,
    "UNBOXED_REST_SHAPE": CLAIM.MEASUREMENT,
    "UNBOXED_INK_IS_A_REST": CLAIM.INTERPRETATION,
    "HEAD_INK_IS_A_REST": CLAIM.INTERPRETATION,
    "UNISON_VOICES": CLAIM.INTERPRETATION,
    #: ROADMAP 2.52: a FIT, same reason `KEYSIG_CLEF_FIT`/`KEYSIG_TEMPLATE_
    #: FIT` are -- the shape-and-position test has already weighed this
    #: cell's own components against a template (whole-rest-shaped AND
    #: whole-rest-positioned), so the claim is INTERPRETATION, not a raw
    #: measurement of this raster alone.
    "EMPTY_BAR_REST_SEARCH": CLAIM.INTERPRETATION,
    #: ROADMAP 2.52: ADJUDICATE's weighing of `Q.EMPTY_BAR_REST_SEARCH`'s
    #: result -- an INTERPRETATION, same reason as `Q.UNREAD_MARK` and
    #: `Q.NOTEHEAD_IS_A_WHOLE_REST`.
    "EMPTY_BAR_WHOLE_REST": CLAIM.INTERPRETATION,
    #: ROADMAP 3.4g-3: an ink FRACTION under one ledger box -- a ruler
    #: reading off the erased raster, naming nothing.
    "LEDGER_INK_UNDER": CLAIM.MEASUREMENT,
    #: ROADMAP 2.60: curve-shaped ink coverage of an arc box, off the page
    #: raster with every staff line taken out -- a ruler reading.
    "ARC_INK_SHAPE": CLAIM.MEASUREMENT,
    "SYSTEM_ARC": CLAIM.MEASUREMENT,
    #: ROADMAP 2.18c: a windowed ink density test at a stem's tip, off the
    #: erased raster -- a ruler reading, same reason as `LEDGER_INK_UNDER`;
    #: it says whether flag-shaped ink stands there, never that a flag does.
    "STEM_TIP_INK": CLAIM.MEASUREMENT,
    #: ROADMAP 2.69 follow-up: a line-opening ruler on the erased raster,
    #: same reason as `STEM_TIP_INK` -- it says how much of a dot box is
    #: stroke, never that the box is or is not a dot.
    "DOT_STROKE_INK": CLAIM.MEASUREMENT,
    #: ROADMAP 2.131: height/width and thirds of one dot-class box's own ink
    #: -- a ruler, same reason as `DOT_STROKE_INK`.
    "MARK_SHAPE": CLAIM.MEASUREMENT,
    #: ROADMAP 2.74: thickness, straightness and end-stem rulers over one beam
    #: stroke's own ink -- same reason as `DOT_STROKE_INK`.
    "BEAM_STROKE_INK": CLAIM.MEASUREMENT,
    #: ROADMAP 2.140: a ruler over the ink beside one stem's tip -- same reason as `BEAM_STROKE_INK`.
    "BEAM_STEM_LEVELS": CLAIM.MEASUREMENT,
    #: ROADMAP 2.71: a tracked-stroke ruler over one stem's own ink -- same
    #: reason as `BEAM_STROKE_INK`.
    "STEM_SLASH": CLAIM.MEASUREMENT,
    #: ROADMAP 2.38: a windowed ink-continuity test between a stem's own tip
    #: and a candidate beam stroke, off the erased raster -- a ruler
    #: reading, same reason as `STEM_TIP_INK`; it says whether ink runs
    #: unbroken between the two, never that the stroke IS this note's beam.
    "BEAM_STEM_JOIN": CLAIM.MEASUREMENT,
    #: ROADMAP 2.23: an ink fraction inside a notehead's OWN detected box, on
    #: two rasters -- a ruler reading, same reason as `LEDGER_INK_UNDER`; it
    #: says whether dark pixels stand there, never that the head is filled.
    "NOTEHEAD_INK": CLAIM.MEASUREMENT,
    #: ROADMAP 2.39b: a matched-window search for where a regular head's own
    #: ink sits, bounded around the detector's centre -- a ruler reading,
    #: same reason as `NOTEHEAD_INK`; it says where the fill is highest,
    #: never that a head stands there.
    "NOTEHEAD_RECENTRE": CLAIM.MEASUREMENT,
    #: ROADMAP 2.42: a bounded 1/2/3-head ink fit over a stacked group's own
    #: standard-head-box template -- a ruler reading, same reason as
    #: `NOTEHEAD_RECENTRE`; it says how many fill peaks the ink supports and
    #: where, never that a head stands at any one of them (that is
    #: ADJUDICATE's `stacked_head_duplicate`, INTERPRETATION). ⚠️ Sean: its
    #: position component decides NOTHING about pitch -- see the quantity's
    #: own docstring above.
    "STACKED_HEAD_FIT": CLAIM.MEASUREMENT,

    #: ROADMAP 2.49: a ruler reading of each side's own ink fill, same
    #: reason as `STACKED_HEAD_FIT` -- it says what the ink shows, never
    #: that the box is a slash (that is ADJUDICATE's `tremolo_slash_
    #: crosses_stem`, INTERPRETATION).
    "NOTEHEAD_STEM_CROSS_INK": CLAIM.MEASUREMENT,
    #: ROADMAP 2.73: where the ink shows a head's two half-holes standing
    #: either side of a line, and the standard head box that centres there --
    #: a ruler reading, same reason as `NOTEHEAD_RECENTRE`; it says what the ink
    #: holds around a line, never that the head is a half note (that is the
    #: duration decision's, INTERPRETATION).
    "HEAD_LINE_CUT": CLAIM.MEASUREMENT,

    # ── relations between things already located ───────────────────────────
    #: ⚠️ A JUDGEMENT CALL, NAMED — MEASUREMENT and not COVERAGE, though
    #: `UNSCORED` files both this and `GLYPH_LADDER` as `relation`. A distance
    #: to each candidate staff is a ruler reading between two things already
    #: located; it asserts no overlap and no identity, which is why CLAUDE.md
    #: can say of it that "distance is nearly a coin flip" without that being
    #: a claim about what the glyph IS.
    "GLYPH_BAND_DISTANCE": CLAIM.MEASUREMENT,
    #: ⚠️ A JUDGEMENT CALL, NAMED — COVERAGE against the same `relation` word.
    #: Whether an unbroken run of ledger rungs JOINS a notehead to a staff. It
    #: names nothing; it says one thing reaches another.
    "GLYPH_LADDER": CLAIM.COVERAGE,
    #: ROADMAP 2.6d: a ruler reading of the erased raster at ONE step
    #: between a head and a candidate staff -- is there ink, shaped like a
    #: rung, at this y. It asserts no identity and no ownership, same as
    #: `LEDGER_INK_UNDER`; what would make it wrong is the ruler (the window,
    #: the thickness assumed) or the raster, never what the ink IS.
    "LEDGER_RUNG_INK": CLAIM.MEASUREMENT,
    "LEDGER_OWNER_DENSITY": CLAIM.MEASUREMENT,

    # ── the family POSITION facts: rulers on their own ink ─────────────────
    "NOTEHEAD_STAFF_POSITION": CLAIM.MEASUREMENT,
    "NOTEHEAD_STAFF_POSITION_INK": CLAIM.MEASUREMENT,
    "HEAD_PLACE_SECOND_LOOK": CLAIM.MEASUREMENT,
    "HOLLOW_HEAD_PICTURE_FINDS": CLAIM.MEASUREMENT,
    "SIGN_OWN_INK": CLAIM.INTERPRETATION,
    #: ROADMAP 2.653: which sign the ink before a note is -- an interpretation of the ink (a shape fit), not a ruler reading.
    "SIGN_BEFORE_NOTE_INK": CLAIM.INTERPRETATION,
    "SIGN_AT_NOTES_HEIGHT_INK": CLAIM.INTERPRETATION,    # ROADMAP 2.751: which sign's uprights fit is a reading of the ink, not a ruler's
    #: ROADMAP 2.687: a stem is an upright of the page's ink and the heads it touches are told by ink running on from its edge -- but which
    #: uprights are stems, what counts as a touch, and what hangs at the free end are readings of that ink, as the ink layer's kinds are.
    "NOTE_STEM": CLAIM.INTERPRETATION,
    "NOTE_STEM_AT": CLAIM.INTERPRETATION,
    "STEM_END_HEAD_LEDGER_INK": CLAIM.MEASUREMENT,
    "HALF_NOTE_HEADS_ALONG_STEM": CLAIM.MEASUREMENT,
    #: ROADMAP 2.685: the lines a stem crosses to each head and whether a line leaves the head at its middle or its edge -- the crossings
    #: found and the on-a-line call are interpretations of the ink, as the ledger count's are.
    "FAR_CHORD_STEM_WALK": CLAIM.INTERPRETATION,
    "SAME_PRINT": CLAIM.INTERPRETATION,                  # ROADMAP 2.752: "printed alike" is a reading of the ink against a cut-off
    #: ROADMAP 2.719: what kind of mark a small piece of ink is -- an interpretation of its shape and what stands round it.
    "NOTE_MARK": CLAIM.INTERPRETATION,
    #: ROADMAP 2.56: a position COUNTED OFF PRINTED LEDGERS -- the ledgers
    #: found, kept or refused, and the line-or-space call are all
    #: interpretations of the ink, so unlike the geometry row it is not a
    #: bare ruler reading.
    "FAR_HEAD_LEDGER_POSITION": CLAIM.INTERPRETATION,
    #: ROADMAP 2.635 (A): whether the head's own ink shows a short line through it -- the lines found, through or touching, are
    #: interpretations of the ink, as the ledger count's are.
    "OFF_STAFF_BY_OWN_INK": CLAIM.INTERPRETATION,
    #: ROADMAP 2.644: how many strokes of each letter, and whether an s, a dynamic's own ink shows -- an interpretation of the ink.
    "DYNAMIC_LETTERS_INK": CLAIM.INTERPRETATION,
    #: ROADMAP 2.665: which dynamic (or a word, or nothing readable) one place's ink shows, read once from the page -- an interpretation.
    "DYNAMIC_PAGE_READ": CLAIM.INTERPRETATION,
    #: ROADMAP 2.710: which dynamic or word an unread mark's own ink shows, by this score's own molds -- an interpretation of the ink (a shape fit).
    "LETTER_MOLD_FILL": CLAIM.INTERPRETATION,
    #: ROADMAP 2.694: a read dynamic standing in the gap between two staves, filed on the bar below -- where the mark's own ink stands.
    "DYNAMIC_LETTER_INK": CLAIM.INTERPRETATION,
    "DYNAMIC_IN_A_GAP": CLAIM.INTERPRETATION,
    #: ROADMAP 2.58b: a RELATION between boxes already drawn (their page
    #: overlap) -- a measurement of the boxes, not a reading of new ink.
    "MARK_GROUP": CLAIM.MEASUREMENT,
    #: ROADMAP 2.56: the weighing of the two position witnesses for a far head.
    "NOTEHEAD_POSITION": CLAIM.INTERPRETATION,
    "HALF_NOTE_HEAD_PLACE": CLAIM.INTERPRETATION,
    #: ROADMAP 2.56b: a ledger chain read toward each candidate staff -- the
    #: line the note rests on, the ledgers counted, the fit of the gaps are all
    #: interpretations of the ink.
    "FAR_HEAD_OWNER_LEDGER": CLAIM.INTERPRETATION,
    #: ROADMAP 2.58d: a run of vertical ink beside a contested head, off the
    #: page raster -- a ruler reading, same reason as `STEM_TIP_INK`.
    "HEAD_STEM_REACH": CLAIM.MEASUREMENT,
    #: ⚠️ A MEASUREMENT AND NOT AN IDENTIFICATION, though a class name is what
    #: chooses its anchor. What would make the row WRONG is the RULER -- a
    #: mis-measured line grid, or a box whose centre is not where the glyph
    #: sits -- which is the same failure `NOTEHEAD_STAFF_POSITION` has. That
    #: the glyph is a flat rather than a sharp is a separate claim and rides
    #: on `Q.GLYPH_BOX`, where the detector's own argmax already carries it.
    "ACCIDENTAL_STAFF_POSITION": CLAIM.MEASUREMENT,
    "DOT_STAFF_POSITION": CLAIM.MEASUREMENT,
    "REST_POSITION": CLAIM.MEASUREMENT,
    "ARC_POSITION": CLAIM.MEASUREMENT,
    "ARTICULATION_POSITION": CLAIM.MEASUREMENT,
    "FERMATA_POSITION": CLAIM.MEASUREMENT,
    "ORNAMENT_POSITION": CLAIM.MEASUREMENT,
    "TUPLET_MARKER_POSITION": CLAIM.MEASUREMENT,
    "METER_GLYPH_POSITION": CLAIM.MEASUREMENT,
    "CLEF_POSITION": CLAIM.MEASUREMENT,
    "KEYSIG_RUN_POSITION": CLAIM.MEASUREMENT,
    "DYNAMIC_BAND_POSITION": CLAIM.MEASUREMENT,
    "DYNAMIC_LETTER_NEIGHBOURS": CLAIM.MEASUREMENT,
    #: two ruler readings off the raster (a filled-disc width, an ink share);
    #: what they MEAN for the head is `notehead_is_not_a_notehead`'s.
    "NOTEHEAD_LETTER_INK": CLAIM.MEASUREMENT,
    #: a share of ink off the raster; what it MEANS for the head or rest is
    #: `notehead_is_not_a_notehead`'s and `rest_is_not_a_rest`'s.
    "LETTER_LOOK_COVER": CLAIM.MEASUREMENT,
    "DIRECTION_BAND_POSITION": CLAIM.MEASUREMENT,
    "WEDGE_BAND_POSITION": CLAIM.MEASUREMENT,

    # ── facts from a document that is not this raster ──────────────────────
    "DOCUMENT_IDENTITY": CLAIM.EXTERNAL,
    "ROSTER_ENTRY": CLAIM.EXTERNAL,
    "DOSSIER_FACT": CLAIM.EXTERNAL,
    "CLEF_SEED": CLAIM.EXTERNAL,
    #: ⚠️ A JUDGEMENT CALL, NAMED. `Q.INPUT_DOMAIN` is scanned-vs-engraved, and
    #: `input_domain._classify_page` reads the PDF's own object graph -- vector
    #: drawings against one full-page raster -- not the rendered pixels. It is
    #: a fact about the FILE, and like the other externals it does not degrade
    #: with the print.
    "INPUT_DOMAIN": CLAIM.EXTERNAL,
    #: ROADMAP 4.2. Human-typed (`--movements`), not read off the raster and
    #: not derived from any other row -- the same reason `DOSSIER_FACT` is
    #: EXTERNAL rather than INTERPRETATION.
    "MOVEMENT_SPANS": CLAIM.EXTERNAL,

    # ── fits, votes, adjudications and consequences ────────────────────────
    "KEYSIG_CLEF_FIT": CLAIM.INTERPRETATION,
    "KEYSIG_TEMPLATE_FIT": CLAIM.INTERPRETATION,
    "SYSTEM_MEMBERSHIP": CLAIM.INTERPRETATION,
    "STAFF_GROUP": CLAIM.INTERPRETATION,
    "MEASURE_PARTITION": CLAIM.INTERPRETATION,
    "GROUP_SYMBOL": CLAIM.INTERPRETATION,
    "CLEF": CLAIM.INTERPRETATION,
    "KEY_SIGNATURE": CLAIM.INTERPRETATION,
    "SYSTEM_KEY": CLAIM.INTERPRETATION,
    "PART_KEY": CLAIM.INTERPRETATION,
    "METER": CLAIM.INTERPRETATION,
    "DURATION": CLAIM.INTERPRETATION,
    "EVENT": CLAIM.INTERPRETATION,
    "ONSET_COLUMN": CLAIM.INTERPRETATION,
    "UNREAD_MARK": CLAIM.INTERPRETATION,
    "VOICES": CLAIM.INTERPRETATION,
    "STEM_DIRECTION": CLAIM.INTERPRETATION,
    # ROADMAP 2.78: which stem a head stands on (an overlap, and where two
    # stems touch one box the side rule picks) and the value that stem carries.
    "HEAD_STEM": CLAIM.INTERPRETATION,
    "STEM_HEAD_CONTACT": CLAIM.INTERPRETATION,
    "STROKE_OWNER": CLAIM.INTERPRETATION,
    "STEM_VALUE": CLAIM.INTERPRETATION,
    "TUPLET_RATIO": CLAIM.INTERPRETATION,
    "GLYPH_OWNER": CLAIM.INTERPRETATION,
    "NOTEHEAD_IS_A_WHOLE_REST": CLAIM.INTERPRETATION,
    "NOTEHEAD_IS_NOT_A_NOTEHEAD": CLAIM.INTERPRETATION,
    # ── roadmap 3.4g, the same claim once per gathered family ──────────────
    "LEDGER_IS_NOT_A_LEDGER": CLAIM.INTERPRETATION,
    "ACCIDENTAL_IS_NOT_AN_ACCIDENTAL": CLAIM.INTERPRETATION,
    "REST_IS_NOT_A_REST": CLAIM.INTERPRETATION,
    "ARPEGGIATO_IS_NOT_AN_ARPEGGIATO": CLAIM.INTERPRETATION,
    "ARC_IS_NOT_AN_ARC": CLAIM.INTERPRETATION,
    "DYNAMIC_IS_NOT_A_DYNAMIC": CLAIM.INTERPRETATION,
    "ARTICULATION_IS_NOT_AN_ARTICULATION": CLAIM.INTERPRETATION,
    # ── roadmap 3.4g-4, the three families 3.4g's first pass did not cover ─
    "FLAG_IS_NOT_A_FLAG": CLAIM.INTERPRETATION,
    "KEYSIG_MARKER_IS_NOT_A_MARKER": CLAIM.INTERPRETATION,
    "TUPLET_MARKER_IS_NOT_A_MARKER": CLAIM.INTERPRETATION,
    #: A human naming (or refusing a name for) THIS raster's ink. Wrong in
    #: exactly the way an OCR decode is wrong -- about what the ink is -- and
    #: not in the way a ruler is. That the reader is a person changes who to
    #: ask, never what kind of claim the value makes.
    "HUMAN_BOX_VERDICT": CLAIM.IDENTIFICATION,
    #: ⚠️ A JUDGEMENT CALL, NAMED. A stance's value is the outcome of a human
    #: weighing a verdict against the print, so its ancestry is other rows and
    #: it is wrong if the weighing was wrong OR if what was shown to the human
    #: was. That is INTERPRETATION's own definition; it is NOT an
    #: IDENTIFICATION, because `agree` names no ink.
    "HUMAN_VERDICT_STANCE": CLAIM.INTERPRETATION,
    "ARC_KIND": CLAIM.INTERPRETATION,
    "ARC_OWNER": CLAIM.INTERPRETATION,
    "TIE_PAIR": CLAIM.INTERPRETATION,
    "ARTICULATION_OWNER": CLAIM.INTERPRETATION,
    "DOT_ROLE": CLAIM.INTERPRETATION,
    "ACCIDENTAL_OWNER": CLAIM.INTERPRETATION,
    "FERMATA_OWNER": CLAIM.INTERPRETATION,
    "ORNAMENT_OWNER": CLAIM.INTERPRETATION,
    "WEDGE_ANCHOR": CLAIM.INTERPRETATION,
    "PEDAL_OWNER": CLAIM.INTERPRETATION,
    "OTTAVA_OWNER": CLAIM.INTERPRETATION,
    "DYNAMIC": CLAIM.INTERPRETATION,
    "DYNAMIC_ANCHOR": CLAIM.INTERPRETATION,
    #: ROADMAP 2.694: which gap dynamics over a bar are its top voice's -- a decision over the mark, the bar's voices and its notes.
    "DYNAMIC_GAP_OWNER": CLAIM.INTERPRETATION,
    "DIRECTION": CLAIM.INTERPRETATION,
    "MARKING": CLAIM.INTERPRETATION,
    "INSTRUMENT": CLAIM.INTERPRETATION,
    "SLOT_INDEX": CLAIM.INTERPRETATION,
    "PART_PARTITION": CLAIM.INTERPRETATION,
    "PITCH": CLAIM.INTERPRETATION,
    "ACCIDENTAL": CLAIM.INTERPRETATION,
    "PART_NAME": CLAIM.INTERPRETATION,
    #: ROADMAP 2.671: what pitch a printed name states, and the part's transposition -- readings of meaning (text, then convention).
    "TRANSPOSITION_NAMED": CLAIM.INTERPRETATION,
    "PART_TRANSPOSITION": CLAIM.INTERPRETATION,
}


#: ⚠️⚠️ THE RECONCILIATION WITH `capture.UNSCORED`, STATED AS A CONSTRAINT
#: RATHER THAN AS A FIFTH COPY OF THE RULE. Each `UNSCORED` word admits only
#: these claim kinds; `capture.unaccounted()` imports this and fails on a
#: violation, so the two tables can disagree about a quantity for exactly as
#: long as it takes a derived check to run.
#:
#: ⚠️ It is a CONSTRAINT and not a mapping, because the relation is genuinely
#: many-to-many: `not_a_mark` admits two claim kinds, and `MEASUREMENT` is
#: admitted by four `UNSCORED` words. Writing it as a function in either
#: direction would have forced a merge the evidence refuses.
CLAIM_OF_UNSCORED: "dict[str, tuple]" = {
    "staff_grid_position": (CLAIM.MEASUREMENT,),
    "page_geometry": (CLAIM.MEASUREMENT, CLAIM.COVERAGE,
                      CLAIM.INTERPRETATION),
    "unit": (CLAIM.MEASUREMENT,),
    "raw_ink": (CLAIM.MEASUREMENT, CLAIM.IDENTIFICATION),
    "relation": (CLAIM.MEASUREMENT, CLAIM.COVERAGE),
    "not_a_mark": (CLAIM.EXTERNAL, CLAIM.IDENTIFICATION),
    "derived_fit": (CLAIM.INTERPRETATION,),
}


#: value -> NAME, so `claim_of` takes either spelling and the two cannot
#: drift. Derived from `Q` itself; never hand-listed.
_QNAME: "dict[str, str]" = {
    v: k for k, v in vars(Q).items()
    if not k.startswith("_") and isinstance(v, str)}
_QNAME.update({k: k for k in list(_QNAME.values())})


def claim_of(quantity: str, reader: "str | None" = None) -> str:
    """The kind of claim `quantity`'s value makes.

    ⚠️ Raises on an undeclared quantity rather than returning a default. A
    fallback here would convert "nobody said" into a definite answer, which is
    the failure this repo has paid for at three levels in one day -- and the
    whole value of the field is that it cannot be wrong by omission.

    ⚠️⚠️ AND IT RAISES ON A READER-SPLIT QUANTITY ASKED WITHOUT A READER,
    rather than picking one. `Q.MARGIN_LABEL` is EXTERNAL off the PDF's text
    layer and IDENTIFICATION off an OCR rung; answering with either where the
    caller did not say would be this repo's own "a fallback must never convert
    cannot-tell into a definite answer", in the one place the whole field
    exists to prevent it.
    """
    try:
        declared = CLAIMS[_QNAME[quantity]]
    except KeyError:
        raise ValueError(
            f"{quantity!r} declares no claim kind. Add it to record.CLAIMS "
            f"beside Q -- say whether its value is a ruler reading, a naming "
            f"of ink, a statement of coverage, an external document's "
            f"assertion, or the outcome of weighing other facts.") from None
    if isinstance(declared, str):
        return declared
    if reader is None:
        raise ValueError(
            f"{quantity!r} makes a different kind of claim depending on which "
            f"reader produced the row ({'/'.join(sorted(set(declared.values())))}"
            f"), so it cannot be answered without one. Pass the row's reader.")
    try:
        return declared[reader]
    except KeyError:
        raise ValueError(
            f"{quantity!r} is reader-split and declares no claim for reader "
            f"{reader!r}. Add it to record.CLAIMS -- a reader missing from a "
            f"split declaration is a row nobody has said anything about."
        ) from None


def claims_of(quantity: str) -> "tuple":
    """Every claim kind `quantity` can make, over all its readers.

    For the cross-table constraint, which asks about a QUANTITY and has no
    row in hand.
    """
    declared = CLAIMS[_QNAME[quantity]]
    if isinstance(declared, str):
        return (declared,)
    return tuple(sorted(set(declared.values())))


def claims_unaccounted() -> "list[str]":
    """Every `Q` member with no declared claim kind, and every declaration
    that names no `Q` member.

    ⚠️ THE HARD TIER, AND IT IS AT ZERO WHEN THIS LANDS -- so it CAN be a
    gate, which `no_producer --check` notoriously cannot. There is
    deliberately NO gap list beside this one: a claim kind costs one word, so
    an "accounted" tier here could only ever record that somebody declined to
    think.

    ⚠️ The entries that genuinely need a REASON are the DISAGREEMENTS between
    this table and `capture.UNSCORED`, and they live on `capture.KNOWN_GAPS`
    with the rest -- one gap machinery, not a second one, so closing an entry
    removes it and the existing stale-entry test enforces the removal. The
    JUDGEMENT CALLS inside this table are marked at their own entries above
    with `⚠️ A JUDGEMENT CALL, NAMED`, because a judgement is a decision with
    a reason and not a gap waiting to close.
    """
    qs = {k for k, v in vars(Q).items()
          if not k.startswith("_") and isinstance(v, str)}
    out = [f"Q.{q} declares no claim kind" for q in sorted(qs - set(CLAIMS))]
    out += [f"CLAIMS names {q!r}, which is not a member of Q"
            for q in sorted(set(CLAIMS) - qs)]
    for q, c in sorted(CLAIMS.items()):
        # ⚠️ A reader-split declaration is checked PER READER. A dict whose
        # values are fine but which is empty, or which maps a reader to a
        # non-word, would otherwise walk past the same guard the plain form
        # gets.
        words = [c] if isinstance(c, str) else list(c.values())
        if not words:
            out.append(f"CLAIMS[{q!r}] is a reader-split declaration naming "
                       f"no reader at all")
        for w in words:
            if w not in CLAIM.all():
                out.append(f"CLAIMS[{q!r}] is {w!r}, which is not a CLAIM "
                           f"word")
        if isinstance(c, dict) and len(set(c.values())) == 1:
            out.append(
                f"CLAIMS[{q!r}] is split by reader and every reader makes the "
                f"SAME claim -- say it once, or the split implies a "
                f"distinction the pipeline does not have")
    return out


class READERS(_Vocab):
    """Who produced a row. Named, because two rows from the same reader on
    the same crop are ONE signal (see `adjudicate.Evidence.independent`)."""

    DETECTOR = "detector"                    # the production YOLO weights
    DETECTOR_HEADER = "detector_header"      # the same weights on a header crop
    SPECIALIST = "specialist"                # OMR_CLEF_WEIGHTS
    CV_LOCATOR = "cv_locator"                # clef_locator
    CV_LINES = "cv_lines"                    # line_detection: stems, beams
    #: `hairpin_detection` -- a SEPARATE reader from CV_LINES, not a mode of
    #: it. Two rows from one reader on one crop are ONE signal
    #: (`adjudicate.Evidence.independent`), and this rung reads the WHOLE page
    #: with staff lines INTACT while `line_detection` reads an ERASED cell.
    #: Filing them together would collapse two genuinely independent readings
    #: of the same band into one.
    CV_HAIRPINS = "cv_hairpins"              # hairpin_detection: wedge ink
    #: `gather_ink` -- connected components of a cell's ink.
    #:
    #: ⚠️⚠️ IT IS NOT INDEPENDENT OF `CV_LINES` AND A CONSUMER MUST NOT COUNT
    #: THEM AS TWO WITNESSES. This rung reads the SAME image `line_detection`
    #: reads -- `cell.image_no_staff`, the staff-line-erased cell -- so a stem
    #: this reader reports as a tall thin component and a stem `CV_LINES`
    #: reports are ONE reading of ONE crop wearing two names. It is a separate
    #: READER name only because it answers a different question (where is the
    #: ink) from a different algorithm (components, not morphology), which is
    #: what makes the rows separately interpretable; it is emphatically NOT
    #: the `CV_HAIRPINS` case one line up, where the two rungs read different
    #: images and the independence is real.
    CV_INK = "cv_ink"                        # gather_ink: connected components
    #: `gather._observe_ledger_rung_ink` -- ROADMAP 2.6d. Reads the SAME
    #: staff-erased raster `CV_INK` and `CV_LINES` read (`image_no_staff`),
    #: so it is NOT independent of either, for the reason `CV_INK`'s own
    #: entry states: two rows off one crop are one signal. It is its own
    #: reader name because it answers a different question (is there a
    #: horizontal rung at THIS expected step) with a different test
    #: (a windowed density ruler, not components or morphology).
    CV_LEDGER = "cv_ledger"                  # gather_ownership_evidence: rung ink
    #: `gather._observe_stem_tip_ink` -- ROADMAP 2.18c. Reads the SAME
    #: staff-erased raster `CV_LINES`/`CV_INK`/`CV_LEDGER` read
    #: (`image_no_staff`), so it is NOT independent of any of them -- one
    #: crop, one signal, per `CV_INK`'s own entry. Its own reader name
    #: because it asks a different question (is there flag-shaped ink AT
    #: THIS STEM'S TIP) with a different test from either.
    CV_STEM_TIP = "cv_stem_tip"              # gather: flag ink at a stem tip
    #: `gather._observe_dot_stroke_ink` -- ROADMAP 2.69 follow-up. Reads the
    #: SAME staff-erased raster `CV_STEM_TIP` reads, so it is NOT independent
    #: of it (one crop, one signal). Its own reader name because it asks a
    #: different question (is the ink in THIS dot box a stroke).
    CV_DOT_STROKE = "cv_dot_stroke"          # gather: dot box ink is a stroke
    #: `gather._observe_mark_shape` -- ROADMAP 2.131. Reads the SAME
    #: staff-erased raster `CV_DOT_STROKE` reads (one crop, one signal), asks
    #: a different question: is the ink in THIS box a dot or a wedge.
    CV_MARK_SHAPE = "cv_mark_shape"          # gather: dot box ink is a wedge
    #: `gather.gather_beam_stroke_ink` -- ROADMAP 2.74. Reads the UNERASED
    #: cell raster (`cell.image`), the one raster no other CV reader of this
    #: family reads, because the staff-erase thins a beam where it crosses a
    #: line. Its own reader name: it measures the ink UNDER a stroke some
    #: other reader (`CV_LINES`, `DETECTOR`) named.
    CV_BEAM_SHAPE = "cv_beam_shape"          # gather: thickness/bow/end stems
    #: `gather.gather_beam_stem_levels` -- ROADMAP 2.140. Reads the SAME unerased `cell.image` `CV_BEAM_SHAPE` reads (one crop,
    #: one signal), asks a different question: how many strokes stand at a STEM's tip, whatever `CV_LINES` made of them.
    CV_BEAM_LEVELS = "cv_beam_levels"        # gather: strokes at a stem's tip
    #: `gather._observe_stem_slashes` -- ROADMAP 2.71. Reads the staff-ERASED
    #: cell raster and follows each stroke that touches a stem outward on both
    #: sides; the ONE place a tremolo slash is named, read by the beam, hook,
    #: rest and notehead paths so they refuse it by the same rule.
    CV_STEM_SLASH = "cv_stem_slash"          # gather: a stroke crossing one stem
    #: ROADMAP 2.68: letter ink beside a dynamic letter, read on the PAGE render
    #: (`pws.page.rgb`) with every detected glyph blanked (`gather.
    #: _ink_without_detections`) -- not `CV_INK`'s staff-erased components.
    CV_LETTER_NEIGHBOURS = "cv_letter_neighbours"
    #: `gather.gather_notehead_letter_ink`: a head box against a dynamic
    #: letter's box, read off the page's raster.
    CV_NOTEHEAD_LETTER_INK = "cv_notehead_letter_ink"
    #: `gather.gather_letter_look` -- ROADMAP 2.107. The SAME `YoloDetector` a
    #: cell is read by, shown the staff-line-erased ink of a head/rest group at
    #: the scales dynamic letters live at (`letter_look.LOOK_SCALES`), its letter
    #: classes voted over the looks and the string they spell checked against
    #: the terms library. Its own reader name, never `DETECTOR`, so a letter it
    #: files is separable from one the production pass boxed; reads the page's
    #: raster, so it is not `CV_INK`'s signal.
    LETTER_LOOK = "yolo_letter_look"
    #: `gather.gather_arc_ink` -- ROADMAP 2.60. Reads the page's own binary
    #: raster (`pws.page.binary`, the staff lines left in, like `LEDGER_
    #: FARHEAD`), so it shares a crop with every other reader of this page
    #: -- one crop, one signal. Its own name because it asks a different
    #: question (is there CURVED ink in this arc box once every staff line
    #: is taken out of it).
    CV_ARC_INK = "cv_arc_ink"                # gather: curved ink in an arc box
    #: `arcs_system.gather_system_arcs` -- ROADMAP 2.166. The page's ink with staff lines removed (every cell's own
    #: erased raster, back in page pixels), one trace per tie/slur across the system.
    CV_SYSTEM_ARC = "cv_system_arc"
    #: `gather._observe_beam_stem_join` -- ROADMAP 2.38. Reads the SAME
    #: staff-erased raster `CV_LINES`/`CV_INK`/`CV_LEDGER`/`CV_STEM_TIP` read
    #: (`image_no_staff`), so it is not independent of them in the "one crop,
    #: one signal" sense those entries state. But `Evidence.correlated_
    #: groups`'s own test buckets two Observations together only on the
    #: exact SAME `(reader, frame, quantity)` key -- and this reader's name
    #: and `Q.BEAM_STEM_JOIN` are both new, so it does NOT bucket with
    #: `CV_LINES`'s own `Q.BEAM_STROKE`/`Q.STEM` rows mechanically, and the
    #: question is genuinely a different one: not "does this stroke's BOX
    #: cover this note's column" (`rhythm._beam_levels`'s morphology-derived
    #: geometry) but "does the stem's own ink run UNBROKEN into the
    #: stroke's ink at the tip" (a pixel-continuity scan at one specific
    #: junction). See `benchmarks/omr-duration-narrowed-2026-09/FINDINGS.md`
    #: SS6 for why that makes it a genuine second witness and not a
    #: restatement -- and for the honest caveat this convention shares with
    #: `CV_STEM_TIP`: reading the same raster, a systematic plate defect
    #: (bleed-through, a torn scan) could still fail both readers together.
    CV_BEAM_JOIN = "cv_beam_join"            # gather: stem-to-beam ink continuity
    #: `gather.gather_notehead_ink` -- ROADMAP 2.23 (ported, GATHER half
    #: only, from `claude/no-ink-head-2.6h`). Reads TWO rasters: `cell.
    #: image_no_staff` (shared with `CV_INK`/`CV_LEDGER`/`CV_STEM_TIP`) AND
    #: `cell.binary` (the UNERASED canonical raster, which none of them
    #: reads at all) -- so a row here is not fully one crop wearing another
    #: name, and not fully an independent witness either. Its own reader
    #: name because it asks a THIRD question (is there ink inside THIS
    #: notehead's OWN box, on either raster) with a test neither of the
    #: other three windowed-density readers runs.
    CV_NOTEHEAD_INK = "cv_notehead_ink"      # gather: ink under a notehead box
    #: `gather.gather_notehead_recentre` -- ROADMAP 2.39b. Reads the SAME
    #: staff-erased raster `CV_INK`/`CV_LEDGER`/`CV_STEM_TIP`/`CV_BEAM_JOIN`
    #: read (`image_no_staff`), so it is NOT independent of them -- one
    #: crop, one signal, per `CV_INK`'s own entry. Its own reader name
    #: because it asks a different question (a bounded MATCHED-WINDOW
    #: search for the offset with the highest ink fill) with a different
    #: test from `CV_NOTEHEAD_INK`'s fixed-box center/ring read.
    CV_NOTEHEAD_RECENTRE = "cv_notehead_recentre"  # gather: matched-window re-centre
    #: `gather.gather_stacked_head_fit` -- ROADMAP 2.42. Reads `cell.
    #: image_no_staff` in common with `CV_NOTEHEAD_INK`/`CV_NOTEHEAD_
    #: RECENTRE` (one crop, one signal, per `CV_INK`'s own entry) but asks a
    #: THIRD question of it: how many standard-head-sized fill peaks does a
    #: STACK of overlapping same-stem boxes actually support, at 1, 2 or 3
    #: candidate slots, not merely where one box's own centre sits.
    CV_STACKED_HEAD_FIT = "cv_stacked_head_fit"  # gather: 1/2/3-head fit on a stem
    #: `gather.gather_notehead_stem_cross_ink` -- ROADMAP 2.49. Reads the
    #: SAME `cell.image_no_staff` raster as `CV_NOTEHEAD_INK`/`CV_STACKED_
    #: HEAD_FIT` (one crop, one signal) but splits the glyph's own box by
    #: its matched `Q.STEM` row's centre x rather than asking where the
    #: box's own fill peaks.
    CV_NOTEHEAD_STEM_CROSS_INK = "cv_notehead_stem_cross_ink"  # gather: ink split by stem x
    #: `gather.gather_head_line_cut` -- ROADMAP 2.73. Reads the cell's UNERASED
    #: canonical raster (`cell.binary`): the line through the head is the
    #: evidence, so erasing it first would erase the two half-holes' common
    #: wall. Shares that raster with `CV_NOTEHEAD_INK`'s raw reading (one crop,
    #: one signal).
    CV_HEAD_LINE_CUT = "cv_head_line_cut"  # gather: two half-holes across a line
    #: `gather.gather_head_stem_reach` -- ROADMAP 2.58d. Reads the page's
    #: ORIGINAL raster beside each contested head's box (the staff lines left
    #: in: a vertical stem run is not broken by them).
    CV_HEAD_STEM_REACH = "cv_head_stem_reach"    # gather: stem run beside a contested head
    #: ROADMAP 2.85. `volta_bracket.find_brackets` over the page's ORIGINAL
    #: raster above a system's top staff: a hooked horizontal stroke.
    CV_VOLTA = "cv_volta"                    # gather: 1st/2nd-ending bracket
    #: ROADMAP 2.85. `repeat_dots.find_pair` over the ORIGINAL raster beside
    #: each barline the measure extractor cut, one staff at a time.
    CV_REPEAT_DOTS = "cv_repeat_dots"        # gather: repeat-sign dot pair
    #: `gather.gather_empty_bar_rest_search` -- ROADMAP 2.52. Reads the SAME
    #: `cell.image_no_staff` raster `CV_INK` et al. read (one crop, one
    #: signal, per `CV_INK`'s own entry), but only on a cell with NO
    #: notehead- or rest-class detection box at all, asking a question none
    #: of the above ever ask: is there a whole-rest SHAPED, whole-rest
    #: POSITIONED piece of ink hanging under the staff's 4th line, that the
    #: detector never boxed.
    CV_REST_SEARCH = "cv_rest_search"        # gather: whole-rest search in a boxless bar
    #: `gather.gather_cell_ink_pieces` -- ROADMAP 2.80. The SAME erased raster
    #: `CV_INK` reads (one crop, one signal), filed as staff-sized pieces
    #: with page boxes for EVALUATE's missed-rest question.
    CV_INK_PIECES = "cv_ink_pieces"
    #: `gather.gather_stroke_map` -- ROADMAP 2.195. The SAME erased raster `CV_INK` reads (one crop, one signal), reduced to 16 px a space.
    CV_STROKE = "cv_stroke"
    #: `gather.gather_glyph_strokes` -- ROADMAP 2.198. Reads the `CV_STROKE` masks and the detector's boxes; no raster of its own.
    CV_GLYPH_STROKES = "cv_glyph_strokes"
    #: `page_marks.gather_page_marks` -- ROADMAP 2.240 step 1. The page render (`pws.page.binary`) under the `CV_STROKE` masks and the boxes.
    CV_PAGE_MARKS = "cv_page_marks"
    #: `barline_columns.gather_barline_columns` -- ROADMAP 2.260a M1. The page render (`pws.page.binary`) and the page-wide barlines.
    CV_BARLINE_COLUMN = "cv_barline_column"
    #: `page_strokes.gather_page_strokes` -- ROADMAP 2.260a M2. The staves' erased bands, the page render outside them, the columns of M1.
    CV_PAGE_STROKES = "cv_page_strokes"
    #: `page_beams.gather_page_beams` -- ROADMAP 2.260c M4a. No raster: the page map's strokes and the cell `Q.STEM` rows.
    CV_PAGE_BEAMS = "cv_page_beams"
    #: `beam_ink.gather_beam_ink` -- ROADMAP 2.402. The page canvas the page stroke map is built on (staff-erased bands, barline columns carved), less the
    #: ink earlier page-wide claims name, and the cells' vertical `Q.STROKE` rows (the stems' ends).
    PAGE_BEAM_INK = "page_beam_ink"
    #: `page_sizes.gather_page_sizes` -- ROADMAP 2.616. The page render and the 2.290 page head read (its heads, their ink centres); the staves' own lines.
    PAGE_SIZES = "page_sizes"
    CV_PAGE_ARCS = "cv_page_arcs"
    #: `page_stems.gather_page_stems` -- ROADMAP 2.306. The page map's vertical strokes and the 2.290 page heads (no raster; a view's tip ink is read
    #: off the cell raster by `_observe_stem_tip_ink`, as the cell reader's stems are).
    CV_PAGE_STEMS = "cv_page_stems"
    #: `page_heads.gather_one_heads` / `file_one_claims` -- ROADMAP 2.290 (2.260e M6a's reader, retired 2.332, used the same name). The page map's strokes, the
    #: detector's notehead boxes and the page render (`head_extent.ink_extent`).
    CV_PAGE_HEADS = "cv_page_heads"
    #: `page_tremolo.gather_page_tremolo` -- ROADMAP 2.276. The page map's vertical strokes and the page canvas (the stem-crossing slash finder, once per page).
    CV_PAGE_TREMOLO = "cv_page_tremolo"
    #: ROADMAP 2.719: `note_mark_ink.gather_note_marks` -- staccatos, wedges, accents and trills read from the page's raw grey raster (staff lines lifted here), never
    #: from a detector box.
    CV_NOTE_MARKS = "cv_note_marks"
    #: `page_accidental_ink.gather_page_accidental_ink` -- ROADMAP 2.285. The page map's strokes and the detector's boxes: unboxed accidental ink read once by the family reader.
    CV_PAGE_ACCIDENTAL_INK = "cv_page_accidental_ink"
    #: `not_a_note_first.gather_not_a_note_first` -- ROADMAP 2.404 r2. The page map's strokes, the detector's accidental and notehead boxes and the page head read:
    #: a BOXED accidental's own ink read once by the family reader and claimed before the heads.
    CV_NOT_A_NOTE_FIRST = "cv_not_a_note_first"
    #: `page_owner.gather_page_owners` -- ROADMAP 2.240 step 2. No raster: the page marks, the staves' own lines, the ledger / stem rows.
    CV_PAGE_OWNER = "cv_page_owner"
    #: `page_owner.gather_page_owners` -- ROADMAP 2.240 step 2. No raster: the `Q.SYSTEM_ARC` traces and `Q.WEDGE_BOX` reads, joined page-wide.
    CV_PAGE_SPANS = "cv_page_spans"
    #: `gather.gather_narrow_box_shape` -- ROADMAP 2.80b. The same erased raster
    #: (one crop, one signal) asked what the ink under a narrow notehead box is.
    CV_NARROW_BOX_SHAPE = "cv_narrow_box_shape"
    #: `gather.gather_rest_ink_contact` -- ROADMAP 2.150b. The same erased raster (one crop, one signal) asked
    #: whether a rest box's ink is one stroke running into a head.
    CV_REST_INK_CONTACT = "cv_rest_ink_contact"
    #: `gather.gather_head_oval` -- ROADMAP 2.164. The PAGE raster (staff lines in, their rows left out) asked
    #: whether a head box at a bar's left edge holds a head-shaped oval.
    CV_HEAD_OVAL = "cv_head_oval"
    #: `gather.gather_head_ink` -- ROADMAP 2.220. The PAGE raster (staff lines in; bare line runs left out at the head's own x).
    CV_HEAD_INK = "cv_head_ink"
    #: `gather.gather_meter_object` -- ROADMAP 2.177. The PAGE raster (staff-line runs left out) asked where the two stacked numerals of a
    #: printed time signature are, one column on every staff of the system.
    CV_CLAIMED_AREA = "cv_claimed_area"
    #: `gather.gather_text_meter_claims` -- ROADMAP 2.707 (switch `OMR_TEXT_MARKS_CLAIM_THEIR_OWN_INK`). The same column asked where the staves read one meter at a system's
    #: head and the meter object claimed nothing.
    CV_TEXT_MARKS_METER = "cv_text_marks_meter"
    #: `gather.gather_text_word_echo_claims` -- ROADMAP 2.707. The PAGE raster (staff-line runs left out) asked which ink pieces are the letters of an echoed word.
    CV_TEXT_MARKS_WORD = "cv_text_marks_word"
    #: `gather.gather_claimed_register` -- ROADMAP 2.181. The PAGE raster asked how much of each box's own ink lies inside a clef's or
    #: the header column's claimed area, and whether that ink is a line running on past the box (barline / bracket / brace).
    CV_CLAIMED_REGISTER = "cv_claimed_register"
    #: `gather.gather_key_signature_claim` -- ROADMAP 2.183. The detector's key-accidental boxes drawn as one area (the key run, cancelling
    #: naturals included) and, from the PAGE raster, how much of every other box's own ink lies inside it.
    CV_KEY_SIGNATURE_CLAIM = "cv_key_signature_claim"
    #: `gather.gather_key_object` -- ROADMAP 2.187 (flag `OMR_KEY_PER_SYSTEM`, default ON). The key signature read as ONE system object: its
    #: count from the staves' agreement (and the dossier, where admitted), the slots placed on each staff from its own clef edge.
    CV_KEY_OBJECT = "cv_key_object"
    #: ROADMAP 2.380: `gather.gather_key_change` -- a key printed inside the line, read off the detector's key-shaped boxes and the page raster.
    CV_KEY_CHANGE = "cv_key_change"
    #: `gather.gather_clef_slot_claim` -- ROADMAP 2.208 (flag `OMR_CLEF_SLOT_CLAIM`, default ON). A staff whose clef nothing located and the
    #: detector never boxed (a clef we carry from other systems) still has the clef's INK at its start: the slot between the system's clef
    #: offset and the key claim, drawn as the clef's claim (area, and strokes where the stroke map is on).
    CV_CLEF_SLOT_CLAIM = "cv_clef_slot_claim"
    #: `gather.gather_page_claims` -- ROADMAP 2.221 m1/m1b: the page-wide word / dynamic / bracket / brace claims, one per mark per system
    CV_PAGE_CLAIMS = "cv_page_claims"
    #: `gather.gather_unboxed_rest_ink` -- ROADMAP 2.99. The same erased raster
    #: (one crop, one signal) asked what rest-sized ink no box covers is.
    CV_UNBOXED_REST_SHAPE = "cv_unboxed_rest_shape"
    #: `gather.gather_second_hollow` -- ROADMAP 2.114. A DIFFERENT model's weights (2.110's OLD arm), hollow-head classes only, run on the
    #: same cell at the same imgsz production got. Its own reader name so its boxes are never mistaken for `DETECTOR`'s.
    SECOND_DETECTOR = "yolo_second_hollow"
    #: `gather.gather_lowconf_rescue` -- ROADMAP 2.55. The SAME detector and
    #: weights `DETECTOR` names, re-run on ONE cell at a lower confidence
    #: floor (`RESCUE_CONF_FLOOR`), notehead/rest classes only, and ONLY on a
    #: cell `_empty_bar_candidate_cells` already calls boxless and 2.52's own
    #: ink search (`Q.EMPTY_BAR_REST_SEARCH`) did not find a whole rest in.
    #: Its own reader name, never `DETECTOR`, so a row from this second pass
    #: is traceable and separable from the first one -- a consumer that must
    #: not trust it (`adjudicate.subjects_for`, while `RESCUE_SHIPS` is
    #: False) can filter on this name alone, and a crop or a test can tell
    #: the two passes apart without reading `score`.
    RESCUE_LOWCONF = "yolo_rescue_lowconf"   # gather: low-conf rerun of an empty bar
    #: `gather.gather_wedge_rescue` -- ROADMAP 2.138 (`OMR_WEDGE_RESCUE`, default ON since 2026-10-15). The SAME detector re-run on a cell at a lower floor,
    #: dot / staccato / staccatissimo classes only, a box kept ONLY where its ink is wedge-shaped AND a head stands on the side its
    #: point faces. Its own reader name so a crop, a test or a consumer can tell it from the production pass and from the 2.53 rescue.
    RESCUE_WEDGE = "yolo_rescue_wedge"       # gather: sub-floor wedge box, guided by a head and the ink's shape
    #: `gather.gather_stem_end_heads` -- ROADMAP 2.179 (`OMR_STEM_END_HEADS`, default ON). A CV stem with no head at either end is a note we
    #: have not seen: the SAME detector re-run on the cell at a lower floor, a head-class box kept ONLY at that stem's end on the side the
    #: stem convention puts the head (or a block rest box standing there, re-read as the black head it is). Its own reader name.
    RESCUE_STEM_HEAD = "yolo_rescue_stem_head"  # gather: a head at the end of a stem that has none
    #: `gather.gather_detector_views` -- ROADMAP 2.172 (`OMR_DETECTOR_VIEWS`, default ON). The SAME weights `DETECTOR` names on the SAME cell image,
    #: shown a different staff space (a smaller one for dots/flags/rests, a closer one for black heads), anti-aliased and read at a few sub-pixel
    #: phases, the median kept. Its own reader name so a box from a view is traceable and separable from the production pass; the row carries the
    #: view, the size and the phases that found it.
    DETECTOR_VIEW = "yolo_detector_view"     # gather: another-size view of the same cell, family-restricted, phase median
    #: `gather.gather_far_head_ledger_positions` -- ROADMAP 2.56. Reads the
    #: page's ORIGINAL raster (`pws.page.rgb`, staff lines left in) -- a
    #: different raster from `CV_INK`'s erased crops, so not the same signal --
    #: but it shares the detector's BOX with every other glyph reader; the box
    #: is the standard head box where its template fit gate passes.
    LEDGER_FARHEAD = "ledger_farhead"        # gather: far-head position from printed ledgers
    #: ROADMAP 2.635 (A): the first-ledger question at the staff's edge, read from the head's own ink (`first_ledger_ink`, the 2.631
    #: finder's reading) -- the same page raster as `LEDGER_FARHEAD` but a different reading of it (lines through or touching the head's
    #: own rows, never rungs from the box)
    FIRST_LEDGER_INK = "first_ledger_ink"
    #: ROADMAP 2.685: the walk along a far chord's stem (`far_chord_stem_walk`) -- the same page raster as `LEDGER_FARHEAD` (Otsu on
    #: `pws.page.rgb`) read another way (crossings on the bare stem counted from the staff's edge line, not rungs at the head): not an
    #: independent witness of a head's place, and ADJUDICATE counts the two once ([4.7])
    FAR_CHORD_STEM_WALK = "far_chord_stem_walk"
    #: ROADMAP 2.752: one note's print laid over another's on the same staff (`same_print`) -- the same page raster as `LEDGER_FARHEAD` (Otsu on
    #: `pws.page.rgb`), but OTHER notes' ink: not an independent source ([4.7]), and it only ever narrows a place
    SAME_PRINT = "same_print"
    #: ROADMAP 2.644: a dynamic's letters read from its own ink (`dynamic_letters_ink`): the page's ORIGINAL raster, staff lines lifted at
    #: their measured thickness, sizes from the page's own clear letters -- the detector's letter boxes only say where to look
    DYNAMIC_LETTERS_INK = "dynamic_letters_ink"
    #: ROADMAP 2.665: a dynamic read once from the page's own ink (`dynamic_page_read`), every crop's letter boxes only saying where to look
    DYNAMIC_PAGE_READ = "dynamic_page_read"
    #: ROADMAP 2.710: an unread dynamic or word read whole from its own ink against this score's own clean copies (`letter_molds`): the page's
    #: ORIGINAL raster, grey below 128 is ink, every claim row's own ink set aside -- the copies' and the readings' boxes only say where to look
    LETTER_MOLDS = "letter_molds"
    #: ROADMAP 2.694 (switch `OMR_ONE_DYNAMIC_READ_WHOLE`, ON since landing run 13): ONE printed dynamic read once, whole, from its own ink (`dynamic_mark`):
    #: which pieces of ink are one mark, its f / p strokes, its level and candidates, the staves of the gap it stands in -- the letter boxes only
    #: say where to look. Files `Q.DYNAMIC_PAGE_READ` in place of 2.665's reader when the switch is on
    DYNAMIC_MARK = "dynamic_mark"
    #: ROADMAP 2.653: the ink layer (`ink_shape_layer`, called by `sign_before_note_ink`): the page's RAW raster, staff lines left in, each
    #: kind's shape learned from this page's own clean examples -- the detector's boxes only say where to look
    INK_SHAPE_LAYER = "ink_shape_layer"
    #: ROADMAP 2.687: a note put together by its ink (`note_ink`, filed by `note_stems`) -- the page's ORIGINAL raster, Otsu-thresholded once
    #: (`note_stems.binarise`, the reading `first_ledger_ink` makes): the page's uprights, the heads each touches, the bands at each free end.
    #: The same raster the cell stem reader and the page stroke map read, read another way: not an independent witness of a stem ([4.7]).
    NOTE_STEM_INK = "note_stem_ink"
    #: `gather.gather_far_head_ledger_positions`, ROADMAP 2.56b. The SAME note-
    #: first look as `LEDGER_FARHEAD` run toward each CANDIDATE staff -- its own
    #: reader name because it answers a different question (whose ladder is
    #: this?) and `glyph_owner` must be able to tell it from the position row.
    #: Same raster, same crop as `LEDGER_FARHEAD`: not an independent witness of
    #: the head's POSITION, and it is not offered as one.
    LEDGER_OWNER_NOTE_FIRST = "ledger_owner_note_first"
    CV_HEADER = "cv_header"                  # header_ink
    TEMPLATE = "template"                    # symbol_library NCC matching
    GEOMETRY = "geometry"                    # staff_detector / measure_extractor
    TEXT_LAYER = "text_layer"                # the PDF's own text
    SURYA = "surya"                          # local OCR
    TESSERACT = "tesseract"
    #: ROADMAP 2.722 (switch `OMR_WORDS_READ_OFF_THE_UNTOUCHED_PAGE`, default ON 2027-01-01): the text reader built into the Mac, over the untouched page (`page_words`)
    APPLE_TEXT = "apple_text"
    #: ROADMAP 2.722: a word found by this score's own printed copies of it, or a misspelling its shape agrees with (`page_words`)
    PAGE_WORDS = "page_words"
    VISION = "vision"                        # the paid rung
    DOSSIER = "dossier"                      # the work's MusicXML
    CATALOG = "catalog"                      # IMSLP work page
    #: `input_domain.classify_pdf_domain` -- the PDF's own container, read
    #: before any model loads. ⚠️ NOT a reading of the music: it counts vector
    #: drawing operations against full-page raster coverage, so it is
    #: independent of print quality in a way no reader of the INK can be.
    CONTAINER = "container"                  # input_domain: the PDF container
    CARRY = "carry"                          # this fact, read on another system
    #: ROADMAP 4.2. A movement boundary typed straight into the CLI
    #: (`--movements`) -- not a reading of anything, and not yet a confirmed
    #: fact sheet either (`DOSSIER`), but a direct human instruction in the
    #: same sense `--pages`/`--work-id` are, made a named row because a
    #: movement span is a FACT the record and every consumer must be able to
    #: trace rather than a bare run parameter.
    CLI = "cli"                              # a human-typed CLI option

    # ── THE HUMAN (roadmap 3.4) ────────────────────────────────────────────
    #
    # ⚠️ NAMED PER PERSON, not one `human`, for the reason this vocabulary
    # exists at all: two rows from ONE reader on ONE crop are ONE signal. Two
    # people reading the same crop are two witnesses; a session standing in
    # for a person is neither, and must not be able to pass as one.
    #
    # ⚠️ THE VOCABULARY STAYS CLOSED. `review/human_evidence.py` refuses a
    # sidecar naming a reader that is not a member here rather than widening
    # itself at run time -- so a new reviewer is a one-line, reviewed change
    # and never an accident of a JSON file.

    #: The musician who reads these plates (CLAUDE.md §1). The only reader in
    #: this section whose rows are evidence about the PRINT.
    SEAN = "sean"
    #: A SESSION standing in for the human -- a dry run of the review
    #: machinery, a test fixture, a hand-written sidecar justified from a
    #: benchmark rather than from the page.
    #:
    #: ⚠️⚠️ NOT A HUMAN WITNESS AND MUST NEVER BE READ AS ONE. It reads the
    #: same record the machine read, so it is CORRELATED WITH EVERY MACHINE
    #: ROW IT CITES in exactly the way CLAUDE.md §10 warns about -- "two
    #: witnesses off the same raster fall silent together". Sean's rows come
    #: off the PRINT; these do not.
    SESSION_TEST = "session-test"


class ABSTAIN(_Vocab):
    """Why a reader that RAN produced nothing.

    ⚠️ Every one of these is information. `ABSENT` -- no row at all -- is the
    only state that carries none.
    """

    # geometry
    SYSTEM_TOO_SMALL = "system_too_small"        # _assign_groups :596
    NO_COLUMN_EVIDENCE = "no_column_evidence"    # _assign_groups :611
    NO_SYSTEM = "no_system"                      # assign_systems :672
    NO_STAFF_GEOMETRY = "no_staff_geometry"
    NO_BARLINE = "no_barline"

    # ⚠️ The CV clef locator's own rejecting branches, spelled EXACTLY as the
    # reader spells them (`clef_locator._note`). Keeping the reader's own word
    # is the difference between "the reader told us why" and "we bucketed it".
    # `locate_clef(trace=...)` has always been able to say this and NEITHER
    # pipeline call site passes a trace, so today every one of these is lost.
    OCCUPIED = "occupied"
    CLUSTER_TOO_BIG = "cluster_too_big"
    NO_CLUSTERS = "no_clusters"
    DOT_VETO = "dot_veto"
    OFF_STAFF = "off_staff"
    STAFF_LEFT_UNMEASURABLE = "staff_left_unmeasurable"
    AMBIGUOUS_SNAP = "ambiguous_snap"
    ASYMMETRIC = "asymmetric"
    F_CLEF_DOTS = "f_clef_dots"
    MEZZOSOPRANO_SYMMETRY = "mezzosoprano_symmetry"
    NO_MASK = "no_mask"
    #: ROADMAP 2.56. The far-head ledger reader ran and could not say where
    #: the head sits (the reader's own reason word rides in `ledger_reason`).
    #: ⚠️ OUR failure, never a reading: a head outside the staff always has a
    #: ledger (Sean, 2026-09-29), so "no rungs" is a missed one.
    LEDGER_NOT_READ = "ledger_not_read"
    #: ROADMAP 2.240 step 2 (`page_owner`): why a page mark has no owner -- ledger readings that named no staff (our failure, counted); no
    #: witness at all; a mark whose owner is the note it binds to (later); a mark inside two staves' bands; a box no page-wide read holds.
    OWNER_NO_RUNGS = "owner_no_rungs"
    OWNER_NO_WITNESS = "owner_no_witness"
    OWNER_FOLLOWS_ITS_NOTE = "owner_follows_its_note"
    OWNER_INSIDE_TWO_STAVES = "owner_inside_two_staves"
    SPAN_UNTRACED = "span_untraced"
    #: ROADMAP 2.240 step 3: a head box >= 3 sp wide is not ONE head (2.245); step 2 r2 filed it without declaring it, so a gather with
    #: OMR_PAGE_OWNER ON RAISED on the first such box (Litolff pp. 2,4,6,16).
    OWNER_BOX_NOT_ONE_HEAD = "owner_box_not_one_head"
    #: The page has too few clean on-line heads to MEASURE a head size, and no
    #: earlier page of the run supplied a pool: the reader will not borrow one.
    NO_PAGE_SHAPE = "no_page_shape"
    ONLY_DEBRIS = "only_debris"
    #: ROADMAP 2.220 (`Q.HEAD_INK`): the ink under a head box is not ONE head's (fix A: an accidental / flag / dynamic box stands on it,
    #: or the trimmed ink is wider / taller / smaller than one head) -- the fill is not decided, nothing is invented.
    NOT_ONE_HEAD = "not_one_head"
    #: ROADMAP 2.220: no run of head-tall ink over the head box's core -- our failure or a non-head, never a fill.
    NO_HEAD_INK = "no_head_ink"
    #: ROADMAP 2.220: the slit on the trimmed head sits between its cuts (0.06 < slit < 0.18), or could not be read.
    READERS_SPLIT = "readers_split"
    TOO_FAR_RIGHT = "too_far_right"
    OFF_STAFF_ONLY = "off_staff_only"
    #: ROADMAP 2.685: the walk along a far chord's stem is silent on this box (detail `why` / `box_why`: no stem, two stems, heads on both
    #: sides, the stem runs away from the staff, no page head size of the kind, the box on no head the walk read)
    FAR_CHORD_WALK_SILENT = "far_chord_walk_silent"

    # readers with nothing to read
    #: ⚠️⚠️ A CLAIM ABOUT THE PAGE, AND ONLY THE INK READER MAY MAKE IT.
    #: `Q.INK` measures the connected components of a cell's erased raster and
    #: finds none; everything else that reached for this word was saying
    #: something about ITSELF. Measured on the one record carrying an ink
    #: witness (Litolff Beethoven 5 pp.1-4): of 2,476 `no_ink` claims, ZERO
    #: were the ink reader's own and 2,377 stand on a cell `Q.INK` sees ink in
    #: -- `trace --empty-claims` is the instrument. The three words below are
    #: what those readers actually knew.
    NO_INK = "no_ink"
    #: ROADMAP 2.593 r2 (flag OMR_HEAD_PLACE_FROM_INK): no reading of the head's own ink against its own lines fits (or one fits and
    #: another is unsure); the position is not read -- never the box centre's.
    HEAD_PLACE_NO_READING = "head_place_no_reading"
    #: The DETECTOR fired nothing at all on this subject. Honest, and the
    #: contrast that makes the three words below necessary.
    NO_DETECTIONS = "no_detections"
    #: The detector fired HERE and none of what it returned belongs to this
    #: family.
    #:
    #: ⚠️ A DIFFERENT FACT FROM BOTH `NO_INK` and `NO_DETECTIONS`, and the
    #: measured population says so: on that record all 997 of
    #: `dynamic_letter/no_ink` stand on a cell that HAD detections -- 997 of
    #: 997, not most. A bar of noteheads and a slur is not a blank bar, and a
    #: reader that filters a non-empty list by class knows exactly that.
    NO_GLYPH_OF_THIS_KIND = "no_glyph_of_this_kind"
    #: A classical-CV line reader RAN and accepted no stroke of this kind.
    #:
    #: ⚠️ IT DOES NOT CLAIM THE CELL IS EMPTY, and that restraint is the whole
    #: point: `detect_stems` NAMES AND FILTERS IN ONE ACT, so a candidate it
    #: found and discarded leaves no row, and whether this cell had candidates
    #: REFUSED or none at all is on the record only when `OMR_VERTICAL_RUNS`
    #: is on (where `Q.VERTICAL_RUN` records which filter refused each one).
    #: Saying less than we know would be a fault; saying more was the old one.
    NO_LINE_ACCEPTED = "no_line_accepted"
    #: A BEAM JOINS STEM TIPS, so a cell carrying fewer than two stems cannot
    #: carry a beam joined within it. The beam reader's INPUT IS THE STEM SET
    #: (`detect_beams` takes the stems `detect_stems` returned), so this names
    #: an empty input, not an empty page.
    #:
    #: ⚠️⚠️ IT IS A CLAIM ABOUT OUR STEM READING AND NOT ABOUT THE PRINT. Where
    #: a beam IS printed and its stems were missed, this says so exactly --
    #: which is the point. Measured: of 980 `beam_stroke/no_ink` claims, 400
    #: stand on a cell with NO stem and 265 on a cell with one, so 665 (67.9%)
    #: were never the beam reader's claim to make; and the 400 are EXACTLY the
    #: 400 cells `stem` refused, set for set, so that silence is DERIVED.
    NO_STEMS_TO_JOIN = "no_stems_to_join"
    NO_TEXT_LAYER = "no_text_layer"
    READER_UNAVAILABLE = "reader_unavailable"    # no .venv-surya, no tesseract
    BUDGET_EXHAUSTED = "budget_exhausted"

    # readers that will not guess
    BELOW_THRESHOLD = "below_threshold"
    AMBIGUOUS = "ambiguous"
    #: ROADMAP 2.39b (manager review of `fa700001`): a detector box already
    #: close to the standard head's own width AND height is a box whose
    #: CENTRE is trustworthy -- only a box too small to be a head (a
    #: sliver) has a centre the search should distrust. The re-centre
    #: search never RUNS on a box this size; it abstains and the detector
    #: centre stands, exactly as before ROADMAP 2.39b existed.
    BOX_ALREADY_HEAD_SIZED = "box_already_head_sized"
    NOT_IN_LEXICON = "not_in_lexicon"
    #: An OCR rung ran over a crop and returned NO CHARACTERS AT ALL. ⚠️ A
    #: DIFFERENT FACT FROM `NOT_IN_LEXICON`, and the direction reader is why:
    #: Surya "either reads a crop or says nothing", and on one 1870 Beethoven
    #: 5 page it said nothing about 53 of 74 crops a person reads at a glance,
    #: while Tesseract read 72 of 74 and the LEXICON refused most of them.
    #: Folding the two together would report a silent decoder and a refused
    #: reading as one number and hide which rung is the limit.
    NO_READING = "no_reading"
    #: ROADMAP 2.687: no stem's ink touches this head box's ink (`note_stems`): a whole note, a head whose stem is worn away, or a box that is
    #: no head -- the three are NOT told apart here
    NO_STEM_INK_AT_THE_HEAD = "no_stem_ink_at_the_head"
    NEEDS_CLEF = "needs_clef"                    # key_signature_locator :310
    NO_TEMPLATE = "no_template"                  # e.g. 4/8 has none
    OUT_OF_SCOPE = "out_of_scope"
    #: We LOOKED IN THE CATALOG and it does not hold this document.
    #:
    #: ⚠️ A DIFFERENT FACT FROM `OUT_OF_SCOPE`, which means we declined to
    #: look, and the document-identity rung is why both are needed: flag-off
    #: and *this PDF is not in the score library* are different situations
    #: with different repairs (flip the flag; or name the work with
    #: `OMR_WORK_ID`). Folding them together would report a disabled reader
    #: and an unknown plate as one number -- the shape `NO_READING` was added
    #: to prevent one family over.
    NOT_IN_CATALOG = "not_in_catalog"
    #: The container classifier RAN and the page is neither raster-dominant
    #: nor drawing-rich -- a blank page, or a text-only title page.
    #:
    #: ⚠️ ITS OWN WORD, NOT `AMBIGUOUS`. `input_domain` is built to abstain on
    #: doubt (its two populations have an EMPTY gap over 147 probed pages), so
    #: this is the reader succeeding at its design rather than failing to
    #: choose, and a consumer that cannot tell those apart would read a blank
    #: cover page as a close call.
    NO_DOMAIN_SIGNAL = "no_domain_signal"

    #: A HUMAN looked at the print and could not say (ROADMAP 3.4, the stage
    #: review's `unsure_box`).
    #:
    #: ⚠️ IT EXISTS BECAUSE A HUMAN IS A READER WITH A READER'S OBLIGATIONS,
    #: AND THE FIRST OF THEM IS THE RIGHT TO DECLINE. A review tool that could
    #: only file the human's ANSWERS would quietly select for the boxes he was
    #: sure about, and the places where the PLATE ITSELF is ambiguous -- the
    #: ones worth a convention decision -- would never reach the record at
    #: all. Filed as an Abstention so `State.DECLINED` keeps it apart from
    #: `State.ABSENT`, which is the distinction the record exists for (§4b).
    #: ⚠️ Read by NO stage, deliberately: "he could not tell" is not an
    #: argument for or against any value, and `review/feedback.py` reports it
    #: as a place the print is ambiguous rather than as evidence.
    HUMAN_UNSURE = "human_unsure"

    # ── ROADMAP 2.55 (Sean, DECISIONS 2026-10-01, "rescue guided by stems,
    # ties and accidentals") ────────────────────────────────────────────────
    #: A witness already on the record for this bar (a stem end, a tie/slur
    #: end, an accidental's right side) predicted a notehead at a position,
    #: and the low-confidence rerun found NONE there -- not even unguided
    #: ink to reject. *"a bar with such witnesses and no head is our
    #: failure, never an empty bar"*: this is the opposite of silence, filed
    #: so the gap is counted rather than read as "nothing to find here".
    WITNESS_UNMET = "witness_unmet"
    #: The rerun found a notehead/rest-classed box, but it matched NO
    #: witness's window -- accepted by neither the production pass nor any
    #: guided prediction. Recorded so an unguided low-confidence box is
    #: traceable as SEEN AND DECLINED, never silently dropped.
    RESCUE_UNGUIDED = "rescue_unguided"

    # ── ROADMAP 2.107 (the second look at head/rest ink) ─────────────────────
    #: The look showed the detector the group's ink and no dynamic letter was
    #: seen on `STRONG_MIN_SCALES` looks at `STRONG_CONF` -- the group is a
    #: note or a rest or something else. The best letter it saw rides on the row.
    NO_LETTER_READ = "no_letter_read"
    #: Letters were read, and no string they (and any unread letter beside them)
    #: can spell is a dynamic in the terms library. The strings tried ride on it.
    NOT_IN_LIBRARY = "not_in_library"
    #: The detector already boxed these letters as dynamics; nothing is added.
    ALREADY_BOXED = "already_boxed_as_a_dynamic"

    # the build itself
    NOT_IMPLEMENTED = "not_implemented"           # ⚠️ a declared stub


# ─────────────────────────────────────────────────────────────────────────────
# The three row types
# ─────────────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Observation:
    """A quantity read off the raster. NEVER a name, NEVER an interpretation.

    ⚠️ THE INVARIANT, REFINED 2026-09-07 AFTER IT WAS FOUND TOO STRONG:

        A row read off THIS RASTER has no ancestors.
        A row DERIVED FROM AN EXTERNAL DOCUMENT carries that document's row.

    The first draft said `basis` is empty "by definition", and that was a
    modelling error with a live consequence. A dossier does not observe this
    page: it supplies a fact about the WORK, which is then joined to a staff.
    So `Q.CLEF_SEED` and a dossier-derived `Q.INSTRUMENT` are both DERIVED
    FROM ONE SOURCE -- and with empty bases they share no ancestor, so the
    correlation check saw two independent witnesses where there is one.

    That is the dossier hazard in its second form. It stops being
    self-reference (the clef reading back its own seed, which the staged split
    really does dissolve) and becomes DOUBLE-COUNTING, which is more insidious
    because it looks like two independent pieces of evidence agreeing.

    `derived_from` is how an external fact's descendants carry it. The closure
    is still finite and cheap: it terminates at the external row, which has no
    ancestors of its own.
    """

    id: str
    subject: Subject
    quantity: str
    value: Any
    reader: str
    frame: str
    score: float | None = None
    detail: Mapping[str, Any] = field(default_factory=dict)

    #: An Observation has no ancestors. Present so evidence of either kind can
    #: be walked uniformly by the circularity filter.
    basis: tuple[str, ...] = ()

    @property
    def claim(self) -> str:
        """What kind of claim this row makes -- see `CLAIM`.

        ⚠️⚠️ DERIVED, NOT STORED, AND THAT IS THE STRONGER FORM OF "no row can
        carry a wrong one by omission". A field with a default can be left
        unset by any of the construction paths `Log.observe` does not own --
        `dataclasses.replace`, a test fixture, a record rebuilt by
        `readjudicate` -- and would then read as a definite answer nobody
        gave. A property cannot be omitted, cannot be set to the wrong word,
        and cannot go stale when `CLAIMS` is corrected.

        ⚠️ It is also why every committed record stays BYTE-IDENTICAL: no
        field means nothing new in `to_json`. Serialising it would change
        every record this repo has written, which is the hazard CLAUDE.md
        already records paying for `Verdict.single_pass_revision` -- that key
        was left out of `to_json` for exactly this reason. Whether to pay it
        here is a separate decision and it is Sean's, not this change's; a
        JSON-only consumer derives the claim from the `quantity` and `reader`
        the row already carries, which is what `claim_of` takes.

        ⚠️ The READER is passed because one quantity's claim depends on it:
        `Q.MARGIN_LABEL` is EXTERNAL off the PDF's own text layer and
        IDENTIFICATION off an OCR rung. A row knows its own reader, so the
        right answer is always available here -- which is exactly why the
        split belongs on the row and not on the quantity alone.
        """
        return claim_of(self.quantity, self.reader)

    def to_json(self) -> dict:
        return {"id": self.id, "subject": self.subject.to_key(),
                "quantity": self.quantity, "value": self.value,
                "reader": self.reader, "frame": self.frame,
                "score": self.score, "detail": dict(self.detail),
                "basis": list(self.basis)}


@dataclass(frozen=True)
class Abstention:
    """A reader RAN on this subject and declined.

    ⚠️ Not the same as never running, and that difference is the whole of
    `State`. `system_grouping` knows which of its branches it took and today
    throws that away by writing the same 0 from all four.
    """

    id: str
    subject: Subject
    quantity: str
    reader: str
    frame: str
    reason: str
    detail: Mapping[str, Any] = field(default_factory=dict)

    def to_json(self) -> dict:
        return {"id": self.id, "subject": self.subject.to_key(),
                "quantity": self.quantity, "reader": self.reader,
                "frame": self.frame, "reason": self.reason,
                "detail": dict(self.detail)}


#: ROADMAP 2.249: spelled-out `LazyBasis` tuples kept, by ids held, least recently used out first -- speed only.
SPELLED_KEEP_IDS = 20_000_000
_SPELLED: "collections.OrderedDict" = __import__("collections").OrderedDict()
_SPELLED_IDS = [0]


class LazyBasis(Sequence):
    """⚠️ ROADMAP 2.249: an ADJUDICATE verdict's `basis` -- `considered` plus the closure of every considered row --
    held as the `considered` ids alone and spelled out (sorted, exactly as the tuple it replaces) only when read.

    WHY. A verdict that consults a document-wide verdict (key, clef, staff identity, meter) inherits every page's
    rows in its closure, so the spelled-out basis grows with the PAGE COUNT and the sum over all verdicts with its
    square: 11,390 ids per `arc_owner` verdict on 4 Brahms pages, 37% of them on other pages
    (benchmarks/memory-2026-11/FINDINGS.md); the 27-page movement's ADJUDICATE peaked at 46 GB. The set itself is a
    function of the `considered` graph (`Log.closure` walks it), so nothing is lost by not storing it.

    It behaves as the sorted tuple: iteration, `len`, indexing, `in`, `==` with a tuple or list, `hash`, `bool`.
    The spelled-out tuple is not kept (that is the point); `len` is remembered once known."""

    __slots__ = ("_log", "considered", "_n")

    def __init__(self, log: "Log", considered: Sequence[str]) -> None:
        self._log = log
        self.considered = tuple(considered)
        self._n: int | None = None

    def ids(self) -> set:
        out = self._log.closure_of_many(self.considered)
        if self._n is None:
            self._n = len(out)
        return out

    def _t(self) -> tuple:
        # SPEED ONLY: the writer reads one basis several times (its group's pool plan, the encoding, its own check,
        # the encoder); recently spelled bases are kept up to `SPELLED_KEEP_IDS` ids, never all of them.
        lru = _SPELLED
        t = lru.get(id(self))
        if t is not None and t[0] is self:
            lru.move_to_end(id(self))
            return t[1]
        t = tuple(sorted(self.ids()))
        lru[id(self)] = (self, t)
        _SPELLED_IDS[0] += len(t)
        while _SPELLED_IDS[0] > SPELLED_KEEP_IDS and len(lru) > 1:
            _k, (_o, old) = lru.popitem(last=False)
            _SPELLED_IDS[0] -= len(old)
        return t

    def __iter__(self):
        return iter(self._t())

    def __len__(self) -> int:
        if self._n is None:
            self._n = len(self._t())
        return self._n

    def __bool__(self) -> bool:
        return bool(self.considered)

    def __getitem__(self, i):
        return self._t()[i]

    def __contains__(self, x) -> bool:
        return x in self.ids()

    def __eq__(self, other) -> bool:
        if isinstance(other, LazyBasis):
            return other is self or self._t() == other._t()
        if isinstance(other, (tuple, list)):
            return self._t() == tuple(other)
        return NotImplemented

    def __hash__(self) -> int:
        return hash(self._t())

    def __repr__(self) -> str:
        return "LazyBasis(considered=%d ids)" % len(self.considered)


@dataclass(frozen=True)
class Verdict:
    """An adjudicated fact. Produced only in ADJUDICATE. Reads no raster.

    Every field below `reason` is filled by the HARNESS, not by the decision.
    That is mechanism 3: the decision is not asked to be honest about what it
    was missing, it is not consulted.
    """

    id: str
    subject: Subject
    quantity: str
    outcome: Outcome
    value: Any | None
    decider: str
    reason: str

    # ── harness-filled ──────────────────────────────────────────────────────
    considered: tuple[str, ...] = ()
    #: What the DECISION says it actually weighed, as against `considered`,
    #: which is what the harness handed it.
    #:
    #: ⚠️ ADDED 2026-09-07 BY THE SECOND FIND OF THE SAME SWEEP. `Ruling.used`
    #: was filled by five decisions and dropped by the harness, exactly as
    #: `Ruling.detail` was. The two are NOT the same fact: a decision handed
    #: ten rows may weigh three, and "what was available" and "what counted"
    #: are different questions -- the gap between them is where a decision
    #: quietly ignores evidence it declared.
    used: tuple[str, ...] = ()
    missing: tuple[str, ...] = ()      # declared, and the log held NOTHING
    declined: tuple[str, ...] = ()     # declared, and a reader ABSTAINED
    excluded: tuple[tuple[str, str], ...] = ()   # (row_id, why)
    correlated: tuple[frozenset[str], ...] = ()  # groups counted once
    basis: tuple[str, ...] = ()

    #: Every value still admitted, ordered by support, best first.
    #:
    #: Present on a NARROWED verdict by definition, and OPTIONAL on a DECIDED
    #: one — where it carries the contest the winner won, which is what lets a
    #: later consumer see that a decision was close without re-deriving it.
    candidates: tuple = ()

    margin: float | None = None
    supersedes: str | None = None

    #: This revision's cause DEPENDS ON the value being revised, and that is
    #: declared, bounded and single-pass. (Sean's call, 2026-09-09.)
    #:
    #: ⚠️⚠️ THE ONE EXEMPTION FROM THE FIXPOINT GUARD, AND IT IS PER-VERDICT
    #: RATHER THAN GLOBAL SO IT CANNOT SPREAD BY ACCIDENT.
    #:
    #: The guard refuses any revision reachable from its own cause. That is
    #: right for a genuine fixpoint and too strict for the pipeline's ONE
    #: sanctioned loop: durations vote the meter, then the meter re-reads the
    #: durations. UNROLLED that is a straight line -- `duration_v1 -> meter ->
    #: duration_v2` -- and it runs once and stops; `transcribe` has run
    #: exactly this loop for as long as the meter has been read, on the stated
    #: rule "vote once, repair once".
    #:
    #: ⚠️ WHAT MAKES IT SAFE IS THE BOUND, NOT THIS FLAG. `reconcile_duration`
    #: searches only the levels a note ADMITS, changes at most ONE note, the
    #: corrected bar must land EXACTLY on the meter, and the answer must be
    #: UNIQUE -- so it cannot iterate even in principle. A rule that cannot
    #: state such a bound must not set this.
    single_pass_revision: bool = False

    #: What the decision computed on its way to the answer -- the clef's per
    #: candidate scores, the meter's agreement share, ownership's
    #: `would_win_on_distance`.
    #:
    #: ⚠️ ADDED 2026-09-07 AFTER A TEST FOUND IT MISSING. `Ruling.detail` was
    #: filled by three decisions and DROPPED by the harness, so every one of
    #: those numbers was computed and thrown away -- the exact failure this
    #: architecture exists to stop, occurring inside it. Found because a test
    #: asserted on a field that did not exist; fixed in the code rather than
    #: the test.
    detail: Mapping[str, Any] = field(default_factory=dict)

    @property
    def claim(self) -> str:
        """What kind of claim this verdict's VALUE makes -- see `CLAIM`.

        ⚠️ A verdict is not automatically `CLAIM.INTERPRETATION`. The claim is
        a property of the QUANTITY, and the two questions come apart: an
        INTERPRETATION is a value whose ancestry is other rows, while "this
        row was produced in ADJUDICATE" is already on the record structurally
        (it is a `Verdict` and not an `Observation`). Keying the field on the
        row type would have made it a second, weaker copy of that fact.

        ⚠️ Derived and not serialised, for the reason `Observation.claim`
        gives at length.
        """
        return claim_of(self.quantity)

    def __post_init__(self) -> None:
        if self.outcome is Outcome.ABSTAINED:
            if self.value is not None:
                raise ValueError(
                    "an ABSTAINED verdict must carry value=None; "
                    "a decision that has a value has not abstained")
            if self.candidates:
                raise ValueError(
                    "an ABSTAINED verdict may not carry candidates -- a "
                    "decision holding survivors has NARROWED, not abstained, "
                    "and collapsing the two throws away the narrowing")
        if self.outcome is Outcome.DECIDED and self.value is None:
            raise ValueError(
                "a DECIDED verdict must carry a value; "
                "use Outcome.ABSTAINED to say 'I have no answer'")
        if self.outcome is Outcome.NARROWED:
            if self.value is not None:
                raise ValueError(
                    "a NARROWED verdict must carry value=None -- if one "
                    "candidate won, the outcome is DECIDED")
            if len(self.candidates) < 2:
                raise ValueError(
                    "a NARROWED verdict needs at least two candidates; with "
                    "one it has DECIDED and with none it has ABSTAINED")

    def to_json(self, lazy_basis: bool = False) -> dict:
        # ROADMAP 2.249: `lazy_basis` hands an ADJUDICATE verdict's `LazyBasis` through unspelled (the CLI's streamed
        # writer and the exporter read it as the list); every other caller gets the list, as before.
        return {"id": self.id, "subject": self.subject.to_key(),
                "quantity": self.quantity, "outcome": self.outcome.value,
                "value": self.value, "decider": self.decider,
                "reason": self.reason, "considered": list(self.considered),
                "used": list(self.used),
                "missing": list(self.missing), "declined": list(self.declined),
                "excluded": [list(e) for e in self.excluded],
                "correlated": [sorted(g) for g in self.correlated],
                "candidates": [c.to_json() for c in self.candidates],
                "basis": (self.basis if lazy_basis and isinstance(self.basis, LazyBasis) else list(self.basis)),
                "margin": self.margin,
                "supersedes": self.supersedes, "detail": dict(self.detail),
                # ROADMAP 2.249 m8 (format 2): the basis is derived from `considered`; the file writer leaves `basis` out
                **({"basis_from": "considered"} if self._basis_is_derived() else {})}

    def _basis_is_derived(self) -> bool:
        b = self.basis
        return isinstance(b, LazyBasis) and b.considered == tuple(self.considered)


Row = Union[Observation, Abstention, Verdict]


# ─────────────────────────────────────────────────────────────────────────────
# The log
# ─────────────────────────────────────────────────────────────────────────────


#: ⚠️ ROADMAP 2.249 m8 (Sean 2026-11-02, "change the record format"): the record FILE format. 1 (no `format` key):
#: every verdict's `basis` is spelled out. 2: an ADJUDICATE verdict carries `basis_from: "considered"` and NO `basis` --
#: its basis is `considered` plus each considered row's closure, derived when read (`record_io.load_record` attaches it;
#: in memory, `LazyBasis`). Every other row's `basis` is stored as before.
RECORD_FORMAT = 2


#: ROADMAP 2.249: the closure memo holds at most this many ids in all (~2-3 GB of frozensets), least recently used
#: out first. Speed only.
CLOSURE_MEMO_MAX_IDS = 60_000_000

#: ROADMAP 2.770: the direct-rows memo (`Log.direct`) holds at most this many ids in all, then starts again. Speed only.
DIRECT_MEMO_MAX_IDS = 5_000_000


class AlreadyAdjudicated(RuntimeError):
    """A second verdict on one (subject, quantity) without `revises=`.

    This is how the single-pass regime becomes a property of the machine
    rather than a promise. All three of the existing pipeline's propagations
    are single-pass -- no `while`, no repeat-until-stable -- and this design
    keeps that. A decision that genuinely must revise an earlier one declares
    `revises=` and carries a bound, on the model of
    `_reconcile_measure_to_meter`: re-read a beam level by +/-1 ONLY, the bar
    must land EXACTLY on the meter, the answer must be UNIQUE, single-voice
    measures only, and never add, delete or re-pitch a note.
    """


class UphillConsequence(RuntimeError):
    """A verdict tried to supersede one that is in its own `basis`.

    That is the fixpoint, refused mechanically. This project has twice
    declined to build a convergence argument; the harness makes declining the
    default. If you hit this, do not build a fixpoint -- record the tension.
    """


#: ROADMAP 2.157. Every row id a `Log` hands out is `<prefix>:<counter>`, and
#: these are the ONLY prefixes: an Observation, an Abstention, a Verdict.
#: `Log._next_id` refuses any other, so the grammar below cannot drift from the
#: ids the log writes. It exists for code that must find the ids a row CARRIES
#: (in `detail`, in `value`) without a hand-kept list of key names: a replay
#: that renumbers rows (`review.rerun.rebuild_gather`) has to re-point every
#: one, and a key list missed `stem_row_id`/`beam_row_id` once already.
#: ⚠️ A FRAME IS NOT AN ID: `cell:0` has the same shape and another prefix.
ROW_ID_PREFIXES = ("obs", "abs", "vrd")


def is_row_id(x: Any) -> bool:
    """True when `x` is spelled as a row id this module's `Log` writes."""
    if not isinstance(x, str):
        return False
    prefix, sep, n = x.partition(":")
    return bool(sep) and prefix in ROW_ID_PREFIXES and n.isdigit()


class Log:
    """Append-only. There is no `update`, no `set`, and no `del`.

    "The current clef" is a QUERY over this log, never a stored field, which
    is why nothing here can go stale the way `clef_final` (9 of 20 stale),
    `key_signature_final` (19 of 26) and `time_signature_final` (no keeper at
    all) did. A value must be re-maintained by every later writer; an event
    describes a moment and cannot be wrong later.
    """

    __slots__ = ("_obs", "_abs", "_vrd", "_by_subject", "_n", "_frozen",
                 "_quantity_version", "_desc_index_cache", "_desc_result_cache", "_rows_cache",
                 "_desc_index_builds", "_desc_result_builds", "_desc_result_hits",
                 "_closure_cache", "_qic_cache", "_subjects_cache", "_desc_prefix_cache",
                 "_subject_keys", "_closure_memo_ids", "_direct_cache", "_direct_memo_ids")

    def __init__(self) -> None:
        self._obs: dict[str, Observation] = {}
        self._abs: dict[str, Abstention] = {}
        self._vrd: dict[str, Verdict] = {}
        # (quantity, subject_key) -> list of row ids, in emission order
        self._by_subject: dict[tuple[str, str], list[str]] = {}
        self._n = 0
        self._frozen = False
        # ── SELF_AND_DESCENDANTS memoisation (roadmap 1.2) ───────────────────
        #
        # `_ids`'s descendants branch used to re-scan EVERY entry of
        # `_by_subject` -- across every quantity, not just the one asked for
        # -- on every single call, because "descendants are not enumerable"
        # was read as "so don't bother indexing". Measured on the Litolff
        # shared record: `adjudicate_arc_owner` alone issues one such call
        # per arc (779 of them) asking for `Q.GLYPH_BOX` at its own system,
        # and every one of those 779 calls re-scanned the full ~45,000-row
        # table and re-parsed every matching subject key with
        # `Subject.from_key`, even though the SAME ~100-170 arcs of one
        # system ask the SAME question with the SAME answer every time.
        #
        # `_quantity_version` counts writes PER QUANTITY (bumped in
        # `_index`), so a cache keyed on it is invalidated exactly when it
        # must be and not a moment sooner or later -- correct whether or not
        # a decision happens to read its own quantity's descendants mid-run,
        # which is a case nobody enumerated and this does not need to trust.
        # `_desc_index_cache[quantity]` is the (quantity-filtered index,
        # version-at-build) pair; `_desc_result_cache[(quantity, subject_key)]`
        # is the fully-resolved, ALREADY-FLATTENED answer for one exact
        # descendants query, so the Nth arc of a system is an O(1) dict hit
        # against the N-1th's answer rather than a fresh scan.
        self._quantity_version: dict[str, int] = {}
        self._desc_index_cache: dict[str, tuple[int, dict[str, tuple["Subject", list[str]]]]] = {}
        self._desc_result_cache: dict[tuple[str, str], tuple[int, tuple[str, ...]]] = {}
        #: ROADMAP 2.770: `rows` of a wider scope, by (quantity, subject key, scope), with the quantity's count at build.
        self._rows_cache: dict[tuple, tuple] = {}
        self._direct_cache: dict[str, frozenset] = {}     # ROADMAP 2.770: `direct`, by row id (a row never changes)
        self._direct_memo_ids = 0
        # exposed for tests / the roadmap-1.2 profile, never read by a
        # decision: how many times the expensive paths actually ran.
        self._desc_index_builds: dict[str, int] = {}
        self._desc_result_builds = 0
        self._desc_result_hits = 0
        # ⚠️ ROADMAP 2.6c. Per quantity, every ids list filed under a subject
        # AND each of its ancestors, keyed by the ancestor's key, in the same
        # order `_descendants_index` holds them -- so a descendants query at a
        # NEW coarse subject is a dict lookup, not a containment test against
        # every subject of the quantity. Measured before it: one first query
        # per CELL against Litolff's 37,390 `Q.GLYPH_BOX` subjects cost 18 ms,
        # and `glyph_owner`'s ledger reading asks it for every contested
        # cell. Same version key as the index it is built from.
        self._desc_prefix_cache: dict[str, tuple[int, dict[str, list[str]]]] = {}
        # `closure(row_id)` is a pure function of `row.basis`, which is set
        # once at row creation and never mutated (append-only log, no
        # `update`), so memoising it by id needs no invalidation at all --
        # unlike the descendants cache above, there is no version to track.
        # It is read from BOTH `Evidence._admit`'s circularity filter and
        # `Evidence.correlated_groups()`'s pairwise walk, and was being
        # recomputed by a fresh BFS on every single call to either.
        self._closure_cache: "collections.OrderedDict[str, frozenset[str]]" = __import__("collections").OrderedDict()
        self._closure_memo_ids = 0          # ROADMAP 2.249: ids held by the closure memo (capped)
        self._qic_cache: dict[str, "frozenset[str]"] = {}
        #: ⚠️ `subjects()` WALKS EVERY INDEX KEY AND PARSES EACH ONE, so a
        #: decision calling it once per subject is quadratic in the record.
        #: Measured: `adjudicate_system_key` calls it once per SYSTEM, and on
        #: the Breitkopf whole-movement record that took ADJUDICATE from
        #: minutes to over an hour. The answer is a pure function of
        #: `_by_subject`, so it is cached and cleared on every write.
        self._subjects_cache: dict[str, tuple] = {}
        #: every subject key any row is filed under (see `_index`).
        self._subject_keys: set = set()

    # ── writing ─────────────────────────────────────────────────────────────

    def _next_id(self, prefix: str) -> str:
        if prefix not in ROW_ID_PREFIXES:
            raise ValueError(f"row id prefix {prefix!r} is not one of "
                             f"ROW_ID_PREFIXES {ROW_ID_PREFIXES}")
        self._n += 1
        return f"{prefix}:{self._n:06d}"

    def _index(self, quantity: str, subject: Subject, row_id: str) -> None:
        skey = subject.to_key()
        self._by_subject.setdefault((quantity, skey), []).append(row_id)
        # ⚠️ Bumped on EVERY write to this quantity -- an Observation in
        # GATHER, an Abstention, or a Verdict recorded later in ADJUDICATE --
        # so a SELF_AND_DESCENDANTS cache keyed on this counter is correct
        # whether the quantity is GATHER-frozen (the common case) or is being
        # written progressively by the decision that owns it.
        self._quantity_version[quantity] = self._quantity_version.get(quantity, 0) + 1
        # ⚠️ A new row may introduce a subject nothing had filed under, so the
        # subject cache is cleared here rather than being versioned: it is
        # rebuilt at most once per kind per stage.
        # ⚠️ ONLY a subject key nothing was filed under can change `subjects()`
        # (it is a function of the SET of keys, not of the rows). Clearing on
        # every write made a decision that asks once per subject AND writes a
        # verdict per subject quadratic: `_owner_from_staves` asked for every
        # staff of the document per head, and each glyph_owner verdict wiped
        # the cache (Litolff p3: 35 s for 314 heads, 0.1 s with the flag off).
        if skey not in self._subject_keys:
            self._subject_keys.add(skey)
            if self._subjects_cache:
                self._subjects_cache.clear()

    def observe(self, subject: Subject, quantity: str, value: Any, *,
                reader: str, frame: str, score: float | None = None,
                derived_from: Sequence[str] = (),
                **detail: Any) -> Observation:
        """Record a measurement.

        ⚠️ `value` is required and positional. There is deliberately no
        `observe_if(...)` and no default: a reader that has nothing to say
        calls `abstain`, which forces it to say WHY.

        ⚠️ `derived_from` is for rows that come from an EXTERNAL document
        rather than from this raster -- a dossier's clef, a catalog roster's
        instrument. It is what stops one external source being counted twice
        when two of its descendants both reach a decision. A row read off the
        page leaves it empty.
        """
        if self._frozen:
            raise RuntimeError("the log is frozen; GATHER is over")
        Q.check(quantity, "quantity")
        READERS.check(reader, "reader")
        # ⚠️ THE CLAIM KIND IS CHECKED AT THE WRITE, not at serialisation.
        # `Observation.claim` derives it, so a quantity with no declaration --
        # or a reader missing from a split one -- would otherwise raise the
        # first time somebody READ the field, arbitrarily far from the gather
        # site that produced the row and quite possibly never. Asking here
        # makes it fail on the run that introduces it, with the reader in
        # hand.
        claim_of(quantity, reader)
        for rid in derived_from:
            if self.row(rid) is None:
                raise ValueError(
                    f"derived_from names {rid!r}, which is not in this log. "
                    f"An external fact's descendants must carry the row they "
                    f"came from, or the correlation check cannot see them as "
                    f"one signal.")
        row = Observation(self._next_id("obs"), subject, quantity, value,
                          reader, frame, score, dict(detail),
                          tuple(derived_from))
        self._obs[row.id] = row
        self._index(quantity, subject, row.id)
        return row

    def abstain(self, subject: Subject, quantity: str, *, reader: str,
                frame: str, reason: str, **detail: Any) -> Abstention:
        """Record that a reader looked and declined. `reason` is required."""
        if self._frozen:
            raise RuntimeError("the log is frozen; GATHER is over")
        Q.check(quantity, "quantity")
        READERS.check(reader, "reader")
        ABSTAIN.check(reason, "abstention reason")
        row = Abstention(self._next_id("abs"), subject, quantity, reader,
                         frame, reason, dict(detail))
        self._abs[row.id] = row
        self._index(quantity, subject, row.id)
        return row

    def record(self, verdict: Verdict) -> Verdict:
        """Append a verdict. Enforces the single-pass regime."""
        prior = self.verdict(verdict.quantity, verdict.subject)
        if prior is not None and verdict.supersedes != prior.id:
            raise AlreadyAdjudicated(
                f"{verdict.quantity} on {verdict.subject.to_key()} is already "
                f"decided by {prior.decider} ({prior.id}). A second "
                f"adjudication must declare revises= and carry a bound.")
        if verdict.supersedes is not None:
            # ⚠️ THE SUPERSEDED VERDICT IS EXCLUDED FROM ITS OWN CHECK, and
            # getting this wrong made the guard forbid the one thing the
            # architecture explicitly permits.
            #
            # A REVISION READS WHAT IT REVISES -- `reconcile_duration` takes
            # the old duration's `written` value and re-reads its beam level,
            # so the old verdict is necessarily in the new one's basis. The
            # first version of this check refused exactly that, which meant
            # the single bounded loop in the pipeline could never fire.
            #
            # THE REAL FIXPOINT is deriving the new value through something
            # that itself DEPENDS ON the old one: if the meter had been voted
            # out of these very durations, then meter -> duration -> meter is
            # a cycle and no bound saves it. So the test is whether the
            # superseded verdict reappears in the closure of the OTHER inputs.
            others = tuple(b for b in verdict.basis if b != verdict.supersedes)
            reachable = set()
            for rid in others:
                reachable |= self.closure(rid)
            if verdict.supersedes in reachable and \
                    not verdict.single_pass_revision:
                raise UphillConsequence(
                    f"{verdict.id} supersedes {verdict.supersedes}, and reaches "
                    f"it again through its other inputs. That is a fixpoint -- "
                    f"the new value was derived through something that depends "
                    f"on the value it replaces. Do not build one; record the "
                    f"tension and escalate. If the loop is genuinely SINGLE "
                    f"PASS and the rule's bound makes iteration impossible, "
                    f"the rule may declare single_pass=True -- deliberately, "
                    f"and per rule.")
        self._vrd[verdict.id] = verdict
        self._index(verdict.quantity, verdict.subject, verdict.id)
        return verdict

    def freeze(self) -> None:
        """End GATHER. After this no measurement may be added, so every
        decision in ADJUDICATE sees the same frozen record -- which is what
        makes 'the info flows in any direction' safe rather than merely
        permitted, and what makes adjudication order free."""
        self._frozen = True

    @property
    def frozen(self) -> bool:
        return self._frozen

    # ── reading ─────────────────────────────────────────────────────────────

    def _ids(self, quantity: str, subject: Subject,
             scope: Scope) -> Iterator[str]:
        if scope is Scope.EXACT:
            yield from self._by_subject.get((quantity, subject.to_key()), ())
            return
        if scope is Scope.SELF_AND_ANCESTORS:
            wanted = (subject,) + subject.ancestors()
            for sub in wanted:
                yield from self._by_subject.get((quantity, sub.to_key()), ())
            return
        # SELF_AND_DESCENDANTS -- descendants are not enumerable from the
        # subject alone, so this still has to look at every SUBJECT the
        # quantity was ever filed on. What it no longer does is look at
        # every subject of every OTHER quantity too, or re-parse the same
        # subject keys and re-run the same containment test for a query this
        # log has already answered.
        yield from self._descendants_ids(quantity, subject)

    def _descendants_index(
        self, quantity: str,
    ) -> dict[str, tuple["Subject", list[str]]]:
        """Every (subject, ids) pair ever filed under `quantity`, keyed by
        the subject's own `to_key()`, memoised on this quantity's write
        count so a write to any OTHER quantity can never stale it and a
        write to THIS one always does.

        Building this once per quantity (rather than once per query) is what
        turns 779 arcs' worth of `Q.GLYPH_BOX` descendant queries on one
        Litolff record from ~779 scans of the whole ~45,000-row table into
        one scan of its ~8,486 `glyph_box` rows.
        """
        version = self._quantity_version.get(quantity, 0)
        cached = self._desc_index_cache.get(quantity)
        if cached is not None and cached[0] == version:
            return cached[1]
        index: dict[str, tuple[Subject, list[str]]] = {}
        for (q, key), ids in self._by_subject.items():
            if q == quantity:
                index[key] = (Subject.from_key(key), ids)
        self._desc_index_cache[quantity] = (version, index)
        self._desc_index_builds[quantity] = self._desc_index_builds.get(quantity, 0) + 1
        return index

    def _descendants_by_ancestor(self, quantity: str) -> dict[str, list[str]]:
        """`{subject_or_ancestor_key: ids}` over `_descendants_index`, in its
        order -- exactly the lists `subject.contains(sub)` would select, since
        `X.contains(S)` is `X == S or X in S.ancestors()`.
        `test_staged_record.TestDescendantsCache.test_matches_the_naive_full_
        scan_on_a_populated_log` holds it against the original full scan."""
        version = self._quantity_version.get(quantity, 0)
        cached = self._desc_prefix_cache.get(quantity)
        if cached is not None and cached[0] == version:
            return cached[1]
        by_anc: dict[str, list[str]] = {}
        for sub_obj, ids in self._descendants_index(quantity).values():
            by_anc.setdefault(sub_obj.to_key(), []).extend(ids)
            for anc in sub_obj.ancestors():
                by_anc.setdefault(anc.to_key(), []).extend(ids)
        self._desc_prefix_cache[quantity] = (version, by_anc)
        return by_anc

    def _descendants_ids(self, quantity: str, subject: Subject) -> tuple[str, ...]:
        """The flattened, ORDER-PRESERVING answer for one exact descendants
        query, memoised so the Nth subject asking the SAME (quantity,
        ancestor) question -- the common case, since a decision iterates
        many fine subjects under a handful of coarse ones -- reuses the
        (N-1)th's answer outright instead of re-testing containment against
        every candidate again.
        """
        version = self._quantity_version.get(quantity, 0)
        key = (quantity, subject.to_key())
        cached = self._desc_result_cache.get(key)
        if cached is not None and cached[0] == version:
            self._desc_result_hits += 1
            return cached[1]
        result = tuple(self._descendants_by_ancestor(quantity).get(
            subject.to_key(), ()))
        self._desc_result_cache[key] = (version, result)
        self._desc_result_builds += 1
        return result

    def rows(self, quantity: str, subject: Subject, *,
             scope: Scope = Scope.EXACT) -> tuple[Observation, ...]:
        store = self._obs
        if scope is Scope.EXACT:      # ROADMAP 2.770, SPEED ONLY: the common query, without a generator over another
            ids = self._by_subject.get((quantity, subject.to_key()))
            if ids is None:
                return ()
            return tuple([store[i] for i in ids if i in store])
        # ROADMAP 2.770, SPEED ONLY: a wider query is kept until the next row of this quantity is filed (`_index` bumps
        # the count); a decision on every head of a cell asks for the whole cell's rows each time.
        version = self._quantity_version.get(quantity, 0)
        key = (quantity, subject.to_key(), scope)
        kept = self._rows_cache.get(key)
        if kept is None or kept[0] != version:
            kept = self._rows_cache[key] = (
                version, tuple([store[i] for i in self._ids(quantity, subject, scope) if i in store]))
        else:
            self._desc_result_hits += 1      # a repeated query answered without walking the subjects again
        return kept[1]

    def refusals(self, quantity: str, subject: Subject, *,
                 scope: Scope = Scope.EXACT) -> tuple[Abstention, ...]:
        store = self._abs
        if scope is Scope.EXACT:      # ROADMAP 2.770, SPEED ONLY: the common query, without a generator over another
            ids = self._by_subject.get((quantity, subject.to_key()))
            if ids is None:
                return ()
        else:
            ids = self._ids(quantity, subject, scope)
        return tuple([store[i] for i in ids if i in store])

    def verdicts(self, quantity: str, subject: Subject, *,
                 scope: Scope = Scope.EXACT) -> tuple[Verdict, ...]:
        store = self._vrd
        if scope is Scope.EXACT:      # ROADMAP 2.770, SPEED ONLY: the common query, without a generator over another
            ids = self._by_subject.get((quantity, subject.to_key()))
            if ids is None:
                return ()
        else:
            ids = self._ids(quantity, subject, scope)
        return tuple([store[i] for i in ids if i in store])

    def verdict(self, quantity: str, subject: Subject) -> Verdict | None:
        """The CURRENT verdict: the last one not superseded by a later one.

        There is no cached copy of this anywhere, which is the point.
        """
        found = self.verdicts(quantity, subject)
        if not found:
            return None
        superseded = {v.supersedes for v in found if v.supersedes}
        live = [v for v in found if v.id not in superseded]
        return live[-1] if live else found[-1]

    def state(self, quantity: str, subject: Subject, *,
              scope: Scope = Scope.EXACT) -> State:
        """⚠️ The three-state answer. A consumer that treats DECLINED and
        ABSENT alike has thrown away the reason a reader gave."""
        if self.rows(quantity, subject, scope=scope):
            return State.READ
        if self.refusals(quantity, subject, scope=scope):
            return State.DECLINED
        return State.ABSENT

    def row(self, row_id: str) -> Row | None:
        return self._obs.get(row_id) or self._abs.get(row_id) or self._vrd.get(row_id)

    def all_verdicts(self) -> tuple[Verdict, ...]:
        """Every verdict in the log, superseded ones included.

        ⚠️ Unlike `verdict()` this does NOT resolve supersession -- it is for
        asking what the log CONTAINS (coverage, blind spots), not what it
        currently concludes. A consumer that wants the live answer per subject
        must go through `verdict()`.
        """
        return tuple(self._vrd.values())

    def rows_of(self, quantities: Sequence[str]) -> Iterator[Row]:
        """Every row (reading, refusal or verdict) of the named quantities, grouped by quantity and subject -- NOT in
        the order filed (ROADMAP 2.770: `all_rows` filtered by quantity, without the walk over every other row)."""
        for q in dict.fromkeys(quantities):
            for _sub, ids in self._descendants_index(q).values():
                for i in ids:
                    yield self.row(i)

    def all_rows(self) -> tuple[Row, ...]:
        return tuple(self._obs.values()) + tuple(self._abs.values()) + \
            tuple(self._vrd.values())

    def subjects(self, kind: Kind) -> tuple[Subject, ...]:
        """Every subject of `kind` the log holds, in reading order.

        ⚠️ CACHED, AND THE CACHE IS NOT AN OPTIMISATION DETAIL. This walks
        EVERY index key and parses each one, so a decision that asks once per
        subject is quadratic in the size of the record: `adjudicate_system_key`
        asks once per SYSTEM, and on the Breitkopf whole-movement record that
        alone took ADJUDICATE from minutes to over an hour. The result is a
        pure function of `_by_subject`, which `_index` clears on every write,
        so the cache cannot go stale -- and ADJUDICATE reads a FROZEN log, so
        in the stage where it matters it is computed exactly once per kind.
        """
        hit = self._subjects_cache.get(kind.value)
        if hit is not None:
            return hit
        seen: dict[str, Subject] = {}
        for _q, key in self._by_subject:
            sub = Subject.from_key(key)
            # ROADMAP 2.198: a STROKE (`Q.STROKE`, a glyph subject numbered from `STROKE_GLYPH_BASE`) is a measurement, not a mark: no
            # EVALUATE / ADJUDICATE / INFER rule is asked about it (measured: walking 13,441 of them put +11.9 MB of "skipped: cause_absent"
            # lines into a 2-page record). Only the stroke itself is passed over; its cell, staff, ... are listed as ever, and its rows stay
            # readable by quantity. A flag-off record holds no such subject, so nothing there changes.
            if kind is Kind.GLYPH and sub.glyph is not None and STROKE_GLYPH_BASE <= sub.glyph < HUMAN_GLYPH_BASE_FLOOR:
                continue
            anc = sub.at(kind)
            if anc is not None:
                seen[anc.to_key()] = anc
        out = tuple(sorted(seen.values()))
        self._subjects_cache[kind.value] = out
        return out

    # ── provenance ──────────────────────────────────────────────────────────

    def closure(self, row_id: str) -> frozenset[str]:
        """Every row id `row_id` transitively rests on, including itself.

        Cheap because an Observation's basis is empty by definition, so the
        walk always terminates at the raster. Memoised (roadmap 1.2): a
        row's `basis` never changes once the row exists, so the result for a
        given `row_id` is fixed for the log's whole lifetime -- there is
        nothing to invalidate. `Evidence.correlated_groups()` and
        `Evidence._admit`'s circularity filter both call this once per
        (row, row) pair they examine, so the SAME id's closure was being
        walked from scratch dozens of times over on a single decision.
        """
        memo = self._closure_cache
        cached = memo.get(row_id)
        if cached is not None:
            memo.move_to_end(row_id)
            return cached
        out: set[str] = set()
        stack = [row_id]
        while stack:
            rid = stack.pop()
            if rid in out:
                continue
            sub = memo.get(rid)
            if sub is not None:          # ROADMAP 2.249, SPEED ONLY: a memoised closure below this row is added whole
                memo.move_to_end(rid)
                out |= sub
                continue
            out.add(rid)
            row = self.row(rid)
            if row is not None:
                stack.extend(self._edges(row))
        result = frozenset(out)
        # ROADMAP 2.249: a pure memo, bounded by ids held, LEAST RECENTLY USED out first. The rows every closure passes
        # through (a document-wide key / clef / staff identity verdict) are used on every walk, so they stay and each
        # new closure is its own few rows plus theirs. (Clearing the whole memo at the cap instead -- m4 -- threw them
        # out every time: the 27-page INFER took 11,689 s.) No answer changes.
        memo[row_id] = result
        self._closure_memo_ids += len(result)
        while self._closure_memo_ids > CLOSURE_MEMO_MAX_IDS and len(memo) > 1:
            _k, old_set = memo.popitem(last=False)
            self._closure_memo_ids -= len(old_set)
        return result

    def direct(self, row: Row) -> frozenset:
        """ROADMAP 2.770, SPEED ONLY: `_edges(row)` as a set, made once per row."""
        kept = self._direct_cache.get(row.id)
        if kept is None:
            kept = frozenset(self._edges(row))
            if self._direct_memo_ids > DIRECT_MEMO_MAX_IDS:
                self._direct_cache.clear()
                self._direct_memo_ids = 0
            self._direct_cache[row.id] = kept
            self._direct_memo_ids += len(kept)
        return kept

    def closure_of_many(self, row_ids: Sequence[str]) -> set:
        """ROADMAP 2.249: the union of `closure(r)` for every `r` in `row_ids`, as a new set -- one walk that takes each
        memoised closure it meets whole, rather than one memo lookup and one set union per id (a `LazyBasis` is spelled
        this way; its `considered` runs to hundreds of ids). Memoises nothing of its own. Same set."""
        memo = self._closure_cache
        out: set = set()
        stack = []
        for rid in row_ids:      # a verdict's closure is worth keeping (others rest on it too); a reading's is itself
            if rid in out:
                continue
            row = self.row(rid)
            if isinstance(row, Verdict):
                out |= self.closure(rid)
            else:
                stack.append(rid)
        while stack:
            rid = stack.pop()
            if rid in out:
                continue
            sub = memo.get(rid)
            if sub is not None:
                memo.move_to_end(rid)
                out |= sub
                continue
            out.add(rid)
            row = self.row(rid)
            if row is not None:
                stack.extend(self._edges(row))
        return out

    @staticmethod
    def _edges(row) -> Sequence[str]:
        """The rows `row` rests on DIRECTLY: an ADJUDICATE verdict's `considered` (its `LazyBasis` is their closure),
        any other row's `basis`. `closure` walks these; the set it reaches is the one the spelled-out basis held."""
        b = row.basis
        return b.considered if isinstance(b, LazyBasis) else b

    def release_closure_memo(self, *, quantities: bool = False) -> int:
        """⚠️ ROADMAP 2.249 (memory, reads nothing): drop the `closure` memo.

        A pure function of the append-only `basis` graph, so dropping it changes no answer -- the next call builds the
        same set again. It was the largest thing ADJUDICATE built besides the verdicts (a verdict's closure is its whole
        ~10^4-id basis again, as a frozenset) and it was kept for every row of every page to the end of the run, so
        `adjudicate.run` lets go of it after each quantity. `_qic_cache` (a few quantity names a row) is kept: it is
        small and it is what `Evidence._admit` asks on every row -- unless `quantities`, which the pipeline passes once
        the last stage has run. Returns the number of closures dropped."""
        n = len(self._closure_cache)
        self._closure_cache.clear()
        self._closure_memo_ids = 0
        if quantities:
            self._qic_cache.clear()
            self._direct_cache.clear()      # ROADMAP 2.770: both are pure functions of the log, rebuilt on the next ask
            self._direct_memo_ids = 0
            self._rows_cache.clear()
        return n

    def quantities_in_closure(self, row_id: str) -> frozenset[str]:
        # SPEED ONLY (lane-brahms-1007-worse-and-slow): memoised like `closure`
        # (a row's basis never changes), 3.6M calls on three Brahms pages.
        # ROADMAP 2.249: the quantities of a closure are the row's own plus those of each row it rests on directly --
        # the same set, found without spelling out the closure (which is document-sized for a verdict that consulted
        # a document-wide one). Iterative, post-order, memoised per row as before.
        memo = self._qic_cache
        cached = memo.get(row_id)
        if cached is not None:
            return cached
        stack = [(row_id, False)]
        on_path: set = set()
        while stack:
            rid, done = stack.pop()
            if rid in memo:
                continue
            row = self.row(rid)
            if row is None:
                memo[rid] = frozenset()
                continue
            edges = self._edges(row)
            if not done:
                if rid in on_path:
                    raise RuntimeError(f"basis cycle through {rid}")
                on_path.add(rid)
                stack.append((rid, True))
                stack.extend((e, False) for e in edges if e not in memo)
                continue
            on_path.discard(rid)
            acc = {row.quantity}
            for e in edges:
                acc |= memo[e]
            memo[rid] = frozenset(acc)
        return memo[row_id]

    # ── serialisation ───────────────────────────────────────────────────────

    def to_json(self, lazy_basis: bool = False) -> dict:
        """`lazy_basis` (ROADMAP 2.249): ADJUDICATE verdicts keep their `LazyBasis` -- spelled out, all at once, the
        whole movement's bases were the run's 56 GB peak -- for a consumer that reads it as the list it stands for
        (`record_io.dump_to_file`, the exporter). Off, every basis is a list, exactly as before."""
        return {
            "format": RECORD_FORMAT,       # ROADMAP 2.249 m8: see RECORD_FORMAT
            "observations": [o.to_json() for o in self._obs.values()],
            "abstentions": [a.to_json() for a in self._abs.values()],
            "verdicts": [v.to_json(lazy_basis) for v in self._vrd.values()],
            "counts": {"observations": len(self._obs),
                       "abstentions": len(self._abs),
                       "verdicts": len(self._vrd)},
        }

    def summary(self) -> dict:
        """Per-quantity counts, for a human skimming a run.

        Deliberately reports abstentions BESIDE observations rather than as a
        shortfall: a quantity with 0 observations and 400 abstentions is a
        reader working correctly on material it cannot read, and a quantity
        with 0 of both is a reader that never ran. Those are different
        problems and a single "coverage" number hides which one you have.
        """
        out: dict[str, dict[str, int]] = {}
        for o in self._obs.values():
            out.setdefault(o.quantity, {}).setdefault("read", 0)
            out[o.quantity]["read"] += 1
        for a in self._abs.values():
            out.setdefault(a.quantity, {}).setdefault("declined", 0)
            out[a.quantity]["declined"] += 1
        for v in self._vrd.values():
            key = "decided" if v.outcome is Outcome.DECIDED else "abstained"
            out.setdefault(v.quantity, {}).setdefault(key, 0)
            out[v.quantity][key] += 1
        return {k: out[k] for k in sorted(out)}
