"""ROADMAP 2.471: clef / key / meter at each system start, read or abstained, from a record. READ ONLY.
    python3 header_table.py RECORD.json [OUT.json]
Per system: staves, clef (decided by ADJUDICATE / filled by INFER from other systems = GUESSED / narrowed / abstained),
key likewise, meter (system-level verdict; carried meters are not shown here)."""
import json, sys, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record

R = load_record(sys.argv[1])["record"]
staves = collections.defaultdict(set)
for o in R["observations"]:
    if o["quantity"] == "staff_lines":
        _, pg, sy, st = o["subject"].split("/")
        staves[(int(pg), int(sy))].add(int(st))
rows = collections.defaultdict(lambda: collections.defaultdict(list))
for v in R["verdicts"]:
    q = v["quantity"]
    if q in ("clef", "key_signature", "meter"):
        p = v["subject"].split("/")
        if p[0] == "staff" and q != "meter":
            rows[(int(p[1]), int(p[2]))][(q, int(p[3]))].append(v)
        elif p[0] == "system" and q == "meter":
            rows[(int(p[1]), int(p[2]))][("meter", 0)].append(v)

def final(vs):
    for v in vs:
        if v["outcome"] == "decided" and not str(v["decider"]).startswith("infer"):
            return "read"
    for v in vs:
        if v["outcome"] == "decided":
            return "guessed(infer)"
    for v in vs:
        if v["outcome"] == "narrowed":
            return "narrowed"
    return "abstained"

out = {}
tot = collections.Counter()
for (pg, sy) in sorted(staves):
    d = rows[(pg, sy)]
    n = len(staves[(pg, sy)])
    c = collections.Counter(final(d[("clef", s)]) if d[("clef", s)] else "none" for s in staves[(pg, sy)])
    k = collections.Counter(final(d[("key_signature", s)]) if d[("key_signature", s)] else "none" for s in staves[(pg, sy)])
    m = final(d[("meter", 0)]) if d[("meter", 0)] else "none"
    mv = [v for v in d[("meter", 0)] if v["outcome"] == "decided"]
    out[f"{pg}/{sy}"] = {"staves": n, "clef": dict(c), "key": dict(k), "meter": m,
                         "meter_value": (mv[0]["value"].get("raw") if mv and isinstance(mv[0]["value"], dict) else None),
                         "meter_reason": [v["reason"] for v in d[("meter", 0)]]}
    for kk, cc in (("clef", c), ("key", k)):
        for a, b in cc.items(): tot[(kk, a)] += b
    tot[("meter", m)] += 1
    tot[("staves", "all")] += n
    print(pg, sy, "staves", n, "clef", dict(c), "key", dict(k), "meter", m, out[f"{pg}/{sy}"]["meter_value"] or "", out[f"{pg}/{sy}"]["meter_reason"])
print("TOTAL", {f"{a}:{b}": n for (a, b), n in sorted(tot.items())})
if len(sys.argv) > 2:
    json.dump(out, open(sys.argv[2], "w"), indent=1)
