"""Identity — the instrument, its slot, and what a `<part>` IS.

⚠️ THIS FILE HOLDS THE DECISION A PRE-REGISTERED GATE ALREADY FALSIFIED ONCE,
and the whole reason it is safe to express here is that the refusal is
mechanical rather than remembered.
"""

from __future__ import annotations

import re
from typing import Dict, List, Optional, Sequence, Set, Tuple

from ..adjudicate import Checkable, Evidence, Mode, Ruling, decision
from ..record import Candidate, Kind, Q, Scope, Subject


@decision(
    quantity=Q.INSTRUMENT,
    checkable=Checkable.MIXED,
    checked_by=(
        "roster membership: an instrument the work is not scored for is IMPOSSIBLE",
        "label contradiction: a staff whose OWN margin label was read on THIS page, named something else",
        "the implied written range must contain this staff's own positions under its clef",
    ),
    implicates=(Q.INSTRUMENT, Q.SLOT_INDEX, Q.MARGIN_LABEL, Q.CLEF),
    composed_from=(Q.MARGIN_LABEL, Q.ROSTER_ENTRY, Q.STAFF_ORDINAL),
    scope=Kind.STAFF,
    wants=(Q.MARGIN_LABEL, Q.ROSTER_ENTRY, Q.STAFF_ORDINAL, Q.STAFF_GROUP),
    reasons=("label", "roster", "score_order", "not_in_lexicon",
             "no_evidence", "vetoed_by_the_work_roster", "orchestral_bass"),
    mode=Mode.ADDITIVE,
)
def adjudicate_instrument(ev: Evidence) -> Ruling:
    """Name the staff's instrument from the STRING its margin printed.

    ⚠️ THE SPLIT THIS DECISION EXISTS TO MAKE. `StaffLabel` already carries a
    resolved `instrument` beside its raw `text`, because the reader runs the
    lexicon itself -- so today reading and naming happen in one act and the
    string is kept only as an annotation. GATHER emits the STRING; this names
    it. That separation is what makes the string re-interpretable when the
    lexicon changes, and it is exactly the fusion that let `Tr. Alt.` resolve
    to a SINGER at high confidence with the raw text sitting right beside it.

    ⚠️ PROVENANCE IS NOT A FIELD THIS WRITES. Today identity writes
    `instrument_source` and four consumers gate on it -- and it is read at
    `contextual.py:1298` and `:1451` through `.get(slot, "label")`, defaulting
    to the MOST PERMISSIVE tier, the one value all three circularity refusals
    admit. Here the provenance is `Verdict.basis`, which cannot be defaulted
    because it is not a lookup: a name derived from a label has the label's
    row in its basis, and a name derived from position does not.

    ⚠️ THE SCORE-ORDER TIER IS A DECLARED GAP, NOT AN OVERSIGHT. Wiring it
    means consuming the layout prior, and the prior consumes CLEFS
    (`contextual.py:1208-1209`, `fit_layouts(..., clefs=clef_by_slot)`). It
    must therefore read the clef THROUGH `Evidence` -- never by reaching
    around it -- or the basis will not record the dependency and the
    circularity filter will admit a deduced identity into the clef decision,
    which is the precise failure `clef_correction.py:566` exists to prevent
    and which the partition-truth gate caught costing 3 of 27 staves.

    ⚠️⚠️ AND THIS PARAGRAPH NAMED THE WRONG OBJECT UNTIL 2026-09-21: it said
    `Q.CLEF`, which is a VERDICT AT `ORDER` 9 while this decision runs at
    `ORDER` 5 -- so the instruction as written could never be carried out, and
    a session following it would reach for a quantity that does not exist yet.
    The reachable objects are `Q.CLEF_GLYPH` and `Q.CLEF_POSITION`, GATHER
    facts available at every ORDER, and reading THOSE cannot close the loop:
    the hazard is admitting a DEDUCED identity into the clef decision, and a
    glyph is a reading of ink rather than a deduction. That is CLAUDE.md's
    *a circularity fear resting on the wrong object*, and Sean's own words on
    it -- "we should know what these are regardless of clef, and having a clef
    would only reinforce the finding." The gap is still a gap; what changed is
    that it is now stated in terms that can be acted on. See
    `docs/NEXT-2026-09-22-instrument-identification.md`.
    """
    labels = ev.rows(Q.MARGIN_LABEL)
    if not labels:
        # ⚠️ DECLINED and ABSENT both land here, and the harness records
        # which on the verdict without this function asking. On a scan that
        # matters: 29 of 29 unresolved non-treble staves print NO LABEL AT
        # ALL -- not a lexicon refusal, not an OCR miss -- so "we could not
        # read it" and "there was nothing to read" are the two answers, and
        # only one of them is a reader problem.
        return Ruling.abstain("no_evidence")

    from ...instruments import lookup
    from ... import work_roster as WR

    text = str(labels[-1].value)
    match = lookup(text)

    # ⚠️⚠️ `Scope.SELF_AND_ANCESTORS`, AND AN `EXACT` READ HERE WOULD HAVE
    # RETURNED NOTHING FOREVER. `Q.ROSTER_ENTRY` is filed on the DOCUMENT —
    # it is a fact about the WORK, not about this staff — and this decision
    # runs at `Kind.STAFF`, where `Evidence.rows`' default `Scope.EXACT`
    # reaches only the staff's own rows. The declaration would have been
    # present, the quantity gathered, the `wants` entry satisfied, and the
    # answer empty: the FRAME fault CLAUDE.md records four instances of and
    # states neither `inventory --check` nor `gather_coverage` can see.
    # `staged.wiring` flagged it as LATENT before this line existed.
    roster_rows = ev.rows(Q.ROSTER_ENTRY, scope=Scope.SELF_AND_ANCESTORS)
    roster = _work_roster(roster_rows[-1].value) if roster_rows else None

    # ⚠️ THE RULE IS IMPORTED, NOT RESTATED, and this project has paid to
    # learn why. `work_roster.decide` is the measured one: 28 firings over
    # 1,422 real margin labels, every one hand-adjudicated correct, with four
    # outcomes whose risks differ and an ORDER between them that was MEASURED
    # (recovery before disambiguation — the other order reads `mbone Basso`
    # as a Contrabass, confidently and wrongly). Restating any of that here
    # would give this repo two copies of numbers it paid to measure once, and
    # the copies would drift.
    # ROADMAP 2.94: the OTHER staves of this system, named by the lexicon,
    # so a worn label (`Oh.` for `Ob.`) can be placed only in the system's
    # own gap. Computed only when the lexicon abstained -- the one case that
    # reads it -- because `lookup` on a non-matching string is slow.
    named_in_system = (_names_in_system(ev, text) if match is None
                       and roster is not None else None)
    decided = WR.decide(text, roster, hit=match,
                        named_in_system=named_in_system)
    used = tuple(r.id for r in labels) + tuple(r.id for r in roster_rows)

    if decided.kind == "vetoed":
        # ⚠️ A VETO REMOVES A NAME; IT NEVER INSTALLS ONE. `Decision.
        # names_a_staff` is False here by construction, which is what makes
        # this the safe half of the layer: the lexicon had already got this
        # staff wrong (a SINGER on a work with no singers), and the answer is
        # to stop saying so — not to guess what it is instead.
        #
        # ⚠️ CONSTRUCTED RATHER THAN `Ruling.abstain`, AND THE DIFFERENCE IS
        # THE BASIS. `Ruling.abstain` takes no `used`, so an abstention it
        # builds names NOTHING it looked at — and an abstention CAUSED by a
        # roster row that cannot name that row is a refusal with no
        # provenance, which is exactly what the circularity filter and every
        # later reader need. `abstained` is `value is None and not
        # candidates`, so this is an abstention by the same definition.
        return Ruling(value=None, reason="vetoed_by_the_work_roster",
                      used=used,
                      detail={"reader_text": text,
                              "lexicon_said": decided.before,
                              "why": decided.reason})
    if decided.match is None:
        # ⚠️ NOT a fallback to position. A label we cannot spell is a
        # different state from a staff with no label, and guessing here would
        # destroy the distinction the row was kept for.
        return Ruling.abstain("not_in_lexicon", text=text)

    match = decided.match
    inst = match.instrument
    reason = "roster" if decided.kind != "unchanged" else "label"
    if decided.kind == "unchanged" and _is_the_orchestral_bass(ev, match):
        # ROADMAP 2.67b (Sean 2026-10-12, "yes"): `Bässe` on an orchestral
        # page is the string basses. Mahler 5 Peters p6 named `Bässe. get.`
        # a Bass VOICE (no roster: the work is not in the catalog).
        from ...instruments import instrument_named
        inst = instrument_named("Contrabass")
        reason = "orchestral_bass"
    return Ruling(
        value={"name": inst.name, "family": inst.family,
               "expected_clef": inst.default_clef,
               "written_range": list(inst.written_range),
               "unpitched": inst.unpitched},
        # ⚠️ THE REASON IS THE PROVENANCE AND THE VOCABULARY ALREADY HELD THE
        # WORD. `roster` was a declared reason of this decision from the day
        # it was written, and nothing could ever return it — the tier was
        # reserved and never wired, which is the same fault one layer up from
        # the parameter with no producer.
        reason=reason,
        used=used,
        detail={"alias": match.alias, "coverage": match.coverage,
                "reader_text": text, "roster_decision": decided.kind,
                "roster_reason": decided.reason or None,
                "lexicon_said": decided.before or None,
                # ⚠️ CARRIED, NOT CONSUMED (roadmap 2.1c). `match.condensed_
                # with` names a SECOND instrument where THIS label itself
                # joins two instrument nouns with a conjunction --
                # "Violoncello e Basso" -- and both resolve through the
                # lexicon on their own (`instruments._condensed_partner`).
                # It changes no VALUE above: `inst` is still the primary
                # instrument `lookup`/the roster already decided. Measured
                # 2026-09-22 (`benchmarks/omr-cello-bass-convention-2026-09/
                # FINDINGS.md`): on both shared records — the only staged
                # gathers this repo holds — zero `Q.MARGIN_LABEL` rows carry
                # a dual label at all, so this key is written and read by
                # NOTHING yet, on purpose (the `Q.INK` discipline: a producer
                # and its first consumer landing together makes the reach
                # measurement circular). The condensed [Cello, Contrabass]
                # placement itself is `inferences.
                # collapse_slot_index_to_family_block`'s, off the
                # REFERENCE's own instrument run, not off this field.
                "condensed_with": match.condensed_with})


def _names_in_system(ev: Evidence, own_text: str) -> frozenset:
    """Canonical instrument names the lexicon gives the OTHER staves' margin
    labels in this staff's system (ROADMAP 2.94: the system's lineup, so the
    gap can be found).

    Sibling rows are read at `SELF_AND_DESCENDANTS` of the SYSTEM, which is
    what `_margin_texts_by_system` does for the whole document. A sibling
    that reads nothing contributes nothing (the gap test is then looser by
    that staff; the other two conditions in `work_roster.recover_worn` --
    exactly one lexicon neighbour, held by name in the catalog roster --
    still bind).
    """
    from ...instruments import lookup
    system = ev.subject.at(Kind.SYSTEM)
    names = set()
    for r in ev.rows(Q.MARGIN_LABEL, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=system):
        if r.subject == ev.subject or r.subject.kind is not Kind.STAFF:
            continue
        hit = lookup(str(r.value))
        if hit is not None:
            names.add(hit.instrument.name)
    return frozenset(names)


def _is_the_orchestral_bass(ev: Evidence, match) -> bool:
    """A bass label the lexicon read as the VOICE but declares ambiguous with
    the contrabass (`Basso`, `Bässe`, `Bass`) is the string basses when the
    system names a string staff ABOVE it and none BELOW it.

    POSITION, not presence: a choral-orchestral score (Beethoven 9) puts the
    chorus basses in the same system as the strings, but above the cellos
    and basses -- a string staff below keeps it a voice. The bass section is
    the foot of the strings (`instruments._DECLARED_AMBIGUOUS_ALIASES`:
    "the label sits directly below the cellos, where no voice belongs")."""
    from ...instruments import AMBIGUOUS_ALIASES, lookup
    if match.instrument.family != "voice":
        return False
    if "Contrabass" not in AMBIGUOUS_ALIASES.get(match.alias, ()):
        return False
    own = ev.subject.staff
    above = below = False
    for r in ev.rows(Q.MARGIN_LABEL, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=ev.subject.at(Kind.SYSTEM)):
        if r.subject == ev.subject or r.subject.kind is not Kind.STAFF:
            continue
        hit = lookup(str(r.value))
        if hit is None or hit.instrument.family != "string":
            continue
        if r.subject.staff < own:
            above = True
        elif r.subject.staff > own:
            below = True
    return above and not below


def _work_roster(value):
    """The `WorkRoster` a `Q.ROSTER_ENTRY` row stands for, or None.

    ⚠️ The row carries a plain dict so the RECORD is readable (`gather_
    external` says why); the rule that consumes it wants the dataclass. The
    reconstruction is here rather than in GATHER because GATHER decides
    nothing — and it REFUSES a row whose `source_kind` is not `catalog`, a
    second time, at the point of use.

    ⚠️⚠️ THE SECOND REFUSAL IS NOT BELT-AND-BRACES. `work_roster()` enforces
    the tier when it BUILDS a roster from the catalog; nothing enforces it on
    a row that arrived some other way, and the `editions` tier is
    `source_kind: "page"` — an OMR output of the same raster. A witness read
    off the ink it is arbitrating falls silent exactly when it is needed,
    which is this file's own recorded hazard. The check is cheap; the failure
    is silent.
    """
    from ... import work_roster as WR
    if isinstance(value, WR.WorkRoster):
        return value if value.source_kind == "catalog" else None
    if not isinstance(value, dict):
        return None
    if value.get("source_kind") != "catalog":
        return None
    return WR.WorkRoster(
        work_id=str(value.get("work_id") or ""),
        instruments=frozenset(value.get("instruments") or ()),
        families=frozenset(value.get("families") or ()),
        complete=bool(value.get("complete")),
        source_kind="catalog")


