"""r8 print check: one small crop per head, from the staff's edge line to past the head, one thin red box; a grid. usage: zoomgrid8.py SPEC.json OUT.png"""
import json, sys
import numpy as np, cv2
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from strips8 import raster, facts
spec = json.load(open(sys.argv[1])); tiles = []
for n, pub, r in spec:
    p = r["page"]; g = raster(pub, p); st = facts(pub, p)[f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]
    sp = (st[-1] - st[0]) / 4.0; x0, y0, x1, y1 = [int(round(v)) for v in r["box"]]
    if r["side"] == "above":
        ya, yb = int(y0 - 1.5 * sp), int(st[1] + 0.3 * sp)
    else:
        ya, yb = int(st[3] - 0.3 * sp), int(y1 + 1.5 * sp)
    xa, xb = int(x0 - 3 * sp), int(x1 + 3 * sp)
    c = cv2.cvtColor(g[max(0, ya):yb, max(0, xa):xb], cv2.COLOR_GRAY2BGR)
    cv2.rectangle(c, (x0 - xa - 3, y0 - ya - 3), (x1 - xa + 3, y1 - ya + 3), (0, 0, 255), 1)
    s = 260.0 / c.shape[1]; c = cv2.resize(c, (260, int(c.shape[0] * s)))
    head = np.full((28, 260, 3), 255, np.uint8)
    cv2.putText(head, f"{n} {r['where'][:20]}", (3, 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1)
    tiles.append(np.vstack([head, c]))
per = 6; rows = []
for i in range(0, len(tiles), per):
    grp = tiles[i:i + per]; H = max(t.shape[0] for t in grp)
    grp = [np.vstack([t, np.full((H - t.shape[0], 260, 3), 255, np.uint8)]) for t in grp]
    grp += [np.full((H, 260, 3), 255, np.uint8)] * (per - len(grp))
    rows.append(np.hstack([np.hstack([t, np.full((H, 8, 3), 255, np.uint8)]) for t in grp]))
cv2.imwrite(sys.argv[2], np.vstack(rows)); print(sys.argv[2], np.vstack(rows).shape)
