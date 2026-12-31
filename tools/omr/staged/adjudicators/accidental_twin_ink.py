"""ROADMAP 2.404 -- A HEAD BOX ON AN ACCIDENTAL'S OWN INK IS THE ACCIDENTAL, NEVER A NOTE (STAGED ADJUDICATE; flag `OMR_HEAD_TWIN_OF_AN_ACCIDENTAL`, built OFF, now default ON).

THE RULE, as a musician says it: a sharp, flat or natural is not also a note. Where the detector drew BOTH an accidental box and a notehead box on the very same ink,
and that ink is not one head (the box's own head-ink read says it is not one oval), the notehead box is the accidental read twice -- it is refused, BY the accidental.
NEVER: a real head beside or touching its accidental (the head's own ink reads as ONE head, and the accidental's ink stands to its left, not under the head's box),
never a box with no accidental box on its ink, never by box overlap (the two boxes' OWN INK must be one and the same, lines left out).

CAUSE (Brahms p6 sys1 staff 10 bar 108, census 2.403 bar 35, `glyph/6/1/10/1/8`): the detector boxed the sharp twice, as `accidentalSharp` (0.61) and as a head-class box
(0.52, `tall_split`), both on the same four page strokes. The sharp has no page claim at GATHER (a BOXED accidental is claimed by nobody: `page_accidental_ink` reads only
ink no accidental box holds), so the page head reader claimed two of its four strokes as a head, the stroke owner gave those two to "head", and the head box was
written as a quarter note G2. The decider that would have held it, `_on_another_marks_ink`, needs MORE THAN HALF of the box's ink decided for the accidental: only half is. LESSON: a mark the detector
boxed is still unclaimed ink at GATHER; the head decider must ask the twin box, not only the claims.
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional

from ..adjudicate import Evidence, Ruling
from .. import geometry as _geom
from .. import margins as _margins
from ..record import Kind, Q, Scope

ENV = "OMR_HEAD_TWIN_OF_AN_ACCIDENTAL"
REASON = "claimed_by:accidental"
#: the same cuts as the register's claim twin (`ink_owner.TWIN_ALL` / `TWIN_MOST`): ALL of the head box's own ink is the accidental box's, and more than half of the
#: accidental box's own ink is the head box's
ALL_MIN = 0.9
MOST_MIN = 0.5
#: the head-ink reader's refusals that say "this ink is not one oval head" (`gather.gather_head_ink` `not_one_head`); a head the reader read as one head is never refused here
#: an accidental is printed at the LEFT of the note it alters (page-facts; `page_accidental_ink.HEAD_GAP_MAX_SP` / `HEAD_DY_MAX_SP`, the same measures): a notehead box of
#: THIS bar (the cell) stands to its right within this many staff spaces, at most this far off its centre vertically. A box with no note beside it, in its bar, is
#: not an accidental's twin (Brahms p7 bar 182: a real eighth, ended by a barline, under a flat box that has no note to alter -- the first control).
HEAD_GAP_MAX_SP = 3.6
HEAD_DY_MAX_SP = 3.1


def enabled() -> bool:
    """`OMR_HEAD_TWIN_OF_AN_ACCIDENTAL` (ROADMAP 2.404), default ON (Sean 2026-12-08; unset = ON, 0/false/no/off/empty disables)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def _page_ink(ev: Evidence, subject) -> Any:
    for r in ev.rows(Q.GLYPH_STROKES, subject=subject):
        pi = (r.detail or {}).get("page_ink")
        if pi is not None:
            return pi
    return None


def _own(page_ink) -> Dict[int, int]:
    out: Dict[int, int] = {}
    for e in page_ink or ():
        if len(e) > 2 and bool(e[2]):
            continue                                   # a line (a stem, a rule) is no box's own ink
        out[int(e[0])] = out.get(int(e[0]), 0) + int(e[1])
    return out


