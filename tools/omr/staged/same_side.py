"""ROADMAP 2.730 rule 1 -- TWO NOTES A STEP APART ON THE SAME SIDE OF ONE STEM ARE NEVER BOTH WRITTEN (switch
`OMR_SAME_SIDE_STEP_NEVER_BOTH`, default ON 2026-12-31 (Sean)). STAGED, applied at EXPORT, where it is known which notes are about to be written.

THE RULE (Sean 2026-12-22 *"Never 2 notes on the same side that close to each other"*, 2026-09-30 a second always stands on opposite sides of
the stem; the join to our two-or-three-head cases is ours):
    Two notes a line-and-space apart stand on opposite sides of their stem. Where three heads stand on one side of one stem, each a step from
    the next, the middle one is not there: it is folded into the head above it and never written a second time. So too where the ink of the two
    outer heads stands a third apart and a third box between them shares their ink. Where only two heads stand a step apart on one side, one of
    them is wrong and we cannot say which: both are written blue.
    NEVER heads on opposite sides of the stem; NEVER heads a third apart; NEVER a head with no stem (the side is unknown); NEVER on a step the
    head's own ink did not read (a place taken from its box is not a step). The rule never changes a note's pitch.

WHAT IS READ FROM WHERE (all ink). Side and stem: `Q.HEAD_STEM` (the page stem number and the side of it the head's ink stands on, from
`Q.NOTE_STEM_AT`). Step: the written pitch, counted only where the head's own ink read that place (`ink_read_the_place`). The two-heads
count: GATHER's `crowded` on `Q.HEAD_STEM` (three boxes on the ink of two heads).
"""
from __future__ import annotations

import os
import re
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ENV = "OMR_SAME_SIDE_STEP_NEVER_BOTH"
#: the count label of a folded middle head, and the blue rule's name
FOLDED_REASON = "same_side_middle"
GUESS_RULE = "two_notes_a_step_apart_on_one_side_of_the_stem"

_LETTERS = "CDEFGAB"