def _lcs_table(a: List[Optional[str]], b: List[Optional[str]]) -> List[List[int]]:
    """`t[i][j]` = the most names of `a[:i]` that can be paired, in order, with
    names of `b[:j]`. A `None` entry names nothing and pairs with nothing."""
    m, n = len(a), len(b)
    t = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            best = max(t[i - 1][j], t[i][j - 1])
            if a[i - 1] is not None and a[i - 1] == b[j - 1]:
                best = max(best, t[i - 1][j - 1] + 1)
            t[i][j] = best
    return t


def _forced_pairing(system: List[Optional[str]],
                    reference: List[Optional[str]]) -> List[Optional[int]]:
    """The reference slot each staff takes under EVERY best name pairing.

    A monotone pairing of this system's read instrument names against the
    document's reference lineup, deletions allowed on the reference side --
    which is what a tacet staff IS. The answer for a staff is its reference
    index when that index is the same under every MAXIMUM-cardinality
    pairing, and `None` otherwise.

    ⚠️⚠️ UNIQUENESS IS THE WHOLE RULE, AND IT IS NOT A THRESHOLD. This is
    `_reconcile_measure_to_meter`'s condition arriving in the identity layer:
    *the answer must be UNIQUE, else nothing changes*. A staff placed by a
    pairing that merely scores best is a GUESS wearing a number, and a guess
    here puts one instrument's music on another's staff -- the graft the part
    join exists to refuse.

    ⚠️ TWO CONDITIONS, AND THE SECOND IS THE ONE A FIRST CUT MISSES. A staff
    is forced to slot `j` only when (a) `j` is its only candidate under any
    best pairing, AND (b) no best pairing leaves it UNPAIRED. Without (b),
    reference `[A]` against a system reading `[A, A]` gives both staves the
    single candidate 0 -- each uniquely, and mutually exclusively -- and two
    staves of one system land in one part.

    ⚠️⚠️ AND THIS DOCSTRING CLAIMED THAT CASE IS COMMON -- *"exactly the one an
    orchestral page prints (two horn staves), so this is the common case and
    not a corner"* -- WHICH A MEASUREMENT REFUTED. Over 7 systems and 75 staves
    of Beethoven 5 / Litolff, condition (b) fires **0 times** and the
    `cands != 1` branch fires **0 times**; deleting the latter outright changes
    the measured result by nothing. The reason is structural rather than luck:
    the only name repeated in that reference is `Violin`, and no short system
    ever reads a violin label, because the strings are the family this edition
    stops labelling on continuation systems -- so the guard is dormant BY THE
    SAME MECHANISM that makes 25 staves abstain. Both conditions are still
    right and are pinned by tests that go red without them; what is corrected
    is the claim that real pages exercise them.
    `benchmarks/omr-slot-index-2026-09/FINDINGS.md` §3a.

    ⚠️ IT NEVER SCORES POSITION. `slots.align` adds a position term and a
    bracket-group term, which PLACE A STAFF WHOSE NAME WAS NEVER READ; that
    is where the whole-work run's off-by-three lives (12 staves against a
    17-slot reference, five deletions taken at 12/13/14 instead of 9/10/11).
    An unnamed staff comes back `None` here and its decision abstains.
    """
    m, n = len(system), len(reference)
    if m == 0 or n == 0:
        return [None] * m
    pre = _lcs_table(system, reference)
    # the same table read from the other end
    rev = _lcs_table(system[::-1], reference[::-1])
    suf = [[rev[m - i][n - j] for j in range(n + 1)] for i in range(m + 1)]
    best = pre[m][n]

    out: List[Optional[int]] = []
    for i in range(m):
        name = system[i]
        if name is None:
            out.append(None)
            continue
        cands = [j for j in range(n)
                 if reference[j] == name
                 and pre[i][j] + 1 + suf[i + 1][j + 1] == best]
        if len(cands) != 1:
            out.append(None)
            continue
        # (b) could a best pairing leave this staff unpaired?
        unpaired = max(pre[i][j] + suf[i + 1][j] for j in range(n + 1))
        out.append(None if unpaired == best else cands[0])
    return out


@decision(
    quantity=Q.SLOT_INDEX,
    checkable=Checkable.MIXED,
    checked_by=(
        '"a slot\'s instrument is the SAME on every system it appears on"',
        '"label contradiction, at slot scope: a staff whose own margin label was read on THIS page, filed under a slot named otherwise"',
    ),
    implicates=(Q.SLOT_INDEX, Q.INSTRUMENT, Q.SYSTEM_STAFF_COUNT),
    composed_from=(Q.INSTRUMENT, Q.STAFF_ORDINAL, Q.SYSTEM_STAFF_COUNT,
                   Q.STAFF_GROUP, Q.MARGIN_LABEL,
                   Q.ROSTER_ENTRY),
    scope=Kind.STAFF,
    wants=(Q.INSTRUMENT, Q.STAFF_ORDINAL, Q.SYSTEM_STAFF_COUNT,
           Q.STAFF_GROUP, Q.MARGIN_LABEL,
           Q.ROSTER_ENTRY,
           Q.CLAIMED_AREA,        # ROADMAP 2.324: the page-wide clef read
           Q.STAFF_LINES),        # ROADMAP 2.555: every staff a system prints, one-line staves included
    reasons=("full_lineup", "named", "paired_by_name", "paired_by_crook",
             "paired_by_bare_crook",
             "no_reference", "no_ordinal", "reference_names_nothing",
             "unnamed_in_short_system", "not_in_reference", "ambiguous_pairing",
             "family_block", "family_block_not_forced",
             "family_block_clefs_disagree",
             "forced_by_constraints",
             "one_line_staff", "beyond_the_lineup", "beyond_the_lineup_no_room"),   # ROADMAP 2.555
    mode=Mode.ADDITIVE,
)
def adjudicate_slot_index(ev: Evidence) -> Ruling:
    """A stable part identity across systems and pages.

    ⚠️ THE JOIN IS BY POSITION WITHIN THE SYSTEM, NEVER BY PAGE-WIDE INDEX --
    `Subject.staff` is already system-local for exactly this reason, because
    system 1's staves continue system 0's count in the readers' own numbering
    and joining on that puts a staff on another instrument's part.

    ⚠️ A FULL-LINEUP SYSTEM PAIRS BY POSITION; A SHORTER ONE MUST NOT. When a
    system prints as many staves as the reference lineup it is the full
    lineup, and position IS the answer. When it prints fewer, staves are
    suppressed (tacet) and position is exactly what goes wrong -- that is the
    population where the partition gate measured 3 of 27 staves misgrouped,
    grafting a horn's continuation onto a trumpet's slot. So a short system
    pairs by INSTRUMENT NAME in order of appearance, and abstains where the
    name was not read.

    ⚠️ AND THE MARGIN READER'S WORD IS A CROSS-CHECK ON A FULL SYSTEM, NEVER
    THE JOIN: it turns `Kontrafagott` into Bassoon and `Hörner in Es` into
    Trumpet on the Breitkopf Brahms. Position is the stronger evidence where
    the lineup is complete.

    ⚠️⚠️ THE SHORT-SYSTEM RULE IS NOW BUILT, AND THE PARAGRAPH ABOVE WAS A
    CLAIM ABOUT CODE THAT DID NOT EXIST. Until 2026-09-11 this function
    described the name pairing in bold and returned the staff's own ordinal on
    every path -- so `adjudicate_part_partition` consumed a table that was the
    position, and the exporter joined systems of 12, 11 and 8 staves by
    position: 12 of 75 staff-systems on the wrong instrument, a Timpani part
    carrying the Viola's key signature. *A rule described in a docstring and
    never built is worse than a stale claim, because it reads as a claim about
    the code in front of you.*

    ⚠️ THE REFERENCE LINEUP IS THE DOCUMENT'S LARGEST SYSTEM, and the choice
    is STRUCTURAL rather than a fit: **a system can omit a tacet part, it can
    never invent one**, so the largest system printed is a lower bound on the
    lineup and no system can overflow it. That is deliberately NOT
    `slots.build_reference`, whose recurring-shape rule picked a reference a
    document could not express and named 149 Brahms staves an instrument the
    work has not got -- a BAD ANCESTOR no provenance tag catches, because the
    chain is acyclic and simply wrong. Where several systems tie at the
    largest size, the one reading the most names wins, and where those TIE
    TOO their name sequences must agree or this abstains `no_reference`: a
    reference chosen arbitrarily between two readings is the same fault at a
    smaller scale.

    ⚠️ AND `slots.align` IS DELIBERATELY NOT CALLED -- see `_forced_pairing`.
    It needs `Staff` objects this record does not carry, its bracket-group
    term would have to be fabricated (a constant +1.5 per pair against a
    -1.0 gap penalty, which biases every alignment toward taking), and its
    position term PLACES a staff whose name was never read. This rule places
    only what is forced.
    """
    ordinal = ev.verdict(Q.STAFF_ORDINAL)
    one_line = one_line_staff_counted_enabled()
    if ordinal is None or ordinal.value is None:
        if one_line:
            # ROADMAP 2.555: a staff printed on ONE line (percussion) has no bar cells and so no ordinal; it is a staff of its system
            # and is held out BY NAME of what it is, never folded into "no ordinal" (writing percussion is not this rule).
            lines = [r for r in ev.rows(Q.STAFF_LINES) if isinstance(r.value, (list, tuple))]
            if lines and len(lines[-1].value) == 1:
                return Ruling.abstain("one_line_staff", lines=1)
        return Ruling.abstain("no_ordinal")

    count = ev.verdict(Q.SYSTEM_STAFF_COUNT,
                       subject=ev.subject.at(Kind.SYSTEM))
    instrument = ev.verdict(Q.INSTRUMENT)

    if count is None or count.value is None:
        return Ruling.abstain("no_reference")

    document = ev.subject.at(Kind.DOCUMENT)
    counts = ev.verdicts(Q.SYSTEM_STAFF_COUNT, scope=Scope.SELF_AND_DESCENDANTS,
                         subject=document)
    sizes = {v.subject.at(Kind.SYSTEM): v.value
             for v in counts if v.value is not None}
    if not sizes:
        return Ruling.abstain("no_reference")
    widest = max(sizes.values())

    named = None
    if lineup_from_names_enabled():
        # ROADMAP 2.555: the lineup from the names; a SHORTER system comes back here and is paired by the rules below, unchanged.
        # `None` = no system on the document names anything: there is nothing to take a lineup from, so the system is handled as before.
        named = _slot_from_named_lineup(ev, ordinal, count, instrument, document, sizes)
        if isinstance(named, Ruling):
            return named
    if named is not None:
        names, ref_system, ref_names, n_staves = named
    else:
        n_staves = int(count.value)
        # ── the full lineup: position IS the answer, and this branch is unchanged
        if int(count.value) >= widest:
            if instrument is not None and instrument.value is not None:
                return Ruling(value=int(ordinal.value), reason="named",
                              used=(ordinal.id, instrument.id),
                              detail={"instrument": instrument.value.get("name")
                                      if isinstance(instrument.value, dict) else None,
                                      "n_staves": count.value})
            return Ruling(value=int(ordinal.value), reason="full_lineup",
                          used=(ordinal.id, count.id),
                          detail={"n_staves": count.value,
                                  "note": "positional: no identity was read here"})

        # ── a SHORT system: staves are suppressed and position is what goes wrong
        names = _names_by_system(ev, document)
        reference = _pick_reference(sizes, widest, names)
        if reference is None:
            return Ruling.abstain("no_reference", n_staves=count.value)
        ref_system, ref_names = reference
        if not any(n is not None for n in ref_names):
            return Ruling.abstain("reference_names_nothing",
                                  reference=ref_system.to_key())

    mine = names.get(ev.subject.at(Kind.SYSTEM), [])
    here = int(ordinal.value)
    pairing = _forced_pairing(mine, ref_names)
    # ⚠️ ROADMAP 2.26. Computed here, unconditionally, and cheaply --
    # `_margin_texts_by_system` reads the same rows `_names_by_system`
    # already scanned, and both `my_text`/`ref_texts` are None-filled lists
    # a caller may index past their read length. Only used below where the
    # name pairing is TIED, never to override a pairing that already forced
    # an answer.
    margin_texts = _margin_texts_by_system(ev, document)
    mine_texts = margin_texts.get(ev.subject.at(Kind.SYSTEM), [])
    my_text = mine_texts[here] if here < len(mine_texts) else None
    ref_texts = margin_texts.get(ref_system, [])
    if here >= len(mine) or mine[here] is None:
        # ⚠️⚠️ THE BLANKET ABSTENTION HERE WAS A BRAKE WHOSE PREMISE EXPIRED.
        # It read as *"a staff with no name cannot be placed"*, and it was
        # written when the only options were ANSWER or DISCARD -- so refusing
        # was the only honest thing to do with a staff the reference could
        # not be pinned to. The record now holds a PARTIAL answer
        # (`Ruling.narrow`) and a fourth stage exists for best-rather-than-
        # forced, so the question is no longer *"name it or not"* but *"how
        # much does the page force"*. See `_place_in_family_block`.
        placed = _place_in_family_block(
            ev, here, mine, pairing, ref_system, ref_names,
            n_staves=n_staves, used=(ordinal.id, count.id))
        if placed is not None and placed.reason == "family_block_clefs_disagree":
            # ROADMAP 2.541: the clef gate's narrowing is NOT filtered into a decision by the order/clef solver. Its control
            # (Tchaikovsky 137/0's real reads, the viola's alto misread as bass) shows why: the solver trusts that one
            # misread and DECIDES the two violin staves as Horns, plain. A clash between the read clefs and the count is a
            # "cannot tell", and only INFER may choose, labelled.
            return placed
        narrowed = _apply_constraints(
            ev, placed, here, mine, ref_system, ref_names,
            n_staves=n_staves, used=(ordinal.id, count.id))
        if narrowed is not None:
            return narrowed
        if placed is not None:
            return placed
        # ⚠️⚠️ ROADMAP 2.26b. `unnamed_in_short_system`'s own population --
        # a staff whose margin text is ONLY a crook, no instrument word at
        # all -- asked of Sean in 2.26 (`benchmarks/omr-staff-identity-2026-09
        # /HORN-CROOK-RESEARCH.md`). His answer: for Brahms 1/i, a bare
        # crook always continues the braced Horn pair above it, because the
        # plate keeps the brace and one `Hr.` and drops the instrument word
        # on the lower staff only where NOTHING else in the movement is
        # crooked in that key. That "nothing else" clause is an INFERENCE
        # from the engraver's own abbreviation convention -- an abbreviation
        # attached to one instrument anywhere in the piece is not reused for
        # another -- checked against every labelled staff in the DOCUMENT,
        # not assumed and not asked of a second, independent source: the
        # roster CANNOT supply it (real Brahms's own catalog names no crook
        # at all) and is at most an optional veto. See
        # `_try_bare_crook_pairing` and `_document_crook_owners`.
        bare_placed = _try_bare_crook_pairing(
            ev, document, ref_system, ref_names, ref_texts, my_text,
            used=(ordinal.id, count.id))
        if bare_placed is not None:
            return bare_placed
        return Ruling.abstain("unnamed_in_short_system",
                              reference=ref_system.to_key())

    slot = pairing[here]
    if slot is None:
        # ⚠️ TWO ABSTENTIONS, NOT ONE. A name the reference never prints wants
        # a wider lexicon or a re-read; a name the reference prints TWICE
        # wants a tie-break this decision does not have. Collapsing them sends
        # the next person to the wrong module.
        if mine[here] in ref_names:
            # ⚠️⚠️ ROADMAP 2.26, AND IT IS A MATCH, NOT A GUESS. Measured on
            # Brahms 1/i (Breitkopf 317803, whole movement): 22 of 42
            # `staff_not_identified` staves land here, ALL of them a Horn
            # pair -- the reference prints `Horn` twice (`"(C) Hr."` and
            # `"Hr. (Es)"`, both reduced to the bare name by
            # `adjudicate_instrument`'s alias `hr`) and `_forced_pairing`
            # correctly refuses to choose between the two identically-named
            # slots. The crook that DOES distinguish them was never thrown
            # away -- only never carried this far, because it lives on the
            # raw `Q.MARGIN_LABEL` row and `_forced_pairing` only ever sees
            # the reduced name. Comparing THIS staff's own crook against the
            # SAME two reference candidates' own crook uses nothing this
            # staff or the reference did not already carry -- it is
            # `_forced_pairing`'s own uniqueness rule, run one field over.
            #
            # ⚠️ IT DOES NOT TOUCH `unnamed_in_short_system`. A staff with NO
            # instrument word at all (a bare `"(Es)"`) still names nothing on
            # its own; treating it as "whichever Horn slot is left" would be
            # the adjacency GUESS roadmap 2.26's crops ask Sean about, not
            # this match.
            cand_slots = [j for j, n in enumerate(ref_names) if n == mine[here]]
            my_crooks = _crook_tokens(my_text)
            if my_crooks and len(cand_slots) > 1:
                ref_crooks = [_crook_tokens(ref_texts[j] if j < len(ref_texts)
                                            else None)
                             for j in cand_slots]
                matches = [j for j, ck in zip(cand_slots, ref_crooks)
                          if my_crooks & ck]
                clean = all(not (my_crooks & ck)
                           for j, ck in zip(cand_slots, ref_crooks)
                           if j not in matches)
                if len(matches) == 1 and clean:
                    return Ruling(
                        value=int(matches[0]), reason="paired_by_crook",
                        used=(ordinal.id,)
                              + ((instrument.id,) if instrument else ()),
                        detail={"instrument": mine[here], "ordinal": here,
                               "n_staves": count.value,
                               "reference": ref_system.to_key(),
                               "reference_size": len(ref_names),
                               "my_text": my_text, "crook": sorted(my_crooks),
                               "candidates_considered": cand_slots})
        reason = ("not_in_reference" if mine[here] not in ref_names
                  else "ambiguous_pairing")
        return Ruling.abstain(reason, instrument=mine[here],
                              reference=ref_system.to_key())

    return Ruling(value=int(slot), reason="paired_by_name",
                  used=(ordinal.id,) + ((instrument.id,) if instrument else ()),
                  detail={"instrument": mine[here], "ordinal": here,
                          "n_staves": count.value,
                          "reference": ref_system.to_key(),
                          "reference_size": len(ref_names)})


