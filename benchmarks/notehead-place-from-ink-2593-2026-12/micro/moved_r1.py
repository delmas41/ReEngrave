"""Read 1 asked: heads the ink placed at another step than the detector's rounding -- where did they go? Offline, the round-1 measure
(0a6c21839, `place_as_measured`) over every in-staff box on the counted pages, by fate, and against the row value written today
(trace `pos`: the box centre after today's hole / stacked / re-centre patches). Run from the repo root."""
import collections, os, sys
from table import *   # noqa
import place_as_measured as P1
def boxstep(b):
    L=nominal_lines(b); return ((b['box'][1]+b['box'][3])/2-L[0])/((L[4]-L[0])/8)
C=collections.Counter(); ex=collections.defaultdict(list)
for b in test.B:
    if not test.grp(b['cls']) or b.get('pos') is None or not (-1.5<b['pos']<9.5): continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    r=P1.head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others_of(b,pool,col),hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    p=r['place'][0] if r['place'] else (r.get('agree') or [None])[0]
    if p is None or p==round(boxstep(b)): continue
    if b['fate']!='written': k='box never written ('+b['fate']+')'
    elif p==round(b['pos']): k='written: today already at that step (a patch moved it)'
    else: k='written: pitch changes'
    C[(b['plate'],k)]+=1; ex[(b['plate'],k)].append(f"{b['subj']} box {boxstep(b):.2f} today {b['pos']:.2f} ink {p} truth {test.truth.get((b['plate'],b['subj']),('-',))[0]}")
for k in sorted(C): print(k, C[k])
if '-v' in sys.argv:
    for k in sorted(C): print(k); [print('    ',e) for e in ex[k]]
