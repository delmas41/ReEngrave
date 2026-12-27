"""ROADMAP 2.526 -- SEAN'S JUDGED ANSWERS, CHECKED AGAINST THE WRITTEN FILE.

    python3 -m tools.omr.staged.judged score-file EXPORT.musicxml --doc litolff|brahms [--symbols S.json | --record REC.json] [--list]
    python3 -m tools.omr.staged.judged score-file OFF.musicxml ON.musicxml --doc litolff        # + the right -> wrong list, by place
    python3 -m tools.omr.staged.judged score-file EXPORT.musicxml --doc litolff --plant drop:40  # the control that can fail

WHY (the cause). `judged score` reads the RECORD's verdicts and never the exported file. A lane that changes only how the file is written
(an EXPORT rule: 2.519's wind and brass voices) therefore had no third measure (CLAUDE.md rule 4: "how many of his judged answers went
right -> wrong"): the record is identical in both arms. The process lesson: a measure that reads one stage cannot judge a lane that
changes another; the third measure must read the thing the lane changes -- the file.

WHAT IT READS. The traced export (`lane_report.traced_export`: every `<note>` carries `rg="glyph/<page>/<system>/<staff>/<cell>/<n>"`,
a whole-bar rest written from a cell's verdict carries `rg="cell/<page>/<system>/<staff>/<cell>"`) and the page box of each stamp (the arm's
`.symbols.json` hosts, or the record's glyph boxes). Sean's answers are the committed judged index (`judged.load_index()`: `judged.INDEX_PATH` plus the Litolff answers carried to the full-size scan, ROADMAP 2.689), nothing else.

HOW AN ANSWER IS PLACED (CLAUDE.md s6: by PLACE, never by glyph id alone). The tile's `position` (page, system, staff, cell, page box), else
the cell its glyph key names with a MARK-sized page box (the old galleries kept the key and the box). A written note is AT that place when its
own stamp names the same (page, system, staff, cell) and its page box overlaps the tile's box (`judged.boxes_overlap`); of several, the nearest
centre. A whole-bar rest answer on a `cell/..` subject is the bar that carries that cell. An answer with no such place is COUNTED `no_place`
with its reason, never scored right: a tile WINDOW (a crop, not the mark), no box at all, no cell, a page the file does not hold, a bar-level
answer about several values, and a box that overlaps a note only in ANOTHER cell (a different gather's numbering).

THE KINDS THE FILE CAN SHOW. value (a note's printed type and dots against his; the dot is its own mark, as `lane_report._right_value`), rest
(a rest of that value, or the whole-bar rest), not a note (no pitched `<note>` written from that ink), is a note (one is), arc (a `<tie>` or
a `<slur>` at that mark: his word against the kind the file wrote there).

THE STATUSES. right / wrong -- the file says it PLAIN (a note not drawn blue or red, in a bar with no red mark when wrong); not_written -- the
file writes nothing there; marked -- the file itself shows the place as a guess or unread: the note is blue (GUESSED) or red (UNREAD), or it is
WRONG in a bar that carries a red mark, so Sean sees it (`would` says what it would be if plain: right / wrong); no_place. A `right -> wrong`
is a plain claim that went wrong and must be 0; `right -> marked (would be wrong)` is a claim that became a flagged guess, listed apart.

IT MUST BE ABLE TO FAIL (CLAUDE.md rule 7). `--plant` writes a copy of the file with one fault planted -- notes dropped, a value changed, a
tie turned into a slur, a note invented where he says there is none, a rest changed to a note -- and the same answers re-scored: the
matching answers must leave `right`. The tests do it on bars of the real 20261213-night export and the real judged tiles that sit on them.
"""
from __future__ import annotations

import argparse
import copy
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from . import bar_truth as BT
from . import judged as J
from . import lane_report as L

Place = Tuple[int, int, int, int]

#: both sides of a tile's page box at most this many px (600 dpi) for it to be a MARK's box; a bigger box is a crop window around it
#: (`judged.with_derived_positions`, ROADMAP 2.244: "a window overlaps neighbours and is not a mark's place").
MARK_MAX_SIDE = 120.0
_CELL_STAMP = re.compile(r"cell/(-?\d+)/(\d+)/(\d+)/(\d+)$")

