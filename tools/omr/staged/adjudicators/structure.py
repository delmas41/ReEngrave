"""Structure — systems, families, bars, ordinals.

Everything here rests on MEASUREMENTS whose only ancestor is the raster, so
no provenance question can arise and the circularity filter has nothing to
do. That is exactly why the design put grouping first.
"""

from __future__ import annotations

import os
from typing import Dict, List, Optional, Tuple

from ..adjudicate import Checkable, Evidence, Mode, Ruling, decision
from .. import geometry as _geom
from ..record import Kind, Q, Scope, State, Subject

# ─────────────────────────────────────────────────────────────────────────────
# ⚠️ ASSUMED CONSTANTS. None of these is measured. See ASSUMPTIONS.md.
# ─────────────────────────────────────────────────────────────────────────────

#: A brace means ONE PLAYER reading two staves. These are the families that
#: do that. (A-GROUP-2)
BRACE_FAMILIES = frozenset({"keyboard", "harp"})


@decision(
    quantity=Q.SYSTEM_MEMBERSHIP,
    checkable=Checkable.MIXED,
    checked_by=(
        "cross-staff measure count: every staff of a system prints the SAME number of bars",
        "a systemic barline crosses every staff of the system at one x",
    ),
    implicates=(Q.SYSTEM_MEMBERSHIP, Q.MEASURE_PARTITION, Q.BARLINE_COLUMN),
    composed_from=(Q.GAP_BRIDGING, Q.SYSTEMIC_COLUMN),
    scope=Kind.SYSTEM,
    wants=(Q.SYSTEM_STAFF_COUNT, Q.GAP_BRIDGING),
    reasons=("counted", "no_evidence"),
)
def adjudicate_system_membership(ev: Evidence) -> Ruling:
    """Which staves belong to this system.

    Today's rule (connectivity veto over gap distance) already runs in GATHER
    -- `assign_systems` decides it while measuring. This records the result
    so the rest of the pipeline addresses a decided fact rather than a field.
    """
    rows = ev.rows(Q.SYSTEM_STAFF_COUNT)
    if not rows:
        return Ruling.abstain("no_evidence")
    return Ruling(value=int(rows[-1].value), reason="counted",
                  used=tuple(r.id for r in rows))


@decision(
    quantity=Q.SYSTEM_STAFF_COUNT,
    checkable=Checkable.MIXED,
    checked_by=(
        "the count may not EXCEED the work roster -- a page cannot print an instrument the work has not got",
        "across systems of one page the count is equal, or a subset explained by tacet staves",
    ),
    implicates=(Q.SYSTEM_STAFF_COUNT, Q.SYSTEM_MEMBERSHIP, Q.STAFF_LINES),
    composed_from=(Q.STAFF_LINES,),
    scope=Kind.SYSTEM,
    wants=(Q.SYSTEM_STAFF_COUNT,),
    reasons=("counted", "no_evidence"),
)
def adjudicate_system_staff_count(ev: Evidence) -> Ruling:
    rows = ev.rows(Q.SYSTEM_STAFF_COUNT)
    if not rows:
        return Ruling.abstain("no_evidence")
    return Ruling(value=int(rows[-1].value), reason="counted",
                  used=tuple(r.id for r in rows))


@decision(
    quantity=Q.STAFF_ORDINAL,
    composed_from=(Q.STAFF_LINES,),
    scope=Kind.STAFF,
    wants=(Q.STAFF_ORDINAL,),
    reasons=("read", "no_evidence"),
)
def adjudicate_staff_ordinal(ev: Evidence) -> Ruling:
    rows = ev.rows(Q.STAFF_ORDINAL)
    if not rows:
        return Ruling.abstain("no_evidence")
    return Ruling(value=int(rows[-1].value), reason="read",
                  used=tuple(r.id for r in rows))


