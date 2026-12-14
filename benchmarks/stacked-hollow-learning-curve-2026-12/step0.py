"""2.509 step 0 -- from the tree and the label files, no training.  STAGED detector's training data only.

Q1  were the stacked pairs' boxes the same when production was trained as they are now?  Production (hollow-graft-shift09, 2026-09-04
    14:50 local) = the 09-03 hollow ship (`hollow-ft-2026-09-03`, trained 09-03 02:24 on v1-v4 2x + v7 + v8, imgsz 896) with ONLY the
    seven hollow class-score rows (`model.22.cv3.*.2`) taken from round-5 `distill25/epoch0` (v1-v4 2x + v13-v22 distill25 form).
    The box-regression branch (`model.22.cv2.*`, where a box's top and bottom come from) is the 09-03 ship's (merge_class_head.py).
    So two training sets matter: v7+v8 as of the ship (git ef516123f, 09-02 23:21, the last v8 commit before 02:24 09-03) for WHERE the
    box sits, and distill25 (git 804d67618) for WHETHER a hollow class fires.  Boxes are compared pair by pair.
Q2  does Sean's upper box sit on the head's ink?  Two measures, read locally on the cell: (a) his box centre against the nearest staff
    step (staff lines estimated at the box's own x), (b) the head's ink top/bottom where the edge is not on a staff line.
Q4  pairs by source page, deduplicated across versions (v13-v21 re-cut v7-v12's cells), with the truth pages (984073 idx 2, 3) held out.
    PYTHONPATH=. python3 benchmarks/stacked-hollow-learning-curve-2026-12/step0.py OUT
"""
import sys, os, json, glob, subprocess, collections, hashlib, statistics as st
import numpy as np, cv2
MAIN = '/Users/seanjohnson/Desktop/ReEngrave'
UL = MAIN + '/data/user-labeled'; D25 = MAIN + '/data/user-labeled-distill25'
HOLLOW = (28, 30)          # noteheadHalfOnLine / InSpace (2.503's rule)
SHIP_V8_COMMIT = 'ef516123f'
HELD = {('imslp984073', 2), ('imslp984073', 3)}


def hfrac(key):
    return int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], 'big') / 2 ** 64


def split(vdir, stem, frac=0.15, seed='reengrave'):
    return 'val' if hfrac(f'{seed}:{vdir}:{stem}') < frac else 'train'


def manifest_map():
    """cell id (per version) -> (edition, page index, sys, staff, measure)"""
    out = {}
    for v in sorted(glob.glob(UL + '/v*')):
        try:
            m = json.load(open(v + '/metadata.json'))
        except Exception:
            continue
        man = (m.get('source') or {}).get('manifest')
        if not man or not os.path.exists(MAIN + '/' + man):
            continue
        d = json.load(open(MAIN + '/' + man)); cells = d if isinstance(d, list) else d.get('cells', d)
        if isinstance(cells, dict): cells = list(cells.values())
        for c in cells:
            if not isinstance(c, dict): continue
            pdf = os.path.basename(str(c.get('pdf', ''))).lower()
            import re
            mm = re.search(r'imslp(\d+)', pdf); ed = 'imslp' + mm.group(1) if mm else pdf[:40]
            out[(os.path.basename(v), c['cell_id'])] = (ed, int(c['page']), c['system_index'], c['staff_index'], c['measure_index'])
    return out


def read_boxes(text):
    bx = []
    for line in text.splitlines():
        p = line.split()
        if len(p) == 5 and int(p[0]) in HOLLOW:
            bx.append((int(p[0]),) + tuple(float(t) for t in p[1:]))
    return bx


def pairs_of(bx, W_, H_):
    B = [(c, (x - w / 2) * W_, (y - h / 2) * H_, (x + w / 2) * W_, (y + h / 2) * H_) for c, x, y, w, h in bx]
    pr = []
    for i in range(len(B)):
        for j in range(len(B)):
            if i == j: continue
            mw = ((B[i][3] - B[i][1]) + (B[j][3] - B[j][1])) / 2; mh = ((B[i][4] - B[i][2]) + (B[j][4] - B[j][2])) / 2
            cxi = (B[i][1] + B[i][3]) / 2; cxj = (B[j][1] + B[j][3]) / 2; cyi = (B[i][2] + B[i][4]) / 2; cyj = (B[j][2] + B[j][4]) / 2
            if abs(cxi - cxj) < 0.8 * mw and 0.7 <= (cyj - cyi) / mh <= 2.2:
                pr.append((i, j))
    return B, pr


