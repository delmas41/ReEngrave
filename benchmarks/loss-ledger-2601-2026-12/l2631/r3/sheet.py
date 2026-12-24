"""L2631 r3 sheets: tiles from the PAGE IMAGE (grey, not binarised), the whole staff height at the head plus the head and its ledger
lines, one thin red box sized to the head, label page / instrument / bar / his pitch. At most 12 tiles a sheet.
usage: sheet.py fs|bra TAG FILTER OUT.png [n] [dbg]
FILTER: python expression on r (the run row) and v (agree/disagree/cannot)."""
import json, sys, os
import numpy as np, cv2
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG, FIL, OUT = sys.argv[1:5]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 12; DBG = len(sys.argv) > 6
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"},
      "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = json.load(open(f"{L}/r3/run.{PL}.{TAG}.json"))
def v(r):
    f = r["f"]
    if not f.get("ok"): return "cannot"
    if r.get("q_his") is None: return "speaks"
    return "agree" if f["q"] == r["q_his"] else "disagree"
sel = [r for r in rows if eval(FIL, {}, dict(r=r, v=v(r), f=r["f"]))]
if os.environ.get("ORDER"):
    K = json.load(open(os.environ["ORDER"])); a, b = [int(t) for t in os.environ["SLICE"].split(":")]
    key = lambda r: [r["page"], r["where"], r.get("his"), r["box"]]
    sel = [next(r for r in sel if key(r) == k) for k in K[a:b]]
else:
    sel = sel[:N]
if os.environ.get("NUM0"):
    pass
print(len(sel), "tiles")
tiles = []; gcache = {}
for i, r in enumerate(sel):
    p = r["page"]
    if p not in gcache:
        gcache.clear(); gcache[p] = np.load(f"{L}/r3/ras/{PL}.p{p}.npz")["gray"]
    g = gcache[p]
    st = pf[PF[p]]["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]
    x0, y0, x1, y1 = [int(round(t)) for t in r["box"]]
    sp = (st[-1] - st[0]) / 4.0
    ya = int(min(st[0], y0) - 1.5 * sp); yb = int(max(st[-1], y1) + 1.5 * sp)
    xa = int(x0 - 3 * sp); xb = int(x1 + 3 * sp)
    ya, xa = max(0, ya), max(0, xa)
    c = cv2.cvtColor(g[ya:yb, xa:xb], cv2.COLOR_GRAY2BGR)
    cv2.rectangle(c, (x0 - xa, y0 - ya), (x1 - xa, y1 - ya), (0, 0, 255), 1)
    if DBG:
        f = r["f"]
        for yy in f.get("lines") or []: cv2.line(c, (0, int(yy - ya)), (6, int(yy - ya)), (255, 0, 0), 2)
        for a_, b_ in f.get("segs") or []:
            cv2.line(c, (c.shape[1] - 4, int(a_ - ya)), (c.shape[1] - 4, int(b_ - ya)), (0, 160, 0), 3)
        for h in f.get("holes") or []:
            cv2.line(c, (c.shape[1] - 20, int(h[0] - ya)), (c.shape[1] - 20, int(h[1] - ya)), (200, 0, 200), 3)
        for w in f.get("waists") or []: cv2.line(c, (c.shape[1] - 12, int(w - ya)), (c.shape[1] - 1, int(w - ya)), (0, 160, 0), 1)
    s = 300.0 / c.shape[0]
    c = cv2.resize(c, (max(1, int(c.shape[1] * s)), 300), interpolation=cv2.INTER_AREA)
    lab = np.full((44, max(c.shape[1], 260), 3), 255, np.uint8)
    ins = r["where"].split(" bar ")
    txt1 = f"{i+1+int(os.environ.get('NUM0','0'))} p{p} {r['where']}"
    f = r["f"]
    txt2 = f"his {r.get('his', r.get('ours'))} | {v(r)} " + (f"q{f.get('q')} vs {r.get('q_his')}" if f.get("ok") else f.get("why", "")[:34])
    cv2.putText(lab, txt1, (2, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    cv2.putText(lab, txt2, (2, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    if DBG:
        cv2.putText(lab, f"n{f.get('n_heads')} his{(r.get('his_mass') or [None])[0]}", (lab.shape[1] - 70, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 120, 0), 1)
    W = max(c.shape[1], lab.shape[1]); t = np.full((344, W, 3), 255, np.uint8)
    t[:300, :c.shape[1]] = c; t[300:, :lab.shape[1]] = lab
    tiles.append(t)
if not tiles: sys.exit()
per = 4; out_rows = []
for k in range(0, len(tiles), per):
    rr = tiles[k:k + per]; W = sum(t.shape[1] for t in rr) + 8 * len(rr)
    row = np.full((350, W, 3), 255, np.uint8); x = 0
    for t in rr: row[:344, x:x + t.shape[1]] = t; x += t.shape[1] + 8
    out_rows.append(row)
W = max(r.shape[1] for r in out_rows)
sheet = np.full((sum(r.shape[0] for r in out_rows), W, 3), 255, np.uint8); y = 0
for r in out_rows: sheet[y:y + r.shape[0], :r.shape[1]] = r; y += r.shape[0]
cv2.imwrite(OUT, sheet)
