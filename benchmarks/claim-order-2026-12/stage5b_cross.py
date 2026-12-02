"""ROADMAP 2.378 stage 5b -- cross the 144 touching marks of "Words touching notes" (`word_touch.py count`, one `cases-<plate>-p<N>.json` a page) with what the rule gives up
(`stage5b_probe.py`, `yield-<plate>-p<N>.json`), by the mark's own rectangle.

    python3 benchmarks/claim-order-2026-12/stage5b_cross.py TOUCH_DIR PROBE_DIR
"""
import glob
import json
import pathlib
import sys

touch_dir, probe_dir = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
rows = {}
for f in probe_dir.glob("yield-*.json"):
    for r in json.loads(f.read_text()):
        rows.setdefault((r["plate"], r["page"]), []).append(r)
tot = {}
for f in sorted(touch_dir.glob("cases-*.json")):
    d = json.loads(f.read_text())
    for c in d["cases"]:
        if c["kind"] != "touch":
            continue
        m = [r for r in rows.get((c["plate"], c["page"]), []) if all(abs(a - b) < 1.5 for a, b in zip(r["rect"], c["rect"]))]
        gave = sorted({i for r in m for i in r["gave_up"]})
        t = tot.setdefault(c["group"], dict(touching=0, give_up=0, strokes=0, unmatched=0, by_part={}))
        t["touching"] += 1
        if not m:
            t["unmatched"] += 1
        if gave:
            t["give_up"] += 1
            t["strokes"] += len(gave)
            for r in m:
                for y in r["yielded"]:
                    t["by_part"][y[1]] = t["by_part"].get(y[1], 0) + 1
for g, t in sorted(tot.items()):
    print(g, t)
print("all touching:", sum(t["touching"] for t in tot.values()), "give up:", sum(t["give_up"] for t in tot.values()), "strokes:", sum(t["strokes"] for t in tot.values()))
