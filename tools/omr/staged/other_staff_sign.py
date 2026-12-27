"""ROADMAP 2.669 rule 2 -- ANOTHER STAFF'S PLAINLY READ SIGN ON THE SAME SOUNDING NOTE (switch `OMR_OTHER_STAFF_SIGN`, ON since landing run 11, 2026-12-27: a deny-list --
only 0/false/no/off turn it off; switched off it files nothing and leaves the written file as it was before it).

PATH: STAGED. EVALUATE `consequences.narrow_by_another_staffs_sign` files the narrowing (two spellings fit: the one this staff's own reading
gives, and the one another staff's plainly printed sign gives at that sounding note), INFER `inferences.choose_other_staff_sign` chooses the
other staff's (labelled), EXPORT `export.other_staff_sign_guess_of` writes it BLUE with both spellings, the chosen first. This module is the
plan: which notes, which spelling, on whose evidence -- it reads, it files nothing.

THE RULE, as a musician says it: where the other players of the bar print a sharp, flat or natural on the note this player sounds, and this
player's note shows no sign of its own that we could read, the player most likely plays it too -- written blue, never plain.
  (a) a note already blue because its own sign was read by its ink but left open between kinds (2.638 / 2.653) takes, among the kinds ITS OWN
      ink named, the one another staff prints plainly at that sounding note in the same bar;
  (b) a note written plain with no sign seen takes another staff's plainly printed sign only at the SAME BEAT (the bar's onset column).
NEVERS: never from a blue witness (a sign only guessed, a note narrowed); never plain; never where the witnesses disagree; never where the bar
sounds that note name both altered and not on the other staves (the CHROMATIC GUARD: a bar that sounds B and B-flat is not a unison); never
a kind the note's own ink did not name (a); never a note with a sign of its own written, carried in its bar, or read open by its ink (b); never
a staff whose part's pitch was not read (`Q.PART_TRANSPOSITION` DECIDED -- horn and trumpet only where the crook was read); never a head
another staff's contest took; never a spelling further than one semitone from the written letter.

WHAT IS INK AND WHAT IS BOX (rule [4.9]): the witness's sign -- INK or box-and-ink as its own reader decided it (a DECIDED `Q.ACCIDENTAL_OWNER`,
a DECIDED `Q.SIGN_BEFORE_NOTE`); the note's letter and octave -- its decided pitch (`Q.PITCH`); the beat -- the bar's onset column
(`Q.ONSET_COLUMN`, ADJUDICATE) looked up with the event's page x, which is the mean of its heads' BOX centres (`inferences._events_with_x`):
BOX, used only to say which column; the carry inside a bar -- each note's box x, order only (as `apply_printed_accidental`).
WHO OWNS THE VALUE ([6.7]): the note's spelling -- page-facts "An accidental stands in the same bar as its note" and Sean's key-signature/bar
sentence (`respell_accidental`); the sounding pitch -- `Q.PART_TRANSPOSITION` (ROADMAP 2.671). Probe DB (12-26): 38 of 61 Litolff and 2 of 5
Brahms such notes read, 0 right changed.

OWNER OF THE RULE: Sean 2026-12-26 named the doubling rule as this lane's, BLUE ONLY (held answered by the manager, 2026-12-27) -- which is
why nothing it writes is ever plain. What would still falsify it: a bar where two staves print the same sounding letter at the same beat with
different signs, read plainly on both (the chromatic guard then keeps it silent).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Tuple

ENV = "OMR_OTHER_STAFF_SIGN"
REASON_OPEN = "another_staff_prints_one_of_its_own_ink_signs_in_the_bar"
REASON_SAME_BEAT = "another_staff_prints_a_sign_at_this_beat"
REASONS = (REASON_OPEN, REASON_SAME_BEAT)
INFER_REASON = "the_sign_another_staff_prints_on_this_sounding_note"
DECIDER = "narrow_by_another_staffs_sign"
RULE_WORDS = ("where the other players of the bar print a sharp, flat or natural on the note this player sounds, and this player's note shows "
              "no sign of its own we could read, the player most likely plays it too -- blue, never plain")
ALTER_OF = {"#": 1, "b": -1, "natural": 0, "sharp": 1, "flat": -1}
VALUE_OF = {1: "#", -1: "b", 0: "natural"}
KIND_OF = {1: "sharp", -1: "flat", 0: "natural"}
_STEPS = "CDEFGAB"
_SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)


def enabled() -> bool:
    """`OMR_OTHER_STAFF_SIGN` (ROADMAP 2.669 rule 2), default ON, landed 2026-12-27 (landing run 11): ON unless set to 0, false, no or off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def sounding(step: str, octave: int, alter: int, tr: Dict[str, Any]) -> Tuple[str, int, int]:
    """(sounding letter, octave, alteration) of a written note under its part's transposition (`diatonic`, `chromatic`, `octave_change`)."""
    dia = int(tr.get("diatonic") or 0) + 7 * int(tr.get("octave_change") or 0)
    chrom = int(tr.get("chromatic") or 0) + 12 * int(tr.get("octave_change") or 0)
    midi = 12 * (octave + 1) + _SEMI[step] + alter + chrom
    d = octave * 7 + _STEPS.index(step) + dia
    s_step, s_oct = _STEPS[d % 7], d // 7
    return s_step, s_oct, midi - (12 * (s_oct + 1) + _SEMI[s_step])


