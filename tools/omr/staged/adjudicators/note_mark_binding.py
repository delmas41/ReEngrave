"""ROADMAP 2.719 -- each staccato, accent and trill given its one note (STAGED ADJUDICATE; switch `OMR_NOTE_MARKS_BY_INK`, default ON).

The rule and its nevers are `note_mark_binding`'s docstring; this module reads the record's rows into that pure binder and files one verdict per page. The places are ink
(`Q.NOTE_MARK`, filed by `note_mark_ink`): the mark's outline, each near note's heads and stems. What is decided here: a head another decision refused is no note, so a
mark is never given to one, and it never goes to ANOTHER note only because its own was refused (coordinator, 2026-12-29; Brahms p5 bar 89, the violas' wedge went to the
second violins). The mark's place is measured on every head seen; the chord it stands at keeps it if any head of that chord stands, else it is unread at that spot.
"""
from __future__ import annotations

from typing import Any, Dict, List

from ..adjudicate import Checkable, Evidence, Mode, Ruling, decision
from .. import note_mark_binding as NB
from .. import record as R
from ..record import Kind, Outcome, Q

BOUND, NO_NOTE, SECOND, REFUSED = "bound", "no_note", "second_mark_on_its_note", "its_note_was_refused"


def _refused_head(ev: Evidence, key: str) -> bool:
    try:
        sub = R.Subject.from_key(key)
    except Exception:
        return True
    v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=sub)
    return v is not None and v.outcome is Outcome.DECIDED and v.value is True


def standing_heads(column: Dict[str, Any], refused: Any) -> List[Dict[str, Any]]:
    """The column's heads less every one `refused(key)` names. Pure."""
    out = []
    for h in column["heads"]:
        m = [k for k in h["members"] if not refused(k)]
        if m:
            out.append(dict(h, members=m))
    return out


def bind_page(rows: List[Dict[str, Any]], columns: Dict[str, Any], sp: float, refused: Any) -> List[Dict[str, Any]]:
    """`rows`: the page's marks (`{mark, row, kind, detail}`), surest first. One entry per mark: its note's glyph keys, nearest the mark first. Pure."""
    cols = {int(i): NB.column(c["heads"], c) for i, c in columns.items() if c["heads"]}
    nums = sorted(cols)
    ev = [cols[i] for i in nums]
    marks = []
    for r in rows:
        d = r["detail"]
        b = [float(v) for v in d["bbox_page_px"]]
        marks.append(dict(kind=r["kind"], b=b, cx=(b[0] + b[2]) / 2, cy=(b[1] + b[3]) / 2, point=d.get("point")))
    out = []
    for r, a in zip(rows, NB.bind(marks, ev, sp)):
        d = r["detail"]
        e: Dict[str, Any] = dict(mark=d["mark"], row=r["row"], kind=r["kind"], status=NO_NOTE, heads=[], guessed=d.get("standing") == "GUESSED",
                                 candidates=list(d.get("candidates") or ()), box=d["bbox_page_px"], sure=d.get("sure"))
        if d.get("nearest_false"):                       # how near the best false one of its kind came: kept beside the mark's own fit
            e.update(nearest_false=d["nearest_false"], fit=d.get("s"))
        if a["note"] is not None:
            c = ev[a["note"]]
            order = sorted(standing_heads(c, refused), key=lambda h: h["box"][1], reverse=not a["over"])
            e.update(status=REFUSED if not order else SECOND if a.get("second") else BOUND, heads=[k for h in order for k in h["members"]], zone=a["zone"], gap=a["gap"],
                     side=a["side"], over=a["over"], note=nums[a["note"]], stands_at=[k for h in c["heads"] for k in h["members"]] if not order else [], others=[[nums[i], c_] for i, c_ in a["others"]])
            # about as near to another note, one with a head that stands and no accent of its own: written, and blue
            if a.get("either_or") is not None and standing_heads(ev[a["either_or"]], refused):
                e.update(guessed=True, either_or=nums[a["either_or"]])
        out.append(e)
    return out


@decision(
    quantity=Q.NOTE_MARK_BINDING,
    checkable=Checkable.MIXED,
    checked_by=(
        "a bound mark's note is a head no decision refused (EXPORT writes the mark only on a written head; a mark whose note it did not write gets a red word)",
        "Sean's bar truth names the note every staccato, accent and trill of 13 pages stands on",
    ),
    implicates=(Q.NOTE_MARK_BINDING, Q.NOTE_MARK),
    composed_from=(Q.NOTE_MARK,),
    scope=Kind.PAGE,
    wants=(Q.NOTE_MARK, Q.NOTEHEAD_IS_NOT_A_NOTEHEAD),
    subjects_from=Q.NOTE_MARK,
    reasons=("bound", "none_bound", "no_mark"),
    mode=Mode.ADDITIVE,
)
def adjudicate_note_mark_binding(ev: Evidence) -> Ruling:
    """ONE verdict per page, AFTER the heads and stems are read: each staccato, wedge, accent and trill read from its own ink (`Q.NOTE_MARK`) given to its one note, or to none.
    CONVENTION: Sean 2026-12-22 "Stacato and accents need to be attached to a specific note. It doesn't matter what pitch they are or how many heads are on the stem."; an
    accent is only ever for one note, above or below. The distances are ours (`note_mark_binding`). FALSIFIED BY a mark written on a note he says it is not on."""
    rows = ev.rows(Q.NOTE_MARK, subject=ev.subject)
    census = next((r for r in rows if r.value == "census"), None)
    marks = [dict(row=r.id, kind=str(r.value), detail=r.detail or {}) for r in rows if (r.detail or {}).get("standing") in ("READ", "GUESSED")]
    if census is None or not marks:
        return Ruling(value={"marks": 0, "bound": 0}, reason="no_mark", detail={"marks": []})
    marks.sort(key=lambda r: r["detail"]["mark"])
    d = census.detail or {}
    memo: Dict[str, bool] = {}

    def refused(k: str) -> bool:
        if k not in memo:
            memo[k] = _refused_head(ev, k)
        return memo[k]
    out = bind_page(marks, d.get("columns") or {}, float(d["space_page_px"]), refused)
    n = sum(1 for e in out if e["status"] == BOUND)
    used = tuple([census.id] + [r["row"] for r in marks])
    if not n:
        return Ruling(value={"marks": len(out), "bound": 0}, used=used, reason="none_bound", detail={"marks": out})
    return Ruling(value={"marks": len(out), "bound": n}, used=used, reason="bound", detail={"marks": out})
