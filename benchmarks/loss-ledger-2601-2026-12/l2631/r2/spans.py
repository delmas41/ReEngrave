import json, sys, collections
import numpy as np
PL, TAG = sys.argv[1], sys.argv[2]
R = [r for r in json.load(open(f"run.{PL}.{TAG}.json")) if r["lab"] == "right" and r["f"].get("span_H")]
h = collections.defaultdict(list)
for r in R:
    f = r["f"]; ok = f.get("ok") and f["q"] == r["q_his"]
    h[(r["kind"], "agree" if ok else ("dis" if f.get("ok") else "cannot"), f.get("n_heads"))].append(f["span_H"])
for k in sorted(h, key=str):
    v = np.array(h[k]); print(k, len(v), np.round(np.percentile(v, [0, 5, 50, 95, 100]), 2))
allv = np.array([r["f"]["span_H"] for r in R])
print(np.histogram(allv, bins=np.arange(0.5, 4.6, 0.1))[0])
