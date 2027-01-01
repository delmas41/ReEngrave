"""ROADMAP 2.736 and 2.738 -- THE LAST STAGE MAY NOT DROP INK WITHOUT SAYING SO. STAGED path, EXPORT stage only. Four switches, one per part,
each built 2026-12-29 and default OFF (allow-list: 1/true/yes/on); with all of them off no byte of the written file and no key of the report changes.

  `OMR_SOLID_HEAD_WRITTEN_OR_MARKED`   2.736: the page's solid heads on stems are added up against the file
  `OMR_RED_WORD_IN_ITS_OWN_PART`       2.738 (b): the red word of a note given to its staff stands in that staff's part
  `OMR_HELD_STAFF_ALWAYS_SHOWN`        2.738 (c): a staff held out with no part to carry its red bars is named in the file
  `OMR_SILENT_EXITS_COUNTED`           2.738 (e): the export report counts, by reason, every head and rest box that ends with nothing shown

THE CAUSE. Every guard so far (2.333, 2.640, 2.684) asks what became of a BOX. A note no box was drawn for, or whose box a wider box took, has no
subject, so no guard could speak for it. Nobody added up the INK (Probe ED: 9 solid heads on stems with no word anywhere on twelve pages).

2.736, THE RULE, as a musician would say it: every solid notehead standing on a stem is a written note, or the red word stands at its spot in its
own part. It MARKS (UNREAD): no pitch, no length, no note.

ITS NEVERS:
  * never where a beam runs into it (the black corner where two beams meet a stem is not a head);
  * never ink the page has already given to a clef;
  * never a mark flatter than a head: a head is about a space tall, a whole rest hangs half a space deep (a flat's upright may touch it);
  * never on a stub: a note's stem runs two and a half spaces or more (the upright of a letter `p` and of an eighth rest are shorter). Sean
    2026-10-26: a stem may be shorter towards a beam -- such a head is NOT marked here, it is counted (`on_a_short_stem`);
  * never a note that is written: a written note's box lies over a third or more of the mark;
  * never a second word where a red word already stands on it;
  * never on a staff the join held out (its bars are already red: counted);
  * in a bar already held or written in part no word is added (that bar says it could not be read: counted). A bar written RED carries the word:
    its bracket says the bar is wrong, not which note is missing.
Every mark a never stops is counted by the never's name in the report: nothing leaves without a line.

WHERE EACH VALUE IS READ. INK (`Q.PAGE_STROKE`, the page's own strokes, sizes in the staff's own spaces measured at the mark's place): the head's
length, thickness, fill, height; the stem it touches and its length; the beam that runs into it; the clef's claim on it; its line or space. BOX:
"is it written" and "does a red word stand there" (a written note's box and a dropped head's box over the ink's extent); which bar it stands in
(`Q.CELL_BOX`). ITS PART: a mark between a staff's own lines, or no more than a ledger line off them, is that staff's (INK, the staff's lines at
its x); further out, the staff whose ledger lines lead to it (INK), else the staff of a written note on its stem, else the staff its stem runs
into (INK); else the staff its strokes were measured against, said as `nearest_staff` and counted.

CONVENTION ASSUMED / WHAT WOULD FALSIFY IT / NOT CONFIRMED: a solid blob of a head's size on a stem of 2.5 spaces is a note. Falsified by a mark on
a print where our look or Sean's sees none. The sizes are fitted on two publishers: Probe ED's twelve pages, and the clef, flat, stub and "a
third" clauses on the other pages of both movements (2.736's unseen-page check). NOT CONFIRMED on a third publisher.
"""
from __future__ import annotations

import collections
import os
from typing import Any, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

SOLID_ENV = "OMR_SOLID_HEAD_WRITTEN_OR_MARKED"
OWN_PART_ENV = "OMR_RED_WORD_IN_ITS_OWN_PART"
HELD_ENV = "OMR_HELD_STAFF_ALWAYS_SHOWN"
EXITS_ENV = "OMR_SILENT_EXITS_COUNTED"
_ON = ("1", "true", "yes", "on")


