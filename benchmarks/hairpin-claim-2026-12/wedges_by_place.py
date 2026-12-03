"""ROADMAP 2.377 / 2.369 r5b -- hairpins, slurs, ties of two EXPORTED MusicXML files, matched by place (part, measure).

A hairpin = one `<wedge>` START (crescendo / diminuendo) with its `stop`; this counts STARTS (stops are counted beside, they must equal).
Also counts slurs (starts), ties (starts) and notes. Lists every (part, measure, kind) whose number of starts differs OFF -> ON.

    python3 benchmarks/hairpin-claim-2026-12/wedges_by_place.py OFF.musicxml ON.musicxml [--json OUT]
"""
from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from collections import Counter


def read(path):
    root = ET.parse(path).getroot()
    names = {}
    for sp in root.iter("score-part"):
        names[sp.get("id")] = (sp.findtext("part-name") or "").strip()
    start, stop = Counter(), Counter()
    tot = Counter()
    for part in root.iter("part"):
        pid = part.get("id")
        for m in part.findall("measure"):
            mn = m.get("number")
            for w in m.iter("wedge"):
                t = w.get("type")
                if t in ("crescendo", "diminuendo"):
                    start[(pid, mn, t)] += 1
                    tot["hairpin_start"] += 1
                elif t == "stop":
                    stop[(pid, mn)] += 1
                    tot["hairpin_stop"] += 1
            for s in m.iter("slur"):
                if s.get("type") == "start":
                    tot["slur"] += 1
            for t_ in m.iter("tied"):
                if t_.get("type") == "start":
                    tot["tie"] += 1
            tot["note"] += len(m.findall("note"))
    return names, start, stop, tot


def main(a, b, out=None):
    na, sa, ea, ta = read(a)
    nb, sb, eb, tb = read(b)
    names = {**na, **nb}
    keys = sorted(set(sa) | set(sb), key=lambda k: (k[0], int(k[1]) if str(k[1]).isdigit() else 0, k[2]))
    gained, lost = [], []
    for k in keys:
        d = sb[k] - sa[k]
        for _ in range(abs(d)):
            (gained if d > 0 else lost).append(dict(part=k[0], name=names.get(k[0], ""), measure=k[1], kind=k[2]))
    res = dict(off=dict(ta), on=dict(tb), gained=gained, lost=lost)
    print("OFF", dict(ta))
    print("ON ", dict(tb))
    print("hairpins gained %d, lost %d (starts matched by part, measure, kind)" % (len(gained), len(lost)))
    for g in gained:
        print("  + %-6s %-18s bar %-5s %s" % (g["part"], g["name"][:18], g["measure"], g["kind"]))
    for g in lost:
        print("  - %-6s %-18s bar %-5s %s" % (g["part"], g["name"][:18], g["measure"], g["kind"]))
    if out:
        json.dump(res, open(out, "w"), indent=1)
    return res


if __name__ == "__main__":
    a = sys.argv
    main(a[1], a[2], a[a.index("--json") + 1] if "--json" in a else None)