def _slot_from_named_lineup(ev: Evidence, ordinal, count, instrument, document, sizes):
    """ROADMAP 2.555 (`OMR_LINEUP_FROM_NAMES`): `adjudicate_slot_index` with the reference lineup taken from the NAMES (the rule above
    `LINEUP_FROM_NAMES_ENV`). The lineup system itself, and a system printing exactly as many staves (five-line by count and every
    staff found, one-line ones included), take their staff's position; a SHORTER system is handed back to `adjudicate_slot_index`
    (returns `(names, reference system, reference names, staves printed)`) and paired with the named lineup by its rules unchanged; a WIDER one pairs its named staves by name and narrows the rest (`_narrow_beyond_the_lineup`)."""
    names = _names_by_system(ev, document)
    if not any(n is not None for row in names.values() for n in row):
        # ROADMAP 2.555 r4: a document where no system prints a name has no lineup to take from the names: the system keeps the answer
        # the widest-system rule gave it (a lone unnamed system IS the full lineup). Never a "no_reference" taken from silence.
        return None
    reference = _pick_named_reference(names)
    if reference is None:
        return Ruling.abstain("no_reference", n_staves=count.value, how="names")
    ref_system, ref_names = reference
    here_sys = ev.subject.at(Kind.SYSTEM)
    printed = _staves_printed(ev, document)
    span_here = len(printed.get(here_sys, {})) or int(count.value)
    span_ref = len(printed.get(ref_system, {})) or int(sizes.get(ref_system, 0))
    ref_count = sizes.get(ref_system)
    n_ref = max(span_ref, len(ref_names))
    # ⚠️ r4: THE LINEUP IS AS LONG AS THE STAVES THE REFERENCE SYSTEM PRINTS, NOT AS LONG AS ITS LAST PRINTED NAME. `_pick_named_reference`
    # returns the row cut at the last name; the widest-system rule always padded it to the system's staff count. Left cut, the unnamed
    # staves at the foot of the lineup vanish and `_place_in_family_block` (which runs BEFORE the bare-crook pairing and its roster veto)
    # sees a horn pair at the END of a short lineup and places a bare-crook staff on it, stepping over both.
    ref_names = list(ref_names) + [None] * (n_ref - len(ref_names))
    # ⚠️ A STAFF'S POSITION COUNTS EVERY STAFF THE SYSTEM PRINTS (its ordinal is its index among all of them, one-line staves included),
    # so the system's length here is that span, never the five-line count: Mahler p3 prints 17 five-line staves like the first page and
    # four one-line staves to the first page's one, and taking it as "the lineup by count" put its Contrabass on the first page's Cello.
    n_here, n_lineup = span_here, n_ref

    if here_sys == ref_system or (ref_count is not None and int(count.value) == int(ref_count) and span_here == span_ref):
        if instrument is not None and instrument.value is not None:
            return Ruling(value=int(ordinal.value), reason="named", used=(ordinal.id, instrument.id),
                          detail={"instrument": instrument.value.get("name") if isinstance(instrument.value, dict) else None,
                                  "n_staves": count.value, "reference": ref_system.to_key(), "how": "names"})
        return Ruling(value=int(ordinal.value), reason="full_lineup", used=(ordinal.id, count.id),
                      detail={"n_staves": count.value, "reference": ref_system.to_key(), "how": "names",
                              "note": "positional: the system prints the lineup's staves, no identity was read here"})

    if not any(n is not None for n in ref_names):
        return Ruling.abstain("reference_names_nothing", reference=ref_system.to_key())

    wider = span_here > span_ref or int(count.value) > int(ref_count or 0)
    if not wider:
        return names, ref_system, ref_names, n_here

    # ── a system WIDER than the lineup (divided strings, an added instrument): named staves by their names, the rest narrowed
    mine = names.get(here_sys, [])
    here = int(ordinal.value)
    pairing = _forced_pairing(mine, ref_names)
    detail = {"reference": ref_system.to_key(), "n_staves": n_here, "lineup_size": n_lineup, "how": "names"}
    if here < len(mine) and mine[here] is not None:
        slot = pairing[here]
        if slot is not None:
            return Ruling(value=int(slot), reason="paired_by_name",
                          used=(ordinal.id,) + ((instrument.id,) if instrument else ()),
                          detail={"instrument": mine[here], "ordinal": here, **detail})
        reason = "not_in_reference" if mine[here] not in ref_names else "ambiguous_pairing"
        return Ruling.abstain(reason, instrument=mine[here], **detail)
    return _narrow_beyond_the_lineup(here, pairing, n_ref, used=(ordinal.id, count.id), ordinal=here, **detail)


def _names_by_system(ev: Evidence, document) -> Dict[object, List[Optional[str]]]:
    """`{system subject: [instrument name or None, by staff ordinal]}`.

    ⚠️ INDEXED BY THE STAFF'S OWN ORDINAL WITHIN ITS SYSTEM, never by the
    verdict's arrival order: `Subject.staff` is system-local by construction
    and a system with a gap in its subject tree would otherwise slide every
    name up one, which is the failure this whole decision exists to refuse.
    """
    out: Dict[object, List[Optional[str]]] = {}
    for v in ev.verdicts(Q.INSTRUMENT, scope=Scope.SELF_AND_DESCENDANTS,
                         subject=document):
        sub = v.subject
        if sub.kind is not Kind.STAFF or not isinstance(v.value, dict):
            continue
        row = out.setdefault(sub.at(Kind.SYSTEM), [])
        while len(row) <= sub.staff:
            row.append(None)
        row[sub.staff] = v.value.get("name")
    return out


def _margin_texts_by_system(ev: Evidence, document) -> Dict[object, List[Optional[str]]]:
    """`{system subject: [raw Q.MARGIN_LABEL text or None, by staff ordinal]}`.

    ⚠️ ROADMAP 2.26. Mirrors `_names_by_system` exactly, but reads the
    OBSERVATION rather than `adjudicate_instrument`'s reduced verdict. The
    crook a tied name pairing needs (`"(C) Hr."` vs `"Hr. (Es)"` both
    resolving to the bare family name `Horn`, alias `hr`) is IN the row and
    was never carried into `Q.INSTRUMENT`'s value -- so a consumer stuck on
    the reduced name has a second, unreduced witness sitting right beside it
    on the very same subject, gathered by the same reader, at no new cost.
    """
    out: Dict[object, List[Optional[str]]] = {}
    for r in ev.rows(Q.MARGIN_LABEL, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=document):
        sub = r.subject
        if sub.kind is not Kind.STAFF:
            continue
        row = out.setdefault(sub.at(Kind.SYSTEM), [])
        while len(row) <= sub.staff:
            row.append(None)
        # last observation wins, matching `Record.value`'s own rule
        row[sub.staff] = r.value
    return out


def _crook_tokens(text: Optional[str]) -> frozenset:
    """The parenthetical CROOK fragments of a margin reading, normalised.

    ⚠️ ONLY the parenthetical content. `"(C) Hr."` -> `{"C"}`,
    `"Hr. (Es)"` -> `{"ES"}` -- the crook, and nothing `adjudicate_instrument`
    already used to name the instrument, so this can never re-decide what
    that decision already decided; it only ever disambiguates BETWEEN two
    slots that decision could not tell apart.
    """
    if not text:
        return frozenset()
    return frozenset(t.strip().upper() for t in re.findall(r"\(([^)]*)\)", text)
                     if t.strip())


def _bare_crook(text: Optional[str]) -> Optional[str]:
    """The crook token if `text` is a parenthetical crook AND NOTHING ELSE --
    no instrument word at all, unlike `_crook_tokens`'s `"(C) Hr."` case.

    ⚠️ ROADMAP 2.26b. This is `unnamed_in_short_system`'s own shape: measured
    on Brahms 1/i, `"(Es)"` (19 systems) and `"(C)"` (1) -- the plate keeps
    one shared `Hr.` for the braced pair and drops the instrument word on
    the LOWER staff only, leaving a bare crook with no root word for
    `adjudicate_instrument`'s lexicon to catch at all
    (`benchmarks/omr-staff-identity-2026-09/HORN-CROOK-RESEARCH.md`).
    """
    if not text:
        return None
    m = re.fullmatch(r"[\s.,;:]*\(([^)]*)\)[\s.,;:]*", text)
    if not m:
        return None
    tok = m.group(1).strip().upper()
    return tok or None


def _document_crook_owners(ev: Evidence, document, crook: str) -> Set[str]:
    """Instrument names the DOCUMENT'S OWN LABELLED LINEUP attaches to
    `crook`, anywhere -- not only the reference.

    ⚠️ ROADMAP 2.26b, SECOND CUT. The first cut asked the ROSTER for this
    and it is DEAD AT ZERO on every real record this repo holds: the
    catalog's `InstrDetail` says `"4 horns"`, never a crook
    (`HORN-CROOK-RESEARCH.md`). What actually decides it is the PLATE's own
    convention -- an abbreviation, once attached to an instrument anywhere
    in the piece, is not reused for a DIFFERENT instrument in the same
    piece. Every staff whose margin text carries BOTH a crook AND an
    instrument word (`"(C) Hr."`, and, if it existed here, `"(C) Tr."`) is
    a WITNESS to that convention, wherever in the document it prints --
    this scans all of them, not just the reference's.

    ⚠️ THIS IS AN INFERENCE FROM THE ENGRAVER'S CONVENTION, NOT A SECOND
    WITNESS. Every row read here is `Q.MARGIN_LABEL` -- the SAME source
    `group_matches`' reference read, widened to the whole document. It is
    named as what it is in `_try_bare_crook_pairing`'s own docstring and in
    `benchmarks/omr-staff-identity-2026-09/FINDINGS.md`, not dressed up as
    independent corroboration CLAUDE.md §10 would then rightly distrust.
    """
    owners: Set[str] = set()
    for r in ev.rows(Q.MARGIN_LABEL, scope=Scope.SELF_AND_DESCENDANTS,
                     subject=document):
        if crook not in _crook_tokens(r.value):
            continue
        iv = ev.verdict(Q.INSTRUMENT, subject=r.subject)
        if iv is not None and isinstance(iv.value, dict):
            nm = iv.value.get("name")
            if nm:
                owners.add(str(nm))
    return owners


