"""2.599 round 3, item 3: each group-A note (no sign printed before it) beside its bar in Sean's truth and in our written file: the voices he prints
(an 'n' is a printed natural, '~' a tie into the next note), the bar before on that staff, and what we wrote at the same places.
usage: group_a.py SYMBOLS COUNT TRACE TRUTH_DIR"""
import json, sys, pathlib
from tools.omr.staged import bar_truth as BT
SYM, COUNT, TRACE, TRUTH = sys.argv[1:5]
hosts = [h for h in json.load(open(SYM))["hosts"] if h["kind"] == "note" and h.get("rg")]
count, trace = json.load(open(COUNT))["rows"], json.load(open(TRACE))
truth = {}
for p in (2, 4, 6, 8, 9, 10):
    for b in json.load(open(pathlib.Path(TRUTH) / ("%d.json" % p)))["bars"]:
        pl = b["place"]
        truth[(p, pl["system"], pl["staff"], pl["cell"])] = b


def show(b):
    if b is None:
        return "-"
    out = []
    for v in BT.parse_bar(b["events"]) if b.get("events") else []:
        out.append(" ".join("r" if e["rest"] else "+".join("%s%s%d%s%s" % (p["step"], {1: "#", -1: "b", 0: ""}.get(p["alter"], "?"), p["octave"], "n" if p["natural"] else "", "~" if p["tie"] else "") for p in e["pitches"]) for e in v))
    return " | ".join(out) + "   [" + b["events"][:80] + "]"


for o, t in zip(count, trace):
    if not o["group"].startswith("A"):
        continue
    _, p, sy, st, ce, _ = t["rg"].split("/")
    p, sy, st, ce = int(p), int(sy), int(st), int(ce)
    ours = sorted((h["onset"], h["voice"], h["pitch"], h["rg"] == t["rg"]) for h in hosts if h["rg"].startswith("glyph/%d/%d/%d/%d/" % (p, sy, st, ce)))
    prev = sorted((h["onset"], h["voice"], h["pitch"], "tie" + str(h["sub"].get("tie"))) for h in hosts if h["rg"].startswith("glyph/%d/%d/%d/%d/" % (p, sy, st, ce - 1)))
    print("== p%d %s his %s ours %s (rg %s)" % (p, o["where"], o["his"], o["ours"], t["rg"]))
    print("   truth prev:", show(truth.get((p, sy, st, ce - 1))))
    print("   truth bar :", show(truth.get((p, sy, st, ce))))
    print("   ours prev :", " ".join("%s/v%s:%s %s" % x for x in prev))
    print("   ours bar  :", " ".join("%s/v%s:%s%s" % (x[0], x[1], x[2], "*" if x[3] else "") for x in ours))
