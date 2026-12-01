"""ROADMAP 2.369 r3 -- Sean's judged arc tiles scored from the EXPORTED FILE, matched by PLACE. STAGED, reading only.

    python3 benchmarks/arc-unwitnessed-2026-11/score_judged_arcs.py RUNDIR [--label NAME] [--json OUT]

RUNDIR holds `<plate>.p<N>.musicxml` + `.boxes.json` + `.binding.json` per page (`r3_page_run.py`). The tiles (who says it's right: Sean):
  * `out/print/arc-ledger/` -- the 48 runs no detector box witnesses (2026-11-29, Brahms 24 + Litolff 24): tie / slur / piece / not an arc;
  * `out/print/arc-build/` -- the 12 arcs `OMR_ARC_NEEDS_NO_DETECTOR_BOX` newly wrote (2026-11-30): all real, tie or slur.
Each tile's box is the traced run's own ink extent; its two x edges are the arc's two ends on the page.

HOW AN ARC IS READ FROM THE FILE. Every `<note>` carries the glyph key it was written from (`lane_report.traced_export`), so it has a page box.
A slur is a `<slur type="start" number="n">` and the next `stop` of that number in the same part; a tie is a `<tie type="start">` and the next
note of the same part, voice and pitch with `<tie type="stop">`. An arc written with one end only (the other unread, marked red) is a half arc.

HOW A TILE IS MATCHED (by place, never by a box id). On the tile's staff, an end of a written arc is AT the tile's end when the end note's box
is within END_TOL staff spaces (in x) of that end of the traced ink AND no other notehead column on that staff is nearer that end by more than
NEAR_SLACK -- the arc stops at the note nearest its ink end, never a further one. The written arc at the tile is the one with the most ends at
the tile's ends (then the kind Sean gave, then the smaller gap).
  * a WHOLE arc is RIGHT when both ends are at the tile's ends and the kind is Sean's; each end is also counted alone;
  * a NOT-AN-ARC tile is WRITTEN when an arc has BOTH ends at its ends (an arc touching one end is listed, it may be a real neighbour);
  * a PIECE (the middle of a real arc) is listed, not scored.
An end on another system or page (a tie across the line) is `across`: counted right only by eye (listed).
"""
from __future__ import annotations

import argparse
import collections
import json
import pathlib
import re
import sys
import xml.etree.ElementTree as ET
from typing import Any, Dict, List, Optional, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[2]
PRINT = ROOT / "out" / "print"
END_TOL = 1.5        # staff spaces: how far an end note may stand from the ink end (a slur on the stem side, a head's own width)
NEAR_SLACK = 0.5     # staff spaces: a nearer notehead column by more than this means the arc was given a further note

#: Sean's answers, read once into a kind per tile (his words are in the answers files; the reading of each is ours and listed here).
SETS = [
    dict(name="nw-brahms", plate="brahms", answers="arc-ledger/answers_not_witnessed_brahms.json",
         manifest="arc-ledger/not_witnessed_brahms_24.manifest.json",
         kind={2: "not", 9: "slur", 11: "piece", 15: "not", 17: "not"}),
    dict(name="nw-litolff", plate="litolff", answers="arc-ledger/answers_not_witnessed_litolff.json",
         manifest="arc-ledger/not_witnessed_litolff_24.manifest.json",
         kind={2: "not", 6: "not", 9: "not", 21: "piece", 22: "piece"}),
    dict(name="new-arcs-12", plate=None, answers="arc-build/answers_new_arcs_12.json",
         manifest="arc-build/new_arcs_12.manifest.json", kind={}),
]


def sean_kind(text: str) -> str:
    t = text.strip().lower()
    if t.startswith("tie"):
        return "tie"
    if t.startswith("slur"):
        return "slur"
    raise ValueError("answer needs a reading in SETS: %r" % text)


def tiles() -> List[Dict[str, Any]]:
    out = []
    for s in SETS:
        ans = json.loads((PRINT / s["answers"]).read_text())["answers"]
        man = json.loads((PRINT / s["manifest"]).read_text())
        for t in man["tiles"]:
            n = int(t["tile"])
            plate = t.get("plate") or s["plate"]
            staff = t.get("staff_key") or t.get("staff")
            k = s["kind"].get(n) or sean_kind(ans[str(n)])
            out.append(dict(set=s["name"], tile=n, plate=plate, page=int(t["page"]), staff=staff, box=[float(x) for x in t["arc_trace_box_page_px"]],
                            sp=float(t.get("staff_space_page_px") or (15.75 if plate == "litolff" else 27.5)), sean=k, words=ans[str(n)]))
    return out


def _staff_of(rg: Optional[str]) -> Optional[str]:
    p = (rg or "").split("/")
    return "staff/%s/%s/%s" % (p[1], p[2], p[3]) if len(p) >= 5 and p[0] == "glyph" else None


