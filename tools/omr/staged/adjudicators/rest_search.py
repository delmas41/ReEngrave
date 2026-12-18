"""Empty-bar whole-rest search — ROADMAP 2.52.

CLAUDE.md §10's padded-measure-cell lesson and the whole-rest convention
(§10: *"A whole rest means the BAR whatever the meter"*) both start from a
rest the detector BOXED. `size_measure_rest` (EVALUATE) sizes a lone
`restWhole` glyph to the bar's length; `adjudicate_notehead_is_a_whole_rest`
(ADJUDICATE) catches one the detector mis-called a notehead. Neither can
see a bar the detector drew NO box in at all — "a box it never drew has no
subject" (CLAUDE.md §9) — and the unboxed-ink lane found exactly that
population on Litolff p3 (`benchmarks/omr-ink-gather-2026-09/FINDINGS.md`
§14).

Sean / `docs/DECISIONS.md` 2026-10-01: *"If a bar has no notes it should
expect to find a whole note rest and look in the middle of the bar first.
If it finds it then the bar is complete."* And the 2026-10-01 companion
line, *"Leave the whole rest alone"*: this lane only FINDS a rest in a bar
that has nothing else in it; it never removes a note, a rest, or any other
reading because a whole rest was found nearby, and it never fires on a bar
that already has a kept notehead or rest.

## Stage

ADJUDICATE: the answer FOLLOWS from `Q.EMPTY_BAR_REST_SEARCH`, a GATHER row
(`gather.gather_empty_bar_rest_search`) that already ran the shape-and-
position test over the cell's own connected components, locally, in the
cell's own canonical frame. This decision adds no geometry of its own — it
only reads that row and turns a match into "this bar is a whole-bar rest"
and a miss into an ABSTENTION, never a `False` that would claim the bar is
empty (CLAUDE.md §2 rule 8: a fallback never converts "cannot tell" into an
answer — "not found" is not evidence the bar has nothing in it, only that
this search did not find the one shape it was looking for).

⚠️ ADDITIVE, NEVER A GATE, same posture as `adjudicate_unread_mark`: this
decision does not touch any note or rest another decision placed (it only
ever runs on a cell GATHER already confirmed holds no notehead/rest box),
and it manufactures no `Q.REST` or `Q.DURATION` row itself — EVALUATE/EXPORT
wiring that bar's duration from this verdict is explicitly OUT of scope for
this GATHER+ADJUDICATE-only lane (Sean, 2026-09-30: *"I want all our tests
for now to just be the first 2 stages"*).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ..adjudicate import Evidence, Mode, Ruling, decision
from ..record import Kind, Q, Scope, Subject


# ── ROADMAP 2.600: the other player's whole rest, hanging from a lower line ──────────────────────────────────────────────
#
# Flag `OMR_OTHER_PLAYERS_WHOLE_REST`, default ON since 2026-12-18 (deny-list: only 0/false/no/off turns it off). STAGED ADJUDICATE (this
# decision) + EXPORT (`export._place_found_whole_rests`).
# THE RULE, as a musician says it: a whole rest is a filled block hanging BELOW a staff line. In a bar where one player of a
# pair plays and the other rests, the resting player's whole rest is printed lower -- hanging from the middle line, the
# second line or the bottom line -- out of the way of the notes above it (Sean 2026-12-15, 2.531: *"If the rectangle is above
# a line, it's a half. If it's below a line, then it's a whole."*; 2.531: in a two-voice bar a rest moves to another line and
# keeps its kind). It is still that player's whole rest.
# NEVER: a block that sits ON a line (a half rest); a hollow block (a half or whole note); a block narrower than a whole rest
# (a black notehead); a block any other stroke touches (a rest stands free, 2.567: a stem's end, a flag, a dynamic); a block a
# head or rest box already reads (that reader speaks for it: 2.384's head-boxed whole rest, the detector's restWhole); ink a
# page claim names (a word, a dynamic, an arc).
# CAUSE (2.600 trace, Litolff pp 4-9): the whole-rest search (`gather.gather_empty_bar_rest_search`) looks only under the 4th
# line (the one-voice place), and the detector drew no box on 18 of the 19 lost ones; the 49 kept ones are the same block
# with a detector `restWhole` box (or a notehead box 2.384 reads). Read here from the PAGE STROKE (one stroke, its two edges
# against its own staff's lines at its own x: `rhythm.rest_line_and_side`), never from a box.
# Sizes in the stroke's own local staff space. The width floor is the search's own (`gather.WHOLE_REST_SEARCH_MIN_WIDTH_SP`,
# Sean's judged whole rests 1.33-1.56 sp); the fill floor is OURS, measured on Litolff pp 2-10: the hanging blocks Sean's bars
# call whole rests fill 0.82-0.98 of their box, the hollow heads that hang the same way 0.28-0.52.
OTHER_PLAYERS_WHOLE_REST_ENV = "OMR_OTHER_PLAYERS_WHOLE_REST"
OTHER_PLAYERS_WHOLE_REST_REASON = "other_players_whole_rest_hangs_from_a_lower_line"
#: the lines (in half-steps from the TOP line) a displaced lower-voice whole rest hangs from: the middle, the 2nd and the bottom line
LOWER_HANG_LINE_STEPS = (4, 6, 8)
#: a filled block, not a hollow head (OURS, measured: see above)
WHOLE_REST_BLOCK_MIN_FILL = 0.8
#: detector classes whose box on the block means another reader already reads that ink
_READER_BOX_PREFIXES = ("notehead", "rest")


def other_players_whole_rest_enabled() -> bool:
    """`OMR_OTHER_PLAYERS_WHOLE_REST`, **default ON since 2026-12-18** (ROADMAP 2.600; deny-list: only 0, false, no or off turns it off)."""
    return os.environ.get(OTHER_PLAYERS_WHOLE_REST_ENV, "1").strip().lower() not in ("", "0", "false", "no", "off")


_PAGE_MEMO: Dict[str, Any] = {"log": None, "pages": {}}


def _page_blocks(ev: Evidence, page: int) -> Dict[str, Any]:
    """The page's free-standing filled `blob` strokes and the stroke ordinals a page claim names, once per log and page. GATHER rows only (no
    verdict is read, so nothing here can go stale while ADJUDICATE runs)."""
    if _PAGE_MEMO["log"] is not ev.log:
        _PAGE_MEMO["log"], _PAGE_MEMO["pages"] = ev.log, {}
    memo = _PAGE_MEMO["pages"]
    if page in memo:
        return memo[page]
    from ..adjudicate import Evidence as _Ev, REGISTRY
    psub = Subject(Kind.PAGE, page=page)
    pev = _Ev(ev.log, psub, REGISTRY[Q.EMPTY_BAR_WHOLE_REST])      # the page's own Evidence: its rows never enter a bar verdict's basis
    claimed = set()
    for r in pev.rows(Q.CLAIMED_AREA, scope=Scope.SELF_AND_DESCENDANTS, subject=psub):
        for o in (r.detail or {}).get("page_strokes") or ():
            try:
                claimed.add(int(o[0] if isinstance(o, (list, tuple)) else o))
            except (TypeError, ValueError):
                continue
    blocks = []
    for r in pev.rows(Q.PAGE_STROKE, subject=psub):
        d = r.detail or {}
        if str(r.value) != "blob" or d.get("touches") or d.get("ordinal") is None:
            continue
        if not d.get("stroke_box") or not d.get("staff") or not d.get("ends") or not d.get("end_steps_from_top"):
            continue
        blocks.append((r, d))
    memo[page] = {"blocks": blocks, "claimed": claimed}
    return memo[page]


def other_players_whole_rest(stroke: Dict[str, Any]) -> Dict[str, Any]:
    """Pure. Does this page stroke (a `Q.PAGE_STROKE` detail: page px, `ends`, `end_steps_from_top`, local staff space) read, by its own
    ink, as a whole rest hanging from the middle line or a lower one? Returns the 2.531 line-and-side measure plus `ok` and `why`."""
    import types
    from . import rhythm as _rh
    from .. import gather as _g
    try:
        view = types.SimpleNamespace(space_px=float(stroke["staff_space_local_px"]), ends=list(stroke["ends"]),
                                     end_steps=list(stroke["end_steps_from_top"]), box=list(stroke["stroke_box"]))
    except (KeyError, TypeError, ValueError):
        return {"ok": False, "why": "no_local_steps"}
    m = _rh.rest_line_and_side(view)
    fill = stroke.get("fill")
    m["fill"] = fill
    if m.get("side") != "hangs":
        m["ok"], m["why"] = False, "not_hanging_below_a_line"
    elif m.get("line_step") not in LOWER_HANG_LINE_STEPS:
        m["ok"], m["why"] = False, "not_a_lower_line"
    elif (m.get("w_sp") or 0.0) < _g.WHOLE_REST_SEARCH_MIN_WIDTH_SP:
        m["ok"], m["why"] = False, "narrower_than_a_whole_rest"
    elif fill is None or float(fill) < WHOLE_REST_BLOCK_MIN_FILL:
        m["ok"], m["why"] = False, "not_filled"
    else:
        m["ok"], m["why"] = True, "hangs_from_a_lower_line"
    return m


def _inside(box: Sequence[float], x: float, y: float) -> bool:
    return float(box[0]) <= x <= float(box[2]) and float(box[1]) <= y <= float(box[3])


def _other_players_whole_rest(ev: Evidence, search_detail: Dict[str, Any]) -> Optional[Ruling]:
    """ROADMAP 2.600: the one free-standing filled block in this bar that hangs from a lower line and no head or rest box reads, as a DECIDED
    whole rest (detail: its page box, its canonical box, the line it hangs from). None = nothing found (the search's own abstention stands)."""
    cell = ev.subject
    cbr = ev.rows(Q.CELL_BOX)
    if not cbr or not isinstance(cbr[-1].value, (list, tuple)) or len(cbr[-1].value) != 4:
        return None
    cb = [float(v) for v in cbr[-1].value]
    width_px = search_detail.get("bar_width_px")
    if not width_px or cb[2] <= cb[0]:
        return None
    up = float(width_px) / (cb[2] - cb[0])
    pb = _page_blocks(ev, int(cell.page))
    reader_boxes = []
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        v = r.value
        b = (r.detail or {}).get("bbox_page_px")
        if isinstance(v, (list, tuple)) and v and b and len(b) == 4 and str(v[0]).lower().startswith(_READER_BOX_PREFIXES):
            reader_boxes.append(b)
    found: List[Tuple[Any, Dict[str, Any], Dict[str, Any]]] = []
    for r, d in pb["blocks"]:
        if list(d["staff"]) != [cell.system, cell.staff]:
            continue
        x, y, w, h = (float(v) for v in d["stroke_box"][:4])
        cx, cy = x + w / 2.0, y + h / 2.0
        if not (cb[0] <= cx <= cb[2]):
            continue
        if int(d["ordinal"]) in pb["claimed"] or any(_inside(b, cx, cy) for b in reader_boxes):
            continue
        m = other_players_whole_rest(d)
        if m.get("ok"):
            found.append((r, d, m))
    if len(found) != 1:
        return None         # none, or two blocks: not this rule's to choose between
    r, d, m = found[0]
    x, y, w, h = (float(v) for v in d["stroke_box"][:4])
    page_box = [x, y, x + w, y + h]
    canon = [int(round((x - cb[0]) * up)), int(round((y - cb[1]) * up)), int(round((x + w - cb[0]) * up)), int(round((y + h - cb[1]) * up))]
    detail = {"bbox_page_px": page_box, "ink_bbox_canonical": canon, "page_stroke": int(d["ordinal"]), "line_and_side": m,
              "witness": "lower_line", "other_players": True}
    return Ruling(value=True, reason=OTHER_PLAYERS_WHOLE_REST_REASON, used=(r.id,) + ((cbr[-1].id,)), detail=detail)


@decision(
    quantity=Q.EMPTY_BAR_WHOLE_REST,
    scope=Kind.CELL,
    # ROADMAP 2.600 (OMR_OTHER_PLAYERS_WHOLE_REST, read only while it is ON): the page strokes, the page claims, the bar's boxes and its box
    wants=(Q.EMPTY_BAR_REST_SEARCH, Q.PAGE_STROKE, Q.CLAIMED_AREA, Q.GLYPH_BOX, Q.CELL_BOX),
    subjects_from=Q.EMPTY_BAR_REST_SEARCH,
    reasons=("whole_rest_found_by_search", "not_found_by_search", OTHER_PLAYERS_WHOLE_REST_REASON,
            "no_mask", "no_staff_geometry"),
    mode=Mode.ADDITIVE,
    composed_from=(Q.EMPTY_BAR_REST_SEARCH,),
)
def adjudicate_empty_bar_whole_rest(ev: Evidence) -> Ruling:
    """Did GATHER's own search find a whole rest hanging in this boxless
    bar?

    `True` ("whole_rest_found_by_search") only where the GATHER row itself
    says `found=True` — a filled, whole-rest-shaped, whole-rest-positioned
    piece of ink, measured against this cell's own LOCAL staff lines, that
    is neither a crop artefact nor a half rest one line away (both already
    ruled out at GATHER). Every other case — the row says `found=False`, or
    GATHER could not even test (no mask, no staff geometry) — ABSTAINS: the
    bar stays unread and counted, never defaulted to "no rest here either"
    (rule 8).
    """
    rows = ev.rows(Q.EMPTY_BAR_REST_SEARCH)
    if rows:
        row = rows[-1]
        detail = row.detail or {}
        if bool(row.value):
            return Ruling(value=True, reason="whole_rest_found_by_search",
                          used=(row.id,), detail=dict(detail))
        # `found=False` -- GATHER looked and the test did not match. This is
        # NOT evidence the bar has nothing in it (rule 8): abstain, counted,
        # never a `False` verdict that would claim the opposite.
        if other_players_whole_rest_enabled():
            got = _other_players_whole_rest(ev, detail)      # ROADMAP 2.600: a whole rest hanging from a lower line, read from its own ink
            if got is not None:
                return got
        return Ruling.abstain("not_found_by_search")

    refusals = ev.refusals(Q.EMPTY_BAR_REST_SEARCH)
    if refusals:
        reason = refusals[-1].reason
        if reason == "no_mask":
            return Ruling.abstain("no_mask")
        return Ruling.abstain("no_staff_geometry")
    return Ruling.abstain("no_mask")
