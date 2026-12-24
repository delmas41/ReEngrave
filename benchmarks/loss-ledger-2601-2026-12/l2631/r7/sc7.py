"""L2631 r7 scorer: round 6's gate with the comparison re-paired (pair7.py) and Sean's five corrections as an override table.
usage: sc7.py fs|bra RUN.json [out_rows.json]   env OVR / PORDER / SORDER = 0 to switch a change off (control)."""
import json, sys, os, re, collections
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, fn = sys.argv[1], sys.argv[2]; OUT = sys.argv[3] if len(sys.argv) > 3 else None
sys.argv = [sys.argv[0], PL]
sys.path.insert(0, f"{L}/r5"); sys.path.insert(0, f"{L}/r7")
import sc5, hisclef as HC, pair7 as P
ST = "CDEFGAB"
CHANGED = any(os.environ.get(k, "1") == "1" for k in ("OVR", "PORDER", "SORDER"))
if CHANGED:
    sc5.OPEN = set() if os.environ.get("OVR", "1") == "1" else sc5.OPEN
    # his notes at each beat, with the overrides (the "second" pairing in sc5.box_note reads them)
    sc5.EV.clear()
    for p_ in HC.PAGES:
        for it in P.items(PL, p_):
            d = P.dia(it["truth"])
            if d is not None: sc5.EV[(p_, it["system"], it["staff"], it["cell"], it["t"])].add(d)
rows = json.load(open(fn))
if CHANGED: rows = P.repair(PL, rows, HC.his_top)
seen = set(); R0 = []
for r in rows:
    k = (r["page"], r.get("rg"), r["his"], r["t"])
    if r.get("rg") and k in seen: continue
    seen.add(k); R0.append(r)
rows = [r for r in R0 if (r["page"], r["where"]) not in sc5.OPEN]
v = lambda r: sc5.v(r["f"], r)
R = [r for r in rows if r["lab"] == "right"]
print(PL, os.path.basename(fn), "right", len(R), dict(collections.Counter(v(r) for r in R)))
print(" labels:", dict(collections.Counter(r["lab"] for r in rows)), " pair how:", dict(collections.Counter(r.get("pair") for r in rows)))
for r in R:
    if v(r) == "disagree":
        print("   DISAGREE p%d %-20s his %s q%s vs %s pair %s" % (r["page"], r["where"], r["his"], r["f"]["q"], sc5.qh(r), r.get("pair")))
L_ = [r for r in rows if r["lab"] in ("one_off", "further")]
def st(r):
    f = r["f"]
    if not f.get("ok"): return "silent"
    if f["q"] == sc5.qh(r): return "his"
    return "ours" if r.get("q_ours") is not None and f["q"] == r["q_ours"] else "else"
print(" LOST", len(L_), dict(collections.Counter(st(r) for r in L_)))
# how each round-6 lost row moved
mv = collections.Counter()
for r in rows:
    if r.get("lab0") in ("one_off", "further") or r["lab"] in ("one_off", "further"):
        mv[(r.get("lab0"), r["lab"])] += 1
print(" lost rows, round 6 -> now:", sorted(mv.items()))
LIST_ALL = os.environ.get("LIST") == "all"
if os.environ.get("LIST"):
    for r in rows:
        if r.get("lab0") != r["lab"] or (LIST_ALL and r["lab"] in ("one_off", "further")):
            f = r["f"]
            print("   %-12s->%-12s %-6s p%d %-20s his0 %-4s t0 %s -> his %-4s t %s ours %s fq %s qh %s pair %s %s" % (
                r.get("lab0"), r["lab"], st(r) if r["lab"] in ("one_off", "further") else "", r["page"], r["where"], r["his0"], r["t0"],
                r["his"], r["t"], r.get("got"), f.get("q") if f.get("ok") else f.get("why"), sc5.qh(r) if r["lab"] not in ("his_in_staff", "cannot_pair", "ours_extra", "unwritten") else "-",
                r.get("pair"), r.get("override", "")))
if OUT: json.dump(rows, open(OUT, "w"), default=float)