def written_arcs(xml: str, boxes: Dict[str, dict]) -> List[Dict[str, Any]]:
    """Every arc the file writes: {kind, start, stop} with start/stop = {rg, staff, box, pitch, measure} (None for an end the file does not write)."""
    root = ET.fromstring(xml)
    arcs = []

    def host(el, mnum):
        rg = el.get("rg")
        b = boxes.get(rg or "")
        p = el.find("pitch")
        pitch = None if p is None else "%s%s%s" % (p.findtext("step"), p.findtext("alter") or "", p.findtext("octave"))
        return dict(rg=rg, staff=_staff_of(rg), box=(b or {}).get("box"), page=(b or {}).get("page"), pitch=pitch, measure=mnum,
                    voice=el.findtext("voice"), printed=el.get("print-object") != "no")

    for part in root.iter("part"):
        slurs: Dict[str, dict] = {}
        ties: Dict[Tuple, dict] = {}
        for m in part.findall("measure"):
            for el in m.findall("note"):
                h = host(el, m.get("number"))
                nots = el.find("notations")
                sl = [] if nots is None else nots.findall("slur")
                for s in sl:
                    if s.get("type") == "stop":
                        st = slurs.pop(s.get("number") or "1", None)
                        arcs.append(dict(kind="slur", start=st, stop=h))
                for s in sl:
                    if s.get("type") == "start":
                        slurs[s.get("number") or "1"] = h
                tt = [t.get("type") for t in el.findall("tie")]
                key = (h["pitch"], h["voice"])
                if "stop" in tt:
                    st = ties.pop(key, None)
                    arcs.append(dict(kind="tie", start=st, stop=h))
                if "start" in tt:
                    ties[key] = h
        for st in slurs.values():
            arcs.append(dict(kind="slur", start=st, stop=None))
        for st in ties.values():
            arcs.append(dict(kind="tie", start=st, stop=None))
    return arcs


def _hgap(x: float, b) -> float:
    return max(b[0] - x, 0.0, x - b[2])


def head_columns(boxes: Dict[str, dict], staff: str) -> List[List[float]]:
    return [v["box"] for k, v in boxes.items() if _staff_of(k) == staff and str(v.get("cls") or "").lower().startswith("notehead")]


def end_at(h: Optional[dict], x: float, t: Dict[str, Any], heads) -> Tuple[str, Optional[float]]:
    """'at' / 'off' / 'across' / 'none' for one written end against one ink end."""
    if not h:
        return "none", None
    if h["staff"] != t["staff"]:
        if h["staff"] and (h["page"] != t["page"] or h["staff"].split("/")[2] != t["staff"].split("/")[2]):
            return "across", None
        return "off", None
    if not h["box"]:
        return "off", None
    g = _hgap(x, h["box"]) / t["sp"]
    best = min((_hgap(x, b) / t["sp"] for b in heads), default=g)
    return ("at" if g <= END_TOL and g <= best + NEAR_SLACK else "off"), round(g, 2)


def match(t: Dict[str, Any], arcs, heads) -> Optional[Dict[str, Any]]:
    best = None
    for a in arcs:
        ends = [h for h in (a["start"], a["stop"]) if h]
        if not any(h["staff"] == t["staff"] for h in ends):
            continue
        l, lg = end_at(a["start"], t["box"][0], t, heads)
        r, rg = end_at(a["stop"], t["box"][2], t, heads)
        n_at = (l == "at") + (r == "at")
        if n_at == 0 and not ((l == "at" or l == "across") and (r == "at" or r == "across")):
            continue
        key = (-n_at, a["kind"] != t["sean"], (lg or 9) + (rg or 9))
        if best is None or key < best[0]:
            best = (key, dict(kind=a["kind"], left=l, right=r, left_gap=lg, right_gap=rg,
                              start=(a["start"] or {}).get("rg"), stop=(a["stop"] or {}).get("rg"),
                              start_pitch=(a["start"] or {}).get("pitch"), stop_pitch=(a["stop"] or {}).get("pitch")))
    return best[1] if best else None


