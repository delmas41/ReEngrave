"""2.510 proof 1 -- the cut box against Sean's hand boxes (data/user-labeled; hollow boxes are his, black boxes are model boxes he
audited, so they are reported apart and never called hand).

 A. ON THE TRUTH PAGE: his Brahms cells `brahms1-p2-*` (v18, imslp317803 page index 1 = the truth page Brahms p1) are placed on the
    600-dpi page by template match (scale from the staff spacing); every hand box is paired with the truth cut it overlaps (IoU>=0.3)
    and the four edges compared in staff spaces.
 B. ON HIS CELLS, seeded by his box: Litolff 1870 (v14 beet5hr, another scan of the same edition) and Brahms cells -- the cutter is
    told only his box's centre x and the step nearest its centre, then cuts; edges compared.  Shows how he draws, not where.
 C. Stacked hollow pairs in his boxes: how he draws the shared rim (overlap of upper bottom and lower top, sp).
    python3 vs_hand.py ROWS_PKL OUT
"""
import sys, json, glob, os, pickle, pathlib, collections, statistics as st
import numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cutter as C, cut_truth as CT

MAIN = '/Users/seanjohnson/Desktop/ReEngrave'
UL = MAIN + '/data/user-labeled'
CELLJ = {'brahms': MAIN + '/benchmarks/omr-queue-arcs-2026-09/cells.json',
         'litolff': MAIN + '/benchmarks/omr-labeling-survey-2026-09/phase3-merged/litolff/litolff-cells.json'}
VER = {'brahms': 'v18-2026-09-03-complete-breitkopf', 'litolff': 'v14-2026-09-03-complete-litolff'}
HEAD = {24: ('black', 'line'), 26: ('black', 'space'), 28: ('hollow', 'line'), 30: ('hollow', 'space'), 32: ('whole', 'line'), 34: ('whole', 'space')}


def cells(plate, prefix):
    meta = {c['cell_id']: c for c in json.load(open(CELLJ[plate]))}
    out = []
    for lf in sorted(glob.glob('%s/%s/labels/%s*.txt' % (UL, VER[plate], prefix))):
        cid = os.path.basename(lf)[:-4]
        if cid not in meta:
            continue
        img = cv2.imread('%s/%s/images/%s.png' % (UL, VER[plate], cid), cv2.IMREAD_GRAYSCALE)
        H, W = img.shape
        bx = []
        for line in open(lf):
            p = line.split()
            if len(p) == 5 and int(p[0]) in HEAD:
                c, x, y, w, h = int(p[0]), *map(float, p[1:])
                bx.append((c, [(x - w / 2) * W, (y - h / 2) * H, (x + w / 2) * W, (y + h / 2) * H]))
        out.append(dict(cid=cid, meta=meta[cid], img=img, ink=img < 128, boxes=bx))
    return out


def mates_of(boxes, i, L0, sp):
    c, b = boxes[i]
    cx = (b[0] + b[2]) / 2; pos = round(((b[1] + b[3]) / 2 - L0) / (sp / 2))
    out = []
    for j, (c2, b2) in enumerate(boxes):
        if j == i: continue
        if abs((b2[0] + b2[2]) / 2 - cx) < 1.6 * sp:
            out.append(round(((b2[1] + b2[3]) / 2 - L0) / (sp / 2)) - pos)
    return pos, out


def edges(cut, hand, sp):
    return [(cut[k] - hand[k]) / sp for k in (1, 3, 0, 2)]   # top, bottom, left, right; + = cut lower / further right


