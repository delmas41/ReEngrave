"""2.593 r4: every judged head that no reading passes -- the ink-bounded candidates, and why the TRUE reading was refused (grouped)."""
import collections, re
from table import *
from tools.omr.staged import head_place_ink as H2
C=collections.Counter(); rows=[]
for b in test.heads:
    t=test.truth.get((b['plate'],b['subj']))
    if not t or not (-1<=round(b['pos'])<=9): continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    r=H2.head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others_of(b,pool,col),hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    if r.get('place') is not None or (r.get('candidates') and not r.get('bound')): continue
    i=[c['subj'] for c in col].index(b['subj']) if b['subj'] in [c['subj'] for c in col] else 0
    whyt=[w for (P,v,w) in r['hyp'] if t[0] in P]
    cause=re.sub(r'[-\d.]+','#',(whyt[0][0] if whyt and whyt[0] else 'no reading with the true step'))
    C[cause]+=1
    rows.append((t[2],b['subj'],t[0],(r.get('candidates') or [[None]])[i],whyt[0] if whyt else None))
for k,v in C.most_common(): print(v,k)
for x in rows: print(x)
