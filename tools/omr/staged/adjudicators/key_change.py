"""ROADMAP 2.380: which bars of a system change key inside the line, and the key each staff is in from there. STAGED ADJUDICATE.

THE RULE, as a musician says it: a key change is printed at one bar on every staff of the system (most staves is enough, page-facts §2).
Where most staves read their group clean, the key changes there: a staff whose own group is read clean is in ITS key from that bar
(a transposing staff reads its own count, never the system's); a staff whose group is there but not read clean is a GUESS only where its
own marks are the one count and kind the system read (only their places failed), else UNREAD; a staff that prints nothing there keeps its own key (a key holds until a printed
change: horns, trumpets, timpani, and the B clarinet on Brahms p10 print none). Where most staves SHOW a
group but too few read it clean, every staff showing one is UNREAD: the notes after it are marked, never given the old key.
NEVER: a group on fewer than half the staves is a change (a single note's accidental, a stray box).
"""
from typing import Any, Dict, List

from ..adjudicate import Checkable, Evidence, Mode, Ruling, decision
from ..record import Kind, Q

#: "most staves": more than this share of the system's staves (page-facts §2, Sean 2026-10-01 for the meter, the same sentence for the key)
MAJORITY_SHARE = 0.5


@decision(
    quantity=Q.KEY_CHANGE,
    checkable=Checkable.UNCHECKABLE,
    composed_from=(Q.KEY_CHANGE_GROUP, Q.SYSTEM_STAFF_COUNT),
    scope=Kind.SYSTEM,
    wants=(Q.KEY_CHANGE_GROUP, Q.SYSTEM_STAFF_COUNT),
    subjects_from=Q.KEY_CHANGE_GROUP,
    reasons=("read", "shown_unread", "no_staff_count", "too_few_staves"),
    mode=Mode.ADDITIVE,
)
def adjudicate_key_change(ev: Evidence) -> Ruling:
    """The key changes printed inside this system's line (ROADMAP 2.380, flag `OMR_KEY_CHANGE_MIDLINE`; rows exist only with the flag on, which is the default since 2026-12-02).

    Value: `{"changes": [{cell, x, established, cautionary, staves: {staff: {state, fifths, candidates}}}]}` where state is `read`
    (DECIDED for that staff), `guessed` (written blue), `unread` (marked red) or `none_printed`."""
    rows = ev.rows(Q.KEY_CHANGE_GROUP)
    counts = ev.rows(Q.SYSTEM_STAFF_COUNT)
    if not counts:
        return Ruling.abstain("no_staff_count")
    n_staves = int(counts[0].value)
    by_cell: Dict[int, List[Any]] = {}
    for r in rows:
        by_cell.setdefault(int((r.detail or {})["cell"]), []).append(r)
    changes, used, below = [], [], []
    for cell, rs in sorted(by_cell.items()):
        clean = [r for r in rs if (r.detail or {}).get("clean")]
        shown = {int((r.detail or {})["staff"]) for r in rs}
        if len(shown) <= MAJORITY_SHARE * n_staves or not clean:
            # fewer than most staves show a group, or not one staff reads one: no change is printed here that we can stand on (a chord's
            # accidentals before its notes on many staves is not a key) -- nothing is marked
            below.append({"cell": cell, "shown": len(shown), "clean": len(clean)})
            continue
        # most staves show it (the change is printed at this bar), and most of THOSE read it clean (horns, trumpets and timpani print no
        # key, so the staves that print it are the ones that can read it)
        established = len(clean) > MAJORITY_SHARE * len(shown)
        read_counts = sorted({int((r.detail or {})["fifths"]) for r in clean})
        xs = sorted(float(r.value[0]) for r in rs)
        # a change at a line's end, after which no note stands on any staff showing it, governs no bar of this line
        cautionary = all((r.detail or {}).get("first_note_x") is None for r in rs)
        staves: Dict[str, Dict[str, Any]] = {}
        for r in rs:
            d = r.detail or {}
            st = int(d["staff"])
            if d.get("clean") and established:
                staves[str(st)] = {"state": "read", "fifths": int(d["fifths"]), "candidates": [int(d["fifths"])], "row": r.id}
            elif established and len(read_counts) == 1 and d.get("fifths") is not None and int(d["fifths"]) == read_counts[0]:
                # its own marks are the system's count and kind, only their places were not read: a GUESS (a transposing staff prints
                # its own count, so the system's count is never handed to a staff whose own marks say otherwise)
                staves[str(st)] = {"state": "guessed", "fifths": read_counts[0], "candidates": read_counts, "row": r.id,
                                   "why_not_read": d.get("why")}
            else:
                staves[str(st)] = {"state": "unread", "fifths": None, "candidates": read_counts, "row": r.id, "why_not_read": d.get("why")}
            used.append(r.id)
        for st in range(n_staves):
            if str(st) not in staves:
                staves[str(st)] = {"state": "none_printed", "fifths": None, "candidates": read_counts}
        changes.append({"cell": cell, "x": xs[len(xs) // 2], "established": established, "cautionary": cautionary,
                        "shown": len(shown), "clean": len(clean), "n_staves": n_staves, "staves": staves})
    if not changes:
        return Ruling.abstain("too_few_staves", n_staves=n_staves, cells=below)
    if any(c["established"] for c in changes):
        return Ruling(value={"changes": changes}, reason="read", used=tuple(used), detail={"n_staves": n_staves, "below_majority": below})
    return Ruling(value={"changes": changes}, reason="shown_unread", used=tuple(used), detail={"n_staves": n_staves, "below_majority": below})
