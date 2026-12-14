"""2.503 follow-up: do Sean's EXISTING stacked-hollow boxes already teach the detector the upper head?  (STAGED detector, production weights, no training.)

Truth = Sean's boxes in data/user-labeled versions.  Split: TRAINED = cell is in _catalog_train.txt (distill25 form, what the production graft's source was trained on),
VALIDATED = in _catalog_val.txt (held out of that run), NEVER = v24 (cut 2026-10-13, after production).  The detector is run the way STAGED runs it: YoloDetector.detect(cell,
conf 0.25, imgsz=None -> imgsz_for_cell), on the cell image with staff lines intact.  Matching is one-to-one by IoU (>= 0.15), greedy.
Staff lines are ESTIMATED from the image (row projection) because the older versions carry no staff-line record; checked against the v24 record.
    PYTHONPATH=. python3 label_vs_detector.py OUT_DIR
"""
import sys, os, json, glob, types, statistics as st, random
import numpy as np, cv2
MAIN = '/Users/seanjohnson/Desktop/ReEngrave'
UL = MAIN + '/data/user-labeled'
W = os.environ.get('LVD_WEIGHTS') or MAIN + '/omr-weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt'
HOLLOW = (28, 30)   # noteheadHalfOnLine / InSpace
VERS = ['v13-2026-09-03-complete-v7-beet5-bolero', 'v14-2026-09-03-complete-litolff', 'v15-2026-09-03-complete-peters', 'v16-2026-09-03-complete-eulenburg',
        'v17-2026-09-03-complete-simrock', 'v18-2026-09-03-complete-breitkopf', 'v19-2026-09-03-complete-mahler1', 'v20-2026-09-03-complete-elgar1',
        'v21-2026-09-03-complete-lamer', 'v22-2026-09-04-simrock-dense', 'v24-2026-10-13-hollow4-train']

def member(f):
    s = set()
    for l in open(f):
        l = l.strip()
        if l:
            p = l.split('/')
            s.add((p[-3], os.path.splitext(p[-1])[0]))
    return s
TRAIN = member(UL + '/_catalog_train.txt'); VAL = member(UL + '/_catalog_val.txt')

def est_lines(gray):
    ink = (gray < 128).astype(np.float32); rows = ink.sum(1); H = len(rows)
    r = np.convolve(rows, np.ones(3) / 3, 'same'); r = r - r.mean()
    best = None
    for sp in np.arange(8.0, 45.0, 0.25):
        for y0 in range(0, int(H - 4 * sp)):
            ys = y0 + sp * np.arange(5); sc = sum(r[int(round(y))] for y in ys)
            if best is None or sc > best[0]:
                best = (sc, sp, y0)
    return best[1], best[2]

def est_lines_fast(gray):
    ink = (gray < 128).astype(np.float32); rows = ink.sum(1); H = len(rows)
    r = np.convolve(rows, np.ones(3) / 3, 'same'); r = r - r.mean()
    ys0 = np.arange(H)
    best = (-1e18, 0, 0)
    for sp in np.arange(10.0, 130.0, 1.0):
        lim = int(H - 4 * sp)
        if lim <= 0:
            continue
        sc = sum(r[np.clip(np.round(ys0[:lim] + k * sp).astype(int), 0, H - 1)] for k in range(5))
        i = int(np.argmax(sc))
        if sc[i] > best[0]:
            best = (float(sc[i]), sp, i)
    sp, y0 = best[1], best[2]
    return sp, [y0 + k * sp for k in range(5)]

def load_cells():
    out = []
    for v in VERS:
        for lf in sorted(glob.glob(f'{UL}/{v}/labels/*.txt')):
            cid = os.path.basename(lf)[:-4]
            imf = glob.glob(f'{UL}/{v}/images/{cid}.*')
            if not imf:
                continue
            bx = []
            for line in open(lf):
                p = line.split()
                if len(p) == 5 and int(p[0]) in HOLLOW:
                    bx.append((int(p[0]), float(p[1]), float(p[2]), float(p[3]), float(p[4])))
            if bx:
                split = 'NEVER' if v.startswith('v24') else ('TRAINED' if (v[:3].strip('-') and (v.split('-')[0], cid) in TRAIN or (v.split('-')[0] + '-' + '-'.join(v.split('-')[1:]), cid) in TRAIN) else None)
                out.append((v, cid, imf[0], bx))
    return out

def split_of(v, cid):
    key = (v, cid)
    if v.startswith('v24'):
        return 'NEVER'
    if key in TRAIN: return 'TRAINED'
    if key in VAL: return 'VALIDATED'
    return 'UNLISTED'

