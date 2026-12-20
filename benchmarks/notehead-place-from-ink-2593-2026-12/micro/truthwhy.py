"""Round 3: for every judged head the ink measure leaves unread, which check refused the TRUE reading (the column's judged steps). Run from the repo root."""
import collections, re
from table import *
from tools.omr.staged import head_place_ink as H2
groups=collections.Counter(); rows=[]
for b in test.heads:
    t=test.truth.get((b['plate'],b['subj']))
    if not t: continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    if any(c.get('far') for c in col) or not (-1<=t[0]<=9): continue
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    r=H2.head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others_of(b,pool,col),hollow=any(test.grp(c['cls'])=='hollow' for c in col))
    if r.get('place') is not None or r.get('candidates'): continue
    i=[c['subj'] for c in col].index(b['subj'])
    tr=[h for h in r['hyp'] if h[0][i]==t[0]]
    best=tr[0] if tr else None
    why=' / '.join(best[2]) if best else 'true step not tried'
    kind=re.sub(r'[-+]?\d+(\.\d+)?','#',why.split(' / ')[0]) if best else why
    groups[kind]+=1; rows.append((b['plate'],t[2],b['subj'],t[0],[h[0] for h in tr][:2],why))
for r in rows: print('  ',*r)
print()
for k,n in groups.most_common(): print(f'{n:3d}  {k}')