def local_lines(gray, x0, x1):
    """five staff lines at the box's own columns (a strip 3 box-widths wide): best comb on the row profile."""
    W = gray.shape[1]; w = x1 - x0
    a = int(max(0, x0 - w)); b = int(min(W, x1 + w))
    ink = (gray[:, a:b] < 128).astype(np.float32); rows = ink.mean(1); H = len(rows)
    best = (-1, 0, 0)
    for sp in np.arange(8.0, 130.0, 0.25):
        lim = int(H - 4 * sp)
        if lim <= 0: continue
        idx = np.arange(lim)[:, None] + (np.arange(5) * sp)[None, :]
        sc = rows[np.clip(np.round(idx).astype(int), 0, H - 1)].sum(1)
        # a line must be a line: every one of the five rows dark over most of the strip
        mn = rows[np.clip(np.round(idx).astype(int), 0, H - 1)].min(1)
        sc = sc * (mn > 0.5)
        i = int(np.argmax(sc))
        if sc[i] > best[0]: best = (float(sc[i]), sp, i)
    sp, y0 = best[1], best[2]
    # refine each line to its own darkest row within +-sp/4
    ys = []
    for k in range(5):
        c = y0 + k * sp; lo = int(max(0, c - sp / 4)); hi = int(min(H, c + sp / 4 + 1))
        seg = rows[lo:hi]; r = np.where(seg >= seg.max() * 0.85)[0]
        ys.append(lo + float(r.mean()))
    return ys, rows


