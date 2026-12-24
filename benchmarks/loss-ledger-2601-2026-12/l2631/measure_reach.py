"""L2631 (c), both sides: how far does ink reach past the head's middle, along a row, as a share of half the page's head width?
On RIGHT single far heads: rows through the head's middle when his note is IN A SPACE (no line there: the head's own widest rows),
rows through the middle when his note is ON A LINE (the line through the head), and the clear lines between the staff and the head.
min(reach left, reach right) per row; the head's middle column from its own ink (finder.head_edges). usage: measure_reach.py fs|bra"""
import json, sys, gc, collections, os
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab0b7a26d805d342b"); sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631")
import numpy as np, cv2
from tools.omr import preprocessing as PP
import finder as F
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL = sys.argv[1]
exec(open(L + "/s1.py").read().split("out = []")[0].split("import finder as F")[1].replace('PL = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 else "v1"', ""))
res = collections.defaultdict(list)
def reach(B, y, c, W):
    row = B[y]
    if not row[c]: return 0.0
    a = b = c
    while row[a - 1]: a -= 1
    while row[b + 1]: b += 1
    return min(c - a, b - c) / (W / 2.0)
ONLY = [int(x) for x in os.environ.get("PAGES", "").split(",") if x]
for p in sorted(set(r["page"] for r in rows)):
    if ONLY and p not in ONLY: continue
    d = pf[PF[p]]
    pi = PP.render_page(d["pdf"], p, d["dpi"]); gray = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY); del pi; gc.collect()
    _t, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); B = bw < 128; del gray, bw
    sz = sizes(p)
    for r in rows:
        if r["page"] != p or r["lab"] != "right" or not r.get("box") or r.get("chord"): continue
        kind = "hollow" if r["type"] in ("half", "whole") else "black"
        st = d["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]
        sp = (st[-1] - st[0]) / 4.0; W = (sz["Wh"] if kind == "hollow" else sz["Wb"]) * sp; H = (sz["Hh"] if kind == "hollow" else sz["Hb"]) * sp
        hl, hr, stem, why = F.head_edges(B, r["box"], W, H, sp)
        if why: continue
        c = int(round((hl + hr) / 2)); cy = int((r["box"][1] + r["box"][3]) / 2)
        q = q_of(r["his_pos"], r["side"])
        mid = max(reach(B, y, c, W) for y in range(cy - 2, cy + 3)) if kind == "black" else None
        if kind == "black":
            res[("black", "middle_on_line" if q % 2 == 0 else "middle_in_space")].append(mid)
        # clear lines between the staff and the head: thin bands at the head's column, white either side
        edge = st[0] if r["side"] == "above" else st[-1]; sign = -1 if r["side"] == "above" else 1
        near = r["box"][3] if sign < 0 else r["box"][1]
        ys = list(range(int(edge + sign * 0.5 * sp), int(near - sign * 0.3 * sp), sign))
        col = [B[y, c - 2:c + 3].mean() >= 0.6 for y in ys]
        i = 0
        while i < len(col):
            if col[i]:
                j = i
                while j + 1 < len(col) and col[j + 1]: j += 1
                if j - i + 1 <= 2 * sz["lt"]:
                    y = ys[(i + j) // 2]; res[(kind, "clear_line")].append(reach(B, y, c, W))
                i = j + 1
            else: i += 1
    del B; gc.collect()
for k, v in sorted(res.items()):
    v = np.array([x for x in v if x is not None]); print(PL, k, len(v), "p2/p5/p10/p25/p50/p75/p90", np.round(np.percentile(v, [2, 5, 10, 25, 50, 75, 90]), 3))
