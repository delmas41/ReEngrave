"""ROADMAP 2.421 (read-only): the exporter's own arc counters, BASE vs TAG, from the ranking's saved `<plate>.<arm>.report.json`. usage: counter_diff.py PLATE"""
import json
import sys

D = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/overnight-20261210-night/compare/rank/"
plate = sys.argv[1]
r = {a: json.load(open(D + "%s.%s.report.json" % (plate, a))) for a in ("base", "tag")}
w = {a: r[a].get("written") or {} for a in r}
keys = sorted(set(w["base"]) | set(w["tag"]))
print("%-60s %6s %6s %6s" % ("written counter (arcs, ties, slurs)", "base", "tag", "delta"))
for k in keys:
    if any(s in k for s in ("arc", "tie", "slur")):
        a, b = w["base"].get(k, 0), w["tag"].get(k, 0)
        if a != b:
            print("%-60s %6s %6s %+6d   <-- changed" % (k, a, b, b - a))
print("-- unchanged arc counters:", ", ".join("%s=%s" % (k, w["tag"][k]) for k in keys if any(s in k for s in ("arc", "tie", "slur")) and w["base"].get(k, 0) == w["tag"].get(k, 0) and w["tag"].get(k, 0)))
anw = {a: r[a].get("arcs_not_written") or {} for a in r}
print("arcs_not_written changed:")
for k in sorted(set(anw["base"]) | set(anw["tag"])):
    if anw["base"].get(k, 0) != anw["tag"].get(k, 0):
        print("  %-50s %6s %6s %+6d" % (k, anw["base"].get(k, 0), anw["tag"].get(k, 0), anw["tag"].get(k, 0) - anw["base"].get(k, 0)))