def part_b(plate, prefix):
    res = []
    for cl in cells(plate, prefix):
        L = cl['meta']['staff_line_ys_canonical']; sp = (L[4] - L[0]) / 4.0
        t = max(2.0, 0.12 * sp)
        # sizing from his own boxes in this plate is circular; size from a first unchecked cut of every head in the cell set
        for i, (c, b) in enumerate(cl['boxes']):
            kind = HEAD[c][0]
            pos, mates = mates_of(cl['boxes'], i, L[0], sp)
            cx = (b[0] + b[2]) / 2
            LL = C.local_lines(cl['ink'], cx, L, sp, (b[0], b[2]))
            spl = (LL[4] - LL[0]) / 4.0
            yt = LL[0] + pos * spl / 2
            res.append(dict(cid=cl['cid'], kind=kind, c=c, hand=b, pos=pos, mates=mates, cx=cx, yt=yt, LL=LL, sp=spl, t=t, ink=cl['ink']))
    # plate size per kind from an unchecked pass, then the checked pass
    sz = collections.defaultdict(list)
    for r in res:
        cu = C.cut_head(r['ink'], r['cx'], r['yt'], r['sp'], r['LL'], r['t'], r['kind'] != 'black', r['mates'], size=None)
        if cu.get('ok') and not any(abs(d) <= 3 for d in r['mates']):
            b = cu['box']; sz[r['kind']].append(((b[2] - b[0]) / r['sp'], (b[3] - b[1]) / r['sp']))
    med = {k: (st.median(x for x, _ in v), st.median(y for _, y in v)) for k, v in sz.items()}
    for r in res:
        m = med.get(r['kind']) or med.get('hollow')
        cu = C.cut_head(r['ink'], r['cx'], r['yt'], r['sp'], r['LL'], r['t'], r['kind'] != 'black', r['mates'],
                        size=(m[0] * r['sp'], m[1] * r['sp']))
        r['cut'] = cu
        r['d'] = edges(cu['box'], r['hand'], r['sp']) if cu.get('ok') else None
        r['stack'] = 'upper' if any(d in (1, 2) for d in r['mates']) else 'lower' if any(d in (-1, -2) for d in r['mates']) else 'single'
        r.pop('ink')
    return res


def summarise(res, label):
    lines = []
    g = collections.defaultdict(list)
    for r in res:
        g[(r['kind'], r['stack'])].append(r)
    for k, rs in sorted(g.items()):
        d = [r['d'] for r in rs if r['d']]
        if not d:
            lines.append('%s %s/%s n=%d cut=0' % (label, *k, len(rs))); continue
        a = np.array(d)
        cen = (a[:, 0] + a[:, 1]) / 2
        lines.append('%s %-6s %-6s n=%3d cut=%3d | median cut-hand sp: top %+.2f bottom %+.2f left %+.2f right %+.2f centre %+.2f | '
                     '|centre|<=0.1: %d/%d, every edge within 0.15: %d/%d' % (label, k[0], k[1], len(rs), len(d), *np.median(a, axis=0), np.median(cen),
                     int((abs(cen) <= 0.1).sum()), len(d), int((abs(a) <= 0.15).all(axis=1).sum()), len(d)))
    return lines


def shared_rim(plate, prefix):
    """his stacked hollow pairs: upper box bottom minus lower box top, sp (+ = his boxes overlap on the rim)"""
    out = []
    for cl in cells(plate, prefix):
        L = cl['meta']['staff_line_ys_canonical']; sp = (L[4] - L[0]) / 4.0
        hb = [b for c, b in cl['boxes'] if HEAD[c][0] == 'hollow']
        for i, a in enumerate(hb):
            for b in hb:
                if b is a: continue
                if abs((a[0] + a[2]) / 2 - (b[0] + b[2]) / 2) < 0.6 * sp and 0.7 * sp <= (b[1] + b[3]) / 2 - (a[1] + a[3]) / 2 <= 1.3 * sp:
                    out.append(dict(cid=cl['cid'], overlap=(a[3] - b[1]) / sp, h_up=(a[3] - a[1]) / sp, h_lo=(b[3] - b[1]) / sp))
    return out


