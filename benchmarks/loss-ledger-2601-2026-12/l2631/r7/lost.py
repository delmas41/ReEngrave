import json, sys, os
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r5")
sys.argv=[sys.argv[0]]+sys.argv[1:]
PL, fn = sys.argv[1], sys.argv[2]; OUTSEL = sys.argv[3] if len(sys.argv) > 3 else None
import sc5
rows = sc5.load(fn)
for r in rows:
    if r["lab"] not in ("one_off", "further"): continue
    f = r["f"]; qh = sc5.qh(r)
    st = ("HIS" if f.get("ok") and f["q"] == qh else ("OURS" if f.get("ok") and f["q"] == r.get("q_ours") else ("ELSE" if f.get("ok") else "silent")))
    print("%-6s p%d %-22s %-6s %-5s his %-5s qh %s ours %s q_ours %s fq %s n=%s why=%s how=%s clef=%s box=%s" % (st, r["page"], r["where"], r["kind"], r["side"], r["his"], qh, r.get("ours"), r.get("q_ours"), f.get("q"), f.get("n_heads"), f.get("why"), f.get("how"), r.get("clef_used"), r["box"]))
if OUTSEL:
    sel = [r for r in rows if r["lab"] in ("one_off", "further") and r["f"].get("ok") and r["f"]["q"] != sc5.qh(r)]
    for r in sel: r["qh"] = sc5.qh(r)
    json.dump(sel, open(OUTSEL, "w"), default=float)