def pairs_singles(bx, W_, H_, sp):
    """Pair rule (agreed with the manager, checked on 10 images: 9 are two hollow heads on one stem a third or fourth apart; the rule is the label-file rule): two half boxes,
    x-centres within 0.8 of their mean width, y-centres 0.7..2.2 mean heights apart (box height standing in for a staff space).  `sp` (image estimate) is only the unit of the differences."""
    B = [(c, (x - w / 2) * W_, (y - h / 2) * H_, (x + w / 2) * W_, (y + h / 2) * H_) for c, x, y, w, h in bx]
    pairs = []; inpair = set()
    for i in range(len(B)):
        for j in range(len(B)):
            if i == j: continue
            mw = ((B[i][3] - B[i][1]) + (B[j][3] - B[j][1])) / 2; mh = ((B[i][4] - B[i][2]) + (B[j][4] - B[j][2])) / 2
            cxi = (B[i][1] + B[i][3]) / 2; cxj = (B[j][1] + B[j][3]) / 2; cyi = (B[i][2] + B[i][4]) / 2; cyj = (B[j][2] + B[j][4]) / 2
            if abs(cxi - cxj) < 0.8 * mw and 0.7 <= (cyj - cyi) / mh <= 2.2:
                pairs.append((i, j)); inpair.add(i); inpair.add(j)
    singles = []
    for i in range(len(B)):
        if i in inpair: continue
        h = B[i][4] - B[i][2]; cx = (B[i][1] + B[i][3]) / 2; cy = (B[i][2] + B[i][4]) / 2
        if all(abs((B[k][1] + B[k][3]) / 2 - cx) > 1.5 * h or abs((B[k][2] + B[k][4]) / 2 - cy) > 3.5 * h for k in range(len(B)) if k != i):
            singles.append(i)
    return B, pairs, singles

def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1])); I = ix * iy
    A = (a[2] - a[0]) * (a[3] - a[1]); Bb = (b[2] - b[0]) * (b[3] - b[1])
    return I / (A + Bb - I) if A + Bb - I > 0 else 0.0

