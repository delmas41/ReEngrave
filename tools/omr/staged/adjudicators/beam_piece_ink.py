"""ROADMAP 2.391 -- A PIECE OF A BEAM IS NEVER WRITTEN AS A NOTE (STAGED ADJUDICATE; flag `OMR_BEAM_PIECE_IS_NOT_A_HEAD`, default ON).

THE RULE, as a musician says it (Sean 2026-12-03, ovh_changes_24 tiles 6, 11, 16, 19, 21: "a part of a beam"): a notehead hangs from its
stem and stands apart from the beam; ink that is the beam's own thickness and runs along the beam is the beam. NEVER: a real head that touches
a beam, or sits just under one on a short stem, is not removed -- its ink is a head's oval (about one space wide) with the beam passing it, and
most of its box lies OUTSIDE the beam's own band.

WHY THE EXISTING `notehead_precision._beam_piece_refusal` (2.77b) MISSED ALL FIVE (measured on the 12-02 night Litolff record, by glyph id): it is a
flat-box rule. It returns at once for any box taller than 0.9 spaces (four of the five are 1.2-1.3 spaces tall: the detector drew a head-sized
box ON the beam), wants 70% of the box inside the beam stroke (two of the five are 61% and 68% in), and refuses a sloped beam (`sagitta` over
0.4 spaces: tile 6's is 0.52). The page ink says what the box holds: its own ink is ONE long bar (3.9-6.9 spaces along the beam), where a head's
own ink is an oval 1.0-1.4 spaces long. No page beam claim exists to stop the box (`page_beams` is OFF; the page head reader itself filed these
boxes as heads, `page_head_alone`), so the page ledger and `ink_owner.ask` had nothing to ask.

HOW (all three must hold, else None):
  1. most of the box (0.6) lies inside ONE beam stroke the CV/detector reads, whose own measured thickness is a beam's (0.6-1.0 spaces; a thicker
     stroke is a cluster of heads merged into the beam, where real heads live) and which stands on a stem at one end at least;
  2. the box's own ink (the stem's ink left out) is mostly ONE bar at least 3.5 spaces long (`page_ink` bbox, by the ink, not the box);
  3. the box is a regular head (a cue head or a whole note is another population).
A control is built from the five real marks and Sean's real notes (`tests/test_beam_piece_ink_2_391.py`).
"""
from __future__ import annotations

import os
from typing import Any, Dict, Optional

from ..adjudicate import Evidence, Ruling
from .. import geometry as _geom
from .. import margins as _margins
from ..record import Kind, Q, Scope

ENV = "OMR_BEAM_PIECE_IS_NOT_A_HEAD"

#: the share of the box inside one read beam stroke (existing 2.77b uses 0.7 for flat boxes only)
COVER_MIN = 0.6
#: a beam's own thickness, staff spaces (a thicker stroke is heads merged into the beam)
BEAM_THICKNESS_SPACES = (0.6, 1.0)
#: the box's own ink is one bar at least this long, staff spaces (a head's oval is 1.0-1.4)
BAR_MIN_SPACES = 3.5
#: the bar holds this share of the box's own (non-stem) ink
BAR_SHARE_MIN = 0.5


def enabled() -> bool:
    """`OMR_BEAM_PIECE_IS_NOT_A_HEAD` (ROADMAP 2.391), default ON (Sean 2026-12-08)."""
    return os.environ.get(ENV, "1").strip().lower() not in ("0", "", "false", "no", "off")


def own_bar(page_ink, page_space: float) -> Optional[Dict[str, float]]:
    """The box's own ink as one bar: `page_ink` = `[[page stroke, px, line, x0, y0, x1, y1], ...]` (line = 1 for a stem-like line, left out). Returns
    `{length_spaces, thick_spaces, share}` of the largest own stroke, or None. Pure."""
    if not page_ink or page_space <= 0:
        return None
    own = [p for p in page_ink if len(p) >= 7 and int(p[2]) == 0]
    if not own:
        return None
    total = sum(float(p[1]) for p in own) + sum(float(p[1]) for p in page_ink if len(p) < 7 and int(p[2]) == 0)
    big = max(own, key=lambda p: float(p[1]))
    return {"length_spaces": (big[5] - big[3]) / page_space, "thick_spaces": (big[6] - big[4]) / page_space,
            "share": float(big[1]) / total if total > 0 else 0.0, "stroke": int(big[0]), "px": float(big[1])}


def refusal(ev: Evidence, box_row, spacing_canonical: float, detail: Dict[str, Any]) -> Optional[Ruling]:
    """`Ruling(True, "is_a_beam_piece")` (the 2.77b reason, so the vocabulary and the counted marks already read it) for a regular head box that is a
    beam's own ink, else None. Flag OFF: None, nothing read. Lazily imports `rhythm` / `page_beams` (they import this package)."""
    if not enabled():
        return None
    name, x, y, w, h = box_row.value
    if not _geom.is_regular_notehead(name) or spacing_canonical <= 0 or w <= 0 or h <= 0:
        return None
    page_box = (box_row.detail or {}).get("bbox_page_px")
    if not page_box or len(page_box) != 4:
        return None
    page_space = spacing_canonical * (page_box[2] - page_box[0]) / w        # page px per staff space
    gs = next((r for r in ev.rows(Q.GLYPH_STROKES, subject=box_row.subject) if (r.detail or {}).get("page_ink") is not None), None)
    if gs is None:
        return None
    bar = own_bar(gs.detail["page_ink"], page_space)
    if bar is None or bar["length_spaces"] < BAR_MIN_SPACES or bar["share"] < BAR_SHARE_MIN:
        return None
    from . import rhythm as _rh
    from .. import page_beams as _PB
    cell = ev.subject.at(Kind.CELL)
    strokes = _PB.live_rows(ev, cell, ev.rows(Q.BEAM_STROKE, scope=Scope.SELF_AND_ANCESTORS, subject=cell))
    ink = {}
    for r in ev.rows(Q.BEAM_STROKE_INK, scope=Scope.SELF_AND_ANCESTORS, subject=cell):
        bid = (r.detail or {}).get("beam_row_id")
        if bid:
            ink[bid] = r
    head = (float(x), float(y), float(w), float(h))
    best = None
    for s in strokes:
        sbox = _rh._xywh(s)
        row = ink.get(s.id)
        if sbox is None or row is None:
            continue
        d = row.detail or {}
        th = d.get("thickness_spaces")
        if th is None or not (BEAM_THICKNESS_SPACES[0] <= float(th) <= BEAM_THICKNESS_SPACES[1]):
            continue
        ends = d.get("end_stems") or ()
        if not any(isinstance(e, dict) and e.get("found") for e in ends):
            continue
        cover = _rh._covered_fraction(head, [sbox])
        if cover >= COVER_MIN and (best is None or cover > best[0]):
            best = (cover, s, row, float(th))
    if best is None:
        return None
    cover, s, row, th = best
    detail["beam_piece"] = {"stroke": s.id, "cover": round(cover, 3), "by": "ink_bar", "bar_spaces": round(bar["length_spaces"], 2),
                            "beam_thickness_spaces": round(th, 3), "own_ink_bar_share": round(bar["share"], 3)}
    return _margins.attach(
        Ruling(value=True, reason="is_a_beam_piece", used=(box_row.id, s.id, row.id, gs.id), detail=detail),
        margin=cover - COVER_MIN, axis="beam_cover_fraction", unit="fraction of the box inside the beam stroke", band=None,
        would_choose=(True,))
