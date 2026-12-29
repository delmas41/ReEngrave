import sys; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'; sys.path.insert(0,L); import sec as Z
from multiprocessing import Pool
F,NM,NB,json,gzip,np=Z.F,Z.NM,Z.NB,Z.json,Z.gzip,Z.np
def one(a):
    pl,p=a; rec=json.loads(gzip.open(F.S+'proof-run-1227/slices/%s.p%d.slice.json.gz'%(pl,p)).read()); rec['verdicts']=[]
    log,_=F.RR.rebuild_gather(rec); g=np.array(np.load(L+'pg/pg.%s.p%d.npy'%(pl,p),mmap_mode='r')); inp=NM.inputs_from_log(log,p); r=NM.read_page(g,inp['staves'],inp['heads'],inp['areas'],inp['arcs']); P=r['page']; tr,J=F.truth(pl,p); M=r['marks']
    NB.SHARE_COST,NB.ACCENT_TIE=-1,-1; A=NB.bind(M,P.ev,r['sp']); NB.SHARE_COST,NB.ACCENT_TIE=.5,.2; B=NB.bind(M,P.ev,r['sp']); o=[]
    def nm(n,w): return [] if n is None else sorted({(J.get(k) or {}).get('name','?')+' '+str((J.get(k) or {}).get('bar'))+(' HIS' if w in ((J.get(k) or {}).get('m') or '') else ' -') for h in P.ev[n]['heads'] for m in h['members'] for k in [(pl,p)+tuple(int(t) for t in m.split('/')[2:5])]})
    for q,x,y in zip(M,A,B):
        w='accent' if q['kind']=='accent' else 'stac'
        if (x['note'],x.get('second'))!=(y['note'],y.get('second')) or y.get('second') or 'either_or' in y: o.append((pl,p,int(q['cx']),int(q['cy']),q['kind'][:9],'was',nm(x['note'],w),x.get('cost'),bool(x.get('second')),'now',nm(y['note'],w),y.get('cost'),bool(y.get('second')),'EITHER-OR' if 'either_or' in y else ''))
    return o
if __name__=='__main__':
    with Pool(2) as po:
        for o in po.imap_unordered(one,[('bra',x) for x in(4,1,5,14,19,25,3,24,7,17,18,11,12)]+[('lit',x) for x in(3,1,9,6)],chunksize=1): [print(*t,flush=True) for t in o]
    print('END')
