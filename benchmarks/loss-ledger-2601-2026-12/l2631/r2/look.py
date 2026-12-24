"""enlarged crops of chosen rows (page ink only, a thin red box) -- for our own look. usage: look.py PL TAG SEL OUT [N]"""
import json, sys, gc, os
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a09cc9245e3b9c6b2")
import numpy as np, cv2
from tools.omr import preprocessing as PP
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG, SEL, OUT = sys.argv[1:5]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 8
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}, "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
src = f"{L}/r2/run.{PL}.{TAG}.json" if os.path.exists(f"{L}/r2/run.{PL}.{TAG}.json") else f"{L}/run.{PL}.{TAG}.json"
sel = [r for r in json.load(open(src)) if eval(SEL, {}, dict(r=r, f=r["f"]))][:N]
tiles = []
for p in sorted(set(r["page"] for r in sel)):
    d = pf[PF[p]]; pi = PP.render_page(d["pdf"], p, d["dpi"]); g = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY); del pi
    for r in sel:
        if r["page"] != p: continue
        st = d["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]; sp = (st[-1] - st[0]) / 4
        x0, y0, x1, y1 = r["box"]; cx = (x0 + x1) / 2
        edge = st[0] if r["side"] == "above" else st[-1]
        ya = int(min(y0, edge) - 1.0 * sp); yb = int(max(y1, edge) + 1.0 * sp); xa = int(cx - 2.2 * sp); xb = int(cx + 2.2 * sp)
        c = cv2.cvtColor(g[ya:yb, xa:xb], cv2.COLOR_GRAY2BGR)
        cv2.rectangle(c, (int(x0 - xa), int(y0 - ya)), (int(x1 - xa), int(y1 - ya)), (0, 0, 255), 1)
        s = 300 / c.shape[0]; c = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
        c = np.vstack([c, np.full((34, c.shape[1], 3), 255, np.uint8)])
        cv2.putText(c, f"{len(tiles)+1} p{p} {r['where']}"[:32], (2, c.shape[0] - 19), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
        cv2.putText(c, f"{r.get('his') or r.get('ours')} {r['kind'][0]}", (2, c.shape[0] - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
        tiles.append(c)
    del g; gc.collect()
h = max(t.shape[0] for t in tiles); tiles = [np.pad(t, ((0, h - t.shape[0]), (0, 6), (0, 0)), constant_values=255) for t in tiles]
per = 6; rowsimg = []
for i in range(0, len(tiles), per):
    rr = tiles[i:i + per]; w = sum(t.shape[1] for t in tiles[:per])
    im = np.hstack(rr); im = np.pad(im, ((0, 0), (0, max(0, w - im.shape[1])), (0, 0)), constant_values=255); rowsimg.append(im)
w = max(r.shape[1] for r in rowsimg); rowsimg = [np.pad(r, ((0, 0), (0, w - r.shape[1]), (0, 0)), constant_values=255) for r in rowsimg]
cv2.imwrite(OUT, np.vstack(rowsimg)); print(len(tiles), OUT)
