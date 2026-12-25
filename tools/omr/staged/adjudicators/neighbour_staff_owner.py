"""ROADMAP 2.641 -- A MARK'S OWNER LOOKS AT THE NEIGHBOURING STAFF BEFORE GIVING UP (STAGED, ADJUDICATE; switch
`OMR_MARK_OWNER_LOOKS_AT_THE_NEIGHBOURING_STAFF`, LANDED ON 2026-12-24: unset and empty are ON; only 0/false/no/off disable).

THE CAUSE (traced on Sean's truth pages, the 2.639 audit's mechanism C): an owner reader asks only the cell its mark was boxed in. Where a
mark stands in the gap between two staves and the detector boxed it only in the upper (or lower) staff's padded cell -- Brahms p4 Cello and
Contrabass bars 59-62, accents over ledger-line notes that stand far above their own staff -- the reader finds no head on the side the
mark's class names, abstains `no_notehead`, and the mark is counted in a tally and never written.

THE RULE (ours, in a musician's words; it rests on Sean's "Stacato and accents need to be attached to a specific note" and "Accents can be
above or below but are always only for one note", and on 2.12f's notehead side, his 2026-10-09 ruling):
  an articulation belongs to the note its own ink stands at -- printed ABOVE, the highest note of the column beneath it; BELOW, the lowest
  note of the column above it -- whichever staff's strip the box was filed in.
  NEVER across the staff it was filed to (its middle stands outside that staff's five lines; it may touch the outer line, never reach the
  next line in); NEVER where the neighbouring staff boxed the same ink itself (one printed mark is decided once, by the cell that sees its
  note); NEVER the second box of one printed mark in a cell; NEVER a note whose stem puts the mark on its stem side (or whose stem is
  unread); NEVER a note another mark of that kind already holds; NEVER where two notes of the column stand at one height (not decided);
  where a note of its own staff fits too (on the other side of the mark, its notehead facing it), Sean's convention decides -- a mark between
  two staves with nothing more specific belongs to the staff BELOW (2026-10-11) -- so a mark printed above goes down to the neighbour, and a
  mark printed below is NEVER sent up (it is the lower staff's own, and stays undecided);
  NEVER farther than a mark stands from its note: at most `GAP_MAX_SPACES` clear of the note, or of the note's own staff when the note
  stands inside it.

FOR EACH VALUE, where it is read: the mark's place -- its own page strokes (`Q.GLYPH_STROKES.page_ink` extents), INK; the note's place -- its
own page strokes (the head's ink, slurs excluded), INK, and among several heads of one column the step read from its ink
(`head_place_from_ink`) or its ledger lines (`Q.FAR_HEAD_LEDGER_POSITION`), INK; the column -- the head's box centre within the home
reader's own `_ARTIC_MAX_DX_NOTEHEAD_WIDTHS` (BOX: a gate that says where to look, never the answer); the staff lines -- `Q.STAFF_LINES`
(the staff's own read lines, page px; the staff-wide value, tilt up to a few px -- the decisions here have a quarter space or more of room);
"seen by the neighbour" -- `Q.PAGE_MARK` members (shared page ink), INK; "a second box" -- shared page-stroke ordinals, INK.

THE FERMATA HALF (`fermata_carrier_refused`): the 23 Litolff pauses "decided and not written" were NOT moved by `glyph_owner` and are not a
neighbouring-staff case. `fermata_owner` picks its carrier by x among EVERY head box of the cell and never reads the notehead reader's
refusal, so where one printed head is boxed twice it hangs the pause on the box the notehead reader refused as the second box of that head
(`head_cut_piece`, `stacked_head_duplicate`; `notehead_is_a_duplicate_box` is already carried by 2.594 rule 1 at EXPORT); EXPORT writes the
other box and the pause finds no written note. THE RULE: a pause hangs over a note that is written -- never over a box the record has
already said is not a note; where today's pick is such a box the pick is made again, by the same x rule, among the boxes that are notes or
rests, and kept only where the mark stands on the side its class names (NEVER the next staff's pause, seen in this cell, landing on this
staff's note -- the twin below the carrier stays as it is today).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

from .. import record as R
from ..record import Kind, Outcome, Q, Scope
from .. import head_place_ink as _H

ENV = "OMR_MARK_OWNER_LOOKS_AT_THE_NEIGHBOURING_STAFF"

#: the reason an articulation decided by this look carries (declared in `adjudicate_articulation_owner`'s reasons)
REASON = "note_on_the_neighbouring_staff"

#: the home reader's abstentions after which the neighbouring staff is asked: nothing of this staff in the column on the mark's side
ASKED_AFTER = ("no_notehead", "owned_by_another_staff")

#: How far clear of its note (or of the note's own staff, when the note stands inside it) a mark may stand, in staff spaces.
#: MEASURED on Brahms p4, the seven accents this lane reads: 0.37-1.28 spaces from the head's ink; CONVENTION ASSUMED: a script is padded
#: a fraction of a space off its note or staff (LilyPond `padding 0.20`, `staff-padding 0.25`) and a slur between them adds about a space.
#: WHAT WOULD FALSIFY IT: a mark Sean names as a note's standing more than 1.5 spaces clear of it, or a mark within 1.5 spaces that is not.
GAP_MAX_SPACES = 1.5

#: Two heads of one column whose steps differ by less than this (half-steps) stand at one height: not decided.
SAME_HEIGHT_STEPS = 0.5

#: Sean 2026-10-11 ("Yes, it's a convention"): a mark between two staves with nothing more specific to decide it belongs to the staff BELOW.
#: A module switch only so a mutation run can take the convention out; never an environment flag.
LOWER_STAFF_CONVENTION = True

#: the slack, in staff spaces, a mark's own page stroke may reach outside its box and still be the mark's own
OWN_INK_SLACK_SPACES = 0.25


def enabled() -> bool:
    """LANDED ON 2026-12-24 (ROADMAP 2.641): unset and empty are ON; only 0 / false / no / off disable. One switch for both halves
    (the articulation's look at the neighbouring staff and the pause's re-pick of its carrier)."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def page_ink_of(stroke_rows) -> List[Sequence[float]]:
    """The page strokes (`Q.GLYPH_STROKES` detail `page_ink`: ordinal, px, flag, x0, y0, x1, y1) of a box's stroke rows."""
    if not stroke_rows:
        return []
    return [e for e in ((stroke_rows[-1].detail or {}).get("page_ink") or ()) if isinstance(e, (list, tuple)) and len(e) >= 7]


