"""ROADMAP 2.385 -- the lost-notes ranking counts a NOTE only on evidence that it is one.

    python3 -m tools.omr.staged.lost_notes_rank extract REC.json OUT.json     # EXPORT over a saved record (no gather, no adjudication)
    python3 -m tools.omr.staged.lost_notes_rank rank EXTRACT.json --doc litolff|brahms [--json OUT]
    python3 -m tools.omr.staged.lost_notes_rank table LITOLFF_RANK.json BRAHMS_RANK.json OUT.txt

MEASURING TOOL ONLY: no reader, adjudicator or exporter is changed.

## How the OLD counter decided "this was a note" (`counted_marks.note_census`, STAGED export tap)

Every detector NOTEHEAD box of the record is a head. A head with no written twin that is not a duplicate of a written box and whose exporter fate is not a
named non-note fate (rest, beam piece, arc tail, tremolo slash, `claimed_by:*`, a dot the file attaches, a rest the file writes) is a "candidate lost note";
overlapping candidates are one note; the cluster takes the first cause of `LOST_CAUSES` among its boxes. So "a note" meant *the detector drew a head box and
nothing refused it by name* -- a statement about the DETECTOR, not about the page. A refusal the exporter can only word as "too narrow", "clipped" or "no
reason named" is therefore counted as a lost note whatever ink is under it (a stem, an accidental piece, a letter, a rest block).

## What this counter does instead (CLAUDE.md rules 7 and 8: who says it's right)

A candidate counts as a lost NOTE only on evidence that it is one, from a source that is not our own reading:

* `judged`: a mark Sean answered (`benchmarks/acceptance/judged-tiles.json`, built from `out/print/**/answers*.json`) whose tile box is the candidate's ink
  (same page, boxes overlap, the tile box is mark-sized): a duration or "it is a note" is a NOTE; "not a note" (a barline, accidental, ...) or a rest is NOT.
* `hand_truth`: a box Sean labelled on a hand-labelled page (`data/hand-truth/pages/*`, `labeler == "sean"`) of a notehead class that overlaps the
  candidate is a NOTE. (The labelled page is `labeling`, not `verified`, and is swept cell by cell: a candidate with no labelled head under it is NOT
  called a not-note from that page, only a labelled head is used as evidence.)
* anything else is `candidate, kind unknown`: a stated, separate bucket that is NEVER added into the lost-notes total.

Refused-by-design groups (the ink gate's removals: `too_narrow`, `clipped`, `other`'s `not_one_head`-style refusals) are reported as their own lines with how
many of Sean's judged marks in each were notes and how many were not; the rate is his answers and the labelled page only. A group with fewer than
`MIN_JUDGED` judged marks prints "too few judged to rate", never a rate.

`estimated real notes` for a reason = candidates in that reason * rate, only where the group is rated; a group with no rate is `unrated`.
`lost notes (evidenced)` = candidates a judged mark or the hand-labelled page calls a note; it is a floor, not an estimate.
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

DERIVED_CHECK = False

_ROOT = pathlib.Path(__file__).resolve().parents[3]
MIN_JUDGED = 10          # a group with fewer judged marks is "too few judged to rate"
#: a tile box counts as the candidate's ink only when it is mark-sized: its area within this factor of the head box's (a window of two bars is not a mark)
SIZE_FACTOR = 4.0
#: a detector head box is about this many page px^2 at 600 dpi (median of both plates' head boxes, measured on the 20261130-night records); sizes only the "is the tile box a mark" test
MEDIAN_HEAD_AREA = 475.0

NOTE_ANSWERS = frozenset({"duration", "duration_multi", "is_a_note"})
NOT_NOTE_ANSWERS = frozenset({"not_a_note", "rest"})
HAND_TRUTH_HEAD = "notehead"          # class prefix of a labelled head

# ───────────────────────────── 1. extract: the census's candidate lists, from a saved record ─────────────────────────────


def extract(record_path: str, out_path: str) -> Dict[str, Any]:
    """EXPORT over the saved record (`counted_marks.tapped_export`: no gather, no adjudication). Keeps, per detector head box: page, box, exporter fate; and the
    census's own lost lists (clusters of head keys, by cause) plus its counts, so the ranking can be reproduced and re-cut."""
    from . import counted_marks as CM
    from .record_io import load_record
    result = load_record(record_path)
    if "record" not in result:
        result = {"record": result, "summary": {}}
    orig = CM.note_census
    cap: Dict[str, Any] = {}

    def wrapped(heads, wk, rk=(), **k):
        k["keep_lists"] = True
        cap["heads"] = heads
        return orig(heads, wk, rk, **k)
    CM.note_census = wrapped
    try:
        _xml, _report, census = CM.tapped_export(result)
    finally:
        CM.note_census = orig
    heads = cap["heads"]
    lost = census["lost_lists"]
    out = {
        "record": str(record_path),
        "census": census["notes"],
        "boxes": census["boxes"],
        "heads": {k: {"page": h["page"], "box": h.get("box"), "fate": h.get("fate")} for k, h in heads.items()},
        "lost": lost,
    }
    with open(out_path, "w") as fh:
        json.dump(out, fh)
    return out


