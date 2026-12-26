"""ROADMAP 2.621 -- AN ARC WE SEE IS DRAWN EVEN WHERE WE CANNOT JOIN IT TO ITS NOTES: one blue curve, its kind left open. PATH: STAGED, EXPORT only.
PURE helpers (numpy only, no pipeline import); the one caller is `export._draw_seen_not_joined`, run by `export._pair_arcs` after every part's arcs are
paired. Switch `OMR_ARC_SEEN_NOT_JOINED_DRAWN`, default ON (deny-list: 0/empty/false/no/off turns it off; Sean 2026-12-22, "Yes turn it on"); set to 0, the file is byte for byte what it was before 2.621.

THE CAUSE (ROADMAP 2.620 / 2.621 round 1, `benchmarks/loss-ledger-2601-2026-12/FINDINGS.md`): an arc line the page reader traced, but the binder could not
join to its two notes (an end refused, an end on a note not written, a kind the writer refused), leaves NOTHING in the file -- at most red words on one note.
Sean 2026-12-22: *"slurs and arcs that we see but can't connect to notes should be blue. It is much easier to connect a visible tie to a correct note - it is
much harder to add an arc that isn't there"*; shown round 1's dry run (67 curves on nine pages, three of them not arcs): *"Build it anyway"*.

THE RULE, as a musician says it (round 1's wording, ours; the numbers stand beside it, never in it):
  An arc line the page reader traced, whose ink ends up in no arc of our file, is drawn ONCE as a BLUE dashed curve with its kind left open (tie or slur),
  from the written note nearest one end of its own line to the written note nearest the other -- measured from the line's own tip to the notes' own ink
  (the head's claimed strokes and the stem standing on them), on the line's own staff only. An end the binder DID join to a written note keeps that note.
  NEVER:
  * a plain tie or slur, and never anything that changes a note, its voice, its chord, its length or its accidental (EXPORT adds a curve and words only);
  * where both ends come out at ONE note of our file -- not drawn, today's red words stay, counted (`BOTH_ENDS_AT_ONE_NOTE`; again ours: the arc's
    other note is not in our file, or the end rule chose the one note twice);
  * where our file writes no note of the line's own staff for an end to come out at -- not drawn, counted (`AN_END_WITH_NO_WRITTEN_NOTE`; the page
    prints the note: it is OUR file that lacks it -- the staff unwritten, or the head boxed there not written); never to another staff, never to a
    bar's last note for want of a better one (there is no fallback);
  * a second curve where the file already has a curve FROM THAT FIRST NOTE TO THAT SECOND NOTE (`THE_FILE_HAS_A_CURVE_ON_THESE_TWO_NOTES`). THIS GUARD IS BY
    NOTES, NOT BY INK, and knowingly so: the arcs the older path draws from a detector's arc box keep no traced line in the record, so their ink cannot be
    compared with this line's (round 1: "two traced lines sharing their own points" caught only 7 second traces). It also holds back some real second
    arcs on the same two notes (a slur over its tie); Sean accepted that cost (2026-12-22);
  * a line that lies on a line already drawn -- half or more of the shorter line's own points on the other (`SAME_INK_SHARE`): a second trace of one
    printed arc (`SECOND_TRACE_OF_A_DRAWN_ARC`, `SECOND_TRACE_OF_A_CURVE_DRAWN_HERE`); BY INK (the two lines' own points);
  * a line at least half of whose points lie on ink a word or a hairpin has claimed (`CLAIMED_SHARE`; "cresc.") -- `NOT_AN_ARC_CLAIMED_BY`.
  Every line not drawn is counted by its reason in the export's `arcs_not_written` (`seen_line_not_drawn:<reason>`); nothing in hand is dropped unseen.

KNOWN AND ACCEPTED (Sean, 2026-12-22): about 3 in 67 drawn curves are not arcs (a hairpin's side, two lines along beamed heads) -- nothing the record holds
tells them from arcs by ink (round 1); the guard by notes holds back some real second arcs. No cut-off is invented to hide either.

INK OR BOX, per value (round 1's measures, kept):
  * the line and its tips: INK -- the traced line's own points (`Q.PAGE_ARC` `points`, cut to the run's piece `x_range`) and its tip (`tip_ends`, 2.608's
    walked tip, where GATHER filed it; else `core_ends`, where the tracker's columns stop);
  * a note's place to measure to: the EXTENT of the note's own claimed ink -- the head's page strokes (`Q.GLYPH_STROKES` `page_ink`) and each vertical stroke
    touching them at least `STEM_MIN_SPACES` long (its stem), each stroke's own extent (`Q.PAGE_STROKE` `bbox_page_px`: the rectangle round ONE ink stroke,
    not the detector's box). Never the head's detector box;
  * the second-trace test: INK (the two lines' own points);
  * the word / hairpin test: the claimed strokes' own extents (a word's page strokes); a word claimed only as an area (no strokes filed) by that AREA'S box
    -- the one place a box decides here, counted apart (`word_area`);
  * the guard by notes: the FILE's notes and their arcs (slur numbers, tie flags) -- neither ink nor box.
"""
from __future__ import annotations