def _ordinals(page_ink) -> set:
    return {int(e[0]) for e in page_ink if int(e[0]) >= 0}


def own_ink_extent(page_ink, box: Sequence[float], sp: float) -> Optional[List[float]]:
    """The mark's own ink (page px): the page strokes that lie inside its box (a quarter space of slack); None where there are none."""
    m = OWN_INK_SLACK_SPACES * sp
    keep = [e for e in page_ink
            if e[3] >= box[0] - m and e[5] <= box[2] + m and e[4] >= box[1] - m and e[6] <= box[3] + m]
    if not keep:
        return None
    return [min(float(e[3]) for e in keep), min(float(e[4]) for e in keep), max(float(e[5]) for e in keep), max(float(e[6]) for e in keep)]


def head_ink_extent(page_ink, box: Sequence[float]) -> Optional[List[float]]:
    """The head's own ink (page px): its page strokes no wider than the head and its ledger line -- a slur or tie through it is not its
    ink. Its stem and ledger lines are (they are one piece with it)."""
    w = box[2] - box[0]
    keep = [e for e in page_ink if e[3] >= box[0] - w and e[5] <= box[2] + w]
    if not keep:
        return None
    return [min(float(e[3]) for e in keep), min(float(e[4]) for e in keep), max(float(e[5]) for e in keep), max(float(e[6]) for e in keep)]


def head_step_from_ink(place_rows, ledger_rows) -> Optional[float]:
    """The head's step read from its own ink (`head_place_from_ink`, a passed reading, among the place rows `head_place_ink.place_rows`
    hands over) or its ledger lines (`Q.FAR_HEAD_LEDGER_POSITION`); None where neither -- a box-derived place is never taken."""
    for r in place_rows:
        d = r.detail or {}
        if d.get("head_place_from_ink") is not None and not d.get("head_place_candidates") and "head_place_box_disagrees" not in d:
            return float(d["head_place_from_ink"])
    for r in ledger_rows:
        if isinstance(r.value, (int, float)):
            return float(r.value)
    return None


