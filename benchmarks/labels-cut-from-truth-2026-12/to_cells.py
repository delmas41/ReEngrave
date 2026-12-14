"""2.510 round 2: the page labels cut into DETECTOR CELLS -- Brahms p1 only, as the proof the path reaches a trainable file.
Cell geometry from `prepare_pages` (the staged cut: bbox_page_px, canonical image = the crop scaled to the canonical staff span);
a label goes to the cell whose page box holds its centre (a head in the shared pad of two staves goes to the staff it was read on).
Writes cells_brahms_p1/{images,labels}/brahms1-p1-sys{S}-s{T}-m{M}.{png,txt} (YOLO: cls xc yc w h, normalised to the cell image).
NEVER TRAIN ON: Litolff p2 / p3 or Brahms p1 (the TEST pages of this work), nor the 14 frozen-sample pages (Litolff 4, 6, 8-11, 16;
Brahms 4, 5, 8, 12, 14, 19, 25).  This directory exists to prove the format, not to be trained on.
    python3 to_cells.py ROWS2_PKL CELLS_PKL OUT
"""
import sys, pickle, pathlib, collections
import numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cut_truth as CT

if __name__ == '__main__':
    rows = pickle.load(open(sys.argv[1], 'rb')); cells = pickle.load(open(sys.argv[2], 'rb')); OUT = pathlib.Path(sys.argv[3])
    (OUT / 'images').mkdir(parents=True, exist_ok=True); (OUT / 'labels').mkdir(parents=True, exist_ok=True)
    lab = [r for r in rows if r['plate'] == 'brahms' and r['page'] == 1 and r['lab']['ok'] and not r['lab'].get('ink_flag')]
    # the staged staff index of each truth row: the cell map's (gidx); prepare_pages' cells carry the page staff index
    per = collections.defaultdict(list)
    miss = 0
    for r in lab:
        L = r['lab']; k = CT.kind_of(r['h']); w, h = CT.HIS_SIZE[('brahms', k)]
        sp = r['spl']
        sysi = r['key'][1]
        cand = [c for c in cells if c['system'] == sysi and c['staff'] == r['gidx'] and c['bbox'][0] <= L['cx'] < c['bbox'][2]
                and c['bbox'][1] <= L['cy'] < c['bbox'][3]]
        if not cand:
            miss += 1; continue
        c = cand[0]
        nm = {'black': 'noteheadBlack', 'hollow': 'noteheadHalf', 'whole': 'noteheadWhole'}[k] + ('OnLine' if r['pos'] % 2 == 0 else 'InSpace')
        per[(c['system'], c['staff'], c['measure'])].append((CT.CLS[nm], L['cx'], L['cy'], w * sp, h * sp))
    # a cell holding ANY truth head we refused or held would teach the detector that head is background: the whole cell is left out
    bad = set((r['key'][1], r['gidx'], r['key'][3]) for r in rows if r['plate'] == 'brahms' and r['page'] == 1
              and (not r['lab']['ok'] or r['lab'].get('ink_flag')))
    n = 0; dropped = 0
    for c in cells:
        key = (c['system'], c['staff'], c['measure'])
        if key not in per:
            continue
        if key in bad:
            dropped += 1; continue
        x0, y0, x1, y1 = c['bbox']; H, W = c['shape'][:2]
        sx, sy = W / float(x1 - x0), H / float(y1 - y0)
        cid = 'brahms1-p1-sys%d-s%d-m%d' % key
        img = c['image']
        cv2.imwrite(str(OUT / 'images' / (cid + '.png')), cv2.cvtColor(img, cv2.COLOR_RGB2BGR) if img.ndim == 3 else img)
        with open(OUT / 'labels' / (cid + '.txt'), 'w') as f:
            for cls, cx, cy, w, h in per[key]:
                f.write('%d %.6f %.6f %.6f %.6f\n' % (cls, (cx - x0) * sx / W, (cy - y0) * sy / H, w * sx / W, h * sy / H))
                n += 1
    (OUT / 'DO_NOT_TRAIN.txt').write_text(__doc__)
    print('brahms p1: %d clean labels, %d written into %d cells; %d cells left out (they hold a refused or held truth head); '
          '%d outside every cell box' % (len(lab), n, len(per) - dropped, dropped, miss))