#: the answer kinds the table has a row for, in print order; the label is how a musician says it
KINDS = ("value", "rest", "not_a_note", "is_a_note", "arc")
KIND_LABEL = {"value": "written value", "rest": "rest", "not_a_note": "not a note", "is_a_note": "is a note", "arc": "arc kind (tie / slur)"}
STATUSES = ("right", "wrong", "not_written", "marked", "no_place")
_KIND_OF_ANSWER = {"duration": "value", "duration_multi": "value", "rest": "rest", "not_a_note": "not_a_note", "is_a_note": "is_a_note", "arc": "arc"}


# ───────────────────────────── 1. the written file, by place ─────────────────────────────

def stamp_place(rg: Optional[str]) -> Optional[Place]:
    """The cell a written note was written from: `glyph/p/s/st/c/n` or `cell/p/s/st/c` -> (page, system, staff, cell)."""
    c = BT.cell_of_rg(rg)
    if c:
        return c
    m = _CELL_STAMP.match(rg or "")
    return tuple(int(x) for x in m.groups()) if m else None      # type: ignore[return-value]


def boxes_from_symbols(sym: Dict[str, Any]) -> Dict[str, List[float]]:
    """`{rg: page box}` from an arm's saved `.symbols.json` (`lane_report.run_arm`): the hosts carry the box the note was written from."""
    return {h["rg"]: [float(x) for x in h["box"]] for h in sym.get("hosts", ()) if h.get("rg") and h.get("box")}


def boxes_from_record(record: pathlib.Path) -> Dict[str, List[float]]:
    """`{rg: page box}` from a record's gathered boxes (streamed: a Brahms record is 2 GB)."""
    return {k: list(v["box"]) for k, v in L.glyph_boxes(J.iter_array(record, "observations")).items()}


class View:
    """A written file read by place. `hosts` = every printed `<note>` (a head, a rest) with its stamp; `bars` = per cell, the part-measures
    that carry it."""

    def __init__(self) -> None:
        self.hosts: List[dict] = []
        self.by_cell: Dict[Place, List[dict]] = defaultdict(list)
        self.pages: set = set()
        self.bars: Dict[Place, List[dict]] = defaultdict(list)


def read_view(xml: str, boxes: Dict[str, Sequence[float]]) -> View:
    """Every printed note / rest of the file, stamped with its own place and box, and how it is drawn (plain / blue / red) and whether the
    bar it sits in carries a red mark (`bar_truth.red_marks_of`). Unprinted copies (`print-object="no"`) are not on the page and are left out."""
    root = ET.fromstring(xml)
    v = View()
    for part in root.findall("part"):
        pid = part.get("id")
        for m in part.findall("measure"):
            red = bool(BT.red_marks_of(m))
            bar_hosts: List[dict] = []
            for el in m.findall("note"):
                if el.get("print-object") == "no":
                    continue
                rg = el.get("rg")
                r = el.find("rest")
                notations = el.find("notations")
                tie = {t.get("type") for t in el.findall("tie") if t.get("type")}
                tie |= {t.get("type") for t in el.findall("notations/tied") if t.get("type")}
                slur = {s.get("type") for s in el.findall("notations/slur") if s.get("type")}
                h = dict(rg=rg, cell=stamp_place(rg), part=pid, measure=m.get("number"), kind="rest" if r is not None else "note",
                         whole_bar=bool(r is not None and r.get("measure") == "yes"), type=L.printed_type(el), has_type=el.find("type") is not None,
                         sub=dict(dot=["."] * len(el.findall("dot"))), pitched=el.find("pitch") is not None,
                         pitch=("%s%s%s" % (el.findtext("pitch/step"), el.findtext("pitch/alter") or "", el.findtext("pitch/octave"))
                                if el.find("pitch") is not None else None),
                         chord=el.find("chord") is not None, flag=BT.flag_of(el), bar_red=red, tie=tie, slur=slur,
                         box=(list(boxes[rg]) if rg in boxes else None))
                if notations is None:
                    h["slur"] = set()
                v.hosts.append(h)
                bar_hosts.append(h)
                if h["cell"]:
                    v.by_cell[h["cell"]].append(h)
                    v.pages.add(h["cell"][0])
            for c in {h["cell"] for h in bar_hosts if h["cell"]}:
                mine = [h for h in bar_hosts if h["cell"] == c]
                v.bars[c].append(dict(part=pid, measure=m.get("number"), hosts=bar_hosts, mine=mine, red=red,
                                      rank=(sum(1 for h in mine if h["pitched"]), len(mine), len(bar_hosts))))
    return v