def lines_of(line_rows) -> Optional[List[float]]:
    """The five line heights (page px) of a staff's `Q.STAFF_LINES` rows; None where unread."""
    if not line_rows or not isinstance(line_rows[-1].value, (list, tuple)) or len(line_rows[-1].value) < 5:
        return None
    return [float(y) for y in line_rows[-1].value]


def seen_by_another_cell(mark_rows, sub) -> List[str]:
    """The members of this box's page mark (`Q.PAGE_MARK` rows: one printed mark seen by two views, by shared page ink) boxed in ANOTHER
    cell."""
    rows = mark_rows
    if not rows:
        return []
    cell = sub.at(Kind.CELL).to_key()
    out = []
    for m in (rows[-1].detail or {}).get("members") or ():
        try:
            if R.Subject.from_key(str(m)).at(Kind.CELL).to_key() != cell:
                out.append(str(m))
        except Exception:
            continue
    return out


def articulation_on_the_neighbouring_staff(ev, mark, side: str, name: str, *, stem_of, max_dx_widths: float,
                                          staff_line_rows: Dict[int, Any]) -> Dict[str, Any]:
    """Which note of the NEIGHBOURING staff -- the one below for a mark printed above, above for one printed below -- this articulation's
    own ink stands at. Returns `{"head": row or None, "why": reason word, ...measurements}`; `why == "gives"` only with a head.
    `stem_of(head_row)` is the home reader's own stem reading (DECIDED `Q.STEM_DIRECTION` or None); `staff_line_rows` is the decision's own
    read of `Q.STAFF_LINES` for the filing staff and the staff on each side of it (staff number -> rows; filed at the staff, read by the
    decision with an explicit `subject=`)."""
    g = ev.subject
    out: Dict[str, Any] = {"head": None}

    # every row this look reads is read HERE (the inventory and the ink-place seam see them); the helpers above are pure
    def strokes(sub):
        return page_ink_of(ev.rows(Q.GLYPH_STROKES, subject=sub))

    def lines(staff):
        return None if staff < 0 else lines_of(staff_line_rows.get(staff))

    def step(sub):
        # the head's place, through the one definition every ink-place reader shares (ROADMAP 2.593's seam)
        return head_step_from_ink(_H.place_rows(ev.rows(Q.NOTEHEAD_STAFF_POSITION_INK, subject=sub),
                                                ev.rows(Q.NOTEHEAD_STAFF_POSITION, subject=sub)),
                                  ev.rows(Q.FAR_HEAD_LEDGER_POSITION, subject=sub))

    seen = seen_by_another_cell(ev.rows(Q.PAGE_MARK, subject=g), g)
    if seen:
        return dict(out, why="seen_by_the_neighbouring_staff", members=seen)
    box = (mark.detail or {}).get("bbox_page_px")
    if not box:
        return dict(out, why="no_page_box")
    n = g.staff + (1 if side == "above" else -1)
    Ls = lines(g.staff)
    Ln = lines(n)
    if Ls is None or Ln is None:
        return dict(out, why="no_neighbouring_staff")
    sp = (Ln[-1] - Ln[0]) / 4.0
    if sp <= 0:
        return dict(out, why="no_neighbouring_staff")
    ink = own_ink_extent(strokes(g), box, sp)
    if ink is None:
        return dict(out, why="mark_ink_unread")
    out["mark_ink"] = [round(v, 1) for v in ink]
    mid_y = (ink[1] + ink[3]) / 2.0
    # NEVER across the staff it was filed to: its middle outside the five lines, its ink short of the next line in.
    if side == "above" and (mid_y <= Ls[-1] or ink[1] <= Ls[-2]):
        return dict(out, why="not_outside_its_filing_staff")
    if side == "below" and (mid_y >= Ls[0] or ink[3] >= Ls[1]):
        return dict(out, why="not_outside_its_filing_staff")
    # NEVER the second box of one printed mark in this cell: the first box (lowest index) of the shared ink looks.
    mine = _ordinals(strokes(g))
    cell = g.at(Kind.CELL)
    for r in ev.rows(Q.ARTICULATION_MARK, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if r.subject == g or (r.subject.glyph or 0) >= (g.glyph or 0):
            continue
        if mine and (_ordinals(strokes(r.subject)) & mine):
            return dict(out, why="second_box_of_one_mark", first=r.subject.to_key())
    # the neighbouring staff's heads in this bar: never a box refused as a head, never one another staff owns
    ncell = R.cell(g.page, g.system, n, g.cell)
    nkey = R.staff(g.page, g.system, n).to_key()
    heads = []
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=ncell):
        if (r.detail or {}).get("category") != "notehead" or not (r.detail or {}).get("bbox_page_px"):
            continue
        nn = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
        if nn is not None and nn.outcome is Outcome.DECIDED and nn.value is True:
            continue
        ow = ev.verdict(Q.GLYPH_OWNER, subject=r.subject)
        if ow is not None and ow.outcome is Outcome.DECIDED and ow.value and ow.value != nkey:
            continue
        heads.append(r)
    if not heads:
        return dict(out, why="no_head_in_the_neighbouring_bar")
    widths = sorted(float(h.detail["bbox_page_px"][2]) - float(h.detail["bbox_page_px"][0]) for h in heads)
    w = widths[len(widths) // 2] or 1.0
    mx = (ink[0] + ink[2]) / 2.0
    col = [h for h in heads
           if abs((float(h.detail["bbox_page_px"][0]) + float(h.detail["bbox_page_px"][2])) / 2.0 - mx) <= max_dx_widths * w]
    if not col:
        return dict(out, why="no_head_in_its_column")
    on_side = []
    for h in col:
        hb = [float(v) for v in h.detail["bbox_page_px"]]
        hi = head_ink_extent(strokes(h.subject), hb)
        if hi is None:
            return dict(out, why="head_ink_unread", head_key=h.subject.to_key())
        cy = (hb[1] + hb[3]) / 2.0
        if side == "above" and hi[3] > ink[3] and cy > ink[3]:
            on_side.append((h, hi))
        elif side == "below" and hi[1] < ink[1] and cy < ink[1]:
            on_side.append((h, hi))
    if not on_side:
        return dict(out, why="no_head_on_its_side")
    if len(on_side) > 1:
        steps = []
        for h, hi in on_side:
            st = step(h.subject)
            if st is None:
                return dict(out, why="chord_place_unread", head_key=h.subject.to_key())
            steps.append((st, h, hi))
        steps.sort(key=lambda t: t[0] if side == "above" else -t[0])
        if abs(steps[0][0] - steps[1][0]) < SAME_HEIGHT_STEPS:
            return dict(out, why="two_notes_fit", heads=[steps[0][1].subject.to_key(), steps[1][1].subject.to_key()])
        _st, head, hi = steps[0]
    else:
        head, hi = on_side[0]
    half = sp / 2.0
    if side == "above":
        gap_note = (hi[1] - ink[3]) / sp
        gap_staff = (Ln[0] - ink[3]) / sp
        inside = Ln[0] - half <= hi[1] <= Ln[-1] + half
    else:
        gap_note = (ink[1] - hi[3]) / sp
        gap_staff = (ink[1] - Ln[-1]) / sp
        inside = Ln[0] - half <= hi[3] <= Ln[-1] + half
    gap = min(gap_note, gap_staff) if inside else gap_note
    out.update(head_key=head.subject.to_key(), gap_spaces=round(gap, 3), gap_note_spaces=round(gap_note, 3),
               neighbouring_staff=nkey, note_inside_its_staff=inside)
    if gap > GAP_MAX_SPACES:
        return dict(out, why="too_far_from_its_note")
    sd = stem_of(head)
    out["stem_direction"] = sd
    if sd is None:
        return dict(out, why="stem_unread")
    if (sd == "down") != (side == "above"):
        return dict(out, why="on_its_stem_side")
    # WHERE A NOTE OF ITS OWN STAFF FITS TOO -- a head of the filing staff in the mark's column, on the other side of the mark, as near, whose
    # notehead faces the mark (its stem away from it) or whose stem is unread -- the geometry cannot choose, and Sean's convention decides:
    # "any other mark between two staves with nothing more specific to decide it belongs to the staff BELOW" (2026-10-11, "Yes, it's a
    # convention"; page-facts "Words and marks between staves"). A mark printed above (looking down) goes to the neighbour below, the fact
    # recorded; a mark printed below (looking up) is the staff below's -- its own, whose reader could not place it -- so this look decides
    # NOTHING: two notes fit, the lower is not the one asked for.
    for r in ev.rows(Q.GLYPH_BOX, scope=Scope.SELF_AND_DESCENDANTS, subject=cell):
        if (r.detail or {}).get("category") != "notehead" or not (r.detail or {}).get("bbox_page_px"):
            continue
        v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
        if v is not None and v.outcome is Outcome.DECIDED and v.value is True:
            continue
        ob = [float(x) for x in r.detail["bbox_page_px"]]
        if abs((ob[0] + ob[2]) / 2.0 - mx) > max_dx_widths * w:
            continue
        oi = head_ink_extent(strokes(r.subject), ob) or ob
        og = (ink[1] - oi[3]) / sp if side == "above" else (oi[1] - ink[3]) / sp
        if og < -0.5 or og > GAP_MAX_SPACES:
            continue
        osd = stem_of(r)
        if osd is None or (osd == "up") == (side == "above"):
            fits = {"other": r.subject.to_key(), "other_stem": osd, "other_gap_spaces": round(og, 3)}
            if side == "below" or not LOWER_STAFF_CONVENTION:
                return dict(out, why="a_note_fits_on_each_staff", **fits)
            out["a_note_fits_on_each_staff"] = dict(fits, decided_by="the_staff_below")
    # NEVER a note another mark of that kind already holds: a mark of the same class boxed in the note's own cell, in its column, on the
    # same side and as near it -- read from that mark's own ink, never from its verdict (decided later or earlier by reading order).
    hb = [float(v) for v in head.detail["bbox_page_px"]]
    hcx = (hb[0] + hb[2]) / 2.0
    for r in ev.rows(Q.ARTICULATION_MARK, scope=Scope.SELF_AND_DESCENDANTS, subject=ncell):
        if str(r.value) != str(mark.value) or not (r.detail or {}).get("bbox_page_px"):
            continue
        ob = [float(v) for v in r.detail["bbox_page_px"]]
        oi = own_ink_extent(strokes(r.subject), ob, sp) or ob
        if abs((oi[0] + oi[2]) / 2.0 - hcx) > max_dx_widths * w:
            continue
        og = (hi[1] - oi[3]) / sp if side == "above" else (oi[1] - hi[3]) / sp
        if -0.5 <= og <= GAP_MAX_SPACES or (inside and -0.5 <= ((Ln[0] - oi[3]) if side == "above" else (oi[1] - Ln[-1])) / sp <= GAP_MAX_SPACES):
            return dict(out, why="note_already_holds_one", by=r.subject.to_key())
    out["head"] = head
    return dict(out, why="gives")


def fermata_carrier_refused(ev, mark, hit, carriers: Sequence[Any], *, span, vertical) -> Optional[Tuple[Any, str, Dict[str, Any]]]:
    """`(new carrier row, how, detail)` where `fermata_owner`'s pick `hit` is a box the notehead reader REFUSED (decided not a head) and
    another carrier of the cell, not refused, takes the pause by the same x rule and on the side its class names; else None (today's
    answer stands). `span(row)` and `vertical(...)` are `fermata_owner`'s own x span and `_artic_vertical`."""
    nn = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=hit.subject)
    if nn is None or nn.outcome is not Outcome.DECIDED or nn.value is not True:
        return None
    live = []
    for r in carriers:
        if r is hit:
            continue
        if (r.detail or {}).get("category") == "notehead":
            v = ev.verdict(Q.NOTEHEAD_IS_NOT_A_NOTEHEAD, subject=r.subject)
            if v is not None and v.outcome is Outcome.DECIDED and v.value is True:
                continue
        live.append(r)
    if not live:
        return None
    mx = (float(mark.detail.get("x0", 0.0)) + float(mark.detail.get("x1", 0.0))) / 2.0
    new = next((r for r in live if span(r)[0] <= mx <= span(r)[1]), None)
    how = "contains_the_mark"
    if new is None:
        new = min(live, key=lambda r: (abs(sum(span(r)) / 2.0 - mx), r.subject.glyph or 0))
        how = "nearest_in_bar"
    side = (mark.detail or {}).get("side")
    try:
        fy0, fy1 = float(mark.detail.get("y0", 0.0)), float(mark.detail.get("y1", 0.0))
        _c, _x, cy, _w, ch = new.value[:5]
        measured, _gap = vertical((fy0 + fy1) / 2.0, fy0, fy1, float(cy), float(ch))
    except (TypeError, ValueError):
        return None
    if side is not None and measured != side:
        return None
    return new, how, {"refused_box": hit.subject.to_key(), "refusal": nn.reason, "repicked": how}
