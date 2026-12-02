"""A key change printed after the start of a line -- ROADMAP 2.380, flag `OMR_KEY_CHANGE_MIDLINE` (default ON since 2026-12-02). STAGED.

THE RULE, as a musician says it: a key change printed inside a line is a tight group of sharps or flats in their fixed order, on the
lines and spaces that order puts them, sometimes after the naturals that cancel the old key; it stands at the opening of a bar, before
the bar's first note, on every staff of the system at that bar (most staves is enough). From that bar on the staff is in the new key,
until the next printed change. NEVER: an accidental standing on a note is a key; a single sharp before a note is a key; a group out of
order is forced into a key (it is unread, and the notes after it are marked).

Where each part lives (CLAUDE §3):
  * GATHER (`gather_key_change`): per system, per bar after the first, per staff -- the key-shaped boxes standing in the bar's opening,
    read as a group (`read_group`: shape from the class, step against the staff's lines AT the mark, the fixed order checked against every
    clef's slot table). Files one `Q.KEY_CHANGE_GROUP` row per staff per bar on the SYSTEM (decides nothing), and a `Q.CLAIMED_AREA`
    key claim, standing READ, for a group read clean (its ink is the key's).
  * ADJUDICATE (`adjudicators/key_change.adjudicate_key_change`): per system, which bars change key and, per staff, the key from there:
    read (its own group read clean, a majority of staves read one), guessed (its own group shown but not clean, and the system read ONE
    count), unread (a group stands there and cannot be read), none_printed (the staff shows nothing at a bar most staves change).
  * EVALUATE (`consequences.respell_accidental`): a note after a read/guessed change takes the NEW key's alterations; after an unread one
    it takes none from the old key.
  * EXPORT: `<key>` written at the bar of change; a red "key?" on every bar after an unread change (never the old key silently), blue
    "key" on a guessed one.

CONVENTION ASSUMED (page-facts §2: "only a clef stands before the key accidentals", the fixed order, "a key change ... is printed at one
bar on every staff of the system", "cancelling accidentals at a key change are part of the key signature", "a transposing instrument
prints its own written key"). WHAT WOULD FALSIFY IT: a mid-line group read clean on most staves that Sean reads as notes' accidentals.
NOT CONFIRMED beyond Brahms p10 (the one mid-line change on the two acceptance plates).
"""
from __future__ import annotations

import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

ENV = "OMR_KEY_CHANGE_MIDLINE"