import math
import os
from typing import Any, Callable, Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np

ENV = "OMR_ARC_SEEN_NOT_JOINED_DRAWN"

#: the blue words at the curve's first note (a musician's words: the arc is seen, its ends are not joined to notes we are sure of; tie or slur is open)
WORD = "arc: ends not joined"
#: the rule's name in the `reengrave:guessed` record the words carry
RULE = "arc_seen_not_joined"

#: a vertical stroke touching the head's ink at least this long (spaces) is the note's stem (round 1's dry run)
STEM_MIN_SPACES = 1.5
#: two lines are one printed arc where half or more of the shorter line's own points lie on the other (round 1)
SAME_INK_SHARE = 0.5
#: a line half or more of whose points lie on a word's or a hairpin's claimed ink is not an arc (round 1: "cresc." 10 of 14 points)
CLAIMED_SHARE = 0.5
#: a line of another staff is compared for a second trace only within this many spaces of this line (round 1)
OTHER_STAFF_SPACES = 6.0
#: the claim owners whose ink is "not an arc"
CLAIM_OWNERS = ("word", "hairpin")

# the reasons a traced line is not drawn (counted, never silent)
NOT_AN_ARC_CLAIMED_BY = "not_an_arc_ink_claimed_by_"           # + owner
SECOND_TRACE_OF_A_DRAWN_ARC = "second_trace_of_a_drawn_arc"
SECOND_TRACE_OF_A_CURVE_DRAWN_HERE = "second_trace_of_a_curve_drawn_here"
#: our fault, not the page's: our file writes no note of the line's staff to measure that end to (the staff unwritten, the boxed head there not written)
AN_END_WITH_NO_WRITTEN_NOTE = "our_file_has_no_note_of_the_arcs_staff_at_an_end"
#: our fault: both ends come out at ONE note of our file -- the arc's other note is not in our file, or the end rule chose one note twice
BOTH_ENDS_AT_ONE_NOTE = "both_ends_came_out_at_one_note_of_ours"
THE_FILE_HAS_A_CURVE_ON_THESE_TWO_NOTES = "our_file_already_has_a_curve_joining_these_two_notes"
#: the writer's own refusals (MusicXML pairs a slur within one part's one voice)
NO_PART_HOLDS_BOTH_NOTES = "our_file_has_the_two_notes_in_two_parts"
ENDS_IN_TWO_VOICES = "our_file_has_the_two_notes_in_two_voices"
HEAD_X_UNKNOWN = "head_x_unknown"
UNISON_SAME_PITCH = "unison_head_same_pitch"
PAST_THE_SLUR_NUMBER_CEILING = "past_the_slur_number_ceiling"
COUNT_PREFIX = "seen_line_not_drawn:"


