"""Both sides of where a hollow head's hole sits: for judged hollow heads (Litolff, every column), the distance from the head's step to
the nearest hole, for heads IN a space and heads ON a line. Run from the repo root (INK=sauvola|mean128)."""
import numpy as np
from table import *
from tools.omr.staged import head_place_ink as H2
d={'space':[], 'line':[]}
for b in test.heads:
    t=test.truth.get((b['plate'],b['subj']))
    if not t or t[1]!='right' or test.grp(b['cls'])!='hollow': continue
    I=ink(b['plate'],b['page']); sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    r=H2.head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others_of(b,pool,col),hollow=True)
    if r['holes']:
        d['space' if t[0]%2 else 'line'].append(min(abs(h-t[0]) for h in r['holes']))
for k,v in d.items():
    v=np.array(v); print(f'{k:6s} n={len(v)}', np.percentile(v,[50,90,95,99,100]).round(2), 'share > 0.3:', round(float((v>0.3).mean()),3), ' > 0.4:', round(float((v>0.4).mean()),3))
