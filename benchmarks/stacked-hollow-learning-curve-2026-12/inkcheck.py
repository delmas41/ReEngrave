import sys, glob, pickle, statistics as st, numpy as np, cv2
sys.path.insert(0, 'benchmarks/stacked-hollow-learning-curve-2026-12')
from tools.omr.staged import cell_map
import importlib.util
spec = importlib.util.spec_from_file_location('s0', 'benchmarks/stacked-hollow-learning-curve-2026-12/step0.py')
src = open(spec.origin).read().replace('\nmain()\n', '\n')
ns = {}; exec(compile(src, 'step0', 'exec'), ns)
rows = pickle.load(open('/Users/seanjohnson/Desktop/ReEngrave/runs/2.509/score/rows.pkl', 'rb'))
pdf = glob.glob('/Users/seanjohnson/Desktop/ReEngrave/library/editions/*/*/*imslp984073.pdf')[0]
cells = {}
for p in (2, 3):
    for c in cell_map.load_prepared(pdf, [p], dpi=600, root=cell_map.ROOT_DEFAULT)[0][1]:
        cells[(p, c.system_index, c.staff_index, c.measure_index)] = c
up_box, up_ink, lw_ink, lw_box, box_ink = [], [], [], [], []
for r in rows:
    if r['PROD_colx'] is None: continue
    cell = cells[r['_cell_key']]; g = cell.image if cell.image.ndim == 2 else cv2.cvtColor(cell.image, cv2.COLOR_RGB2GRAY)
    sp = r['sp']; ys = list(cell.staff_line_ys_canonical); cx = r['PROD_colx']
    for i, role in ((0, 'U'), (len(r['_hy']) - 1, 'L')):
        y = r['_hy'][i]
        # a probe box one staff space square at Sean's row, at the column
        box = (cx - 0.65 * sp, y - 0.5 * sp, cx + 0.65 * sp, y + 0.5 * sp)
        ic, _ = ns['ink_edges'](g, box, ys, sp)
        if ic is None: continue
        (up_ink if role == 'U' else lw_ink).append((ic - y) / sp)
        # the PROD box on this head, if any
        for (bb, nm, cf) in r['_D']['PROD']:
            if abs((bb[0] + bb[2]) / 2 - cx) <= 0.9 * sp and bb[1] - 0.15 * sp <= y <= bb[3] + 0.15 * sp and bb[3] - bb[1] < 1.5 * sp:
                if role == 'U': box_ink.append((((bb[1] + bb[3]) / 2) - ic) / sp)
                break
f = lambda v: 'n=%d med %+.2f IQR %+.2f..%+.2f' % (len(v), st.median(v), np.percentile(v, 25), np.percentile(v, 75))
print('UPPER head ink hollow centre minus Sean row:', f(up_ink))
print('LOWER head ink hollow centre minus Sean row:', f(lw_ink))
print('UPPER: PROD box centre minus head ink hollow centre:', f(box_ink))
