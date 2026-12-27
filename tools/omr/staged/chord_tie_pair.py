"""ROADMAP 2.697 -- A CHORD'S TWO TIES ARE READ AS A PAIR. PATH: STAGED only (ADJUDICATE: rule TWO is the LAST step of the page arc pass,
`ownership.adjudicate_page_arc_binding` -> `read_pairs` here; rule ONE is in `adjudicators/held_chord_ties.adjudicate_held_chord_tie`; EXPORT reads
both through `export._held_chord_tie_pairs`). LEGACY is not touched.

Switch `OMR_CHORD_TWO_TIES_READ_AS_A_PAIR`, BUILT OFF (allow-list: `1`, `true`, `yes`, `on` turn BOTH rules on; `one` / `two` turn ONE rule on alone,
for the replay of each rule alone; unset, empty, `0`, `false`, `no`, `off` and anything else are OFF). With it off the record and the written file are
byte for byte what they were.

SEAN (2026-12-26): *"We need a fable on ties on half note chords. I know we have done lots of rounds on this, but we need to figure it out."* -- and
*"Yes"* to building this rule (DECISIONS).

THE CAUSE (Trace DP, ledger FINDINGS "TRACE DP, ROUND 1"): each tie of a two-note chord was decided ALONE -- each end bound to one head by itself, tie or
slur from the two heads' separately read places -- so one tie needed four head readings and two bindings to be right. The chord was never asked.

THE RULE, as a musician says it (the numbers stand beside the rule, never in it):
  ONE: on one stem, when one note of a two-note chord is tied into the very next two-note chord, the other note is tied too.
       NEVER across two stems; NEVER when the next event is not that chord.
  TWO: two curves between two neighbouring two-note chords, one over the top notes and one under the bottom notes, are the chord's two ties when the
       two chords are the same two notes or each curve runs level.
       NEVER one curve alone; NEVER where a note moves and the curve tilts.

HOW TWO IS BUILT (this module). Asked per curve, which is what "the same two notes or each curve runs level" says note by note: each of the two curves
either joins two notes whose own ink reads ONE line or space, or runs level, or is already written a tie on those two notes. The further nevers, each a
refusal word on the run (`chord_pair.refused`): a curve another reader DECIDED a slur is never changed (`a_curve_is_read_a_slur`); a tie already written
is never moved (`a_written_tie_joins_other_notes`); a third curve between the same two chords (`more_than_two_curves_between_the_chords`); a head or a
rest standing between the chords (`something_stands_between`); a column of one head or of three (`not_a_two_note_chord`); the second note printing its
own accidental sign (`second_note_prints_its_own_sign`); a refusal for an accidental the binder could not read stays a refusal
(`the_binder_could_not_read_the_accidental`); a curve that leaves the system (`system_edge`) is not asked.

WHAT IT WRITES: a run the binder REFUSED (`step_conflict`, `step_unread`, `step_between`, `end_unbound` ...) becomes a written TIE on its own note of
each chord, GUESSED -- `chord_pair_tie` on the run carries the partner curve, each end's ink evidence, the level and the refusal it had; EXPORT draws the
tie and its two notes blue (`#1F6FEB`), candidates `tie` / `no tie`. WHY GUESSED, NOT PLAIN: "runs level" is a cut-off (less than one line or space
between the two tips: the staff's own half space, `tie_or_slur_by_ink.LEVEL_STEPS`, structural but checked on two publishers only), and the binder's own
readers could not tell -- the answer is the BEST one, not a forced one (CLAUDE.md 3.3, 4.7). A run already written is never touched.

INK OR BOX, per value (rule 4.9):
  * each curve's two ends, its side (over / under) and its level -- INK (the traced line's own `core_ends` / `tip_ends` and its trace);
  * which chord an end reaches, and which note of it -- INK (the distance from the curve's ink end to each head's own ink: the head claim's oval, 2.290,
    or the strokes centred in the head, `arc_open_end.notes_of_page`; a chord is the heads on one stem by ink, or stacked in one column of ink);
  * top and bottom note of a chord -- INK (the line or space the head's ink reads plainly where one is read, else the middle of its ink);
  * "the same two notes" -- INK (each head's plainly read line or space, `ownership._plain_ink_place`: ledger count, the half note's place along its
    stem, the first look at the head; never the rounded box position);
  * "nothing stands between" -- heads by their INK extents; RESTS BY BOX (no reader files a rest's own ink; a rest box between only makes the rule
    abstain, it never writes);
  * the unit of every size -- the curve's own staff space (`space_page_px` of its `Q.PAGE_ARC` row). The staff's tilt between the two tips of one curve
    is not read (no local line row exists at ADJUDICATE).

CONTROLS THAT MUST KEEP FAILING WITHOUT THE NEVERS (tests, from his judged rows): his double slurs on Litolff page 2 Bassoons 69, 71, 79, 81 -- two
curves, one over and one under, a note moves and a curve tilts -- are ties under `pair_reading(..., never_tilt=False)` and refused with the never.
"""
from __future__ import annotations

