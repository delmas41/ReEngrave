"""2.503 item 4 -- the six-cell SAMPLE SHEET for Sean (nothing of ours drawn): two Litolff, one Brahms, two Schumann, one Mozart cells that our look found to hold a stacked hollow pair.
Also writes our own look at the empty cells (not for Sean).   PYTHONPATH=. python3 sample_sheet.py BATCH_DIR EMPTIES_PNG"""
import json, sys, cv2, numpy as np
B = sys.argv[1].rstrip('/') + '/'
m = json.load(open(B + 'cells.json'))
def pick(tag, n):
    return sorted([c for c in m if c['cell_id'].startswith(tag + '-') and c['stratum'] == 'stack'], key=lambda c: (-c['finder_stack_pairs'], c['cell_id']))[:n]
def sheet(cells, w, cols, out):
    t = []
    for c in cells:
        im = cv2.imread(c['cell_png_path']); t.append(cv2.resize(im, (w, int(w * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA))
    h = max(x.shape[0] for x in t)
    t = [cv2.copyMakeBorder(x, 0, h - x.shape[0] + 8, 0, 8, cv2.BORDER_CONSTANT, value=(255, 255, 255)) for x in t]
    while len(t) % cols: t.append(np.full_like(t[0], 255))
    cv2.imwrite(out, np.vstack([np.hstack(t[i:i + cols]) for i in range(0, len(t), cols)]))
# chosen by OUR look at the contact sheets: cells that clearly hold a stacked hollow pair, one or two per work
IDS = ['lit-p15-sys1-s13-m11', 'lit-p13-sys0-s1-m8', 'brah-p23-sys1-s11-m11', 'schu3-p15-sys1-s18-m0', 'schu3-p9-sys0-s9-m0', 'moz40-p18-sys1-s14-m8']
byid = {c['cell_id']: c for c in m}
S = [byid[i] for i in IDS]
print([c['cell_id'] for c in S])
sheet(S, 860, 2, B + 'SAMPLE_SHEET.png')
sheet([c for c in m if c['stratum'] == 'empty'], 600, 3, sys.argv[2])
