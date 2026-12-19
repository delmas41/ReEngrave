"""Read 2: judged heads read offline WITH the ON record's own arc traces set aside (the wired reader's claim), against without.
PLATES=litolff SUBJ=... (comma list, optional). Prints each head the traces change, and the rows of ink claimed inside its column."""
import json, os, sys, numpy as np
sys.path.insert(0, 'benchmarks/notehead-place-from-ink-2593-2026-12/micro')
from table import *   # noqa
from tools.omr.staged import head_place_ink as H2
S = '/private/tmp/claude-501/s/939606582134/scratchpad/read2593r3'
want = set(filter(None, os.environ.get('SUBJ', '').split(',')))
for plate in os.environ.get('PLATES', 'litolff').split(','):
    r = json.load(open(f'{S}/on/{plate}.on.gathered.record.json'))['record']
    traces = {}
    for o in r['observations']:
        if o['quantity'] == 'system_arc' and (o.get('detail') or {}).get('trace'):
            pg = int(o['subject'].split('/')[1]); traces.setdefault(pg, []).extend(o['detail']['trace'])
    masks = {}
    for b in test.heads:
        if b['plate'] != plate or (want and b['subj'] not in want): continue
        t = test.truth.get((plate, b['subj']))
        if not t or not (-1 <= round(b['pos']) <= 9): continue
        I = ink(plate, b['page'])
        if b['page'] not in masks:
            m = np.zeros_like(I)
            for x, a, c in traces.get(b['page'], ()):
                if 0 <= x < I.shape[1]: m[max(0, a):c + 1, x] = True
            masks[b['page']] = m
        sp = b['u']; pool = ALL[(plate, b['page'], staff_of(b))]; col = column_of(b, pool)
        xa = min(c['box'][0] for c in col); xb = max(c['box'][2] for c in col); L = local_lines(I, nominal_lines(b), sp, (xa + xb) / 2)
        args = (I, xa, xb, [(c['box'][1], c['box'][3]) for c in col], L, sp)
        kw = dict(others=others_of(b, pool, col), hollow=any(test.grp(c['cls']) == 'hollow' for c in col))
        r0 = H2.head_place(*args, **kw); r1 = H2.head_place(*args, claimed=masks[b['page']], **kw)
        a0 = r0['place'][0] if r0.get('place') else ('blue' if r0.get('candidates') else 'unread')
        a1 = r1['place'][0] if r1.get('place') else ('blue' if r1.get('candidates') else 'unread')
        if a0 != a1 or want:
            print(plate, t[2], b['subj'], 'truth', t[0], 'no traces', a0, 'traces', a1, '|', [h for h in r1['hyp'] if h[0][0] == t[0]][:1])
            if want:
                y0, y1 = int(min(c['box'][1] for c in col) - 1.5 * sp), int(max(c['box'][3] for c in col) + 1.5 * sp)
                m = masks[b['page']]
                for y in range(y0, y1):
                    print(f"{y:5d} {(y - L[0]) / (sp / 2):6.2f} " + ''.join(('c' if m[y, x] else '#') if I[y, x] else ('-' if m[y, x] else '.') for x in range(int(xa - sp), int(xb + sp))))
