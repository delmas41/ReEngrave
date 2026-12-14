"""2.503 item 3 -- the small test that decides PRE-FILLED or BLANK.

Question: would a box suggested from the head's own ink land where Sean himself put the box?  Control that can fail: Sean's REAL boxes (v24 hollow4-train, 100
cells, every hollow head boxed by him with the labelling UI's click box) are the truth; the same finder is run on the same cell images; a suggestion counts
only if it falls within half a staff space of one of his heads.  Nothing here is a detector box.
"""
import sys, os, json, glob, statistics as st
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import finder_cell as FC

MAIN = '/Users/seanjohnson/Desktop/ReEngrave'
VER = MAIN + '/data/user-labeled/v24-2026-10-13-hollow4-train'
cells = {c['cell_id']: c for c in json.load(open(os.path.join(os.path.dirname(__file__), '..', 'omr-labeling-hollow4-2026-10', 'cells.json')))}
HOLLOW = (28, 30, 32, 34)
tot_truth = found = 0; sugg = ok = 0; dxs = []; dys = []; per = []
for lf in sorted(glob.glob(VER + '/labels/*.txt')):
    cid = os.path.basename(lf)[:-4]
    imf = glob.glob(VER + '/images/' + cid + '.*')
    if cid not in cells or not imf:
        continue
    truth = []
    for line in open(lf):
        p = line.split()
        if len(p) == 5 and int(p[0]) in HOLLOW:
            truth.append(p)
    img = cv2.imread(imf[0]); H, W = img.shape[:2]
    ys = cells[cid]['staff_line_ys_canonical']; sp = (ys[-1] - ys[0]) / (len(ys) - 1)
    ink = FC._binary(img[:, :, ::-1])
    hs = FC.heads_from(FC.counters(ink, sp), sp)
    T = [(float(p[1]) * W, float(p[2]) * H) for p in truth]
    S = [(h['cx'], h['cy']) for h in hs]
    for (tx, ty) in T:
        tot_truth += 1
        d = [(np.hypot(sx - tx, sy - ty) / sp, sx - tx, sy - ty) for sx, sy in S]
        if d and min(d)[0] <= 0.5:
            found += 1; m = min(d); dxs.append(m[1] / sp); dys.append(m[2] / sp)
    for (sx, sy) in S:
        sugg += 1
        if any(np.hypot(sx - tx, sy - ty) / sp <= 0.5 for tx, ty in T):
            ok += 1
    per.append((cid, len(T), len(S)))
print('cells', len(per), 'Sean hollow heads', tot_truth, 'finder suggestions', sugg)
print('Sean heads reached by a suggestion within 0.5 sp: %d of %d = %.0f%%' % (found, tot_truth, 100.0 * found / max(1, tot_truth)))
print('suggestions that sit on one of his heads: %d of %d = %.0f%%' % (ok, sugg, 100.0 * ok / max(1, sugg)))
if dxs:
    print('suggestion centre minus his centre, in staff spaces: dx median %.2f (IQR %.2f..%.2f), dy median %.2f (IQR %.2f..%.2f)' % (
        st.median(dxs), np.percentile(dxs, 25), np.percentile(dxs, 75), st.median(dys), np.percentile(dys, 25), np.percentile(dys, 75)))
