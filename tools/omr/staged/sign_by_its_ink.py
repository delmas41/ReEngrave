"""ROADMAP 2.638 -- A SIGN SEEN AND NOT TIED TO A NOTE: KEEP ITS READING, TIE IT BY ITS OWN INK, WRITE THE NOTE BLUE
(flag `OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE`, LANDED ON 2026-12-24, deny-list: unset is ON). STAGED: GATHER files the reading (`gather.gather_sign_own_ink`, the
pure parts here); ADJUDICATE ties it (`adjudicators/sign_by_its_ink.adjudicate_sign_by_its_ink`); EXPORT writes the note blue
(`export.sign_by_its_ink_guess_of`). With the flag off (`0`/`false`/`no`/`off`) NOTHING is filed or written differently.

THE RULE, as a musician says it (Sean 2026-12-24 "Yes, blue" and "Yes, open it"; 2026-12-22 "accidentals should go with notes not proximity to
staff lines"): A SHARP, FLAT OR NATURAL WHOSE OWN INK WE CAN READ GOES WITH THE NOTE OF ITS OWN BAR THAT STANDS LEVEL WITH IT, JUST AFTER IT; WHERE
THAT NOTE IS WRITTEN WITHOUT IT, THE NOTE IS A GUESS (BLUE) CARRYING BOTH READINGS, WITH THE SIGN AND WITHOUT.
  "its own ink we can read" = the family reader (`accidental_family.family_row`, the strokes) names a sharp, flat or natural, on the box or on ONE
     body or ONE gap-parted piece of the ink inside it (a stacked pair of signs read one at a time); "level" = its body (a flat's bowl, the square
     of a sharp or natural: the font's anchor on the INK's own box) stands on the same line or space as the note, counted on the five lines AT THE
     SIGN'S OWN x (`stroke_map.LocalStaff`, never a staff-wide value); "the note" = the line or space it is written at (its ledger lines for a
     far note, its ink place where filed, `head_place_ink`).
NEVERS (each a control in tools/omr/tests/test_sign_by_its_ink_2638.py, built from real judged marks):
  - ink that does not READ as a sharp, flat or natural is never a sign here -- a rest, a stem, a beam joint; and the reader's silence ("no upright",
    "cannot tell") is never taken as "not a sign" either: such a mark is only left as it is today and counted (`READ_KINDS`);
  - never a note on another staff (only the sign's own bar of its own staff; a sign another staff owns is not this rule's);
  - never a note the sign already agrees with (EXPORT writes nothing new where the sign's kind gives the written pitch);
  - never a note another sign is already tied to (one note, one sign);
  - never a place taken by halving a box: a piece is read only where the INK parts (an empty row, or two ink bodies), never at a box's middle;
  - never "every head the box spans" (no fallback when the ink cannot say which note);
  - a fused stacked column (two signs in one ink body with no empty row between) reads no kind and stays exactly as it is today.
NUMBERS beside the rule, each in the page's own staff space: a piece is a sign-sized body when it is at least `PIECE_MIN_H_SP` tall and at most
`PIECE_MAX_W_SP` wide (one accidental is 2.4-2.8 spaces tall and under one space wide in the font, SMuFL); "level" is within `LEVEL_STEPS` of a
line or space (half of one line-or-space: the same line or space and no other); "just after" is the existing reach `ownership._ACC_MAX_DX_SPACES`.
"""
from __future__ import annotations

import os
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE"
REASON = "sign_read_by_its_ink"
RULE_WORDS = "a sign read by its own ink goes with the note level with it, just after it"
#: only a POSITIVE read of a kind counts as a sign (Probe CE r2: "no upright" was 9 | 2 REAL signs on ledger lines)
READ_KINDS = ("flat", "natural", "sharp")
ALTERATION_OF_KIND = {"flat": "b", "natural": "natural", "sharp": "#"}
#: a piece of the box's ink is read as one sign when it is at least this tall and at most this wide (staff spaces; Probe CE r2's sizes)
PIECE_MIN_H_SP = 1.3
PIECE_MAX_W_SP = 1.4
#: an ink body counts as the box's when at least this share of its own box lies inside the detector box (a neighbour's ink does not)
BODY_IN_BOX_MIN = 0.3
#: a body smaller than this (square spaces) is a speck, not a mark
BODY_MIN_AREA_SP2 = 0.15
#: the same line or space: within half of one line-or-space step
LEVEL_STEPS = 0.5
#: two heads within this many spaces of the nearest in x stand in one column (a chord, or one note boxed twice)
COLUMN_DX_SP = 0.5


