"""Round 3: both sides of the hollow SHOW cut-off (0.40 sp). Judged hollow heads alone in their column: ON A LINE, the smaller of its own
two sides (must clear SHOW); IN A SPACE, the larger depth beyond either bounding line (the false 'on that line' reading; must stay under SHOW).
Sorted values near the cut. Run from the repo root."""
import numpy as np
from table import *
from tools.omr.staged import head_place_ink as H2
on=[]; sp_=[]
for b in test.heads:
    t=test.truth.get((b['plate'],b['subj']))
    if not t or t[1]!='right' or not (0<=t[0]<=8) or test.grp(b['cls'])!='hollow': continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    if len(col)!=1: continue
    x0,y0,x1,y1=b['box']; L=local_lines(I,nominal_lines(b),sp,(x0+x1)/2)
    r=H2.head_place(I,x0,x1,[(y0,y1)],L,sp,others=others_of(b,pool,col),hollow=True)
    d=r['depth']; p=t[0]
    if p%2==0: on.append((round(min(d[(p,-1)],d[(p,1)]),2),t[2]))
    else: sp_.append((round(max(d[(p-1,-1)],d[(p+1,1)]),2),t[2]))
print('ON A LINE, own smaller side  n=',len(on),' lowest:',sorted(on)[:10])
print('IN A SPACE, ink beyond a line n=',len(sp_),' highest:',sorted(sp_)[-10:])
