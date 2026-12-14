"""2.504 test A+B: Sean's 77 narrow hollow chords (Litolff p2+p3, truth in truth77_from_2497.tsv + truth.py) on the cell images (master cell map = what STAGED hands the detector;
2.503 proved cut equals inference).  Detector only, CPU, conf 0.25, imgsz_for_cell, hollow-class boxes only (noteheadHalf*/noteheadWhole*).
Detectors: PROD = hollow-graft-shift09-2026-09-04; FT = REVERSE-withv24-armB (the October raw fine-tune's hollow heads, production class rows; = raw fine-tune to the box on hollow);
FTC = REVERSE-control-armA (no v24).  Litolff p2/p3 cells are in no training list of any of them (checked: Litolff cells in v24 are page 13 only).
Head position: from Sean's pitch on the cell's own staff lines (clef from the 2.497 row); the column x from the hollow boxes of the three detectors together (ours).
"""
import sys, os, json, csv, types, statistics as st, collections
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
import truth as TR
ROOT = '/Users/seanjohnson/Desktop/ReEngrave'
WT = {'PROD': ROOT + '/omr-weights/deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt',
      'FT': ROOT + '/omr-weights/candidates/hollow4-2.4b-REVERSE-withv24-armB-2026-10-13.pt',
      'FTC': ROOT + '/omr-weights/candidates/hollow4-2.4b-REVERSE-control-armA-2026-10-13.pt'}
LET = {'C': 0, 'D': 1, 'E': 2, 'F': 3, 'G': 4, 'A': 5, 'B': 6}
CLEFS = {'G': ('E', 4), 'F': ('G', 2), 'alto': ('F', 3), 'tenor': ('D', 3)}
def dia(l, o): return o * 7 + LET[l]
def tparse(p):
    import re
    m = re.match(r'([A-G])([#bn]*)(-?\d+)$', p); return m.group(1), int(m.group(3))
def hollow(n): return n.startswith('noteheadHalf') or n.startswith('noteheadWhole')

