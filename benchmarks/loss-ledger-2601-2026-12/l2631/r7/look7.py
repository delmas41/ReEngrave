"""our own look (not for Sean): grey crops of silent heads of one group, 12 to a sheet, the head's box outlined thin red.
usage: look7.py fs|bra ROWS.json GROUP_SUBSTR OUT.png [start]"""
import json, sys, numpy as np, cv2
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, fn, G, OUT = sys.argv[1:5]; s0 = int(sys.argv[5]) if len(sys.argv) > 5 else 0
rows = [r for r in json.load(open(fn)) if r["lab"] in ("right", "one_off", "further") and not r["f"].get("ok") and G in (r["f"].get("why") or "") and r.get("box")]
rows = rows[s0::max(1, len(rows) // 12)][:12] if len(rows) > 12 else rows
tiles = []; pg = None; g = None
for r in sorted(rows, key=lambda r: r["page"]):
    if r["page"] != pg:
        g = np.load(f"{L}/r3/ras/{PL}.p{r['page']}.npz")["gray"]; pg = r["page"]
    sp = r["m"].get("sp", 30) if r.get("m") else 30
    b = [int(v) for v in r["box"]]; cx, cy = (b[0] + b[2]) // 2, (b[1] + b[3]) // 2
    x0, y0 = max(0, cx - int(4 * sp)), max(0, cy - int(5 * sp)); x1, y1 = cx + int(4 * sp), cy + int(5 * sp)
    c = cv2.cvtColor(g[y0:y1, x0:x1], cv2.COLOR_GRAY2BGR)
    cv2.rectangle(c, (b[0] - x0, b[1] - y0), (b[2] - x0, b[3] - y0), (0, 0, 255), 1)
    c = cv2.resize(c, (240, 300))
    lab = "p%d %s %s %s" % (r["page"], r["where"].replace(" bar ", " "), r["his"], "L" if r["lab"] != "right" else "")
    cv2.putText(c, lab[:30], (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (200, 0, 0), 1)
    tiles.append(c)
while len(tiles) % 4: tiles.append(np.full_like(tiles[0], 255))
sheet = np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)])
cv2.imwrite(OUT, sheet); print(OUT, len(rows))
