"""2.373 r3: claimed_area rows (any owner) on a page whose area/value rect covers a point (read-only).  claims_at.py FILE PAGE X Y"""
import json
import sys

W = '/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/out-2.373/work/'
rec = json.load(open(W + sys.argv[1]))
rec = rec.get('record', rec)
page, x, y = sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
for sec in ('observations', 'verdicts'):
    for r in rec.get(sec) or ():
        if r.get('quantity') != 'claimed_area':
            continue
        s = str(r.get('subject'))
        if s.split('/')[1:2] != [page]:
            continue
        d = r.get('detail') or {}
        v = r.get('value')
        rect = v if isinstance(v, list) and len(v) == 4 else d.get('area')
        if not (isinstance(rect, list) and len(rect) == 4):
            continue
        try:
            x0, y0, x1, y1 = (float(t) for t in rect)
        except Exception:
            continue
        if x0 <= x <= x1 and y0 <= y <= y1:
            print(r['id'], s, r.get('reader') or r.get('decider'), rect, json.dumps(d)[:700])