def part_a(rows):
    """his Brahms p1 cells placed on the page; hand box vs truth cut"""
    ink, rgb = CT.raster('brahms', 1)
    gray = (~ink).astype(np.uint8) * 255
    cut = [r for r in rows if r['plate'] == 'brahms' and r.get('cut') and r['cut'].get('ok') and not r['why']]
    out = []
    import gzip
    cm = json.load(gzip.open(str(CT.CM['brahms']) % 1))
    for cl in cells('brahms', 'brahms1-p2-'):
        m = cl['meta']
        L = m['staff_line_ys_canonical']; spc = (L[4] - L[0]) / 4.0
        sts = [s for s in cm['staves'] if s['system_index'] == m['system_index']]
        sts = sorted(sts, key=lambda s: s['staff_index'])
        if m['staff_index'] >= len(sts):
            continue
        s = sts[m['staff_index']]
        spp = (s['line_ys'][4] - s['line_ys'][0]) / 4.0
        k = spp / spc
        small = cv2.resize(cl['img'], (int(cl['img'].shape[1] * k), int(cl['img'].shape[0] * k)), interpolation=cv2.INTER_AREA)
        ty = int(s['line_ys'][0] - L[0] * k)
        y0, y1 = max(0, ty - int(2 * spp)), min(gray.shape[0], ty + small.shape[0] + int(2 * spp))
        strip = gray[y0:y1]
        if strip.shape[0] < small.shape[0] or strip.shape[1] < small.shape[1]:
            continue
        mt = cv2.matchTemplate(strip, small, cv2.TM_CCOEFF_NORMED)
        _, score, _, loc = cv2.minMaxLoc(mt)
        if score < 0.6:
            out.append(dict(cid=cl['cid'], placed=False, score=score)); continue
        ox, oy = loc[0], loc[1] + y0
        for c, b in cl['boxes']:
            pb = [ox + b[0] * k, oy + b[1] * k, ox + b[2] * k, oy + b[3] * k]
            best, bi = None, 0
            for r in cut:
                cb = r['cut']['box']
                ix = max(0, min(pb[2], cb[2]) - max(pb[0], cb[0])); iy = max(0, min(pb[3], cb[3]) - max(pb[1], cb[1]))
                I = ix * iy; U = (pb[2] - pb[0]) * (pb[3] - pb[1]) + (cb[2] - cb[0]) * (cb[3] - cb[1]) - I
                if U > 0 and I / U > bi:
                    best, bi = r, I / U
            out.append(dict(cid=cl['cid'], placed=True, score=score, kind=HEAD[c][0], hand=pb, iou=bi,
                            d=edges(best['r' if False else 'cut']['box'], pb, best['spl']) if best is not None and bi >= 0.3 else None,
                            truth=(best['h']['name'], best['staff_name'], best['bar']) if best is not None and bi >= 0.3 else None))
    return out


if __name__ == '__main__':
    rows = pickle.load(open(sys.argv[1], 'rb')); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
    rep = []
    A = part_a(rows)
    pl = [a for a in A if a.get('placed')]
    rep.append('A. Brahms p1 (truth page): %d of his cells, %d placed on the page (template score >= 0.6), %d hand head boxes on them' %
               (len(set(a['cid'] for a in A)), len(set(a['cid'] for a in pl)), len(pl)))
    for kind in ('hollow', 'black'):
        d = [a['d'] for a in pl if a['kind'] == kind and a['d']]
        n = len([a for a in pl if a['kind'] == kind])
        if d:
            arr = np.array(d); cen = (arr[:, 0] + arr[:, 1]) / 2
            rep.append('   %s (%s): %d boxes, %d paired with a truth cut | median cut-his sp: top %+.2f bottom %+.2f left %+.2f right %+.2f | '
                       'centre %+.2f, |centre|<=0.1 %d/%d' % (kind, 'his hand' if kind == 'hollow' else 'audited model box', n, len(d),
                       *np.median(arr, axis=0), np.median(cen), int((abs(cen) <= 0.1).sum()), len(d)))
        else:
            rep.append('   %s: %d boxes, none paired' % (kind, n))
    B = part_b('litolff', 'beet5hr') + part_b('brahms', 'brahms1-')
    for r in B:
        r['plate'] = 'litolff' if r['cid'].startswith('beet5hr') else 'brahms'
    rep.append('B. his cells, cut seeded by his box (centre x, nearest step):')
    for plate in ('litolff', 'brahms'):
        rep += ['   ' + x for x in summarise([r for r in B if r['plate'] == plate], plate)]
    refused = collections.Counter((r['plate'], r['kind'], r['cut'].get('why')) for r in B if not r['cut'].get('ok'))
    rep.append('   refused on his cells: %s' % dict(refused))
    for plate, pre in (('litolff', 'beet5hr'), ('brahms', 'brahms1-')):
        S = shared_rim(plate, pre)
        if S:
            rep.append('C. %s stacked hollow pairs in his boxes: %d; overlap upper-bottom minus lower-top median %+.2f sp (range %+.2f..%+.2f); '
                       'heights upper %.2f lower %.2f sp' % (plate, len(S), st.median(s['overlap'] for s in S), min(s['overlap'] for s in S),
                       max(s['overlap'] for s in S), st.median(s['h_up'] for s in S), st.median(s['h_lo'] for s in S)))
    (OUT / 'vs_hand.txt').write_text('\n'.join(rep) + '\n')
    pickle.dump(dict(A=A, B=B), open(OUT / 'vs_hand.pkl', 'wb'))
    print('\n'.join(rep))
