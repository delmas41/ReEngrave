"""ROADMAP 2.726 -- A CURVE IS JUDGED WITH ITS NEIGHBOURS. PATH: STAGED only (ADJUDICATE, inside the page arc pass
`ownership.adjudicate_page_arc_binding`; rule THREE's kind is settled at EVALUATE by `consequences.settle_page_arc_by_sounding`, unchanged). LEGACY is not
touched. Three rules, one switch each, all default OFF.

SEAN (2026-12-29): *"Start the builds on slurs and ledger line rules"*.

THE CAUSE (Probe DZ, ROADMAP 2.725): of 70 slurs lost with their notes right, GATHER traced a curve in 67. Each curve is then judged ALONE: the binder never asks whose
notes stand at its tips, whether a second player's curve runs beside it, or whether the second note prints a sign of its own.

RULE ONE, WHOSE NOTES (`OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES`). As a musician says it: a curve belongs to the staff whose notes stand at both its ends.
  NEVER where its own staff has notes about as near; NEVER by one end alone.
  Also never: a curve already bound on its own staff (nothing decided is overturned); two neighbouring staves that both fit; a head box near the tips on its own staff
  whose ink is not read (cannot tell whether a note stands there); two notes another curve already joins.
  The curve is then bound on that staff by the SAME binder and the same tie rule (`_page_binding`): this rule names the staff, never the notes and never the kind.
  WRITTEN GUESSED (blue): "stand at" and "about as near" are two sizes of OURS (`STAND_SPACES`, `FARTHER_SPACES`), seen on two plates only (CLAUDE.md 4.7). Read
  from ink on twelve truth pages, the curves it moves stand 0.0-1.6 spaces from the other staff's notes and 3.0 or more from their own staff's; none stands between.
  INK OR BOX: the tips -- the curve's own ink (`tip_ends`, the traced line's `core_ends` for a cut piece); the heads -- their own ink (`chord_tie_pair._PageInk`: the head
  claim's oval, 2.290, or the strokes centred in the head); the unit -- the curve's own staff space. BOX only where a head printed in one piece with the curve is cut out of
  that stroke (2.637's own rule), and for the never of a head with no ink read (a box there only makes the rule abstain).

RULE TWO, THE PAIR (`OMR_ARC_PAIR_ONE_SLUR_PER_PLAYER`). As a musician says it: where one slur runs above the staff and one below between the same two chords, each player
  has his own; both are written, the upper from top note to top note, the lower from bottom note to bottom note.
  NEVER where the outer notes on either side keep their place (that side may be a tie: his rule, a held chord is tied whole or not at all); NEVER where a tip stands nearer
  another staff's notes. Also never: an outer note whose place is not read; a second curve of the same side at the same place (cannot tell which is the pair); a curve
  already written (only a curve the binder REFUSED is written here; the one already written stays as it is).
  WRITTEN GUESSED (blue): "side by side" is a size of OURS (`PAIR_TIPS_SPACES`). INK OR BOX: the tips -- ink; the heads, their places and which stand in one column -- ink
  (`_PageInk`; the box only where a head is cut out of the curve's own stroke); the box key only NAMES the written head to EXPORT.
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Sequence

ENV_WHOSE_NOTES = "OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES"

ENV_PAIR = "OMR_ARC_PAIR_ONE_SLUR_PER_PLAYER"

_ON = ("1", "true", "yes", "on")


def whose_notes_enabled() -> bool:
    """`OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES` (ROADMAP 2.726 rule one), default OFF (allow-list)."""
    return os.environ.get(ENV_WHOSE_NOTES, "").strip().lower() in _ON


def pair_enabled() -> bool:
    """`OMR_ARC_PAIR_ONE_SLUR_PER_PLAYER` (ROADMAP 2.726 rule two), default OFF (allow-list)."""
    return os.environ.get(ENV_PAIR, "").strip().lower() in _ON


#: a note "stands at" a tip when its ink is within this many spaces of the tip's ink. OURS, two plates: the moved curves reach 1.6 at most.
STAND_SPACES = 2.0
#: the curve's own staff's notes are NOT "about as near" when they stand this many spaces farther than the other staff's. OURS, two plates: 3.0 and more.
FARTHER_SPACES = 1.5

RULE_WHOSE_NOTES = "arc_goes_to_the_staff_whose_notes_it_reaches"
WORD_WHOSE_NOTES = "slur or tie: the notes of this staff stand at both its ends"
STAFF_KEY = "staff_by_notes"


def staff_of_both_ends(own: Sequence[Dict[str, Any]], others: Dict[str, Sequence[Dict[str, Any]]], stand: float = STAND_SPACES, farther: float = FARTHER_SPACES,
                       never_own_near: bool = True, never_one_end: bool = True) -> Dict[str, Any]:
    """PURE. Rule ONE for one curve. `own`: for its left and its right tip, `{"ink": spaces to the nearest head's ink of its own staff or None, "unread": spaces to the nearest
    head BOX of that staff whose ink is not read or None, "head": the nearest printed head}`; `others`: the same two entries per neighbouring staff. Returns `{"to": staff, "reach": [..], "margin": m}` or
    `{"refused": word, ...}` (`None` word: no other staff's note stands at a tip -- the rule does not speak). `never_own_near` / `never_one_end` = False drop one never
    each (controls only: the tests show each never is what stops a real case)."""
    ends = (0, 1)
    fit, near_one, tight = [], [], []
    for staff, o in sorted(others.items()):
        at = [o[i].get("ink") is not None and float(o[i]["ink"]) <= stand for i in ends]
        if not any(at):
            continue
        one_note = o[0].get("head") is not None and o[0].get("head") == o[1].get("head")          # both tips at ONE printed note: one end's evidence, not two
        if (not all(at) or one_note) and never_one_end:
            near_one.append(staff)
            continue
        margins = []
        for i in ends:
            if not at[i]:
                continue
            mine = own[i].get("ink")
            margins.append(None if mine is None else float(mine) - float(o[i]["ink"]))
        m = min([v for v in margins if v is not None], default=None)
        rec = {"staff": staff, "reach": [None if o[i].get("ink") is None else round(float(o[i]["ink"]), 3) for i in ends], "margin": None if m is None else round(m, 3)}
        if m is not None and m < farther and never_own_near:
            tight.append(rec)
            continue
        unread = [own[i].get("unread") for i in ends if at[i]]
        if any(u is not None and float(u) - float(o[i]["ink"]) < farther for i, u in zip([i for i in ends if at[i]], unread)):
            tight.append(dict(rec, unread_head_of_its_own_staff_near=True))
            continue
        fit.append(rec)
    if len(fit) == 1:
        return {"to": fit[0]["staff"], "reach": fit[0]["reach"], "margin": fit[0]["margin"]}
    if len(fit) > 1:
        return {"refused": "two_staves_have_notes_at_both_ends", "candidates": fit}
    if tight:
        word = "a_head_of_its_own_staff_with_no_ink_read_stands_near" if tight[0].get("unread_head_of_its_own_staff_near") else "its_own_staff_has_notes_about_as_near"
        return {"refused": word, "candidates": tight}
    if near_one:
        return {"refused": "only_one_end_at_the_other_staffs_notes", "candidates": [{"staff": s} for s in near_one]}
    return {"refused": None}


def tip_to_heads(tip: Sequence[float], heads: Sequence[Dict[str, Any]], boxes: Dict[str, Sequence[float]], sp: float,
                 beside: Sequence[Dict[str, Any]] = ()) -> Dict[str, Any]:
    """How far, in the curve's own staff spaces, one ink tip stands from a staff's nearest head INK (`printed_heads`), and from its nearest head box no ink is read in.
    `beside`: the neighbouring staves' printed heads -- a box drawn on the ink of one of THOSE (its middle inside the box) is that note boxed a second time, not a note unread here."""
    from .chord_tie_pair import _dist_box
    x, y = float(tip[0]), float(tip[1])
    ink, head = min(((min(_dist_box(x, y, b) for b in h["ink"]), h["keys"]) for h in heads), default=(None, None))
    read = {k for h in heads for k in h["keys"]}
    unread = min((_dist_box(x, y, b) for k, b in boxes.items()
                  if k not in read and not any(b[0] <= h["cx"] <= b[2] and b[1] <= h["cy"] <= b[3] for h in beside)), default=None)
    return {"ink": None if ink is None else ink / sp, "unread": None if unread is None else unread / sp, "head": head}


def ink_tips(run_detail: Dict[str, Any], piece: Dict[str, Any]) -> List[List[float]]:
    """A curve's two ink ends, left then right: the run's own tips where this piece ends where the run does, else the traced line's end (`chord_tie_pair.curves`' rule)."""
    core = piece.get("core_ends") or [piece["points"][0][:2], piece["points"][-1][:2]]
    te = run_detail.get("tip_ends")
    out = []
    for k in (0, 1):
        pp, rp = piece.get("points") or [], run_detail.get("points") or []
        at_run_end = (not piece.get("trimmed")) or (pp and rp and abs(float(rp[-k][0]) - float(pp[-k][0])) < 0.5)
        t = te[k] if (te and len(te) == 2 and at_run_end) else core[k]
        out.append([float(t[0]), float(t[1])])
    return out


def blue(e: Dict[str, Any], rule: str, word: str, candidates: Sequence[str], why: str) -> None:
    """A WRITTEN run one of these rules made possible is GUESSED: the carrier EXPORT already draws blue (`export._arc_follows_guess_index`). Never over another guess."""
    if e.get("ink_judged_guessed") or e.get("kind_follows_guessed_head") or e.get("open_end_guessed") or e.get("chord_pair_tie"):
        return
    e["ink_judged_guessed"] = dict(chosen=e.get("kind"), candidates=list(candidates), word=word, rule=rule, why=why)


def finish(out: Sequence[Dict[str, Any]]) -> None:
    """The pass's last word: every WRITTEN run rule ONE moved is drawn blue, its candidates the kind here and the staff it was filed with."""
    for e in out:
        m = e.get(STAFF_KEY) or {}
        if m.get("to") and e.get("status") == "written":
            blue(e, RULE_WHOSE_NOTES, WORD_WHOSE_NOTES, [str(e.get("kind")), "%s on %s" % (e.get("kind"), m.get("was"))], "reach and margin are sizes seen on two plates only")


# ───────────────────────────── rule TWO: one slur above and one below, one per player ─────────────────────────────

#: the two curves' tips stand "side by side" within this many spaces, at each end. OURS (Probe DZ: 7 reads at 3.0, 6 at 1.6).
PAIR_TIPS_SPACES = 3.0
RULE_PAIR = "arc_pair_one_slur_per_player"
WORD_PAIR = "slur: one above and one below between the same two chords, one per player"
PAIR_KEY = "pair_slur"


def column_at(heads: Sequence[Dict[str, Any]], tip: Sequence[float]) -> List[Dict[str, Any]]:
    """The printed heads standing in one column with the head whose INK is nearest this tip: on its stem, or over / under it (their ink overlaps across). Top first."""
    from .chord_tie_pair import _dist_box
    if not heads:
        return []
    h0 = min(heads, key=lambda h: min(_dist_box(float(tip[0]), float(tip[1]), b) for b in h["ink"]))
    return sorted((h for h in heads if h is h0 or (h.get("note") and h["note"] == h0.get("note")) or (h["x0"] < h0["x1"] and h["x1"] > h0["x0"])), key=lambda h: h["cy"])


def pair_of_players(cap: Dict[str, Any], cup: Dict[str, Any], heads: Sequence[Dict[str, Any]], other_heads: Sequence[Dict[str, Any]], sp: float,
                    never_outer_kept: bool = True, never_other_staff: bool = True) -> Dict[str, Any]:
    """PURE. Rule TWO for one curve above and one below of one staff. `cap` / `cup`: `{"tips": [left, right]}` (page px, the curve's own ink); `heads`: the staff's printed
    heads (ink); `other_heads`: the neighbouring staves'. `{"upper": (head, head), "lower": (head, head), "margin": m}` or `{"refused": word}`; word None: not side by side.
    `never_*` = False drop one never each (controls only)."""
    from .chord_tie_pair import _dist_box
    apart = [abs(float(cap["tips"][i][0]) - float(cup["tips"][i][0])) / sp for i in (0, 1)]
    if max(apart) > PAIR_TIPS_SPACES or any(float(cap["tips"][i][1]) >= float(cup["tips"][i][1]) for i in (0, 1)):
        return {"refused": None}
    margin = round(PAIR_TIPS_SPACES - max(apart), 3)
    cols = []
    for i in (0, 1):
        a, b = column_at(heads, cap["tips"][i]), column_at(heads, cup["tips"][i])
        if not a or [h["keys"] for h in a] != [h["keys"] for h in b]:
            return {"refused": "the_two_curves_stand_at_different_notes", "margin": margin}
        cols.append(a)
    if [h["keys"] for h in cols[0]] == [h["keys"] for h in cols[1]]:
        return {"refused": "both_ends_at_one_chord", "margin": margin}
    if any(len(c) < 2 for c in cols):
        return {"refused": "not_two_notes_at_each_end", "margin": margin}
    outer = [(cols[0][j], cols[1][j]) for j in (0, -1)]
    if any(h.get("place") is None for pr in outer for h in pr):
        return {"refused": "an_outer_notes_place_is_not_read", "margin": margin}
    if never_outer_kept and any(a["place"] == b["place"] for a, b in outer):
        return {"refused": "an_outer_note_keeps_its_place", "margin": margin, "places": [[h["place"] for h in c] for c in cols]}
    if never_other_staff:
        near = lambda hs, t: min((min(_dist_box(float(t[0]), float(t[1]), b) for b in h["ink"]) for h in hs), default=float("inf"))          # noqa: E731
        for c in (cap, cup):
            for t in c["tips"]:
                if near(other_heads, t) < near(heads, t):
                    return {"refused": "a_tip_stands_nearer_another_staffs_note", "margin": round((near(other_heads, t) - near(heads, t)) / sp, 3)}
    return {"upper": outer[0], "lower": outer[1], "margin": margin}


def write_pairs(ev: Any, page: Any, out: List[Dict[str, Any]], items: Sequence[Any]) -> None:
    """Rule TWO over a page's binding, after every other rule: a REFUSED curve with its partner on the other side of the same two chords is written as its player's slur."""
    from . import chord_tie_pair as CTP
    from . import record as R
    ink = CTP._PageInk(ev, page, out, items)
    if not ink.notes:
        return
    cs = ink.curves()
    got: Dict[int, List[Any]] = {}
    for a in cs:
        for b in cs:
            if a["side"] != "above" or b["side"] != "below" or a["home"] != b["home"] or "written" == a["status"] == b["status"]:
                continue
            own = a["own"] | b["own"]
            hs = R.Subject.from_key(a["home"])
            others: List[Dict[str, Any]] = []
            for nb in (hs.staff - 1, hs.staff + 1):
                if nb >= 0:
                    k = R.Subject(R.Kind.STAFF, hs.page, hs.system, nb).to_key()
                    if ink.staff_of(k)["boxes"]:
                        others += ink.heads(k, own)
            v = pair_of_players(a, b, ink.heads(a["home"], own), others, a["sp"])
            if v.get("refused", "") is None:
                continue
            for c, o, side in ((a, b, "upper"), (b, a, "lower")):
                if c["status"] != "written":
                    got.setdefault(id(c["entry"]), []).append((c, o, side, v))
    for cands in got.values():
        fit = [x for x in cands if x[3].get(x[2])]
        c, o, side, v = (fit or cands)[0]
        e = c["entry"]
        if len(fit) != 1:
            e[PAIR_KEY] = {"refused": "two_curves_could_be_its_pair" if fit else v["refused"], "candidates": [x[1]["entry"].get("row") for x in (fit or cands)], "margin": v.get("margin")}
            continue
        start, stop = (CTP._pick(h["keys"], e, s) for h, s in zip(v[side], ("left", "right")))
        if any(x is not e and x.get("status") == "written" and (x.get("start"), x.get("stop")) == (start, stop) for x in out):
            e[PAIR_KEY] = {"refused": "another_curve_already_joins_those_notes", "candidates": [start, stop], "margin": v["margin"]}
            continue
        was = {k: e.pop(k) for k in ("why", "unbound", "kind_unread", "guessed_end", "relation", "start", "stop") if k in e}
        e.update(status="written", kind="slur", start=start, stop=stop, rule=RULE_PAIR, relation="different", closest=[])
        e[PAIR_KEY] = {"player": side, "partner": o["entry"].get("row"), "margin": v["margin"], "places": [h["place"] for h in v[side]], "was": was}
        blue(e, RULE_PAIR, WORD_PAIR, ["slur", "no slur"], "how close the two curves' tips must stand is a size seen on two plates only")