def enabled() -> bool:
    """`OMR_SIGN_READ_BY_ITS_INK_GOES_WITH_ITS_NOTE` (ROADMAP 2.638), LANDED ON 2026-12-24: unset and empty are ON; only 0/false/no/off disable."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def piece_boxes(erased_ink: Any, box: Sequence[float], sp: float) -> List[Tuple[str, List[float]]]:
    """The pieces of the box's OWN ink that may each be one sign: ("body", box) for each ink body inside the box that is sign-sized, and
    ("gap", box) for each part of the box's ink between EMPTY rows (only where there are two or more). `erased_ink` = bool array, True = ink, of
    the cell's staff-erased raster; `box` = the detector box (canonical cell px, x0 y0 x1 y1) -- only where to look. Never a cut at a box's
    middle: a piece exists only where the ink itself parts."""
    import cv2
    import numpy as np
    E = np.asarray(erased_ink, dtype=bool)
    if E.ndim != 2 or sp <= 0:
        return []
    H, W = E.shape
    x0, y0, x1, y1 = [int(round(float(v))) for v in box]
    a0, a1, b0, b1 = max(0, x0), min(W, x1), max(0, y0), min(H, y1)
    if a1 <= a0 or b1 <= b0:
        return []
    out: List[Tuple[str, List[float]]] = []
    n, lab, st, _c = cv2.connectedComponentsWithStats(E.astype(np.uint8), 8)
    ids = sorted(set(np.unique(lab[b0:b1, a0:a1]).tolist()) - {0})
    for i in ids:
        bx, by, bw, bh, area = (int(v) for v in st[i])
        if area < BODY_MIN_AREA_SP2 * sp * sp:
            continue
        ix = max(0, min(bx + bw, x1) - max(bx, x0))
        iy = max(0, min(by + bh, y1) - max(by, y0))
        if ix * iy < BODY_IN_BOX_MIN * bw * bh:
            continue
        if bh / sp >= PIECE_MIN_H_SP and bw / sp <= PIECE_MAX_W_SP:
            out.append(("body", [float(bx), float(by), float(bx + bw), float(by + bh)]))
    base = max(0, int(y0 - 0.5 * sp))
    prof = E[base:min(H, int(y1 + 0.5 * sp)), a0:a1].sum(axis=1)
    segs: List[List[float]] = []
    s0 = None
    for i, v in enumerate(list(prof) + [0]):
        if v > 0 and s0 is None:
            s0 = i
        if v == 0 and s0 is not None:
            if (i - s0) / sp >= PIECE_MIN_H_SP:
                segs.append([float(x0), float(base + s0), float(x1), float(base + i)])
            s0 = None
    if len(segs) > 1:
        out += [("gap", s) for s in segs]
    return out


def place_on_its_lines(ink_box: Sequence[float], kind: str, lines: Sequence[float]) -> Optional[float]:
    """The line or space the sign's body stands at, counted on the five lines at its own x: 0 the top line, 1 the space below it, ... 8 the
    bottom line (negative above, past 8 below). The body is the font's anchor on the INK's own box (`accidental_family.anchor_fraction`: a flat's
    bowl, a sharp's or natural's square). None where the kind has no anchor or the lines are not five."""
    from . import accidental_family as AF
    fr = AF.anchor_fraction(kind)
    if fr is None or len(lines) != 5:
        return None
    half = (float(lines[4]) - float(lines[0])) / 8.0
    if half <= 0:
        return None
    y = float(ink_box[1]) + (float(ink_box[3]) - float(ink_box[1])) * fr
    return (y - float(lines[0])) / half


def readings(fam: Optional[Dict[str, Any]], pieces: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The readings of a sign's own ink that name a kind: the family reading of the whole mark where it names one, else each piece's that does.
    Each `{seed, kind, ink_box, place}`. Empty where the ink names no kind (left as today, counted -- never "not a sign")."""
    if fam and fam.get("type") in READ_KINDS and fam.get("place") is not None:
        return [{"seed": "mark", "kind": fam["type"], "ink_box": list(fam["box"]), "place": fam["place"]}]
    return [{"seed": p["seed"], "kind": p["type"], "ink_box": list(p["box"]), "place": p["place"]}
            for p in pieces if p.get("type") in READ_KINDS and p.get("place") is not None]


def gather_reading(fam: Optional[Dict[str, Any]], piece_fams: Sequence[Tuple[str, Dict[str, Any]]],
                   lines_at: Callable[[float], Sequence[float]]) -> Dict[str, Any]:
    """GATHER: what the sign's own ink read, for the row (`Q.SIGN_OWN_INK`). `fam` = the family reading of the whole mark (or None: an absorbed
    box gets none at GATHER today); `piece_fams` = [(seed, family_row of that piece)], read only where the whole mark names no kind; `lines_at(x)`
    = the five lines at x (canonical, the pipeline's own `LocalStaff`). Files; decides nothing."""
    def one(f: Dict[str, Any]) -> Dict[str, Any]:
        b = [float(v) for v in f["box"]]
        ln = [float(v) for v in lines_at((b[0] + b[2]) / 2.0)]
        pl = place_on_its_lines(b, f["type"], ln) if f.get("type") in READ_KINDS else None
        return {"type": f.get("type"), "why": f.get("why"), "margin": f.get("margin"), "box": [round(v, 1) for v in b],
                "lines": [round(v, 1) for v in ln], "place": None if pl is None else round(pl, 3)}
    whole = one(fam) if fam else None
    pieces = [{"seed": s, **one(f)} for s, f in piece_fams] if not (whole and whole["type"] in READ_KINDS) else []
    reads = readings(whole, pieces)
    return {"family": whole, "pieces": pieces, "reads": reads}


def note_for(read: Dict[str, Any], heads: Sequence[Dict[str, Any]], sp: float, max_dx_sp: float) -> List[str]:
    """ADJUDICATE, pure: the note(s) a sign reading goes with -- the heads of its own bar (`heads`: `{key, x0, x1, step}`, canonical px, `step`
    the line or space each is WRITTEN at) that stand LEVEL with the sign's body (`LEVEL_STEPS`), to the right of it within `max_dx_sp` spaces, in
    the NEAREST column only (just after it; a chord's two heads at one place, or one note boxed twice, are one column). Empty where none."""
    pl = read.get("place")
    if pl is None:
        return []
    ix1 = float(read["ink_box"][2])
    lev = []
    for h in heads:
        if h.get("step") is None or float(h["x1"]) < ix1:
            continue
        dx = max(0.0, float(h["x0"]) - ix1)
        if dx / sp > max_dx_sp:
            continue
        if abs(float(h["step"]) - float(pl)) <= LEVEL_STEPS:
            lev.append((dx, h["key"]))
    if not lev:
        return []
    lev.sort()
    first = lev[0][0]
    return [k for dx, k in lev if dx - first <= COLUMN_DX_SP * sp]
