"""2.509 step 0 Q2 sheet: Sean's own boxes on 20 stacked pairs (Litolff first), upper RED, lower BLUE, nothing of ours drawn.
    python3 sheet_labels.py PAIRS_JSON OUT_PNG"""
import sys, json, cv2, numpy as np
pairs = json.load(open(sys.argv[1]))
lit = [p for p in pairs if p['ed'] in ('imslp984073', 'imslp575951')]; rest = [p for p in pairs if p not in lit]
pick = (lit + rest)[:20]; tiles = []
for p in pick:
    img = cv2.imread(p['img']); u = p['up']; l = p['lw']
    h = (u[3] - u[1]); cx = (u[0] + u[2]) / 2; cy = (u[1] + l[3]) / 2
    x0 = int(max(0, cx - 3 * h)); x1 = int(min(img.shape[1], cx + 3 * h)); y0 = int(max(0, cy - 3 * h)); y1 = int(min(img.shape[0], cy + 3 * h))
    zx = 300 / max(1, x1 - x0); zy = 300 / max(1, y1 - y0)
    c = cv2.resize(img[y0:y1, x0:x1], (300, 300), interpolation=cv2.INTER_NEAREST)
    for b, col in ((u, (0, 0, 255)), (l, (255, 0, 0))):
        cv2.rectangle(c, (int((b[0] - x0) * zx), int((b[1] - y0) * zy)), (int((b[2] - x0) * zx), int((b[3] - y0) * zy)), col, 2)
    cv2.putText(c, '%s p%d' % (p['ed'][-6:], p['page']), (3, 12), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 120, 0), 1)
    tiles.append(c)
H = max(t.shape[0] for t in tiles)
tiles = [cv2.copyMakeBorder(t, 0, H - t.shape[0], 0, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
while len(tiles) % 5: tiles.append(np.full_like(tiles[0], 255))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(tiles[i:i + 5]) for i in range(0, len(tiles), 5)]))
print(sys.argv[2], len(pick))
