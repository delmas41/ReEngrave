"""ROADMAP 2.593: the micro table. Every written head inside the staff on Sean's three pages, against his printed pitch (2.592 ledger).
Run from the repo root: python3 benchmarks/notehead-place-from-ink-2593-2026-12/micro/table.py [-v]
Reads the page rasters, boxes and ledger in ~/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2593/ and staff_lines.json beside this file
(the five lines per staff from the 2.593 round-1 ON gather record; `dumpstaff.py` wrote it). Uses the module on this tree."""
from core import *
import test, collections, sys
from run1 import ALL, column_of, iou, others_of
import os, sys; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
from tools.omr.staged.head_place_ink import head_place
res=collections.Counter(); det=collections.defaultdict(list)
for b in test.heads:
    t=test.truth.get((b['plate'],b['subj']))
    if not t or not (-1<=round(b['pos'])<=9): continue
    tp,was,where=t
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    others=others_of(b,pool,col)
    r=head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others,hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    p=r['place'][0] if r['place'] else (r.get('agree') or [None])[0]
    fits=list((r.get('candidates') or [[]])[0])   # the ink's candidates for this head, best margin first (the one written)
    if p is not None: new='right' if p==tp else 'WRONG'
    elif len(fits)>=2: new=('blue, written right' if fits[0]==tp else 'blue, right 2nd') if tp in fits else 'blue, NOT among'
    else: new='unread'
    res[(b['plate'],test.grp(b['cls']),was,new)]+=1
    if new not in ('right',) or was=='wrong': det[(b['plate'],test.grp(b['cls']),was,new)].append(f"{where} {b['subj']} truth {tp} -> {p if p is not None else fits} ({r['why']})")
cols=['right','WRONG','blue, written right','blue, right 2nd','blue, NOT among','unread']
print(f"{'':16s}{'was':6s}"+''.join(f"{c:>19s}" for c in cols))
for pl in ('litolff','brahms'):
    for g in ('hollow','black'):
        for was in ('right','wrong'):
            print(f"{pl:8s}{g:8s}{was:6s}"+''.join(f"{res.get((pl,g,was,c),0):>19d}" for c in cols))
if '-v' in sys.argv:
    for k in sorted(det):
        print('\n',k); print('\n'.join('   '+x for x in det[k]))