def binding_at(t: Dict[str, Any], bind: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """The page binder's entry for the run whose traced extent IS the tile's box (the run ids are renumbered on replay; matched by extent)."""
    runs = {r["id"]: r for r in bind.get("runs") or ()}
    best = None
    for v in bind.get("binding") or ():
        for e in (v.get("detail") or {}).get("runs") or ():
            r = runs.get(e.get("row"))
            if not r:
                continue
            b = r["detail"]["bbox_page_px"]
            d = sum(abs(float(p) - q) for p, q in zip(b, t["box"]))
            if best is None or d < best[0]:
                best = (d, e)
    return best[1] if best and best[0] < 8.0 else None


def writer_of(m: Dict[str, Any], bind: Dict[str, Any], t: Dict[str, Any]) -> str:
    """Which binder run wrote the file's arc (start/stop glyph keys), and whether that run is the tile's own run (same traced extent)."""
    runs = {r["id"]: r for r in bind.get("runs") or ()}
    for v in bind.get("binding") or ():
        for e in (v.get("detail") or {}).get("runs") or ():
            if e.get("status") == "written" and {e.get("start"), e.get("stop")} & {m.get("start"), m.get("stop")} and e.get("kind") == m.get("kind"):
                b = (runs.get(e.get("row")) or {}).get("detail", {}).get("bbox_page_px") or [0, 0, 0, 0]
                own = sum(abs(float(p) - q) for p, q in zip(b, t["box"])) < 8.0
                return "%s run %s %s" % ("its own" if own else "ANOTHER", e.get("row"), [round(float(x)) for x in b])
    return "no binder run (another path)"


def score(rundir: pathlib.Path) -> Dict[str, Any]:
    rows = []
    cache: Dict[Tuple[str, int], Any] = {}
    for t in tiles():
        k = (t["plate"], t["page"])
        if k not in cache:
            stem = rundir / ("%s.p%d" % k)
            if not pathlib.Path(str(stem) + ".musicxml").exists():
                cache[k] = None
            else:
                boxes = json.loads(pathlib.Path(str(stem) + ".boxes.json").read_text())
                xml = pathlib.Path(str(stem) + ".musicxml").read_text()
                bind = json.loads(pathlib.Path(str(stem) + ".binding.json").read_text())
                cache[k] = (boxes, written_arcs(xml, boxes), bind)
        if cache[k] is None:
            rows.append(dict(t, status="page not run"))
            continue
        boxes, arcs, bind = cache[k]
        m = match(t, arcs, head_columns(boxes, t["staff"]))
        b = binding_at(t, bind)
        why = None
        if b:
            why = b.get("status") if b.get("status") == "written" else "%s: %s" % (b.get("status"), b.get("why") or b.get("unwitnessed"))
            if b.get("status") != "written":
                why += " | L " + json.dumps(b.get("left"), default=str)[:160] + " | R " + json.dumps(b.get("right"), default=str)[:160]
            else:
                why += " %s %s->%s rule %s" % (b.get("kind"), b.get("start"), b.get("stop"), b.get("rule"))
        if t["sean"] in ("tie", "slur"):
            if not m:
                st = "not written"
            elif m["left"] == "at" and m["right"] == "at":
                st = "RIGHT" if m["kind"] == t["sean"] else "kind wrong"
            elif "across" in (m["left"], m["right"]):
                st = "across (by eye)"
            else:
                st = "one end wrong"
        elif t["sean"] == "not":
            st = "NOT-ARC WRITTEN" if m and m["left"] == "at" and m["right"] == "at" else ("not written" if not m else "an arc touches one end")
        else:
            st = "piece: " + ("an arc written at it" if m else "nothing at it")
        if m:
            m["written_by"] = writer_of(m, bind, t)
        rows.append(dict(t, status=st, file=m, binder=why))
    return dict(rows=rows)


def summary(rep: Dict[str, Any]) -> List[str]:
    out = []
    for name in [s["name"] for s in SETS]:
        rs = [r for r in rep["rows"] if r["set"] == name]
        whole = [r for r in rs if r["sean"] in ("tie", "slur")]
        nots = [r for r in rs if r["sean"] == "not"]
        c = collections.Counter(r["status"] for r in whole)
        lend = sum(1 for r in whole if r.get("file") and r["file"]["left"] == "at")
        rend = sum(1 for r in whole if r.get("file") and r["file"]["right"] == "at")
        out.append("%s: whole arcs right %d of %d (left end at its note %d, right end %d); %s; not-arcs written %d of %d"
                   % (name, c["RIGHT"], len(whole), lend, rend, ", ".join("%s %d" % kv for kv in sorted(c.items()) if kv[0] != "RIGHT"),
                      sum(1 for r in nots if r["status"] == "NOT-ARC WRITTEN"), len(nots)))
    return out


def render(rep: Dict[str, Any], label: str) -> str:
    lines = ["# %s" % label] + summary(rep) + [""]
    for r in rep["rows"]:
        f = r.get("file") or {}
        lines.append("%-12s %2d %-7s p%-2d %-14s sean %-5s | %-16s | file %s %s->%s ends %s/%s gaps %s/%s [%s] | binder %s" % (
            r["set"], r["tile"], r["plate"], r["page"], r["staff"], r["sean"], r["status"], f.get("kind"), f.get("start_pitch"), f.get("stop_pitch"),
            f.get("left"), f.get("right"), f.get("left_gap"), f.get("right_gap"), f.get("written_by"), r.get("binder")))
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("rundir")
    ap.add_argument("--label", default="")
    ap.add_argument("--json")
    a = ap.parse_args()
    rep = score(pathlib.Path(a.rundir))
    sys.stdout.write(render(rep, a.label or a.rundir))
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(rep, indent=1, default=str))
