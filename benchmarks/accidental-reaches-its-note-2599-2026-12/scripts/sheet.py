"""2.599: a contact sheet of print crops (the page raster only, nothing of ours drawn but a thin tick under the head's row on the left
margin of each crop), for OUR look at the lost and kept signs. usage: sheet.py TRACE.json IMG_TPL OUT.png SIDE INDEX_FROM INDEX_TO [filter]"""
import json, sys, cv2, numpy as np

T = json.load(open(sys.argv[1]))
tpl, out, side, a, b = sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
flt = sys.argv[7] if len(sys.argv) > 7 else None
rows = [r for r in T if r["side"] == side and r.get("head_box")]
if flt:
    keep = set(json.load(open(flt)))
    rows = [r for r in rows if "%s|%s|%s" % (r["where"], r["page"], r["rg"]) in keep]
rows = rows[a:b]
imgs = {}
tiles = []
for n, r in enumerate(rows):
    p = r["page"]
    if p not in imgs:
        imgs[p] = cv2.imread(tpl % p)
    im = imgs[p]
    hb, sp = r["head_box"], r["sp"]
    cy = (hb[1] + hb[3]) / 2
    X0, X1, Y0, Y1 = int(hb[0] - 4 * sp), int(hb[2] + 1.5 * sp), int(cy - 3.5 * sp), int(cy + 3.5 * sp)
    c = im[Y0:Y1, X0:X1].copy()
    c = cv2.resize(c, None, fx=3, fy=3, interpolation=cv2.INTER_NEAREST)
    yh = int((cy - Y0) * 3)
    cv2.line(c, (0, yh), (6, yh), (0, 0, 255), 2)
    cv2.line(c, (c.shape[1] - 6, yh), (c.shape[1] - 1, yh), (0, 0, 255), 2)
    lab = "%d %s p%d %s/%s" % (a + n, r["where"], p, r["his"], r.get("ours") or "")
    pad = np.full((22, c.shape[1], 3), 255, np.uint8)
    cv2.putText(pad, lab[:40], (2, 15), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 1)
    tiles.append(np.vstack([pad, c]))
W = max(t.shape[1] for t in tiles)
H = max(t.shape[0] for t in tiles)
tiles = [cv2.copyMakeBorder(t, 0, H - t.shape[0], 0, W - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
cols = 6
while len(tiles) % cols:
    tiles.append(np.full((H, W, 3), 255, np.uint8))
grid = np.vstack([np.hstack([cv2.copyMakeBorder(t, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(128, 128, 128)) for t in tiles[i:i + cols]]) for i in range(0, len(tiles), cols)])
cv2.imwrite(out, grid)
print(out, grid.shape)
