"""ROADMAP 2.316 -- COUNT PRINTED NOTES AND ARCS, NOT DETECTOR BOXES. PATH: STAGED tooling. Reads, decides nothing, changes no verdict and no byte of
the exported file (the tapped export below is byte-identical to `export.to_musicxml` once its `rg=` stamps are removed; a test shows it).

WHY (the cause, from the 20261117-night read-out). Our measuring tools counted the detector's BOXES and called them notes and arcs:
  * "notes reaching file 9065/12039" divided the `<note>` elements in the file by every NOTEHEAD box the detector drew. Most boxes not written are a
    second box on a written note, a neighbouring staff's copy of one, or ink that is not a note at all (a barline, clef, key, bracket, dot), and the
    9065 itself counts a head twice where the file writes it twice (a unison's second voice, a condensed staff's doubled copy).
  * "ties and slurs not written" added boxes the page-arc pass REPLACED (`replaced_by_page_arc`, bookkeeping: the arc is written once, by its run)
    and boxes the old path retired, and never counted a page arc run that was read and not written.
The process lesson: a count of boxes is a count of the detector, not of the page; a figure that names a printed thing counts that thing (CLAUDE rule 7).

WHAT A NOTE IS HERE. One printed head. Every NOTEHEAD box is exactly one of (the identity is asserted, so a box cannot go missing):
  written                       the head is in the file (a pitched `<note>` carries its glyph key). A head written twice (unison second voice, condensed copy) is one note.
  written_as_a_rest             a head-shaped box the file writes as a rest (an eighth rest)                                  -- NOT a note
  dropped_at_render             placed, then left out when its bar was refused (a bar held out, an unread gap)             -- a candidate lost note
  duplicate_of_written          not written, and a WRITTEN head stands at its place (the same ink: a second box, a neighbouring staff's copy) -- NOT a note
  non_note_ink                  not written and refused as ink that is not a note (claimed by a barline/clef/key/bracket/word/dot, a rest, a beam
                                piece, an arc tail, a tremolo slash, a dynamic letter)                                     -- NOT a note
  duplicate_no_written_twin     refused as a duplicate of another box, but no written head stands there (a rest's twin, or the other copy is also
                                not written)                                                                              -- named apart, never a lost note
  candidate lost                every other unwritten head: boxes that overlap are ONE note, split by the exporter's own fate:
                                value_undecided / no_pitch / owned_no_twin / clipped / too_narrow / dropped_at_render / other.
"Candidate" because a note with no written twin and not claimed as other ink may still be a box on ink that is not a note (a crop-cut piece); a crop
look or Sean's tiles settle it, the count does not. The headline is `written / (written + candidate lost)`; the old box figure stays printed beside it.

ARCS. One arc is a page-ink RUN written once (or not), never a box. `arcs_count` counts: old-box refusals that are still refusals; page runs read
and not written, by reason; and names apart the boxes the page pass replaced / the old path retired (bookkeeping) and the unwitnessed runs (no detector
box agrees; the 2.274 gather measured about 4.8 fakes a page, so they are not called lost arcs).

CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: that boxes overlapping by `judged.boxes_overlap` (IoU >= 0.3, or a centre inside the other)
are one printed ink; a crop of a "duplicate" with no note under it would falsify it. NOT CONFIRMED beyond the Brahms p0 hand truth (a control).

    python3 -m tools.omr.staged.counted_marks record REC.record.json OUT.json     # load, tapped export, census (a big record loads big: ~12 GB for Brahms)
    python3 -m tools.omr.staged.counted_marks facts FACTS.json [OUT.json]         # census from a note-loss-funnel `extract.py` facts file
    python3 -m tools.omr.staged.counted_marks arcs REPORT.json                    # arcs row from an export report
"""
from __future__ import annotations

import collections
import contextlib
import json
import re
import sys
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

DERIVED_CHECK = True

# ───────────────────────────── 1. the fates ─────────────────────────────

#: the exporter's own refusal names for a head box that is a COPY of another box (`export._place_notes`)
DUPLICATE_FATES = frozenset({
    "mark_group_duplicate", "not_a_notehead:notehead_is_a_duplicate_box", "not_a_notehead:stacked_head_duplicate",
    "not_a_notehead:is_a_rest_twin", "not_a_notehead:belongs_to_a_nearer_staff", "not_a_notehead:head_cut_piece"})
#: refusals that say the ink is something else (the adjudicator named what); `claimed_by:*` is any earlier layer's claim
NON_NOTE_FATES = frozenset({
    "not_a_notehead:on_a_rest", "not_a_notehead:is_a_rest_shape", "ink_is_a_whole_rest", "not_a_notehead:is_a_beam_piece",
    "not_a_notehead:is_the_beam_at_a_stems_end", "not_a_notehead:is_the_flag_at_a_stems_end", "not_a_notehead:less_than_half_a_heads_ink",
    "not_a_notehead:is_an_arc_tail", "not_a_notehead:tremolo_slash_crosses_stem", "not_a_notehead:on_a_dynamic_letter"})
#: ROADMAP 2.360: the two refusals that are MIXED (a real head, or ink that is something else): they are non-note ONLY where the record shows the ink is a dot
#: the file attaches to a written note, or a rest the file writes (`note_census` `dot_boxes` / `rest_boxes`); otherwise they stay candidate-lost causes
MIXED_FATES = frozenset({"not_a_notehead:too_narrow", "not_a_notehead:clipped_fragment"})
WRITTEN_FATES = frozenset({"written", "written_relocated"})
VALUE_FATES = frozenset({"duration_narrowed", "chord_value_undecided", "duration_abstained"})

#: the cause names of a candidate lost note, in the order a cluster of boxes takes its name
LOST_CAUSES = ("value_undecided", "no_pitch", "dropped_at_render", "owned_no_twin", "clipped", "too_narrow", "other")


