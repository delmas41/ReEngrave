import json, sys, collections
import numpy as np
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r2"
def pct(v): return np.round(np.percentile(v, [1, 5, 10, 50, 90, 95, 99]), 2).tolist() if len(v) else []
for PL in ("fs", "bra"):
    recs = json.load(open(f"{L}/m1.{PL}.agree.json"))
    th, sl, sr, mn, ev, lr, why = [], [], [], [], [], [], collections.Counter()
    for r in recs:
        lens = [l["len_W"] for l in r["ledgers"]]
        for l in r["ledgers"]:
            why[(l["why_l"], l["why_r"])] += 1
            if l["th"]: th.append(l["th"] / r["lt"])
            sl.append(l["stub_l"]); sr.append(l["stub_r"]); mn.append(min(l["stub_l"], l["stub_r"]))
            ev.append(l["stub_l"] - l["stub_r"])
            if len(lens) > 1: lr.append(l["len_W"] / np.median(lens))
    print(PL, "clear ledgers", len(th), "heads", len(recs))
    print("  thickness / staff line", pct(th))
    print("  stub left /W", pct(sl)); print("  stub right /W", pct(sr)); print("  shorter stub /W", pct(mn))
    print("  left-right /W", pct(ev)); print("  length / ladder median", pct(lr)); print("  stopped by", why.most_common(6))
    T = [r["through"] for r in recs if r["through"]]
    tw = collections.Counter((t["why_l"], t["why_r"]) for t in T)
    tm = [min(t["stub_l"], t["stub_r"]) for t in T if t["why_l"] == "gap" and t["why_r"] == "gap"]
    tt = [x / r["lt"] for r in recs if r["through"] for x in (r["through"]["th_l"], r["through"]["th_r"]) if x]
    print("  THROUGH lines", len(T), "stopped by", tw.most_common(5)); print("   shorter stub /W (both free ends)", pct(tm)); print("   thickness/lt", pct(tt))
