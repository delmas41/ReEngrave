"""L2631 crop sheet: tiles of chosen rows of a finder run, page ink with ONLY a thin box at the head's box (nothing else of ours).
usage: crops.py fs TAG OUT.png SELECTOR [cols] -- SELECTOR is a python expression on r (a row) and f (its finder result)"""
import json, sys, gc
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab0b7a26d805d342b")
import numpy as np, cv2
from tools.omr import preprocessing as PP
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG, OUT, SEL = sys.argv[1:5]; COLS = int(sys.argv[5]) if len(sys.argv) > 5 else 6
MAXN = int(sys.argv[6]) if len(sys.argv) > 6 else 36
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"},
      "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = json.load(open(f"{L}/run.{PL}.{TAG}.json"))
sel = [r for r in rows if eval(SEL, {}, dict(r=r, f=r["f"]))][:MAXN]
print(len(sel), "tiles")
TW, TH = 260, 300
tiles = []
for p in sorted(set(r["page"] for r in sel)):
    d = pf[PF[p]]
    pi = PP.render_page(d["pdf"], p, d["dpi"]); gray = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY); del pi; gc.collect()
    for r in sel:
        if r["page"] != p: continue
        st = d["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]
        sp = (st[-1] - st[0]) / 4.0
        x0, y0, x1, y1 = r["box"]; cx = (x0 + x1) / 2
        edge = st[0] if r["side"] == "above" else st[-1]
        ya = int(min(y0, edge) - 1.2 * sp); yb = int(max(y1, edge) + 1.2 * sp)
        xa, xb = int(cx - 3 * sp), int(cx + 3 * sp)
        crop = cv2.cvtColor(gray[max(0, ya):yb, max(0, xa):xb], cv2.COLOR_GRAY2BGR)
        cv2.rectangle(crop, (int(x0 - max(0, xa)), int(y0 - max(0, ya))), (int(x1 - max(0, xa)), int(y1 - max(0, ya))), (0, 0, 255), 1)
        h, w = crop.shape[:2]; s = min((TW - 4) / w, (TH - 34) / h)
        crop = cv2.resize(crop, (max(1, int(w * s)), max(1, int(h * s))), interpolation=cv2.INTER_AREA)
        tile = np.full((TH, TW, 3), 255, np.uint8); tile[2:2 + crop.shape[0], 2:2 + crop.shape[1]] = crop
        lab1 = f"{len(tiles)+1}. p{p} {r['where']}"[:34]
        lab2 = f"{r.get('his') or r.get('ours')} {r['kind'][0]} {r['side'][0]}"
        cv2.putText(tile, lab1, (3, TH - 18), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 1)
        cv2.putText(tile, lab2, (3, TH - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 0, 0), 1)
        tiles.append((r, tile))
    del gray; gc.collect()
n = len(tiles); rws = (n + COLS - 1) // COLS
sheet = np.full((max(1, rws) * TH, COLS * TW, 3), 200, np.uint8)
for i, (r, t) in enumerate(tiles):
    sheet[(i // COLS) * TH:(i // COLS + 1) * TH, (i % COLS) * TW:(i % COLS + 1) * TW] = t
cv2.imwrite(OUT, sheet)
json.dump([dict(n=i + 1, page=r["page"], where=r["where"], rg=r.get("rg"), his=r.get("his"), q_his=r.get("q_his"), f=r["f"]) for i, (r, t) in enumerate(tiles)],
          open(OUT.replace(".png", ".json"), "w"), default=float)
