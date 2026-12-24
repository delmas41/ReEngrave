"""L2631 r4 step A report: both sides of every boundary on his heads, then the count against his notes. usage: d4.py TAG"""
import json, sys, os, collections, numpy as np
import count4 as C
TAG = sys.argv[1]
def pr(lbl, a):
    a = np.array(sorted(a))
    if not len(a): print("   %-40s none" % lbl); return
    print("   %-40s n=%4d min %.2f p5 %.2f med %.2f p95 %.2f max %.2f" % ((lbl, len(a)) + tuple(np.percentile(a, [0, 5, 50, 95, 100]))))
for PL in ("fs", "bra"):
    R = json.load(open(f"m.{PL}.{TAG}.json"))
    RR = [r for r in R if r["lab"] == "right" and r["hc"] and "cores" in r["m"]]
    print("==", PL, "BOUNDARIES on his right heads (in line-spacings)")
    for kind in ("black", "hollow"):
        one, two, three = [], [], []
        for r in RR:
            if r["kind"] != kind: continue
            m = r["m"]; hc = r["hc"]; Cc = m["cores"]; sp = m["sp"]; h1 = m["h1"]
            # each core of a stack whose core count equals his notes is one head; a lone core where he has 2 (3) is a lump of 2 (3)
            n_, why, st = C.heads_of(dict(m, cores=Cc))
            a = [(c[1] - c[0] + 1 - h1) / sp for c in Cc]
            i0 = m["i0"]
            if hc["n34"] == 1: one.append(a[i0])
            elif hc["n"] == 2 and len(st) == 1: two.append(a[i0])
            elif hc["n"] == 3 and len(st) == 1: three.append(a[i0])
        pr(kind + " lump length past one head: his 1", one); pr(kind + "   his 2 in one lump", two); pr(kind + "   his 3 in one lump", three)
    for kind in ("black", "hollow"):
        ap, tg3, tg4 = [], [], []
        for r in RR:
            if r["kind"] != kind: continue
            m = r["m"]; hc = r["hc"]; Cc = m["cores"]; sp = m["sp"]; h1 = m["h1"]; i0 = m["i0"]
            k0 = max(1, 1 + round((Cc[i0][1] - Cc[i0][0] + 1 - h1) / sp))
            nb = [(Cc[i0][0] - Cc[i0 - 1][1] - 1) / sp] if i0 > 0 else []
            nb += [(Cc[i0 + 1][0] - Cc[i0][1] - 1) / sp] if i0 + 1 < len(Cc) else []
            if not nb: continue
            if hc["n34"] == 1 and k0 == 1: ap += nb
            elif hc["n34"] >= 2 and k0 < hc["n34"]: (tg3 if hc["n"] >= 2 else tg4).append(min(nb))
        pr(kind + " paper to next oval: his one note", ap); pr(kind + "   his next note a third", tg3); pr(kind + "   his next note a fourth", tg4)
    print("==", PL, "STEP A on the right heads' stems (count vs his notes at the stem: thirds and fourths)")
    c = collections.Counter(); bad = []
    for r in R:
        if r["lab"] != "right": continue
        hc = r["hc"]
        if not hc: c[(r["kind"], "no truth")] += 1; continue
        n, why, st = C.heads_of(r["m"])
        if n is None: c[(r["kind"], why)] += 1; continue
        ok = n == hc[os.environ.get("CMP", "n34")]
        c[(r["kind"], "right" if ok else "WRONG")] += 1
        if not ok: bad.append(r)
        r["dec"] = dict(n=n, why=why)
    for k in sorted(c): print("   ", k, c[k])
    for r in bad: print("    WRONG p%d %-20s %-6s his %s ours %d cores %s" % (r["page"], r["where"], r["kind"], r["hc"]["names34"], r["dec"]["n"], [round((cc[1]-cc[0]+1-r["m"]["h1"])/r["m"]["sp"], 2) for cc in r["m"]["cores"]]))
    # lost heads' stems too
    cl = collections.Counter()
    for r in R:
        if r["lab"] == "right" or not r["hc"]: continue
        n, why, st = C.heads_of(r["m"])
        cl["cannot" if n is None else ("right" if n == r["hc"]["n34"] else "WRONG")] += 1
    print("    lost heads' stems:", dict(cl))
    for r in R:
        if "dec" not in r:
            n, why, st = C.heads_of(r["m"]) if r["m"] else (None, "?", [])
            r["dec"] = dict(n=n, why=why)
    json.dump(R, open(f"m.{PL}.{TAG}.dec.json", "w"))