def _is_signature_glyph_class(name: object) -> bool:
    """True only for a clef / key-signature / time-signature detector class
    (the 208-class taxonomy, `tools/omr/training/deepscoresv2_208_classes.
    json`: `clefG/clefF/clefC*/clef8/clef15/clefUnpitchedPercussion`,
    `keyFlat/keySharp/keyNatural`, `timeSig0`-`timeSig9`/`timeSigCommon`/
    `timeSigCutCommon`) -- the ink a cautionary strip (CLAUDE.md section 10)
    is printed from and nothing else. `"keyboard"` is excluded on purpose:
    it is the one prefix collision with `"key"` in that class space
    (`keyboardPedalPed`/`keyboardPedalUp`, a pedal mark, never a cautionary
    strip) and a false hit there would let a real pedal glyph sneak through
    as if it were a key signature.
    """
    s = str(name)
    if s.startswith("keyboard"):
        return False
    return s.startswith(("clef", "key", "timeSig"))


SIGNATURE_SLOT_IS_NO_BAR_ENV = "OMR_SIGNATURE_SLOT_IS_NO_BAR"


def signature_slot_is_no_bar_enabled() -> bool:
    """ROADMAP 2.446: `OMR_SIGNATURE_SLOT_IS_NO_BAR`, default ON (0/false/no/off disables). STAGED ADJUDICATE only."""
    return os.environ.get(SIGNATURE_SLOT_IS_NO_BAR_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _is_head_or_rest_class(name: object) -> bool:
    """A notehead or rest detector class (`notehead*`, `rest*`): the marks a bar of music is made of."""
    return str(name).startswith(("notehead", "rest"))


def _staff_slot_holds_a_sign_and_no_music(staff_rows: List, timesig_values: List) -> bool:
    """ROADMAP 2.446 (flag `OMR_SIGNATURE_SLOT_IS_NO_BAR`). The rule, as a musician says it: a key, clef or meter change printed at a barline
    belongs to the bar after it, so a slot after a system's last barline that holds a clef, key or meter sign and no note or rest is not a
    bar. On one staff: at least one clef/key/meter box, and no notehead or rest box (a notehead box that is a meter digit's own ink, 2.47bc,
    is the digit). Anything else in the slot -- the end of a tie or slur from the bar before, a beam or the staff's own box clipped at the
    edge, a cancelling natural boxed as an accidental -- is not music on its own and does not make the slot a bar (2.86: Brahms p11 s1, a
    double barline then the new key on every staff, voted 1/14 by the old every-box rule). NEVER a slot holding a note or rest box: a short
    last bar with a courtesy sign after its music stays a bar."""
    if not any(_is_signature_glyph_class(r.value[0]) for r in staff_rows):
        return False
    for r in staff_rows:
        if _is_head_or_rest_class(r.value[0]) and not _geom.is_timesig_digit_ink(r.value, timesig_values):
            return False
    return True


def _trailing_cell_signature_vote(
    ev: Evidence, system_sub: Subject, last_cell_index: int,
) -> Tuple[int, int]:
    """Per-staff vote behind ROADMAP 2.47b's MAJORITY rule (DECISIONS
    2026-10-01, Sean: "if most of the bars confirm the time signature then
    it should run on all of the staves"): for every staff of the system
    whose own trailing cell carries at least one `Q.GLYPH_BOX` row, decide
    whether THAT staff's cell is signature-only -- a clef/key/time class, or
    a notehead-classed box that is the same ink as a `timeSig*` box the
    detector also drew there (`geometry.is_timesig_digit_ink`, ROADMAP
    2.47bc), with nothing else beside it.

    Returns `(n_signature_only, n_with_trailing_cell)`. A staff whose
    trailing cell has NO `Q.GLYPH_BOX` row at all (the detector found
    nothing there) is counted in NEITHER number: rule 8, "we found nothing"
    is not evidence either for or against the system-wide vote, so an
    all-empty system still returns `(0, 0)` and the caller must treat that
    as no evidence, not as a unanimous vote of zero over zero.
    """
    rows = ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS,
                    subject=system_sub)
    in_cell = [r for r in rows
               if r.subject.cell == last_cell_index
               and isinstance(r.value, (list, tuple)) and r.value]
    by_staff: Dict[Optional[int], List] = {}
    for r in in_cell:
        by_staff.setdefault(r.subject.staff, []).append(r)
    n_total = len(by_staff)
    n_signature_only = 0
    for staff_rows in by_staff.values():
        timesig_values = [r.value for r in staff_rows
                           if _is_signature_glyph_class(r.value[0])]
        if signature_slot_is_no_bar_enabled():
            staff_is_signature_only = _staff_slot_holds_a_sign_and_no_music(staff_rows, timesig_values)
        else:
            staff_is_signature_only = True
            for r in staff_rows:
                if _is_signature_glyph_class(r.value[0]):
                    continue
                if _geom.is_timesig_digit_ink(r.value, timesig_values):
                    continue
                staff_is_signature_only = False
                break
        if staff_is_signature_only:
            n_signature_only += 1
    return n_signature_only, n_total


