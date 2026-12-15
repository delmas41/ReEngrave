"""ROADMAP 2.553 -- THE SECOND READ (STAGED; the whole pipeline run twice, a mark at EXPORT). Flag `OMR_SECOND_READ`, default OFF.

THE RULE, as a musician would say it (Sean 2026-12-15, *"Build it"*): we read the page, then read it again with the page nudged
by a pixel; whatever the two readings write differently in the same place is written as the FIRST reading has it, in blue, as a
guess, carrying both readings as its candidates and the reason `second_read_differs`. What both readings write the same is left
exactly as the first reading marked it.

NEVER: a value changed by the second read (the doubt rides under its own key, `second_read`, which no decision of EXPORT reads:
only the colour and the carrier do, through `export.shown_guess`); a blue or red mark of the first read turned plain (a second read
of the same ink never confirms -- CLAUDE.md section 5, two witnesses off one raster); a note added from the second read (what only
the second read wrote is counted, never written); an item matched by id (by PLACE: page, system, staff, bar, onset, pitch, and the
written mark's own position -- `lane_report.pair_hosts`, twins exist); a bar's notes all turned blue because the bars do not line
up (such a bar is marked ONCE, on its first written note, with `second_read_bar_not_aligned`, and counted).

THE NUDGE (2.535, the only form that carries the signal -- 2.543 and 2.546 measured the cheap forms and they do not): every
INTERIOR barline edge of every system moves by `NUDGE_PX`; the system's own left and right edges stay. Everything after the
detector decides again on the moved crops. NOTHING IS REUSED from the first read: the second read is a whole second
`pipeline.run_staged` (OCR, staff finding and the roster included) -- nothing was proven independent of the nudge, so it runs twice.

WHICH KINDS ARE MARKED (step 0, from 2.535's saved reads on Sean's three pages; `benchmarks/second-read-2553-2026-12/FINDINGS.md`):
pitch (an accidental is part of it), value (type, dot, tuplet), rest, a note or rest only the first read wrote, a note that became a
rest, the printed accidental, the tie, the articulation. NOT marked: the slur (a differing slur is wrong barely more often than a
steady one: 1.4x-2.1x), the fermata, the hairpin, the ornament (no differing one is wrong on his pages), a beam or flag whose value
did not change (the drawing, not the value). Dynamics and words differ usefully (3.7x and more) but are written by the dynamics
writer another lane holds: they are COUNTED and listed in the report, not coloured, in this round.
"""
from __future__ import annotations

import collections
import contextlib
import os
import statistics
import time
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

ENV = "OMR_SECOND_READ"
#: x-1: the single nudge 2.535's saved reads separate best on Sean's three pages (step 0: wrong 0.385 against 0.035 steady, 37 of
#: the 100 hidden wrong things differ; x+1 0.319 / 0.039, 30)
NUDGE_PX = -1
RULE = "second_read_differs"
BAR_RULE = "second_read_bar_not_aligned"
STAGE = "SECOND_READ"

#: what a written note / rest carries that, when it differs between the two reads, makes the note blue (step 0)
MARKED_SUB = ("accidental", "tie", "articulation", "dot", "tuplet")
#: counted, never coloured (step 0: not separating, or the writer is fenced this round)
COUNTED_SUB = ("slur", "fermata", "ornament", "beam", "flag")
LOOSE_COUNTED = ("dynamic", "words", "wedge")


def enabled() -> bool:
    """Default OFF: unset, 0, false, no, off, empty disable."""
    return os.environ.get(ENV, "").strip().lower() not in ("", "0", "false", "no", "off")


@contextlib.contextmanager
def nudged_cell_grid(dx: int = NUDGE_PX) -> Iterator[Dict[str, int]]:
    """Inside: every interior barline edge of every system's cell grid moved by `dx` px (`measure_extractor._measure_x_boundaries`,
    the one place a system's barline x become its cells; 2.535's wrap). The counter says how many edges moved (a control: 0 means the
    nudge never reached the grid)."""
    from tools.omr import measure_extractor as ME
    orig = ME._measure_x_boundaries
    n = {"calls": 0, "edges_moved": 0}

    def nudged(barlines, staves, *, counts=None):
        b = orig(barlines, staves, counts=counts)
        n["calls"] += 1
        if len(b) < 2 or not dx:
            return b
        lo, hi = b[0][0], b[-1][1]
        out = []
        for x0, x1 in b:
            nx0 = x0 if x0 == lo else x0 + dx
            nx1 = x1 if x1 == hi else x1 + dx
            n["edges_moved"] += (nx0 != x0) + (nx1 != x1)
            out.append((nx0, nx1))
        return out

    ME._measure_x_boundaries = nudged
    try:
        yield n
    finally:
        ME._measure_x_boundaries = orig


