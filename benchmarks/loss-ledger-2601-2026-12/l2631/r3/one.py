"""debug one head: one.py fs TAG 'where' his"""
import json, sys, os
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r2"); sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r3")
import numpy as np
import finder3 as F
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG, WH, HIS = sys.argv[1:5]
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}}[PL]
rows = json.load(open(f"{L}/r3/run.{PL}.{TAG}.json"))
r = [r for r in rows if r["where"] == WH and r.get("his") == HIS][0]
p = r["page"]; d = json.load(open(f"{L}/pf.{PF[p]}.json"))
z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"]); B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
st = d["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]
import s3helper
sz = s3helper.sizes(d, p); sz["kind"] = r["kind"]
f = F.find(B, r["box"], st["staff_lines"], r["side"], sz, debug=True)
prof = f.pop("prof"); wp = f.pop("wprof"); rows0 = f["rows0"]
for i, ch in enumerate([prof[j:j+4] for j in range(0, len(prof), 4)]):
    y = rows0 + (i if r["side"] == "below" else -i)
    w = dict(wp).get(y)
    if f["head_rows"][0] - 15 <= y <= f["head_rows"][1] + 15 or f["head_rows"][1] - 15 <= y <= f["head_rows"][0] + 15: print(y, ch, w)
print({k: v for k, v in f.items() if k not in ("prof",)}); import finder as F1; print("stem", sorted(F1.head_edges(B, r["box"], f["W"], 1.3*f["sp"], f["sp"])[2]))
print("q_his", r["q_his"], "his_mass", r["his_mass"])