def fate_group(fate: Optional[str]) -> str:
    """`written` / `duplicate` / `non_note` / a LOST cause, for one exporter fate string. A fate not named here is `other` (a candidate), never dropped."""
    if fate in WRITTEN_FATES:
        return "written"
    if fate in DUPLICATE_FATES:
        return "duplicate"
    if fate in NON_NOTE_FATES or (isinstance(fate, str) and fate.startswith("not_a_notehead:claimed_by")):
        return "non_note"
    if fate in VALUE_FATES:
        return "value_undecided"
    if fate == "no_pitch":
        return "no_pitch"
    if fate == "owned_by_another_staff":
        return "owned_no_twin"
    if fate == "not_a_notehead:clipped_fragment":
        return "clipped"
    if fate == "not_a_notehead:too_narrow":
        return "too_narrow"
    return "other"


def non_note_kind(fate: Optional[str]) -> str:
    """What non-note ink a refusal names: `claimed_by:barline` -> `barline`, `on_a_rest` -> `rest`, ..."""
    f = str(fate)
    if f.startswith("not_a_notehead:claimed_by:"):
        return f.split(":", 2)[2]
    return {"not_a_notehead:on_a_rest": "rest", "not_a_notehead:is_a_rest_shape": "rest", "ink_is_a_whole_rest": "rest",
            "not_a_notehead:is_a_beam_piece": "beam", "not_a_notehead:is_the_beam_at_a_stems_end": "beam", "not_a_notehead:is_the_flag_at_a_stems_end": "flag", "not_a_notehead:less_than_half_a_heads_ink": "stem", "not_a_notehead:is_an_arc_tail": "arc",
            "not_a_notehead:tremolo_slash_crosses_stem": "tremolo", "not_a_notehead:on_a_dynamic_letter": "dynamic_letter"}.get(f, f)


# ───────────────────────────── 2. the places ─────────────────────────────

_CELL = 64.0           # px grid for the neighbour search (a head box is ~20-45 px at 600 dpi)


def _same_ink(a: Sequence[float], b: Sequence[float]) -> bool:
    from .judged import boxes_overlap
    return bool(boxes_overlap(a, b)[0])


