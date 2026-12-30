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
INK OR BOX: the places and the curve's ends are the binder's own, unchanged. The sign -- its owner verdict, or the whole shape read from the page's ink (`Q.SIGN_BEFORE_NOTE`); whether a
box is a sign at all -- its ink (`Q.SIGN_BY_ITS_INK`). The box only says where the ink was looked at. No size of ours decides anything: written PLAIN, as every tie of the binder's is.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Iterable, List, Optional, Set, Tuple

ENV = "OMR_ARC_BOUND_FIRST_THEN_NAMED"
RULE_SIGN_NOT_READ = "sign_seen_before_the_second_note_and_not_read"


def enabled() -> bool:
    """`OMR_ARC_BOUND_FIRST_THEN_NAMED` (ROADMAP 2.734), default OFF (allow-list)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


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


def a_sign_stands(rec: Any, head: str) -> bool:
    """EXPORT: the second sign reader saw a sign's ink before `head`, read or not (`Q.SIGN_BEFORE_NOTE` decided or narrowed): its pitch is never overwritten."""
    from .record import Q
    for v in rec.verdicts_of(Q.SIGN_BEFORE_NOTE):
        if v.get("outcome") in ("decided", "narrowed") and rec.verdict(Q.SIGN_BEFORE_NOTE, v["subject"]) is v \
                and (v["subject"] == head or head in [str(k) for k in (v.get("detail") or {}).get("boxes_on_this_head") or ()]):
            return True
    return False


def ties_of_the_page(rec: Any) -> Dict[Tuple[str, str], Any]:
    """EXPORT: the ties the page arc pass wrote, `{(start, stop): run}`: each named by the place of its two notes and the second one's sign."""
    from .record import Q
    out: Dict[Tuple[str, str], Any] = {}
    for v in rec.verdicts_of(Q.PAGE_ARC_BINDING):
        if rec.verdict(Q.PAGE_ARC_BINDING, v["subject"]) is not v:
            continue
        for r in (v.get("detail") or {}).get("runs") or ():
            if r.get("status") == "written" and r.get("kind") == "tie":
                out[(str(r["start"]), str(r["stop"]))] = r
    return out