def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    from tools.omr.yolo_detector import YoloDetector
    from tools.omr.staged import cell_map
    import glob
    pdf = glob.glob(ROOT + '/library/editions/*/*/*imslp984073.pdf')[0]
    trows = list(csv.DictReader(open(os.path.join(os.path.dirname(__file__), 'truth77_from_2497.tsv')), delimiter='\t'))
    chords = []; bars_all = {}
    for page in (2, 3):
        for b in TR.load(page): bars_all[(page, b['system'], b['staff'], b['bar'])] = b
        # same order as truth77.py: chords_of
        for b in TR.load(page):
            for k, c in enumerate([c for c in b['chords'] if c['narrow']]): chords.append((page, b, c, k))
    assert len(chords) == len(trows) == 77, (len(chords), len(trows))
    prep = {p: cell_map.load_prepared(pdf, [p], dpi=600, root=cell_map.ROOT_DEFAULT)[0] for p in (2, 3)}
    dets = {k: YoloDetector(w, device='cpu') for k, w in WT.items()}
    cache = {}
    def run(page, cell, kname):
        key = (page, cell.system_index, cell.staff_index, cell.measure_index, kname)
        if key not in cache:
            ds = dets[kname].detect(cell, conf_threshold=0.25)
            cache[key] = [((d.x_canonical, d.y_canonical, d.x_canonical + d.width_canonical, d.y_canonical + d.height_canonical), d.smufl_name, float(d.confidence)) for d in ds if hollow(d.smufl_name)]
        return cache[key]
    rows = []; danger = []; seen_cells = set(); heads_cell = collections.defaultdict(list)
    for (page, b, c, rank), tr in zip(chords, trows):
        assert tr['bar'] == str(b['bar']) and tr['page'] == str(page), (tr['bar'], b['bar'])
        pws, cells = prep[page]
        first = min(x.staff_index for x in cells if x.system_index == b['system'])   # truth staff is within the system, the cell map's is page-wide
        cell = [x for x in cells if x.system_index == b['system'] and x.staff_index == first + b['staff'] and x.measure_index == b['cell']]
        if not cell:
            rows.append(dict(page=page, bar=b['bar'], inst=b['name'], printed=' '.join(c['pitches']), note='no cell')); continue
        cell = cell[0]; ys = list(cell.staff_line_ys_canonical); sp = (ys[4] - ys[0]) / 4
        clef = tr['clef_on']; bl, bo = CLEFS.get(clef, CLEFS['G']); base = dia(bl, bo)
        hy = sorted(ys[4] - (dia(*tparse(p)) - base) * sp / 2 for p in c['pitches'])
        D = {k: run(page, cell, k) for k in WT}
        # column: boxes of any detector near a head row, clustered by x
        cols = collections.defaultdict(set)
        for k in WT:
            for (bb, nm, cf) in D[k]:
                cx = (bb[0] + bb[2]) / 2; cy = (bb[1] + bb[3]) / 2
                for i, y in enumerate(hy):
                    if abs(cy - y) <= 0.6 * sp: cols[round(cx / (0.9 * sp))].add((i, round(cx)))
        sc = sorted(((len({i for i, _ in v}), k) for k, v in cols.items()), reverse=True)
        row = dict(page=page, system=b['system'], staff=b['staff'], bar=b['bar'], inst=b['name'], printed=' '.join(c['pitches']), interval=tr['interval'], clef=clef,
                   night_on=tr['result_on'], night_kind=tr['wrong_kind_on'], sp=round(sp, 1), nheads=len(hy))
        if not sc:
            colx = None
        else:
            top = sorted(k for n, k in sc if n == sc[0][0]); k = top[min(rank, len(top) - 1)]
            colx = float(np.mean([x for _, x in cols[k]]))
        row['colx'] = None if colx is None else round(colx)
        for k in WT:
            if colx is None:
                row.update({k + '_boxed': 0, k + '_up_cen': '', k + '_up_top': '', k + '_up_bot': ''}); continue
            near = [bb for (bb, nm, cf) in D[k] if abs((bb[0] + bb[2]) / 2 - colx) <= 0.9 * sp]
            used = set(); got = []
            for i, y in enumerate(hy):
                cand = [(abs((bb[1] + bb[3]) / 2 - y), j) for j, bb in enumerate(near) if j not in used and bb[1] - 0.15 * sp <= y <= bb[3] + 0.15 * sp and (bb[3] - bb[1]) < 1.5 * sp]
                if cand:
                    j = min(cand)[1]; used.add(j); got.append(near[j])
                else: got.append(None)
            row[k + '_boxed'] = int(all(g is not None for g in got))
            u = got[0]
            if u is not None:
                row[k + '_up_cen'] = round(((u[1] + u[3]) / 2 - hy[0]) / sp, 2); row[k + '_up_top'] = round((u[1] - (hy[0] - 0.5 * sp)) / sp, 2); row[k + '_up_bot'] = round((u[3] - (hy[0] + 0.5 * sp)) / sp, 2)
            else:
                row[k + '_up_cen'] = row[k + '_up_top'] = row[k + '_up_bot'] = ''
            row[k + '_nboxes_in_col'] = len(near)
        row['_D'] = D; row['_hy'] = hy; row['_cell'] = cell
        rows.append(row)
        key = (page, b['system'], b['staff'], b['cell'])
        if key not in seen_cells:
            seen_cells.add(key)
            hs = []
            for ev in TR.load(page):
                if (ev['system'], ev['staff'], ev['cell']) == (b['system'], b['staff'], b['cell']):
                    for tok in str(ev['raw']).split():
                        import re
                        m = re.match(r'(.+?)/(\d+)', tok)
                        if m and int(m.group(2)) <= 2 and not m.group(1).startswith('r'):
                            for p in m.group(1).split('+'):
                                if re.match(r'[A-G][#bn]*-?\d+$', p): hs.append(ys[4] - (dia(*tparse(p)) - base) * sp / 2)
            heads_cell[key] = (hs, cell, ys, sp)
            for k in WT:
                for (bb, nm, cf) in D[k]:
                    cy = (bb[1] + bb[3]) / 2
                    if not any(abs(cy - y) <= 0.6 * sp for y in hs):
                        danger.append(dict(det=k, page=page, system=b['system'], staff=b['staff'], cell=b['cell'], cls=nm, conf=round(cf, 2), box=bb, cell_obj=cell, sp=sp))
    # tables
    cols = ['page', 'system', 'staff', 'bar', 'inst', 'printed', 'interval', 'clef', 'night_on', 'night_kind', 'sp', 'nheads', 'colx'] + [k + s for k in WT for s in ('_boxed', '_up_cen', '_up_top', '_up_bot')]
    with open(out + '/chords77.tsv', 'w') as f:
        f.write('\t'.join(cols) + '\n')
        for r in rows: f.write('\t'.join(str(r.get(c, '')) for c in cols) + '\n')
    R = [r for r in rows if '_D' in r]
    L = ['chords with a cell and a column: %d of %d' % (len([r for r in R if r['colx'] is not None]), len(rows))]
    for k in WT:
        L.append('%s both(all) heads boxed: %d of %d' % (k, sum(r.get(k + '_boxed', 0) for r in R), len(rows)))
    for k in WT:
        v = [r[k + '_up_cen'] for r in R if r.get(k + '_up_cen') not in ('', None)]
        if v: L.append('%s upper box centre minus head centre (sp): n=%d median %+.2f IQR %+.2f..%+.2f' % (k, len(v), st.median(v), np.percentile(v, 25), np.percentile(v, 75)))
    prod_miss = [r for r in R if not r['PROD_boxed']]
    for k in ('FT', 'FTC'):
        L.append('%s completes %d of PROD\'s %d incomplete chords' % (k, sum(r[k + '_boxed'] for r in prod_miss), len(prod_miss)))
        lost = [r for r in R if r['PROD_boxed'] and not r[k + '_boxed']]
        L.append('%s loses %d chords PROD boxed both' % (k, len(lost)))
        a = [r for r in R if r['PROD_boxed'] and r[k + '_boxed'] and r['PROD_up_cen'] != '' and r[k + '_up_cen'] != '']
        if a: L.append('%s vs PROD upper centre on chords both box (n=%d): PROD median %+.2f, %s median %+.2f' % (k, len(a), st.median(r['PROD_up_cen'] for r in a), k, st.median(r[k + '_up_cen'] for r in a)))
    # night record cross-tab
    for res in ('RIGHT', 'WRONG'):
        sub = [r for r in R if r['night_on'] == res]
        L.append('night(ON) %s n=%d: PROD both %d, FT both %d, FTC both %d' % (res, len(sub), sum(r['PROD_boxed'] for r in sub), sum(r['FT_boxed'] for r in sub), sum(r['FTC_boxed'] for r in sub)))
    dc = collections.Counter((d['det']) for d in danger); L.append('B: hollow-class boxes with no hollow-note row of Sean in that cell (all cells with a chord): ' + str(dict(dc)) + ' over %d cells' % len(heads_cell))
    open(out + '/summary.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    # sheets
    def tile(r, dets_, cols_):
        cell = r['_cell']; img = np.ascontiguousarray(cell.image[:, :, ::-1]) if cell.image.ndim == 3 else cv2.cvtColor(cell.image, cv2.COLOR_GRAY2BGR)
        sp = r['sp']; cx = r['colx']; y0 = int(max(0, min(r['_hy']) - 3 * sp)); y1 = int(min(img.shape[0], max(r['_hy']) + 3 * sp)); x0 = int(max(0, cx - 3.5 * sp)); x1 = int(min(img.shape[1], cx + 3.5 * sp))
        z = 4; c = cv2.resize(img[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
        for k, col in zip(dets_, cols_):
            for (bb, nm, cf) in r['_D'][k]:
                if abs((bb[0] + bb[2]) / 2 - cx) <= 1.5 * sp and bb[3] > y0 and bb[1] < y1:
                    cv2.rectangle(c, (int((bb[0] - x0) * z) + (2 if col[0] else 0), int((bb[1] - y0) * z)), (int((bb[2] - x0) * z), int((bb[3] - y0) * z)), col, 2)
        for y in r['_hy']:
            cv2.line(c, (0, int((y - y0) * z)), (8, int((y - y0) * z)), (0, 160, 0), 2)
        cv2.putText(c, '%s p%d b%s PROD %s FT %s' % (r['inst'][:6], r['page'], r['bar'], 'both' if r['PROD_boxed'] else 'MISS', 'both' if r['FT_boxed'] else 'MISS'), (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (160, 0, 0), 2)
        return c
    def grid(tiles, path, ncol=4):
        w = max(t.shape[1] for t in tiles); h = max(t.shape[0] for t in tiles)
        pad = [cv2.copyMakeBorder(t, 0, h - t.shape[0], 0, w - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for t in tiles]
        while len(pad) % ncol: pad.append(np.full_like(pad[0], 255))
        g = np.vstack([np.hstack(pad[i:i + ncol]) for i in range(0, len(pad), ncol)])
        if g.shape[1] > 4000: g = cv2.resize(g, None, fx=4000 / g.shape[1], fy=4000 / g.shape[1], interpolation=cv2.INTER_AREA)
        cv2.imwrite(path, g)
    fixed = [r for r in R if not r['PROD_boxed'] and r['FT_boxed']]; broke = [r for r in R if r['PROD_boxed'] and not r['FT_boxed']]; both = [r for r in R if r['PROD_boxed'] and r['FT_boxed']]
    both.sort(key=lambda r: abs(r['PROD_up_cen'] if r['PROD_up_cen'] != '' else 0), reverse=True)
    pick = fixed[:3] + broke[:2] + both[:8 - len(fixed[:3]) - len(broke[:2])]
    OUT2 = '/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-13/2504-sheets'; os.makedirs(OUT2, exist_ok=True)
    grid([tile(r, ['PROD', 'FT'], [(0, 0, 255), (255, 0, 0)]) for r in pick[:8]], OUT2 + '/chords_prod_red_ft_blue_8.png')
    # danger sheet: FT-only hollow boxes off a hollow row
    dang = [d for d in danger if d['det'] == 'FT']
    import random; random.Random(5).shuffle(dang); tiles = []
    for d in dang[:8]:
        cell = d['cell_obj']; img = np.ascontiguousarray(cell.image[:, :, ::-1]); sp = d['sp']; bb = d['box']
        cx = (bb[0] + bb[2]) / 2; cy = (bb[1] + bb[3]) / 2
        x0 = int(max(0, cx - 3.5 * sp)); x1 = int(min(img.shape[1], cx + 3.5 * sp)); y0 = int(max(0, cy - 3 * sp)); y1 = int(min(img.shape[0], cy + 3 * sp))
        z = 4; c = cv2.resize(img[y0:y1, x0:x1], None, fx=z, fy=z, interpolation=cv2.INTER_NEAREST)
        cv2.rectangle(c, (int((bb[0] - x0) * z), int((bb[1] - y0) * z)), (int((bb[2] - x0) * z), int((bb[3] - y0) * z)), (255, 0, 0), 2)
        cv2.putText(c, 'FT %s %.2f' % (d['cls'][8:], d['conf']), (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (160, 0, 0), 2); tiles.append(c)
    if tiles: grid(tiles, OUT2 + '/fine_tune_hollow_boxes_off_a_hollow_row_8.png')
    json.dump([{k: v for k, v in d.items() if k != 'cell_obj'} for d in danger], open(out + '/danger.json', 'w'))
main()
