"""2.509: the 2.504 harness (lane-2.503 two_detectors.py, copied) generalised to N weights given on the command line, PROD first.
    PYTHONPATH=. python3 score_curve.py OUT PROD=<prod.pt> third-s0=<...revB.pt> ...
Each candidate is scored as a hollow-head SPECIALIST (only its hollow-class boxes are read, as the harness always did).
The column x is now taken from PROD's boxes plus the candidate's own (per candidate), not from all detectors pooled -- so adding arms does not
move another arm's score.  Original docstring:
2.504 test A+B: Sean's 77 narrow hollow chords (Litolff p2+p3, truth in truth77_from_2497.tsv + truth.py) on the cell images (master cell map = what STAGED hands the detector;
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
WT = dict(a.split('=', 1) for a in sys.argv[2:])
assert list(WT)[0] == 'PROD' 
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
            cache[key] = [((d.x_canonical, d.y_canonical, d.x_canonical + d.width_canonical, d.y_canonical + d.height_canonical), d.smufl_name, float(d.confidence)) for d in ds if d.smufl_name.startswith('notehead')]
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
        DA = {k: run(page, cell, k) for k in WT}
        D = {k: [x for x in DA[k] if hollow(x[1])] for k in WT}
        row = dict(page=page, system=b['system'], staff=b['staff'], bar=b['bar'], inst=b['name'], printed=' '.join(c['pitches']), interval=tr['interval'], clef=clef,
                   night_on=tr['result_on'], night_kind=tr['wrong_kind_on'], sp=round(sp, 1), nheads=len(hy))
        def column(ks):
            # column: boxes of the named detectors near a head row, clustered by x (2.504's rule)
            cols = collections.defaultdict(set)
            for k in ks:
                for (bb, nm, cf) in D[k]:
                    cx = (bb[0] + bb[2]) / 2; cy = (bb[1] + bb[3]) / 2
                    for i, y in enumerate(hy):
                        if abs(cy - y) <= 0.6 * sp: cols[round(cx / (0.9 * sp))].add((i, round(cx)))
            sc = sorted(((len({i for i, _ in v}), k) for k, v in cols.items()), reverse=True)
            if not sc: return None
            top = sorted(k for n, k in sc if n == sc[0][0]); k = top[min(rank, len(top) - 1)]
            return float(np.mean([x for _, x in cols[k]]))
        for k in WT:
            colx = column(['PROD'] if k == 'PROD' else ['PROD', k])
            row[k + '_colx'] = colx
            if k == 'PROD': row['colx'] = None if colx is None else round(colx)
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
            lw = got[-1]; row[k + '_lo_cen'] = round(((lw[1] + lw[3]) / 2 - hy[-1]) / sp, 2) if lw is not None else ''
            nearA = [bb for (bb, nm, cf) in DA[k] if abs((bb[0] + bb[2]) / 2 - colx) <= 0.9 * sp]
            usedA = set(); gotA = []
            for i, y in enumerate(hy):
                cand = [(abs((bb[1] + bb[3]) / 2 - y), j) for j, bb in enumerate(nearA) if j not in usedA and bb[1] - 0.15 * sp <= y <= bb[3] + 0.15 * sp and (bb[3] - bb[1]) < 1.5 * sp]
                if cand:
                    j = min(cand)[1]; usedA.add(j); gotA.append(nearA[j])
                else: gotA.append(None)
            row[k + '_anyboxed'] = int(all(g is not None for g in gotA))
            row[k + '_any_up'] = round(((gotA[0][1] + gotA[0][3]) / 2 - hy[0]) / sp, 2) if gotA[0] is not None else ''
            row[k + '_any_lo'] = round(((gotA[-1][1] + gotA[-1][3]) / 2 - hy[-1]) / sp, 2) if gotA[-1] is not None else ''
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
    for k in WT:
        for fld in ('_lo_cen', '_any_up', '_any_lo'):
            v = [r[k + fld] for r in R if r.get(k + fld) not in ('', None)]
            if v: L.append('%s %s median %+.2f n=%d' % (k, fld, st.median(v), len(v)))
        L.append('%s any-head-class both boxed: %d of %d' % (k, sum(r.get(k + '_anyboxed', 0) for r in R), len(rows)))
    prod_miss = [r for r in R if not r['PROD_boxed']]
    res = {}
    for k in WT:
        both_ = sum(r.get(k + '_boxed', 0) for r in R)
        comp = sum(r[k + '_boxed'] for r in prod_miss); lost = sum(1 for r in R if r['PROD_boxed'] and not r[k + '_boxed'])
        v = [r[k + '_up_cen'] for r in R if r.get(k + '_up_cen') not in ('', None)]
        a_ = [r for r in R if r['PROD_boxed'] and r[k + '_boxed'] and r['PROD_up_cen'] != '' and r[k + '_up_cen'] != '']
        res[k] = dict(both=both_, completes=comp, loses=lost, up_cen_med=st.median(v) if v else None, up_cen_n=len(v),
                      up_cen_med_common=st.median(r[k + '_up_cen'] for r in a_) if a_ else None, prod_up_cen_med_common=st.median(r['PROD_up_cen'] for r in a_) if a_ else None,
                      n_common=len(a_), off_row=sum(1 for d in danger if d['det'] == k))
        L.append('%-16s both %2d of %d | completes %2d of %d | loses %2d | upper centre med %s (n %d) | on chords both box (n %d): %s vs PROD %s | off-row hollow boxes %d' % (
            k, both_, len(rows), comp, len(prod_miss), lost, '%+.2f' % res[k]['up_cen_med'] if v else '-', len(v), len(a_),
            '%+.2f' % res[k]['up_cen_med_common'] if a_ else '-', '%+.2f' % res[k]['prod_up_cen_med_common'] if a_ else '-', res[k]['off_row']))
    open(out + '/summary.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))
    json.dump(res, open(out + '/summary.json', 'w'), indent=1)
    import pickle
    pickle.dump([{k: v for k, v in r.items() if k != '_cell'} | {'_cell_key': (r['page'], r['_cell'].system_index, r['_cell'].staff_index, r['_cell'].measure_index)} for r in R], open(out + '/rows.pkl', 'wb'))
main()