# ───────────────────────────── 2. where a judged answer sits ─────────────────────────────

def place_of_row(row: Dict[str, Any]) -> Tuple[Optional[Dict[str, Any]], str]:
    """`({place, box, how}, "")` or `(None, reason)`. `position` first (2.231: page, system, staff, cell, page box); else the cell a glyph key
    names with a MARK-sized page box; a `cell/..` subject is the bar. Everything else has no place, and says why."""
    pl, bx = J.row_place(row), J.row_box(row)
    if pl is not None and bx is not None:
        return dict(place=pl, box=bx, how="position"), ""
    sub = row.get("subject")
    kp = J.key_place(sub)
    pb = row.get("page_box")
    pb = [float(x) for x in pb] if isinstance(pb, list) and len(pb) == 4 else None
    if kp is not None:
        if pb is None:
            return None, "no page box in the gallery (the old key alone is one gather's detector order)"
        if max(pb[2] - pb[0], pb[3] - pb[1]) <= MARK_MAX_SIDE:
            return dict(place=kp, box=pb, how="key+box"), ""
        return None, "the box is a tile window, not the mark's own box"
    if isinstance(sub, str) and sub.startswith("cell/"):
        m = re.match(r"cell/(-?\d+)/(\d+)/(\d+)/(\d+)$", sub)
        if m:
            return dict(place=tuple(int(x) for x in m.groups()), box=pb, how="cell"), ""
    return None, "no glyph or cell subject in the gallery"


def _centre(b: Sequence[float]) -> Tuple[float, float]:
    return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2


def at_place(view: View, place: Place, box: Sequence[float], want: str = "any") -> Tuple[Optional[dict], str]:
    """The written note / rest at a place: its stamp names the cell and its page box overlaps the tile's box; nearest centre. `want` filters
    to pitched heads (`note`) or rests (`rest`). `(host, how)`: how is `found`, `nothing` (the page is held and nothing is there),
    `other_cell` (a note overlaps the box in ANOTHER cell: the tile's cell numbering is another gather's), `no_page`."""
    if place[0] not in view.pages:
        return None, "no_page"
    cx, cy = _centre(box)
    best = None
    for h in view.by_cell.get(place, ()):
        if h["box"] is None or not J.boxes_overlap(h["box"], box)[0]:
            continue
        if want == "note" and not h["pitched"] or want == "rest" and h["kind"] != "rest":
            continue
        hx, hy = _centre(h["box"])
        d = (hx - cx) ** 2 + (hy - cy) ** 2
        if best is None or d < best[0]:
            best = (d, h)
    if best is not None:
        return best[1], "found"
    for h in view.hosts:
        if h["cell"] and h["cell"][0] == place[0] and h["cell"] != place and h["box"] is not None and J.boxes_overlap(h["box"], box)[0] \
                and (want == "any" or want == "note" and h["pitched"] or want == "rest" and h["kind"] == "rest"):
            return h, "other_cell"
    return None, "nothing"


# ───────────────────────────── 3. one comparator per answer kind ─────────────────────────────

def _res(status: str, note: str, **kw: Any) -> Dict[str, Any]:
    return dict(status=status, note=note, would=kw.pop("would", None), mark=kw.pop("mark", None), host=kw.pop("host", None), **kw)


def _seen(h: dict, verdict: str, note: str, **kw: Any) -> Dict[str, Any]:
    """right / wrong as the FILE shows it: a blue or red note, or a wrong note in a red-marked bar, is `marked` (it says it may be wrong)."""
    if h["flag"] in ("blue", "red"):
        return _res("marked", note, would=verdict, mark=h["flag"], host=h, **kw)
    if verdict == "wrong" and h["bar_red"]:
        return _res("marked", note, would=verdict, mark="red bar", host=h, **kw)
    return _res(verdict, note, host=h, **kw)


