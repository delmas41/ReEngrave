"""2.509: what a candidate does ALONE (as a whole model) to the classes fine-tunes are known to delete -- box counts per family over every cell
of one Litolff page (984073 page index 2, held out of every arm) and one Brahms page (317803 page index 0, Sean's hand-truth page, production
never saw it), detector only, CPU, conf 0.25, imgsz_for_cell, the cells STAGED hands the detector (master cell map).  Brahms boxes are also
matched to Sean's hand truth (page px, IoU >= 0.3, same family, each box once) for recall.
    PYTHONPATH=. python3 damage.py OUT PROD=<pt> name=<pt> ...
"""
import sys, os, json, glob, collections
import numpy as np
ROOT = '/Users/seanjohnson/Desktop/ReEngrave'
FAM = [('beam', ('beam',)), ('ledgerLine', ('ledgerLine',)), ('tie', ('tie',)), ('slur', ('slur',)), ('flag', ('flag',)),
       ('augmentationDot', ('augmentationDot',)), ('accidental', ('accidental',)), ('rest', ('rest',)), ('timeSig', ('timeSig',)),
       ('noteheadBlack', ('noteheadBlack',)), ('hollowHead', ('noteheadHalf', 'noteheadWhole'))]
def fam(n):
    for f, pre in FAM:
        if n.startswith(pre): return f
    return None


def main():
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    WT = dict(a.split('=', 1) for a in sys.argv[2:])
    from tools.omr.yolo_detector import YoloDetector
    from tools.omr.staged import cell_map
    pages = [('litolff_p2', glob.glob(ROOT + '/library/editions/*/*/*imslp984073.pdf')[0], 2),
             ('brahms_p0', glob.glob(ROOT + '/library/editions/*/*/*imslp317803.pdf')[0], 0)]
    truth = json.load(open(ROOT + '/data/hand-truth/pages/imslp317803/0.json'))
    res = {}
    for k, w in WT.items():
        det = YoloDetector(w, device='cpu'); res[k] = {}
        for name, pdf, p in pages:
            pws, cells = cell_map.load_prepared(pdf, [p], dpi=600, root=cell_map.ROOT_DEFAULT)[0]
            c = collections.Counter(); boxes = []
            for cell in cells:
                for d in det.detect(cell, conf_threshold=0.25):
                    f = fam(d.smufl_name)
                    if f: c[f] += 1
                    boxes.append((d, f, cell))
            res[k][name] = dict(c)
            if name == 'brahms_p0':
                res[k]['brahms_p0_recall'] = recall(boxes, truth, pws, 0.3)
                res[k]['brahms_p0_recall50'] = recall(boxes, truth, pws, 0.5)
        print(k, json.dumps(res[k]), flush=True)
    json.dump(res, open(out + '/damage.json', 'w'), indent=1)
    fams = [f for f, _ in FAM]
    L = ['box counts (Litolff p2 | Brahms p0), detector alone:', '%-22s ' % 'weights' + ' '.join('%17s' % f for f in fams)]
    for k in WT:
        L.append('%-22s ' % k + ' '.join('%8d|%-8d' % (res[k]['litolff_p2'].get(f, 0), res[k]['brahms_p0'].get(f, 0)) for f in fams))
    L.append('Brahms p0 recall against Sean\'s hand truth (IoU>=0.3, same family; -- = could not map cells to page px):')
    for k in WT:
        r = res[k].get('brahms_p0_recall')
        L.append('%-22s %s' % (k, ' '.join('%s %s' % (f, r.get(f, '-')) for f in fams) if isinstance(r, dict) else '--'))
    L.append('Brahms p0 recall at IoU>=0.5:')
    for k in WT:
        r = res[k].get('brahms_p0_recall50')
        L.append('%-22s %s' % (k, ' '.join('%s %s' % (f, r.get(f, '-')) for f in fams) if isinstance(r, dict) else '--'))
    open(out + '/damage.txt', 'w').write('\n'.join(L) + '\n'); print('\n'.join(L))


def recall(boxes, truth, pws, thr):
    """map canonical cell boxes to page px if the cell carries its page placement; else None."""
    try:
        T = collections.defaultdict(list)
        for b in truth['boxes']:
            f = fam(b['cls'])
            if f: T[f].append(b['rect'])
        P = collections.defaultdict(list)
        for d, f, cell in boxes:
            if not f: continue
            r = cell_to_page(cell, (d.x_canonical, d.y_canonical, d.x_canonical + d.width_canonical, d.y_canonical + d.height_canonical))
            if r is None: return None
            P[f].append(r)
        out = {}
        for f, ts in T.items():
            used = set(); hit = 0
            for t in ts:
                best = None
                for j, p in enumerate(P[f]):
                    if j in used: continue
                    v = iou(t, p)
                    if v >= thr and (best is None or v > best[0]): best = (v, j)
                if best: used.add(best[1]); hit += 1
            out[f] = '%d/%d' % (hit, len(ts))
        return out
    except Exception as e:
        return 'error %s' % e


def cell_to_page(cell, bb):
    """canonical cell px -> page px (600 dpi): the cell's page box and its upscale factor."""
    if not hasattr(cell, 'bbox_page_px'): return None
    x0, y0 = cell.bbox_page_px[0], cell.bbox_page_px[1]; s = cell.upscale_factor
    return (x0 + bb[0] / s, y0 + bb[1] / s, x0 + bb[2] / s, y0 + bb[3] / s)


def iou(a, b):
    ix = max(0, min(a[2], b[2]) - max(a[0], b[0])); iy = max(0, min(a[3], b[3]) - max(a[1], b[1])); I = ix * iy
    A = (a[2] - a[0]) * (a[3] - a[1]); B = (b[2] - b[0]) * (b[3] - b[1])
    return I / (A + B - I) if A + B - I > 0 else 0.0


main()