def _trailing_cell_is_cautionary_only(
    ev: Evidence, system_sub: Subject, last_cell_index: int,
) -> Tuple[bool, int, int]:
    """ROADMAP 2.47b (CLAUDE.md section 10): "a cautionary meter after a
    system's last barline governs no bar" -- generalised from the meter
    reading to the PARTITION itself. `measure_extractor._measure_x_
    boundaries` decides, on WIDTH alone, whether the strip after a system's
    own final barline becomes its own bar or is absorbed into the one
    before it (`benchmarks/omr-measure-partition-2026-09/FINDINGS.md` §0a,
    §3: a human reads that strip by what is PRINTED in it, which the width
    rule cannot see and this does, after the detector has run).

    MAJORITY, not unanimity (DECISIONS 2026-10-01, superseding 2.47b's
    original "every staff" shape: Brahms p0 system 0 still read 8 bars
    after the 2.47b+2.47c merge because 4 of its 14 staves have no
    `timeSig` box in the tail at all -- a detector MISS, not a real bar --
    and the old all-or-nothing rule let those 4 block the other 10. Sean:
    "if most of the bars confirm the time signature then it should run on
    all of the staves"): demotes for the WHOLE system when STRICTLY MORE
    THAN HALF of the staves that have a trailing cell (`_trailing_cell_
    signature_vote`'s denominator; an empty cell counts in neither the
    numerator nor the denominator, rule 8) read that cell as signature-
    only. CLAUDE.md section 10 still grounds this: a meter/key change is
    printed at one bar on EVERY staff of the system, so once most staves
    show it, the few that don't are the readable failure, not a real short
    bar -- exactly a MAJORITY-voted fact, not a unanimous one.

    Returns `(demoted, n_signature_only, n_with_trailing_cell)` so the
    caller can file the vote in the verdict's own detail rather than
    re-deriving it.

    An ALL-empty tail (no staff has any row in the cell at all,
    `n_with_trailing_cell == 0`) answers `False` -- "we found nothing" is
    not evidence either way (rule 8), so today's geometry-only count
    stands, unchanged, exactly as the brief's control requires.

    ROADMAP 2.47bc: a notehead-classed box in a staff's cell no longer
    blocks THAT STAFF's own signature-only vote by itself when it is the
    SAME ink as a `timeSig*` box the detector also drew there (`geometry.
    is_timesig_digit_ink`, the shared helper ROADMAP 2.47c's own refusal
    rule uses, so the two decisions agree on what "the same ink" means
    without this module importing that one -- see `geometry.py`'s section
    comment on why that import would cycle). The comparison is done PER
    STAFF: `Q.GLYPH_BOX` values are in each cell's own canonical frame, so a
    `timeSig*` box on one staff says nothing about a notehead box on
    another, even at the same cell INDEX.
    """
    n_signature_only, n_total = _trailing_cell_signature_vote(
        ev, system_sub, last_cell_index)
    if n_total == 0:
        return False, n_signature_only, n_total
    return (2 * n_signature_only > n_total), n_signature_only, n_total