def beats_of(h: dict) -> Optional[float]:
    return L.written_beats(h)


def _fmt(h: dict) -> str:
    return "%s%s %s" % (h["type"], "." * len(h["sub"]["dot"]), "rest" if h["kind"] == "rest" else (h["pitch"] or "note"))


def judge_value(view: View, row: dict, where: dict) -> Dict[str, Any]:
    h, how = at_place(view, where["place"], where["box"])
    if how == "no_page":
        return _res("no_place", "the file holds no note of page %d" % where["place"][0])
    if h is None:
        return _res("not_written", "nothing written there")
    if how == "other_cell":
        return _res("no_place", "a note overlaps the box in cell %s, not %s (another gather's numbering)" % ("/".join(map(str, h["cell"])), "/".join(map(str, where["place"]))))
    if h["kind"] == "rest":
        return _seen(h, "wrong", "the file writes a rest here (%s); he says %s" % (_fmt(h), row["answer"]))
    if not h["has_type"] or beats_of(h) is None:
        return _res("no_place", "the written note carries no printed value to compare")
    ok = L._right_value(h, row["value"])
    return _seen(h, "right" if ok else "wrong", "the file writes %s" % _fmt(h))


def _rest_ok(h: dict, want: float) -> bool:
    if h["whole_bar"]:
        return abs(want - 4.0) < 1e-6
    b = beats_of(h)
    return b is not None and (abs(b - want) < 1e-6 or abs(L._TYPE_BEATS.get(h["type"], -1) - want) < 1e-6)


def judge_rest(view: View, row: dict, where: dict) -> Dict[str, Any]:
    want = row["value"]
    if where["how"] == "cell":
        # the bar: only a whole-bar rest is a bar-level answer; any other rest cannot be told from the bar's other rests
        if abs(want - 4.0) > 1e-6:
            return _res("no_place", "a bar-level answer about a rest that is not the whole-bar rest")
        if where["place"][0] not in view.pages:
            return _res("no_place", "the file holds no note of page %d" % where["place"][0])
        bars = view.bars.get(where["place"])
        if not bars:
            return _res("not_written", "the file writes no bar at that cell")
        b = sorted(bars, key=lambda x: x["rank"], reverse=True)[0]
        mine = b["mine"]
        if all(h["kind"] == "rest" for h in mine) and any(h["whole_bar"] or h["type"] == "whole" for h in mine):
            h = [x for x in mine if x["whole_bar"] or x["type"] == "whole"][0]
            return _seen(h, "right", "the bar is a whole-bar rest")
        h = sorted(mine, key=lambda x: (x["kind"] != "note",))[0]
        return _seen(h, "wrong", "the bar holds %s" % ", ".join(sorted({_fmt(x) for x in mine})[:3]))
    h, how = at_place(view, where["place"], where["box"])
    if how == "no_page":
        return _res("no_place", "the file holds no note of page %d" % where["place"][0])
    if h is None:
        return _res("not_written", "nothing written there")
    if how == "other_cell":
        return _res("no_place", "a mark overlaps the box in another cell (another gather's numbering)")
    if h["kind"] != "rest":
        return _seen(h, "wrong", "the file writes a note here (%s); he says a rest" % _fmt(h))
    return _seen(h, "right" if _rest_ok(h, want) else "wrong", "the file writes %s" % _fmt(h))


def judge_not_a_note(view: View, row: dict, where: dict) -> Dict[str, Any]:
    if where["how"] == "cell" or where["box"] is None:
        return _res("no_place", "a bar-level answer, no mark box")
    h, how = at_place(view, where["place"], where["box"], want="note")
    if how == "no_page":
        return _res("no_place", "the file holds no note of page %d" % where["place"][0])
    if h is None:
        return _res("right", "no pitched note written from that ink")
    if how == "other_cell":
        return _res("no_place", "a note overlaps the box only in another cell (another gather's numbering)")
    return _seen(h, "wrong", "the file writes a note from it (%s)" % _fmt(h))


