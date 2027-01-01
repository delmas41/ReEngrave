"""ROADMAP 2.762 -- two rules that take a blue note to black (Sean 2027-01-01, on Probe EM's ideas: "I like all of these ideas and the
first one could be turned on for music before 1900"). STAGED. Both switches OFF by default; off, nothing is filed and the file is unchanged.

RULE A (`OMR_SIGN_FROM_ANOTHER_PART`). PATH: EVALUATE `consequences.confirm_sign_by_another_part` files `Q.SIGN_PRINTED_BY_ANOTHER_PART`
on a note; EXPORT drops the "which sign" doubt from it (`export._doubts_another_part_answers`).
THE RULE, as a musician says it: where we see an accidental on a note and cannot name it, and another instrument prints that sign clearly
on the same sounding note at the same beat, it is that sign, and the note is written black. Where the only such partner stands an octave
(or octaves) away, the sign is named the same way but our note stays BLUE (Sean 2027-01-01: "Pre 1900 yes in blue"). Where we had left
the sign open between candidates, INFER `choose_sign_another_part_prints` takes the partner's. SCOPE: music before 1900 only.
NEVERS: never from the same bar at another beat; never where no sign is on our note (a later note of the bar follows only its own sign);
never from a partner whose sign or note is guessed, narrowed or unread; never across a transposition that is not known; never where two
notes of that letter at that beat disagree; never a sign other than the one we write or (left open) hold as a candidate; never from the
same ink (the partner's head and sign are other ink on another staff). It never moves, adds or re-pitches a note.
The page fact that owns the value: page-facts §1 "An accidental we see but cannot name is taken as the one another instrument prints
clearly on the same sounding note at the same beat".
THE YEAR: the year the WORK WAS COMPOSED (Sean 2027-01-01: "Go by composed year"), from the dossier of the library work the catalog names
(`composed_year`); never an engraving year, never the composer's era. With none on file, or 1900 or later, the rule does not fire and an
ABSTAINED `Q.SIGN_PRINTED_BY_ANOTHER_PART` on each system says which.
INK AND BOX (rule [4.9]): the partner's sign and ours -- each reader's own (a decided `Q.ACCIDENTAL_OWNER` / `Q.SIGN_BEFORE_NOTE`);
letter and octave -- the decided pitch; THE BEAT -- the heads' BOX centres (`other_staff_sign._one_above_the_other`); transposition --
`Q.PART_TRANSPOSITION` (read text), and for a staff with no name of its own the one its part's named staves carry, only where that part
sounds as written by its kind.

RULE B (`OMR_SIGN_LEG_IS_NOT_THE_CHORDS_STEM`). PATH: EXPORT `export._join_narrowed_heads_to_their_stem` joins the head black.
THE RULE: a note on its chord's stem is not in doubt for the leg of a sharp or natural standing beside the stem. NEVERS: never where the
stem kept does not touch the head plainly; never where another head stands on the set-aside upright; never unless the sign before the
chord was read from its own strokes as two-legged (sharp or natural) and the upright is as long as one of those legs; never without a
chord-mate decided on the stem (export's own condition).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_SIGN_FROM_ANOTHER_PART"
LEG_ENV = "OMR_SIGN_LEG_IS_NOT_THE_CHORDS_STEM"
_OFF = ("0", "false", "no", "off")
DECIDER = "confirm_sign_by_another_part"
REASON_OWN = "another_part_prints_this_sign_on_this_sounding_note_at_this_beat"
REASON_OCTAVE = "named_by_another_part_an_octave_away"
REASON_CARRIED = "follows_a_sign_another_part_confirms"
REASON_NO_YEAR = "no_composed_year_on_file"
REASON_NOT_OLD = "composed_1900_or_later"
INFER_RULE = "choose_sign_another_part_prints"
#: the guess rules that mean "a sign is on this note and we are unsure which"
DOUBT_RULES = ("accidental_family", "one_ink_merged", "choose_signed_spelling", "choose_sign_two_readings",
               "choose_flat_bowl_too_tall", "choose_sharp_uprights_too_short",
               INFER_RULE)
#: a leg and a set-aside upright are the same ink where their measured lengths agree to this (staff spaces; ours, [4.7])
LEG_LENGTH_SP = 0.4
LEG_KINDS = ("sharp", "natural")


def _on(env: str) -> bool:
    return os.environ.get(env, "").strip().lower() not in _OFF


def enabled() -> bool:
    """`OMR_SIGN_FROM_ANOTHER_PART` (ROADMAP 2.762 rule A), ON by default since 2027-01-01; 0, false, no or off turn it OFF."""
    return _on(ENV)


def leg_enabled() -> bool:
    """`OMR_SIGN_LEG_IS_NOT_THE_CHORDS_STEM` (ROADMAP 2.762 rule B), ON by default since 2027-01-01; 0, false, no or off turn it OFF."""
    return _on(LEG_ENV)


def _composed(log: Any) -> Tuple[Optional[int], Optional[str]]:
    """(the year the score's work was composed or None, the identity row's id or None)."""
    from . import part_transposition as PT
    from . import record as R
    from .record import Q
    ident = log.rows(Q.DOCUMENT_IDENTITY, R.DOCUMENT)
    if not ident:
        return None, None
    return PT.composed_year((ident[-1].detail or {}).get("work_id")), ident[-1].id


def old_music(log: Any) -> Optional[Tuple[str, str]]:
    """(why this score is before 1900, the identity row's id), or None: not known to be."""
    year, ident = _composed(log)
    return ("composed %d, before 1900" % year, ident) if year is not None and year < 1900 else None


def why_not_old(log: Any) -> Optional[Tuple[str, Optional[str]]]:
    """(why the year keeps rule A from firing on this score, the identity row's id or None), or None: it may fire."""
    year, ident = _composed(log)
    if year is None:
        return REASON_NO_YEAR, ident
    return (REASON_NOT_OLD, ident) if year >= 1900 else None


def _transpositions(log: Any, system: Any) -> Dict[int, Tuple[Dict[str, Any], str]]:
    """{staff: (transposition, verdict id)} for the system. A staff's own decided `Q.PART_TRANSPOSITION`; for a staff whose instrument is not
    known, its decided part's -- only where every named staff of that part sounds as written by its kind."""
    from .record import Kind, Outcome, Q, Scope
    from . import record as R
    out: Dict[int, Tuple[Dict[str, Any], str]] = {}
    unnamed: Dict[int, Any] = {}
    for v in log.verdicts(Q.PART_TRANSPOSITION, system, scope=Scope.SELF_AND_DESCENDANTS):
        if v.subject.kind is not Kind.STAFF or log.verdict(Q.PART_TRANSPOSITION, v.subject) is not v:
            continue
        if v.outcome is Outcome.DECIDED and isinstance(v.value, dict):
            out[v.subject.staff] = (v.value, v.id)
        elif v.reason == "instrument_not_known":
            unnamed[v.subject.staff] = v.subject
    if not unnamed:
        return out
    slot_of = {}
    for v in log.verdicts(Q.SLOT_INDEX, R.DOCUMENT, scope=Scope.SELF_AND_DESCENDANTS):
        if log.verdict(Q.SLOT_INDEX, v.subject) is v and v.outcome is Outcome.DECIDED:
            slot_of[v.subject.to_key()] = v.value
    by_slot: Dict[Any, List[Tuple[Any, str]]] = {}
    for v in log.verdicts(Q.PART_TRANSPOSITION, R.DOCUMENT, scope=Scope.SELF_AND_DESCENDANTS):
        if v.subject.kind is Kind.STAFF and log.verdict(Q.PART_TRANSPOSITION, v.subject) is v and v.outcome is Outcome.DECIDED:
            slot = slot_of.get(v.subject.to_key())
            if slot is not None:
                by_slot.setdefault(slot, []).append((v, v.reason))
    for staff, sub in unnamed.items():
        named = by_slot.get(slot_of.get(sub.to_key()))
        if named and all(reason == "sounds_as_written_by_its_kind" for _v, reason in named):
            out[staff] = (named[0][0].value, named[0][0].id)
    return out


def _page_box(log: Any, key: Optional[str]) -> Optional[Sequence[float]]:
    from .record import Q, Subject
    if not key:
        return None
    for row in log.rows(Q.GLYPH_BOX, Subject.from_key(key)):
        b = (row.detail or {}).get("bbox_page_px")
        if b:
            return b
    return None


def _overlap(a: Optional[Sequence[float]], b: Optional[Sequence[float]]) -> bool:
    return bool(a and b and min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1]))


