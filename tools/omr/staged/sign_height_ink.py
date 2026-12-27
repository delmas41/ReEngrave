"""ROADMAP 2.669 rule 3 -- A SIGN'S HEIGHT READ FROM ITS OWN INK WHEN WE DECIDE WHICH NOTE IT BELONGS TO (switch `OMR_SIGN_HEIGHT_FROM_INK`, built
OFF: an allow-list, only 1/true/yes/on turn it on; unset, empty or any other value leave every verdict and every written file as they were).

PATH: STAGED ADJUDICATE, inside `adjudicators/ownership.adjudicate_accidental_owner` (the one decision that reads a sign's height). The value
it changes was read at GATHER twice -- once from the BOX (`gather.file_accidental_position`: the box top plus a fixed share of its height, the
font's anchor) and once from the INK (`sign_before_note_ink.gather_signs_before_notes`, 2.653: the middle of the sign's fitted whole shape, and
the page's own learned place of that sign beside its note) -- and is decided at ADJUDICATE; so it is connected there, where both facts exist
(rule [6.6]). This module is pure: rows in, one height out.

SEAN 2026-12-26 (17:12), told Probe DG round 5's count, asked whether "a sign's height read from its own ink" is added to the accidentals lane:
*"Yes add"* (DECISIONS "A SIGN'S HEIGHT IS READ FROM ITS OWN INK WHEN WE DECIDE WHICH NOTE IT BELONGS TO"); and 2026-12-22: *"accidentals should go
with notes not proximity to staff lines"*; and 12-16, boxes identify and the ink is read.

THE RULE, as a musician says it: a sign alters the note at whose height its own ink stands -- measured from the middle of its whole shape, and
where this page prints that sign beside its note.
NEVERS: never from the box top plus a share of its height where an ink reading is tied to the box; where none is, today's answer stands and the
decision says the height came from the box; never an ink reading that shares less than half its ink with the box (`SAME_SIGN_SHARE`, the same
measure 2.653 uses to call two readings one sign); never a page's learned place of another kind; never a place borrowed from another page.

WHAT IS INK AND WHAT IS BOX (rule [4.9]): the height -- INK (2.653's fitted centre, and the page's learned place of that kind, both ink); the
box is used only to say which sign the ink reading is (the reading names the box it shares ink with) and to carry the page pixel into the
cell's frame (the box's own page and cell corners: a change of frame, no value read from its size).
WHO OWNS THE VALUE ([6.7]): which note the sign alters -- page-facts "An accidental goes with its note, never with the nearer staff" (12-22) and
"An accidental belongs to a note of the staff it stands on"; DECISIONS 2026-12-26 (17:12).
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional

ENV = "OMR_SIGN_HEIGHT_FROM_INK"
#: an ink reading names a box as its sign when at least this share of the sign's ink is that box's traced ink (2.653's own measure)
SAME_SIGN_SHARE = 0.5
RULE_WORDS = ("a sign alters the note at whose height its own ink stands, measured from the middle of its whole shape and where this page "
              "prints that sign beside its note")


def enabled() -> bool:
    """`OMR_SIGN_HEIGHT_FROM_INK` (ROADMAP 2.669 rule 3), built OFF: an allow-list -- only 1/true/yes/on turn it on."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


#: the box's alteration (`Q.ACCIDENTAL_STAFF_POSITION` detail) as the ink layer names a kind
KIND_OF_ALTERATION = {"b": "flat", "#": "sharp", "natural": "natural"}


def ink_reading_of_box(rows: Any, box_key: str, kind: Optional[str] = None) -> Optional[Any]:
    """The first 2.653 row (`Q.SIGN_BEFORE_NOTE_INK`, on a head) whose sign has a kind and an ink extent and names `box_key` among the boxes it
    shares ink with (share >= `SAME_SIGN_SHARE`); None where none does. ⚠️ Where `kind` is given the ink must read THAT kind: an ink reading
    of another kind is another reading of the sign, never a height for this one (case book v1, Litolff p3 Violin 101: the box a flat, the ink
    reading a natural -- its place moved the flat 1.6 positions and the owner abstained)."""
    for r in rows:
        d = r.detail or {}
        if r.value == "census" or not d.get("kind") or not d.get("extent") or not d.get("centre"):
            continue
        if kind is not None and d.get("kind") != kind:
            continue
        for s in d.get("signs_on_this_ink") or ():
            if str(s.get("subject")) == box_key and s.get("kind") and float(s.get("share") or 0.0) >= SAME_SIGN_SHARE:
                return r
    return None


def place_dy(census_rows: Any, kind: str, row: Any) -> Optional[float]:
    """Where THIS page prints `kind` beside its note: the census's learned `dy` (sign middle below the head's, staff spaces), else the row's own
    `place.up_down`; None where neither is filed."""
    for c in census_rows:
        pl = ((c.detail or {}).get("places") or {}).get(kind)
        if isinstance(pl, dict) and isinstance(pl.get("dy"), (int, float)):
            return float(pl["dy"])
        if isinstance(pl, (list, tuple)) and pl and isinstance(pl[0], (int, float)):
            return float(pl[0])
    up = ((row.detail or {}).get("place") or {}).get("up_down")
    return float(up) if isinstance(up, (int, float)) else None


def height(acc_value: float, acc_detail: Dict[str, Any], box_row: Any, ink_row: Any, dy: float, space: float) -> Optional[float]:
    """The sign's staff position (half-steps, the frame of `Q.ACCIDENTAL_STAFF_POSITION`) from its ink: the filed position moved by how far the
    ink's middle stands from the box's anchor, less the page's learned place of the sign beside its note. None where the box carries no page
    corners (the frame cannot be changed)."""
    bv = getattr(box_row, "value", None)
    bp = ((getattr(box_row, "detail", None) or {}).get("bbox_page_px"))
    if not (isinstance(bv, (list, tuple)) and len(bv) >= 5 and isinstance(bp, (list, tuple)) and len(bp) == 4) or not space:
        return None
    _c, _x, y, _w, h = bv[:5]
    py0, py1 = float(bp[1]), float(bp[3])
    if py1 <= py0:
        return None
    cy_page = float((ink_row.detail or {})["centre"][1])
    cy_cell = float(y) + (cy_page - py0) * (float(h) / (py1 - py0))
    y0, y1 = acc_detail.get("y0"), acc_detail.get("y1")
    if y0 is None or y1 is None:
        return None
    frac = float(acc_detail.get("anchor_fraction") or 0.5)
    anchor_y = float(y0) + (float(y1) - float(y0)) * frac
    hs = float(space) / 2.0
    return float(acc_value) + (cy_cell - anchor_y) / hs - 2.0 * float(dy)