import math
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_CHORD_TWO_TIES_READ_AS_A_PAIR"

#: the rule names an entry carries, and the words EXPORT writes with the blue tie
RULE_ONE = "chord_one_tied_note_ties_its_partner"
RULE_TWO = "chord_two_curves_are_its_two_ties"
WORD_TWO = "tie: two curves between two neighbouring two-note chords, one over the top notes and one under the bottom notes"
#: the key a run of the page binding carries when rule TWO wrote it (the run is a GUESSED tie; `held_chord_ties.plain_tie` never takes it as plain)
RUN_KEY = "chord_pair_tie"
#: the key a run carries when rule TWO looked at it with a partner and refused (the word, the partner)
REFUSED_KEY = "chord_pair"

_ON = ("1", "true", "yes", "on")


def _value() -> str:
    return os.environ.get(ENV, "").strip().lower()


def one_enabled() -> bool:
    """Rule ONE: `OMR_CHORD_TWO_TIES_READ_AS_A_PAIR` in 1/true/yes/on, or `one` (rule ONE alone). Unset, empty, 0/false/no/off: OFF."""
    return _value() in _ON + ("one",)


def two_enabled() -> bool:
    """Rule TWO: `OMR_CHORD_TWO_TIES_READ_AS_A_PAIR` in 1/true/yes/on, or `two` (rule TWO alone). Unset, empty, 0/false/no/off: OFF."""
    return _value() in _ON + ("two",)


def enabled() -> bool:
    """Either rule on."""
    return one_enabled() or two_enabled()


# ───────────────────────────── the chord an end of a curve reaches (ink) ─────────────────────────────

def _dist_box(x: float, y: float, b: Sequence[float]) -> float:
    dx = max(float(b[0]) - x, 0.0, x - float(b[2]))
    dy = max(float(b[1]) - y, 0.0, y - float(b[3]))
    return math.hypot(dx, dy)


def printed_heads(heads: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """PURE. One entry per PRINTED head from the staff's read head boxes (`{key, group, ink: [extents], place, level_y, note}`): boxes of one group
    (a head boxed twice, the head claim's members) are one head. A head with no ink of its own is left out (it cannot be reached by ink).
    Each: `{keys, ink, x0, y0, x1, y1, cx, cy, place, note}` -- `cy` the page height of its plainly read line or space, else the middle of its ink;
    `place` the one place its boxes agree on (None where none or two); `note` its stem by ink (`stem:<id>`) or None."""
    out: List[Dict[str, Any]] = []
    seen: Dict[str, Dict[str, Any]] = {}
    for h in sorted(heads, key=lambda h: str(h["key"])):
        ink = [list(b) for b in (h.get("ink") or ())]
        keys = sorted(set(h.get("group") or ()) | {h["key"]})
        hit = next((seen[k] for k in keys if k in seen), None)
        if hit is None:
            hit = {"keys": set(), "ink": [], "places": set(), "levels": [], "notes": set()}
            out.append(hit)
        hit["keys"] |= set(keys)
        for k in keys:
            seen[k] = hit
        for b in ink:
            if b not in hit["ink"]:
                hit["ink"].append(b)
        if h.get("place") is not None:
            hit["places"].add(int(h["place"]))
        if h.get("level_y") is not None:
            hit["levels"].append(float(h["level_y"]))
        if h.get("note"):
            hit["notes"].add(str(h["note"]))
    done = []
    for p in out:
        if not p["ink"]:
            continue
        x0, y0 = min(b[0] for b in p["ink"]), min(b[1] for b in p["ink"])
        x1, y1 = max(b[2] for b in p["ink"]), max(b[3] for b in p["ink"])
        one_place = len(p["places"]) == 1
        done.append({"keys": tuple(sorted(p["keys"])), "ink": p["ink"], "x0": x0, "y0": y0, "x1": x1, "y1": y1, "cx": (x0 + x1) / 2.0,
                     "cy": (sum(p["levels"]) / len(p["levels"])) if (one_place and p["levels"]) else (y0 + y1) / 2.0,
                     "place": next(iter(p["places"])) if one_place else None,
                     "note": next(iter(p["notes"])) if len(p["notes"]) == 1 else None})
    return done


def _one_column(a: Dict[str, Any], b: Dict[str, Any], share: float) -> bool:
    """Two printed heads of one chord: on one stem by ink, or their inks stacked in one column (overlapping across by more than `share` of the
    narrower)."""
    if a["note"] and a["note"] == b["note"] and str(a["note"]).startswith("stem:"):
        return True
    return min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]) > share * max(min(a["x1"] - a["x0"], b["x1"] - b["x0"]), 1e-6)