def judge_is_a_note(view: View, row: dict, where: dict) -> Dict[str, Any]:
    h, how = at_place(view, where["place"], where["box"], want="any")
    if how == "no_page":
        return _res("no_place", "the file holds no note of page %d" % where["place"][0])
    if h is None:
        return _res("not_written", "no note written there")
    if how == "other_cell":
        return _res("no_place", "a mark overlaps the box in another cell (another gather's numbering)")
    return _seen(h, "right" if h["kind"] == "note" else "wrong", "the file writes %s" % _fmt(h))


def judge_arc(view: View, row: dict, where: dict, unit: float) -> Dict[str, Any]:
    """His word (tie / slur) against the kind of arc the file wrote at the mark: an arc end on a written note inside the tile's box (grown by one
    staff space: an arc's ends sit at its box's two ends), on the same page. Both kinds there is two arcs, not an answer: no place."""
    box = where["box"]
    if where["how"] == "cell" or box is None:
        return _res("no_place", "a bar-level answer, no mark box")
    pg = where["place"][0]
    if pg not in view.pages:
        return _res("no_place", "the file holds no note of page %d" % pg)
    g = [box[0] - unit, box[1] - unit, box[2] + unit, box[3] + unit]
    near = [h for h in view.hosts if h["cell"] and h["cell"][0] == pg and h["box"] is not None and J.boxes_overlap(h["box"], g)[0]]
    inside = [h for h in near if g[0] <= _centre(h["box"])[0] <= g[2] and g[1] <= _centre(h["box"])[1] <= g[3]] or near
    ties = [h for h in inside if h["tie"]]
    slurs = [h for h in inside if h["slur"]]
    if not ties and not slurs:
        return _res("not_written", "no tie or slur written at that mark")
    if ties and slurs:
        return _res("no_place", "both a tie and a slur are written at that mark")
    kind = "tie" if ties else "slur"
    hs = ties or slurs
    h = sorted(hs, key=lambda x: (x["flag"] != "plain", x["rg"] or ""))[0]
    return _seen(h, "right" if kind == row["value"] else "wrong", "the file writes a %s here (%d end%s)" % (kind, len(hs), "s" if len(hs) > 1 else ""),
                 rgs=[x["rg"] for x in hs])


# ───────────────────────────── 4. the whole index against one file ─────────────────────────────

def score_view(view: View, idx: Dict[str, Any], doc: str, unit: float) -> Dict[str, Any]:
    """Every judged answer of `doc` of a kind the file can show, scored against the written file. Followups are Sean's second words on a
    tile, not another answer. `skipped` = answers of kinds a file cannot show (counted, never in the table)."""
    out: List[Dict[str, Any]] = []
    skipped: Counter = Counter()
    for r in idx["tiles"]:
        if r.get("followup") or r.get("doc") != doc:
            continue
        kind = _KIND_OF_ANSWER.get(r.get("answer_kind"))
        if kind is None or r.get("value") is None:
            skipped[r.get("answer_kind") or "other"] += 1
            continue
        where, why = place_of_row(r)
        if r["answer_kind"] == "duration_multi":
            res = _res("no_place", "several values in one answer: not one note's value")
        elif where is None:
            res = _res("no_place", why)
        elif kind == "value":
            res = judge_value(view, r, where) if where["how"] != "cell" else _res("no_place", "a bar-level answer about a note's value")
        elif kind == "rest":
            res = judge_rest(view, r, where)
        elif kind == "not_a_note":
            res = judge_not_a_note(view, r, where)
        elif kind == "is_a_note":
            res = judge_is_a_note(view, r, where) if where["how"] != "cell" else _res("no_place", "a bar-level answer, no mark box")
        else:
            res = judge_arc(view, r, where, unit)
        h = res.pop("host", None)
        rgs = res.pop("rgs", [h["rg"]] if h and h.get("rg") else [])
        out.append(dict(item=r["item"], tile=r["tile"], kind=kind, answer=r["answer"], value=r["value"], how=(where or {}).get("how"),
                        place=("/".join(map(str, where["place"])) if where else None), rg=(h or {}).get("rg"), rgs=rgs,
                        part=(h or {}).get("part"), measure=(h or {}).get("measure"), written=(_fmt(h) if h else None), **res))
    tab: Dict[str, Counter] = {k: Counter() for k in KINDS}
    for t in out:
        tab[t["kind"]][t["status"]] += 1
    return dict(doc=doc, rows=out, table={k: dict(c) for k, c in tab.items()}, skipped=dict(skipped))


