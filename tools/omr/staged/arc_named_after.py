"""ROADMAP 2.734 -- A CURVE IS BOUND TO ITS TWO NOTES FIRST AND NAMED AFTERWARDS. PATH: STAGED (ADJUDICATE, the page arc pass's tie-or-slur step in
`ownership._page_binding`; EXPORT, `export._record_tie_spans`). LEGACY is not touched. One switch, default OFF.

SEAN (2026-12-29): *"Is it possible to have ties function similar to slurs, where initially we write them without caring about the pitch?"*; *"I just mean an accidental that would
make it different than what the first note was"*; to the build in this form: *"Yes"* (DECISIONS; trace: ledger FINDINGS "TRACE 2.734").

THE CAUSE. The binder already names by the place on the staff and the sign, but it asked only ONE of our two sign readers (Brahms p25 Clarinet 490-491: the natural had been read by
the other), it took any box the detector called a sign for a sign (Litolff p3 Clarinet 94-95: a box on the barline and a curve's tail), and EXPORT then dropped a tie whose two
notes carried two pitch NAMES (Litolff p2 Flutes 49, 50; p3 Horn 103).

THE RULE, as a musician says it: a curve between two neighbouring notes on one line or space is a tie, and the second note has the first one's pitch. NEVER where a sign before the
second note makes it a different note: that is a slur. Never where a sign's ink stands there and neither reader can read it: the curve is drawn blue with both readings (as a slur: a
slur changes no note) and nothing is overwritten. Never where a clef is printed in either bar (one line, two pitches). A detector box whose ink reads as no sign is no sign.

NOT IN IT: two places read a step apart are left as today (no height decides them).
THE REPAIR (ROADMAP 2.744, Sean 2026-12-30: *"Build the tie order repair"*). "One line or space" counts only where the INK of BOTH heads says so, each against its own bar's lines
(the far head's ledger count, the half note read along its stem, or the first look at its own ink -- `ownership._plain_ink_place`), and the first note is written there (or was
renamed from ink). NEVER a name copied across a curve on a box's word, and never a tie drawn plain without that read. The case: Litolff p5 Flute 168-169, F6 (misread, its ink
reading no place) tied to E6 and the E flat renamed F sharp, plain.
 * shown by ink: the tie stands as it was, and may give the second note the first one's pitch;
 * not shown: the curve stays bound and OPEN -- blue, "tie or slur: its ink does not say which", both readings carried; NEITHER note's pitch is changed by this rule. Where the two
   notes are written at two names no tie element can stand (EXPORT's `tie_pitch_contradiction`, as with the switch off) and no slur is invented in its place: the two notes carry
   the blue. Where they are written at one name the tie is still drawn, blue: a slur between two notes of one pitch would break Sean's page fact.
The rule never changes a curve's kind.

INK OR BOX: whether two heads stand on one line or space is read from INK (2.744); where the ink is silent the written places are the boxes' and only BLUE rests on them. The curve's
ends are the binder's own, unchanged. The sign -- its owner verdict, or the whole shape read from the page's ink (`Q.SIGN_BEFORE_NOTE`); whether a
box is a sign at all -- its ink (`Q.SIGN_BY_ITS_INK`). The box only says where the ink was looked at. No size of ours decides anything.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

ENV = "OMR_ARC_BOUND_FIRST_THEN_NAMED"
RULE_SIGN_NOT_READ = "sign_seen_before_the_second_note_and_not_read"
RULE_PLACE_NOT_READ = "one_place_not_read_from_both_heads_ink"


def enabled() -> bool:
    """`OMR_ARC_BOUND_FIRST_THEN_NAMED` (ROADMAP 2.734, 2.744), ON by default since 2027-01-01 (Sean's standing rule of 2026-12-31); 0/false/no/off turns it off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def second_reading(verdicts: Iterable[Any], head: str) -> Tuple[str, Optional[str]]:
    """PURE. What the second sign reader (`Q.SIGN_BEFORE_NOTE`) says of note `head` (or of another box of the same printed head): `("printed", alteration)`,
    `("unknown", None)` where it saw a sign's ink and could not settle it, `("none", None)`."""
    from .record import Outcome
    said: Set[Optional[str]] = set()
    unsure = False
    for v in verdicts:
        d = v.detail or {}
        if v.subject.to_key() != head and head not in [str(k) for k in d.get("boxes_on_this_head") or ()]:
            continue
        if v.outcome is Outcome.DECIDED:
            said.add(d.get("alteration"))
        elif v.outcome is Outcome.NARROWED:
            unsure = True
    if len(said) == 1 and None not in said:
        return "printed", next(iter(said))
    return ("unknown", None) if said or unsure else ("none", None)


def box_is_no_sign(by_its_ink: Any) -> bool:
    """PURE. Whether the ink under a box called a sign reads as no sign (`Q.SIGN_BY_ITS_INK` abstained `ink_reads_no_kind`). No verdict: not shown, so the box stands."""
    return by_its_ink is not None and by_its_ink.reason == "ink_reads_no_kind"


def leave_blue_where_a_sign_is_not_read(out: List[Dict[str, Any]]) -> None:
    """The guard, over a page's runs: a curve bound to two notes on one line or space, refused because a sign stands before the second and neither reader reads it, is written
    GUESSED -- blue, both kinds its candidates, 2.637's words. Drawn as a slur, because a slur changes no note. Never where another written curve joins the same two notes."""
    from .tie_or_slur_by_ink import guessed_carrier
    taken = {(e.get("start"), e.get("stop")) for e in out if e.get("status") == "written"}
    for e in out:
        ke = e.get("kind_evidence") or {}
        pair = (ke.get("start"), ke.get("stop"))
        if e.get("status") != "abstained" or not str(e.get("why") or "").startswith("same_pitch_accidental_") or None in pair or pair in taken:
            continue
        e.update(status="written", kind="slur", start=pair[0], stop=pair[1], rule=RULE_SIGN_NOT_READ, was=e.pop("why"))
        e["ink_judged_guessed"] = guessed_carrier("slur", RULE_SIGN_NOT_READ)
        taken.add(pair)


def one_place_shown(written_a: Optional[int], written_b: Optional[int], ink_a: Optional[int], ink_b: Optional[int]) -> bool:
    """PURE. ROADMAP 2.744. `written_*`: the line or space each note is written at today; `ink_*`: the one its own head's ink reads plainly (None: it reads none). True where both
    heads' ink reads ONE place, and the first note is written there or both notes are already written at one place -- else its name is a box's word and may not be copied."""
    if ink_a is None or ink_a != ink_b:
        return False
    return written_a == ink_a or (written_a is not None and written_a == written_b)


def name_ties_by_ink(out: List[Dict[str, Any]], written_of: Any, ink_of: Any, boxes_read: Any = lambda k: ()) -> None:
    """ROADMAP 2.744, over a page's runs, after every rule that could write a tie: each written tie is shown by ink (`one_place_by_ink`) or left open, blue. Ties are taken chain
    by chain, so a note already renamed from ink is read as written where the ink put it. `ink_of` / `written_of`: note key -> line or space; `boxes_read`: note key -> `(box, place)` of
    the other boxes of its printed head."""
    from .tie_or_slur_by_ink import guessed_carrier
    pending = [e for e in out if e.get("status") == "written" and e.get("kind") == "tie"]
    renamed: Dict[str, int] = {}
    while pending:
        stops = {str(e["stop"]) for e in pending}
        ready = [e for e in pending if str(e["start"]) not in stops] or pending[:1]
        for e in ready:
            a, b = str(e["start"]), str(e["stop"])
            ia, ib = ink_of(a), ink_of(b)
            e["places_by_ink"] = [ia, ib]
            wa, wb = renamed.get(a, written_of(a)), written_of(b)
            if one_place_shown(wa, wb, ia, ib):
                e["one_place_by_ink"] = ia          # EXPORT renames the second note on this alone
                # a box of either head's mark reading another place: EXPORT renames nothing it writes from that box (two heads wrongly grouped as one mark, Brahms p13 Clarinet)
                other = [m for k in (a, b) for m, q in boxes_read(k) if q != ia]
                if other:
                    e["boxes_at_another_place"] = other
                renamed[b] = ia
            elif not e.get("ink_judged_guessed"):
                e["ink_judged_guessed"] = guessed_carrier("tie", RULE_PLACE_NOT_READ)
        pending = [e for e in pending if not any(e is r for r in ready)]


def a_sign_stands(rec: Any, head: str) -> bool:
    """EXPORT: the second sign reader saw a sign's ink before `head`, read or not (`Q.SIGN_BEFORE_NOTE` decided or narrowed): its pitch is never overwritten."""
    from .record import Q
    for v in rec.verdicts_of(Q.SIGN_BEFORE_NOTE):
        if v.get("outcome") in ("decided", "narrowed") and rec.verdict(Q.SIGN_BEFORE_NOTE, v["subject"]) is v \
                and (v["subject"] == head or head in [str(k) for k in (v.get("detail") or {}).get("boxes_on_this_head") or ()]):
            return True
    return False


def ties_of_the_page(rec: Any) -> Dict[Tuple[str, str], Any]:
    """EXPORT: the ties the page arc pass wrote, `{(start, stop): run}`. A run renames its second note only where it carries `one_place_by_ink` (2.744)."""
    from .record import Q
    out: Dict[Tuple[str, str], Any] = {}
    for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
        if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v:
            continue
        for r in (v.get("detail") or {}).get("runs") or ():
            if r.get("status") == "written" and r.get("kind") == "tie":
                out[(str(r["start"]), str(r["stop"]))] = r
    return out