def solid_heads_enabled() -> bool:
    """`OMR_SOLID_HEAD_WRITTEN_OR_MARKED` -- default ON 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(SOLID_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def own_part_enabled() -> bool:
    """`OMR_RED_WORD_IN_ITS_OWN_PART` -- default ON 2026-12-31 (Sean); 0/false/no/off turns it off. Acts only with `OMR_REFUSED_HEAD_LEAVES_A_MARK` (default ON): it uses its two guards."""
    return os.environ.get(OWN_PART_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def held_staff_shown_enabled() -> bool:
    """`OMR_HELD_STAFF_ALWAYS_SHOWN` -- default ON 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(HELD_ENV, "").strip().lower() not in ("0", "false", "no", "off")


def silent_exits_enabled() -> bool:
    """`OMR_SILENT_EXITS_COUNTED` -- default ON 2026-12-31 (Sean); 0/false/no/off turns it off."""
    return os.environ.get(EXITS_ENV, "").strip().lower() not in ("0", "false", "no", "off")


# ── 2.736: the page's solid heads on stems ──────────────────────────────────────────────────────────────────────────────────────────────────
#: a solid head's own ink, in the staff's spaces: Probe ED's sizes (5,196 of them on the twelve pages, 5,126 written)
HEAD_LENGTH_SPACES = (1.1, 1.95)
HEAD_THICKNESS_SPACES = (0.75, 1.25)
HEAD_FILL = 0.65
#: a stroke this thick touching the mark is a beam (on the twelve pages: the beam corners 0.73 to 1.36, the real heads at most 0.31)
BEAM_THICKNESS_SPACES = 0.5
#: a head is taller than this; the two whole rests a flat's upright touches stand 0.75 and 0.77 tall (Brahms p8)
HEAD_MIN_HEIGHT_SPACES = 0.8
#: a note's stem; the two letters `p` and the eighth rest the first rule marked stand on 2.00, 2.01 and 2.25, the shortest real one on 2.63
STEM_MIN_SPACES = 2.5
#: an upright this long makes the mark a candidate at all (Probe ED's), so a head on a shorter one is counted, not forgotten
UPRIGHT_MIN_SPACES = 2.0
#: a box over this share of the mark is a box on it (the unseen pages: written notes 0.42 and up, real misses 0.18 and less)
BOX_ON_MARK = 1.0 / 3.0

WRITTEN, RED_WORD, HELD_OUT = "written", "a_red_word_stands_on_it", "on_a_held_out_staff"
CLEF, BEAM, FLAT, STUB = "ink_of_a_clef", "a_beam_runs_into_it", "flatter_than_a_head", "on_a_short_stem"
#: 2.738 (b): the note was given to a staff no part could be named for; its bars are written red (2.551), so no word stands in the neighbour's part
OWN_STAFF_HELD_OUT = "its_own_staff_is_held_out"
MARKED, NO_BAR = "marked", "no_bar_at_its_place"
#: the nevers a test may switch off, to show its real case then goes wrong (never set in a run)
_DISABLED: set = set()


def share_covered(mark: Sequence[float], box: Sequence[float]) -> float:
    """The share of the mark's extent that lies under `box`. Both page px [x0, y0, x1, y1]."""
    w, h = min(mark[2], box[2]) - max(mark[0], box[0]), min(mark[3], box[3]) - max(mark[1], box[1])
    area = (mark[2] - mark[0]) * (mark[3] - mark[1])
    return w * h / area if w > 0 and h > 0 and area > 0 else 0.0


