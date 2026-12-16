"""One print sheet of the 16 (nothing drawn on a tile): per case one staff, the clef + key at the left, a thin white gap, then
the barline and the note's bar start. Scaled so one staff space is 24 px on every tile. Tile numbers sit in the white margin."""
import json, sys, cv2, numpy as np
sys.path.insert(0, 'benchmarks/accidental-only-2577-2026-12/scripts')
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
src = open('benchmarks/accidental-only-2577-2026-12/scripts/run.py').read()
ns = {}; exec(src.split("out = {")[0], ns); LOST, PAGES = ns['LOST'], ns['PAGES']
IMG = {'lit2': '2559/litolff_p2.png', 'lit3': '2559/litolff_p3.png', 'bra1': '2559/brahms_p1.png'}
im = {k: cv2.imread(S + v, 0) for k, v in IMG.items()}
tiles = []; keylines = []
for i, (nm, (pg, sub, grp)) in enumerate(LOST.items(), 1):
    d = json.load(open(S + PAGES[pg][0])); byid = {h['sub']: h for h in d['heads']}
    h = byid['glyph/3/0/9/6/5'] if sub == 'PSEUDO' else byid[sub]
    b = [1540.8, 1846, 1565.5, 1865] if sub == 'PSEUDO' else h['bbox']; sp = h['sp']; g = im[pg]; H, W = g.shape; yc = int((b[1] + b[3]) / 2)
    r0, r1 = max(0, yc - int(5 * sp)), min(H, yc + int(5 * sp))
    frac = (g[r0:r1] < 128).mean(axis=1); rows = np.where(frac > 0.35)[0] + r0
    # cluster staff-line rows
    cl = []; 
    for r in rows:
        if cl and r - cl[-1][-1] <= 2: cl[-1].append(r)
        else: cl.append([r])
    cen = np.array([np.mean(c) for c in cl])
    best = None
    for a in range(len(cen) - 4):
        seg = cen[a:a + 5]
        if np.ptp(np.diff(seg)) < 0.35 * sp and abs(np.mean(diff := np.diff(seg)) - sp) < 0.3 * sp:
            if best is None or abs(seg.mean() - yc) < abs(best.mean() - yc): best = seg
    top, bot = (best[0], best[4]) if best is not None else (yc - 2 * sp, yc + 2 * sp)
    ya, yb = int(top - 2.6 * sp), int(bot + 2.6 * sp)
    # staff left edge: first column where the line rows are dark
    lr = int(best[2]) if best is not None else yc
    cols = np.where((g[lr - 2:lr + 3] < 128).mean(axis=0) > 0.5)[0]; xl = int(cols[cols > 150][0]) if len(cols) else 0
    left = g[ya:yb, xl:xl + int(10 * sp)]
    right = g[ya:yb, int(b[0] - 6 * sp):int(b[2] + 4 * sp)]
    gapw = np.full((yb - ya, int(0.8 * sp)), 255, np.uint8)
    t = np.hstack([left, gapw, right]); f = 24.0 / sp
    t = cv2.resize(t, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    tiles.append((i, nm, t))
    keylines.append('%02d  %s  %s p%s  note %s (written %s) -- %s' % (i, nm, 'Litolff' if pg != 'bra1' else 'Brahms', pg[-1], h['pitch'], h['written'], 'NEVER BOXED' if grp == 'never' else 'BOXED/READ AS THE WRONG KIND'))
Wd = max(t.shape[1] for _, _, t in tiles); Hd = max(t.shape[0] for _, _, t in tiles); M = 46
rowsimg = []
for k in range(0, 16, 2):
    cells = []
    for i, nm, t in tiles[k:k + 2]:
        c = np.full((Hd + 12, Wd + M + 24), 255, np.uint8); c[6:6 + t.shape[0], M:M + t.shape[1]] = t
        cv2.putText(c, '%02d' % i, (4, Hd // 2), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 0, 2); cells.append(c)
    rowsimg.append(np.hstack(cells))
sheet = np.vstack(rowsimg)
import os; od = 'out/print/2577-accidental-only'; os.makedirs(od, exist_ok=True)
cv2.imwrite(od + '/sheet-16.png', sheet)
open(od + '/KEY.txt', 'w').write("""Print only, nothing of ours drawn. One staff per tile, in two parts: the clef and key signature (left), a thin white gap, then
the barline and the note's bar (right). The note in question is the one at the right of each tile, about 3/4 across. One staff
space is the same size on every tile. The number sits in the white margin, not on the tile.
Question each tile asks: is there a printed sign (flat, sharp or natural) just before that note?
""" + '\n'.join(keylines) + '\n')
print(sheet.shape)