# ───────────────────────────── 2. the evidence ─────────────────────────────

def _area(b: Sequence[float]) -> float:
    return max(0.0, b[2] - b[0]) * max(0.0, b[3] - b[1])


def _tile_page(row: Dict[str, Any]) -> Optional[int]:
    from .judged import key_place, row_place
    pl = row_place(row)
    if pl is not None:
        return pl[0]
    for s in (row.get("subjects") or [row.get("subject")]):
        k = key_place(s)
        if k is not None:
            return k[0]
    return None


def _tile_box(row: Dict[str, Any]) -> Optional[List[float]]:
    from .judged import row_box
    return row_box(row) or (row.get("page_box") if isinstance(row.get("page_box"), list) else None)


def judged_marks(index: Dict[str, Any], doc: str, heads: Optional[Dict[str, Dict[str, Any]]] = None) -> List[Dict[str, Any]]:
    """Sean's answers that say note or not-note, for this plate: `{page, box, says, item, tile, answer, key, how}`. `says` is `note` / `not_note`. Only a glyph
    tile of this document; a follow-up question and an answer that is neither is left out (never turned into a verdict, rule 8). WHERE the mark is:
    `box` -- the tile's own box when it is mark-sized (`how = tile_box`); an older tile that boxed a window of two bars is placed by its glyph KEY in this record
    only where that head's centre lies inside the window (`judged.box_matches`, the check `judged.score` uses; `how = key_in_window`, `key` set). A tile
    that is neither is `unplaced` and used nowhere."""
    from .judged import box_matches
    out = []
    for r in index["tiles"]:
        if r.get("doc") != doc or r.get("followup") or r.get("subject_kind") != "glyph":
            continue
        kind = r.get("answer_kind")
        if kind in NOTE_ANSWERS:
            says = "note"
        elif kind in NOT_NOTE_ANSWERS:
            says = "not_note"
        else:
            continue
        pg, bx = _tile_page(r), _tile_box(r)
        if bx is None or len(bx) != 4:
            continue
        row = {"page": pg, "says": says, "item": r.get("item"), "tile": r.get("tile"), "answer": r.get("answer"), "key": None}
        bx = [float(x) for x in bx]
        if _area(bx) <= SIZE_FACTOR * MEDIAN_HEAD_AREA:
            out.append(dict(row, box=bx, how="tile_box"))
            continue
        subs = r.get("subjects") or ([r["subject"]] if r.get("subject") else [])
        h = heads.get(subs[0]) if heads is not None and len(subs) == 1 else None
        if h is not None and h.get("box") and box_matches(h["box"], bx):
            out.append(dict(row, page=h["page"], box=[float(x) for x in h["box"]], how="key_in_window", key=subs[0]))
        else:
            out.append(dict(row, box=bx, how="unplaced"))
    return out