def _roster_contradicts(ev: Evidence, document, crook: str, name: str) -> bool:
    """Does the ROSTER, WHERE IT SPEAKS AT ALL, name a DIFFERENT instrument
    for `crook`? An OPTIONAL VETO, never a requirement.

    ⚠️ `Q.ROSTER_ENTRY` is `source_kind: catalog` (`_work_roster` already
    refuses anything else; the dossier is `source_kind: encoding` and stays
    refused here, CLAUDE.md §8). Its `"crooked"` map (`{instrument: [crook,
    ...]}`) is an ADDITIVE, OPTIONAL enrichment `work_roster.py` does not
    populate today -- real Brahms's own catalog text names no crook at all,
    so this returns `False` (SILENT, never a contradiction) on every real
    roster this repo holds, and the placement proceeds on the document's
    own evidence alone. Wiring a producer is a further roadmap item.
    """
    rows = ev.rows(Q.ROSTER_ENTRY, scope=Scope.SELF_AND_ANCESTORS,
                   subject=document)
    if not rows:
        return False
    value = rows[-1].value
    if _work_roster(value) is None:
        return False   # tier refused -- same guard as the roster read above
    crooked = value.get("crooked") if isinstance(value, dict) else None
    if not isinstance(crooked, dict):
        return False
    roster_owners = set()
    for inst_name, crooks in crooked.items():
        if not isinstance(crooks, (list, tuple, set)):
            continue
        if crook in {str(c).strip().upper() for c in crooks}:
            roster_owners.add(str(inst_name))
    if not roster_owners:
        return False   # the roster carries crooks, just not for this one --
                        # silence, not a veto
    return name not in roster_owners


def _try_bare_crook_pairing(ev: Evidence, document, ref_system, ref_names,
                            ref_texts, my_text: Optional[str], *,
                            used: Tuple[str, ...]) -> Optional[Ruling]:
    """Place a BARE-CROOK staff on the other half of a braced pair, or
    return `None` -- the roadmap 2.26b rule.

    **The claim, stated so it can be argued with.** A staff whose margin
    text is only a crook `(X)` is the OTHER crook of a braced instrument
    pair IF (a) the reference lineup already shows that SAME instrument
    name repeated, with the SAME crook `X` among its members' own crooks --
    i.e. a staff already decided as that instrument, in the brace this
    crook belongs to -- AND (b) NO labelled staff ANYWHERE in the document
    attaches `X` to a DIFFERENT instrument -- the engraver's own
    abbreviation convention, read off every witness of it the plate
    carries, not assumed. The ROSTER, where it carries crook information at
    all, may VETO (b) but never supply it: real Brahms's own catalog names
    no crook at all, so (b) is answered from the plate alone there. Both
    (a) and a non-vetoed (b) must hold; failing either refuses, never
    guesses.

    ⚠️ (a) ALONE IS NOT ENOUGH: the reference lineup is the SAME kind of
    evidence (b) reads, merely narrowed to one system, and a rule that
    stopped at (a) would be trusting one system's print to settle a
    document-wide convention it has not checked.

    ⚠️ IT NEVER INVENTS A CANDIDATE. `group_matches`/`target` only ever
    narrow the reference's OWN already-decided rows, and `_document_crook_
    owners` only ever narrows further; a crook printed on more than one
    brace, attached to more than one instrument anywhere in the document,
    or vetoed by a roster that DOES carry crook data, all refuse rather
    than pick a first guess (CLAUDE.md rule 6).
    """
    bare = _bare_crook(my_text)
    if bare is None:
        return None

    by_name: Dict[str, List[int]] = {}
    for j, n in enumerate(ref_names):
        if n is not None:
            by_name.setdefault(n, []).append(j)

    group_matches = []
    for name, slots in by_name.items():
        if len(slots) < 2:
            continue   # a single-crook instrument is not a braced PAIR
        crooks = {c for j in slots
                 for c in _crook_tokens(ref_texts[j] if j < len(ref_texts)
                                        else None)}
        if bare in crooks:
            group_matches.append((name, slots))
    if len(group_matches) != 1:
        return None   # no brace carries this crook, or more than one does
    name, slots = group_matches[0]
    target = [j for j in slots
             if bare in _crook_tokens(ref_texts[j] if j < len(ref_texts)
                                      else None)]
    if len(target) != 1:
        return None   # the SAME crook printed on >1 slot of the SAME brace

    owners = _document_crook_owners(ev, document, bare)
    if owners != {name}:
        return None   # some OTHER labelled staff in the document attaches
                        # this crook to a different instrument -- refuse

    if _roster_contradicts(ev, document, bare, name):
        return None   # the roster carries crook data and names someone else

    return Ruling(
        value=int(target[0]), reason="paired_by_bare_crook", used=used,
        detail={"crook": bare, "instrument": name, "brace_slots": slots,
               "document_owners": sorted(owners), "my_text": my_text,
               "reference": ref_system.to_key()})


def _pick_reference(sizes, widest, names):
    """The document's reference lineup: a LARGEST system, the one naming most.

    Returns `(system subject, [name or None])`, or None where two equally
    large, equally well-named systems disagree about what they name -- which
    is a genuine "cannot tell" and must not be resolved by taking the first.
    """
    widest_systems = sorted(s for s, n in sizes.items() if n == widest)
    if not widest_systems:
        return None

    def named(sub):
        return sum(1 for n in names.get(sub, []) if n is not None)

    most = max(named(s) for s in widest_systems)
    best = [s for s in widest_systems if named(s) == most]

    def padded(sub):
        row = list(names.get(sub, []))
        while len(row) < widest:
            row.append(None)
        return row

    first = padded(best[0])
    if any(padded(s) != first for s in best[1:]):
        return None
    return best[0], first


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.555 -- THE LINEUP COMES FROM THE NAMES, NOT FROM THE WIDEST PAGE (flag `OMR_LINEUP_FROM_NAMES`, default ON since 2026-12-16), and A STAFF
# PRINTED ON ONE LINE IS COUNTED IN ITS SYSTEM (flag `OMR_ONE_LINE_STAFF_COUNTED`, default OFF).
#
# THE RULE, as a musician says it: the lineup is the list of instruments the score NAMES, read off the system that names the most
# instruments (then the most of its staves) -- a movement's first page, which prints every instrument's name in full. A later system with MORE staves than that one (cellos and
# basses divided onto two staves each, an added instrument) does not replace it: its staves are matched to the lineup by their own printed
# names, and a staff it prints beyond the lineup with no name of its own is narrowed to the lineup slots between its named neighbours, never
# decided. A system is the lineup itself, staff for staff, only where it prints exactly as many staves as the reference (one-line staves
# counted); NEVER a reference taken by the number of staves, never one chosen from two systems that name equally many staves differently
# (it abstains `no_reference`), never a named staff renamed (this assigns SLOTS; a staff's name is only what its own margin read).
#
# CAUSE (2.552, Mahler 5 / Peters 1904): the reference was the WIDEST system by five-line count; pages 2 and 9 print 18 five-line staves
# because the cellos and basses divide ("get."), the first page prints 17 with every name in full; the two tied pages read different name
# rows (one prints three one-line percussion staves, the other one), `_pick_reference` abstained, and 9 of 11 systems (144 staves) were held
# out `no_reference`. On the four earlier scores the reference was already the first system naming the most staves (Litolff p1, Brahms
# p1 -- its p0 reads 13 of 14 names --, Mozart p0, Tchaikovsky p136): this rule picks the same system there.
#
# CONVENTION ASSUMED (ours, NOT CONFIRMED): the first page of a movement names every staff; a page that divides a section prints the
# division's staves under the section's name ("Vcelle. get."). WHAT WOULD FALSIFY IT: a later system naming more staves than the first
# page and naming them differently (the rule then abstains, it never picks).
# ⚠️ THE BRIEF ASKED FOR "a system that names EVERY staff". Our READING names every staff of the first page on 1 of 5 scores (Litolff):
# Brahms p0 misses one horn crook line ("in C 1 2"), Mozart p0 one Violino I with no margin text read, Tchaikovsky p136 "Piccelo." (OCR),
# Mahler p0 the lower horn staff of the brace ("|") and its one-line staff. Requiring every staff named would take the reference away from
# four scores whose reference is right today; "names the most instruments" is the reading of the same convention that keeps them.
# ─────────────────────────────────────────────────────────────────────────────

LINEUP_FROM_NAMES_ENV = "OMR_LINEUP_FROM_NAMES"
ONE_LINE_STAFF_COUNTED_ENV = "OMR_ONE_LINE_STAFF_COUNTED"


def _flag_on(env: str) -> bool:
    import os
    return os.environ.get(env, "").strip().lower() in ("1", "true", "yes", "on")