# ───────────────────────────── what each read WROTE ─────────────────────────────

def written_symbols(result: Dict[str, Any]) -> Dict[str, Any]:
    """The read's own written file as symbols with places (`lane_report.parse_symbols` over a traced export). The export is the
    plain one: `result` carries no `second_read` yet."""
    from . import export as E
    from . import lane_report as LR
    assert "second_read" not in result, "the written symbols of a read are taken before any second-read mark"
    with LR.traced_export():
        xml, _report = E.to_musicxml(result)
    return LR.parse_symbols(xml, LR.glyph_boxes(result["record"]["observations"]))


def _tolerance(hosts: Sequence[dict]) -> float:
    """Half a head: the second pairing round's distance, from the page's own written note heads (never a constant)."""
    hs = [h["box"][3] - h["box"][1] for h in hosts if h.get("kind") == "note" and h.get("box")]
    return 0.5 * statistics.median(hs) if hs else 0.0


def _summary(h: Optional[dict]) -> Optional[Dict[str, Any]]:
    if h is None:
        return None
    return {"kind": h["kind"], "pitch": h.get("pitch"), "type": h.get("type"),
            "sub": {k: list(v) for k, v in sorted((h.get("sub") or {}).items()) if k in MARKED_SUB and v}}


def _what_differs(a: dict, b: Optional[dict]) -> Tuple[List[str], List[str]]:
    """(marked kinds, counted-only kinds) that differ between the first read's host `a` and its partner `b` (None: no partner)."""
    if b is None:
        return ["written_only_in_first_read"], []
    if a["kind"] != b["kind"]:
        return ["note_or_rest"], []
    marked, counted = [], []
    if a["kind"] == "note" and a.get("pitch") != b.get("pitch"):
        marked.append("pitch")
    if a.get("type") != b.get("type"):
        marked.append("value")
    sa, sb = a.get("sub") or {}, b.get("sub") or {}
    for k in sorted(set(sa) | set(sb)):
        if collections.Counter(sa.get(k, ())) == collections.Counter(sb.get(k, ())):
            continue
        (marked if k in MARKED_SUB else counted).append(k)
    return marked, counted


def _bar(h: dict) -> Optional[tuple]:
    from . import lane_report as LR
    p = LR.place_of(h)
    return p[:4] if p else None