@decision(
    quantity=Q.MEASURE_PARTITION,
    checkable=Checkable.MIXED,
    checked_by=(
        "cross-staff measure count agreement (measure_count_warning)",
        "a merged bar sums to a MULTIPLE of the meter; a split bar to a fraction (rhythm_sum_warning)",
    ),
    implicates=(Q.MEASURE_PARTITION, Q.BARLINE_COLUMN, Q.SYSTEM_MEMBERSHIP, Q.DURATION),
    composed_from=(Q.BARLINE_COLUMN, Q.GLYPH_BOX),
    scope=Kind.STAFF,
    wants=(Q.BARLINE_COLUMN, Q.GLYPH_BOX),
    reasons=("read", "no_barline", "cautionary_tail_not_a_bar"),
)
def adjudicate_measure_partition(ev: Evidence) -> Ruling:
    rows = ev.rows(Q.BARLINE_COLUMN)
    if not rows:
        return Ruling.abstain("no_barline")
    n_cells = int(rows[-1].value)
    # A trailing cautionary strip can only exist past a REAL barline --
    # n_cells == 1 means `_measure_x_boundaries` read no barline at all for
    # this system, which is a different, already-handled shape (the
    # system's only cell, not a tail past its last rule) and is left alone.
    if n_cells >= 2:
        system_sub = ev.subject.at(Kind.SYSTEM)
        last_cell_index = n_cells - 1
        demoted, n_sig, n_total = _trailing_cell_is_cautionary_only(
            ev, system_sub, last_cell_index)
        if demoted:
            return Ruling(
                value=n_cells - 1, reason="cautionary_tail_not_a_bar",
                used=tuple(r.id for r in rows),
                detail={"cautionary_cell": last_cell_index,
                        "signature_only_vote": "%d/%d" % (n_sig, n_total)})
    return Ruling(value=n_cells, reason="read", used=tuple(r.id for r in rows))


# ─────────────────────────────────────────────────────────────────────────────
# ⚠️ THE TWO-QUESTION SPLIT. Conflating these is a shipped-bug shape.
# ─────────────────────────────────────────────────────────────────────────────


@decision(
    quantity=Q.STAFF_GROUP,
    checkable=Checkable.MIXED,
    checked_by=(
        "staves of one bracket group are one instrument FAMILY -- checkable only where identity came from a READ label",
    ),
    implicates=(Q.STAFF_GROUP, Q.INSTRUMENT),
    composed_from=(Q.BRACKET_BLOCK,),
    scope=Kind.STAFF,
    wants=(Q.BRACKET_BLOCK,),
    reasons=("bracket_block", "block_unavailable"),
    mode=Mode.ADDITIVE,
)
def adjudicate_staff_group(ev: Evidence) -> Ruling:
    """WHICH STAVES ARE ONE FAMILY. Says nothing about what symbol to draw.

    ⚠️ ADDITIVE by construction. Measured across 67 stored transcriptions,
    consuming this fact additively changed 20 exports, added 108 bracket
    groups, kept braces at 2 -> 2 with none lost, and made zero content
    differences outside the group lines. Letting it OVERRULE the incumbent
    rule would have declared five Brahms wind pairs to be pianos.

    ⚠️ THE ABSENT CASE IS ROUGHLY HALF THE POPULATION and is the whole reason
    this decision was chosen to go first: bracket blocks are 22/22 PRECISE
    and 22/39 RECALLED. It must ANCHOR a grouping where present and ABSTAIN
    where absent -- never assign.

    ⚠️ AND IT IS STRUCTURALLY SILENT ON THE POPULATION THE INCUMBENT RULE
    FIRES ON. `_assign_groups` refuses systems with fewer than 3 staves, so
    on a real two-staff page this measurement CANNOT SPEAK AT ALL. The two
    failure modes people cite -- a two-staff orchestral extract read as a
    piano, and a real piano on a crowded page -- are different problems and
    this can only ever address the second. `State.DECLINED` with reason
    `system_too_small` is what makes that visible instead of looking like a
    grouping of one.
    """
    state = ev.state(Q.BRACKET_BLOCK)
    if state is not State.READ:
        # DECLINED and ABSENT both abstain -- but they abstain for DIFFERENT
        # recorded reasons, and the harness puts the distinction on the
        # verdict (`declined` vs `missing`) without this function saying so.
        return Ruling.abstain("block_unavailable")
    rows = ev.rows(Q.BRACKET_BLOCK)
    return Ruling(value=int(rows[-1].value), reason="bracket_block",
                  used=tuple(r.id for r in rows))