def lineup_from_names_enabled() -> bool:
    """`OMR_LINEUP_FROM_NAMES` (ROADMAP 2.555), default ON (landed 2026-12-16; deny-list: set it to 0 to disable)."""
    import os
    return os.environ.get(LINEUP_FROM_NAMES_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def one_line_staff_counted_enabled() -> bool:
    """`OMR_ONE_LINE_STAFF_COUNTED` (ROADMAP 2.555), default OFF."""
    return _flag_on(ONE_LINE_STAFF_COUNTED_ENV)


def _pick_named_reference(names: Dict[object, List[Optional[str]]]):
    """ROADMAP 2.555: the system that NAMES THE MOST INSTRUMENTS (then the most of its staves), and the names it reads (by position).

    Returns `(system subject, [name or None])`, or None where no system names anything, or where two systems name equally many
    instruments and staves and read different names (a genuine "cannot tell": never resolved by taking the first). Where several read
    the SAME names, the first in document order. The number of staves a system prints plays no part.
    ⚠️ INSTRUMENTS FIRST, MEASURED: by staves named alone, Mahler p7 and p8 (16 staves named each: every five-line staff, the flutes
    tacet) outrank the first page (15: its lower horn staff reads "|"), tie with each other on different rows, and the rule abstained
    on the whole movement; the first page names 14 instruments, p7 13. Pure."""
    def named(row):
        # the INSTRUMENTS it names first (the lineup is the list of instruments), then how many of its staves it names
        return (len({n for n in row if n is not None}), sum(1 for n in row if n is not None))

    rows = {s: list(r) for s, r in names.items() if named(r)[1]}
    if not rows:
        return None
    most = max(named(r) for r in rows.values())
    best = sorted(s for s, r in rows.items() if named(r) == most)
    width = max(len(rows[s]) for s in best)

    def padded(sub):
        return rows[sub] + [None] * (width - len(rows[sub]))

    first = padded(best[0])
    if any(padded(s) != first for s in best[1:]):
        return None
    return best[0], first


def _staves_printed(ev: Evidence, document) -> Dict[object, Dict[int, int]]:
    """ROADMAP 2.555: `{system subject: {staff index: number of lines found}}` -- every staff the staff finder found, five-line and
    one-line, from the `Q.STAFF_LINES` rows (a one-line percussion staff has one; it has no `Q.STAFF_ORDINAL`, because it has no bar
    cells)."""
    out: Dict[object, Dict[int, int]] = {}
    for r in ev.rows(Q.STAFF_LINES, scope=Scope.SELF_AND_DESCENDANTS, subject=document):
        sub = r.subject
        if sub.kind is not Kind.STAFF:
            continue
        n = len(r.value) if isinstance(r.value, (list, tuple)) else None
        if n:
            out.setdefault(sub.at(Kind.SYSTEM), {})[int(sub.staff)] = n
    return out


def _narrow_beyond_the_lineup(here: int, pairing: List[Optional[int]], n_ref: int,
                              used: Tuple[str, ...], **detail) -> Ruling:
    """ROADMAP 2.555: a staff of a system WIDER than the lineup that reads no name of its own (the second staff of divided cellos, a
    "get." line): one of the lineup slots strictly between the slots its nearest NAMED neighbours above and below were matched to --
    narrowed, never decided (two staves of a divided section can stand where the lineup prints one, and which slot a staff without a name
    continues is exactly what the page does not say). Abstains `beyond_the_lineup_no_room` where no slot lies between them."""
    lo = next((pairing[i] for i in range(here - 1, -1, -1) if i < len(pairing) and pairing[i] is not None), -1)
    hi = next((pairing[i] for i in range(here + 1, len(pairing)) if pairing[i] is not None), n_ref)
    cands = [j for j in range(lo + 1, hi) if 0 <= j < n_ref]
    if not cands:
        return Ruling.abstain("beyond_the_lineup_no_room", between=[lo, hi], **detail)
    return Ruling.narrow([Candidate(value=int(j), support=1.0) for j in cands], "beyond_the_lineup",
                         used=used, between=[lo, hi], **detail)


# ─────────────────────────────────────────────────────────────────────────────
# The unnamed block at the foot of a system
# ─────────────────────────────────────────────────────────────────────────────

#: How many reference slots the block may fall short of and still be placed at
#: all.
#:
#: ⚠️⚠️ THIS IS NOT SEAN'S "4 OR 5" AS A CONSTANT -- IT IS THE STRUCTURE THAT
#: PRODUCES IT. Sean's rule is *"4 or 5 staves that showed up last in the
#: system without a name in the margin are almost surely strings"*, and on a
#: document whose reference string run is FIVE slots long a deficit of at most
#: one admits exactly a block of four or five. Written as a deficit it carries
#: to a plate whose string run is a different length, and it says WHY the
#: window is where it is: at a deficit of one the block is short by a single
#: slot, which on an orchestral page is the condensed `Violoncello e Basso`.
#: At two or more, front-aligning is a guess about WHICH slots went missing
#: and the rule refuses rather than picking.
#:
#: ⚠️ A block of 1-2 staves is refused by this same number rather than by a
#: separate floor, which matters because that case is UNMEASURED -- this plate
#: never prints one.
FAMILY_BLOCK_MAX_DEFICIT = 1


def _reference_instruments(ev: Evidence, ref_system) -> List[Optional[dict]]:
    """`[the instrument verdict's value or None, by staff ordinal]`.

    ⚠️ THE FAMILY IS READ OFF THE VERDICT, NEVER RE-DERIVED FROM THE NAME.
    `adjudicate_instrument` already puts `family` on the value it returns, so
    asking `instruments.lookup` again here would be a second resolution of a
    question this pipeline has already answered -- two copies of one rule,
    free to drift, which is the fault `work_roster.decide` is imported rather
    than restated to avoid.
    """
    out: List[Optional[dict]] = []
    for v in ev.verdicts(Q.INSTRUMENT, scope=Scope.SELF_AND_DESCENDANTS,
                         subject=ref_system):
        sub = v.subject
        if sub.kind is not Kind.STAFF or not isinstance(v.value, dict):
            continue
        while len(out) <= sub.staff:
            out.append(None)
        out[sub.staff] = dict(v.value)
    return out


def _trailing_family_run(families: List[Optional[str]]) -> Tuple[Optional[int],
                                                                Optional[str]]:
    """`(first index, family)` of the reference's TRAILING same-family run.

    ⚠️⚠️ THIS IS WHERE "THE STRINGS" COMES FROM, AND IT IS NOT A WORD LIST.
    The probe that measured this rule found the string slots with a tuple of
    spellings (`Violino`, `Viola`, ...), which is the hand-list antipattern
    and would also have been WRONG here: the lexicon reads a printed `Basso.`
    as a BASS VOICE, so a family test over the printed strings drops the
    bottom slot and the whole block slides. What the reference actually says
    is that its last five slots are `string`, `string`, `string`, `string`,
    `string` -- a run this walks off the end of the lineup, naming no
    instrument and no publisher.
    #
    ⚠️ IT CLAIMS NOTHING ABOUT WHICH FAMILY. On an orchestral score the
    trailing run is the strings because that is where an engraver puts them;
    on a wind band it would be something else and the rule would still be
    asking the same question -- *what is the block of like instruments at the
    bottom of this lineup* -- rather than looking for a word it knows.
    """
    i = len(families)
    fam = None
    while i > 0 and families[i - 1] is not None and \
            (fam is None or families[i - 1] == fam):
        fam = families[i - 1]
        i -= 1
    if fam is None or i >= len(families):
        return None, None
    return i, fam


#: ROADMAP 2.541 (default ON, landed 2026-12-15; deny-list: 0/false/no/off or empty turns it off). STAGED ADJUDICATE.
FAMILY_BLOCK_NEEDS_CLEFS_ENV = "OMR_FAMILY_BLOCK_NEEDS_CLEFS"


def family_block_needs_clefs_enabled() -> bool:
    """`OMR_FAMILY_BLOCK_NEEDS_CLEFS` -- default ON (deny-list: 0, false, no, off or empty turns it off)."""
    import os
    return os.environ.get(FAMILY_BLOCK_NEEDS_CLEFS_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


#: The clefs a STRING part prints at the START of a system. Sean, 2026-12-15 (DECISIONS; page-facts §4), asked *"At the start
#: of a line, does a five-staff string system always read treble, treble, alto, bass, bass (allowing the cello an occasional
#: tenor or treble clef)?"*: *"Yes, at a line's start"*. Scope: general, at a system start only. Every other instrument's set
#: is OURS (the registry's `default_clef` plus `ALTERNATING_CLEFS`), not confirmed, and may only NARROW.
STRING_SYSTEM_START_CLEFS: Dict[str, Tuple[str, ...]] = {
    "Violin": ("treble",),
    "Viola": ("alto",),
    "Cello": ("bass", "tenor", "treble"),
    "Contrabass": ("bass",),
}


def _system_start_clefs(instrument: Optional[dict]) -> Optional[Tuple[str, ...]]:
    """The clefs this slot's instrument prints at a system start, or None for no opinion."""
    if not isinstance(instrument, dict):
        return None
    name = instrument.get("name")
    if name in STRING_SYSTEM_START_CLEFS:
        return STRING_SYSTEM_START_CLEFS[str(name)]
    return _admissible_clefs(instrument)


def _clashes(reads: Sequence[Optional[str]], slots: Sequence[int],
             ref_instruments: List[Optional[dict]]) -> int:
    """How many READ clefs the slots' instruments never print at a system start (an unread clef clashes with nothing)."""
    n = 0
    for r, s in zip(reads, slots):
        adm = _system_start_clefs(ref_instruments[s] if s < len(ref_instruments) else None)
        if r is not None and adm is not None and r not in adm:
            n += 1
    return n


def _family_block_clef_gate(ev: Evidence, b0: int, n: int, run: List[int],
                            ref_instruments: List[Optional[dict]],
                            families: List[Optional[str]], family: str,
                            floor: int) -> dict:
    """ROADMAP 2.541. DOES THE BLOCK'S OWN CLEF INK LET COUNTING NAME ITS FAMILY?

    The block rule (Sean 2026-09-17, unnamed staves at the FOOT of a system) names a block by its COUNT; on a system that prints
    no names at all the count is all there is, and five woodwind staves count the same as five strings (Tchaikovsky pdf 141/1-2).
    The rule, in a musician's words: **the block is the family it counts as only where the clefs at the start of its staves are
    the ones that family prints there.** Three answers:

    * DECIDE (as before) where no read clef clashes with the family's slots and no OTHER family of the reference lineup fits
      the read clefs -- for the strings, the alto clef in the viola's place is what no other family prints;
    * DECIDE where no read clef clashes but the clef that would tell the families apart is UNREAD and another family fits too:
      the count decides, as it always did, because on four records every such block was right by the print (Step 0: 2 of 2;
      11 of 11 with lane 2.539's unread violas) -- and the detail says so (`basis: "count_with_clefs_unread"`);
    * NARROW where a read clef is one the family's instrument never prints at a system start (a treble clef in the viola's
      place). The candidates are this family's slot and the slots of every other family that fits the read clefs no worse,
      with the clash counts and a signed margin (other family's clashes minus this family's: below zero, the other fits better).

    ⚠️ NEVER a decided slot on a staff whose read clef that slot's instrument never prints at a system start. A misread clef
    therefore narrows a right block too (2.539's alto read as bass): that cost is counted, never hidden by excusing the read.
    ⚠️ Only the staves of the block are asked; a named staff above it is never touched (never overturning a printed name).
    ⚠️ The other families come from the REFERENCE lineup (the document's widest system), below the slots the named staves
    above have taken, in order, one family at a time -- not from a hand list.
    """
    system = ev.subject.at(Kind.SYSTEM)
    reads: List[Optional[str]] = []
    for o in range(b0, n):
        sub = Subject(Kind.STAFF, page=system.page, system=system.system, staff=o)
        reads.append(_clef_read_at(ev, sub))
    k = n - b0
    mine = list(run[:k])
    c_mine = _clashes(reads, mine, ref_instruments)

    import itertools
    others: Dict[str, dict] = {}
    for fam in sorted({f for f in families if f is not None and f != family}):
        slots = [s for s, f in enumerate(families) if f == fam and s > floor]
        if len(slots) < k:
            continue
        best, maps = None, []
        for combo in itertools.combinations(slots, k):
            c = _clashes(reads, combo, ref_instruments)
            if best is None or c < best:
                best, maps = c, [combo]
            elif c == best:
                maps.append(combo)
            if len(maps) > 500:
                break
        others[fam] = {"clashes": best, "placements": len(maps), "maps": maps}
    c_other = min((o["clashes"] for o in others.values()), default=None)
    fits_other = [f for f, o in others.items() if o["clashes"] == 0]
    summary = {"reads": reads, "clashes": c_mine,
               "other_families": {f: {"clashes": o["clashes"], "placements": o["placements"]}
                                  for f, o in others.items()},
               "margin": (None if c_other is None else int(c_other - c_mine))}
    if c_mine == 0:
        if not fits_other:
            summary["basis"] = "clefs_fit_this_family_only" if any(r is not None for r in reads) \
                else "count_with_clefs_unread"
            return {"verdict": "decide", "summary": summary}
        summary["also_fits"] = fits_other
        if any(r is None for r in reads):
            summary["basis"] = "count_with_clefs_unread"
            return {"verdict": "decide", "summary": summary}
        summary["basis"] = "every_clef_read_fits_another_family_too"
    else:
        summary["basis"] = "a_read_clef_this_family_never_prints_here"
    cands: List[List[int]] = [[mine[i]] for i in range(k)]
    for f, o in others.items():
        if o["clashes"] is None or o["clashes"] > c_mine:
            continue
        for m in o["maps"]:
            for i in range(k):
                if m[i] not in cands[i]:
                    cands[i].append(int(m[i]))
    summary["candidate_families"] = [family] + [f for f, o in others.items()
                                                if o["clashes"] is not None and o["clashes"] <= c_mine]
    return {"verdict": "narrow", "summary": summary, "candidates": cands}


def _place_in_family_block(ev: Evidence, here: int,
                           mine: List[Optional[str]],
                           pairing: List[Optional[int]],
                           ref_system, ref_names: List[Optional[str]],
                           n_staves: int,
                           used: Tuple[str, ...]) -> Optional[Ruling]:
    """Place an unnamed staff by the BLOCK it stands in, or return None.

    Sean, 2026-09-17, on a plate whose strings are labelled on the opening
    system and nowhere else: *"If we had 4 or 5 staves that showed up last in
    the system without a name in the margin they are almost surely strings."*
    That is a claim about a SUFFIX, and the suffix is what makes it safe: the
    rule never looks above the block, so whatever is wrong up there -- a
    tacet trumpet, an unread horn -- cannot move it.

    **What this returns, and the difference is the whole point.**

    * a DECIDED slot, where the block exactly fills the reference's trailing
      family run and position is therefore FORCED by counting alone. Nothing
      is being guessed: there is one order-preserving map and this is it;
    * a NARROWED verdict naming every slot the staff could still be, where
      the block is SHORT of the run. That is *"it is one of these"*, and
      until `Ruling.narrow` existed it had nowhere to live -- which is why
      this decision abstained on all 25 of them;
    * `None`, where the block is not a suffix, or is longer than the run, or
      falls short by more than `FAMILY_BLOCK_MAX_DEFICIT`. The caller
      abstains exactly as it did before.

    ⚠️⚠️ THE CONVENTION THAT CHOOSES AMONG A NARROWING IS NOT HERE, AND MUST
    NOT COME HERE. Front-aligning a short block -- *"the missing slot is the
    condensed pair at the BOTTOM"* -- is true of every system of this
    document and is a claim about ENGRAVING PRACTICE, not about anything the
    page forces. It is BEST rather than FORCED, so it belongs in INFER, where
    it is labelled and where the clef may argue with it. See
    `inferences.collapse_slot_index_to_family_block`.

    ⚠️ NO CLEF IS READ HERE, and that is what dissolves the circularity this
    rule has been blocked on. `adjudicate_clef` weights the instrument at 1.0
    in the other direction and is ORDER 9 against this decision's 6, so
    reading `Q.CLEF` would close a cycle and read `None` besides. The raw
    `Q.CLEF_GLYPH` observation is not the verdict and carries no such
    dependency -- and even that is left to INFER, so that ADJUDICATE's answer
    here rests on POSITION and nothing else.

    ⚠️ THE RUN IS TRIMMED BY WHAT THE NAMED STAVES ALREADY TOOK. A system
    that labels its Violino I puts a named staff inside the trailing run, and
    the block below it is then not the whole section. Slots at or below the
    highest FORCED named pairing are removed before anything is counted.
    """
    # ⚠️⚠️ `mine` STOPS AT THE LAST NAMED STAFF, AND THE FIRST VERSION OF
    # THIS RULE REACHED NOTHING BECAUSE OF IT. `_names_by_system` grows its
    # row only when it has a name to put in one, so a system of eleven staves
    # whose last four are unnamed hands back a list of SEVEN -- and a list
    # that ends early is indistinguishable from a system that ends early.
    # That is the ABSENT/DECLINED collapse `record.py` exists to prevent,
    # happening in a local variable: the unnamed suffix this rule is entirely
    # about is exactly the part the structure cannot represent. The system's
    # own staff count is the only thing that says how long the row really is.
    n = int(n_staves)
    mine = list(mine[:n]) + [None] * max(0, n - len(mine))
    if here >= n or mine[here] is not None:
        return None

    # The block: the trailing run of staves this system did not name.
    b0 = n
    while b0 > 0 and mine[b0 - 1] is None:
        b0 -= 1
    if here < b0:
        # ⚠️ AN INTERIOR UNNAMED STAFF IS A DIFFERENT QUESTION AND GETS NO
        # ANSWER HERE. The claim is about a block at the FOOT of the system;
        # a staff with names both above and below it is bounded on both
        # sides and wants the name pairing, which already refused it.
        return None

    ref_instruments = _reference_instruments(ev, ref_system)
    families = [(d or {}).get("family") for d in ref_instruments]
    start, family = _trailing_family_run(families)
    if start is None:
        return None

    # ⚠️ Slots the named staves above have already been FORCED onto are not
    # available to the block. `pairing` is `_forced_pairing`'s answer, so an
    # unforced name removes nothing -- which is the conservative direction:
    # it leaves the run wider and the answer less forced, never more.
    taken = [p for p in pairing[:b0] if p is not None]
    floor = max(taken) if taken else -1
    run = [s for s in range(start, len(ref_names)) if s > floor]

    k = n - b0
    if not run or k > len(run):
        return None
    deficit = len(run) - k
    if deficit > FAMILY_BLOCK_MAX_DEFICIT:
        return None

    i = here - b0
    def _expected_clef(slot):
        d = ref_instruments[slot] if slot < len(ref_instruments) else None
        return (d or {}).get("expected_clef")

    shared = {"block_size": k, "block_first_ordinal": b0, "block_index": i,
              "deficit": deficit, "family": family,
              "run": list(run), "front_aligned": run[i],
              # ⚠️ CARRIED HERE SO THAT INFER NEED NOT RE-READ THE REFERENCE.
              # The clef a slot's instrument is WRITTEN IN is a fact about
              # that instrument (`Instrument.default_clef`) and is already on
              # the verdict this function is reading; a rule that went back
              # for it would be a second traversal free to disagree with this
              # one about which system the reference is.
              "run_clefs": [_expected_clef(s) for s in run],
              "reference": ref_system.to_key(),
              "instrument": ref_names[run[i]] if run[i] < len(ref_names) else None}

    if deficit == 0:
        if family_block_needs_clefs_enabled():
            gate = _family_block_clef_gate(ev, b0, n, run, ref_instruments,
                                           families, family, floor)
            shared["clef_gate"] = gate["summary"]
            if gate["verdict"] == "narrow":
                # ROADMAP 2.541: "it is one of these" -- this family's slot and
                # every slot another family's placement gives this staff where
                # that family fits the read clefs at least as well. Equal support:
                # the order is not ours to claim (see the narrowing below).
                slots = gate["candidates"][i]
                return Ruling.narrow(
                    [Candidate(value=int(s), support=1.0) for s in slots],
                    "family_block_clefs_disagree", used=used, **shared)
        return Ruling(value=int(run[i]), reason="family_block",
                      used=used, detail=shared)

    # ⚠️⚠️ EVERY CANDIDATE CARRIES THE SAME SUPPORT, DELIBERATELY. The reader
    # genuinely cannot choose between them -- `Candidate.support`'s own
    # docstring says *"the ORDER is the claim"*, so ordering these would be
    # this decision asserting the very convention it is handing on. An equal
    # support is the honest statement that position alone has run out.
    cands = [Candidate(value=int(run[i + j]), support=1.0)
             for j in range(deficit + 1)]
    return Ruling.narrow(cands, "family_block_not_forced",
                         used=used, **shared)

# ─────────────────────────────────────────────────────────────────────────────
# The three channels, as CONSTRAINTS on the order-preserving map
#
# Sean, 2026-09-22: *"margin names, instrumentation lists from the doc or a
# dossier, Order, family brackets should all come first in determining what the
# instrument is"* -- and the clef only where we are sure of it, because *"the
# clef is a small part of deciding what the instrument is and we would need to
# be sure of the clef to have it impact the instrument."*
#
# REACH, measured before this was written
# (`benchmarks/omr-instrument-channels-2026-09/FINDINGS.md`), on the staves
# whose instrument ABSTAINED, with ZERO GRAFTS in every arm on both documents:
#
#   channel added            Litolff /25      Breitkopf /40
#   order alone                   0                38
#   + family block                5                38
#   + clef                       18                38
#
# ⚠️⚠️ ORDER ALONE FORCES NOTHING ON THE DOCUMENT THAT NEEDS IT, and the
# reason is structural: Litolff's unnamed staves are a TRAILING block, so no
# named neighbour stands below them and the whole block slides. Breitkopf
# INVERTS it -- 38 of 40 from order alone, because its unnamed staves are
# interleaved among named ones and bounded on both sides. Neither document
# could have shown that on its own.
# ─────────────────────────────────────────────────────────────────────────────

#: Which clefs a slot's part may be PRINTED in, where that is not the one the
#: lexicon calls default.
#:
#: ⚠️⚠️ THIS IS MEASURED, NOT ASSUMED, AND IT IS WHAT MAKES THE CLEF CHANNEL
#: SURVIVE A SECOND PUBLISHER. `probe_clef_stability.py` asks both shared
#: records whether a slot's clef is a constant of that slot, over staves the
#: shipped reader had already placed: Litolff 37 agree / 1 disagree, Breitkopf
#: 70 / 4 -- and EVERY disagreement is a Cello or a Bassoon. Breitkopf's
#: reference system reads its cello slot `tenor` while three later systems read
#: the same slot `bass`, ALL FOUR AT MARGIN 4.5, i.e. four confident readings
#: of a part that genuinely changes clef.
#:
#: ⚠️ So the obvious rule -- *a staff may take a slot whose own staff on the
#: REFERENCE system read the same clef* -- is REFUTED: it makes 5 of
#: Breitkopf's 6 systems unsatisfiable and the clef channel is discarded on
#: every one of them. Taking each slot's admissible clefs from the INSTRUMENT
#: instead reaches the same 18 on Litolff and is refused on no system of
#: either document.
ALTERNATING_CLEFS: Dict[str, Tuple[str, ...]] = {
    "Cello": ("bass", "tenor"),
    "Bassoon": ("bass", "tenor"),
    "Contrabassoon": ("bass", "tenor"),
    "Trombone": ("bass", "tenor"),
}

#: A system this ambiguous is a "cannot tell", not a slow one.
_MAX_ASSIGNMENTS = 200000


def _admissible_clefs(instrument: Optional[dict]) -> Optional[Tuple[str, ...]]:
    """Every clef this slot's part may be printed in, or None for no opinion."""
    if not isinstance(instrument, dict):
        return None
    name = instrument.get("name")
    alt = ALTERNATING_CLEFS.get(str(name)) if name else None
    if alt is not None:
        return alt
    expected = instrument.get("expected_clef")
    return (str(expected),) if expected else None


def _clef_read_at(ev: Evidence, subject) -> Optional[str]:
    """This staff's clef as GATHER saw it, or None -- CONSERVATIVELY.

    ⚠️⚠️ IT MAY NOT READ `Q.CLEF`, AND THE DOCSTRING OF THIS FILE USED TO SAY
    IT SHOULD. `Q.CLEF` is a VERDICT at `ORDER` 9 while this decision runs at
    6, so reading it returns None and would close a cycle besides
    (`adjudicate_clef` weighs `Q.INSTRUMENT`, which this decision's own input
    is). The reachable objects are the GATHER facts, available at every ORDER
    and carrying no deduced identity: a glyph is a reading of ink.

    ⚠️ THE LOCATOR IS ASKED FIRST because it is the only reader that names
    WHICH C clef -- `_GLYPH_TO_CLEF` maps no C clef at all, on purpose, since
    a C clef is one glyph on five different lines and the CLASS can never say
    which. Measured on Litolff: the detector fires on ZERO C clefs across the
    whole record (74 `clefG`, 17 `clefF`, 0 `clefC`) and the CV locator names
    4 of the 7 printed violas.

    ⚠️ DISAGREEMENT IS NO OPINION, NEVER A VOTE. A measure cell is the staff
    plus four staff spaces of air, so a neighbour's clef lands in it and
    `gather_clef` emits EVERY candidate -- 101 glyph rows over 75 staves on
    one record. Picking between them is `adjudicate_clef`'s job, with its own
    weights and its own right to abstain; a second, cheaper copy of that
    contest here is exactly the drift this file imports `work_roster.decide`
    to avoid. So: all the rows agree, or this says nothing.

    ROADMAP 2.324 (landed ON 2026-11-21): GATHER's one clef reading is the page-wide pass's header read of THIS staff (a READ kind;
    one answer or none, as below) -- the locator and the per-cell detector read are retired.
    """
    from .. import clef_pagewide as _CP

    kinds = {str((r.detail or {}).get("kind")) for r in _CP.header_reads(ev.rows(Q.CLAIMED_AREA, subject=subject))
             if (r.detail or {}).get("kind")}
    return kinds.pop() if len(kinds) == 1 else None


def _block_map(system_blocks: List[Optional[int]],
               reference_blocks: List[Optional[int]]) -> Optional[Dict[int, int]]:
    """`{this system's family block -> the reference's}`, or None.

    ⚠️ ORDER-PRESERVING AND EQUAL-COUNT ONLY. A system printing FEWER family
    blocks than the reference has had a whole section go tacet, and WHICH
    section is precisely what this would then be guessing. It returns None and
    the caller drops the channel rather than aligning anyway.
    """
    a, b = _block_runs(system_blocks), _block_runs(reference_blocks)
    if not a or not b or len(a) != len(b):
        return None
    return dict(zip(a, b))


def _block_runs(seq: Sequence[Optional[int]]) -> List[int]:
    out: List[int] = []
    for x in seq:
        if x is None:
            return []
        if not out or out[-1] != x:
            out.append(x)
    return out


def _admissible(staff_index: int, names: List[Optional[str]],
                blocks: List[Optional[int]], clefs: List[Optional[str]],
                ref_names: List[Optional[str]],
                ref_blocks: List[Optional[int]],
                ref_clefs: List[Optional[Tuple[str, ...]]],
                block_map: Optional[Dict[int, int]],
                use_clef: bool, use_block: bool) -> Optional[Set[int]]:
    """The slots this staff may take, or None where no channel has an opinion.

    ⚠️⚠️ A REFERENCE SLOT THE DOCUMENT COULD NOT READ MUST WIDEN THE CANDIDATE
    SET, NEVER EMPTY IT, and the probe that measured this got it wrong first
    and was caught by its own no-solution counter. Breitkopf's reference lineup
    has THREE slots whose margin the reader could not resolve -- one of them
    the horn staff whose label truncates to `'(C)'` -- and requiring a named
    staff to match a slot NAME made every system holding them unsatisfiable.
    `None` on the reference side means *we do not know what this slot is*, and
    it excludes nobody.
    """
    sets: List[Set[int]] = []
    mine = names[staff_index] if staff_index < len(names) else None
    if mine is not None:
        sets.append({i for i, nm in enumerate(ref_names)
                     if nm is None or nm == mine})
    if use_block and block_map is not None:
        block = blocks[staff_index] if staff_index < len(blocks) else None
        if block is not None and block in block_map:
            want = block_map[block]
            sets.append({i for i, b in enumerate(ref_blocks)
                         if b is None or b == want})
    # ⚠️⚠️ THE CLEF SPEAKS ABOUT UNNAMED STAVES ONLY, AND THAT IS MEASURED
    # RATHER THAN TIDY. A named staff is already pinned by its name, so a clef
    # constraint on it can add nothing -- and it can subtract everything: on
    # Litolff p2/s1 the Fagotti's FALSE `tenor` (the CV locator firing
    # unopposed on one crop, which `adjudicate_clef` then decides at a margin
    # of exactly its floor) names a clef NO reference slot admits, the system
    # goes unsatisfiable and the whole channel is dropped for it. FOUR forced
    # staves, lost to one wrong reading on a staff the clef was never needed
    # for.
    if use_clef and mine is None:
        clef = clefs[staff_index] if staff_index < len(clefs) else None
        if clef is not None:
            sets.append({i for i, adm in enumerate(ref_clefs)
                         if adm is None or clef in adm})
    if not sets:
        return None
    out: Set[int] = set(range(len(ref_names)))
    for one in sets:
        out &= one
    return out


def _assignments(n_staves: int, allowed: Dict[int, Optional[Set[int]]],
                 n_slots: int) -> List[Tuple[int, ...]]:
    """Every STRICTLY INCREASING staff->slot map the channels still permit.

    ⚠️ The strictness is `[C62]` and nothing else: *a printed score may OMIT a
    tacet part; it may never REORDER one.*
    """
    out: List[Tuple[int, ...]] = []

    def walk(ordinal: int, lo: int, acc: List[int]) -> None:
        if len(out) > _MAX_ASSIGNMENTS:
            return
        if ordinal == n_staves:
            out.append(tuple(acc))
            return
        hi = n_slots - (n_staves - ordinal)
        for slot in range(lo, hi + 1):
            ok = allowed.get(ordinal)
            if ok is not None and slot not in ok:
                continue
            acc.append(slot)
            walk(ordinal + 1, slot + 1, acc)
            acc.pop()

    walk(0, 0, [])
    return out


def _solve(n_staves: int, names, blocks, clefs, ref_names, ref_blocks,
           ref_clefs, block_map) -> Tuple[List[Tuple[int, ...]], List[str]]:
    """`(assignments, channels dropped)`.

    ⚠️⚠️ A CHANNEL MAY NARROW OR ABSTAIN; IT MAY NEVER EMPTY THE SOLUTION SET.
    Where one makes a system unsatisfiable it is DROPPED for that system and
    the fact is recorded, because a constraint that deletes the right answer is
    worse than one that never spoke. That is Sean's *evidence contributes, it
    never gates* made mechanical, and the WEAKEST channel goes first -- his
    ordering, with the clef last.
    """
    dropped: List[str] = []
    use_clef, use_block = True, True
    while True:
        allowed = {i: _admissible(i, names, blocks, clefs, ref_names,
                                  ref_blocks, ref_clefs, block_map,
                                  use_clef, use_block)
                   for i in range(n_staves)}
        sols = _assignments(n_staves, allowed, len(ref_names))
        if sols:
            return sols, dropped
        if use_clef:
            use_clef = False
            dropped.append("clef")
            continue
        if use_block:
            use_block = False
            dropped.append("family_block")
            continue
        return [], dropped


def _constrained_slots(ev: Evidence, here: int,
                       mine: List[Optional[str]], ref_system,
                       ref_names: List[Optional[str]],
                       ref_instruments: List[Optional[dict]],
                       n_staves: int,
                       clefs: List[Optional[str]]) -> Tuple[Optional[Set[int]],
                                                            List[str]]:
    """`(the slots every surviving assignment allows this staff, dropped)`.

    A SET, not a Ruling, and the difference is what keeps the shipped path
    intact: the caller FILTERS `_place_in_family_block`'s narrowing with this
    rather than replacing it, so the block keeps its shape, its reason and its
    detail and `inferences.collapse_slot_index_to_family_block` still sees the
    members it reasons about.

    ⚠️⚠️ THE FIRST CUT RETURNED A RULING AND DECIDED DIRECTLY, AND THE ARM
    CAUGHT WHAT THAT COST. Deciding two members of a block REMOVED them from
    `_block_members`, which requires the narrowings to cover `0..k-1`; the
    block then had holes, INFER skipped it whole, and TWO Violas that the
    shipped path places correctly came out narrowed instead. A branch that is
    additive in its own terms can still subtract through a rule downstream of
    it, and only a per-staff base-vs-arm control shows it.

    ⚠️ IT NAMES NOTHING. The value is a SLOT; whether that slot has a name is
    the reference system's business, and on Breitkopf 10 of 38 placed staves
    land on slots the reader itself could not name. Placement reach and naming
    reach are different numbers and this is the first.
    """
    system = ev.subject.at(Kind.SYSTEM)

    # ⚠️ `mine` STOPS AT THE LAST NAMED STAFF -- `_names_by_system` grows its
    # row only when it has a name to put in one, so a system whose last four
    # staves are unnamed hands back a short list and the unnamed SUFFIX this
    # rule is about is exactly the part the structure cannot represent. The
    # system's own staff count is the only thing that says how long it is.
    names = list(mine[:n_staves]) + [None] * max(0, n_staves - len(mine))

    blocks: List[Optional[int]] = [None] * n_staves
    for v in ev.verdicts(Q.STAFF_GROUP, scope=Scope.SELF_AND_DESCENDANTS,
                         subject=system):
        if v.subject.kind is Kind.STAFF and v.value is not None \
                and v.subject.staff < n_staves:
            blocks[v.subject.staff] = int(v.value)

    ref_blocks: List[Optional[int]] = [None] * len(ref_names)
    for v in ev.verdicts(Q.STAFF_GROUP, scope=Scope.SELF_AND_DESCENDANTS,
                         subject=ref_system):
        if v.subject.kind is Kind.STAFF and v.value is not None \
                and v.subject.staff < len(ref_names):
            ref_blocks[v.subject.staff] = int(v.value)

    ref_clefs = [_admissible_clefs(d) for d in ref_instruments]
    while len(ref_clefs) < len(ref_names):
        ref_clefs.append(None)

    block_map = _block_map(blocks, ref_blocks)
    sols, dropped = _solve(n_staves, names, blocks, clefs, ref_names,
                           ref_blocks, ref_clefs, block_map)
    if not sols or here >= n_staves:
        return None, dropped
    return {sol[here] for sol in sols}, dropped


def _apply_constraints(ev: Evidence, placed: Optional[Ruling], here: int,
                       mine: List[Optional[str]], ref_system,
                       ref_names: List[Optional[str]], n_staves: int,
                       used: Tuple[str, ...]) -> Optional[Ruling]:
    """`placed`, narrowed by the three channels -- or None to keep `placed`.

    Three outcomes, and each is strictly stronger than what it replaces:

    * a DECISION, where exactly one slot survives. It carries `placed`'s own
      block detail unchanged, so the block is still reconstructible by
      `inferences._block_members`, plus which channels spoke;
    * a SMALLER NARROWING, with `placed`'s reason and detail kept verbatim so
      the INFER rule that reads them behaves exactly as before;
    * None -- nothing survived that was not already there.

    ⚠️ IT MAY ONLY REMOVE CANDIDATES `placed` ALREADY ADMITTED. Where the
    constraints and the family block disagree outright -- every surviving slot
    excluded by the other -- this returns None and the shipped answer stands,
    because a branch that can overturn the rule it filters is not a filter.
    """
    # ⚠️ THE CLEF IS COLLECTED HERE, ONE LEVEL UP FROM THE SOLVER, AND THE
    # REASON IS A DERIVED CHECK RATHER THAN TASTE. `inventory --check` follows
    # a decision's own helpers THREE deep to decide whether a `wants` entry is
    # actually read; with the read a fourth helper down it reported
    # `slot_index declares 'clef_glyph' ... and never reads it`, which is a
    # measure of code STYLE and not of inertness -- the exact confusion that
    # check's own docstring records repairing once already. Collected where it
    # is visible, and the solver stays a pure function of what it is handed.
    clefs: List[Optional[str]] = [None] * n_staves
    system = ev.subject.at(Kind.SYSTEM)
    names = list(mine[:n_staves]) + [None] * max(0, n_staves - len(mine))
    for v in ev.verdicts(Q.INSTRUMENT, scope=Scope.SELF_AND_DESCENDANTS,
                         subject=system):
        sub = v.subject
        if sub.kind is not Kind.STAFF or sub.staff >= n_staves:
            continue
        # ⚠️ UNNAMED STAVES ONLY, and this is the site the mutation battery
        # reaches. A named staff is already pinned by its name, so its clef
        # can add nothing and can subtract everything.
        if names[sub.staff] is None:
            clefs[sub.staff] = _clef_read_at(ev, sub)

    surviving, dropped = _constrained_slots(
        ev, here, mine, ref_system, ref_names,
        _reference_instruments(ev, ref_system), n_staves, clefs)
    if surviving is None:
        return None
    spoke = [c for c in ("order", "family_block", "clef") if c not in dropped]
    shared = {"channels": spoke, "channels_dropped": dropped}

    if placed is None:
        if len(surviving) != 1:
            return None
        slot = int(next(iter(surviving)))
        return Ruling(value=slot, reason="forced_by_constraints", used=used,
                      detail=dict(shared, reference=ref_system.to_key(),
                                  instrument=(ref_names[slot]
                                              if slot < len(ref_names) else None),
                                  note="no family block; the slot every "
                                       "order-preserving assignment agrees on"))
    if placed.value is not None or not placed.candidates:
        # already decided, or an abstention with nothing to filter
        return None

    kept = [c for c in placed.candidates if int(c.value) in surviving]
    if not kept or len(kept) == len(placed.candidates):
        return None
    if len(kept) == 1:
        slot = int(kept[0].value)
        return Ruling(value=slot, reason="forced_by_constraints", used=used,
                      detail=dict(placed.detail, **shared,
                                  narrowed_from=[int(c.value)
                                                 for c in placed.candidates],
                                  instrument=(ref_names[slot]
                                              if slot < len(ref_names) else None)))
    return Ruling.narrow(kept, placed.reason, used=placed.used,
                         **dict(placed.detail, **shared,
                                narrowed_from=[int(c.value)
                                               for c in placed.candidates]))


def _slots_are_ordinals(slots) -> bool:
    """Is this slot table just the staff's position within its own system?

    True when EVERY system's slot values are exactly `0 .. n-1` for that
    system's own staff count -- i.e. the table expresses no suppression
    anywhere, and so carries no information the staff ordinal does not.

    ⚠️ WHAT MAKES A SLOT WORTH MORE THAN AN ORDINAL IS THE GAP. `slots.align`
    matches a system against a reference lineup with DELETIONS allowed, so a
    tacet staff shows up as a missing slot and the staves below it keep their
    identity. A contiguous table has made no such claim. This asks the VALUES,
    not the provenance, because the same values reach here under two different
    `reason`s and only one of them is about where they came from.

    ⚠️ A system whose slots repeat is not contiguous either, and falls out as
    False -- correctly: a repeat is a broken table, and `part_partition` has
    other evidence to weigh. Only a clean 0..n-1 is the ordinal.
    """
    # ⚠️ `sub.page` / `sub.system`, NOT `getattr(..., None)`. A `Q.SLOT_INDEX`
    # verdict is STAFF-scoped by declaration, so those fields are always
    # there; a defaulting read would bucket a wrongly-shaped subject under
    # `(None, None)` and SILENTLY MERGE two systems into one table, which is
    # this file's own rule that a fallback must never turn "cannot tell" into
    # a definite answer. Let it raise instead.
    by_system = {}
    for v in slots:
        key = (v.subject.page, v.subject.system)
        by_system.setdefault(key, []).append(v.value)
    if not by_system:
        return False
    return all(sorted(vals) == list(range(len(vals)))
               for vals in by_system.values())


#: ROADMAP 2.324 r11b: the `Q.SLOT_INDEX` reasons that PAIR a staff of a short system with a slot of the reference lineup on evidence
#: read on the page -- its name read in the margin (or a crook), its family block fitting the reference's family run exactly, or the
#: one slot every order-preserving assignment of the named staves, the brace blocks and the clefs read agrees on. NOT `named` /
#: `full_lineup`: those are the staff's position on a system as wide as the lineup (position IS the answer there by the convention
#: "a system can omit a tacet part, never invent one"), and a short system never gets them.
_SLOT_EVIDENCE_REASONS = frozenset(("paired_by_name", "paired_by_crook", "paired_by_bare_crook", "family_block",
                                    "forced_by_constraints"))


def _short_slots_rest_on_evidence(slots, counts) -> bool:
    """ROADMAP 2.324 r11b (Litolff p12-14 with the viola's alto clef read: every slot came out at its staff's position and the join
    was refused): DO THE SLOTS OF THE SHORT SYSTEMS REST ON EVIDENCE? True when at least one system prints fewer staves than the
    widest, it has decided slots, and EVERY decided slot on every such system was paired on evidence (`_SLOT_EVIDENCE_REASONS`).
    NEVER a short system's staff joined to a part on its position alone: one positional slot there and the answer is False. The
    widest systems' slots are positions by the lineup convention and are not asked."""
    sizes = {(v.subject.page, v.subject.system): v.value for v in counts if v.value is not None}
    if not sizes:
        return False
    widest = max(sizes.values())
    short = [v for v in slots if sizes.get((v.subject.page, v.subject.system), widest) < widest]
    return bool(short) and all(getattr(v, "reason", None) in _SLOT_EVIDENCE_REASONS for v in short)


# ─────────────────────────────────────────────────────────────────────────────
# ROADMAP 2.527 -- THE PART JOIN SURVIVES ONE SHORT SYSTEM (flag `OMR_JOIN_BY_FIRST_LINEUP`, default OFF; read by EXPORT
# `export._first_lineup_join`). CONVENTION ASSUMED (the manager's, put to Sean; NOT CONFIRMED): where a score names its staves only at
# the start, every later system prints the same staves in the same order; a publisher that drops resting staves prints the names again
# where it does. WHAT WOULD FALSIFY IT: a system with no margin names printing fewer staves than the first.
# ─────────────────────────────────────────────────────────────────────────────

#: A system whose own names were read on at least this share of its staves PRINTS A LINEUP; if it differs from the first one, the
#: lineup has changed and nothing from that system on is joined to the first (we build no second lineup).
LINEUP_PRINTED_SHARE = 0.5


def first_lineup_plan(systems: Sequence[Tuple[Tuple[int, int], Sequence[Dict]]]) -> Optional[Dict]:
    """THE RULE, as a musician says it: a system that prints the full number of staves takes the first page's lineup, top to bottom,
    staff by staff, where its clef does not contradict that lineup. A system that prints a staff fewer is joined only where its clefs,
    its bracket groups and any names it prints fit the lineup with exactly one staff left out, and only ONE way (the staff left out is
    named); otherwise the whole system is held out and its bars are unread in every part. A system with any other count is held out.

    NEVER from position alone where the count differs; never across a printed change of lineup (a system that prints names that are
    not the lineup's ends the join there: it and every later system are held out); never a name: this assigns SLOTS, and a part's name
    is still only what its own staves read. A staff whose decided `Q.SLOT_INDEX` is not its position on a full system is held out rather
    than overridden (the slot is the one reader of a staff's part; 2.521's lesson).

    `systems`: `[((page, system), [staff, ...])]` in DOCUMENT ORDER, each staff `{"slot": decided slot or None, "slot_reason": str or
    None, "name": own decided instrument or None, "clef": clef READ off its own mark or None, "group": bracket block or None}`.
    Returns None where there is no lineup to join to (no system, or two equally full and equally named systems that disagree), else
    `{"lineup": {...}, "slot_of": {(sys, staff): slot}, "held": {(sys, staff): why}, "systems": {sys: {...}}}`. Pure."""
    if not systems:
        return None
    sizes = {k: len(st) for k, st in systems}
    widest = max(sizes.values())
    names = {k: [s.get("name") for s in st] for k, st in systems}
    ref = _pick_reference(sizes, widest, names)
    if ref is None:
        return None
    ref_key, ref_names = ref
    ref_staves = dict(systems)[ref_key]
    ref_clefs = [s.get("clef") for s in ref_staves]
    ref_groups = [s.get("group") for s in ref_staves]
    out: Dict = {"lineup": {"system": "%d/%d" % ref_key, "size": widest, "names": list(ref_names), "clefs": ref_clefs,
                            "groups": ref_groups},
                 "slot_of": {}, "held": {}, "systems": {}}

    def contradicts(own, slot, ref_row):
        return own is not None and ref_row[slot] is not None and own != ref_row[slot]

    def hold_system(key, staves, why, **detail):
        out["systems"][key] = {"how": "held_out", "why": why, **detail}
        for i in range(len(staves)):
            out["held"][(key, i)] = why

    changed_at = None
    for key, staves in systems:
        n = len(staves)
        own = [s.get("name") for s in staves]
        if changed_at is not None:
            hold_system(key, staves, "after_a_printed_change_of_lineup", changed_at="%d/%d" % changed_at)
            continue
        n_named = sum(1 for x in own if x is not None)
        if key != ref_key and n_named and n_named >= LINEUP_PRINTED_SHARE * n:
            # a printed lineup: it must be the first one, slot for slot, or the lineup has changed here
            prints_other = n != widest or any(contradicts(own[i], i, ref_names) for i in range(n))
            if prints_other:
                changed_at = key
                hold_system(key, staves, "prints_a_different_lineup")
                continue
        if n == widest:
            sysrow = {"how": "full", "held_staves": {}}
            if any(contradicts(own[i], i, ref_names) for i in range(n)):
                hold_system(key, staves, "a_name_it_prints_is_not_the_lineups")
                continue
            for i, s in enumerate(staves):
                if s.get("slot") != i:
                    why = "slot_not_its_position"
                elif contradicts(s.get("clef"), i, ref_clefs):
                    why = "clef_contradicts_the_lineup"
                else:
                    out["slot_of"][(key, i)] = i
                    continue
                out["held"][(key, i)] = why
                sysrow["held_staves"][i] = why
            out["systems"][key] = sysrow
            continue
        if n != widest - 1:
            hold_system(key, staves, "not_one_staff_short", n_staves=n, lineup=widest)
            continue
        fits = [d for d in range(widest) if _fits_with_one_left_out(staves, d, ref_names, ref_clefs, ref_groups)]
        if len(fits) != 1:
            hold_system(key, staves, "no_fit" if not fits else "fits_more_than_one_way", fits=fits)
            continue
        d = fits[0]
        for i in range(n):
            out["slot_of"][(key, i)] = i if i < d else i + 1
        out["systems"][key] = {"how": "one_staff_left_out", "missing_slot": d, "missing_name": ref_names[d]}
    return out


def _fits_with_one_left_out(staves: Sequence[Dict], d: int, ref_names, ref_clefs, ref_groups) -> bool:
    """Does the short system read as the lineup with slot `d` left out? Every staff's bracket group, read clef and own name must agree
    with the slot it would continue, and the groups must split the same way (the lineup's groups with `d` removed). A group not read on
    either side is no evidence and the fit fails: the bracket groups are the witness that a staff fewer is THIS staff fewer."""
    slots = [i if i < d else i + 1 for i in range(len(staves))]
    g_short = [s.get("group") for s in staves]
    g_ref = [ref_groups[j] for j in slots]
    if any(g is None for g in g_short) or any(g is None for g in ref_groups):
        return False
    for i in range(len(staves) - 1):
        if (g_short[i] == g_short[i + 1]) != (g_ref[i] == g_ref[i + 1]):
            return False
    # the left-out staff's group must not vanish unseen: a group of one left out would leave the lineup's split unseen
    if all(ref_groups[j] != ref_groups[d] for j in range(len(ref_groups)) if j != d):
        return False
    for i, s in enumerate(staves):
        j = slots[i]
        for own, row in ((s.get("clef"), ref_clefs), (s.get("name"), ref_names)):
            if own is not None and row[j] is not None and own != row[j]:
                return False
        if s.get("slot_reason") in _SLOT_EVIDENCE_REASONS and s.get("slot") is not None and s.get("slot") != j:
            return False
    return True


#: The two join shapes `adjudicate_part_partition` can return. A part key is
#: whatever the chosen join says a `<part>` IS, so the check has to be asked
#: in the join's own terms or it measures a different partition than the one
#: that ships.
_JOIN_ORDINAL = "ordinal"
_JOIN_SLOT = "slot"


def _instrument_consistency(ev: Evidence, join: str) -> Dict:
    """PERFORM `part_partition`'s second declared check, and RECORD it.

    The decorator has declared *"each part carries ONE instrument across every
    system it appears on"* since the decision was written, and until
    2026-09-20 **the body read `Q.INSTRUMENT` on no path at all** -- found by
    `benchmarks/omr-convention-coverage-2026-09/`, which counted 16 of 32
    declared checks not performed. This is one of them, and the damage the
    check describes is already on this project's record: the Phase 2 part-join
    measurement (`benchmarks/omr-part-join-phase2-2026-09/`) found **12 of 75
    staff-systems filed under a part carrying a different instrument**,
    including a Timpani part holding the Viola's staff and its seven sharps.

    ⚠️⚠️ IT RECORDS AND IT DOES NOT ACT, DELIBERATELY. The wiring plan's one
    condition is that *a wiring pass may CONNECT a decision, it may not let one
    GUESS* -- and every way of acting on this result is a guess today. Failing
    the join over a contradiction would hand the document to the fragment
    fallback on the evidence of one misread margin label; repairing the join
    would need to know WHICH staff is misfiled, which this cannot say. What it
    can say is that the join it just chose is contradicted, and say it in the
    verdict, where the next reader and the next measurement can both see it.

    ⚠️ THE FRAME. `Q.INSTRUMENT` is filed on STAVES and this decision runs at
    DOCUMENT, so a bare `ev.verdicts(Q.INSTRUMENT)` returns nothing and the
    check would report a clean zero on every page -- the `wiring.py`
    SCOPE-LATENT entry for this exact declaration says so in terms, and it is
    why the read is `Scope.SELF_AND_DESCENDANTS`.

    ⚠️ ABSENT IS NOT CLEAN. A page where no instrument was read yields
    `checked: False`, never `contested: 0`. The distinction is this record's
    own reason for existing, and here it is load-bearing twice over: before
    `run_staged` forwarded `pdf_path`, `adjudicate_instrument` abstained
    `no_evidence` on 75 of 75 staves on every staged run this repo had ever
    made, so a check that read that silence as agreement would have reported
    the part join sound on precisely the documents where it was worst.

    ⚠️ `used` is NOT extended with these ids and that is not an oversight: the
    join was not decided from them. They arrive in `considered` because
    `ev.verdicts` records every hand-in, which is the honest place for the
    basis of a check that changed no value.
    """
    seen = ev.verdicts(Q.INSTRUMENT, scope=Scope.SELF_AND_DESCENDANTS)
    named: Dict[object, List[str]] = {}
    unkeyed = 0
    for v in seen:
        if v.value is None:
            continue
        name = v.value.get("name") if isinstance(v.value, dict) else v.value
        if name is None:
            continue
        if join == _JOIN_ORDINAL:
            key = v.subject.staff
        else:
            # The slot join files a staff under its SLOT, so the check must
            # ask the same table. A staff whose slot never decided belongs to
            # no part under this join and is counted apart rather than
            # dropped -- an unkeyed staff is a hole in the check's reach, not
            # a part that agrees with itself.
            slot = ev.verdict(Q.SLOT_INDEX, subject=v.subject)
            key = slot.value if slot is not None else None
        if key is None:
            unkeyed += 1
            continue
        named.setdefault(key, []).append(name)

    if not named:
        return {"checked": False,
                "why_not": "no_instrument_was_read",
                "staves_named": 0,
                "staves_unkeyed": unkeyed}

    contested = {k: sorted(set(v)) for k, v in named.items()
                 if len(set(v)) > 1}
    return {"checked": True,
            "join_checked": join,
            "staves_named": sum(len(v) for v in named.values()),
            "staves_unkeyed": unkeyed,
            "parts_named": len(named),
            # A part named on ONE system cannot disagree with itself, so it is
            # reported apart: it is the part of the population this check is
            # structurally unable to speak about.
            "parts_with_two_or_more_named_staves":
                sum(1 for v in named.values() if len(v) > 1),
            "parts_contested": len(contested),
            "contested": {str(k): v for k, v in sorted(contested.items(),
                                                       key=lambda kv: str(kv[0]))}}


@decision(
    quantity=Q.PART_PARTITION,
    checkable=Checkable.MIXED,
    checked_by=(
        "the part count may not exceed the work roster",
        "each part carries ONE instrument across every system it appears on",
    ),
    implicates=(Q.PART_PARTITION, Q.SLOT_INDEX, Q.INSTRUMENT, Q.SYSTEM_STAFF_COUNT),
    composed_from=(Q.SLOT_INDEX, Q.STAFF_ORDINAL, Q.SYSTEM_STAFF_COUNT),
    scope=Kind.DOCUMENT,
    wants=(Q.SLOT_INDEX, Q.STAFF_ORDINAL, Q.SYSTEM_STAFF_COUNT, Q.INSTRUMENT),
    reasons=("ordinal", "slot", "deduced_anchor", "no_evidence"),
    mode=Mode.ADDITIVE,
)
def adjudicate_part_partition(ev: Evidence) -> Ruling:
    """What a `<part>` IS.

    ⚠️ THE GATE THAT FALSIFIED THIS, AND HOW THE DESIGN ANSWERS IT.

    `export._stitch_slots` joins by staff ORDINAL and refuses when systems
    disagree about staff count; `_stitch_slots_by_slot` is the stronger join,
    reachable only behind a default-off flag. A pre-registered probe measured
    both against hand truth:

      * where ordinal SUCCEEDS (2 of 3 documents): slot and ordinal both
        match truth EXACTLY, 100% per-staff.
      * where ordinal REFUSES (1 of 3) -- the only population a change would
        newly touch: the slot join succeeds and is WRONG ON 3 OF 27 STAVES.
        It fails to continue "4 Hörner in Es" across a tacet break and grafts
        the genuinely-tacet "2 Trompeten in C" slot onto the horn.

    The root cause is a provenance-chain violation: all four contested staves
    carry `instrument_source: "score_order"` -- no margin label was read --
    and contextual is already wrong there, calling both horn staves Trumpet.
    The exporter would have consumed a DEDUCED identity as though it were a
    READ one. So the gate did not falsify the architecture; it exhibited it.

    ⚠️ THIS FUNCTION CONTAINS NO PROVENANCE CHECK, and that is the design
    working. `ev.verdict(Q.SLOT_INDEX)` returns `None` when the harness has
    excluded it as circular, and this falls through to the ordinal join and
    records `deduced_anchor`. On Brahms 1 p.2 that means the measured 3-of-27
    error NEVER SHIPS -- the row abstains from the slot join and behaves
    exactly as today.

    ⚠️⚠️ AND IT SHIPPED THE MEASURED 3-OF-27 ERROR ANYWAY, BY A ROUTE THE
    PARAGRAPH ABOVE DOES NOT COVER -- found 2026-09-11 on Litolff Beethoven 5
    mvt 1 p.1-4 (`benchmarks/omr-part-join-phase2-2026-09/`). The circularity
    filter excludes a DEDUCED identity; it has nothing to say about a slot
    that was never an identity at all. `adjudicate_slot_index` returns the
    staff's own ordinal when no name was read -- which it declares, in its own
    docstring and in its `detail` -- so `ev.verdicts(Q.SLOT_INDEX)` came back
    full, `usable` was non-empty, and this function reported `join: "slot"`
    over a table that was the position and nothing else. The exporter then
    joined systems of 12, 11 and 8 staves by ordinal: 12 of 75 staff-systems
    on the wrong instrument, a Timpani part carrying the Viola's key
    signature, and parts of 111 / 93 / 16 measures in one file.

    **A value can be honest at its own scope and a guess at the consumer's.**
    `_slots_are_ordinals` is the check that was missing, and it asks the
    VALUES rather than the provenance -- see the comment at its call site for
    why a reason string would not have held.

    ⚠️ AND A THIRD FAILURE SHAPE NEITHER THIS NOR THE GATE ADDRESSES:
    `beethoven-sym5-mvt1-984073-p4` prints 11 staves in BOTH systems with
    DIFFERENT lineups (one suppresses Timpani and splits the bottom staff,
    the other keeps Timpani and condenses it). The equal-count check SUCCEEDS
    there and is still wrong. What this design contributes is only that
    `Verdict.considered` makes "decided on zero corroborating observations"
    visible -- an equal-count check is a constraint satisfiable by accident.
    """
    counts = ev.verdicts(Q.SYSTEM_STAFF_COUNT, scope=Scope.SELF_AND_DESCENDANTS)
    sizes = {v.value for v in counts if v.value is not None}

    if not sizes:
        return Ruling.abstain("no_evidence")

    if len(sizes) == 1:
        # The ordinal join succeeds. Measured identical to truth and to the
        # slot join on 3 documents -- so this is a deliberate no-op.
        #
        # ⚠️ THE DECLARED INSTRUMENT CHECK IS PERFORMED HERE TOO, and this is
        # the branch where it can bite: "the systems all print the same NUMBER
        # of staves" is a constraint satisfiable by accident, as this
        # function's own docstring records for `beethoven-sym5-mvt1-984073-p4`
        # -- two 11-staff systems with DIFFERENT lineups. Counting agrees; the
        # instruments need not.
        return Ruling(value={"join": _JOIN_ORDINAL,
                             "staves_per_system": sizes.pop()},
                      reason="ordinal", used=tuple(v.id for v in counts),
                      detail={"instrument_consistency":
                              _instrument_consistency(ev, _JOIN_ORDINAL)})

    # The ordinal join REFUSES. This is the only population the change
    # touches, and it is where the slot join was measured wrong.
    slots = ev.verdicts(Q.SLOT_INDEX, scope=Scope.SELF_AND_DESCENDANTS)
    usable = [v for v in slots if v.value is not None]
    # ⚠️ ROADMAP 2.324 r11b: THE QUESTION IS WHETHER THE SLOTS REST ON EVIDENCE, NOT WHETHER THEIR NUMBERS DIFFER FROM POSITIONS.
    # Asked by the numbers alone, a fully correct reading looks exactly like no reading: Litolff p12-14, every short (11-staff)
    # system's slots paired on names, constraints and clefs, came out 0..9 at their positions and were refused -- the join had only
    # ever held because a viola misread as bass pushed two staves off their positions. A contiguous table whose short systems are
    # paired on evidence joins; one where any short-system slot is a bare position still refuses (the 2026-09-11 case below).
    if usable and _slots_are_ordinals(usable) and not _short_slots_rest_on_evidence(usable, counts):
        # ⚠️⚠️ A SLOT TABLE THAT IS THE ORDINAL *IS* THE ORDINAL, AND JOINING
        # ON IT IS THE JOIN THIS BRANCH HAS JUST REFUSED.
        #
        # Reaching here means the systems disagree about staff count. The
        # only reason to prefer a slot over the ordinal is that a slot
        # EXPRESSES the tacet case -- a suppressed staff leaves a GAP, so
        # the staves below it keep their identity instead of shifting up.
        # A table that numbers every system 0..n-1 with no gap anywhere has
        # expressed no such thing: it is the position, relabelled, and
        # consuming it would graft one instrument's music onto another,
        # which is the exact failure `export._stitch_slots`' refusal exists
        # to prevent and which its own docstring calls "correct and stays".
        #
        # ⚠️ MEASURED, Litolff Beethoven 5 mvt 1 pdf p.1-4
        # (`benchmarks/omr-part-join-phase2-2026-09/`): all 75 slots came
        # back as the staff's own ordinal, `adjudicate_slot_index` having no
        # document-wide reference to pair against -- which its own docstring
        # declares ("NOT WIRED: the document-wide reference lineup ... uses
        # the SYSTEM'S OWN ordinal ... and makes no document-wide claim").
        # That value is honest AT STAFF SCOPE and was being consumed HERE as
        # a document-wide claim. The result was 12 of 75 staff-systems joined
        # to the wrong instrument, including a Timpani part carrying the
        # Viola's key signature, and parts of 111 / 93 / 16 measures in one
        # file.
        #
        # ⚠️ THE TEST IS STRUCTURAL, NOT A REASON STRING, and that is
        # deliberate: `adjudicate_slot_index` returns the ordinal under BOTH
        # its reasons -- `named` differs from `full_lineup` only in what it
        # cites, not in what it computes -- so filtering on the reason would
        # admit the identical graft the moment a margin label is read.
        #
        # ⚠️ IT IS ONE-SIDED AND THE COST IS REAL: a score that suppresses
        # only its LAST staves has a genuine slot table that is also
        # contiguous, and this refuses a join that would have been right.
        # That is abstention, not error, and the repair is a slot table that
        # can express a gap -- see `adjudicate_slot_index`.
        return Ruling(value={"join": _JOIN_ORDINAL,
                             "reason": "slots_are_ordinals"},
                      reason="deduced_anchor",
                      used=tuple(v.id for v in counts),
                      detail={"slots_are_ordinals": True,
                              "staves_per_system": sorted(sizes),
                              # Checked as an ORDINAL join, because that is
                              # what this branch has just decided the slot
                              # table amounts to. Asking it in slot terms
                              # would check a partition that does not ship.
                              "instrument_consistency":
                                  _instrument_consistency(ev, _JOIN_ORDINAL),
                              "note": "the slot table is the staff position, "
                                      "so joining on it is the ordinal join "
                                      "this branch refused"})
    if not usable:
        # Either no slot was decided, or every one that was is a deduced
        # identity the harness refused. Both land here; the verdict's
        # `excluded` list says which, and it says so without this function
        # asking.
        return Ruling(value={"join": _JOIN_ORDINAL,
                             "reason": "slots_unusable"},
                      reason="deduced_anchor",
                      used=tuple(v.id for v in counts),
                      detail={"instrument_consistency":
                              _instrument_consistency(ev, _JOIN_ORDINAL)})

    return Ruling(value={"join": _JOIN_SLOT,
                         "slots": sorted({v.value for v in usable
                                          if isinstance(v.value, int)})},
                  reason="slot", used=tuple(v.id for v in usable),
                  detail={"instrument_consistency":
                          _instrument_consistency(ev, _JOIN_SLOT)})
