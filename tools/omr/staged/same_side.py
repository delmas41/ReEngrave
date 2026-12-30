"""ROADMAP 2.730 rule 1 -- TWO NOTES A STEP APART ON THE SAME SIDE OF ONE STEM ARE NEVER BOTH WRITTEN (switch
`OMR_SAME_SIDE_STEP_NEVER_BOTH`, default OFF). STAGED, applied at EXPORT, where it is known which notes are about to be written.

THE RULE (Sean 2026-12-22 *"Never 2 notes on the same side that close to each other"*, 2026-09-30 a second always stands on opposite sides of
the stem; the join to our two-or-three-head cases is ours):
    Two notes a line-and-space apart stand on opposite sides of their stem. Where three heads stand on one side of one stem, each a step from
    the next, the middle one is not there: it is folded into the head above it and never written a second time. Where only two stand so, one
    of them is wrong and we cannot say which: both are written blue.
    NEVER heads on opposite sides of the stem; NEVER heads a third apart; NEVER a head with no stem (the side is unknown); NEVER a head whose
    pitch is not decided. The rule never changes a note's pitch.

WHAT IS READ FROM WHERE. Side and stem: `Q.HEAD_STEM` (the page stem number and the side of it the head's own INK stands on, from
`Q.NOTE_STEM_AT`). Step: the written pitch (`Q.PITCH`), whose place came from the ledger ink, the half-note reader or the head's ink where one
read it, else from the box's row (the report of lane 2.730 says which). Which of three is the false one: the step between the other two, and
the ink count already filed by GATHER (`crowded`, three boxes on the ink of two heads; the half-note reader's two heads) is recorded beside it.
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
    """`OMR_SAME_SIDE_STEP_NEVER_BOTH`, OFF by default (allow-list: 1, true, yes, on)."""
    return os.environ.get(ENV, "0").strip().lower() in ("1", "true", "yes", "on")


def diatonic(pitch: Any) -> Optional[int]:
    """Pure. The line-or-space number of a written pitch name ('Eb4', 'E-14' as the record spells it, 'F5'): letter and octave only."""
    m = re.match(r"^([A-G]).*?(\d)$", str(pitch or ""))
    return None if m is None else 7 * int(m.group(2)) + _LETTERS.index(m.group(1))


def read_heads(heads: Sequence[Dict[str, Any]]) -> Tuple[Dict[str, str], Dict[str, str], Dict[str, Dict[str, Any]]]:
    """Pure. `heads`: {key, group, step, pitch} where `group` is (bar, page stem, side of it). Returns (folded {middle: keeper},
    blue {head: partner}, facts {middle: {...}}). Runs of CONSECUTIVE steps only: three in a row fold the middle step, a run of two (or of
    four or more, where no one middle can be named) is written blue, every head of it."""
    by_group: Dict[Any, List[Dict[str, Any]]] = {}
    for h in heads:
        by_group.setdefault(h["group"], []).append(h)
    folded: Dict[str, str] = {}
    blue: Dict[str, str] = {}
    facts: Dict[str, Dict[str, Any]] = {}
    for group in sorted(by_group, key=str):
        hs = sorted(by_group[group], key=lambda h: (h["step"], h["key"]))
        steps = sorted({h["step"] for h in hs})
        runs: List[List[int]] = []
        for s in steps:
            if runs and s - runs[-1][-1] == 1:
                runs[-1].append(s)
            else:
                runs.append([s])
        for run in runs:
            at = {s: [h for h in hs if h["step"] == s] for s in run}
            if len(run) == 3:
                lo, mid, hi = run
                keeper = at[hi][0]["key"]
                for h in at[mid]:
                    folded[h["key"]] = keeper
                    facts[h["key"]] = {"between": [at[lo][0]["pitch"], at[hi][0]["pitch"]], "keeper": keeper}
            elif len(run) >= 2:
                for i, s in enumerate(run):
                    other = at[run[i + 1] if i + 1 < len(run) else run[i - 1]][0]
                    for h in at[s]:
                        blue[h["key"]] = other["key"]
    return folded, blue, facts


def heads_of(rec: Any, bar: Any, detections: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The written heads of one bar (the detections about to be written) as `read_heads` takes them: the written pitch, and the page stem and side
    of it the head's ink stands on (`Q.HEAD_STEM`). A head with no decided stem, side or pitch is left out: not asked."""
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
        out.append({"key": sub, "group": (bar, d["note_stem"], d["side"]), "step": step, "pitch": det.get("pitch")})
    return out