#: Sean's answers on "is the boxed mark a notehead? if yes its value, if no what is it" sheets that `judged.build_index` does not read (it reads `answers.json`
#: only; these are `answers_<sheet>.json`), each with the manifest that carries the BOX of every tile: `(answers file, manifest file, box key)`, under out/print.
SHEETS: Tuple[Tuple[str, str, str], ...] = tuple(
    ("ledger-sheets/answers_%s_%s.json" % (g, p), "ledger-sheets/%s_%s_24.manifest.json" % (g, p), "box_page_px")
    for g, p in (("too_narrow", "litolff"), ("too_narrow", "brahms"), ("chord_value_undecided", "litolff"), ("chord_value_undecided", "brahms"),
                 ("dropped_at_render", "litolff"), ("dropped_at_render", "brahms"), ("no_pitch", "brahms"))
) + (
    ("claimed-ink/answers_gate_removes.json", "claimed-ink/gate_removes_24.manifest.json", "box_page_px"),
    ("extra-notes/answers_litolff_N.json", "extra-notes/litolff_N_notes_lowconf_no_clean_head.manifest.json", "box_page_px"),
    ("small-marks-claim/answers_tremolo_or_note_12.json", "small-marks-claim/tremolo_or_note_12.manifest.json", "page_box"),
)

_VALUE_WORD = r"(?:whole|half|quarter|eighth|8th|16th|sixteenth|32nd|dotted)"


def classify_words(text: str) -> str:
    """OUR reading of Sean's words on a note-or-not sheet: `note` / `not_note` / `grace` / `unclear`. His words stay verbatim in the row; this is a
    conservative parse and a doubt is `unclear` (never counted, rule 8). A rest is not a note; a grace note is named apart (in neither count); a value word with
    note/head is a note (`part of a half note, but the box is too small` is a real half note); a stem or flag of a note is `unclear` (its head is another box);
    anything else that names a mark that is not a head is `not_note`."""
    t = text.lower().strip()
    if "grace" in t:
        return "grace"
    if re.search(r"\brests?\b", t):
        return "not_note"
    if re.match(r"^(a |the )?(stem|flag)\b", t) or re.search(r"\bstem (and|of)\b", t):
        return "unclear"
    if re.search(_VALUE_WORD + r"[ -]+(?:note|notes|note-heads?|noteheads?|heads?)\b", t) or re.match(r"^(dotted )?(half|quarter|eighth|16th|whole)$", t):
        return "note"
    if re.search(r"\b(clef|beam|natural|sharp|flat|accidental|barline|bar line|bracket|arc|slur|tie|tremolo|slash|dot|staccato|letter|rehearsal|"
                 r"dynamic|staff line|dim\.?|f|sf)\b", t):
        return "not_note"
    return "unclear"