@decision(
    quantity=Q.GROUP_SYMBOL,
    composed_from=(Q.STAFF_GROUP, Q.INSTRUMENT),
    scope=Kind.SYSTEM,
    wants=(Q.STAFF_GROUP, Q.INSTRUMENT, Q.SYSTEM_STAFF_COUNT,
           Q.SLOT_INDEX),           # ROADMAP 2.530 (flag OMR_ONE_READER_OF_THE_PART): the staves' PART, where no staff prints a name
    reasons=("brace_family", "bracket", "no_identity", "no_group",
             "bracket_by_part", "part_not_a_kind_we_give"),
    mode=Mode.ADDITIVE,
)
def adjudicate_group_symbol(ev: Evidence) -> Ruling:
    """BRACE, BRACKET, OR NONE. A different question from who is grouped.

    ⚠️ A BRACKET BLOCK OF TWO STAVES IS NOT A GRAND STAFF. Brahms 1 p.1 reads
    blocks `[2,2,2,2,2,7,1,3]` -- five PAIRS that are `2 Flöten`, `2 Oboen`
    and so on. Consuming "block of 2" as a brace declares five wind pairs to
    be pianos. The block decides the GROUPING; the SYMBOL needs to know who
    is playing.

    ⚠️ ASSUMPTION (A-GROUP-2): a brace means ONE PLAYER on two staves, so the
    evidence for it is the INSTRUMENT being a keyboard or a harp -- not the
    staff count, which is what both incumbent sites use
    (`export.py:681` and `:3523` on `len(staves) == 2`, `:3446` on
    `len(slots) == 2`). With no identity this ABSTAINS and the consumer falls
    back to the incumbent rule, which is why the change is safe before
    identity is any good.
    """
    groups = ev.verdicts(Q.STAFF_GROUP, scope=Scope.SELF_AND_DESCENDANTS)
    if not groups:
        return Ruling.abstain("no_group")

    instruments = ev.verdicts(Q.INSTRUMENT, scope=Scope.SELF_AND_DESCENDANTS)
    named = [v for v in instruments if v.value is not None]
    if not named:
        by_part = _group_symbol_by_part(ev)
        if by_part is not None:
            return by_part
        # ⚠️ Not a failure. The honest answer with no identity is "I do not
        # know what symbol this is", and saying so lets the incumbent rule
        # stand rather than replacing it with a guess.
        return Ruling.abstain("no_identity")

    families = {str(v.value.get("family") if isinstance(v.value, dict)
                    else "") for v in named}
    if families & BRACE_FAMILIES:
        return Ruling(value="brace", reason="brace_family",
                      used=tuple(v.id for v in named))
    return Ruling(value="bracket", reason="bracket",
                  used=tuple(v.id for v in named))


def _part_of_staff(ev: Evidence, staff):
    """ROADMAP 2.530: `staff_family.part_of` for `staff`, through this decision's own declared reads (no clef: this decision runs before it)."""
    from .. import staff_family as SF
    return SF.part_of(*SF.part_mates_from(
        lambda s: ev.verdict(Q.INSTRUMENT, subject=s), lambda s: ev.verdict(Q.SLOT_INDEX, subject=s),
        lambda d: ev.verdicts(Q.SLOT_INDEX, scope=Scope.SELF_AND_DESCENDANTS, subject=d), None, staff))