def ink_twins(head_ink, acc_ink) -> Optional[Dict[str, float]]:
    """`{all, most}` where the head box's own ink is the accidental box's (>= `ALL_MIN`) and the accidental box's own ink is mostly the head box's (> `MOST_MIN`); else None. Pure, by ink."""
    mh, ma = _own(head_ink), _own(acc_ink)
    nh, na = sum(mh.values()), sum(ma.values())
    if nh <= 0 or na <= 0:
        return None
    all_ = sum(v for k, v in mh.items() if k in ma) / nh
    most = sum(min(v, mh.get(k, 0)) for k, v in ma.items()) / na
    if all_ < ALL_MIN or most <= MOST_MIN:
        return None
    return {"all": all_, "most": most}


def _note_beside(ev: Evidence, cell, acc_box, skip, spacing: float) -> Optional[str]:
    """The subject of a notehead box of this cell standing to the right of `acc_box` within the accidental's reach, or None. Boxes in the cell frame. Pure but for the rows."""
    ax1 = float(acc_box[1]) + float(acc_box[3])
    acy = float(acc_box[2]) + float(acc_box[4]) / 2.0
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        rv = r.value
        if r.subject in skip or not isinstance(rv, (list, tuple)) or len(rv) != 5 or not _geom.is_regular_notehead(rv[0]):
            continue
        gap = (float(rv[1]) - ax1) / spacing
        dy = abs(float(rv[2]) + float(rv[4]) / 2.0 - acy) / spacing
        if -0.5 <= gap <= HEAD_GAP_MAX_SP and dy <= HEAD_DY_MAX_SP:
            return r.subject
    return None


def refusal(ev: Evidence, box_row, spacing_canonical: float, detail: Dict[str, Any]) -> Optional[Ruling]:
    """`Ruling(True, "claimed_by:accidental")` for a regular head box that is an accidental box's twin on the same ink, whose own head-ink read is "not one head"; else None.
    Flag OFF: None, nothing read."""
    if not enabled():
        return None
    name = box_row.value[0]
    if not _geom.is_regular_notehead(name):
        return None
    if ev.rows(Q.HEAD_INK):                            # read as ONE head with its fill: a real head touching its accidental keeps its oval
        return None
    ab = ev.refusals(Q.HEAD_INK)
    if not ab or not (ab[-1].detail or {}).get("not_one_head"):
        return None
    cell = ev.subject.at(Kind.CELL)
    if cell is None:
        return None
    mine = _page_ink(ev, box_row.subject)
    if not mine:
        return None
    best = None
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        rv = r.value
        if r.subject == box_row.subject or not isinstance(rv, (list, tuple)) or len(rv) != 5 or not str(rv[0]).startswith("accidental"):
            continue
        t = ink_twins(mine, _page_ink(ev, r.subject))
        if t is not None and (best is None or t["all"] > best[0]["all"]):
            best = (t, r)
    if best is None:
        return None
    t, r = best
    if spacing_canonical <= 0:
        return None
    twins = {box_row.subject, r.subject}
    for q in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):          # a second box on the same ink is no note beside it
        if q.subject not in twins and isinstance(q.value, (list, tuple)) and len(q.value) == 5 and ink_twins(mine, _page_ink(ev, q.subject)):
            twins.add(q.subject)
    beside = _note_beside(ev, cell, r.value, twins, spacing_canonical)
    if beside is None:
        return None
    detail["accidental_twin"] = {"box": r.id, "note_beside": beside.to_key(), "class": r.value[0], "ink_all": round(t["all"], 3), "ink_most": round(t["most"], 3),
                                 "head_ink": (ab[-1].detail or {}).get("not_one_head")}
    return _margins.attach(
        Ruling(value=True, reason=REASON, used=(box_row.id, r.id, ab[-1].id), detail=detail),
        margin=t["all"] - ALL_MIN, axis="ink_twin_fraction", unit="fraction of the box's own ink the accidental box holds", band=None,
        would_choose=(True,))