def _letter_octave(v: Any) -> Optional[Tuple[str, int]]:
    if not isinstance(v, str) or len(v) < 2 or v[0] not in _STEPS:
        return None
    tail = v[1:].lstrip("#b")
    try:
        return v[0], int(tail)
    except ValueError:
        return None


def _alteration(v: Any) -> Optional[int]:
    return ALTER_OF.get(v) if isinstance(v, str) else None


#: two events of two staves are at one beat where each is the other staff's nearest event and they stand within this many staff spaces
#: (OURS, a box measure: the mean of the heads' box centres, `inferences._events_with_x`; never tuned -- a head with an accidental or a
#: second's offset stands about half a space aside; the next beat of a dense bar is two or more spaces away)
SAME_BEAT_SPACES = 0.75


def _one_above_the_other(x: float, staff: int, wx: float, wstaff: int, xs: Dict[int, List[float]], spacing: float) -> bool:
    """The target's event (x, on `staff`) and the witness's (wx, on `wstaff`) stand one above the other: within `SAME_BEAT_SPACES`, and each
    is the other staff's nearest event to it."""
    if abs(x - wx) > SAME_BEAT_SPACES * spacing:
        return False
    near_w = min(xs.get(wstaff) or [wx], key=lambda v: abs(v - x))
    near_t = min(xs.get(staff) or [x], key=lambda v: abs(v - wx))
    return abs(near_w - wx) < 1e-6 and abs(near_t - x) < 1e-6


def system_plan(log: Any, system: Any) -> Dict[str, Dict[str, Any]]:
    """{note key: {current, proposed, reason, witnesses, case, ...}} for one system (`narrow_by_another_staffs_sign` asks once per system).
    Empty with the switch off."""
    if not enabled():
        return {}
    return _plan(log, system)


