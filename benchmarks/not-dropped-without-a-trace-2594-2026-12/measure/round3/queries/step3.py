import json, collections
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594/r3"
PAGES = {"litolff": (2, 3), "brahms": (1,)}
def runs(fn, pl):
    out = {}
    for r in json.load(open(fn))["runs"]:
        pg = int(r["page"].split("/")[1])
        if pg in PAGES[pl]: out[(r["page"], r.get("row"))] = r
    return out
def endstr(e):
    e = e or {}
    if e.get("head"): return "head %s%s" % (e["head"].split("/", 2)[2], " by_ink(%s %.2f)" % (e.get("reached"), e.get("reach_spaces") or 0) if e.get("by_ink") else "")
    if e.get("edge"): return "edge"
    return "UNBOUND %s%s" % (e.get("unbound"), " reach=%s" % e.get("reach_spaces") if "reach_spaces" in e else "")
for pl in ("litolff", "brahms"):
    A, B = runs("%s/probe_%s.json" % (S, pl), pl), runs("%s/probeink_%s.json" % (S, pl), pl)
    for k in sorted(A):
        a, b = A[k], B.get(k)
        if b is None: print(pl, k, "missing in ink"); continue
        ch = [s for s in ("left", "right") if endstr(a.get(s)) != endstr(b.get(s))]
        if ch or a.get("status") != b.get("status"):
            print("%-7s %s %-12s %s/%s -> %s/%s kind %s->%s" % (pl, k[0], k[1], a.get("status"), a.get("why"), b.get("status"), b.get("why"), a.get("kind"), b.get("kind")))
            for s in ("left", "right"):
                print("        %-5s %s  ->  %s" % (s, endstr(a.get(s)), endstr(b.get(s))))
