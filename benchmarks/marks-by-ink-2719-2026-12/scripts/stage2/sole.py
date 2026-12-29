import json,gzip,os,sys,collections; os.environ['OMR_NOTE_MARKS_BY_INK']='1'
import numpy as np
from multiprocessing import Pool
from tools.omr.staged.review import rerun as RR
from tools.omr.staged import note_mark_ink as NM
S='/private/tmp/claude-501/s/939606582134/scratchpad/';L=S+'l2719/'
def one(a):
    pl,p=a; rec=json.loads(gzip.open(S+'proof-run-1227/slices/%s.p%d.slice.json.gz'%(pl,p)).read()); rec['verdicts']=[]
    log,_=RR.rebuild_gather(rec); g=np.array(np.load(L+'pg/pg.%s.p%d.npy'%(pl,p),mmap_mode='r')); inp=NM.inputs_from_log(log,p); r=NM.read_page(g,inp['staves'],inp['heads'],inp['areas'],inp['arcs']); c=collections.Counter(); at=[]
    for q in r['refused']:
        if q['kind']==NM.TRILL: c[('T',q['why'])]+=1; continue
        ys=set(NM._nevers(q,q['around']) if q['kind']!=NM.ACCENT else NM._accent_nevers(q))|{q['why']}
        if len(ys)==1: c[(q['kind'][:3],q['why'])]+=1
        if NM.R_AUG in ys: at.append((int(q['cx']),int(q['cy']),sorted(ys)))
    return pl,p,collections.Counter(q['kind'] for q in r['marks']),c,at
if __name__=='__main__':
    T=collections.Counter()
    with Pool(3) as po:
        for pl,p,m,c,at in po.imap_unordered(one,[('bra',x) for x in range(1,27)]+[('lit',x) for x in range(0,16)],chunksize=1): T.update(c); print(pl,p,dict(m),at,flush=True)
    print(T)
