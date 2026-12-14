"""2.515 round 2, step 1: the hollow boxes a candidate adds on Litolff 984073 idx 2 against production (detector alone, conf 0.25,
the cells STAGED hands the detector).  Boxes are matched ONE TO ONE (greedy by IoU, >= 0.5; stacked heads overlap, so a plain overlap test hides a second box); a candidate box left unmatched is NEW.
Writes one crop per new box (candidate box blue, production's hollow boxes red, 3 staff spaces round) and a tsv, for a look on the print.
    PYTHONPATH=. python3 extra_hollow.py OUTDIR PROD.pt CAND.pt"""
import sys, os, glob, cv2, numpy as np
from tools.omr.yolo_detector import YoloDetector
from tools.omr.staged import cell_map
out, prod, cand = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
pdf = glob.glob('/Users/seanjohnson/Desktop/ReEngrave/library/editions/*/*/*imslp984073.pdf')[0]
_, cells = cell_map.load_prepared(pdf, [2], dpi=600, root=cell_map.ROOT_DEFAULT)[0]
hol = lambda n: n.startswith('noteheadHalf') or n.startswith('noteheadWhole')
dp, dc = YoloDetector(prod, device='cpu'), YoloDetector(cand, device='cpu')
def boxes(det, cell):
    return [((d.x_canonical, d.y_canonical, d.x_canonical + d.width_canonical, d.y_canonical + d.height_canonical), d.smufl_name, float(d.confidence))
            for d in det.detect(cell, conf_threshold=0.25) if hol(d.smufl_name)]
def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1])); I = ix * iy
    U = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - I
    return I / U if U > 0 else 0
rows = []; n_p = n_c = 0; gone = 0
for cell in cells:
    P, C = boxes(dp, cell), boxes(dc, cell); n_p += len(P); n_c += len(C)
    pairs = sorted(((iou(p[0], c[0]), i, j) for i, p in enumerate(P) for j, c in enumerate(C)), reverse=True)
    mp, mc = set(), set()
    for v, i, j in pairs:
        if v < 0.5: break
        if i in mp or j in mc: continue
        mp.add(i); mc.add(j)
    gone += len(P) - len(mp)
    for j, c in enumerate(C):
        if j in mc: continue
        img = cell.image; img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR) if img.ndim == 2 else np.ascontiguousarray(img[:, :, ::-1])
        ys = list(cell.staff_line_ys_canonical); sp = (ys[4] - ys[0]) / 4
        bb = c[0]; x0 = int(max(0, bb[0] - 3 * sp)); x1 = int(min(img.shape[1], bb[2] + 3 * sp)); y0 = int(max(0, bb[1] - 3 * sp)); y1 = int(min(img.shape[0], bb[3] + 3 * sp))
        cr = img[y0:y1, x0:x1].copy()
        for p in P: cv2.rectangle(cr, (int(p[0][0] - x0), int(p[0][1] - y0)), (int(p[0][2] - x0), int(p[0][3] - y0)), (0, 0, 255), 2)
        cv2.rectangle(cr, (int(bb[0] - x0), int(bb[1] - y0)), (int(bb[2] - x0), int(bb[3] - y0)), (255, 0, 0), 2)
        k = len(rows); cv2.imwrite(f'{out}/new{k:02d}.png', cr)
        rows.append((k, cell.system_index, cell.staff_index, cell.measure_index, c[1], round(c[2], 2), round(((bb[1] + bb[3]) / 2 - ys[0]) / sp * 2) / 2))
open(out + '/new.tsv', 'w').write('k\tsystem\tstaff\tcell\tclass\tconf\tcentre_steps_below_top_line_sp\n' + '\n'.join('\t'.join(map(str, r)) for r in rows) + '\n')
print('prod hollow', n_p, 'cand hollow', n_c, 'cand boxes new (no prod box IoU>=0.3):', len(rows), '| prod boxes gone:', gone)
for r in rows: print(r)
