"""L2631 (c): how long is a ledger line, as a share of the page's head width, on each publisher? Measured on the RIGHT far heads at
q >= 3 (at least one clear ledger line between the staff and the head): each thin inked row-band in the head's columns between the
outer staff line and the box, its run length along the row through the box's x; beside it the widest row run inside the box (the
head, with its stem). usage: measure_ledgers.py fs|bra"""
import json, sys, gc, collections
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab0b7a26d805d342b")
import numpy as np, cv2
from tools.omr import preprocessing as PP
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL = sys.argv[1]
exec(open(L + "/s1.py").read().split("out = []")[0].split("import finder as F")[1].replace('PL = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 else "v1"', ""))
res = collections.defaultdict(list)
for p in sorted(set(r["page"] for r in rows)):
    d = pf[PF[p]]
    pi = PP.render_page(d["pdf"], p, d["dpi"]); gray = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY); del pi; gc.collect()
    _t, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); B = bw < 128; del gray, bw
    sz = sizes(p)
    for r in rows:
        if r["page"] != p or r["lab"] != "right" or not r.get("box") or r["his_pos"] in (-1, 9) or abs(q_of(r["his_pos"], r["side"])) < 3: continue
        st = d["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]
        sp = (st[-1] - st[0]) / 4.0; W = sz["Wb"] * sp
        x0, y0, x1, y1 = r["box"]; cx = int((x0 + x1) / 2)
        edge = st[0] if r["side"] == "above" else st[-1]
        near = y1 if r["side"] == "above" else y0
        ya, yb = sorted((int(edge + (0.5 * sp if r["side"] == "below" else -0.5 * sp)), int(near)))
        col = B[ya:yb, cx - 3:cx + 4].mean(axis=1) >= 0.5
        # bands
        i = 0
        while i < len(col):
            if col[i]:
                j = i
                while j + 1 < len(col) and col[j + 1]: j += 1
                if j - i + 1 <= 2 * sz["lt"]:
                    y = ya + (i + j) // 2; row = B[y]
                    a = b = cx
                    while row[a - 1]: a -= 1
                    while row[b + 1]: b += 1
                    res["ledger_len_W"].append((b - a + 1) / W); res["ledger_over_left_W"].append((x0 - a) / W); res["ledger_over_right_W"].append((b - x1) / W)
                    res["ledger_th_lt"].append((j - i + 1) / sz["lt"])
                i = j + 1
            else: i += 1
        # the head's own widest row inside the box (with any stem)
        best = 0
        for y in range(int(y0 + 0.25 * (y1 - y0)), int(y1 - 0.25 * (y1 - y0))):
            row = B[y]
            if not row[cx]: continue
            a = b = cx
            while row[a - 1]: a -= 1
            while row[b + 1]: b += 1
            best = max(best, b - a + 1)
        res["head_row_W"].append(best / W)
    del B; gc.collect()
for k, v in res.items():
    v = np.array(v); print(PL, k, len(v), "p5/p10/p50/p90/p95", np.round(np.percentile(v, [5, 10, 50, 90, 95]), 2))