def _group_symbol_by_part(ev: Evidence) -> Optional[Ruling]:
    """ROADMAP 2.530 (`OMR_ONE_READER_OF_THE_PART`, off -> None, the old abstention). A system that prints no name of its own (Mozart 40,
    Baerenreiter: the names stand on the first page only) is the parts it continues: each staff with a DECIDED slot takes the KIND its part's
    named staves give (`staff_family.part_of`, read with no clef -- this decision runs before `Q.CLEF`). Strings, woodwind and brass are never
    played on a brace, so a system whose staves' parts are all of those kinds is bracketed; a staff whose part is a keyboard, harp, voice or
    percussion (a kind a part never gives) leaves the system undecided, as does a system where no staff has a part.
    NEVER: from position alone (a staff with no decided slot says nothing); a staff's own printed name is never overruled (this runs only where
    the system prints none)."""
    from .. import staff_family as SF
    if not SF.one_reader_enabled():
        return None
    staves = [s for s in ev.subjects(Kind.STAFF) if ev.subject.contains(s)]
    kinds = []
    for st in staves:
        part = _part_of_staff(ev, st)
        if part.get("why") == "part_kind_gives_nothing":
            return Ruling.abstain("part_not_a_kind_we_give", staff=st.to_key(), part=part.get("via"))
        if part.get("source") == SF.SOURCE_SAME_PART:
            kinds.append((st.to_key(), part["family"], part.get("via")))
    if not kinds:
        return None
    return Ruling(value="bracket", reason="bracket_by_part", detail={"kinds_by_part": kinds, "staves": len(staves)})


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.27d — the grand-staff PAIR, as a fact other decisions can connect
# to (rule 6: connect, never guess). One helper, shared by every consumer
# that needs "is this staff one half of a decided piano/harp pair, and if so
# which staff is the other half" -- `adjudicators/text.py` (a dynamic BETWEEN
# the two staves belongs to the part), `adjudicators/rhythm.py` (a beam
# crossing into the OTHER staff of the SAME part is not "the neighbour's
# beam"), `adjudicators/ownership.py` (a pedal mark belongs to the pair, filed
# on the lower staff). A second copy of this query in each module would be
# the "derive it, don't re-list it" fault this project has already paid for.
# ─────────────────────────────────────────────────────────────────────────────


def grand_staff_partner_staff(ev: Evidence, home: str) -> Optional[str]:
    """The OTHER staff of a DECIDED brace pair `home` belongs to, or `None`.

    `home` is a `Kind.STAFF` subject key. Returns the partner's key only
    when ALL of these already-decided facts hold, none of them re-derived:

    1. `home`'s SYSTEM has a `Q.GROUP_SYMBOL` verdict DECIDED `"brace"`
       (`adjudicate_group_symbol`, above -- a brace means the group's own
       instrument family is `keyboard`/`harp`, `BRACE_FAMILIES`).
    2. `home` itself has a DECIDED `Q.STAFF_GROUP` block id.
    3. EXACTLY ONE other staff of the same system shares that block id.

    Any other shape -- no brace decided anywhere in the system, `home`'s
    own group undecided, a block of size 1 or >= 3 (an organ's pedal staff,
    say) -- returns `None` rather than guessing which staff is meant.
    Inert, by construction, on every orchestral system this project's
    acceptance set contains: none of them ever decides `Q.GROUP_SYMBOL`
    `"brace"` at all (`benchmarks/omr-owner-domain-2026-09/
    PLACEMENT-CONVENTIONS.md`, "Rules safe to wire", item B).

    ⚠️ `ev.verdict`/`ev.subjects` ARE THE CALLER'S OWN `Evidence`, so
    `Q.GROUP_SYMBOL` and `Q.STAFF_GROUP` must be in the CALLER's `wants` --
    this function declares nothing itself, exactly as `adjudicators.
    ownership._owned_by_a_different_staff` (ROADMAP 2.27) reads `Q.
    GLYPH_OWNER` through whichever decision calls it.
    """
    home_sub = home if isinstance(home, Subject) else Subject.from_key(home)
    system_sub = home_sub.at(Kind.SYSTEM)
    brace = ev.verdict(Q.GROUP_SYMBOL, subject=system_sub)
    if brace is None or brace.value != "brace":
        return None
    own_group = ev.verdict(Q.STAFF_GROUP, subject=home_sub)
    if own_group is None or own_group.value is None:
        return None
    partners: List[Subject] = []
    for st in ev.subjects(Kind.STAFF):
        if st == home_sub or st.at(Kind.SYSTEM) != system_sub:
            continue
        v = ev.verdict(Q.STAFF_GROUP, subject=st)
        if v is not None and v.value == own_group.value:
            partners.append(st)
    if len(partners) != 1:
        return None
    return partners[0].to_key()