def enabled() -> bool:
    """`OMR_ARC_SEEN_NOT_JOINED_DRAWN` (ROADMAP 2.621), default ON: 0/empty/false/no/off disables (deny-list)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


# ───────────────────────────── the record's ink, read once ─────────────────────────────

def _page_of(subject: Any) -> Optional[int]:
    q = str(subject).split("/")
    return int(q[1]) if len(q) > 1 and q[1].lstrip("-").isdigit() else None


def staff_of_glyph(glyph: str) -> Optional[Tuple[int, int, int]]:
    q = str(glyph).split("/")
    try:
        return int(q[1]), int(q[2]), int(q[3])
    except (IndexError, ValueError):
        return None


def ink_index(observations: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    """The record's page ink this rule reads, from its observations (read once per record by the caller):
    `lines` {page_arc row: detail} (value `run`); `heads` {glyph: [page stroke ordinal]}; `strokes` {page: {ordinal: {kind, box, L, touches}}};
    `claims` {page: [{owner, boxes, area, text}]} for words and hairpins."""
    lines: Dict[str, Dict[str, Any]] = {}
    heads: Dict[str, List[int]] = {}
    strokes: Dict[Optional[int], Dict[int, Dict[str, Any]]] = {}
    raw_claims: List[Tuple[Optional[int], Dict[str, Any], Any]] = []
    for o in observations:
        q = o.get("quantity")
        if q == "page_arc" and o.get("value") == "run":
            lines[str(o["id"])] = o.get("detail") or {}
        elif q == "glyph_strokes":
            heads[str(o["subject"])] = [int(p[0]) for p in ((o.get("detail") or {}).get("page_ink") or ()) if int(p[0]) >= 0]
        elif q == "page_stroke":
            d = o.get("detail") or {}
            strokes.setdefault(_page_of(o["subject"]), {})[int(d["ordinal"])] = dict(
                kind=o.get("value"), box=[float(v) for v in d["bbox_page_px"]], L=float(d.get("length_spaces") or 0.0),
                touches=[int(t[0]) for t in d.get("touches") or ()])
        elif q == "claimed_area":
            d = o.get("detail") or {}
            if d.get("owner") in CLAIM_OWNERS:
                raw_claims.append((_page_of(o["subject"]), d, o.get("value")))
    claims: Dict[Optional[int], List[Dict[str, Any]]] = {}
    for p, d, value in raw_claims:
        own = d.get("own_ink") if isinstance(d.get("own_ink"), dict) else {}
        st = d.get("page_strokes") or own.get("page_strokes") or ()
        boxes = [strokes.get(p, {})[int(s)]["box"] for s in st if int(s) in strokes.get(p, {})]
        area = [float(v) for v in value] if (not st and d.get("owner") == "word" and d.get("unit") == "area" and value) else None
        claims.setdefault(p, []).append(dict(owner=str(d.get("owner")), boxes=boxes, area=area, text=d.get("text")))
    return dict(lines=lines, heads=heads, strokes=strokes, claims=claims)


def line_ink(index: Dict[str, Any], run: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """A run's own ink: its line's points cut to the run's piece, its two tips (2.608's `tip_ends` where GATHER filed them, else `core_ends`; a tip
    outside the piece is the piece's own end point), the page space and the line's thickness. None where the record holds no points for it."""
    d = index["lines"].get(str(run.get("row")))
    if d is None:
        return None
    pts = np.array(d.get("points") or [], float)
    if not len(pts):
        return None
    xr = run.get("x_range")
    if xr:
        pts = pts[(pts[:, 0] >= float(xr[0]) - 1) & (pts[:, 0] <= float(xr[1]) + 1)]
        if not len(pts):
            return None
    tips = d.get("tip_ends") or d.get("core_ends") or [pts[0].tolist(), pts[-1].tolist()]
    tips = [[float(t[0]), float(t[1])] for t in tips]
    if xr:
        tips = [t if float(xr[0]) - 1 <= t[0] <= float(xr[1]) + 1 else (pts[0].tolist() if i == 0 else pts[-1].tolist()) for i, t in enumerate(tips)]
    return dict(pts=pts, tips=tips, sp=float(d["space_page_px"]), th=float(d.get("thickness_spaces") or 0.2),
                tip_from="tip_ends" if d.get("tip_ends") else "core_ends")


def note_ink_boxes(index: Dict[str, Any], glyph: str) -> List[List[float]]:
    """The extents of a written note's own claimed ink: each page stroke of its head, and each vertical stroke touching one of them at least
    `STEM_MIN_SPACES` long (its stem). Empty where the head has no claimed strokes (then it is not measured to)."""
    p = _page_of(glyph)
    ps = index["strokes"].get(p, {})
    out: List[List[float]] = []
    for s in index["heads"].get(str(glyph), ()):
        st = ps.get(s)
        if not st:
            continue
        out.append(st["box"])
        for t in st["touches"]:
            tt = ps.get(t)
            if tt and tt["kind"] == "vertical" and (tt["L"] or 0) >= STEM_MIN_SPACES:
                out.append(tt["box"])
    return out


def _dist_box(x: float, y: float, b: Sequence[float]) -> float:
    dx = max(b[0] - x, 0.0, x - b[2])
    dy = max(b[1] - y, 0.0, y - b[3])
    return math.hypot(dx, dy)


def _y_at(pts: np.ndarray, x: float) -> Optional[float]:
    xs = pts[:, 0]
    if x < xs.min() or x > xs.max():
        return None
    o = np.argsort(xs)
    return float(np.interp(x, xs[o], pts[o, 1]))


def same_ink_share(a: Dict[str, Any], b: Dict[str, Any]) -> float:
    """INK: the share of the SHORTER line's own points that lie on the other line (within the larger of the two lines' thickness, plus 1 px)."""
    A, B = a["pts"], b["pts"]
    if len(A) > len(B):
        A, B, a, b = B, A, b, a
    tol = max(a["th"] * a["sp"], b["th"] * b["sp"]) + 1.0
    on = 0
    for x, y in A:
        yb = _y_at(B, x)
        if yb is not None and abs(yb - y) <= tol:
            on += 1
    return on / max(len(A), 1)


def claimed_share(index: Dict[str, Any], page: Optional[int], pts: np.ndarray) -> Tuple[Optional[str], float]:
    """The word or hairpin whose claimed ink holds the most of this line's points, and that share: a point is on a claim where it lies within one pixel
    of one of the claim's strokes' extents (a word claimed only as an area: inside the area, owner `word_area`). One word is one claim (its owner and
    its text): two words the line passes over are not added together."""
    best: Tuple[Optional[str], int] = (None, 0)
    tally: Dict[Tuple[str, str], int] = {}
    for c in index["claims"].get(page, ()):
        if c["boxes"]:
            n = sum(1 for x, y in pts if any(b[0] - 1 <= x <= b[2] + 1 and b[1] - 1 <= y <= b[3] + 1 for b in c["boxes"]))
            key = (c["owner"], str(c.get("text")))
        elif c["area"]:
            b = c["area"]
            n = sum(1 for x, y in pts if b[0] <= x <= b[2] and b[1] <= y <= b[3])
            key = ("word_area", str(c.get("text")))
        else:
            continue
        if n:
            tally[key] = tally.get(key, 0) + n
    for k, n in tally.items():
        if n > best[1]:
            best = (k[0], n)
    return best[0], best[1] / max(len(pts), 1)


# ───────────────────────────── the rule ─────────────────────────────

def _nearest(notes: Dict[str, Dict[str, Any]], staff: Tuple[int, int, int], x: float, y: float, sp: float) -> List[Tuple[float, str]]:
    out = []
    for g, n in notes.items():
        if n["staff"] != staff or not n["boxes"]:
            continue
        out.append((min(_dist_box(x, y, b) for b in n["boxes"]) / sp, g))
    out.sort()
    return out


def choose(lines: Sequence[Dict[str, Any]], notes: Dict[str, Dict[str, Any]], *, same_note: Callable[[str, str], bool],
           order: Callable[[str], Any], curve_on: Callable[[str, str], bool], draw: Callable[[Dict[str, Any]], Optional[str]],
           index: Dict[str, Any], loose: Optional[Callable[[str, str], bool]] = None) -> List[Dict[str, Any]]:
    """THE RULE over one record's traced lines. `lines`: every run with ink, `{key, run, page, home (page, system, staff), ink, in_file}` --
    `in_file` True where the file already draws the run (those are only compared against, never drawn). `notes`: the WRITTEN heads `{glyph:
    {staff, boxes}}` (`note_ink_boxes`). `same_note(a, b)`: one written note (one chord). `order(g)`: where a note stands along its staff.
    `curve_on(a, b)`: the file holds a curve from note a to note b (BY NOTES; asked again after each curve drawn here). `draw(decision)`: writes the
    curve, returning None, or the writer's reason it could not. `loose(a, b)` (optional, report only): round 1's looser test -- a starts some
    curve and b ends some curve -- recorded on each decision, never deciding. Returns one decision per line not in the file, in the order decided (the longest
    line first), each `{key, row, drawn, why, ends}`."""
    undrawn = [ln for ln in lines if not ln["in_file"]]
    in_file = [ln for ln in lines if ln["in_file"]]
    undrawn.sort(key=lambda ln: -len(ln["ink"]["pts"]))
    chosen: List[Dict[str, Any]] = []
    out: List[Dict[str, Any]] = []

    def near(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
        if a["home"] == b["home"]:
            return True
        return a["page"] == b["page"] and abs(float(a["ink"]["pts"][:, 1].mean()) - float(b["ink"]["pts"][:, 1].mean())) <= OTHER_STAFF_SPACES * a["ink"]["sp"]

    for ln in undrawn:
        ik, run = ln["ink"], ln["run"]
        dec: Dict[str, Any] = dict(key=ln["key"], row=str(run.get("row")), page=ln["page"], home=ln["home"], drawn=False, why=None, ends=[])
        out.append(dec)
        owner, share = claimed_share(index, ln["page"], ik["pts"])
        if owner is not None and share >= CLAIMED_SHARE:
            dec["why"] = NOT_AN_ARC_CLAIMED_BY + owner
            dec["claimed_share"] = round(share, 2)
            continue
        if any(near(ln, o) and same_ink_share(ik, o["ink"]) >= SAME_INK_SHARE for o in in_file):
            dec["why"] = SECOND_TRACE_OF_A_DRAWN_ARC
            continue
        if any(near(ln, o) and same_ink_share(ik, o["ink"]) >= SAME_INK_SHARE for o in chosen):
            dec["why"] = SECOND_TRACE_OF_A_CURVE_DRAWN_HERE
            continue
        ends = []
        for i, side in enumerate(("left", "right")):
            en = run.get(side) or {}
            h = en.get("head")
            if h and str(h) in notes:
                ends.append(dict(side=side, note=str(h), by="joined", distance_spaces=0.0))
                continue
            tx, ty = ik["tips"][i]
            c = _nearest(notes, ln["home"], tx, ty, ik["sp"])
            ends.append(dict(side=side, note=c[0][1] if c else None, by="tip", distance_spaces=round(c[0][0], 2) if c else None,
                             tip=[round(tx, 1), round(ty, 1)], tip_from=ik["tip_from"],
                             next=c[1][1] if len(c) > 1 else None, next_distance_spaces=round(c[1][0], 2) if len(c) > 1 else None))
        dec["ends"] = ends
        a, b = ends[0]["note"], ends[1]["note"]
        if a is None or b is None:
            dec["why"] = AN_END_WITH_NO_WRITTEN_NOTE
            continue
        if a == b or same_note(a, b):
            dec["why"] = BOTH_ENDS_AT_ONE_NOTE
            continue
        if order(a) > order(b):
            a, b = b, a
        dec["first"], dec["last"] = a, b
        if loose is not None:
            # round 1's looser test, kept beside the decision for the report only: the first note starts SOME slur or tie and the second ends one
            dec["loose_file_arc"] = bool(loose(a, b))
        if curve_on(a, b):
            dec["why"] = THE_FILE_HAS_A_CURVE_ON_THESE_TWO_NOTES
            continue
        why = draw(dec)
        if why is not None:
            dec["why"] = why
            continue
        dec["drawn"] = True
        chosen.append(ln)
    return out


def guess_of(dec: Dict[str, Any]) -> Dict[str, Any]:
    """The GUESSED record the curve's words carry (`reengrave:guessed`, as a guessed word or dynamic keeps its candidates): the kind open (tie or slur,
    neither chosen), and each end's note with how it was found -- joined by the binder, or nearest the line's own tip (its distance, and the next note)."""
    return {"stage": "EXPORT", "rule": RULE, "quantity": "arc_kind", "word": WORD, "run": dec["row"],
            "candidates": [{"value": "tie", "support": None}, {"value": "slur", "support": None}], "chosen": {"value": None},
            "ends": [{k: v for k, v in e.items()} for e in dec["ends"]]}