def sign_is_guessed(log: Any, acc: Any) -> bool:
    """Is this note's own sign one the file writes GUESSED -- the kind read under the READ bar (`accidental_family`) or out of merged ink
    (`one_ink`)? ADJUDICATE files those DECIDED, so a decided verdict alone is not a clear sign. The same test EXPORT makes
    (`export.one_ink_guess_of`). Sean's rule: never from a partner whose own sign is guessed."""
    from . import accidental_family as AF
    from . import one_ink as OI
    from .record import Outcome, Q
    for bid in getattr(acc, "basis", None) or ():
        b = log.row(bid)
        if b is None or getattr(b, "quantity", None) != Q.ACCIDENTAL_OWNER or getattr(b, "outcome", None) is not Outcome.DECIDED:
            continue
        fam = (b.detail or {}).get("family")
        guess = AF.guess_of(fam) if fam else None
        if guess is not None and not AF.reads(guess.get("margin"), (fam or {}).get("type")):
            return True
        if fam and fam.get("type") in AF.TYPES and AF.accidental_read_once_enabled():
            continue
        merged = (b.detail or {}).get("one_ink")
        if merged and not OI.reads(merged.get("margin")):
            return True
    return False


def system_plan(log: Any, system: Any) -> Dict[str, Dict[str, Any]]:
    """{note key: {alteration, reason, source, partners, basis, ...}} for one system; empty with the switch off or the score not old."""
    if not enabled():
        return {}
    from .record import Outcome, Q, Scope
    from . import record as R
    from . import other_staff_sign as OS
    from .inferences import _events_with_x
    old = old_music(log)
    col = log.verdict(Q.ONSET_COLUMN, system)
    if old is None or col is None or col.outcome is not Outcome.DECIDED or not (col.detail or {}).get("staff_spacing_px"):
        return {}
    spacing = float(col.detail["staff_spacing_px"])
    trans = _transpositions(log, system)
    # the signs on notes: {note: (alteration, sign key, verdict id)}
    own: Dict[str, Tuple[int, str, str]] = {}
    two: set = set()
    for v in log.verdicts(Q.ACCIDENTAL_OWNER, system, scope=Scope.SELF_AND_DESCENDANTS):
        if log.verdict(Q.ACCIDENTAL_OWNER, v.subject) is v and v.outcome is Outcome.DECIDED and isinstance(v.value, str) and not v.candidates:
            a = OS._alteration((v.detail or {}).get("alteration"))
            if a is not None:
                if v.value in own and own[v.value][0] != a:
                    two.add(v.value)
                own[v.value] = (a, v.subject.to_key(), v.id)
    for v in log.verdicts(Q.SIGN_BEFORE_NOTE, system, scope=Scope.SELF_AND_DESCENDANTS):
        if log.verdict(Q.SIGN_BEFORE_NOTE, v.subject) is v and v.outcome is Outcome.DECIDED:
            a = OS._alteration((v.detail or {}).get("alteration"))
            if a is not None:
                own.setdefault(v.subject.to_key(), (a, v.subject.to_key(), v.id))
    for k in two:
        own.pop(k, None)
    notes: Dict[int, List[Dict[str, Any]]] = {}
    xs: Dict[int, Dict[int, List[float]]] = {}
    for (staff, cell), evs in _events_with_x(log, system).items():
        xs.setdefault(cell, {})[staff] = sorted(e["x"] for e in evs)
        if staff not in trans:
            continue
        tr, tr_id = trans[staff]
        for e in evs:
            for g in e["glyphs"]:
                sub = R.glyph(system.page, system.system, staff, cell, g)
                pv = log.verdict(Q.PITCH, sub)
                if pv is None or pv.outcome is not Outcome.DECIDED:
                    continue
                lo = OS._letter_octave(pv.value)
                if lo is None:
                    continue
                key = sub.to_key()
                acc = log.verdict(Q.ACCIDENTAL, sub)
                alter = None                                   # the written alteration, where it is settled
                if acc is None:
                    alter = 0
                elif acc.outcome is Outcome.DECIDED:
                    alter = OS._alteration(acc.value)
                sound = OS.sounding(lo[0], lo[1], alter or 0, tr)
                notes.setdefault(cell, []).append(dict(key=key, staff=staff, x=e["x"], lo=lo, tr=tr, tr_id=tr_id, pitch=pv.id, acc=acc,
                                                       alter=alter, letter=sound[0], octave=sound[1],
                                                       sound=sound[2] if alter is not None else None, own=own.get(key)))
    plan: Dict[str, Dict[str, Any]] = {}
    for cell, members in notes.items():
        for n in members:
            acc = n["acc"]
            # a sign stands on our own note: a tied sign, one read from the ink, or a spelling left open by a sign printed here
            if acc is None or not (n["own"] is not None or (acc.detail or {}).get("printed")):
                continue
            at_beat = [m for m in members if m["staff"] != n["staff"] and m["letter"] == n["letter"] and m["sound"] is not None
                       and OS._one_above_the_other(n["x"], n["staff"], m["x"], m["staff"], xs.get(cell, {}), spacing)]
            if len({m["sound"] for m in at_beat}) != 1:
                continue                                       # none, or two that disagree
            mine = n["own"][1] if n["own"] else None
            wit = [m for m in at_beat
                   if m["own"] is not None and m["acc"] is not None and m["acc"].outcome is Outcome.DECIDED and m["own"][0] == m["alter"]
                   and (m["acc"].detail or {}).get("printed") and not sign_is_guessed(log, m["acc"])
                   and not _overlap(_page_box(log, m["key"]), _page_box(log, n["key"]))
                   and (m["own"][1] != mine) and not _overlap(_page_box(log, m["own"][1]), _page_box(log, mine))]
            if not wit:
                continue
            want = wit[0]["sound"] - OS.sounding(n["lo"][0], n["lo"][1], 0, n["tr"])[2]
            if want not in OS.VALUE_OF:
                continue
            value = OS.VALUE_OF[want]
            if acc.outcome is Outcome.DECIDED:
                if n["alter"] != want:
                    continue                                   # never against what we decided: it stays blue
            elif value not in [c.value for c in (acc.candidates or ())]:
                continue
            same = [m["key"] for m in wit if m["octave"] == n["octave"]]
            plan[n["key"]] = dict(alteration=value, reason=REASON_OWN if same else REASON_OCTAVE, source=n["key"], sign=mine,
                                  partners=[m["key"] for m in wit], partners_same_pitch=same,
                                  old_music=old[0],
                                  basis=[col.id, old[1], n["pitch"], acc.id, n["tr_id"]]
                                        + [x for m in wit for x in (m["pitch"], m["acc"].id, m["own"][2], m["tr_id"])])
        # the later notes of the bar that carry a confirmed note's sign
        for n in members:
            acc = n["acc"]
            if acc is None or n["key"] in plan:
                continue
            det = acc.detail or {}
            if det.get("printed"):
                continue
            src = [p for p in members if p["key"] in plan and plan[p["key"]]["reason"] != REASON_CARRIED and p["staff"] == n["staff"]
                   and ((plan[p["key"]]["sign"] and det.get("accidental_glyph") == plan[p["key"]]["sign"])
                        or p["key"] in (det.get("sign_read_before"), det.get("sign_before"), det.get("sign_note")))]
            if src:
                got = plan[src[0]["key"]]
                plan[n["key"]] = dict(got, reason=REASON_CARRIED, basis=got["basis"] + [acc.id, n["pitch"]])
    return plan