def compare(first: Dict[str, Any], second: Dict[str, Any]) -> Dict[str, Any]:
    """Match the two reads' written files BY PLACE and list what the first read wrote that the second did not write the same.

    Returns `{marks: {first-read glyph key: guess}, bars: [...], counts: {...}, counted_only: [...]}`. A bar that cannot be lined up
    -- the second read wrote nothing at its place, or wrote it into another part or bar number -- is marked once and its items are
    not marked one by one."""
    from . import lane_report as LR
    oh, nh = first["hosts"], second["hosts"]
    tol = _tolerance(oh)
    pairs, lost, gained = LR.pair_hosts(oh, nh, tol)
    partner: Dict[int, int] = dict(pairs)

    # bars: where each read wrote each (page, system, staff, cell) -- the bar it went into in the file
    def bar_map(hosts):
        m: Dict[tuple, set] = collections.defaultdict(set)
        for h in hosts:
            k = _bar(h)
            if k is not None:
                m[k].add((h.get("part"), h.get("measure")))
        return m
    b1, b2 = bar_map(oh), bar_map(nh)
    unaligned: Dict[tuple, str] = {}
    for k, where in b1.items():
        if k not in b2:
            unaligned[k] = "nothing_written_there_in_second_read"
        elif where != b2[k]:
            unaligned[k] = "written_into_another_bar_in_second_read"

    marks: Dict[str, Dict[str, Any]] = {}
    counts: Dict[str, int] = collections.Counter()
    counted_only: List[Dict[str, Any]] = []
    bars: List[Dict[str, Any]] = []
    first_of_bar: Dict[tuple, int] = {}
    for i, h in enumerate(oh):
        k = _bar(h)
        if k in unaligned:
            j = first_of_bar.get(k)
            if j is None or (Fraction_or(h.get("onset")), h.get("cx") or 0) < (Fraction_or(oh[j].get("onset")), oh[j].get("cx") or 0):
                first_of_bar[k] = i
            continue
        b = nh[partner[i]] if i in partner else None
        marked, counted = _what_differs(h, b)
        for c in counted:
            counts["counted_only:" + c] += 1
            counted_only.append({"kind": c, "rg": h.get("rg"), "page": h.get("page"), "part": h.get("part"), "measure": h.get("measure")})
        if not marked or not h.get("rg"):
            continue
        for m in marked:
            counts["marked:" + m] += 1
        counts["notes_marked" if h["kind"] == "note" else "rests_marked"] += 1
        if h.get("blue"):
            counts["marked_already_blue"] += 1
        marks[h["rg"]] = {"stage": STAGE, "rule": RULE, "quantity": marked[0], "differs": marked,
                          "candidates": [{"read": "first", "value": _summary(h), "support": None},
                                         {"read": "second", "value": _summary(b), "support": None}],
                          "chosen": {"read": "first"},
                          "evidence": "the page read again with every interior barline edge nudged by a pixel"}
    for k, i in sorted(first_of_bar.items()):
        h = oh[i]
        why = unaligned[k]
        bars.append({"bar": list(k), "part": h.get("part"), "measure": h.get("measure"), "reason": why, "rg": h.get("rg")})
        counts["bars_not_aligned"] += 1
        if h.get("rg"):
            marks[h["rg"]] = {"stage": STAGE, "rule": BAR_RULE, "quantity": "bar", "differs": ["bar"], "reason": why,
                              "candidates": [{"read": "first", "value": "this bar as written", "support": None},
                                             {"read": "second", "value": why, "support": None}],
                              "chosen": {"read": "first"}}
    counts["second_read_only_hosts"] = sum(1 for j in gained if _bar(nh[j]) is not None)   # never written: no note is added
    # loose marks (dynamics, words, hairpins): a multiset per (kind, value, part, bar); counted and listed, never coloured this round
    def key(d):
        return (d["kind"], d["value"], d["part"], d["measure"])
    lo = collections.Counter(key(d) for d in first.get("loose", ()) if d["kind"] in LOOSE_COUNTED)
    ln = collections.Counter(key(d) for d in second.get("loose", ()) if d["kind"] in LOOSE_COUNTED)
    for kk, n in (lo - ln).items():
        counts["counted_only:" + kk[0]] += n
        counted_only.append({"kind": kk[0], "value": kk[1], "part": kk[2], "measure": kk[3], "first_only": n})
    return {"marks": marks, "bars": bars, "counts": dict(sorted(counts.items())), "counted_only": counted_only,
            "paired": len(pairs), "first_hosts": len(oh), "second_hosts": len(nh), "tolerance_px": round(tol, 2)}


def Fraction_or(onset: Any):
    from fractions import Fraction
    try:
        return Fraction(str(onset))
    except (TypeError, ValueError, ZeroDivisionError):
        return Fraction(0)


def attach(result: Dict[str, Any], diff: Dict[str, Any], **extra: Any) -> Dict[str, Any]:
    """Put the second read's doubts on the FIRST read's result. EXPORT shows them (`export.shown_guess`) only with the flag on."""
    result["second_read"] = dict(diff, nudge_px=NUDGE_PX, **extra)
    return result


def doubt_of(result: Dict[str, Any], glyph: str) -> Optional[Dict[str, Any]]:
    """The second read's doubt on one written note / rest of the first read, or None (always None with the flag off)."""
    sr = result.get("second_read")
    if not sr or not enabled():
        return None
    return (sr.get("marks") or {}).get(glyph)


def read_again(result: Dict[str, Any], read: Callable[[], Dict[str, Any]], dx: int = NUDGE_PX) -> Dict[str, Any]:
    """The second read: `read()` again (the same call that made `result`) inside the nudged grid; both written files compared by
    place; the doubts attached to `result` (the first read, which is what is written). Returns `result`."""
    t0 = time.time()
    with nudged_cell_grid(dx) as n:
        second = read()
    t1 = time.time()
    d = compare(written_symbols(result), written_symbols(second))
    del second
    return attach(result, d, edges_moved=n["edges_moved"], seconds_second_read=round(t1 - t0, 1),
                  seconds_compare=round(time.time() - t1, 1))
