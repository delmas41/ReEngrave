"""ROADMAP 2.458 -- a tremolo slash bound to the note its stem belongs to (STAGED ADJUDICATE; flag `OMR_SLASH_TREMOLO_ON_ITS_NOTE`, default ON).

The rule, the cause and the nevers are `tremolo_note`'s docstring; this module only reads the record's rows into that pure binder and files one verdict per page.
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..adjudicate import Checkable, Evidence, Mode, Ruling, decision
from .. import record as R
from ..record import Kind, Outcome, Q, Scope


def _usable(ev: Evidence, key: str) -> bool:
    """A head glyph key that no decision has refused as a notehead."""
    try:
        sub = R.Subject.from_key(key)
    except Exception:
        return False
    refused = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
    return not (refused is not None and refused.outcome is Outcome.DECIDED and refused.value is True)


@decision(
    quantity=Q.TREMOLO_BINDING,
    checkable=Checkable.MIXED,
    checked_by=(
        "a bound slash's note is a head no decision refused, on the stem the slash crosses (EXPORT writes the tremolo only on a written head and counts the rest)",
        "Sean's judged slashes: Brahms p0 `tremolo1` labels name their owning head; Litolff p2 bar truth names its slashed half notes",
    ),
    implicates=(Q.TREMOLO_BINDING, Q.CLAIMED_AREA),
    composed_from=(Q.CLAIMED_AREA, Q.PAGE_STROKE),
    scope=Kind.PAGE,
    wants=(Q.CLAIMED_AREA, Q.PAGE_STROKE, Q.GLYPH_BOX, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    subjects_from=Q.CLAIMED_AREA,
    reasons=("bound", "none_bound", "no_slash"),
    mode=Mode.ADDITIVE,
)
def adjudicate_tremolo_binding(ev: Evidence) -> Ruling:
    """ONE verdict per page, AFTER the heads are read (`Q.NOTEHEAD_IS_NOT_A_NOTEHEAD`): each stem's tremolo slashes (the 2.276 page claims, owner `tremolo`) bound BY INK to
    the head the stem touches (`tremolo_note.bind`). `value` = `{"stems": n, "bound": n}`; `detail["stems"]` one entry per stem (status, slashes, strokes, heads, head)."""
    from .. import tremolo_note as TN
    page = ev.subject
    claims = ev.rows(Q.CLAIMED_AREA, subject=page)
    slashes: List[Dict[str, Any]] = []
    heads: List[Dict[str, Any]] = []
    for r in claims:
        d = r.detail or {}
        if d.get("standing", "READ") != "READ":
            continue
        if d.get("owner") == TN.OWNER and d.get("source") == TN.SOURCE and d.get("stem") is not None and d.get("area"):
            slashes.append({"id": r.id, "stem": int(d["stem"]), "page_strokes": list(d.get("page_strokes") or ()), "area": list(d["area"])})
        elif d.get("owner") == TN.HEAD_OWNER and d.get("page_strokes") and d.get("members"):
            heads.append({"strokes": [int(o) for o in d["page_strokes"]], "members": [str(k) for k in d["members"]], "rep": d.get("rep"),
                          "box": d.get("oval")})
    if not slashes:
        return Ruling(value={"stems": 0, "bound": 0}, reason="no_slash", detail={"stems": []})
    strokes: Dict[int, Dict[str, Any]] = {}
    for r in ev.rows(Q.PAGE_STROKE, subject=page):
        d = r.detail or {}
        if d.get("ordinal") is None or not d.get("bbox_page_px"):
            continue
        strokes[int(d["ordinal"])] = {"kind": r.value, "box": [float(v) for v in d["bbox_page_px"]], "touches": d.get("touches") or ()}
    # where to look for a head's ink: a head claim's oval and its member boxes; a detector notehead box no head claim holds is a head of its own (the box is where to
    # look, the ink decides: `tremolo_note.bind`)
    gbox: Dict[str, List[float]] = {}
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=page):
        d = r.detail or {}
        b = d.get("bbox_page_px")
        if d.get("category") == "notehead" and b and len(b) == 4:
            gbox[r.subject.to_key()] = [float(v) for v in b]
    claimed = {k for h in heads for k in h["members"]}
    for h in heads:
        bs = [b for b in [h.get("box")] + [gbox.get(k) for k in h["members"]] if b]
        h["box"] = [min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)] if bs else None
    heads = [h for h in heads if h["box"]]
    for k, b in sorted(gbox.items()):
        if k not in claimed:
            heads.append({"strokes": [], "members": [k], "rep": k, "box": b})
    stems = TN.bind(slashes, strokes, heads, usable=lambda k: _usable(ev, k))
    n_bound = sum(1 for e in stems if e["status"] == TN.BOUND)
    value = {"stems": len(stems), "bound": n_bound}
    if n_bound:
        return Ruling(value=value, reason="bound", detail={"stems": stems})
    return Ruling(value=value, reason="none_bound", detail={"stems": stems})