def stroke_of(row: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """One `Q.PAGE_STROKE` row as this rule reads it (page px, staff spaces), or None where it carries no measured stroke."""
    d = row.get("detail") or {}
    b = d.get("stroke_box")
    if not b or d.get("length_spaces") is None or d.get("ordinal") is None:
        return None
    return dict(id=row.get("id"), n=int(d["ordinal"]), kind=row.get("value"), box=[float(b[0]), float(b[1]), float(b[0]) + float(b[2]), float(b[1]) + float(b[3])],
                length=float(d["length_spaces"]), thick=float(d.get("thickness_spaces") or 0.0), fill=float(d.get("fill") or 0.0),
                space=float(d.get("staff_space_local_px") or 0.0), staff=tuple(d.get("staff") or ()), touches=[int(t[0]) for t in d.get("touches") or ()])


def solid_head(s: Mapping[str, Any], strokes: Mapping[int, Mapping[str, Any]]) -> Optional[Dict[str, Any]]:
    """Is this stroke a solid mark of a head's size standing on an upright? None if not; else `{stem: the longest upright it touches (its
    ordinal), stem_length, beam: the thickest level stroke it touches, height}`. INK only."""
    if s["kind"] != "blob" or not (HEAD_LENGTH_SPACES[0] <= s["length"] <= HEAD_LENGTH_SPACES[1]
                                   and HEAD_THICKNESS_SPACES[0] <= s["thick"] <= HEAD_THICKNESS_SPACES[1] and s["fill"] >= HEAD_FILL):
        return None
    near = [strokes[t] for t in s["touches"] if t in strokes]
    ups = [t for t in near if t["kind"] == "vertical" and t["length"] >= UPRIGHT_MIN_SPACES]
    if not ups:
        return None
    stem = max(ups, key=lambda t: t["length"])
    return dict(stem=stem["n"], stem_length=stem["length"], beam=max([t["thick"] for t in near if t["kind"] in ("horizontal", "beam")] or [0.0]),
                height=(s["box"][3] - s["box"][1]) / s["space"] if s["space"] else 0.0)


def never_of(s: Mapping[str, Any], h: Mapping[str, Any], clef_ink: Iterable[int]) -> Optional[str]:
    """The first never of the ink itself that holds for this mark, or None. INK only."""
    if s["n"] in clef_ink and CLEF not in _DISABLED:
        return CLEF
    if h["beam"] >= BEAM_THICKNESS_SPACES and BEAM not in _DISABLED:
        return BEAM
    if h["height"] < HEAD_MIN_HEIGHT_SPACES and FLAT not in _DISABLED:
        return FLAT
    if h["stem_length"] < STEM_MIN_SPACES and STUB not in _DISABLED:
        return STUB
    return None


def _rungs(b: Sequence[float], line: float, away: int, space: float, strokes: Mapping[int, Mapping[str, Any]]) -> Tuple[int, int]:
    """The ledger lines from a staff's outer `line` out to the mark `b` (`away` = -1 above the staff, 1 below it): (called for, found). Each a
    short thin level stroke through the mark's column, within a quarter space of its height. INK."""
    cy, cx = (b[1] + b[3]) / 2.0, (b[0] + b[2]) / 2.0
    need = int(max(0.0, (cy - line) * away) / space + 0.25)
    found = 0
    for k in range(1, need + 1):
        y = line + away * k * space
        found += any(t["kind"] in ("horizontal", "curve") and t["length"] <= 4.0 and t["thick"] < BEAM_THICKNESS_SPACES
                     and t["box"][0] - 0.3 * space <= cx <= t["box"][2] + 0.3 * space and abs((t["box"][1] + t["box"][3]) / 2.0 - y) <= 0.35 * space
                     for t in strokes.values())
    return need, found


def staff_of_mark(s: Mapping[str, Any], stem: Mapping[str, Any], staves: Mapping[int, Sequence[float]], strokes: Mapping[int, Mapping[str, Any]],
                  heads: Sequence[Tuple[int, Sequence[float]]]) -> Tuple[Optional[int], str]:
    """Whose note this is, of the staves of its system (`{staff: its five line heights}`): (staff, how it was told). `heads` = the written notes'
    (staff, box)."""
    b, sp = s["box"], s["space"]
    cy = (b[1] + b[3]) / 2.0
    for st, L in staves.items():
        if min(L) - 1.1 * sp <= cy <= max(L) + 1.1 * sp:
            return st, "between_its_lines"
    above = max((st for st, L in staves.items() if max(L) < cy), key=lambda st: max(staves[st]), default=None)
    below = min((st for st, L in staves.items() if min(L) > cy), key=lambda st: min(staves[st]), default=None)
    told = []
    for st, line, away in ((above, max(staves[above]) if above is not None else 0.0, 1), (below, min(staves[below]) if below is not None else 0.0, -1)):
        if st is not None:
            need, found = _rungs(b, line, away, sp, strokes)
            if need and found >= need:
                told.append(st)
    if len(told) == 1:
        return told[0], "its_ledger_lines"
    v = stem["box"]
    mates = {st for st, hb in heads if st in (above, below) and hb[0] - 0.2 * sp <= (v[0] + v[2]) / 2.0 <= hb[2] + 0.2 * sp and min(hb[3], v[3]) - max(hb[1], v[1]) > 0.3 * sp}
    if len(mates) == 1:
        return mates.pop(), "a_written_note_on_its_stem"
    into = [st for st in (above, below) if st is not None and min(v[3], max(staves[st])) - max(v[1], min(staves[st])) >= 0.5 * sp]
    if len(into) == 1:
        return into[0], "its_stem_runs_into_the_staff"
    near = [st for st in (above, below) if st is not None]
    return (min(near, key=lambda st: min(abs(y - cy) for y in staves[st])) if near else None), "nearest_staff"


def cell_at(run: Any, page_x: float) -> Optional[int]:
    """The bar of `run` that `page_x` stands in (`StaffRun.cell_boxes`, page px corners: BOX)."""
    hits = [(abs((c[0] + c[2]) / 2.0 - page_x), ci) for ci, c in (getattr(run, "cell_boxes", None) or {}).items() if c[0] <= page_x <= c[2]]
    return min(hits)[1] if hits else None


def in_cell_frame(rec: Any, run: Any, ci: int, box: Sequence[float]) -> Optional[Tuple[float, float]]:
    """A page box's (middle x, width) in the frame `run`'s bar `ci` keeps its events in (`x_position`), as `export._plan_relocation` puts a head
    into its owner's bar; None where the bar has no frame."""
    from .record import Q
    css = rec.obs(Q.CELL_STAFF_SPACE, "cell/%d/%d/%d/%d" % (run.page, run.system, run.staff, ci))
    unit = css[-1]["value"] if css else None
    cb = (run.cell_boxes or {}).get(ci)
    if not run.spacing or not cb or not isinstance(unit, (int, float)) or unit <= 0:
        return None
    up = float(unit) / float(run.spacing)
    return ((box[0] + box[2]) / 2.0 - cb[0]) * up, (box[2] - box[0]) * up


def solid_marks_of(cell: Any) -> List[Dict[str, Any]]:
    """The marks 2.736 filed on a bar (none with the switch off)."""
    return list(getattr(cell, "__dict__", {}).get("solid_marks") or ()) if cell is not None else []


def file_solid_heads(rec: Any, parts: Sequence[Sequence[Any]], fates: Mapping[str, str], word: str) -> Dict[str, Any]:
    """2.736: add up the page's solid heads on stems against the file, and file the red `word` on the bar of each one nothing answers for
    (`cell.solid_marks`: `{sub, word, x, w, spot, how}`). Changes no written note. Returns the report."""
    from .record import Q
    strokes: Dict[int, Dict[int, Dict[str, Any]]] = collections.defaultdict(dict)
    clef_ink: Dict[int, set] = collections.defaultdict(set)
    lines: Dict[Tuple[int, int], Dict[int, List[float]]] = collections.defaultdict(dict)
    boxes: Dict[str, List[float]] = {}
    for o in rec.observations:
        q = o.get("quantity")
        if q == Q.PAGE_STROKE:
            s = stroke_of(o)
            if s is not None:
                strokes[int(str(o["subject"]).split("/")[1])][s["n"]] = s
        elif q == Q.CLAIMED_AREA:
            d = o.get("detail") or {}
            if d.get("owner") == "clef":
                for t in d.get("page_strokes") or ():
                    clef_ink[int(str(o["subject"]).split("/")[1])].add(int(t[0] if isinstance(t, (list, tuple)) else t))
        elif q == Q.STAFF_LINES:
            _k, p, sy, st = str(o["subject"]).split("/")[:4]
            lines[(int(p), int(sy))][int(st)] = [float(y) for y in o["value"]]
        elif q == Q.GLYPH_BOX:
            b = (o.get("detail") or {}).get("bbox_page_px")
            if isinstance(b, (list, tuple)) and len(b) == 4:
                boxes.setdefault(o["subject"], [float(t) for t in b])
    runs: Dict[Tuple[int, int, int], Any] = {}
    written: Dict[int, List[Tuple[Tuple[int, int, int], List[float]]]] = collections.defaultdict(list)
    worded: Dict[int, List[List[float]]] = collections.defaultdict(list)
    for part in parts:
        for run in part:
            if getattr(run, "condensed_from", None) is not None:
                continue
            key = (run.page, run.system, run.staff)
            runs[key] = run
            for cell in run.cells.values():
                for det in cell.detections:
                    if det.get("category") == "notehead":
                        bp = det.get("bbox_page")
                        b = boxes.get(str(det.get("glyph"))) or ([bp[0], bp[1], bp[0] + bp[2], bp[1] + bp[3]] if bp else None)
                        if b:
                            written[run.page].append((key, b))
                for m in list(cell.dropped_heads) + [m for m in cell.__dict__.get("seen_marks") or () if m.get("fam") == "claimed_head"]:
                    if m["sub"] in boxes:
                        worded[run.page].append(boxes[m["sub"]])
    count: "collections.Counter[str]" = collections.Counter()
    rows: List[Dict[str, Any]] = []
    for pg in sorted(strokes):
        systems = {sy: L for (p, sy), L in lines.items() if p == pg}
        for n in sorted(strokes[pg]):
            s = strokes[pg][n]
            h = solid_head(s, strokes[pg])
            if h is None:
                continue
            b = s["box"]
            if any(share_covered(b, w) >= BOX_ON_MARK for _k, w in written[pg]):
                count[WRITTEN] += 1
                continue
            if any(share_covered(b, w) >= BOX_ON_MARK for w in worded[pg]):
                count[RED_WORD] += 1
                continue
            row = dict(page=pg, stroke=n, sub=s["id"], box=b, length=s["length"], thickness=s["thick"], fill=s["fill"], height=round(h["height"], 2),
                       stem=h["stem_length"], beam=h["beam"], boxes=sorted([g, str(fates.get(g))] for g, gb in boxes.items()
                                                                       if g.startswith("glyph/%d/" % pg) and g in fates and share_covered(b, gb) >= BOX_ON_MARK))
            end = never_of(s, h, clef_ink[pg])
            if end is None:
                cy = (b[1] + b[3]) / 2.0
                sy = s["staff"][0] if s["staff"] and s["staff"][0] in systems else min(systems, default=None, key=lambda k: min(abs(y - cy) for L in systems[k].values() for y in L))
                st, how = (staff_of_mark(s, strokes[pg][h["stem"]], systems[sy], strokes[pg], [(k[2], w) for k, w in written[pg] if k[1] == sy])
                           if sy is not None else (None, "no_staff"))
                row.update(system=sy, staff=st, how=how)
                run = runs.get((pg, sy, st))
                if st is not None and run is None:
                    end = HELD_OUT
                else:
                    ci = cell_at(run, (b[0] + b[2]) / 2.0) if run is not None else None
                    cell = run.cells.get(ci) if ci is not None else None
                    at = in_cell_frame(rec, run, ci, b) if cell is not None else None
                    if at is None:
                        end = NO_BAR
                    else:
                        end = MARKED
                        row.update(cell=ci, spot=[pg, sy, st, ci])
                        cell.__dict__.setdefault("solid_marks", []).append(dict(sub=s["id"], word=word, x=at[0], w=at[1], spot=row["spot"], how=how))
            count[end] += 1
            row["end"] = end
            rows.append(row)
    return {"flag": SOLID_ENV, "solid_heads_on_stems": sum(count.values()), "ends": dict(count), "rows": rows}


def solid_balance(report: Dict[str, Any], written_words: int, marked_bars: Iterable[Sequence[int]]) -> Dict[str, Any]:
    """Every mark filed is a red word in the file, or stands in a bar held out or written in part. `neither` must be 0."""
    marked = {tuple(k) for k in marked_bars}
    filed = [r for r in report["rows"] if r["end"] == MARKED]
    inside = 0
    for r in filed:
        r["in_a_bar_already_marked"] = tuple(r["spot"]) in marked
        inside += r["in_a_bar_already_marked"]
    return {"filed": len(filed), "words_written": int(written_words), "in_a_bar_already_marked": inside,
            "neither": len(filed) - int(written_words) - inside, "ok": len(filed) == int(written_words) + inside}


# ── 2.738 (c): a held-out staff no part can carry red bars for ──────────────────────────────────────────────────────────────────────────────
def held_staff_words(held: Sequence[Any], shown: Iterable[Tuple[int, int]], named: Iterable[Any]) -> List[Dict[str, Any]]:
    """For each staff the join held out on a system where no part is written unread for it (`shown` = the systems where one is): the named staff
    whose first bar says so -- the one printed next above it, else next below. `{staff, on, words}`. Never a note, a rest or a bar."""
    shown = set(shown)
    by_sys: Dict[Tuple[int, int], List[Any]] = collections.defaultdict(list)
    for r in named:
        by_sys[(r.page, r.system)].append(r)
    out = []
    for h in held:
        k = (h.page, h.system)
        if k in shown:
            continue
        up = max((r for r in by_sys[k] if r.staff < h.staff), key=lambda r: r.staff, default=None)
        dn = min((r for r in by_sys[k] if r.staff > h.staff), key=lambda r: r.staff, default=None)
        on = up or dn
        out.append(dict(staff=h.key, on=on.key if on else None, words="unread staff %s" % ("below" if up else "above") if on else None))
    return out


# ── 2.738 (e): what ends with nothing shown ─────────────────────────────────────────────────────────────────────────────────────────────────
def silent_exits(fates: Mapping[str, str], marks: Mapping[str, Sequence[Sequence[Any]]], heads: Iterable[str], rests: Iterable[str],
                 marked_bars: Iterable[Sequence[int]], second_looks: Iterable[Mapping[str, Any]],
                 held_staves: Iterable[str] = ()) -> Dict[str, Any]:
    """Every head and rest box the exporter did not write, by how it ends and by reason: `red_word` (a word stands at its spot), `written_ink`
    (a second box on a written mark), `on_a_held_out_staff` (that staff's bars are written red), `in_a_marked_bar` (its bar is red, held or in part) or `silent` (the file shows nothing). And GATHER's
    refused second looks at a weak head, by reason: they never became a box, so EXPORT has nothing to show for them. Counts only."""
    from . import mark_ends as ME
    bars, held = {tuple(b) for b in marked_bars}, set(held_staves)
    out: Dict[str, Any] = {}
    for fam, subs in (("heads", set(heads)), ("rests", set(rests))):
        t: Dict[str, "collections.Counter[str]"] = collections.defaultdict(collections.Counter)
        for sub in subs:
            why = fates.get(sub)
            if why is None or why in ("written", "written_relocated"):
                continue
            whats = {r[0] for r in marks.get(sub) or ()}
            end = ("red_word" if ME.SPOT in whats else "written_ink" if ME.SAME in whats or "duplicate" in why or "twin" in why else
                   HELD_OUT if "/".join(sub.split("/")[1:4]) in held or why == "staff_not_identified" or any(r[1] == OWN_STAFF_HELD_OUT for r in marks.get(sub) or ()) else
                   "in_a_marked_bar" if tuple(int(x) for x in sub.split("/")[1:5]) in bars else "silent")
            t[end][why] += 1
        out[fam] = {e: dict(sorted(c.items())) for e, c in sorted(t.items())}
        out[fam + "_silent"] = sum(t["silent"].values())
    looks = collections.Counter(str((a.get("detail") or {}).get("why") or a.get("reason")) for a in second_looks)
    return {"flag": EXITS_ENV, **out, "second_looks_refused": dict(sorted(looks.items())), "second_looks_refused_total": sum(looks.values())}


# ── 2.738 (d): EXPORT's own word for each box it held, for the loss ledger ──────────────────────────────────────────────────────────────────
def export_fates(filing: Any, subs: Iterable[str]) -> Dict[str, Dict[str, Optional[str]]]:
    """`{box: {why, shown}}` for each of `subs` the exporter refused and did not then place: the placer's own reason word (`_place_notes`), and the
    bar its red word stands in (None: the file shows nothing at its spot). Read off the filing the export itself kept; no switch, no reading."""
    from . import mark_ends as ME
    out: Dict[str, Dict[str, Optional[str]]] = {}
    for sub in subs:
        rows = (filing.marks.get(sub) or ()) if filing is not None else ()
        why = next((r[1] for r in rows if r[0] == ME.REFUSED and r[2] == "_place_notes"), None)
        if why is not None and not any(r[0] == ME.PLACED for r in rows):
            out[sub] = {"why": why, "shown": next((r[3] for r in rows if r[0] == ME.SPOT), None)}
    return out