def enabled() -> bool:
    """`OMR_SAME_SIDE_STEP_NEVER_BOTH`, ON by default since 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(ENV, "").strip().lower() not in ("0", "false", "no", "off")


def diatonic(pitch: Any) -> Optional[int]:
    """Pure. The line-or-space number of a written pitch name ('Eb4', 'E-14' as the record spells it, 'F5'): letter and octave only."""
    m = re.match(r"^([A-G]).*?(\d)$", str(pitch or ""))
    return None if m is None else 7 * int(m.group(2)) + _LETTERS.index(m.group(1))


#: parts of a PITCH verdict's reason that name an ink reading of the head's place
_INK_PITCH_REASONS = ("second_look", "half_note_sits", "reowned_by_ledger")


def ink_read_the_place(rec: Any, sub: str) -> bool:
    """Did this head's OWN INK read the place its pitch is written at? Yes where its ledger lines placed it (`Q.NOTEHEAD_POSITION` decided),
    where the half-note reader read it (`Q.HALF_NOTE_HEAD_PLACE` decided), where the pitch names an ink second look, or where the head-place
    row carries an ink reading that is the row's own step. A place that is only the box's (`rounded` with no ink reading, or an ink reading
    that names another step, or "no reading of this head's ink fits") is not one."""
    from .head_place_ink import place_rows
    from .record import Q
    for q in (Q.NOTEHEAD_POSITION, Q.HALF_NOTE_HEAD_PLACE):
        v = rec.verdict(q, sub)
        if v is not None and v.get("outcome") == "decided" and v.get("value") is not None:
            return True
        if q == Q.NOTEHEAD_POSITION and v is not None:
            return False                # a far head whose ledger count refused: the pitch stands on its box
    pv = rec.verdict(Q.PITCH, sub)
    if pv is not None and any(t in str(pv.get("reason")) for t in _INK_PITCH_REASONS):
        return True
    for o in place_rows(rec.obs(Q.NOTEHEAD_STAFF_POSITION_INK, sub), rec.obs(Q.NOTEHEAD_STAFF_POSITION, sub)):
        d = o.get("detail") or {}
        if d.get("head_place_refused") == "no reading of this head's ink fits":
            return False
        if d.get("head_place_from_ink") is not None:
            return True
        for k in ("hole_ink_position", "ink_centre_position_float"):
            if isinstance(d.get(k), (int, float)) and int(round(d[k])) == d.get("rounded"):
                return True
    return False


def read_heads(heads: Sequence[Dict[str, Any]]) -> Tuple[Dict[str, str], Dict[str, str], Dict[str, Dict[str, Any]]]:
    """Pure. `heads`: {key, group, step, pitch, ink (its own ink read that step), two (the two heads GATHER's ink count names, or ())} where
    `group` is (bar, page stem, side of it). Returns (folded {middle: keeper}, blue {head: partner}, facts {middle: {...}}).
    First the ink count: a box sharing the ink of two others that stand a third apart, and written a step from each, is folded into the upper.
    Then the runs of CONSECUTIVE ink-read steps: three in a row fold the middle step, a run of two (or of four or more, where no one middle
    can be named) is written blue, every head of it."""
    by_group: Dict[Any, List[Dict[str, Any]]] = {}
    for h in heads:
        by_group.setdefault(h["group"], []).append(h)
    folded: Dict[str, str] = {}
    blue: Dict[str, str] = {}
    facts: Dict[str, Dict[str, Any]] = {}
    for group in sorted(by_group, key=str):
        hs = sorted(by_group[group], key=lambda h: (h["step"], h["key"]))
        by_key = {h["key"]: h for h in hs}
        for h in hs:
            pair = [by_key.get(k) for k in h.get("two") or ()]
            if len(pair) != 2 or None in pair or any(o["key"] in folded or not o["ink"] for o in pair):
                continue
            lo, hi = sorted(pair, key=lambda o: o["step"])
            if hi["step"] - lo["step"] == 2 and h["step"] == lo["step"] + 1:
                folded[h["key"]] = hi["key"]
                facts[h["key"]] = {"between": [lo["pitch"], hi["pitch"]], "keeper": hi["key"], "by": "two_heads_of_ink"}
        read = [h for h in hs if h["ink"] and h["key"] not in folded]
        runs: List[List[int]] = []
        for s in sorted({h["step"] for h in read}):
            if runs and s - runs[-1][-1] == 1:
                runs[-1].append(s)
            else:
                runs.append([s])
        for run in runs:
            at = {s: [h for h in read if h["step"] == s] for s in run}
            if len(run) == 3:
                lo, mid, hi = run
                keeper = at[hi][0]["key"]
                for h in at[mid]:
                    folded[h["key"]] = keeper
                    facts[h["key"]] = {"between": [at[lo][0]["pitch"], at[hi][0]["pitch"]], "keeper": keeper, "by": "three_steps"}
            elif len(run) >= 2:
                for i, s in enumerate(run):
                    other = at[run[i + 1] if i + 1 < len(run) else run[i - 1]][0]
                    for h in at[s]:
                        blue[h["key"]] = other["key"]
    return folded, blue, facts


def heads_of(rec: Any, bar: Any, detections: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The written heads of one bar (the detections about to be written) as `read_heads` takes them: the written pitch, the page stem and side
    of it the head's ink stands on (`Q.HEAD_STEM`), whether its ink read that place, and the two heads the ink count names. A head with no
    decided stem, side or pitch is left out: not asked."""
    from .record import Q
    out: List[Dict[str, Any]] = []
    for det in detections:
        sub = det.get("glyph")
        if det.get("category") != "notehead" or not sub:
            continue
        step = diatonic(det.get("pitch"))
        v = rec.verdict(Q.HEAD_STEM, sub)
        if step is None or v is None or v.get("outcome") != "decided":
            continue
        d = v.get("detail") or {}
        if d.get("note_stem") is None or d.get("side") not in ("left", "right"):
            continue
        out.append({"key": sub, "group": (bar, d["note_stem"], d["side"]), "step": step, "pitch": det.get("pitch"),
                    "ink": ink_read_the_place(rec, sub), "two": tuple((d.get("crowded") or {}).get("heads") or ())})
    return out