def enabled() -> bool:
    """`OMR_KEY_CHANGE_MIDLINE` (ROADMAP 2.380), default ON since 2026-12-02 (`0`/false/no/off switches it off)."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


#: the four clefs whose slot tables are asked (the order fit is asked once per clef, as `gather_key_signature` does)
BASE_CLEFS = ("treble", "bass", "alto", "tenor")
#: successive marks of ONE group: the gap between one mark's right edge and the next one's left edge, in staff spaces (a group is tight;
#: `key_slots.RUN_GAP_SPACES` is the same bound centre to centre)
GROUP_GAP_SPACES = 1.2
#: a mark's measured step against its fixed slot (`key_object.POS_TOL_STEPS`, the fitter's residual)
POS_TOL_STEPS = 0.6
#: a mark this close (spaces) to the bar's first note, at that note's height, is the note's own accidental, never the key's
NOTE_OWN_ACC_SPACES = 1.0

KEY_SHAPES = {"keySharp": "#", "keyFlat": "b", "keyNatural": "n",
              "accidentalSharp": "#", "accidentalFlat": "b", "accidentalNatural": "n"}
NOTE_PREFIXES = ("notehead", "rest")
#: the opening is looked at from this far left of the detector's first key-shaped box (a mark it missed may stand one slot before it;
#: Brahms p10: the repeat's dots stand ~1.9 spaces left of the first natural)
LOOK_LEFT_SPACES = 1.5


def shape_of(cls: str) -> Optional[str]:
    return KEY_SHAPES.get(str(cls))


def _fits(steps: Sequence[float], acc: str, clef: str) -> Optional[List[float]]:
    """The residuals of `steps` (the marks' pitch steps, in order) against `clef`'s first len(steps) slots for `acc`, or None (no table)."""
    from .key_object import expected_step
    out = []
    for j, s in enumerate(steps, 1):
        e = expected_step(clef, acc, j)
        if e is None:
            return None
        out.append(round(float(s) - e, 2))
    return out


def mark_shape(m: Dict[str, Any]) -> Optional[str]:
    """What ONE mark is: its INK's shape where the ink reads clear (flat / sharp / natural); where an accidental-sized piece stands but
    its shape is unclear, the detector's class; where NO accidental-sized piece stands under it (`unread`: a barline's dots, a stem), it
    is no accidental, whatever the box says -- the box says where to look, the ink says what it is (CLAUDE §4). None = not read."""
    ink = str(m.get("shape_ink"))
    if ink == "unread":
        return None
    got = {"flat": "b", "sharp": "#", "natural": "n"}.get(ink)
    return got or shape_of(m.get("cls") or "")


def drop_twins(marks: Sequence[Dict[str, Any]], spacing: float) -> List[Dict[str, Any]]:
    """Two marks measured on the SAME ink (one step, one x: the detector boxed one accidental twice) are one mark (PURE); the first kept."""
    sp = float(spacing)
    out: List[Dict[str, Any]] = []
    for m in marks:
        if any(q.get("step") is not None and m.get("step") is not None and abs(float(q["step"]) - float(m["step"])) <= 0.3
               and abs(float(q["box"][0]) - float(m["box"][0])) <= 0.5 * sp for q in out):
            continue
        out.append(m)
    return out


def read_group(marks: Sequence[Dict[str, Any]], spacing: float) -> Dict[str, Any]:
    """Read ONE staff's group at the opening of one bar (PURE). `marks`: in x order, each `{id, cls, box, step, h, shape_ink}` -- `step`
    is the ink centre's distance below the top line in steps measured locally (`key_object.measure_tail_box`), `shape_ink` its ink shape
    (flat|sharp|natural|unclear|unread), `cls` the detector's class where a box stands on it (None for ink alone). Returns `{clean, why,
    naturals, acc, count, fifths, fits, members}`: `clean` when the group is naturals (optional) then one kind of accidental, tight, and
    every mark stands on its fixed slot under at least one clef."""
    from .key_object import glyph_offset_steps
    sp = float(spacing)
    out: Dict[str, Any] = {"clean": False, "members": [m["id"] for m in marks], "naturals": 0, "acc": None, "count": 0,
                           "fifths": None, "fits": [], "residuals": {}}
    if not marks:
        out["why"] = "no_marks"
        return out
    if len(marks) < 2:
        # ONE sharp, flat or natural alone is the shape of a note's accidental: never read as a key
        out["why"] = "too_few_marks"
        return out
    shapes = [mark_shape(m) for m in marks]
    if any(sh is None for sh in shapes):
        out["why"] = "a_mark_unread"
        return out
    out["ink_over_class"] = [m["id"] for m, sh in zip(marks, shapes) if shape_of(m.get("cls") or "") not in (None, sh)]
    for a, b in zip(marks, marks[1:]):
        if (float(b["box"][0]) - float(a["box"][2])) / sp > GROUP_GAP_SPACES:
            out["why"] = "not_a_tight_group"
            return out
    n_nat = 0
    while n_nat < len(shapes) and shapes[n_nat] == "n":
        n_nat += 1
    rest = shapes[n_nat:]
    if any(s not in ("#", "b") for s in rest) or len(set(rest)) > 1:
        out["why"] = "out_of_order"          # a natural after a sharp, or sharps and flats mixed
        return out
    acc = rest[0] if rest else None
    if n_nat > 7 or len(rest) > 7:
        out["why"] = "too_many_marks"
        return out
    pitch_steps = [float(m["step"]) + glyph_offset_steps(s, float(m.get("h") or 0.0)) if s == "b" else float(m["step"])
                   for m, s in zip(marks, shapes)]
    fits, resid = [], {}
    for clef in BASE_CLEFS:
        r_acc = _fits(pitch_steps[n_nat:], acc, clef) if acc else []
        if r_acc is None:
            continue
        r_nat = None
        if n_nat:
            for old in ("b", "#"):                          # the naturals cancel the old key, in ITS fixed order
                if old == acc:
                    continue
                rn = _fits(pitch_steps[:n_nat], old, clef)
                if rn is not None and all(abs(v) <= POS_TOL_STEPS for v in rn):
                    r_nat = rn
                    break
            if r_nat is None:
                rn = _fits(pitch_steps[:n_nat], "b" if acc == "#" else "#", clef)
                resid[clef] = {"naturals": rn, "acc": r_acc}
                continue
        resid[clef] = {"naturals": r_nat, "acc": r_acc}
        if all(abs(v) <= POS_TOL_STEPS for v in r_acc):
            fits.append(clef)
    out.update(naturals=n_nat, acc=acc, count=len(rest), fits=fits, residuals=resid,
               fifths=(len(rest) if acc == "#" else -len(rest)) if acc else 0)
    if not fits:
        out["why"] = "off_the_fixed_slots"
        return out
    out["clean"] = True
    out["why"] = "read"
    return out


def ink_pieces(binary: Any, lines: Sequence[float], spacing: float, x0: float, x1: float) -> List[Tuple[float, float, float, float]]:
    """The accidental-sized ink pieces between x0 and x1 on one staff (page px; the `key_object.staff_run` size / fill / level tests,
    without its chain from a clef). PURE."""
    from . import key_object as KO
    from . import meter_object as MO
    if binary is None or getattr(binary, "ndim", 0) != 2 or len(lines) < 5 or not spacing:
        return []
    H, W = binary.shape
    sp = float(spacing)
    ly = [float(v) for v in lines]
    a, b = max(0, int(round(x0))), min(W, int(round(x1)))
    y0, y1 = max(0, int(round(ly[0] - KO.BAND_SPACES * sp))), min(H, int(round(ly[-1] + KO.BAND_SPACES * sp)))
    if b - a < 4 or y1 - y0 < 8:
        return []
    thick = min(MO._line_thickness(binary, ly, a, b), 0.5 * sp)
    ink = MO._ink_without_bare_lines(binary, ly, y0, y1, a, b, thick)
    out = []
    for (px0, py0, px1, py1, area) in MO._pieces(ink):
        w, h = (px1 - px0) / sp, (py1 - py0) / sp
        if not (KO.ACC_W_SPACES[0] <= w <= KO.ACC_W_SPACES[1] and KO.ACC_H_SPACES[0] <= h <= KO.ACC_H_SPACES[1]):
            continue
        if area / float(max(1, (px1 - px0) * (py1 - py0))) < KO.ACC_FILL_MIN:
            continue
        cy = (py0 + py1) / 2.0 + y0
        if cy < ly[0] - KO.LEVEL_SPACES * sp or cy > ly[-1] + KO.LEVEL_SPACES * sp:
            continue
        out.append((float(px0 + a), float(py0 + y0), float(px1 + a), float(py1 + y0)))
    return out


def opening_window(boxes: Sequence[Tuple[str, str, Tuple[float, float, float, float]]], lines: Sequence[float],
                   spacing: float) -> Optional[Tuple[float, float, Optional[Tuple[float, float, float, float]]]]:
    """WHERE to look (PURE): from just left of the leftmost key-shaped detector box standing level with the staff to the bar's first note
    or rest right of it. `boxes`: (id, cls, page box). None where the detector drew no key-shaped box in the bar (nothing to look at).
    Returns (x_lo, x_hi, first note box or None)."""
    sp = float(spacing)
    top, bot = float(min(lines)), float(max(lines))
    level = [b for b in boxes if top - 2.0 * sp <= (b[2][1] + b[2][3]) / 2.0 <= bot + 2.0 * sp]
    keys = sorted((b for b in level if shape_of(b[1])), key=lambda b: b[2][0])
    if not keys:
        return None
    x_lo = keys[0][2][0] - LOOK_LEFT_SPACES * sp
    notes = sorted((b for b in level if str(b[1]).startswith(NOTE_PREFIXES) and b[2][0] > keys[0][2][0]), key=lambda b: b[2][0])
    first = notes[0][2] if notes else None
    x_hi = first[0] if first is not None else max(b[2][2] for b in keys) + 1.0 * sp
    return x_lo, x_hi, first


def same_mark(a: Sequence[float], b: Sequence[float]) -> bool:
    """Two rectangles on one mark: their overlap holds most (half) of the smaller one's area (PURE)."""
    ix = min(a[2], b[2]) - max(a[0], b[0])
    iy = min(a[3], b[3]) - max(a[1], b[1])
    if ix <= 0 or iy <= 0:
        return False
    sa = (a[2] - a[0]) * (a[3] - a[1])
    sb = (b[2] - b[0]) * (b[3] - b[1])
    return ix * iy >= 0.5 * max(1e-6, min(sa, sb))


def slot_step_range() -> Tuple[float, float]:
    """The highest and lowest staff step any key accidental (or cancelling natural) is printed at, over the four clefs' fixed orders
    (`key_signature_geometry.slot_positions`), one step of slack each way: a mark outside it is not a key's."""
    from .key_object import expected_step
    v = [expected_step(c, t, j) for c in BASE_CLEFS for t in ("#", "b") for j in range(1, 8)]
    v = [x for x in v if x is not None]
    return min(v) - 1.0 - POS_TOL_STEPS, max(v) + 1.0 + POS_TOL_STEPS


def opening_slots(pieces: Sequence[Tuple[float, float, float, float]],
                  boxes: Sequence[Tuple[str, str, Tuple[float, float, float, float]]], window: Tuple[float, float, Any],
                  spacing: float) -> List[Dict[str, Any]]:
    """The marks standing in the bar's opening (PURE), one per x slot: every ink piece and every key-shaped detector box inside the
    window, joined where they stand on one x (a box and the piece under it are one mark). `{id, cls, box}` in x order; `cls` is the
    detector's class where a box stands on the mark, else None (ink the detector never boxed). The bar's first note's own accidental
    (hugging the note, at its height) is no member."""
    sp = float(spacing)
    x_lo, x_hi, first = window
    cands = []
    for i, pb in enumerate(pieces):
        if pb[0] >= x_lo and pb[2] <= x_hi + 0.2 * sp:
            cands.append({"id": "ink:%d:%d" % (round(pb[0]), round(pb[1])), "cls": None, "box": list(pb)})
    for gid, cls, pb in boxes:
        if shape_of(cls) and pb[0] >= x_lo and pb[2] <= x_hi + 0.2 * sp:
            cands.append({"id": gid, "cls": cls, "box": list(pb)})
    cands.sort(key=lambda m: (m["box"][0] + m["box"][2]) / 2.0)
    slots: List[Dict[str, Any]] = []
    for m in cands:
        # one mark where a box and a piece (or two boxes) cover the same ink -- most of the smaller one inside the other, across AND up
        # and down: key accidentals are printed staggered, so two marks may stand at one x at different heights and are two marks
        prev = next((q for q in reversed(slots) if same_mark(q["box"], m["box"])), None)
        if prev is not None:
            if prev["cls"] is None and m["cls"] is not None:          # the detector's box names the mark; the ink piece is its body
                prev["id"], prev["cls"] = m["id"], m["cls"]
            elif m["cls"] is not None and prev["cls"] is not None and m["cls"] != prev["cls"]:
                prev.setdefault("twin_classes", []).append(m["cls"])
            continue
        slots.append(dict(m))
    if first is not None and slots:
        last = slots[-1]["box"]
        fy = (first[1] + first[3]) / 2.0
        if (first[0] - last[2]) / sp <= NOTE_OWN_ACC_SPACES and abs((last[1] + last[3]) / 2.0 - fy) <= 1.0 * sp:
            slots = slots[:-1]                                         # the first note's own accidental, never the key's
    return slots


# ── the ADJUDICATE verdict, read by EVALUATE and EXPORT ─────────────────────────────────────────────────────────────────────────────

def changes_for_staff(verdict_value: Any, staff: int) -> List[Dict[str, Any]]:
    """The changes of one staff from a `Q.KEY_CHANGE` system verdict value, in bar order: `{cell, x, state, fifths, cautionary}`."""
    out = []
    for ch in (verdict_value or {}).get("changes") or ():
        st = (ch.get("staves") or {}).get(str(staff))
        if st is None:
            continue
        out.append(dict(st, cell=int(ch["cell"]), x=ch.get("x"), cautionary=bool(ch.get("cautionary"))))
    return sorted(out, key=lambda c: c["cell"])


def in_force(changes: Sequence[Dict[str, Any]], cell: Optional[int], x: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """The last change standing at or before (cell, x) -- None where the header's key is in force. A cautionary change (at a line's end)
    governs no bar on this line."""
    got = None
    for c in changes:
        if c.get("cautionary") or cell is None:
            continue
        if c["cell"] < cell or (c["cell"] == cell and (x is None or c.get("x") is None or float(c["x"]) <= float(x))):
            got = c
    return got
