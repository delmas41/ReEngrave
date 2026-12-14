"""2.510 round 2: label centres against Sean's boxes.  A: his Brahms p1 cells placed on the page (vs_hand.part_a's template match),
each box paired with the nearest round-2 label of the same staff (centre within 0.6 sp); B: his cells, the label's y rule alone
(the step nearest his box centre, on the cell's lines read locally) against his centre y.
    python3 vs_hand2.py ROWS2_PKL OUT"""
import sys, pickle, pathlib, collections, json, gzip
import numpy as np, cv2
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import vs_hand as VH, cutter as C, cut_truth as CT
rows = pickle.load(open(sys.argv[1], 'rb')); OUT = pathlib.Path(sys.argv[2])
import round2_sheet as RS
rep = []
for r in rows:      # part A of round 1, with the round-2 LABEL box standing where the ink box stood (ink-check-held heads left out)
    if r['plate'] == 'brahms' and r['lab']['ok'] and not r['lab'].get('ink_flag'):
        r['cut'] = dict(ok=True, box=RS.lbox(r)); r['why'] = ''
    elif r['plate'] == 'brahms':
        r['cut'] = None
out = VH.part_a(rows)
for kd in ('black', 'hollow'):
    d = np.array([o['d'] for o in out if o.get('placed') and o['d'] and o['kind'] == kd])
    if not len(d): continue
    cy = (d[:, 0] + d[:, 1]) / 2; cx = (d[:, 2] + d[:, 3]) / 2
    rep.append('A. Brahms p1 page, %s (%s), paired by IoU>=0.3: n=%d | edge medians top/bot/left/right %s sp | centre dy %+.3f, |dy|<=0.1 %d/%d | dx %+.3f, |dx|<=0.1 %d/%d' % (
        kd, 'his hand' if kd == 'hollow' else 'model box he audited', len(d), np.median(d, 0).round(2).tolist(), np.median(cy), (abs(cy) <= .1).sum(), len(d),
        np.median(cx), (abs(cx) <= .1).sum(), len(d)))
B = collections.defaultdict(list)
for plate, pre in (('litolff', 'beet5hr'), ('brahms', 'brahms1-')):
    for cl in VH.cells(plate, pre):
        L = cl['meta']['staff_line_ys_canonical']; sp = (L[4] - L[0]) / 4.0
        for i, (c, b) in enumerate(cl['boxes']):
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
            LL = C.local_lines(cl['ink'], cx, L, sp, (b[0], b[2])); spl = (LL[4] - LL[0]) / 4.0
            pos = round((cy - LL[0]) / (spl / 2)); _, mates = VH.mates_of(cl['boxes'], i, L[0], sp)
            st = 'upper' if any(d in (1, 2) for d in mates) else 'lower' if any(d in (-1, -2) for d in mates) else 'single'
            B[(plate, VH.HEAD[c][0], st)].append((LL[0] + pos * spl / 2 - cy) / spl)
rep.append('B. his cells: the truth-step y (step nearest his centre, local lines) minus his centre y, sp:')
for kk, v in sorted(B.items()):
    a = np.abs(v); rep.append('   %s %s %s n=%d median %+.3f |dy|<=0.1 %d (%.0f%%)' % (*kk, len(v), np.median(v), (a <= .1).sum(), 100 * (a <= .1).mean()))
(OUT / 'vs_hand2.txt').write_text('\n'.join(rep) + '\n'); print('\n'.join(rep))
