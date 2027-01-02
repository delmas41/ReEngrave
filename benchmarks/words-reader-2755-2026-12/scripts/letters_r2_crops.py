"""ROADMAP 2.757 r2: one crop per bar the switch writes differently (one staff, the mark boxed thin at its size, the staves above and below)."""
import json
import pickle

import cv2
import numpy as np

W = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2757r2/'
L = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/landing/'
for n in ('lit03', 'lit69'):
    off, on = (json.load(open(W + n + '.%s.dyn.json' % a)) for a in ('off', 'on'))

    def dyn(d):
        return {r['subject']: r for r in d['verdicts'] if r['quantity'] == 'dynamic'}
    a, b = dyn(off), dyn(on)
    boxes = {r['id']: r['detail']['bbox_page_px'] for r in on['observations'] if r['quantity'] == 'dynamic_letter'}
    state = pickle.load(open(L + n + '.unset.molds.pkl', 'rb'))
    pages = {look.page: look for look in state.pages}
    for s in b:
        words = (b[s].get('detail') or {}).get('words') or []

        def written(v):                   # what the file shows: each word and whether it is blue
            return sorted((w.get('text'), bool(w.get('ink_guess'))) for w in (v.get('detail') or {}).get('words') or ())
        if s in a and (a[s].get('value'), written(a[s])) == (b[s].get('value'), written(b[s])):
            continue
        bx = [boxes[i] for w in words for i in w['letters']]
        page = int(s.split('/')[1])
        x0, y0 = min(q[0] for q in bx), min(q[1] for q in bx)
        x1, y1 = max(q[2] for q in bx), max(q[3] for q in bx)
        look = pages[page]
        img = (~look.unpack('ink').astype(bool) * 255).astype(np.uint8)
        top, left = max(0, int(y0) - 420), max(0, int(x0) - 500)
        c = cv2.cvtColor(img[top:int(y1) + 330, left:int(x1) + 500], cv2.COLOR_GRAY2BGR)
        cv2.rectangle(c, (int(x0) - left - 3, int(y0) - top - 3), (int(x1) - left + 3, int(y1) - top + 3), (0, 140, 255), 2)
        name = 'out/print/letters-by-ink-r2-0101/%s_%s_ff.png' % (n, s.replace('cell/', '').replace('/', '-'))
        cv2.imwrite(name, c)
        print(name, a[s].get('value'), '->', b[s].get('value'))
