"""every saved page read once by the lane's reader: marks, notes, staves and his bars -> both.PL.pP.pkl"""
import sys,json,gzip,pickle,os; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'; sys.path.insert(0,L); import fix3 as F, numpy as np
from multiprocessing import Pool
T={'bra':(1,4,5,14,19,25),'lit':(1,2,3,5,7,8,9)}
def one(a):
    pl,p=a; o=L+'both.%s.p%d.pkl'%(pl,p)
    if os.path.exists(o): return a,'had'
    try:
        rec=json.loads(gzip.open(F.S+'proof-run-1227/slices/%s.p%d.slice.json.gz'%(pl,p)).read()); rec['verdicts']=[]
        log,_=F.RR.rebuild_gather(rec); g=np.array(np.load(L+'pg/pg.%s.p%d.npy'%(pl,p),mmap_mode='r')); inp=F.NM.inputs_from_log(log,p); r=F.NM.read_page(g,inp['staves'],inp['heads'],inp['areas'],inp['arcs'])
        J={k:dict(name=v['name'],bar=v['bar'],ev=v['ev'],m=v['m'],box=v['box'],marks=v['marks']) for k,v in F.truth(pl,p)[1].items() if k[:2]==(pl,p)} if p in T[pl] else {}
        pickle.dump(dict(marks=[{k:q.get(k) for k in('kind','b','cx','cy','point','arch','sure')} for q in r['marks']],ev=r['page'].ev,sp=r['sp'],staves=inp['staves'],J=J),open(o,'wb')); return a,len(r['marks'])
    except Exception as e: return a,repr(e)[:150]
if __name__=='__main__':
    P=[('bra',p) for p in T['bra']]+[('lit',p) for p in T['lit']]+[('bra',p) for p in range(2,27) if p not in T['bra']]+[('lit',p) for p in(0,4,6,10,11,12,13,14,15)]
    with Pool(3) as po:
        for x in po.imap_unordered(one,P,chunksize=1): print(*x,flush=True)
    print('END')