# ───────────────────────────── 5. printing ─────────────────────────────

def render(rep: Dict[str, Any], title: str = "") -> str:
    cols = STATUSES
    lines = ["judged answers against the written file%s (doc=%s)" % (" " + title if title else "", rep["doc"]),
             "%-24s" % "kind" + "".join("%12s" % c.replace("_", " ") for c in cols)]
    tot: Counter = Counter()
    for k in KINDS:
        c = rep["table"].get(k) or {}
        if not any(c.values()):
            continue
        tot.update(c)
        lines.append("%-24s" % KIND_LABEL[k] + "".join("%12d" % c.get(s, 0) for s in cols))
    lines.append("%-24s" % "TOTAL" + "".join("%12d" % tot.get(s, 0) for s in cols))
    marks = Counter((t["mark"], t["would"]) for t in rep["rows"] if t["status"] == "marked")
    if marks:
        lines.append("marked: " + "; ".join("%s, would be %s: %d" % (m or "?", w or "?", n) for (m, w), n in sorted(marks.items(), key=str)))
    why = Counter(t["note"] for t in rep["rows"] if t["status"] == "no_place")
    for note, n in why.most_common(7):
        lines.append("  no place (%d): %s" % (n, note[:110]))
    if rep.get("skipped"):
        lines.append("answers of kinds a file cannot show (not in the table): %s" % ", ".join("%s %d" % kv for kv in sorted(rep["skipped"].items())))
    return "\n".join(lines)


def compare(a: Dict[str, Any], b: Dict[str, Any]) -> Dict[str, Any]:
    """Per answer (item, tile), the status in file A (OFF) and file B (ON). `right_to_wrong` = plain right -> plain wrong (must be 0);
    `right_to_marked_wrong` = right -> a blue / red / red-bar mark whose reading is wrong; `right_to_marked` = right -> marked otherwise;
    `right_to_not_written`; `wrong_to_right`; and `moved` = every other change of status."""
    bb = {(t["item"], t["tile"]): t for t in b["rows"]}
    out: Dict[str, List[dict]] = defaultdict(list)
    for t in a["rows"]:
        u = bb.get((t["item"], t["tile"]))
        if u is None:
            continue
        sa, sb = t["status"], u["status"]
        key = (t["status"], t["would"], t["written"]) == (u["status"], u["would"], u["written"])
        if key:
            continue
        row = dict(item=t["item"], tile=t["tile"], kind=t["kind"], answer=t["answer"], place=t["place"] or u["place"], off=t["status"], on=u["status"],
                   off_written=t["written"], on_written=u["written"], off_mark=t["mark"], on_mark=u["mark"], on_note=u["note"], rg=u["rg"] or t["rg"])
        if sa == "right" and sb == "wrong":
            out["right_to_wrong"].append(row)
        elif sa == "right" and sb == "marked" and u["would"] == "wrong":
            out["right_to_marked_wrong"].append(row)
        elif sa == "right" and sb == "marked":
            out["right_to_marked"].append(row)
        elif sa == "right" and sb == "not_written":
            out["right_to_not_written"].append(row)
        elif sa in ("wrong", "marked", "not_written") and sb == "right":
            out["wrong_to_right"].append(row)
        elif sa != sb or t["written"] != u["written"]:
            out["moved"].append(row)
    return dict(out)


def compare_lines(cmp: Dict[str, Any], list_all: bool = True) -> List[str]:
    names = (("right_to_wrong", "RIGHT -> WRONG (plain claims; must be 0)"), ("right_to_marked_wrong", "right -> marked, and the mark's reading is wrong"),
             ("right_to_marked", "right -> marked (a blue / red mark, reading not wrong)"), ("right_to_not_written", "right -> not written"),
             ("wrong_to_right", "wrong / marked / not written -> right"), ("moved", "other changes (status or the written value)"))
    L_: List[str] = ["OFF -> ON, by answer: " + " | ".join("%s %d" % (lab.split(" (")[0], len(cmp.get(k, ()))) for k, lab in names)]
    for k, lab in names:
        rows = cmp.get(k, ())
        if not rows or (not list_all and k != "right_to_wrong"):
            continue
        L_.append("  %s: %d" % (lab, len(rows)))
        for r in rows:
            L_.append("    %-14s %-8s page/system/staff/cell %-12s Sean: %-18s OFF %s (%s) -> ON %s (%s)%s" % (
                r["item"][:14], r["tile"][:8], r["place"], str(r["answer"])[:18], r["off"], r["off_written"], r["on"], r["on_written"],
                " [%s]" % r["on_mark"] if r["on_mark"] else ""))
    return L_