def ink_edges(gray, box, ys, sp):
    """the head's own ink, read on its central columns (box centre +-15% of its width): from inside the hollow, the first dark run above
    and below is the ring.  Its INNER ends bound the hollow (clean even where two heads touch); its outer top end is the head's top.
    A staff line through the hollow (a head ON a line: a line within 0.25 sp of the start row) is skipped.
    Returns (interior centre y, outer top y) as medians over the columns, or None."""
    x0, y0, x1, y1 = box; w = x1 - x0
    dark = gray < 150
    cy0 = (y0 + y1) / 2
    near_line = [y for y in ys if abs(y - cy0) < 0.25 * sp]
    cents, tops = [], []
    for x in range(int(x0 + 0.35 * w), int(x1 - 0.35 * w) + 1):
        if not (0 <= x < gray.shape[1]): continue
        col = dark[:, x]; H = len(col)
        r = int(round(cy0))
        # start on white inside the hollow: nearest white row within 0.25 sp
        cand = [rr for rr in range(int(r - 0.25 * sp), int(r + 0.25 * sp) + 1) if 0 <= rr < H and not col[rr]]
        if not cand: continue
        r = min(cand, key=lambda rr: abs(rr - r))
        def run(d):
            rr = r; lim = int(1.0 * sp)
            k = 0
            while k < lim:
                while 0 <= rr < H and not col[rr] and k < lim: rr += d; k += 1
                if not (0 <= rr < H) or k >= lim: return None
                a = rr
                while 0 <= rr < H and col[rr]: rr += d
                b = rr - d
                mid = (a + b) / 2
                if near_line and any(abs(mid - y) < 0.12 * sp for y in near_line) and abs(b - a) < 0.2 * sp:
                    continue      # the staff line through an on-line head's hollow
                return a, b       # a = inner end, b = outer end
            return None
        up = run(-1); dn = run(+1)
        if up is None or dn is None: continue
        cents.append((up[0] + dn[0]) / 2); tops.append(up[1])
    if len(cents) < 2: return None, None
    return float(np.median(cents)), float(np.median(tops))


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    mm = manifest_map()
    d25_train = set()
    for l in open(UL + '/_catalog_train.txt'):
        p = l.strip().split('/')
        if len(p) > 3: d25_train.add((p[-3], os.path.splitext(p[-1])[0]))
    rows = []; seen = {}
    for v in sorted(glob.glob(UL + '/v*'), key=lambda s: int(os.path.basename(s).split('-')[0][1:])):
        vn = os.path.basename(v)
        if vn.startswith(('v5-', 'v6-')): continue
        for lf in sorted(glob.glob(v + '/labels/*.txt')):
            cid = os.path.basename(lf)[:-4]
            imf = glob.glob(f'{v}/images/{cid}.*')
            if not imf: continue
            bx = read_boxes(open(lf).read())
            if len(bx) < 2: continue
            img = cv2.imread(imf[0], cv2.IMREAD_GRAYSCALE)
            if img is None: continue
            H_, W_ = img.shape
            B, pr = pairs_of(bx, W_, H_)
            if not pr: continue
            key = mm.get((vn, cid))
            for (i, j) in pr:
                up = B[i]; lw = B[j]
                ukey = (key, round((up[1] + up[3]) / 2 / 10), round((up[2] + up[4]) / 2 / 10)) if key else (vn, cid, i)
                r = dict(v=vn, cid=cid, img=imf[0], ed=key[0] if key else '?', page=key[1] if key else -1, cellkey=key, W=W_, H=H_,
                         up=up[1:], lw=lw[1:], up_cls=up[0], lw_cls=lw[0],
                         in_ship=vn.startswith(('v7-', 'v8-')) and split(vn, cid) == 'train',
                         in_ship_val=vn.startswith(('v7-', 'v8-')) and split(vn, cid) == 'val',
                         in_d25=(vn.split('-')[0] in ('v13', 'v14', 'v15', 'v16', 'v17', 'v18', 'v19', 'v20', 'v21', 'v22')) and split(vn, cid) == 'train',
                         in_d25_val=(vn.split('-')[0] in ('v13', 'v14', 'v15', 'v16', 'v17', 'v18', 'v19', 'v20', 'v21', 'v22')) and split(vn, cid) == 'val',
                         in_d25_list=(vn, cid) in d25_train)
                rows.append(r)
    # dedup: one physical pair (same page cell, same place) across versions
    phys = collections.OrderedDict()
    for r in rows:
        k = (r['cellkey'], round((r['up'][0] + r['up'][2]) / 2 / max(1, r['W']) * 50), round((r['up'][1] + r['up'][3]) / 2 / max(1, r['H']) * 50)) if r['cellkey'] else (r['v'], r['cid'], r['up'])
        phys.setdefault(k, []).append(r)
    L = []
    L.append('pair rows over all versions: %d; physical pairs (deduplicated by edition/page/system/staff/measure and place): %d' % (len(rows), len(phys)))
    # split check: our recomputed d25 split vs the on-disk _catalog_train.txt
    agree = sum(1 for r in rows if r['in_d25'] == r['in_d25_list'] and (r['in_d25'] or r['in_d25_val'])); tot = sum(1 for r in rows if r['in_d25'] or r['in_d25_val'])
    L.append('distill25 split recomputed from the hash agrees with _catalog_train.txt on %d of %d pair rows (control)' % (agree, tot))
    # Q4 by page
    bypage = collections.Counter(); byed = collections.Counter(); trained_any = collections.Counter()
    for k, rs in phys.items():
        r = rs[0]; held = (r['ed'], r['page']) in HELD
        bypage[(r['ed'], r['page'], 'HELD' if held else '')] += 1; byed[r['ed']] += 1
    L.append('\nQ4 physical pairs by edition: ' + ', '.join('%s %d' % kv for kv in byed.most_common()))
    L.append('by page (edition, 0-based page index):')
    for (ed, pg, h), n in sorted(bypage.items()):
        L.append('  %s p%d %s: %d' % (ed, pg, h, n))
    lit_eds = ('imslp984073', 'imslp575951')
    usable = [k for k, rs in phys.items() if (rs[0]['ed'], rs[0]['page']) not in HELD]
    L.append('usable (held-out pages removed): %d, of them Litolff (984073 + 575951) %d' % (len(usable), sum(1 for k in usable if phys[k][0]['ed'] in lit_eds)))
    held_rows = [phys[k][0] for k in phys if (phys[k][0]['ed'], phys[k][0]['page']) in HELD]
    for r in held_rows:
        L.append('  HELD-OUT pair in a label set: %s %s %s (ship-train %s, d25-train %s)' % (r['v'], r['cid'], r['cellkey'], any(x['in_ship'] for x in phys[next(k for k in phys if phys[k][0] is r)]), any(x['in_d25'] for x in phys[next(k for k in phys if phys[k][0] is r)])))
    # Q1: box at training time vs now
    L.append('\nQ1 box at training time vs now (upper box, pixels):')
    diffs_ship = []; diffs_d25 = []
    for k, rs in phys.items():
        for r in rs:
            rel = os.path.relpath(r['img'], MAIN).replace('/images/', '/labels/'); rel = os.path.splitext(rel)[0] + '.txt'
            if r['v'].startswith(('v7-', 'v8-')):
                try:
                    old = subprocess.run(['git', '-C', MAIN, 'show', SHIP_V8_COMMIT + ':' + rel], capture_output=True, text=True, check=True).stdout
                except subprocess.CalledProcessError:
                    old = None
                if old is not None:
                    ob = read_boxes(old); now = read_boxes(open(MAIN + '/' + rel).read())
                    diffs_ship.append((r['v'], r['cid'], sorted(ob) == sorted(now), len(ob), len(now)))
            if r['v'].split('-')[0] in ('v13', 'v14', 'v15', 'v16', 'v17', 'v18', 'v19', 'v20', 'v21', 'v22'):
                dl = D25 + '/' + r['v'] + '/labels/' + r['cid'] + '.txt'
                if os.path.exists(dl):
                    ob = read_boxes(open(dl).read()); now = read_boxes(open(MAIN + '/' + rel).read())
                    diffs_d25.append((r['v'], r['cid'], all(any(max(abs(a - b) for a, b in zip(n, o)) < 1e-5 for o in ob) for n in now)))
    L.append('  v7/v8 (the ship that owns box regression) at %s vs now: identical hollow boxes on %d of %d pair cells' % (SHIP_V8_COMMIT, sum(d[2] for d in diffs_ship), len(diffs_ship)))
    for d in diffs_ship:
        if not d[2]: L.append('    changed: %s %s (%d -> %d boxes)' % d[:2] + d[3:] if False else '    changed: %s %s %d->%d' % (d[0], d[1], d[3], d[4]))
    L.append('  distill25 copy (what d25e0 read) vs user-labeled now: every one of Sean hollow boxes present unchanged on %d of %d pair cells' % (sum(d[2] for d in diffs_d25), len(diffs_d25)))
    # Q2: Sean's upper box vs the staff step and the head ink
    L.append('\nQ2 Sean\'s boxes against the staff step and the head\'s ink (staff spaces; + = box lower than the ink/step):')
    meas = []
    for k, rs in phys.items():
        r = rs[0]
        g = cv2.imread(r['img'], cv2.IMREAD_GRAYSCALE)
        for role, box in (('UPPER', r['up']), ('LOWER', r['lw'])):
            ys, _ = local_lines(g, box[0], box[2]); sp = (ys[4] - ys[0]) / 4
            if not (6 < sp < 140): continue
            cy = (box[1] + box[3]) / 2
            # nearest half-step position on the local lines (allow ledger positions above/below by extrapolation)
            steps = [ys[0] + h * sp / 2 for h in range(-12, 21)]
            ns = min(steps, key=lambda s: abs(s - cy))
            ic, it = ink_edges(g, box, ys, sp)
            meas.append(dict(role=role, v=r['v'], cid=r['cid'], ed=r['ed'], page=r['page'], sp=sp, boxh=(box[3] - box[1]) / sp,
                             cen_step=(cy - ns) / sp, cen_ink=None if ic is None else (cy - ic) / sp, top_ink=None if it is None else (box[1] - it) / sp,
                             ink_step=None if ic is None else (ic - min(steps, key=lambda s_: abs(s_ - ic))) / sp, held=(r['ed'], r['page']) in HELD,
                             trained=any(x['in_ship'] for x in rs), trained_d25=any(x['in_d25'] for x in rs)))
    def summ(sel, lab):
        if not sel: return
        cs = [m['cen_step'] for m in sel]
        ci = [m['cen_ink'] for m in sel if m['cen_ink'] is not None]
        tt = [m['top_ink'] for m in sel if m['top_ink'] is not None]
        bh = [m['boxh'] for m in sel]
        L.append('  %-30s n=%3d | box centre - step med %+.2f IQR %+.2f..%+.2f (|x|>0.15: %d) | box centre - ink hollow centre n=%d med %s IQR %s (|x|>0.15: %d) | box top - ink top med %s | box h/sp %.2f' % (
            lab, len(sel), st.median(cs), np.percentile(cs, 25), np.percentile(cs, 75), sum(abs(c) > 0.15 for c in cs),
            len(ci), '%+.2f' % st.median(ci) if ci else '-', ('%+.2f..%+.2f' % (np.percentile(ci, 25), np.percentile(ci, 75))) if ci else '-', sum(abs(c) > 0.15 for c in ci),
            '%+.2f' % st.median(tt) if tt else '-', st.median(bh)))
    for role in ('UPPER', 'LOWER'):
        summ([m for m in meas if m['role'] == role], role + ' all')
        summ([m for m in meas if m['role'] == role and m['trained']], role + ' in ship train (v7/v8)')
        summ([m for m in meas if m['role'] == role and m['trained_d25']], role + ' in distill25 train')
        summ([m for m in meas if m['role'] == role and m['ed'] in lit_eds], role + ' Litolff')
    json.dump(meas, open(out + '/step0_box_vs_ink.json', 'w'), indent=0)
    # the pair list for training (one row per physical pair, first version seen + all versions)
    plist = []
    for k, rs in phys.items():
        r = rs[0]
        plist.append(dict(ed=r['ed'], page=r['page'], cellkey=r['cellkey'], held=(r['ed'], r['page']) in HELD,
                          versions=[(x['v'], x['cid']) for x in rs], img=r['img'], up=r['up'], lw=r['lw'],
                          ship_train=any(x['in_ship'] for x in rs), d25_train=any(x['in_d25'] for x in rs)))
    json.dump(plist, open(out + '/pairs.json', 'w'), indent=0)
    open(out + '/step0.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


main()
