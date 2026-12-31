# what claim_readout ink says of the ink in each filed "1." box, and what the barline rects say
import numpy as np,pickle,sys
from collections import Counter
P='/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL/'
K=('staff_line','barline','bracket','clef','key','meter','word','dynamic','arc','hairpin','tremolo','accidental','rest','notehead','stem','beam','flag','ledger_line','dot','mark','other')
n=sys.argv[1]
k=pickle.load(open(P+n+'.slim.pkl','rb')); C={}
for r in k['observations']:
    if r['quantity']!='letter_mold_fill' or r['value']!='1.': continue
    d=r['detail']; o=d['owner']; p=int(o.split('/')[1])
    if p not in C: C[p]=np.load(P+'canvas.%s.p%d.npz'%(n,p))
    c=C[p]; x0,y0,x1,y1=[int(round(v)) for v in d['bbox_page_px']]
    sl=(slice(y0,y1),slice(x0,x1)); ink=c['ink'][sl]; tot=ink.sum()
    # canvases loaded lazily: cache arrays
    if not isinstance(c,dict): C[p]=c={q:c[q] for q in c.files}
    fam=np.where(c['incell'][sl],c['fam'][sl],c['afam'][sl])|c['pfam'][sl]
    sh={q:round(float(((fam>>i&1).astype(bool)&ink).sum()/tot),2) for i,q in enumerate(K)}
    st=round(float((c['staff'][sl]&ink).sum()/tot),2)
    sh={a:b for a,b in sh.items() if b>=.03}
    none=round(float(((fam==0)&~c['staff'][sl]&ink).sum()/tot),2)
    print(o,[x0,y0,x1,y1],'R%.2f U%.2f'%(d['R'],d['free_share']),'px',int(tot),sh,'staff',st,'no owner',none)
