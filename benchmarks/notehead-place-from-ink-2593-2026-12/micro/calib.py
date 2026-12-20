from core import *
import test, collections
from run1 import ALL, column_of, iou
import os, sys; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..")))
from tools.omr.staged.head_place_ink import head_place
# single heads (alone in their column), judged right by Sean's bars, inside the staff
D=collections.defaultdict(list)
for b in test.heads:
    t=test.truth.get((b['plate'],b['subj']))
    if not t or t[1]!='right' or not (0<=t[0]<=8): continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    if len(col)!=1: continue
    x0,y0,x1,y1=b['box']; L=local_lines(I,nominal_lines(b),sp,(x0+x1)/2)
    others=[o['box'] for o in pool if o is not b and iou(o['box'],b['box'])<=0.4]
    r=head_place(I,x0,x1,[(y0,y1)],L,sp,others=others,hollow=test.grp(b['cls'])=='hollow')
    d=r['depth']; p=t[0]; g=(b['plate'],test.grp(b['cls']))
    if p%2==0:
        D[g+('ON A LINE: own ink beyond its line, the smaller side',)].append(min(d[(p,-1)],d[(p,1)]))
        D[g+('ON A LINE: ink beyond the NEXT line out (should be none)',)].append(max(d.get((p-2,-1),0),d.get((p+2,1),0)))
    else:
        D[g+('IN A SPACE: ink beyond either of its two lines, the larger',)].append(max(d[(p-1,-1)],d[(p+1,1)]))
for k in sorted(D):
    a=np.array(D[k]); print(f"{k[0]:8s}{k[1]:7s} n={len(a):3d} {k[2]:58s} q05 {np.percentile(a,5):.2f} q25 {np.percentile(a,25):.2f} q50 {np.percentile(a,50):.2f} q75 {np.percentile(a,75):.2f} q95 {np.percentile(a,95):.2f} max {a.max():.2f}")
