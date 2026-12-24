import json, sys, collections
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL = sys.argv[1]; sys.argv = [sys.argv[0], PL]
sys.path.insert(0, f"{L}/r5"); sys.path.insert(0, f"{L}/r7")
import sc5, hisclef as HC, pair7 as P
sc5.OPEN = set(); sc5.EV.clear()
for p_ in HC.PAGES:
    for it in P.items(PL, p_):
        d = P.dia(it["truth"])
        if d is not None: sc5.EV[(p_, it["system"], it["staff"], it["cell"], it["t"])].add(d)
run = json.load(open(f"{L}/r7/run.{PL}.K1.json")); C = {int(k): v for k, v in json.load(open(f"{L}/r7/rung.{PL}.json")).items()}
rep = P.repair(PL, run, HC.his_top)
c = collections.Counter(); bad = []
for i, r in enumerate(rep):
    if r["lab"] not in ("right", "one_off", "further"): continue
    g = ("right" if r["lab"] == "right" else "lost") + ("-read" if r["f"].get("ok") else "-silent")
    cc = C.get(i)
    if not cc or cc["q"] is None: c[(g, "C silent")] += 1; continue
    qh = sc5.qh(r)
    v = "his" if cc["q"] == qh else ("ours" if r.get("q_ours") == cc["q"] else "else")
    c[(g, "C " + v)] += 1
    if v != "his" and g.startswith("right"): bad.append((g, r["page"], r["where"], r["his"], cc, qh))
for k in sorted(c): print(PL, k, c[k])
print("C silent why (right-silent):", collections.Counter(C[i]["why"] for i, r in enumerate(rep) if r["lab"] == "right" and not r["f"].get("ok") and i in C and C[i]["q"] is None))
for b in bad[:12]: print("  ", b)