def end_column(end: Sequence[float], heads: Sequence[Dict[str, Any]], sp: float, look: float, margin: float, share: float, same_level: float
               ) -> Tuple[Optional[List[Dict[str, Any]]], str]:
    """PURE. The two-note chord the curve's ink end `(x, y)` reaches: the printed head whose own ink is nearest the end, with every head of its
    chord (`_one_column`) -- `[top, bottom]`, or `(None, why)`: no head ink near; two chords about equally near (`margin` spaces, the binder's own
    margin); a column of one head or of three (`not_a_two_note_chord`); its two heads standing on one level."""
    ex, ey = float(end[0]), float(end[1])
    near = []
    for h in heads:
        if abs(h["cx"] - ex) > look * sp:
            continue
        near.append((min(_dist_box(ex, ey, b) for b in h["ink"]), h))
    if not near:
        return None, "no_head_ink_near"
    near.sort(key=lambda t: (t[0], t[1]["keys"]))
    best = near[0][1]
    col = [h for _d, h in near if h is best or _one_column(h, best, share)]
    rest = [d for d, h in near if not any(h is c for c in col)]
    if rest and rest[0] - near[0][0] < margin * sp:
        return None, "two_chords_about_equally_near"
    if len(col) != 2:
        return None, "not_a_two_note_chord"
    col.sort(key=lambda h: h["cy"])
    if col[1]["cy"] - col[0]["cy"] < same_level * sp:
        return None, "the_two_heads_stand_on_one_level"
    return col, ""


def level_steps(tips: Optional[Sequence[Sequence[float]]], sp: float) -> Optional[float]:
    """PURE. How many lines-or-spaces apart the curve's two ink tips stand, in the curve's own staff space (a line or space is half of it)."""
    if not tips or len(tips) != 2 or sp <= 0:
        return None
    return abs(float(tips[0][1]) - float(tips[1][1])) / (sp / 2.0)


#: the binder refusals rule TWO never turns into a tie: it could not read the accidental (cannot tell stays cannot tell), or the curve leaves the system
NEVER_WHYS = ("same_pitch_accidental_unknown", "system_edge")


