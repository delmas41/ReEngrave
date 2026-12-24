"""L2631 r4 sheets: tiles from the PAGE IMAGE (grey), the whole staff height plus the head and every ledger line, one thin red box
sized to the head; label = page, instrument, bar, his notes at that stem. At most 12 tiles a sheet.
usage: sheet4.py fs|bra FILE FILTER OUT.png [dbg]   (FILTER: python expr on r, m, hc; DBG adds our mass bar at the right edge,
for our own looks only -- never on a committed sheet)"""
import json, sys, os, re
import numpy as np, cv2
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, FILE, FIL, OUT = sys.argv[1:5]; DBG = len(sys.argv) > 5
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}, "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
rows = json.load(open(FILE))
G = dict(np=np)
sel = [r for r in rows if eval(FIL, G, dict(r=r, m=r.get("m") or {}, f=r.get("f") or {}, hc=r.get("hc") or {}, d=r.get("dec") or {}))]
a, b = [int(t) for t in os.environ.get("SLICE", "0:12").split(":")]
sel = sel[a:b]
ST = "CDEFGAB"
def name(d):
    return ST[d % 7] + str(d // 7)
print(len(sel), "tiles", file=sys.stderr)
tiles = []; gcache = {}
for i, r in enumerate(sel):
    p = r["page"]
    if p not in gcache:
        gcache.clear(); gcache[p] = np.load(f"{L}/r3/ras/{PL}.p{p}.npz")["gray"]
    g = gcache[p]; m = r.get("m") or {}
    st = pf[PF[p]]["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]
    x0, y0, x1, y1 = [int(round(t)) for t in r["box"]]
    sp = (st[-1] - st[0]) / 4.0
    lo = min(st[0], y0, m.get("ya", y0)); hi = max(st[-1], y1, m.get("yb", y1))
    ya = int(lo - 1.0 * sp); yb = int(hi + 1.0 * sp)
    xa = int(x0 - 3 * sp); xb = int(x1 + 3 * sp)
    ya, xa = max(0, ya), max(0, xa)
    c = cv2.cvtColor(g[ya:yb, xa:xb], cv2.COLOR_GRAY2BGR)
    cv2.rectangle(c, (x0 - xa, y0 - ya), (x1 - xa, y1 - ya), (0, 0, 255), 2)
    if DBG and "cores" in m:
        for j, cc in enumerate(m["cores"]):
            col = (0, 160, 0) if j == m["i0"] else (200, 120, 0)
            cv2.rectangle(c, (cc[2] - xa, cc[0] - ya), (cc[3] - xa, cc[1] - ya), col, 1)
    s = 300.0 / c.shape[0]
    c = cv2.resize(c, (max(1, int(c.shape[1] * s)), 300), interpolation=cv2.INTER_AREA)
    lab = np.full((44, max(c.shape[1], 240), 3), 255, np.uint8)
    hc = r.get("hc") or {}
    his = r.get("his") or "(no truth: to read)"
    txt1 = f"{a+i+1} p{p} {r['where']}"
    # his notes at that stem: his note and the ones chained to it by thirds (names only)
    txt2 = "his: " + (" ".join(hc.get("names34") or hc.get("names") or [his])) if hc else "his: " + his
    cv2.putText(lab, txt1, (2, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
    cv2.putText(lab, txt2[:40], (2, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 0), 1)
    if DBG:
        d = r.get("dec") or {}
        cv2.putText(lab, "x%.2f n%s" % (m.get("x", -9), d.get("n")), (lab.shape[1] - 90, 36), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 120, 0), 1)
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
