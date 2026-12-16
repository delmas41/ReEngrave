"""WHICH FAMILY PLAYS A STAFF -- strings, woodwind, brass, percussion, other, or unknown (ROADMAP 2.306 / 2.78, flag `OMR_STRING_STOPS_OWN_VALUE`,
default OFF). PATH: STAGED (read by ADJUDICATE `stem_value.adjudicate_stem_value` and by EXPORT `export._place_notes`).

WHY IT EXISTS (Sean, 2026-11-21, page-facts: "On a WOODWIND or BRASS staff every note on one stem shares one written value; on a STRING staff it
need not"): the reader must KNOW a staff is strings before it writes notes of different lengths on one stem. The record already holds the
staff's identity (`Q.INSTRUMENT`, named from its own margin label or the roster) and which part it continues on other systems (`Q.SLOT_INDEX`,
decided by `identity.adjudicate_slot_index`: position in a full-lineup system, the instrument name in a short one). A staff whose own system
prints no margin label (later Litolff pages name only winds, trumpets and timpani) has no `Q.INSTRUMENT`, but its slot is decided and other
staves of that slot are named. Nothing connected the two for a staff's family: `<part-name>` takes the part's name from any of its staves
(`export.build`'s join), but `_place_notes`, which runs before the join, and ADJUDICATE saw only the staff's own name.

THE RULE, as a musician says it: a staff takes its family from its own name; a staff with no name of its own takes it from the part it continues
-- the staves the record already filed as the same part (the same decided slot) -- only where every named staff of that part is of one family
AND its clef is the clef those named staves read. NEVER from position alone: a slot the record did not decide (a short system that drops
resting staves and names nothing) gives no family; two named staves of a slot that disagree give no family; a clef that differs (or is not
read) gives no family. This connects a decision already on the record (rule 6); it guesses nothing.

FAMILIES: `instruments.Instrument.family` string -> STRINGS; woodwind; brass; percussion; keyboard and voice -> OTHER (timpani, harp and keyboard
were not asked about mixed lengths: page-facts 2026-11-21); no name -> UNKNOWN.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ENV = "OMR_STRING_STOPS_OWN_VALUE"

STRINGS = "strings"
WOODWIND = "woodwind"
BRASS = "brass"
PERCUSSION = "percussion"
OTHER = "other"
UNKNOWN = "unknown"

#: where a family came from: the staff's own `Q.INSTRUMENT`, or the part it continues (same decided `Q.SLOT_INDEX`, same clef).
SOURCE_OWN_NAME = "own_name"
SOURCE_SAME_PART = "same_part_named_elsewhere"


def enabled() -> bool:
    """`OMR_STRING_STOPS_OWN_VALUE`, default OFF (1/true/yes/on turns it on)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


def family_of_name(name: Optional[str]) -> str:
    """The family of a canonical instrument name (`Instrument.name`, as `Q.INSTRUMENT.value["name"]` carries it); UNKNOWN for no name or a
    name the table does not hold."""
    from tools.omr import instruments as _I
    inst = _I.instrument_named(name) if isinstance(name, str) else None
    if inst is None:
        return UNKNOWN
    return {"string": STRINGS, "woodwind": WOODWIND, "brass": BRASS, "percussion": PERCUSSION}.get(inst.family, OTHER)