# ───────────────────────────── 6. the control that can fail: plant a fault in a copy of the file ─────────────────────────────

def _notes_by_rg(root: ET.Element, rgs: Iterable[str]) -> List[Tuple[ET.Element, ET.Element]]:
    want = set(rgs)
    return [(m, n) for m in root.iter("measure") for n in m.findall("note") if n.get("rg") in want]


def plant(xml: str, fault: str, rgs: Optional[Sequence[str]] = None, every: int = 0) -> str:
    """A copy of the file with ONE kind of fault planted on the notes `rgs` (or on every `every`-th pitched note when no rgs):
    `drop` (the note is lost), `value` (its printed value changed: a quarter becomes a half, anything else a quarter), `tie_as_slur` (its tie
    becomes a slur), `invent` (a pitched note of the same place written where the stamp's note was a rest or was not there: the rest becomes a
    pitched quarter), `rest_to_note` (a rest becomes a quarter note). Nothing else is touched."""
    root = ET.fromstring(xml)
    if rgs is None:
        pitched = [(m, n) for m in root.iter("measure") for n in m.findall("note") if n.get("rg") and n.find("pitch") is not None and n.find("chord") is None]
        picks = [pitched[i] for i in range(0, len(pitched), max(1, every))] if every else pitched
    else:
        picks = _notes_by_rg(root, rgs)
    for m, n in picks:
        if fault == "drop":
            m.remove(n)
        elif fault == "value":
            t = n.find("type")
            if t is not None:
                t.text = "quarter" if t.text == "half" else "half"
        elif fault == "tie_as_slur":
            kinds = [t.get("type") for t in n.findall("tie")] + [t.get("type") for t in n.findall("notations/tied")]
            for t in list(n.findall("tie")):
                n.remove(t)
            nt = n.find("notations")
            if nt is None:
                nt = ET.SubElement(n, "notations")
            for t in list(nt.findall("tied")):
                nt.remove(t)
            for k in dict.fromkeys(kinds):
                ET.SubElement(nt, "slur", {"type": k, "number": "1"})
        elif fault in ("invent", "rest_to_note"):
            if n.find("rest") is not None:
                n.remove(n.find("rest"))
                p = ET.Element("pitch")
                ET.SubElement(p, "step").text = "C"
                ET.SubElement(p, "octave").text = "5"
                n.insert(0, p)
                if n.find("type") is not None:
                    n.find("type").text = "quarter"
        else:
            raise ValueError("unknown fault %r" % fault)
    return ET.tostring(root, encoding="unicode")


def plant_invented_note(xml: str, rg: str) -> str:
    """The `invent` fault for a place where the file writes NOTHING: a pitched quarter stamped `rg` appended to the measure that holds a note of
    the same cell, else to the first measure of the same page (the stamp is what places it, as the exporter's own stamp does), so the tile's
    answer "that ink is no note" meets a note written from it."""
    root = ET.fromstring(xml)
    cell = stamp_place(rg)
    pick = None
    for m in root.iter("measure"):
        cells = {stamp_place(n.get("rg")) for n in m.findall("note")}
        if cell in cells:
            pick = m
            break
        if pick is None and any(c and c[0] == cell[0] for c in cells):
            pick = m
    if pick is None:
        raise ValueError("no measure on page %s" % cell[0])
    n = ET.SubElement(pick, "note", {"rg": rg})
    p = ET.SubElement(n, "pitch")
    ET.SubElement(p, "step").text = "C"
    ET.SubElement(p, "octave").text = "5"
    ET.SubElement(n, "duration").text = "1"
    ET.SubElement(n, "type").text = "quarter"
    return ET.tostring(root, encoding="unicode")


