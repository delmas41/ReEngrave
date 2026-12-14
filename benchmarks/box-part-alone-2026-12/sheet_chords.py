"""2.509 sheet: for one arm against production, up to 8 chords the arm COMPLETES and EVERY chord it LOSES, on the print (the cell STAGED hands
the detector).  Hollow boxes only: production RED, the arm BLUE; green ticks at the left edge = Sean's head rows (his pitch on the cell's lines).
    PYTHONPATH=. python3 sheet_chords.py ROWS_PKL ARM OUT_PNG"""
import sys, glob, pickle, cv2, numpy as np
from tools.omr.staged import cell_map
rows = pickle.load(open(sys.argv[1], 'rb')); arm = sys.argv[2]
pdf = glob.glob('/Users/seanjohnson/Desktop/ReEngrave/library/editions/*/*/*imslp984073.pdf')[0]
cells = {}
for p in (2, 3):
    for c in cell_map.load_prepared(pdf, [p], dpi=600, root=cell_map.ROOT_DEFAULT)[0][1]:
        cells[(p, c.system_index, c.staff_index, c.measure_index)] = c
comp = [r for r in rows if not r['PROD_boxed'] and r[arm + '_boxed']][:4]
lost = [r for r in rows if r['PROD_boxed'] and r[arm + '_boxed']][:8 - len(comp)]  # 2.515: the rest of the 8 = chords both box, to show where the upper box sits
tiles = []
for tag, rs in (('COMPLETED', comp), ('BOTH', lost)):
    for r in rs:
        cell = cells[r['_cell_key']]; img = np.ascontiguousarray(cell.image[:, :, ::-1]) if cell.image.ndim == 3 else cv2.cvtColor(cell.image, cv2.COLOR_GRAY2BGR)
        sp = r['sp']; cx = r[arm + '_colx'] or r['PROD_colx']
        y0 = int(max(0, min(r['_hy']) - 3 * sp)); y1 = int(min(img.shape[0], max(r['_hy']) + 3 * sp)); x0 = int(max(0, cx - 3.5 * sp)); x1 = int(min(img.shape[1], cx + 3.5 * sp))
        z = 300 / max(1, y1 - y0); c = cv2.resize(img[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_AREA)
        for k, col, off in (('PROD', (0, 0, 255), 0), (arm, (255, 0, 0), 2)):
            for (bb, nm, cf) in r['_D'][k]:
                if abs((bb[0] + bb[2]) / 2 - cx) <= 1.5 * sp and bb[3] > y0 and bb[1] < y1:
                    cv2.rectangle(c, (int((bb[0] - x0) * z) + off, int((bb[1] - y0) * z) + off), (int((bb[2] - x0) * z) - off, int((bb[3] - y0) * z) - off), col, 2)
        for y in r['_hy']:
            cv2.line(c, (0, int((y - y0) * z)), (10, int((y - y0) * z)), (0, 160, 0), 3)
        cv2.putText(c, '%s p%d b%s %s' % (tag, r['page'], r['bar'], r['inst'][:8]), (12, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 120, 0), 1)
        c = cv2.copyMakeBorder(c, 0, 0, 0, max(0, 330 - c.shape[1]), cv2.BORDER_CONSTANT, value=(255, 255, 255))[:, :330]
        tiles.append(cv2.copyMakeBorder(c, 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=(200, 200, 200)))
H = max(t.shape[0] for t in tiles); tiles = [cv2.copyMakeBorder(t, 0, H - t.shape[0], 0, 0, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
while len(tiles) % 4: tiles.append(np.full_like(tiles[0], 255))
cv2.imwrite(sys.argv[3], np.vstack([np.hstack(tiles[i:i + 4]) for i in range(0, len(tiles), 4)]))
print(sys.argv[3], 'completed', len(comp), 'lost', len(lost))
