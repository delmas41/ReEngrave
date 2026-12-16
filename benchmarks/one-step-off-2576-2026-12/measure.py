"""2.576 micro test measures, ours. For each far head the reader read: (1) the head's own ink extent (the pipeline's head_ink_box;
hollow heads also by their hole), (2) the printed lines near it: rows whose ink run through the head's column is wider than any head
(a ledger runs out past the head on both sides), grouped into bands no thicker than a ledger; (3) each line's offset from the head's
centre in spaces, signed OUTWARD from the staff (+ = on the far side of the centre)."""
import json, sys, numpy as np, cv2
ROOT = "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af41aed5f437d9d58"
sys.path.insert(0, ROOT)
from tools.omr.annotate import ledger_grid as LG
SC = "/private/tmp/claude-501/s/939606582134/scratchpad"
pop = json.load(open(SC + "/2576/w/farpop.json"))
G = {}
def page(p):
    if p not in G:
        g = cv2.cvtColor(np.load(SC + "/rgb_litolff_%d.npy" % p), cv2.COLOR_RGB2GRAY)
        G[p] = (g, LG._page_binary(g).copy())
    return G[p]

def run(binr, y, xc, reach):
    """ink run on row y holding a column within 2 px of xc, 1-px gaps bridged -> (a, b) or None"""
    W = binr.shape[1]; row = binr[y] == 0
    cs = [x for x in range(int(xc) - 2, int(xc) + 3) if 0 <= x < W and row[x]]
    if not cs: return None
    c = cs[0]; a = c; gap = 0
    while a > 0 and c - a < reach:
        if row[a - 1]: gap = 0
        else:
            gap += 1
            if gap > 1: break
        a -= 1
    b = c; gap = 0
    while b < W - 1 and b - c < reach:
        if row[b + 1]: gap = 0
        else:
            gap += 1
            if gap > 1: break
        b += 1
    return a + 0, b

def measure(o, line_min_sp=1.65):
    p = int(o["glyph"].split("/")[1]); g, binr = page(p); sp = o["sp"]; L = o["lines"]
    x0, y0, x1, y1 = o["box"]; xc = (x0 + x1) / 2
    above = (y0 + y1) / 2 < L[0]; sign = -1.0 if above else 1.0
    ink = LG.head_ink_box(g, (x0, y0, x1, y1), sp, None, sign)
    ib = ink.get("box")
    # line rows over a generous window
    ya, yb = int(min(y0, (ib or o["box"])[1]) - 1.5 * sp), int(max(y1, (ib or o["box"])[3]) + 1.5 * sp)
    rows = []
    for y in range(ya, yb):
        rr = run(binr, y, xc, 3 * sp)
        if rr and (rr[1] - rr[0] + 1) >= line_min_sp * sp:
            rows.append(y)
    bands, cur = [], []
    for y in rows:
        if cur and y != cur[-1] + 1: bands.append(cur); cur = []
        cur.append(y)
    if cur: bands.append(cur)
    lines = [((b[0] + b[-1]) / 2.0, len(b)) for b in bands if len(b) <= 0.5 * sp + 1]
    # head centre: ink box centre where the ink is one head, else none
    hc = (ib[1] + ib[3]) / 2.0 if (ink["ok"] and ib) else None
    # staff lines excluded: keep lines outside the staff
    lines = [(y, t) for y, t in lines if (y < L[0] - 0.4 * sp if above else y > L[-1] + 0.4 * sp)]
    offs = None
    if hc is not None:
        offs = sorted(((sign * (y - hc)) / sp for y, t in lines), key=abs)
    return dict(ink_ok=ink["ok"], ink_why=ink.get("why"), ink_box=ib, hc=hc, mlines=lines, offs=offs,
                box_c=(y0 + y1) / 2.0, edge=(L[0] if above else L[-1]))

if __name__ == "__main__":
    res = []
    for o in pop:
        m = measure(o)
        o2 = dict(o, **m); res.append(o2)
    json.dump(res, open(SC + "/2576/w/measured.json", "w"))
    import collections
    print(collections.Counter((r["d"] != 0, r["ink_ok"]) for r in res))
    for r in res:
        if r["d"] != 0 or r["src"] == "sean":
            print(r["where"], r["d"], r["reader"][0], "ink_ok", r["ink_ok"], r["ink_why"], "offs", [round(x, 2) for x in (r["offs"] or [])][:3])

def hole_centre(o):
    """centre row of the white hole enclosed by a hollow head's ink, nearest the box centre; None for a black head."""
    p = int(o["glyph"].split("/")[1]); g, binr = page(p); sp = o["sp"]
    x0, y0, x1, y1 = o["box"]
    X0, X1, Y0, Y1 = int(x0 - 0.4 * sp), int(x1 + 0.4 * sp), int(y0 - 0.4 * sp), int(y1 + 0.4 * sp)
    win = (binr[Y0:Y1, X0:X1] != 0).astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(win, connectivity=4)
    H, W = win.shape; best = None
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if x == 0 or y == 0 or x + w >= W or y + h >= H: continue        # touches the window: paper, not a hole
        if a < 4 or h > 0.8 * sp or w > 1.2 * sp: continue
        cy, cx = cen[i][1] + Y0, cen[i][0] + X0
        if not (x0 - 0.2 * sp <= cx <= x1 + 0.2 * sp and y0 - 0.3 * sp <= cy <= y1 + 0.3 * sp): continue
        d = abs(cy - (y0 + y1) / 2)
        if best is None or d < best[0]: best = (d, cy, a)
    return None if best is None else best[1]