# ───────────────────────────── 7. the command ─────────────────────────────

def load_boxes(xml_path: pathlib.Path, symbols: Optional[str], record: Optional[str]) -> Dict[str, List[float]]:
    if symbols:
        return boxes_from_symbols(json.loads(pathlib.Path(symbols).read_text()))
    if record:
        return boxes_from_record(pathlib.Path(record))
    sib = xml_path.with_suffix(".symbols.json")
    if sib.exists():
        return boxes_from_symbols(json.loads(sib.read_text()))
    raise SystemExit("no page boxes for %s: give --symbols (the arm's .symbols.json, which `lane_report` writes beside its file) or --record" % xml_path)


#: one staff space (px at 600 dpi) of the scan each judged document's answers sit on (an arc's search margin). ROADMAP 2.689: `litolff`
#: rows are his answers on the POCKET scan (fixtures only); `litolff-fullsize` rows are those answers carried to the full-size scan.
UNIT_OF_DOC = {"litolff": 15.75}


def unit_of(doc: str) -> float:
    if doc in UNIT_OF_DOC:
        return UNIT_OF_DOC[doc]
    for plate, d in L.PLATES.items():
        if L.judged_doc(plate) == doc or plate == doc:
            return d["unit"]
    raise KeyError(doc)


def score_file(xml_path: pathlib.Path, doc: str, symbols: Optional[str] = None, record: Optional[str] = None,
               fault: Optional[str] = None, index_path: Optional[pathlib.Path] = None) -> Dict[str, Any]:
    idx = J.load_index(index_path)
    boxes = load_boxes(xml_path, symbols, record)
    xml = xml_path.read_text()
    if fault:
        kind, _, n = fault.partition(":")
        xml = plant(xml, kind, every=int(n or 0))
    rep = score_view(read_view(xml, boxes), idx, doc, unit_of(doc))
    rep["file"] = str(xml_path)
    rep["fault"] = fault
    return rep


def run(a: argparse.Namespace) -> int:
    files = [pathlib.Path(f) for f in a.files]
    a.doc = L.judged_doc(a.doc)      # ROADMAP 2.689: `litolff` is the full-size scan -- his answers carried there (`litolff-fullsize`)
    syms = list(a.symbols or [])
    reps = []
    for i, f in enumerate(files):
        reps.append(score_file(f, a.doc, symbols=(syms[i] if i < len(syms) else None), record=a.record, fault=(a.plant if i == len(files) - 1 and a.plant else None)))
        print(render(reps[-1], "%s%s" % (f, "  [FAULT PLANTED: %s]" % a.plant if reps[-1]["fault"] else "")))
        if a.list:
            for t in reps[-1]["rows"]:
                print("  %-10s %-12s %-14s %-8s %-22s %s | %s" % (t["status"], t["kind"], t["item"][:14], t["tile"][:8], t["place"], t["written"], t["note"][:90]))
    cmp = None
    if len(reps) == 2:
        cmp = compare(reps[0], reps[1])
        print("\n".join(compare_lines(cmp)))
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(dict(reports=reps, compare=cmp), indent=1, default=str) + "\n")
    return 0


def add_arguments(s: argparse.ArgumentParser) -> None:
    s.add_argument("files", nargs="+", help="the exported MusicXML (traced: notes carry rg stamps); two files: OFF then ON")
    s.add_argument("--doc", required=True, choices=sorted(set(L.PLATES) | {J.FULLSIZE_DOC}),
                   help="litolff = the full-size Litolff scan (his answers carried there, ROADMAP 2.689) | brahms")
    s.add_argument("--symbols", action="append", help="the page boxes: an arm's .symbols.json (default: the file's own sibling), once per file")
    s.add_argument("--record", help="or: a record whose gathered boxes the stamps name")
    s.add_argument("--list", action="store_true", help="print every answer with its status")
    s.add_argument("--plant", help="the control that can fail: plant a fault in a copy of the (last) file first: drop:N, value:N, tie_as_slur:N (every Nth note)")
    s.add_argument("--json")


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add_arguments(ap)
    return run(ap.parse_args(argv))


if __name__ == "__main__":
    raise SystemExit(main())