def decide(own_name: Optional[str], own_clef: Optional[str], own_slot: Optional[int],
           named_in_slot: Sequence[Tuple[str, Optional[str], Optional[str]]]) -> Dict[str, Any]:
    """`{"family", "source", "why", "via"}` for one staff.

    `named_in_slot`: `(staff key, instrument name, clef)` of every OTHER staff whose decided slot equals `own_slot` and whose `Q.INSTRUMENT`
    is decided. Pure: the two callers (ADJUDICATE through its Evidence, EXPORT through the record) gather these and ask here, so the two
    stages cannot disagree about a staff."""
    if own_name:
        return {"family": family_of_name(own_name), "source": SOURCE_OWN_NAME, "why": None, "via": [own_name]}
    if own_slot is None:
        return {"family": UNKNOWN, "source": None, "why": "no_name_and_no_decided_slot", "via": []}
    if not named_in_slot:
        return {"family": UNKNOWN, "source": None, "why": "no_named_staff_in_its_part", "via": []}
    fams = {family_of_name(n) for _k, n, _c in named_in_slot}
    if len(fams) != 1:
        return {"family": UNKNOWN, "source": None, "why": "named_staves_of_its_part_disagree", "via": sorted(fams)}
    if not own_clef:
        return {"family": UNKNOWN, "source": None, "why": "own_clef_not_read", "via": []}
    clefs = {c for _k, _n, c in named_in_slot if c}
    if clefs != {own_clef}:
        return {"family": UNKNOWN, "source": None, "why": "clef_differs_from_its_part", "via": sorted(clefs)}
    fam = next(iter(fams))
    return {"family": fam, "source": SOURCE_SAME_PART, "why": None,
            "via": sorted({k for k, _n, _c in named_in_slot})[:4]}


#: ROADMAP 2.530 (`OMR_ONE_READER_OF_THE_PART`, default ON): every rule that asks "which instrument, which kind of staff" asks the staff's PART.
ONE_READER_ENV = "OMR_ONE_READER_OF_THE_PART"
#: the kinds a part may give a staff with no name of its own; percussion, keyboard / harp / voice ("other") and unknown give nothing.
KINDS_A_PART_GIVES = (STRINGS, WOODWIND, BRASS)