def pair_reading(cap: Dict[str, Any], cup: Dict[str, Any], heads: Sequence[Dict[str, Any]], sp: float, rests: Sequence[Sequence[float]] = (),
                 signed: Sequence[str] = (), never_tilt: bool = True, consts: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
    """PURE. Rule TWO for ONE upper curve (`cap`, drawn over its notes) and ONE lower curve (`cup`, under them) of one staff. Each curve:
    `{ends: [(x, y), (x, y)] its ink's own ends left then right, tips: the same for its level, status: written | abstained, kind, start, stop, why}`.
    `heads`: `printed_heads(...)` of the staff. `rests`: the staff's rest boxes (page px; BOX). `signed`: head keys an accidental sign is given to.
    Returns `{"ok": True, "write": [{"which": "cap"|"cup", "start_keys", "stop_keys", evidence...}], ...}` -- the refused curves that are ties --
    or `{"ok": False, "why": word}`. `never_tilt=False` drops the rule's last never (a control: his double slurs must then be read as ties)."""
    c = dict(look=12.0, margin=0.5, share=0.25, same_level=0.1, reach=4.0, level=1.0)
    c.update(consts or {})
    cols: List[List[Dict[str, Any]]] = []
    for i in (0, 1):
        a, why_a = end_column(cap["ends"][i], heads, sp, c["look"], c["margin"], c["share"], c["same_level"])
        b, why_b = end_column(cup["ends"][i], heads, sp, c["look"], c["margin"], c["share"], c["same_level"])
        if a is None or b is None:
            return {"ok": False, "why": "an_end_reaches_no_two_note_chord", "end": "left" if i == 0 else "right", "cap": why_a, "cup": why_b}
        if [h["keys"] for h in a] != [h["keys"] for h in b]:
            return {"ok": False, "why": "the_two_curves_end_at_different_chords", "end": "left" if i == 0 else "right"}
        cols.append(a)
    L, Rt = cols
    lk = {k for h in L for k in h["keys"]}
    rk = {k for h in Rt for k in h["keys"]}
    lx1, rx0 = max(h["x1"] for h in L), min(h["x0"] for h in Rt)
    if lk & rk or not lx1 < rx0:
        return {"ok": False, "why": "one_chord_at_both_ends"}
    ev_: Dict[str, Any] = {"left": [list(h["keys"]) for h in L], "right": [list(h["keys"]) for h in Rt]}
    # one curve over the top notes, one under the bottom notes: at each chord the upper curve's end is the higher, each end is nearer its own note
    # than the other, and within the ink's reach of its own note's ink
    dist: Dict[str, List[float]] = {"cap": [], "cup": []}
    for i, col in ((0, L), (1, Rt)):
        top, bot = col
        (xc, yc), (xu, yu) = cap["ends"][i][:2], cup["ends"][i][:2]
        if not float(yc) < float(yu):
            return {"ok": False, "why": "the_upper_curve_is_not_above_the_lower"}
        if not (abs(yc - top["cy"]) < abs(yc - bot["cy"]) and abs(yu - bot["cy"]) < abs(yu - top["cy"])):
            return {"ok": False, "why": "a_curve_is_not_at_its_own_note"}
        dc = min(_dist_box(float(xc), float(yc), b) for b in top["ink"])
        du = min(_dist_box(float(xu), float(yu), b) for b in bot["ink"])
        if dc > c["reach"] * sp or du > c["reach"] * sp:
            return {"ok": False, "why": "a_curve_ends_beyond_the_inks_reach_of_its_note"}
        dist["cap"].append(round(dc / sp, 3))
        dist["cup"].append(round(du / sp, 3))
    # neighbouring: no other head's ink, no rest, between the two chords
    between = [list(h["keys"])[0] for h in heads if not (set(h["keys"]) & (lk | rk)) and lx1 < h["cx"] < rx0]
    between += ["rest@%d" % int((b[0] + b[2]) / 2.0) for b in rests if lx1 < (float(b[0]) + float(b[2])) / 2.0 < rx0]
    if between:
        return {"ok": False, "why": "something_stands_between", "between": between[:6]}
    write = []
    for name, curve, a, b in (("cap", cap, L[0], Rt[0]), ("cup", cup, L[1], Rt[1])):
        lv = level_steps(curve.get("tips"), sp)
        rec = {"which": name, "start_keys": list(a["keys"]), "stop_keys": list(b["keys"]), "places": [a["place"], b["place"]],
               "level_steps": None if lv is None else round(lv, 3), "end_ink_spaces": dist[name]}
        if curve.get("status") == "written":
            if curve.get("kind") != "tie":
                return {"ok": False, "why": "a_curve_is_read_a_slur"}          # NEVER a decided answer overturned
            if not (str(curve.get("start")) in a["keys"] and str(curve.get("stop")) in b["keys"]):
                return {"ok": False, "why": "a_written_tie_joins_other_notes"}          # NEVER a written tie moved
            ev_[name] = dict(rec, how="already_a_tie")
            continue
        if curve.get("why") in NEVER_WHYS:
            return {"ok": False, "why": "the_binder_could_not_read_the_accidental" if curve.get("why") != "system_edge" else "system_edge"}
        same = a["place"] is not None and a["place"] == b["place"]
        level = lv is not None and lv < c["level"]
        if never_tilt and not (same or level):
            # NEVER where a note moves and the curve tilts: neither the two notes' own ink reads one line or space, nor does the curve run level
            return {"ok": False, "why": "a_note_moves_or_the_curve_tilts", "curve": name, "places": rec["places"], "level_steps": rec["level_steps"]}
        if set(b["keys"]) & set(signed):
            return {"ok": False, "why": "second_note_prints_its_own_sign"}
        rec["how"] = "one_line_or_space" if same else ("runs_level" if level else "never_dropped")
        ev_[name] = rec
        write.append(rec)
    if not write:
        return {"ok": False, "why": "both_already_ties"}
    return dict(ev_, ok=True, write=write)


# ───────────────────────────── the page binding's last step (reads the record; called from ONE place) ─────────────────────────────

def read_pairs(ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Tuple[Any, Dict[str, Any]]]) -> None:
    """ROADMAP 2.697 rule TWO, the LAST step of `ownership.adjudicate_page_arc_binding` (after every other rule of the pass, ties and slurs judged by
    ink included): over each staff, every upper curve and lower curve of the binding's runs that run between the same two neighbouring two-note chords
    (`pair_reading`). A run the binder REFUSED that the pair reads a tie is set written, kind tie, on its own note of each chord, carrying
    `chord_pair_tie` (GUESSED: `adjudicate_held_chord_tie` files the guess, EXPORT draws it blue). A run looked at and refused carries the word in
    `chord_pair`. NEVER a run already written changed; never a curve with two partners. Every value is read from ink -- see the module docstring."""
    from .adjudicators import ownership as OW
    from . import arc_claim as AC
    from . import page_arc_bind as PB
    from . import tie_or_slur_by_ink as TSI
    from . import record as R
    from .record import Kind, Outcome, Q, Scope
    notes = OW._open_end_notes(ev, page) if getattr(ev, "log", None) is not None else None
    if not notes:
        return          # a page with no stroke map holds no head's ink: the rule is not asked (nothing changed)
    dts: Dict[Tuple[Any, Any], Tuple[Any, Dict[str, Any]]] = {}
    for r, dt in items:
        dts[(r.id, dt.get("piece") if dt.get("trimmed") else None)] = (r, dt)
    strokes = notes.get("strokes") or {}
    ink_of: Dict[str, List[int]] = {}
    for o, who in (notes.get("owner") or {}).items():
        for i in who:
            for k in (notes["heads"][i].get("members") or ()):
                ink_of.setdefault(str(k), []).append(int(o))
    note_of: Dict[str, str] = {}
    for i, h in enumerate(notes.get("heads") or ()):
        nid = (notes.get("note_of_head") or {}).get(i)
        for k in (h.get("members") or ()):
            if nid:
                note_of[str(k)] = str(nid)
    oval_of: Dict[str, List[float]] = {}
    claim_of: Dict[str, Tuple[str, ...]] = {}
    for crow in ev.rows(Q.CLAIMED_AREA, subject=page):
        cd_ = crow.detail or {}
        if cd_.get("standing", "READ") != "READ" or cd_.get("owner") != "head" or not cd_.get("members"):
            continue
        mem_ = tuple(sorted(str(k) for k in cd_["members"]))
        ov = cd_.get("oval")
        for k in mem_:
            claim_of[k] = mem_
            if ov and len(ov) == 4:
                oval_of[k] = [float(v) for v in ov]
    signed = set()
    for v in ev.verdicts(Q.ACCIDENTAL_OWNER, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        if v.outcome is Outcome.DECIDED and isinstance(v.value, str):
            signed.add(v.value)
    staff_memo: Dict[str, Dict[str, Any]] = {}

    def staff_of(home: str) -> Dict[str, Any]:
        if home in staff_memo:
            return staff_memo[home]
        st = R.Subject.from_key(home)
        boxes: Dict[str, List[float]] = {}
        rests: List[List[float]] = []
        group: Dict[str, Tuple[str, ...]] = {}
        gid: Dict[str, List[str]] = {}
        for row in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=st):
            dd = row.detail or {}
            bb = dd.get("bbox_page_px")
            if not bb or len(bb) != 4:
                continue
            if dd.get("category") == "rest":
                rests.append([float(v) for v in bb])          # BOX: a rest between the chords only makes the rule abstain
            elif dd.get("category") == "notehead" and row.subject.to_key() not in boxes:
                k = row.subject.to_key()
                boxes[k] = [float(v) for v in bb]
                mg = ev.rows(Q.MARK_GROUP, subject=row.subject)
                if mg and (mg[-1].detail or {}).get("identity") == "page_head":
                    gid.setdefault(str(mg[-1].value), []).append(k)
        for mem in gid.values():
            for k in mem:
                group[k] = tuple(sorted(mem))
        for k in boxes:
            if k in claim_of:
                group[k] = tuple(sorted(set(group.get(k, (k,))) | set(claim_of[k])))
        read = sorted(k for k in boxes if OW._head_usable(ev, k) and OW._head_read(ev, k))
        places = {k: OW._plain_ink_place(ev, k)[0] for k in read}
        staff_memo[home] = dict(boxes=boxes, rests=rests, group=group, read=read, places=places)
        return staff_memo[home]

    def heads_for(S: Dict[str, Any], own: set, sp: float, lines_top: Optional[float]) -> List[Dict[str, Any]]:
        hs = []
        for k in S["read"]:
            if k in oval_of:
                ink = [oval_of[k]]
            else:
                ink = [strokes[o]["box"] for o in ink_of.get(k, ()) if o in strokes and o not in own]
                if not ink:
                    # the head's ink is one piece with a curve's own line (a tie printed touching its head): that stroke's ink AT the head, its
                    # extent within the head's box (STILL BOX there: the box says how much of the fused stroke is the head -- 2.637's own rule)
                    bb = S["boxes"][k]
                    for o in ink_of.get(k, ()):
                        if o in strokes and o in own:
                            sb = strokes[o]["box"]
                            cut = [max(sb[0], bb[0]), max(sb[1], bb[1]), min(sb[2], bb[2]), min(sb[3], bb[3])]
                            if cut[2] > cut[0] and cut[3] > cut[1]:
                                ink.append(cut)
            pk = S["places"].get(k)
            hs.append({"key": k, "group": S["group"].get(k, (k,)), "ink": ink, "place": pk, "note": note_of.get(k),
                       "level_y": (lines_top + pk * sp / 2.0) if (lines_top is not None and pk is not None) else None})
        return printed_heads(hs)

    by_home: Dict[str, List[Dict[str, Any]]] = {}
    for e in out:
        if e.get("status") not in (PB.WRITTEN, PB.ABSTAINED) or not e.get("home") or e.get("edge") or e.get("why") == "system_edge":
            continue
        got = dts.get((e.get("row"), e.get("piece")))
        if got is None:
            continue
        r, dt = got
        sp = float(dt.get("space_page_px") or 0.0)
        cd = PB.curve_detail(dt, sp) if sp > 0 else None
        side = AC.curve_side(cd.get("trace"), sp) if cd else None
        if side not in ("above", "below") or not dt.get("points"):
            continue
        core = dt.get("core_ends") or [dt["points"][0][:2], dt["points"][-1][:2]]
        rd = r.detail or {}
        te = rd.get("tip_ends")
        tips = []
        for k_ in (0, 1):
            pp, rp = dt.get("points") or [], rd.get("points") or []
            run_end = (not dt.get("trimmed")) or (pp and rp and abs(float(rp[-k_][0]) - float(pp[-k_][0])) < 0.5)
            tips.append(te[k_] if (te and len(te) == 2 and run_end) else core[k_])
        by_home.setdefault(str(e["home"]), []).append(dict(
            entry=e, side=side, sp=sp, ends=[[float(core[0][0]), float(core[0][1])], [float(core[1][0]), float(core[1][1])]],
            tips=[[float(t[0]), float(t[1])] for t in tips], own={int(o) for o in ((rd.get("tip_ink") or {}).get("own") or ())},
            status=e.get("status"), kind=e.get("kind"), start=e.get("start"), stop=e.get("stop"), why=e.get("why")))
    consts = dict(look=TSI.LOOK_SPACES, margin=TSI.COLUMN_MARGIN_SPACES, share=TSI.COLUMN_OVERLAP_SHARE, same_level=TSI.SAME_LEVEL_SPACES,
                  reach=PB.END_REACH_SPACES, level=TSI.LEVEL_STEPS)
    for home, runs in sorted(by_home.items()):
        caps = [c for c in runs if c["side"] == "above"]
        cups = [c for c in runs if c["side"] == "below"]
        if not caps or not cups or not any(c["status"] == PB.ABSTAINED for c in runs):
            continue
        S = staff_of(home)
        sl = [r_ for r_ in ev.rows(Q.STAFF_LINES, subject=R.Subject.from_key(home)) if isinstance(r_.value, (list, tuple)) and len(r_.value) == 5]
        lines_top = float(sl[-1].value[0]) if sl else None
        good: List[Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]] = []
        for cap in caps:
            for cup in cups:
                if cap["status"] != PB.ABSTAINED and cup["status"] != PB.ABSTAINED:
                    continue          # NEVER a written run changed: a pair of two written runs is not asked
                a0, a1 = cap["ends"][0][0], cap["ends"][1][0]
                b0, b1 = cup["ends"][0][0], cup["ends"][1][0]
                if min(a1, b1) - max(a0, b0) <= 0.5 * min(a1 - a0, b1 - b0):
                    continue          # where to look only: two curves that do not run side by side are no pair
                sp = (cap["sp"] + cup["sp"]) / 2.0
                res = pair_reading(cap, cup, heads_for(S, cap["own"] | cup["own"], sp, lines_top), sp, S["rests"], sorted(signed), consts=consts)
                if res.get("ok"):
                    good.append((cap, cup, res))
                else:
                    for me, other in ((cap, cup), (cup, cap)):
                        if me["status"] == PB.ABSTAINED and not me["entry"].get(REFUSED_KEY):
                            me["entry"][REFUSED_KEY] = dict({k: v for k, v in res.items() if k != "ok"}, refused=res.get("why"),
                                                            partner=other["entry"].get("row"))
        n_of: Dict[int, int] = {}
        for cap, cup, _res in good:
            n_of[id(cap)] = n_of.get(id(cap), 0) + 1
            n_of[id(cup)] = n_of.get(id(cup), 0) + 1
        for cap, cup, res in good:
            if n_of[id(cap)] > 1 or n_of[id(cup)] > 1:
                # NEVER a third curve between the same two chords: which two are the chord's ties is not this rule's to choose
                for me, other in ((cap, cup), (cup, cap)):
                    if me["status"] == PB.ABSTAINED:
                        me["entry"][REFUSED_KEY] = dict(refused="more_than_two_curves_between_the_chords", partner=other["entry"].get("row"))
                continue
            for w in res["write"]:
                me, other = (cap, cup) if w["which"] == "cap" else (cup, cap)
                e = me["entry"]

                def pick(keys: Sequence[str], bound: Any) -> str:
                    # the binder's own head where it is a box of this printed head, else the head's first read box
                    return str(bound) if (bound and str(bound) in keys) else sorted(keys)[0]
                start = pick(w["start_keys"], e.get("start") or (e.get("left") or {}).get("head"))
                stop = pick(w["stop_keys"], e.get("stop") or (e.get("right") or {}).get("head"))
                was = {k: e.pop(k) for k in ("why", "unbound", "kind_unread", "guessed_end", "relation") if k in e}
                e.pop(REFUSED_KEY, None)
                e.update(status=PB.WRITTEN, kind="tie", start=start, stop=stop, rule=RULE_TWO, closest=[])
                e[RUN_KEY] = dict(rule=RULE_TWO, word=WORD_TWO, candidates=["tie", "no tie"], partner=other["entry"].get("row"),
                                  partner_status=other["status"], was=dict(was, status=PB.ABSTAINED), which="upper" if w["which"] == "cap" else "lower",
                                  how=w["how"], places=w["places"], level_steps=w["level_steps"], end_ink_spaces=w["end_ink_spaces"],
                                  chords={"left": res["left"], "right": res["right"]})