def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    from tools.omr.yolo_detector import YoloDetector
    det = YoloDetector(W, device='cpu')
    rnd = random.Random(503)
    cells = load_cells()
    cand = {'TRAINED': [], 'VALIDATED': [], 'NEVER': [], 'UNLISTED': []}
    for v, cid, imf, bx in cells:
        img = cv2.imread(imf); H_, W_ = img.shape[:2]
        sp, lines = est_lines_fast(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
        B, pairs, singles = pairs_singles(bx, W_, H_, sp)
        cand[split_of(v, cid)].append(dict(v=v, cid=cid, img=img, sp=sp, lines=lines, B=B, pairs=pairs, singles=singles))
    print({k: (len(x), sum(len(c['pairs']) for c in x), sum(len(c['singles']) for c in x)) for k, x in cand.items()}, '(cells, pairs, singles)')
    # pick cells with pairs, up to 40 pairs in total, spread across splits; plus singles from the same cells (up to 20)
    chosen = []; npairs = {'TRAINED': 0, 'VALIDATED': 0, 'NEVER': 0, 'UNLISTED': 0}; cap = {'TRAINED': 16, 'VALIDATED': 12, 'NEVER': 12, 'UNLISTED': 0}
    for s in ('NEVER', 'TRAINED', 'VALIDATED'):
        cs = [c for c in cand[s] if c['pairs']]; rnd.shuffle(cs)
        for c in cs:
            if npairs[s] >= cap[s]: break
            chosen.append((s, c)); npairs[s] += len(c['pairs'])
    for s_ in ('TRAINED', 'VALIDATED', 'NEVER'):
        extra = [c for c in cand[s_] if not c['pairs'] and c['singles']]; rnd.shuffle(extra)
        for c in extra[:3 if s_ != 'TRAINED' else 4]: chosen.append((s_, c))
    nsing = 0; rows = []; sheet = []
    for s, c in chosen:
        cell = types.SimpleNamespace(image=cv2.cvtColor(c['img'], cv2.COLOR_BGR2RGB), staff_line_ys_canonical=list(c['lines']), width=c['img'].shape[1], height=c['img'].shape[0],
                                     system_index=0, staff_index=0, measure_index=0)
        ds = det.detect(cell, conf_threshold=0.25)
        D = []
        for d in ds:
            bb = (d.x_canonical, d.y_canonical, d.x_canonical + d.width_canonical, d.y_canonical + d.height_canonical)
            D.append((tuple(float(t) for t in bb), d.smufl_name, float(getattr(d, 'confidence', 0))))
        B = c['B']; sp = c['sp']
        cand_m = sorted(((iou(B[i][1:], D[k][0]), i, k) for i in range(len(B)) for k in range(len(D))), reverse=True)
        match = {}; usedk = set()
        for v_, i, k in cand_m:
            if v_ < 0.15: break
            if i in match or k in usedk: continue
            match[i] = k; usedk.add(k)
        roles = {}
        for (i, j) in c['pairs']:
            roles[i] = 'UPPER'; roles[j] = 'LOWER'
        if nsing < 24:
            for i in c['singles'][:2]:
                if i not in roles and nsing < 24:
                    roles[i] = 'SINGLE'; nsing += 1
        for i, role in roles.items():
            r = dict(split=s, ver=c['v'][:3], cell=c['cid'], role=role, sp=round(sp, 1), boxh_over_sp=round((B[i][4] - B[i][2]) / sp, 2), found=int(i in match))
            if i in match:
                (x0, y0, x1, y1), nm, cf = D[match[i]]
                b = B[i]
                r.update(top=(y0 - b[2]) / sp, bot=(y1 - b[4]) / sp, cen=((y0 + y1) / 2 - (b[2] + b[4]) / 2) / sp, hs=((y1 - y0) - (b[4] - b[2])) / sp, cls=nm, conf=round(cf, 2))
            rows.append(r)
        for (i, j) in c['pairs']:
            sheet.append((s, c, D, B, i, j, match))
    with open(out + '/label_vs_detector.tsv', 'w') as f:
        cols = ['split', 'ver', 'cell', 'role', 'sp', 'boxh_over_sp', 'found', 'top', 'bot', 'cen', 'hs', 'cls', 'conf']
        f.write('\t'.join(cols) + '\n')
        for r in rows:
            f.write('\t'.join('' if r.get(k) is None else (('%.2f' % r[k]) if isinstance(r[k], float) else str(r[k])) for k in cols) + '\n')
    def summ(rs):
        n = len(rs); f = [r for r in rs if r['found']]
        if not n: return 'n=0'
        s = 'n=%d missed=%d' % (n, n - len(f))
        if f:
            for k in ('top', 'bot', 'cen'):
                v = [r[k] for r in f]; s += ' | %s med %+.2f IQR %+.2f..%+.2f' % (k, st.median(v), np.percentile(v, 25), np.percentile(v, 75))
        return s
    lines_out = []
    for role in ('UPPER', 'LOWER', 'SINGLE'):
        for sp_ in ('ALL', 'TRAINED', 'VALIDATED', 'NEVER'):
            rs = [r for r in rows if r['role'] == role and (sp_ == 'ALL' or r['split'] == sp_)]
            lines_out.append(f'{role:7s} {sp_:9s} {summ(rs)}')
    bh = [r['boxh_over_sp'] for r in rows]; lines_out.append('Sean box height / estimated staff space: median %.2f IQR %.2f..%.2f' % (st.median(bh), np.percentile(bh, 25), np.percentile(bh, 75)))
    print('\n'.join(lines_out)); open(out + '/summary.txt', 'w').write('\n'.join(lines_out) + '\n')
    # sheet: 8 pairs, mixed splits
    pick = []
    for s in ('NEVER', 'TRAINED', 'VALIDATED'):
        pick += [x for x in sheet if x[0] == s][: (3 if s == 'NEVER' else 3 if s == 'TRAINED' else 2)]
    tiles = []
    for s, c, D, B, i, j, match in pick[:8]:
        img = c['img']; sp = c['sp']
        cx = (B[i][1] + B[i][3]) / 2; cy = (B[i][2] + B[j][4]) / 2
        hw, hh = int(4 * sp), int(3.2 * sp)
        x0, y0 = max(0, int(cx - hw)), max(0, int(cy - hh)); x1, y1 = min(img.shape[1], int(cx + hw)), min(img.shape[0], int(cy + hh))
        crop = img[y0:y1, x0:x1].copy(); z = 5
        crop = cv2.resize(crop, None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
        def rect(b, col):
            cv2.rectangle(crop, (int((b[0] - x0) * z), int((b[1] - y0) * z)), (int((b[2] - x0) * z), int((b[3] - y0) * z)), col, 1)
        for k in (i, j): rect(B[k][1:], (0, 160, 0))
        for d in D:
            if abs((d[0][0] + d[0][2]) / 2 - cx) < 2 * sp and abs((d[0][1] + d[0][3]) / 2 - cy) < 3 * sp: rect(d[0], (0, 0, 255))
        cv2.putText(crop, f'{s} {c["v"][:3]} {c["cid"][-22:]}', (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 0, 0), 1)
        tiles.append(crop)
    if tiles:
        hh = max(t.shape[0] for t in tiles); ww = max(t.shape[1] for t in tiles)
        pad = [cv2.copyMakeBorder(t, 0, hh - t.shape[0], 0, ww - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
        while len(pad) % 4: pad.append(np.full_like(pad[0], 255))
        grid = np.vstack([np.hstack(pad[r:r + 4]) for r in range(0, len(pad), 4)])
        cv2.imwrite(out + '/label_vs_detector_8.png', grid)
main()
