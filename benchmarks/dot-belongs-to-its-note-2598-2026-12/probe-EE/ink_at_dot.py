"""claim_readout ink canvas at each printed dot the reader never boxed: who owns that ink? usage: probeEE_ink.py RECORD PAGE head_box... (page px)"""
import sys,pathlib,json,numpy as np,cv2
from tools.omr.staged import claim_readout as CR, cell_map as CM
rec,pg=sys.argv[1],int(sys.argv[2])
src=CR.resolve_source(rec); rows=CR.read_rows(src,[pg]); ed=CR.edition_info(rows)
canvas,*_=CR.build_page(rows,CR.LIB/ed['edition_path'],pg,CM.ROOT_DEFAULT,ledger=True)
canvas.tally()
for spec in sys.argv[3:]:
    name,x1,y0,x2,y1=spec.split(',')[0],*[int(float(v)) for v in spec.split(',')[1:]]
    h=y1-y0
    # the dot: a small round blob right of the head, within one head width
    reg=canvas.ink[y0-40:y1+12, x2+2:x2+45].astype(np.uint8)
    n,l,s,c=cv2.connectedComponentsWithStats(reg,8)
    cands=[i for i in range(1,n) if 7<=s[i,2]<=18 and 7<=s[i,3]<=18 and s[i,4]>=50]
    for i in cands:
        ys,xs=np.nonzero(l==i); ys=ys+y0-40; xs=xs+x2+2
        st=canvas.state[ys,xs]; fam=np.bitwise_or.reduce(canvas.fam_eff[ys,xs])
        print(name,'dot blob x%d y%d %dx%d px=%d'%(xs.min(),ys.min(),s[i,2],s[i,3],len(ys)),'states',{CR.ST_NAMES[k]:int((st==k).sum()) for k in np.unique(st)},'owner kinds',CR.mask_fine(int(fam)))
    if not cands: print(name,'no free blob found right of head',[(int(s[i,2]),int(s[i,3]),int(s[i,4])) for i in range(1,n)])
