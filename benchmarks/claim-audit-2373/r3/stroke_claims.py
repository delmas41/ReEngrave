"""2.373 r3: every claimed_area row on a page naming any of the given page strokes, and the page_stroke rows themselves (read-only).
stroke_claims.py FILE PAGE ORD..."""
import json
import sys

W = '/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/out-2.373/work/'
rec = json.load(open(W + sys.argv[1]))
rec = rec.get('record', rec)
page = sys.argv[2]
ords = {int(o) for o in sys.argv[3:]}
for r in rec['observations']:
    s = str(r.get('subject'))
    if s.split('/')[1:2] != [page]:
        continue
    d = r.get('detail') or {}
    if r.get('quantity') == 'claimed_area':
        ps = {int(x[0] if isinstance(x, list) else x) for x in d.get('page_strokes') or ()}
        if ps & ords:
            print('CLAIM', r['id'], s, r.get('reader'), d.get('owner'), d.get('unit'), sorted(ps & ords), json.dumps(r.get('value'))[:80],
                  {k: d.get(k) for k in ('how', 'members', 'source')})
    if r.get('quantity') == 'page_stroke' and d.get('ordinal') in ords:
        print('STROKE', d['ordinal'], r.get('value'), d.get('bbox_page_px'), 'hole', d.get('hole_share'), 'fill', d.get('fill'),
              'touches', d.get('touches'))