class _Grid:
    """Boxes of one page bucketed on a coarse grid, so a neighbour search is not all-pairs."""

    def __init__(self) -> None:
        self.cells: Dict[Tuple[int, int, int], List[Tuple[str, Sequence[float]]]] = collections.defaultdict(list)

    def add(self, page: int, key: str, box: Sequence[float]) -> None:
        for gx in range(int(box[0] // _CELL), int(box[2] // _CELL) + 1):
            for gy in range(int(box[1] // _CELL), int(box[3] // _CELL) + 1):
                self.cells[(page, gx, gy)].append((key, box))

    def near(self, page: int, box: Sequence[float]) -> Iterator[Tuple[str, Sequence[float]]]:
        seen = set()
        for gx in range(int(box[0] // _CELL) - 1, int(box[2] // _CELL) + 2):
            for gy in range(int(box[1] // _CELL) - 1, int(box[3] // _CELL) + 2):
                for k, b in self.cells.get((page, gx, gy), ()):
                    if k not in seen:
                        seen.add(k)
                        yield k, b


# ───────────────────────────── 3. the census ─────────────────────────────

def note_census(heads: Dict[str, Dict[str, Any]], written_keys: Sequence[str], rest_keys: Sequence[str] = (), *,
                only_pages: Optional[Sequence[int]] = None, keep_lists: bool = False,
                dot_boxes: Sequence[Tuple[int, Sequence[float]]] = (), rest_boxes: Sequence[Tuple[int, Sequence[float]]] = (),
                claimed: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
    """Printed notes from the detector's head boxes.

    `heads`: `{glyph key: {"page": int, "box": [x0, y0, x1, y1], "fate": exporter fate or None}}` -- EVERY NOTEHEAD box of the record.
    `written_keys`: the glyph keys of the pitched `<note>` elements the file holds (a key may repeat: a head written twice).
    `rest_keys`: head boxes the file writes as a REST (an eighth rest drawn on a head-shaped box): not a note, not lost.
    `only_pages`: count only these pages (the boxes of the other pages still count as neighbours).
    `dot_boxes`: `(page, box)` of every augmentation dot the file ATTACHES to a written note (`attached_dot_boxes`); `rest_boxes`: `(page, box)` of every
    box the file writes as a rest. ROADMAP 2.360: a `too_narrow` / `clipped_fragment` box with no written twin that is the same ink as one of these is that dot or
    that rest, not a second note -- `non_note_ink` (`dot_of_a_written_note` / `rest_the_file_writes`). Any other too-narrow / clipped box stays a candidate.
    `claimed` (ROADMAP 2.371 part 4, `claimed_elsewhere`; None = as before): a too-narrow / clipped box whose ink another mark owns, or a later reader read,
    is `non_note_ink` (`ink_of:<what>`); 2.371 r2: what owns it is asked of every place a claim is filed (`ink_owner.InkOwners`).

    Returns `{"notes": {...}, "boxes": {...}, "by_page": {page: {...}}, "identity": {...}}`; see the module docstring. Raises `CensusError` when a box
    is in no bucket (the identity is an equality)."""
    wk = set(written_keys)
    rk = set(rest_keys) - wk
    pages = set(only_pages) if only_pages is not None else None
    written_grid = _Grid()
    for k, h in heads.items():
        if k in wk:
            if h.get("box"):
                written_grid.add(h["page"], k, h["box"])
    dot_grid, rest_grid = _Grid(), _Grid()
    for i, (pg_, b_) in enumerate(dot_boxes):
        dot_grid.add(pg_, "dot%d" % i, b_)
    for i, (pg_, b_) in enumerate(rest_boxes):
        rest_grid.add(pg_, "rest%d" % i, b_)
    bucket: Dict[str, str] = {}
    detail: Dict[str, str] = {}
    unwritten: List[str] = []
    for k, h in heads.items():
        if k in wk:
            bucket[k] = "written"
            continue
        if k in rk:
            bucket[k] = "written_as_a_rest"
            continue
        g = fate_group(h.get("fate"))
        if g == "written":
            bucket[k], detail[k] = "lost", "dropped_at_render"       # placed, then its bar was refused
            unwritten.append(k)
            continue
        twin = bool(h.get("box")) and any(_same_ink(h["box"], b) for _k, b in written_grid.near(h["page"], h["box"]))
        if twin:
            bucket[k] = "duplicate_of_written"
        elif g == "non_note":
            bucket[k], detail[k] = "non_note_ink", non_note_kind(h.get("fate"))
        elif claimed and h.get("fate") in MIXED_FATES and k in claimed:
            bucket[k], detail[k] = "non_note_ink", "ink_of:" + str(claimed[k])     # ROADMAP 2.371 part 4: its ink is another mark's
        elif h.get("fate") in MIXED_FATES and h.get("box") and any(_same_ink(h["box"], b) for _k, b in dot_grid.near(h["page"], h["box"])):
            bucket[k], detail[k] = "non_note_ink", "dot_of_a_written_note"      # ROADMAP 2.360: the ink is a dot the file attaches to a written note
        elif h.get("fate") in MIXED_FATES and h.get("box") and any(_same_ink(h["box"], b) for _k, b in rest_grid.near(h["page"], h["box"])):
            bucket[k], detail[k] = "non_note_ink", "rest_the_file_writes"       # ROADMAP 2.360: the ink is a rest the file writes
        elif g == "duplicate":
            bucket[k] = "duplicate_no_written_twin"
            unwritten.append(k)
        else:
            bucket[k], detail[k] = "lost", g
            unwritten.append(k)
    # candidate boxes that overlap are ONE note (union-find over the unwritten, not-twin boxes)
    cand = [k for k in unwritten if bucket[k] == "lost"]
    parent = {k: k for k in cand}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    grid = _Grid()
    for k in cand:
        if heads[k].get("box"):
            grid.add(heads[k]["page"], k, heads[k]["box"])
    for k in cand:
        if not heads[k].get("box"):          # a head with no box on the page (a hand-built record) has no neighbours: its own note
            continue
        for k2, b2 in grid.near(heads[k]["page"], heads[k]["box"]):
            if k2 != k and _same_ink(heads[k]["box"], b2):
                parent[find(k)] = find(k2)
    clusters: Dict[str, List[str]] = collections.defaultdict(list)
    for k in cand:
        clusters[find(k)].append(k)
    # a duplicate-fated box with no written twin that overlaps a candidate is that candidate's copy: it joins the cluster (still counted as a box)
    absorbed = 0
    for k in unwritten:
        if bucket[k] != "duplicate_no_written_twin" or not heads[k].get("box"):
            continue
        for k2, b2 in grid.near(heads[k]["page"], heads[k]["box"]):
            if _same_ink(heads[k]["box"], b2):
                bucket[k], detail[k] = "duplicate_of_unwritten_candidate", "joined:" + find(k2)
                absorbed += 1
                break

    def cause_of(members: List[str]) -> str:
        have = {detail[m] for m in members}
        return next(c for c in LOST_CAUSES if c in have)
    in_scope = (lambda k: True) if pages is None else (lambda k: heads[k]["page"] in pages)
    out_pages: Dict[int, Dict[str, Any]] = {}
    totals: Dict[str, Any] = collections.Counter()
    lost_by: Dict[str, int] = collections.Counter()
    nonnote_by: Dict[str, int] = collections.Counter()
    lost_lists: Dict[str, List[List[str]]] = collections.defaultdict(list)
    for k, b in bucket.items():
        if not in_scope(k):
            continue
        pg = heads[k]["page"]
        totals["boxes_" + b] += 1
        pp = out_pages.setdefault(pg, collections.Counter())
        pp["boxes_" + b] += 1
        if b == "non_note_ink":
            nonnote_by[detail[k]] += 1
    for root, members in clusters.items():
        members = [m for m in members if in_scope(m)]
        if not members:
            continue
        c = cause_of(members)
        lost_by[c] += 1
        totals["lost_notes"] += 1
        out_pages.setdefault(heads[members[0]]["page"], collections.Counter())["lost_notes"] += 1
        if keep_lists:
            lost_lists[c].append(sorted(members))
    n_written = sum(1 for k in set(wk) if k in heads and in_scope(k))
    n_heads = sum(1 for k in heads if in_scope(k))
    accounted = sum(v for k, v in totals.items() if k.startswith("boxes_"))
    if accounted != n_heads:
        raise CensusError("%d head boxes, %d in a bucket" % (n_heads, accounted))
    n_lost = int(totals["lost_notes"])
    out = {
        "notes": {
            "written": n_written, "candidate_lost": n_lost, "printed": n_written + n_lost,
            "fraction_written": (n_written / (n_written + n_lost)) if (n_written + n_lost) else None,
            "candidate_lost_by_cause": {c: lost_by.get(c, 0) for c in LOST_CAUSES},
        },
        "boxes": {
            "heads_in_log": n_heads,
            "written": int(totals["boxes_written"]),
            "written_as_a_rest": int(totals["boxes_written_as_a_rest"]),
            "candidate_lost": int(totals["boxes_lost"]),
            "dropped_at_render": sum(1 for k, d in detail.items() if d == "dropped_at_render" and in_scope(k)),
            "duplicate_of_written": int(totals["boxes_duplicate_of_written"]),
            "duplicate_of_unwritten_candidate": int(totals["boxes_duplicate_of_unwritten_candidate"]),
            "duplicate_no_written_twin": int(totals["boxes_duplicate_no_written_twin"]),
            "non_note_ink": int(totals["boxes_non_note_ink"]),
            "non_note_ink_by_kind": dict(nonnote_by),
        },
        "by_page": {str(p): dict(c) for p, c in sorted(out_pages.items())},
        "identity": {"heads_in_log": n_heads, "in_a_bucket": accounted, "ok": accounted == n_heads},
    }
    if keep_lists:
        out["lost_lists"] = dict(lost_lists)
    return out


class CensusError(RuntimeError):
    """A head box that is in no bucket, or a tapped export that did not trace."""


def format_notes(census: Dict[str, Any], old_boxes: Optional[Tuple[int, int]] = None) -> List[str]:
    """The lines a report prints: printed notes first, the old box figure beside it labelled `boxes`, then what is named apart."""
    n, b = census["notes"], census["boxes"]
    lines = ["notes written (printed notes) %d of %d  (%.3f)  | candidate lost notes %d" % (
        n["written"], n["printed"], n["fraction_written"] or 0.0, n["candidate_lost"])]
    if old_boxes is not None:
        lines.append("  boxes (old figure, kept for comparison): %d of %d <note> elements/head boxes" % old_boxes)
    lc = n["candidate_lost_by_cause"]
    lines.append("  candidate lost, by the exporter's fate: " + ", ".join("%s %d" % (c, lc[c]) for c in LOST_CAUSES if lc.get(c)))
    lines.append("  named apart, never lost notes: duplicates of a written note %d boxes; non-note ink %d boxes (%s); "
                 "duplicate with no written twin %d boxes" % (
                     b["duplicate_of_written"], b["non_note_ink"],
                     ", ".join("%s %d" % kv for kv in sorted(b["non_note_ink_by_kind"].items(), key=lambda kv: -kv[1])[:6]),
                     b["duplicate_no_written_twin"]))
    return lines


# ───────────────────────────── 4. the tapped export ─────────────────────────────

_RG = re.compile(r'<note rg="[^"]*"')


def strip_trace(xml: str) -> str:
    """The traced file without its `rg=` stamps: byte-identical to the untraced export (`<note rg="..."` -> `<note`)."""
    return _RG.sub("<note", xml)


def attached_dot_boxes(rec: Dict[str, Any], boxes: Dict[str, Dict[str, Any]], written_keys: Sequence[str]) -> List[Tuple[int, List[float]]]:
    """ROADMAP 2.360: `(page, box)` of every augmentation dot the file ATTACHES to a written note -- a `Q.AUG_DOT` row whose observation id a standing
    `Q.DURATION` verdict lists in `used` (the exporter's own test for "attached", `export._place_dot_role_marks`), where that verdict's subject head is written.
    A dot that fed no duration, or whose note is not in the file, is not in the list: its box is no evidence that a box on it is a dot of a written note."""
    from .record import Q
    wk = set(written_keys)
    superseded = {v["supersedes"] for v in rec.get("verdicts") or () if v.get("supersedes")}
    owner_of: Dict[str, str] = {}
    for v in rec.get("verdicts") or ():
        if v.get("quantity") == Q.DURATION and v.get("id") not in superseded and v.get("subject") in wk:
            for oid in v.get("used") or ():
                owner_of[str(oid)] = v["subject"]
    out: List[Tuple[int, List[float]]] = []
    for o in rec.get("observations") or ():
        if o.get("quantity") == Q.AUG_DOT and str(o.get("id")) in owner_of:
            b = boxes.get(o.get("subject"))
            if b:
                out.append((b["page"], b["box"]))
    return out


#: ROADMAP 2.371 part 4 (flag `OMR_CENSUS_ASKS_THE_INK_OWNER`, default ON since 2026-11-30; tooling, it decides nothing and changes no byte of the file). THE CAUSE (step 0):
#: the census listed a refused `too_narrow` / `clipped_fragment` box as a lost note without asking who owns its ink, so a dot, a beam piece, a piece of an f
#: counted as a lost note. THE RULE: a refused box that owns none of its own ink is not a lost note where its ink is another mark's -- settled for that mark by
#: the one owner per stroke, or read by a later reader that names this box or these strokes (the dot reading of a written note, the beam count of a written
#: note). NEVER a box that owns ink of its own (a real half note under a box drawn too small: Litolff tiles 15 and 22). WHAT IT CANNOT TELL APART: ink that no
#: reader read (a grace note, a repeat-sign dot, a dot the dot reading never named) owns itself and stays a candidate lost note.
ENV_ASKS_OWNER = "OMR_CENSUS_ASKS_THE_INK_OWNER"


def census_asks_owner() -> bool:
    import os
    return os.environ.get(ENV_ASKS_OWNER, "1").strip().lower() not in ("", "0", "false", "no", "off")


def claimed_elsewhere(rec: Dict[str, Any], keys: Sequence[str], written_keys: Sequence[str]) -> Dict[str, str]:
    """`{head box key: what owns its ink}` for the boxes `keys` (refused, unwritten) whose ink is another mark's (`ENV_ASKS_OWNER` doc): `<family>` (the one owner
    per stroke settled at least `claim_final.CUT` of the box's ink for that mark and the box owns none), `dot_read_by_<head>` (a written note's duration used this
    box as its dot), `beam_read` (at least `CUT` of the box's ink is strokes a written note's beam count hangs on). Reads the record; decides nothing."""
    from .record import Q, STROKE_GLYPH_BASE
    from .adjudicators import ink_consult as IC
    from .claim_final import CUT
    want = set(keys)
    if not want:
        return {}
    wk = set(written_keys)
    cells = {"/".join(["cell"] + k.split("/")[1:5]) for k in want}
    superseded = {v["supersedes"] for v in rec.get("verdicts") or () if v.get("supersedes")}
    owner: Dict[str, Dict[str, Any]] = {}
    dot_of: Dict[str, str] = {}
    beam_rows: set = set()
    for v in rec.get("verdicts") or ():
        if v.get("id") in superseded:
            continue
        q = v.get("quantity")
        if q == Q.STROKE_OWNER and v.get("subject") in cells:
            owner[v["subject"]] = (v.get("detail") or {}).get("strokes") or {}
        elif q == Q.DURATION and v.get("subject") in wk:
            for oid in v.get("used") or ():
                dot_of.setdefault(str(oid), v["subject"])
            for r in ((v.get("detail") or {}).get("one_beam_count") or {}).get("beam_rows") or ():
                beam_rows.add(str(r))
    gs: Dict[str, Dict[int, float]] = {}
    box_row: Dict[str, str] = {}
    ink: Dict[Tuple[str, int], Tuple[float, str, str]] = {}
    for o in rec.get("observations") or ():
        q, s = o.get("quantity"), str(o.get("subject") or "")
        if q == Q.GLYPH_STROKES and s in want and isinstance(o.get("value"), list):
            d = o.get("detail") or {}
            sh = list(d.get("shares") or ())
            m = {int(x): float(sh[i]) if i < len(sh) else 1.0 for i, x in enumerate(o["value"])}
            for x, s_ in d.get("partial") or ():
                m.setdefault(int(x), float(s_))
            gs[s] = m
        elif q == Q.GLYPH_BOX and s in want:
            box_row[s] = str(o.get("id"))
        elif q == Q.STROKE:
            parts = s.split("/")
            if len(parts) != 6 or "/".join(["cell"] + parts[1:5]) not in cells:
                continue
            g = int(parts[5]) - STROKE_GLYPH_BASE
            d = o.get("detail") or {}
            b, sp = d.get("stroke_box") or (), float(d.get("staff_space_local_px") or 0.0)
            a = float(d.get("fill") or 0.0) * float(b[2]) * float(b[3]) / (sp * sp) if (len(b) >= 4 and sp > 0) else 0.0
            ink[("/".join(["cell"] + parts[1:5]), g)] = (a, str(o.get("value")), str(o.get("id")))
    from .ink_owner import InkOwners
    owners_by_page = InkOwners.for_pages(rec, {int(k.split("/")[1]) for k in want})
    refusal = {str(v.get("subject")): str(v.get("reason") or "") for v in rec.get("verdicts") or ()
               if v.get("quantity") == Q.NOTEHEAD_IS_NOT_A_NOTEHEAD and v.get("subject") in want and v.get("id") not in superseded}
    out: Dict[str, str] = {}
    for k in sorted(want):
        ck = "/".join(["cell"] + k.split("/")[1:5])
        st = owner.get(ck) or {}
        strokes = []
        for o, sh in sorted((gs.get(k) or {}).items()):
            a, kind, _rid = ink.get((ck, o), (0.0, "", ""))
            w = st.get(str(o))
            state, fam, owners = (w[0], w[1], tuple(w[2] or ())) if w else ("unclaimed", None, ())
            strokes.append((o, sh, a, state, fam, owners, kind))
        e = IC.held_by_a_later_mark(strokes, k, later=())
        owns = any(s_[3] in ("decided", "merged") and s_[4] == "head" and k in s_[5] for s_ in strokes)
        if e is not None and float(e["share"]) >= CUT:
            out[k] = str(e["by"])
            continue
        if box_row.get(k) in dot_of:
            # the dot reading of a written note NAMED this box as its dot (`rhythm._dots_boxed_as_heads`): a later reader's positive claim, even where
            # no other box stood on the ink (so the box "owns" it by default)
            out[k] = "dot_read_by_note"
            continue
        if owns:
            continue
        tot = sum(a * sh for (o, sh, a, state, fam, ow, kind) in strokes if a > 0 and not (state in ("unclaimed", "refused_claims") and kind == "vertical"))
        on_beam = sum(ink[(ck, o)][0] * sh for (o, sh, a, state, fam, ow, kind) in strokes
                      if a > 0 and ink.get((ck, o), (0, "", ""))[2] in beam_rows)
        if tot > 0 and on_beam / tot >= CUT:
            out[k] = "beam_read"
            continue
        # 2.371 r2: the notehead decider already named the mark that holds the box's ink (`claimed_by:<mark>`: a page claim, a later mark, a dot's
        # contested ink) -- the census asks the same place the file asked
        why = refusal.get(k, "")
        if why.startswith("claimed_by:"):
            out[k] = why[len("claimed_by:"):]
            continue
        # 2.371 r2: the one question asked of every place a claim is filed (`ink_owner.InkOwners`): another mark's own ink (never a trace, never a head)
        io = owners_by_page.get(int(k.split("/")[1]))
        if io is not None and tot > 0:
            held: Dict[str, float] = {}
            for (o, sh, a, state, fam, ow, kind) in strokes:
                if a <= 0 or (state in ("unclaimed", "refused_claims") and kind == "vertical"):
                    continue
                for w in {x.kind for x in io.cell_stroke(ck, o, marks_only=True) if x.kind != "head"}:
                    held[w] = held.get(w, 0.0) + a * sh
            if held:
                best = sorted(held, key=lambda x: (-held[x], x))[0]
                if held[best] / tot >= CUT:
                    out[k] = best
    return out


def tapped_export(result: Dict[str, Any], strip: bool = True, only_pages: Optional[Sequence[int]] = None
                  ) -> Tuple[str, Dict[str, Any], Dict[str, Any]]:
    """`(xml, report, census)`: `export.to_musicxml(result)` with two read-only taps -- `lane_report.traced_export` (each `<note>` stamped with its glyph key,
    stamps removed again) and `_place_notes`' own `fates` out-param. The returned xml is byte-identical to the untraced export. Raises `CensusError` when the
    taps do not line up (never a census from a mis-aligned trace). `strip=False` keeps the stamps (a lane tool that matches the file's notes to the page by them);
    `only_pages` counts those pages only."""
    from . import export as E
    from . import lane_report as LR
    from .record import Q
    rec = result["record"] if "record" in result else result
    obs = rec["observations"]
    boxes = LR.glyph_boxes(obs)
    head_keys = [o["subject"] for o in obs if o.get("quantity") == Q.NOTEHEAD_CLASS]
    fates_box: Dict[str, Any] = {}
    orig = E._place_notes

    def tapped(*a, **k):
        out = orig(*a, **k)
        fates_box["fates"] = k.get("fates")
        return out
    E._place_notes = tapped
    try:
        with LR.traced_export():
            traced_xml, report = E.to_musicxml(result)
    finally:
        E._place_notes = orig
    if fates_box.get("fates") is None:
        raise CensusError("the tap on export._place_notes saw no `fates` out-param (the call changed shape)")
    fates = fates_box["fates"]
    xml = strip_trace(traced_xml) if strip else traced_xml
    written, rests = [], []
    for m in re.finditer(r'<note rg="([^"]*)"[^>]*>(.*?)</note>', traced_xml, re.S):
        (rests if "<rest" in m.group(2) else written).append(m.group(1))
    heads = {}
    for k in head_keys:
        b = boxes.get(k)
        # a head with no box has no place: it can be written or not, never a twin (every head of a real record has a box; a hand-built test record may not)
        heads[k] = {"page": b["page"] if b else (LR.page_of(k) or 0), "box": b["box"] if b else None, "fate": fates.get(k)}
    dot_boxes = attached_dot_boxes(rec, boxes, written)
    rest_boxes = [(boxes[k]["page"], boxes[k]["box"]) for k in set(rests) if k in boxes]
    claimed = None
    if census_asks_owner():       # ROADMAP 2.371 part 4 (flag OFF: as before)
        wset = set(written)
        claimed = claimed_elsewhere(rec, [k for k, h in heads.items() if h.get("fate") in MIXED_FATES and k not in wset], written)
    return xml, report, note_census(heads, written, rests, only_pages=only_pages, dot_boxes=dot_boxes, rest_boxes=rest_boxes, claimed=claimed)


# ───────────────────────────── 5. arcs ─────────────────────────────

REPLACED, RETIRED = "replaced_by_page_arc", "old_box_path_retired"

#: ROADMAP 2.338 (tooling): the report key under which a caller holding the RECORD files `old_boxes_on_page_runs` for `arcs_count`
ON_RUNS_KEY = "arcs_old_tie_boxes_on_page_runs"


def old_boxes_on_page_runs(record: Dict[str, Any], count_pages: Optional[Sequence[int]] = None) -> Dict[str, Any]:
    """ROADMAP 2.338 (the 2026-11-23 small test, `benchmarks/arcs-combined-2026-11/FINDINGS.md`): the OLD tie-box refusals the exporter counts in
    `arcs_not_written` (`tie_pair_<reason>` / `tie_pair_narrowed`, one per standing `Q.TIE_PAIR` refusal, `export._record_tie_pairs`) whose box WITNESSES a
    page-ink run. ONE MARK, ONE ARC: that box is the same ink as the run, so it is not a second unwritten arc --
      * `written`: the run was written (or bound with its kind unread): the arc is in the file, or counted as a page run;
      * `run_counted`: the run abstained: it is already counted once among the page runs read and not written.
    Returns `{"written": {key: n}, "run_counted": {key: n}}`, keyed by the exporter's own refusal name, over `count_pages` (None: every page).
    Reads the record only; the exporter's report has no per-box list, so the caller that holds the record files this beside the report (`ON_RUNS_KEY`)."""
    from . import export as E
    from .lane_report import page_of
    cp = set(count_pages) if count_pages is not None else None
    last: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for v in record.get("verdicts") or ():
        if v.get("quantity") in ("tie_pair", "page_arc_binding"):
            last[(v["quantity"], v["subject"])] = v
    box_runs: Dict[str, List[Dict[str, Any]]] = collections.defaultdict(list)
    for (q, s), v in last.items():
        if q != "page_arc_binding" or (cp is not None and page_of(s) not in cp):
            continue
        for r in (v.get("detail") or {}).get("runs") or ():
            if r.get("status") in ("written", "abstained"):
                for w in r.get("witnesses") or ():
                    box_runs[str(w)].append(r)
    out: Dict[str, Dict[str, int]] = {"written": collections.Counter(), "run_counted": collections.Counter()}
    for (q, s), v in last.items():
        if q != "tie_pair" or (cp is not None and page_of(s) not in cp) or v.get("outcome") == "decided":
            continue
        if v.get("outcome") == "narrowed":
            key = "tie_pair_narrowed"
        elif v.get("reason") in E._TIE_PAIR_COUNTED_ELSEWHERE:
            continue
        else:
            key = "tie_pair_" + str(v.get("reason"))
        rs = box_runs.get(s) or ()
        if any(r.get("status") == "written" or r.get("kind_unread") for r in rs):
            out["written"][key] += 1
        elif rs:
            out["run_counted"][key] += 1
    return {k: dict(c) for k, c in out.items()}


#: ROADMAP 2.360 (tooling): the report key under which a caller holding the RECORD files `system_break_halves` for `arcs_count`
HALVES_KEY = "arcs_system_break_halves"


def _run_edge(run: Dict[str, Any]) -> Optional[str]:
    e = run.get("edge")
    if e in ("left", "right"):
        return e
    left, right = run.get("left") or {}, run.get("right") or {}
    if isinstance(right, dict) and right.get("edge") and not (isinstance(left, dict) and left.get("edge")):
        return "right"
    if isinstance(left, dict) and left.get("edge") and not (isinstance(right, dict) and right.get("edge")):
        return "left"
    return None


def system_break_halves(record: Dict[str, Any], count_pages: Optional[Sequence[int]] = None) -> Dict[str, int]:
    """ROADMAP 2.360 (Sean 2026-11-13: an arc across a system break is ONE arc in two pieces): the page runs abstained at a SYSTEM EDGE come in two halves, one
    running off the right edge of a staff on one system and one entering at the left edge of the SAME staff on the next system of the page. The row counts a run
    each, so the printed arc is counted twice. `pairs` = how many such arcs are counted twice (one right edge matched to one left edge, same page and staff, the
    next system); `halves` = the abstained system-edge runs there are. Reads the standing `page_arc_binding` verdicts only; pairs within the counted pages
    (an arc whose other half is on a page that is not counted stays counted once, as a half)."""
    from .lane_report import page_of
    cp = set(count_pages) if count_pages is not None else None
    last: Dict[str, Dict[str, Any]] = {}
    for v in record.get("verdicts") or ():
        if v.get("quantity") == "page_arc_binding":
            last[v["subject"]] = v
    edges: Dict[Tuple[int, int, int, str], int] = collections.Counter()
    halves = 0
    for s, v in last.items():
        if cp is not None and page_of(s) not in cp:
            continue
        for r in (v.get("detail") or {}).get("runs") or ():
            if r.get("status") != "abstained" or r.get("why") != "system_edge":
                continue
            halves += 1
            ed, parts = _run_edge(r), str(r.get("home") or "").split("/")
            if ed is None or len(parts) != 4 or parts[0] != "staff":
                continue
            try:
                edges[(int(parts[1]), int(parts[2]), int(parts[3]), ed)] += 1
            except ValueError:
                continue
    pairs = sum(min(n, edges.get((pg, sy + 1, st, "left"), 0)) for (pg, sy, st, ed), n in list(edges.items()) if ed == "right")
    return {"pairs": pairs, "halves": halves}


def arcs_count(report: Dict[str, Any]) -> Dict[str, Any]:
    """Arcs, not boxes, from the exporter's own report (`arcs_not_written` by reason + the page-arc counters in `written`).

    `not_written_total`  = old-box refusals that are still refusals + page runs read and not written (abstained, written-in-plan-but-not-in-file).
    Named apart: `replaced` / `retired` boxes (bookkeeping: the arc is written once by its run, or left to the page pass), `not_an_arc` (boxes refused
    as ink that is no arc), `unwitnessed` page runs (no detector box agrees: mostly fakes, never called lost arcs), and (ROADMAP 2.338, where the caller
    filed `ON_RUNS_KEY` from the record) old tie-box refusals whose box witnesses a page run -- the run's arc written, or the run already counted.
    A page-arc count the report does not hold is `None` (a record gathered without the page pass), never 0."""
    anw = dict(report.get("arcs_not_written") or {})
    w = report.get("written") or {}
    page_on = "page_arc_runs" in w
    replaced, retired = int(anw.pop(REPLACED, 0)), int(anw.pop(RETIRED, 0))
    not_an_arc = {k: anw.pop(k) for k in [k for k in anw if k.startswith("not_an_arc:")]}
    on_runs = report.get(ON_RUNS_KEY)
    on_runs_taken = {"written": 0, "run_counted": 0} if on_runs is not None else None
    for part in ("written", "run_counted"):
        for name, n in ((on_runs or {}).get(part) or {}).items():
            take = min(int(anw.get(name, 0)), int(n))
            if take:
                anw[name] = int(anw[name]) - take
                on_runs_taken[part] += take
    slur_nif, tie_nif = int(w.get("page_arc_slurs_not_in_file", 0)), int(w.get("page_arc_ties_not_in_file", 0))
    # a bound page curve whose head is not in the file is filed by the exporter under the old names too; count it once, as a page arc
    adjusted: Dict[str, int] = {}
    for name, n in (("slur_bound_end_not_in_file", slur_nif), ("tie_end_not_in_file", tie_nif)):
        if name in anw and n:
            take = min(int(anw[name]), n)
            anw[name] = int(anw[name]) - take
            adjusted[name] = take
    # ROADMAP 2.360: a refusal of the OLD tie pairing (`adjudicate_tie_pair`, `tie_pair_*`) is not a tie lost from the file: since 2.305 r9 that path writes nothing
    # (`export._retire_old_tie_pairs`), a printed tie is written -- or counted as a page run -- by the page pass. Named apart, printed, never dropped.
    # A record gathered WITHOUT the page pass has no other tie path: its `tie_pair_*` refusals stay refusals (the old pairing writes its ties).
    _apart = (lambda k: k.startswith("tie_pair_")) if page_on else (lambda k: False)
    pairing_by = {k: int(v) for k, v in anw.items() if int(v) and _apart(k)}
    old_by = {k: int(v) for k, v in anw.items() if int(v) and not _apart(k)}
    page = None
    if page_on:
        page = {
            "runs_read": int(w.get("page_arc_runs", 0)),
            "abstained": int(w.get("page_arc_runs_abstained", 0)),
            "abstained_of_which_kind_unread": int(w.get("page_arc_runs_kind_unread_nothing_written", 0)),
            "written_slur_not_in_file": slur_nif, "written_tie_not_in_file": tie_nif,
            "unwitnessed": int(w.get("page_arc_runs_not_witnessed", 0)),
            "written_in_file": int(w.get("page_arc_slurs_in_file", 0)) + int(w.get("page_arc_ties_in_file", 0)),
        }
    old_total = sum(old_by.values())
    page_unwritten = (page["abstained"] + slur_nif + tie_nif) if page else 0
    halves_in = report.get(HALVES_KEY)
    # ROADMAP 2.360: an arc across a system break was counted once per half: count it once (the other half is named apart, never dropped)
    both_halves = min(int(halves_in["pairs"]), page["abstained"]) if (page and halves_in) else 0
    page_unwritten -= both_halves
    return {
        "page_pass_on": page_on,
        "not_written_total": old_total + page_unwritten,
        "old_box_refusals": old_total, "old_box_refusals_by_reason": old_by,
        # ROADMAP 2.360: the old pairing's refusals no page run witnesses, apart from the lost arcs (mostly detector boxes on ink that is no arc: 9 real of 96 sampled
        # on 2026-11-26; a SAMPLE, not a split by a record fact)
        "old_tie_pairing_refusals": sum(pairing_by.values()), "old_tie_pairing_by_reason": pairing_by,
        "page_runs_not_written": page_unwritten if page else None,
        "arc_halves_counted_once": both_halves if halves_in is not None else None,
        "page_runs": page,
        "apart": {"replaced_by_page_arc_boxes": replaced, "old_box_path_retired_boxes": retired, "not_an_arc_boxes": sum(not_an_arc.values()),
                  "unwitnessed_page_runs": page["unwitnessed"] if page else None,
                  # ROADMAP 2.338: None = the caller filed no record-side list (the row may still count one arc twice)
                  "old_tie_boxes_on_written_page_runs": on_runs_taken["written"] if on_runs_taken is not None else None,
                  "old_tie_boxes_on_counted_page_runs": on_runs_taken["run_counted"] if on_runs_taken is not None else None},
        "adjusted_for_double_count": adjusted,
        "with_unwitnessed": (old_total + page_unwritten + page["unwitnessed"]) if page else old_total,
        # the upper bound that holds every named-apart candidate: lost arcs + unwitnessed page runs + the old pairing's refusals
        "with_unwitnessed_and_old_pairing": ((old_total + page_unwritten + page["unwitnessed"]) if page else old_total) + sum(pairing_by.values()),
        # the old ranking row, for comparison: every reason but `not_an_arc:*`, boxes and all
        "old_figure_boxes": sum(int(v) for k, v in (report.get("arcs_not_written") or {}).items() if not k.startswith("not_an_arc:")),
    }


def format_arcs(a: Dict[str, Any]) -> List[str]:
    lines = ["ties and slurs not written (arcs) %d  = old-box refusals %d + page arc runs read and not written %s" % (
        a["not_written_total"], a["old_box_refusals"], a["page_runs_not_written"])]
    p = a["page_runs"]
    if p:
        lines.append("  page arc runs: read %d, written in file %d; not written: abstained %d (of which kind unread %d), "
                     "written in plan but not in file %d slurs + %d ties" % (
                         p["runs_read"], p["written_in_file"], p["abstained"], p["abstained_of_which_kind_unread"],
                         p["written_slur_not_in_file"], p["written_tie_not_in_file"]))
    ap = a["apart"]
    lines.append("  named apart: boxes replaced by a written page arc %d; old box path retired %d (boxes, bookkeeping); boxes that are no arc %d; "
                 "unwitnessed page runs %s (mostly fakes)" % (ap["replaced_by_page_arc_boxes"], ap["old_box_path_retired_boxes"],
                                                              ap["not_an_arc_boxes"], ap["unwitnessed_page_runs"]))
    lines.append("  named apart (2.360): old tie-pairing refusals no page run witnesses %d (that path writes nothing since 2.305; mostly boxes on ink that is no arc)" % (
        a.get("old_tie_pairing_refusals", 0)))
    if a.get("arc_halves_counted_once") is not None:
        lines.append("  named apart (2.360): arcs across a system break, both halves read -- counted once, %d second halves not added" % a["arc_halves_counted_once"])
    if ap.get("old_tie_boxes_on_written_page_runs") is not None:
        lines.append("  named apart (2.338): old tie boxes on a page run -- its arc written %d, the run already counted %d (one arc, never two)" % (
            ap["old_tie_boxes_on_written_page_runs"], ap["old_tie_boxes_on_counted_page_runs"]))
    else:
        lines.append("  ⚠️ no record-side list of old tie boxes on page runs: the row may count one arc twice (2.338)")
    return lines


# ───────────────────────────── 6. command line ─────────────────────────────

def census_from_facts(path: str, only_pages: Optional[Sequence[int]] = None) -> Dict[str, Any]:
    """A census from a note-loss-funnel `extract.py` facts file (`glyphs`: head, page, box, fate; `written`: the file's notes with their glyph keys)."""
    f = json.load(open(path))
    heads = {k: {"page": v["page"], "box": v["box"], "fate": v.get("fate")} for k, v in f["glyphs"].items() if v.get("head")}
    written = [h["rg"] for h in f["written"] if h.get("kind") == "note" and h.get("rg")]
    rests = [h["rg"] for h in f["written"] if h.get("kind") == "rest" and h.get("rg")]
    return note_census(heads, written, rests, only_pages=only_pages)


def main(argv: Optional[Sequence[str]] = None) -> int:
    a = list(argv if argv is not None else sys.argv[1:])
    if len(a) < 2 or a[0] not in ("record", "facts", "arcs"):
        print(__doc__.split("\n\n")[0] + "\nusage: counted_marks record REC OUT | facts FACTS [OUT] | arcs REPORT", file=sys.stderr)
        return 2
    cmd = a[0]
    if cmd == "arcs":
        rep = json.load(open(a[1]))
        rep = rep.get("report", rep)
        out = arcs_count(rep)
        print("\n".join(format_arcs(out)))
        return 0
    if cmd == "facts":
        out = census_from_facts(a[1])
    else:
        from .record_io import load_record
        result = load_record(a[1])
        if "record" not in result:
            result = {"record": result, "summary": {}}
        _xml, report, out = tapped_export(result)
        out["old_figure"] = {"n": report["written"]["notes"], "of": report["balance"]["noteheads_in_log"]}
        report[ON_RUNS_KEY] = old_boxes_on_page_runs(result["record"])          # ROADMAP 2.338: one arc, never two
        out["arcs"] = arcs_count(report)
    old = (out["old_figure"]["n"], out["old_figure"]["of"]) if "old_figure" in out else None
    print("\n".join(format_notes(out, old)))
    if len(a) > 2:
        with open(a[2], "w") as fh:
            json.dump(out, fh, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
