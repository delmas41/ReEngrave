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
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Sequence

ENV_WHOSE_NOTES = "OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES"

_ON = ("1", "true", "yes", "on")


def whose_notes_enabled() -> bool:
    """`OMR_ARC_GOES_TO_THE_STAFF_WHOSE_NOTES_IT_REACHES` (ROADMAP 2.726 rule one), default OFF (allow-list)."""
    return os.environ.get(ENV_WHOSE_NOTES, "").strip().lower() in _ON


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
