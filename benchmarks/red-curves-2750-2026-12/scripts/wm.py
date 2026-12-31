from cz import *
import json
words=json.load(open('words.json'))
def glyphs_of(r):
    g=set()
    for e in ((r.get('arc') or {}).get('ends') or []):
        if e: g.add(e)
    run=r.get('run') or {}
    for s in ('left','right'):
        d=run.get(s) or {}
        if d.get('head'): g.add(d['head'])
        for dd in (d, (run.get('unbound') or {}).get(s) or {}):
            for c in dd.get('candidates') or []:
                g.add(c if isinstance(c,str) else str(c))
    if run.get('edge_head'): g.add(run['edge_head'])
    return g