def leg_belongs_to_the_sign(head: str, ruling_detail: Dict[str, Any], joins: Sequence[Dict[str, Any]],
                            sign_of: Any, stem_of: Any) -> bool:
    """RULE B, pure. `ruling_detail`: the narrowed `Q.HEAD_STEM`'s detail; `joins`: the head's `Q.NOTE_STEM_AT` joins; `sign_of(key)`:
    (the note the sign is tied to, its family reading) or None; `stem_of(note)`: that note's decided cell stem row or None."""
    aside = ruling_detail.get("set_aside") or []
    kept = [j for j in joins if j.get("stem") == ruling_detail.get("note_stem")]
    if not aside or len(kept) != 1 or kept[0].get("by") not in ("touch", "line"):
        return False
    for a in aside:
        leg = [j for j in joins if j.get("stem") == a.get("note_stem")]
        sign = sign_of(a.get("sign"))
        if len(leg) != 1 or sign is None:
            return False
        leg = leg[0]
        note, family = sign
        feats = (family or {}).get("features") or {}
        rows, space = leg.get("line_rows"), leg.get("space_px")
        if (family or {}).get("type") not in LEG_KINDS or feats.get("n_stems") != 2 or not rows or not space or leg.get("stem_heads"):
            return False
        length = (rows[1] - rows[0]) / float(space)
        if not any(abs(length - float(s)) <= LEG_LENGTH_SP for s in feats.get("stem_len_sp") or ()):
            return False
        if note != head and stem_of(note) != kept[0].get("cell_stem"):
            return False                                       # the sign stands before this chord, not another
    return True