def one_reader_enabled() -> bool:
    """`OMR_ONE_READER_OF_THE_PART`, default ON (0/false/no/off/empty turns it off)."""
    return os.environ.get(ONE_READER_ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def part_of(own_name: Optional[str], own_clef: Optional[str], own_slot: Optional[int],
            named_in_slot: Sequence[Tuple[str, Optional[str], Optional[str]]]) -> Dict[str, Any]:
    """ROADMAP 2.530: what the staff's PART says about it -- `{"family", "name", "clef_agrees", "source", "why", "via"}`. The same inputs as
    `decide`, one answer for every consumer that asks which instrument or which kind of staff this is.

    As a musician says it: a staff's own printed name always wins. A staff with no name of its own is the part it continues -- the staves the
    record filed under the same DECIDED slot -- so it takes that part's KIND where every named staff of the part is one kind (strings, woodwind
    or brass), whatever clef it is printed in (a cello in tenor clef is still a cello). It takes the part's NAME (and so a reader may take its
    transposition) only where it is also printed in the clef the part's named staves read.
    NEVER: from position alone (no decided slot, nothing); where the named staves of the part disagree; a name or transposition where the
    clef differs or was not read; percussion, keyboard, harp, voice or an unknown kind (nothing at all).

    `decide` (2.306) keeps its stricter same-clef rule for the KIND, for its own readers; this differs from it only there."""
    if own_name:
        return {"family": family_of_name(own_name), "name": own_name, "clef_agrees": True, "source": SOURCE_OWN_NAME, "why": None,
                "via": [own_name]}
    none = {"family": UNKNOWN, "name": None, "clef_agrees": False, "source": None}
    if own_slot is None:
        return dict(none, why="no_name_and_no_decided_slot", via=[])
    if not named_in_slot:
        return dict(none, why="no_named_staff_in_its_part", via=[])
    fams = {family_of_name(n) for _k, n, _c in named_in_slot}
    if len(fams) != 1:
        return dict(none, why="named_staves_of_its_part_disagree", via=sorted(fams))
    fam = next(iter(fams))
    if fam not in KINDS_A_PART_GIVES:
        return dict(none, why="part_kind_gives_nothing", via=[fam])
    clefs = {c for _k, _n, c in named_in_slot if c}
    agrees = bool(own_clef) and clefs == {own_clef}
    names = {n for _k, n, _c in named_in_slot}
    return {"family": fam, "name": (next(iter(names)) if agrees and len(names) == 1 else None), "clef_agrees": agrees,
            "source": SOURCE_SAME_PART, "why": None if agrees else ("own_clef_not_read" if not own_clef else "clef_differs_from_its_part"),
            "via": sorted({k for k, _n, _c in named_in_slot})[:4]}


#: ROADMAP 2.547: the readers 2.530 left on a staff's own printed name may ask the staff's PART, each behind its OWN flag (the range check and the part's name default ON since 2026-12-15, the clef one default OFF; each
#: also needs `OMR_ONE_READER_OF_THE_PART`, the part itself), and only a part resting on a printed name or a lineup carried from one.
RANGE_HELD_ENV = "OMR_NOTEHEAD_OUT_OF_ITS_PARTS_RANGE_IS_HELD"
NAME_FROM_PART_ENV = "OMR_NAMELESS_STAFF_TAKES_ITS_PARTS_NAME"
CLEF_HELD_ENV = "OMR_CLEF_OUTSIDE_ITS_INSTRUMENT_IS_HELD"
#: The `Q.SLOT_INDEX` reasons of a staff whose PART rests on a printed name or on a lineup carried from one: its own name read in the margin or a
#: crook (`named`, `paired_by_name`, `paired_by_crook`, `paired_by_bare_crook`), or its position on a system as wide as the lineup whose staves
#: the first page named (`full_lineup`: "a system can omit a tacet part, never invent one", identity.py). NOT `family_block`,
#: `forced_by_constraints` or a condensed-staff rule: those place a staff by the system's count and the position of its family block (2.541).
SLOT_REASONS_A_NAME_BACKS = frozenset(("named", "full_lineup", "paired_by_name", "paired_by_crook", "paired_by_bare_crook"))


def _flag(name: str) -> bool:
    return os.environ.get(name, "").strip().lower() in ("1", "true", "yes", "on") and one_reader_enabled()


def _flag_on(name: str) -> bool:
    return os.environ.get(name, "1").strip().lower() not in ("0", "", "false", "no", "off") and one_reader_enabled()


def range_held_enabled() -> bool:
    """`OMR_NOTEHEAD_OUT_OF_ITS_PARTS_RANGE_IS_HELD`, default ON since 2026-12-15 (0/false/no/off/empty turns it off; also needs `OMR_ONE_READER_OF_THE_PART`): a NOTEHEAD that the written range of the
    instrument its staff's part names calls impossible makes the owner contest abstain (`ownership._part_range`)."""
    return _flag_on(RANGE_HELD_ENV)


def name_from_part_enabled() -> bool:
    """`OMR_NAMELESS_STAFF_TAKES_ITS_PARTS_NAME`, default ON since 2026-12-15 (0/false/no/off/empty turns it off; also needs `OMR_ONE_READER_OF_THE_PART`): a staff whose own name is unread gets
    `<part-name>` from its part (`consequences.name_part`)."""
    return _flag_on(NAME_FROM_PART_ENV)


def clef_held_enabled() -> bool:
    """`OMR_CLEF_OUTSIDE_ITS_INSTRUMENT_IS_HELD`, default OFF (1/true/yes/on turns it on; also needs `OMR_ONE_READER_OF_THE_PART`): a clef read outside the clefs its instrument
    prints at the start of a line is held out (`clef._held_by_instrument`)."""
    return _flag(CLEF_HELD_ENV)


def name_backed(part: Dict[str, Any], slot_reason: Optional[str]) -> Dict[str, Any]:
    """`part` (a `part_of` answer) as the three readers may use it: the part's NAME, only where it came from the staff's part (never its own
    name: that reader already has it), the clef agrees, and the staff's own slot rests on a printed name or a lineup carried from one
    (`SLOT_REASONS_A_NAME_BACKS`). Otherwise the same dict with `name` None and `why` saying which never applied."""
    if part.get("source") != SOURCE_SAME_PART or not part.get("name"):
        return dict(part, name=None, why=part.get("why") or "no_part_name")
    if slot_reason not in SLOT_REASONS_A_NAME_BACKS:
        return dict(part, name=None, why="slot_decided_by_count_or_position", slot_reason=slot_reason)
    return dict(part, slot_reason=slot_reason)


def name_backed_part_on_evidence(ev: Any, staff: Any) -> Dict[str, Any]:
    """The name-backed part of ONE staff, read through an `Evidence` that wants `Q.INSTRUMENT`, `Q.SLOT_INDEX` and `Q.CLEF` (ADJUDICATE). The
    staff's own name never reaches here as an answer (`source` is `own_name`, `name` None): the caller asks its own reading first."""
    from .record import Q
    own, clef, slot, mates = part_mates_on_evidence(ev, staff)
    if own:
        return dict(family=family_of_name(own), name=None, clef_agrees=True, source=SOURCE_OWN_NAME, why="has_its_own_name", via=[own])
    part = part_of(own, clef, slot, mates)
    sv = ev.verdict(Q.SLOT_INDEX, subject=staff)
    return name_backed(part, getattr(sv, "reason", None))


def name_backed_part_on_log(log: Any, staff: Any) -> Tuple[Dict[str, Any], List[str]]:
    """EVALUATE's reading of the same (`family_on_log`'s sibling): the name-backed part of ONE staff from the live `record.Log`, and the ids of
    the verdicts it read (a rule records them as its `basis`)."""
    from .record import Kind, Q, Scope
    used: List[str] = []

    def standing(q, sub):
        v = log.verdict(q, sub)
        if v is not None:
            used.append(v.id)
        return v
    own = _name_of(standing(Q.INSTRUMENT, staff))
    if own:
        return dict(family=family_of_name(own), name=None, clef_agrees=True, source=SOURCE_OWN_NAME, why="has_its_own_name", via=[own]), used
    sv = standing(Q.SLOT_INDEX, staff)
    slot = _int_value(sv)
    clef = _str_value(standing(Q.CLEF, staff))
    mates = []
    if slot is not None:
        for v in log.verdicts(Q.SLOT_INDEX, staff.at(Kind.DOCUMENT), scope=Scope.SELF_AND_DESCENDANTS):
            if v.subject == staff or _int_value(log.verdict(Q.SLOT_INDEX, v.subject)) != slot:
                continue
            iv = log.verdict(Q.INSTRUMENT, v.subject)
            n = _name_of(iv)
            if n:
                used.append(v.id)
                used.append(iv.id)
                cv = log.verdict(Q.CLEF, v.subject)
                mates.append((v.subject.to_key(), n, _str_value(cv)))
    return name_backed(part_of(None, clef, slot, mates), getattr(sv, "reason", None)), used


#: ROADMAP 2.547 / 2.548: the clefs an instrument prints at the START of a line. CONVENTION ASSUMED: this table is OURS (from `instruments.py`
#: default_clef, the 2.548 report and Sean 2026-12-15 on the cello: bass, tenor or treble); only the cello's and the string line-start pattern were
#: put to him. WHAT WOULD FALSIFY IT: a score printing a line start outside its row (a bass-clef trumpet, a treble timpani, a tenor horn) with the
#: clef right on the print -- the rule would send that right clef to abstain. NOT CONFIRMED instrument by instrument. An instrument not listed has no
#: set and is never contradicted.
CLEFS_AT_A_LINE_START = {
    "Piccolo": ("treble",), "Flute": ("treble",), "Oboe": ("treble",), "English horn": ("treble",), "Clarinet": ("treble",),
    "Trumpet": ("treble",), "Violin": ("treble",), "Bass clarinet": ("treble", "bass"), "Bassoon": ("bass", "tenor"),
    "Contrabassoon": ("bass",), "Tuba": ("bass",), "Timpani": ("bass",), "Contrabass": ("bass",), "Horn": ("treble", "bass"),
    "Trombone": ("alto", "tenor", "bass"), "Viola": ("alto", "treble"), "Cello": ("bass", "tenor", "treble"),
    "Harp": ("treble", "bass"), "Piano": ("treble", "bass"),
}


def clef_set_of(name: Optional[str]) -> Optional[Tuple[str, ...]]:
    from tools.omr import instruments as _I
    inst = _I.instrument_named(name) if isinstance(name, str) else None
    return CLEFS_AT_A_LINE_START.get(inst.name) if inst is not None else None


def instrument_for_clef(ev: Any, staff: Any) -> Dict[str, Any]:
    """ROADMAP 2.547: the instrument a CLEF may be held against, read through an `Evidence` that wants `Q.INSTRUMENT` and `Q.SLOT_INDEX`:
    `{"name", "source", "slot_reason", "ids"}`; `name` None where there is none to ask. Only a staff's OWN printed name (`printed`) or the one name
    every named staff of its DECIDED slot reads where the slot rests on a printed name or a lineup carried from one (`lineup`;
    `SLOT_REASONS_A_NAME_BACKS`). The staff's own clef is NOT asked (it is the thing being decided): a part gives its name here whatever clef
    the staff is read in, and the caller may only let it CONTRADICT. NEVER a part decided by count or position (`family_block`,
    `forced_by_constraints`, a condensed rule), never mates that disagree, never percussion or an unknown kind."""
    from .record import Q
    own, _clef, slot, mates = part_mates_on_evidence(ev, staff, with_clef=False)
    if own:
        iv = ev.verdict(Q.INSTRUMENT, subject=staff)
        return {"name": own, "source": "printed", "slot_reason": None, "ids": [getattr(iv, "id", None)]}
    none = {"name": None, "source": None, "slot_reason": None, "ids": []}
    sv = ev.verdict(Q.SLOT_INDEX, subject=staff)
    reason = getattr(sv, "reason", None)
    if slot is None or not mates or reason not in SLOT_REASONS_A_NAME_BACKS:
        return dict(none, slot_reason=reason)
    names = {n for _k, n, _c in mates}
    if len(names) != 1 or family_of_name(next(iter(names))) not in KINDS_A_PART_GIVES:
        return dict(none, slot_reason=reason)
    return {"name": next(iter(names)), "source": "lineup", "slot_reason": reason, "ids": [getattr(sv, "id", None)]}


def part_mates_from(instrument_of: Any, slot_of: Any, slots_in: Any, clef_of: Any, staff: Any) -> Tuple[Optional[str], Optional[str], Optional[int], List[Tuple[str, Optional[str], Optional[str]]]]:
    """ADJUDICATE's reading of a staff's part: `(own name, own clef, own decided slot, [(staff key, name, clef) of every OTHER named staff
    of that slot])`, for `part_of`. The caller hands in its own `Evidence` reads (so each decision's declared reads stay in its own body):
    `instrument_of(staff)`, `slot_of(staff)` -> the standing verdict; `slots_in(document)` -> every `Q.SLOT_INDEX` verdict of the document;
    `clef_of(staff)` -> the standing `Q.CLEF`, or None for a decision that runs before `Q.CLEF` is decided (`adjudicate_group_symbol`: only the
    KIND can then follow). The document-wide rows are read only for a staff with no name of its own."""
    from .record import Kind
    name = _name_of(instrument_of(staff))
    if name:
        return name, None, None, []
    clef = _str_value(clef_of(staff)) if clef_of is not None else None
    slot = _int_value(slot_of(staff))
    if slot is None:
        return None, clef, None, []
    mates = []
    for sv in slots_in(staff.at(Kind.DOCUMENT)):
        if sv.subject == staff or _int_value(sv) != slot:
            continue
        n = _name_of(instrument_of(sv.subject))
        if n:
            mates.append((sv.subject.to_key(), n, _str_value(clef_of(sv.subject)) if clef_of is not None else None))
    return None, clef, slot, mates


def part_mates_on_evidence(ev: Any, staff: Any, *, with_clef: bool = True):
    """`part_mates_from` over an `Evidence` that wants `Q.INSTRUMENT`, `Q.SLOT_INDEX` (and `Q.CLEF` with `with_clef`)."""
    from .record import Q, Scope
    return part_mates_from(lambda s: ev.verdict(Q.INSTRUMENT, subject=s), lambda s: ev.verdict(Q.SLOT_INDEX, subject=s),
                           lambda d: ev.verdicts(Q.SLOT_INDEX, scope=Scope.SELF_AND_DESCENDANTS, subject=d),
                           (lambda s: ev.verdict(Q.CLEF, subject=s)) if with_clef else None, staff)


def _decided(v: Any) -> Tuple[bool, Any]:
    """`(decided?, value)` of a verdict given as a record dict or a `Verdict`."""
    if v is None:
        return False, None
    if isinstance(v, dict):
        return v.get("outcome") == "decided", v.get("value")
    out = getattr(v, "outcome", None)
    return getattr(out, "value", out) == "decided", getattr(v, "value", None)


def _name_of(v: Any) -> Optional[str]:
    ok, val = _decided(v)
    if not ok:
        return None
    if isinstance(val, dict):
        n = val.get("name")
        return n if isinstance(n, str) and n else None
    return val if isinstance(val, str) and val else None


def _str_value(v: Any) -> Optional[str]:
    ok, val = _decided(v)
    return val if ok and isinstance(val, str) and val else None


def _int_value(v: Any) -> Optional[int]:
    ok, val = _decided(v)
    return val if ok and isinstance(val, int) and not isinstance(val, bool) else None


def families_from_rows(instrument: Dict[str, Any], slot: Dict[str, Any], clef: Dict[str, Any],
                       staves: Iterable[str], *, rule: Any = None) -> Dict[str, Dict[str, Any]]:
    """Every staff key in `staves` -> its `decide` answer (or `rule`'s: `part_of`, 2.530). `instrument`/`slot`/`clef`: staff key -> the standing
    verdict (dict or Verdict)."""
    rule = rule or decide
    by_slot: Dict[int, List[Tuple[str, Optional[str], Optional[str]]]] = {}
    for k, v in slot.items():
        s = _int_value(v)
        n = _name_of(instrument.get(k))
        if s is not None and n:
            by_slot.setdefault(s, []).append((k, n, _str_value(clef.get(k))))
    out: Dict[str, Dict[str, Any]] = {}
    for k in staves:
        s = _int_value(slot.get(k))
        mates = [m for m in by_slot.get(s, ()) if m[0] != k] if s is not None else []
        out[k] = rule(_name_of(instrument.get(k)), _str_value(clef.get(k)), s, mates)
    return out


def family_on_log(log: Any, staff: Any) -> Tuple[Dict[str, Any], List[str]]:
    """EVALUATE's reading (ROADMAP 2.447), from the live `record.Log`: `decide` for ONE staff subject, and the ids of the verdicts it read (a
    rule declares them for `run_over`). The same inputs ADJUDICATE's `stem_value._staff_family` reads: the staff's own `Q.INSTRUMENT`, else the
    staves of its decided `Q.SLOT_INDEX` that are named, with their clefs."""
    from .record import Kind, Q, Scope
    used: List[str] = []

    def standing(q, sub):
        v = log.verdict(q, sub)
        if v is not None:
            used.append(v.id)
        return v
    name = _name_of(standing(Q.INSTRUMENT, staff))
    if name:
        return decide(name, None, None, ()), used
    slot = _int_value(standing(Q.SLOT_INDEX, staff))
    clef = _str_value(standing(Q.CLEF, staff))
    if slot is None:
        return decide(None, clef, None, ()), used
    mates = []
    for sv in log.verdicts(Q.SLOT_INDEX, staff.at(Kind.DOCUMENT), scope=Scope.SELF_AND_DESCENDANTS):
        if sv.subject == staff or _int_value(log.verdict(Q.SLOT_INDEX, sv.subject)) != slot:
            continue
        n = _name_of(log.verdict(Q.INSTRUMENT, sv.subject))
        if n:
            used.append(sv.id)
            mates.append((sv.subject.to_key(), n, _str_value(log.verdict(Q.CLEF, sv.subject))))
    return decide(None, clef, slot, mates), used


def families_of_record(rec: Any, staves: Iterable[str], *, rule: Any = None) -> Dict[str, Dict[str, Any]]:
    """EXPORT's reading, from the finished record (`export.Record`). `rule=part_of` for 2.530's reading."""
    from .record import Q

    def standing(q):            # the standing verdict per staff (`Record.verdict` resolves supersession)
        return {s: rec.verdict(q, s) for s in {v["subject"] for v in rec.verdicts_of(q)}}
    return families_from_rows(standing(Q.INSTRUMENT), standing(Q.SLOT_INDEX), standing(Q.CLEF), staves, rule=rule)
