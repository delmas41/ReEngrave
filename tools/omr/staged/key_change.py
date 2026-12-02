"""A key change printed after the start of a line -- ROADMAP 2.380, flag `OMR_KEY_CHANGE_MIDLINE` (default OFF). STAGED.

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
    """`OMR_KEY_CHANGE_MIDLINE` (ROADMAP 2.380), default OFF (1/true/yes/on enables)."""
    return os.environ.get(ENV, "").strip().lower() in ("1", "true", "yes", "on")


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


def read_group(marks: Sequence[Dict[str, Any]], spacing: float) -> Dict[str, Any]:
    """Read ONE staff's group at the opening of one bar (PURE). `marks`: in x order, each `{id, cls, box, step, h, shape_ink}` -- `step`
    is the ink centre's distance below the top line in steps measured locally (`key_object.measure_tail_box`), `shape_ink` its ink shape
    (flat|sharp|natural|unclear|unread). Returns `{clean, why, naturals, acc, count, fifths, fits, members}`: `clean` when the group is
    naturals (optional) then one kind of accidental, tight, and every mark stands on its fixed slot under at least one clef."""
    from .key_object import glyph_offset_steps
    sp = float(spacing)
    out: Dict[str, Any] = {"clean": False, "members": [m["id"] for m in marks], "naturals": 0, "acc": None, "count": 0,
                           "fifths": None, "fits": [], "residuals": {}}
    if not marks:
        out["why"] = "no_marks"
        return out
    shapes = [shape_of(m["cls"]) for m in marks]
    ink_map = {"flat": "b", "sharp": "#", "natural": "n"}
    clash = [i for i, m in enumerate(marks) if ink_map.get(str(m.get("shape_ink"))) not in (None, shapes[i])]
    if clash:
        out["why"] = "ink_shape_disagrees_with_class"
        out["clash"] = [marks[i]["id"] for i in clash]
        return out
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
    if n_nat > 7 or len(rest) > 7 or (n_nat == 0 and len(rest) < 2):
        # ONE sharp or flat alone, with no cancelling naturals, is the shape of a note's accidental: never read as a key here
        out["why"] = "too_few_marks" if len(rest) < 2 else "too_many_marks"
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


def opening_marks(boxes: Sequence[Tuple[str, str, Tuple[float, float, float, float]]], lines: Sequence[float],
                  spacing: float) -> Tuple[List[Tuple[str, str, Tuple[float, float, float, float]]], Optional[Tuple[float, float, float, float]]]:
    """Which boxes of one bar stand in its OPENING (PURE): the key-shaped boxes left of the bar's first note or rest, level with the
    staff, minus a mark hugging that first note at its height (the note's own accidental). `boxes`: (id, cls, page box). Returns
    (marks in x order, the first note's box or None)."""
    sp = float(spacing)
    top, bot = float(min(lines)), float(max(lines))
    level = [b for b in boxes if top - 2.0 * sp <= (b[2][1] + b[2][3]) / 2.0 <= bot + 2.0 * sp]
    notes = sorted((b for b in level if str(b[1]).startswith(NOTE_PREFIXES)), key=lambda b: b[2][0])
    first = notes[0][2] if notes else None
    marks = [b for b in level if shape_of(b[1]) and (first is None or b[2][2] <= first[0] + 0.2 * sp)]
    marks.sort(key=lambda b: b[2][0])
    # de-duplicate twin boxes on one mark (two classes on one ink): keep the first of any pair overlapping by most of its width
    kept: List[Tuple[str, str, Tuple[float, float, float, float]]] = []
    for b in marks:
        if kept and b[2][0] < kept[-1][2][2] - 0.5 * (b[2][2] - b[2][0]):
            continue
        kept.append(b)
    if first is not None and kept:
        last = kept[-1][2]
        fy = (first[1] + first[3]) / 2.0
        if (first[0] - last[2]) / sp <= NOTE_OWN_ACC_SPACES and abs((last[1] + last[3]) / 2.0 - fy) <= 1.0 * sp:
            kept = kept[:-1]                                  # the first note's own accidental, never the key's
    return kept, first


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