def sheet_marks(print_dir: pathlib.Path, doc: str) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Sean's answers on `SHEETS` for this plate: `{page, box, says, item, tile, answer, key, how='sheet_box'}`. The box is the reader's own head box of
    that tile (from the sheet's manifest). `unclear` and `grace` answers are counted apart in the second return, never as a note or not-note."""
    out: List[Dict[str, Any]] = []
    apart: collections.Counter = collections.Counter()
    for ans_rel, man_rel, boxkey in SHEETS:
        ap, mp = print_dir / ans_rel, print_dir / man_rel
        if not ap.exists() or not mp.exists():
            apart["sheet_file_missing"] += 1
            continue
        d = json.loads(ap.read_text())
        man = json.loads(mp.read_text())
        tiles = {str(t["n"] if "n" in t else t.get("tile")): t for t in man["tiles"]}
        for key, text in (d.get("answers") or {}).items():
            t = tiles.get(str(key))
            if t is None or not isinstance(text, str) or (t.get("plate") or man.get("plate") or doc) != doc:
                continue
            box = t.get(boxkey)
            page = t.get("page", (t.get("place") or {}).get("page"))
            if not box or page is None:
                apart["no_box"] += 1
                continue
            says = classify_words(text)
            if says in ("grace", "unclear"):
                apart[says] += 1
                continue
            out.append({"page": int(page), "box": [float(x) for x in box], "says": says, "item": ans_rel, "tile": str(key), "answer": text, "key": None,
                        "how": "sheet_box"})
    return out, dict(apart)


def _iou(a: Sequence[float], b: Sequence[float]) -> float:
    iw, ih = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    if iw <= 0 or ih <= 0:
        return 0.0
    i = iw * ih
    return i / (_area(a) + _area(b) - i)


def dedupe(marks: Sequence[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """One judged mark per place and verdict: two sheets that judged the same ink the same way count once (one answer, not two). Opposite answers on one ink
    are both kept (they show as a `conflict`)."""
    kept: List[Dict[str, Any]] = []
    for m in marks:
        if any(k["page"] == m["page"] and k["says"] == m["says"] and k["how"] != "unplaced" and m["how"] != "unplaced" and _iou(k["box"], m["box"]) >= 0.5
               for k in kept):
            continue
        kept.append(m)
    return kept


def hand_truth_heads(edition_dir: pathlib.Path) -> List[Dict[str, Any]]:
    """What Sean hand-labelled on a hand-labelled page, in PAGE px (`page` = the PDF page index, the page file's own name): `{kind: "head", page, box}` for a
    head he labelled, and `{kind: "swept_cell", page, box}` for a cell he swept (stamped `inspected`: every ink in it was looked at and boxed or left). A page
    is `labeling`, not `verified`, so only a cell he swept counts as looked at."""
    out = []
    if not edition_dir.is_dir():
        return out
    for f in sorted(edition_dir.glob("*.json")):
        if f.name.endswith(".review.json") or not f.stem.isdigit():
            continue
        d = json.loads(f.read_text())
        for b in d.get("boxes", []):
            if b.get("labeler") == "sean" and str(b.get("cls", "")).startswith(HAND_TRUTH_HEAD) and b.get("rect"):
                out.append({"kind": "head", "page": int(f.stem), "box": [float(x) for x in b["rect"]]})
        for c in d.get("cells", []):
            if c.get("inspected") and c.get("rect"):
                out.append({"kind": "swept_cell", "page": int(f.stem), "box": [float(x) for x in c["rect"]]})
    return out


def _overlaps(a: Sequence[float], b: Sequence[float]) -> bool:
    from .judged import boxes_overlap
    return bool(boxes_overlap(a, b)[0])


def _mark_on(m: Dict[str, Any], key: Optional[str], page: int, box: Optional[Sequence[float]]) -> bool:
    """A placed judged mark is ON a head: by its key where the tile was placed by key, else by ink overlap with a mark-sized tile box."""
    if m["how"] == "unplaced" or m["page"] != page:
        return False
    if m["key"] is not None:
        return m["key"] == key
    return bool(box) and _overlaps(box, m["box"]) and _area(box) <= SIZE_FACTOR * max(_area(m["box"]), 1.0) and _area(m["box"]) <= SIZE_FACTOR * max(_area(box), 1.0)


def evidence_for(page: int, members: Sequence[Tuple[str, Optional[Sequence[float]]]], marks: Sequence[Dict[str, Any]], hand: Sequence[Dict[str, Any]]
                 ) -> Tuple[str, str]:
    """`(kind, source)` for one candidate (a cluster's `(key, box)` head boxes on one page): `note` / `not_note` / `conflict` / `unknown`, and where it came
    from (`judged`, `hand_truth`, `none`). Judged marks that disagree on one candidate are a `conflict` (counted nowhere as a note)."""
    says = {m["says"] for m in marks if any(_mark_on(m, k, page, b) for k, b in members)}
    if len(says) == 2:
        return "conflict", "judged"
    if says:
        return next(iter(says)), "judged"
    heads = [h for h in hand if h["page"] == page and h.get("kind", "head") == "head"]
    if any(b and _overlaps(b, h["box"]) for h in heads for _k, b in members):
        return "note", "hand_truth"
    # a swept cell with no head he labelled under the candidate: he looked at that ink and drew no head there
    for c in hand:
        if c["page"] == page and c.get("kind") == "swept_cell" and any(b and _inside((b[0] + b[2]) / 2, (b[1] + b[3]) / 2, c["box"]) for _k, b in members):
            return "not_note", "hand_truth"
    return "unknown", "none"


def _inside(x: float, y: float, rect: Sequence[float]) -> bool:
    return rect[0] <= x <= rect[2] and rect[1] <= y <= rect[3]


# ───────────────────────────── 3. the ranking ─────────────────────────────

def reason_of(fate: Optional[str]) -> str:
    """The reason a head box goes by: the census's own `fate_group` (written / duplicate / the lost causes), with the exporter's named non-note refusals split
    in two -- `ink_gate_claimed_by` (the ink gate's removals: the ink is another mark's) and `named_non_note` (a rest, beam piece, arc tail, dynamic letter...)."""
    from .counted_marks import fate_group
    g = fate_group(fate)
    if g == "non_note":
        return "ink_gate_claimed_by" if str(fate).startswith("not_a_notehead:claimed_by") else "named_non_note"
    return g


def _tally(c: Dict[str, int]) -> Dict[str, Any]:
    n_note, n_not = int(c.get("note", 0)), int(c.get("not_note", 0))
    n = n_note + n_not
    rate = (n_note / n) if n >= MIN_JUDGED else None
    return {"n": n, "note": n_note, "not_note": n_not, "rate": rate}


def rank(ext: Dict[str, Any], marks: Sequence[Dict[str, Any]], hand: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Per reason: the candidates of the census (clusters), what the evidence says of each, and the judged note-rate -- Sean's answers on marks that sit on a
    head box of THAT reason's exporter fate (best ink overlap, so a duplicate box beside it does not take the answer), whether or not the census clustered
    that box away. A reason with fewer than `MIN_JUDGED` judged marks has no rate and no estimate. `refused` carries the by-design groups (never in the
    lost-notes total) with their box counts and rates; `control` the same for `written` boxes."""
    heads = ext["heads"]
    by_page: Dict[int, List[Tuple[str, Dict[str, Any]]]] = collections.defaultdict(list)
    for k, h in heads.items():
        if h.get("box"):
            by_page[h["page"]].append((k, h))
    # a head that is a candidate goes by its CLUSTER's cause (a head the exporter wrote but then lost with its bar has fate `written` and cause
    # `dropped_at_render`); every other head goes by its fate. Sean's sheets were random draws from the groups as they stood then, so the judged marks that
    # are still candidates now are a random draw from the candidates now.
    cause_of_key = {m: cause for cause, cl in ext["lost"].items() for members in cl for m in members}
    by_reason: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    by_fate: Dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for m in marks:
        if m["how"] == "unplaced":
            continue
        best, best_iou = None, 0.0
        for k, h in by_page.get(m["page"], ()):
            if _mark_on(m, k, h["page"], h["box"]):
                iou = _iou(h["box"], m["box"]) if m["key"] is None else 1.0
                if best is None or iou > best_iou:
                    best, best_iou, best_key = h, iou, k
        if best is not None:
            by_reason[cause_of_key.get(best_key) or reason_of(best.get("fate"))][m["says"]] += 1
            by_fate[(cause_of_key.get(best_key) or reason_of(best.get("fate"))) + ":" + str(best.get("fate"))][m["says"]] += 1
    rows: Dict[str, Dict[str, Any]] = {}
    for cause, clusters in ext["lost"].items():
        ev: collections.Counter = collections.Counter()
        src: collections.Counter = collections.Counter()
        fates: collections.Counter = collections.Counter()
        for members in clusters:
            page = heads[members[0]]["page"]
            kind, source = evidence_for(page, [(m, heads[m].get("box")) for m in members], marks, hand)
            ev[kind] += 1
            if kind != "unknown":
                src[source] += 1
            fates[str(heads[members[0]].get("fate"))] += 1
        r = {"candidates": len(clusters), "evidence": dict(ev), "sources": dict(src), "by_fate": dict(fates)}
        # the rate is over the candidates the evidence settles (a judged mark or the hand-labelled page): Sean's answers and his labelled page only
        r["judged"] = _tally({"note": ev.get("note", 0), "not_note": ev.get("not_note", 0)})
        r["rate"] = r["judged"]["rate"]
        r["estimated_real"] = round(r["candidates"] * r["rate"]) if r["rate"] is not None else None
        r["evidenced_notes"] = int(ev.get("note", 0))
        r["kind_unknown"] = int(ev.get("unknown", 0)) + int(ev.get("conflict", 0))
        rows[cause] = r
    in_lost = {m for cl in ext["lost"].values() for members in cl for m in members}
    refused: Dict[str, Dict[str, Any]] = {}
    control: Dict[str, Dict[str, Any]] = {}
    counts: collections.Counter = collections.Counter(reason_of(h.get("fate")) for k, h in heads.items() if k not in in_lost)
    for g in ("ink_gate_claimed_by", "named_non_note", "duplicate"):
        refused[g] = {"boxes": int(counts.get(g, 0)), "judged": _tally(by_reason.get(g, collections.Counter()))}
    control["written"] = {"boxes": int(counts.get("written", 0)), "judged": _tally(by_reason.get("written", collections.Counter()))}
    fate_detail = {f: dict(c) for f, c in by_fate.items() if sum(c.values()) >= 1}
    placed = collections.Counter(m["how"] for m in marks)
    return {"record": ext.get("record"), "census_old": ext["census"], "reasons": rows, "refused": refused, "control": control, "judged_by_fate": fate_detail,
            "judged_marks_placed": dict(placed), "judged_marks_used": len(marks) - placed.get("unplaced", 0), "hand_truth_heads_used": sum(1 for h in hand if h.get("kind", "head") == "head")}


def _rate_cell(j: Dict[str, Any]) -> str:
    if j["rate"] is not None:
        return "%3.0f%% (n=%d: %d note, %d not)" % (100 * j["rate"], j["n"], j["note"], j["not_note"])
    return "too few judged to rate (n=%d: %d note, %d not)" % (j["n"], j["note"], j["not_note"])


def format_table(ranks: Dict[str, Dict[str, Any]]) -> List[str]:
    """One small text table per plate. Section 1: the census's candidates by reason -- count (the OLD number), the judged note-rate with n, the estimated real
    notes (count * rate; `unrated` where fewer than MIN_JUDGED marks are judged), the candidates a judged mark or the hand-labelled page calls a note
    (`evidenced`, a floor) and the candidates of unknown kind (never added into the lost-notes total). Section 2: refused-by-design groups, boxes and rate,
    never in the total. Section 3: the control (written boxes), which can fail: a rate far from 100% means the matching of marks to boxes is broken."""
    lines = []
    for plate, rk in ranks.items():
        lines.append("== %s  (old counter: %d candidate lost notes; judged marks placed %d of which %s; hand-labelled heads %d)" % (
            plate, rk["census_old"]["candidate_lost"], rk["judged_marks_used"], dict(rk["judged_marks_placed"]), rk["hand_truth_heads_used"]))
        lines.append("   record: %s" % pathlib.Path(rk["record"] or "?").name)
        lines.append("1. CANDIDATE LOST NOTES BY REASON (old count; rated only from Sean's judged marks and his labelled page)")
        lines.append("%-18s %6s  %-46s %-10s %9s %13s" % ("reason", "count", "judged note-rate (n)", "est. real", "evidenced", "kind unknown"))
        order = sorted(rk["reasons"].items(), key=lambda kv: -(kv[1]["estimated_real"] if kv[1]["estimated_real"] is not None else kv[1]["evidenced_notes"]))
        for cause, r in order:
            est = str(r["estimated_real"]) if r["estimated_real"] is not None else "unrated"
            lines.append("%-18s %6d  %-46s %-10s %9d %13d" % (cause, r["candidates"], _rate_cell(r["judged"]), est, r["evidenced_notes"], r["kind_unknown"]))
        tot_c = sum(r["candidates"] for r in rk["reasons"].values())
        tot_e = sum(r["evidenced_notes"] for r in rk["reasons"].values())
        tot_k = sum(r["kind_unknown"] for r in rk["reasons"].values())
        rated = sum(r["estimated_real"] for r in rk["reasons"].values() if r["estimated_real"] is not None)
        unrated = sum(r["candidates"] for r in rk["reasons"].values() if r["estimated_real"] is None)
        lines.append("%-18s %6d  evidenced notes (floor, judged or hand-labelled) %d | kind unknown (not in the total) %d | rated estimate %d + unrated candidates %d" % (
            "TOTAL", tot_c, tot_e, tot_k, rated, unrated))
        lines.append("2. REFUSED BY DESIGN (head boxes; never in the lost-notes total)")
        for g, r in rk["refused"].items():
            lines.append("%-18s %6d  %s" % (g, r["boxes"], _rate_cell(r["judged"])))
        lines.append("3. CONTROL (written boxes: his answers should say note; each not-note is a note the file writes that is not one -- a real fault, not a matching error)")
        for g, r in rk["control"].items():
            lines.append("%-18s %6d  %s" % (g, r["boxes"], _rate_cell(r["judged"])))
        lines.append("")
    return lines


def all_evidence(doc: str, heads: Dict[str, Dict[str, Any]], root: pathlib.Path = _ROOT) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """`(judged marks, hand-labelled heads)` for one plate: the committed index of Sean's answers (`judged-tiles.json`) + his note-or-not sheets
    (`SHEETS`), one mark per place and verdict; his hand-labelled Brahms page (Breitkopf 317803) for `brahms`."""
    index = json.load(open(root / "benchmarks" / "acceptance" / "judged-tiles.json"))
    sheets, _apart = sheet_marks(root / "out" / "print", doc)
    marks = dedupe(sheets + judged_marks(index, doc, heads))
    hand = hand_truth_heads(root / "data" / "hand-truth" / "pages" / "imslp317803") if doc == "brahms" else []
    return marks, hand


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(prog="lost_notes_rank")
    sub = ap.add_subparsers(dest="cmd", required=True)
    e = sub.add_parser("extract")
    e.add_argument("record")
    e.add_argument("out")
    r = sub.add_parser("rank")
    r.add_argument("extract")
    r.add_argument("--doc", required=True, choices=("litolff", "brahms"))
    r.add_argument("--json")
    t = sub.add_parser("table")
    t.add_argument("litolff_rank")
    t.add_argument("brahms_rank")
    t.add_argument("out")
    a = ap.parse_args(list(argv) if argv is not None else None)
    if a.cmd == "extract":
        o = extract(a.record, a.out)
        print(json.dumps(o["census"]))
        return 0
    if a.cmd == "rank":
        ext = json.load(open(a.extract))
        marks, hand = all_evidence(a.doc, ext["heads"])
        rk = rank(ext, marks, hand)
        if a.json:
            json.dump(rk, open(a.json, "w"), indent=1)
        print("\n".join(format_table({a.doc: rk})))
        return 0
    lit, bra = json.load(open(a.litolff_rank)), json.load(open(a.brahms_rank))
    open(a.out, "w").write("\n".join(format_table({"litolff": lit, "brahms": bra})) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