def _plan(log: Any, system: Any) -> Dict[str, Dict[str, Any]]:
    from .record import Kind, Outcome, Q, Scope
    from . import record as R
    from .inferences import _column_index, _events_with_x
    from .adjudicators.rhythm import ONSET_COLUMN_TOLERANCE_SPACES

    def standing(q, sub):
        return log.verdict(q, sub)

    # the part's pitch per staff (DECIDED only)
    trans: Dict[int, Dict[str, Any]] = {}
    for v in log.verdicts(Q.PART_TRANSPOSITION, system, scope=Scope.SELF_AND_DESCENDANTS):
        if v.subject.kind is Kind.STAFF and standing(Q.PART_TRANSPOSITION, v.subject) is v and v.outcome is Outcome.DECIDED \
                and isinstance(v.value, dict):
            trans[v.subject.staff] = dict(v.value, _id=v.id)
    # signs written: boxed owners and plain ink reads; open ink ties (their kinds)
    printed: Dict[str, Tuple[int, str]] = {}
    conflicted: set = set()
    for v in log.verdicts(Q.ACCIDENTAL_OWNER, system, scope=Scope.SELF_AND_DESCENDANTS):
        if standing(Q.ACCIDENTAL_OWNER, v.subject) is v and v.outcome is Outcome.DECIDED and isinstance(v.value, str) and not v.candidates:
            a = _alteration((v.detail or {}).get("alteration"))
            if a is not None:
                if v.value in printed and printed[v.value][0] != a:
                    conflicted.add(v.value)          # two boxed signs of two kinds on one head: `apply_printed_accidental` writes neither
                printed[v.value] = (a, v.id)
    for k in conflicted:
        printed.pop(k, None)
    open_kinds: Dict[str, set] = {}
    for v in log.verdicts(Q.SIGN_BEFORE_NOTE, system, scope=Scope.SELF_AND_DESCENDANTS):
        if standing(Q.SIGN_BEFORE_NOTE, v.subject) is not v:
            continue
        if v.outcome is Outcome.DECIDED:
            a = _alteration((v.detail or {}).get("alteration"))
            if a is not None:
                printed.setdefault(v.subject.to_key(), (a, v.id))
        elif v.outcome is Outcome.NARROWED:
            open_kinds.setdefault(v.subject.to_key(), set()).update(x for x in ((v.detail or {}).get("kinds") or ()) if x in ALTER_OF)
    for v in log.verdicts(Q.SIGN_BY_ITS_INK, system, scope=Scope.SELF_AND_DESCENDANTS):
        if standing(Q.SIGN_BY_ITS_INK, v.subject) is not v or v.outcome is not Outcome.NARROWED:
            continue
        for t in (v.detail or {}).get("ties") or ():
            if t.get("note") and t.get("kind") in ALTER_OF:
                open_kinds.setdefault(str(t["note"]), set()).add(str(t["kind"]))
    col_v = standing(Q.ONSET_COLUMN, system)
    bars, tol, spacing = {}, None, None
    if col_v is not None and col_v.outcome is Outcome.DECIDED and (col_v.detail or {}).get("staff_spacing_px"):
        spacing = float(col_v.detail["staff_spacing_px"])
        tol = spacing * ONSET_COLUMN_TOLERANCE_SPACES
        bars = {int(b["measure"]): sorted(b["columns"], key=lambda c: float(c["x_page"]))
                for b in (col_v.value or {}).get("bars", ()) if "columns" in b}
    # every note of the system: its reading, its column
    notes: Dict[Tuple[int, int], List[Dict[str, Any]]] = {}
    xs_of: Dict[int, Dict[int, List[float]]] = {}
    for (staff, cell), evs in _events_with_x(log, system).items():
        xs_of.setdefault(cell, {})[staff] = sorted(e["x"] for e in evs)
        if staff not in trans:
            continue
        cols = bars.get(cell)
        for e in evs:
            col = _column_index(cols, e["x"], tol) if (cols and tol) else None
            for g in e["glyphs"]:
                sub = R.glyph(system.page, system.system, staff, cell, g)
                pv = standing(Q.PITCH, sub)
                if pv is None or pv.outcome is not Outcome.DECIDED:
                    continue
                lo = _letter_octave(pv.value)
                if lo is None:
                    continue
                key = sub.to_key()
                acc = standing(Q.ACCIDENTAL, sub)
                notes.setdefault((staff, cell), []).append(dict(key=key, x=e["x"], col=col, lo=lo, pitch=pv.id, acc=acc,
                                                                 open=sorted(open_kinds.get(key, ())), own=printed.get(key)))
    # each note's own spelling, the carry in its bar (box x order only), and whether it is plain
    for (staff, cell), ns in notes.items():
        ns.sort(key=lambda n: n["x"])
        carry: Dict[Tuple[str, int], Tuple[int, str]] = {}
        for n in ns:
            acc = n["acc"]
            if n["key"] in conflicted:
                n["alter"], n["how"], n["src"] = None, "two_signs", []
                carry.pop(n["lo"], None)
            elif n["own"] is not None:
                n["alter"], n["how"], n["src"] = n["own"][0], "printed", [n["own"][1]]
                carry[n["lo"]] = n["own"]
            elif n["lo"] in carry:
                n["alter"], n["how"], n["src"] = carry[n["lo"]][0], "carried", [carry[n["lo"]][1]]
            elif n["open"]:
                n["alter"], n["how"], n["src"] = None, "open", []
                carry.pop(n["lo"], None)
            elif acc is not None and acc.outcome is not Outcome.DECIDED:
                n["alter"], n["how"], n["src"] = None, "narrowed", []
            elif acc is not None and acc.decider not in ("respell_accidental", "apply_printed_accidental", "apply_sign_read_before_its_note"):
                n["alter"], n["how"], n["src"] = None, "other", []
            else:
                n["alter"] = _alteration(acc.value) if acc is not None else 0
                n["how"], n["src"] = "key", ([acc.id] if acc is not None else [])
            if n["alter"] is not None and n["how"] != "open":
                n["sound"] = sounding(n["lo"][0], n["lo"][1], n["alter"], trans[staff])
        # the note's spelling as written today, for a target
        for n in ns:
            acc = n["acc"]
            n["current"] = _alteration(acc.value) if (acc is not None and acc.outcome is Outcome.DECIDED) else (0 if acc is None else None)
    plan: Dict[str, Dict[str, Any]] = {}
    by_cell: Dict[int, List[Tuple[int, Dict[str, Any]]]] = {}
    for (staff, cell), ns in notes.items():
        for n in ns:
            by_cell.setdefault(cell, []).append((staff, n))
    for cell, members in by_cell.items():
        for staff, n in members:
            if n["how"] not in ("open", "key"):
                continue
            if n["how"] == "open" and not n["open"]:
                continue
            if n["acc"] is not None and n["acc"].outcome is not Outcome.DECIDED:
                continue                                             # another rule left it open (rule 1's narrowing): not ours
            cur = n["current"]
            if cur is None:
                continue
            tr = trans[staff]
            # the sounding letter of this note (its alteration does not move the letter)
            s_step = sounding(n["lo"][0], n["lo"][1], 0, tr)[0]
            others = [(st, m) for st, m in members if st != staff and m.get("sound") is not None and m["sound"][0] == s_step]
            if len({m["sound"][2] for _st, m in others}) > 1:
                continue                                             # the chromatic guard
            if n["how"] == "open":
                wit = [(st, m) for st, m in others if m["how"] in ("printed", "carried")]
                case = "open"
            else:
                if spacing is None:
                    continue
                at_beat = [(st, m) for st, m in others if _one_above_the_other(n["x"], staff, m["x"], st, xs_of.get(cell, {}), spacing)]
                if not any(m["how"] in ("printed", "carried") for _st, m in at_beat):
                    continue
                wit, case = at_beat, "same_beat"
            if not wit:
                continue
            alters = {m["sound"][2] for _st, m in wit}
            if len(alters) != 1:
                continue
            want_sound = alters.pop()
            base = 0 if cur is None else cur
            now_sound = sounding(n["lo"][0], n["lo"][1], base, tr)[2]
            new = base + (want_sound - now_sound)
            if new not in VALUE_OF:
                continue
            if new == base:
                continue                                             # the witnesses agree with what is written: nothing to choose
            if case == "open" and KIND_OF[new] not in n["open"]:
                continue                                             # never a kind its own ink did not name
            plan[n["key"]] = dict(current=VALUE_OF[base], proposed=VALUE_OF[new], reason=REASON_OPEN if case == "open" else REASON_SAME_BEAT,
                                  case=case, own_ink_kinds=n["open"], sounding_letter=s_step, transposition=tr.get("_id"),
                                  witnesses=[dict(note=m["key"], staff=st, how=m["how"], sounding="%s%s" % (m["sound"][0], m["sound"][1]),
                                                  alteration=m["sound"][2]) for st, m in wit],
                                  sources=sorted({s for _st, m in wit for s in m["src"]} | {m["pitch"] for _st, m in wit}
                                                 | {tr.get("_id")} | {trans[st].get("_id") for st, _m in wit}))
    return plan
