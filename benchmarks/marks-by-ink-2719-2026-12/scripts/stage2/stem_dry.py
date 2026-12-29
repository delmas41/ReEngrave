import sys; L='/private/tmp/claude-501/s/939606582134/scratchpad/l2719/'; sys.path.insert(0,L); import fix3 as F,json,gzip,numpy as np,pickle
from multiprocessing import Pool
def one(a):
    pl,p=a; rec=json.loads(gzip.open(F.S+'proof-run-1227/slices/%s.p%d.slice.json.gz'%(pl,p)).read()); rec['verdicts']=[]
    log,_=F.RR.rebuild_gather(rec); g=np.array(np.load(L+'pg/pg.%s.p%d.npy'%(pl,p),mmap_mode='r')); inp=F.NM.inputs_from_log(log,p); r=F.NM.read_page(g,inp['staves'],inp['heads'],inp['areas'],inp['arcs'])
    d=pickle.load(open(L+'both.%s.p%d.pkl'%a,'rb')); k=lambda q:(q['kind'],tuple(int(v) for v in q['b'])); A={k(q) for q in d['marks']}; B={k(q) for q in r['marks']}
    crops=[]
    for q in r['refused']:
        if q['why']==F.NM.R_STEM and pl=='lit' and p==12: crops.append(dict(F.crop(g,inp,q['cx'],q['cy'],r['dot']),pl=pl,p=p,kind=q['kind'],why=q['why'],off=[q['why']],his=[('NOT JUDGED BY SEAN','our look','','')]))
    return a,len(A),'gone',sorted(A-B),'new',sorted(B-A),'refused as stem end',sum(q['why']==F.NM.R_STEM for q in r['refused']),crops
if __name__=='__main__':
    P=[tuple(x) for x in (('bra',4),('bra',5),('bra',6),('bra',25),('bra',19),('lit',3),('lit',6),('lit',12),('lit',14),('lit',1),('lit',9),('lit',13))]; al=[]
    with Pool(3) as po:
        for o in po.imap_unordered(one,P,chunksize=1): print(*o[:-1],flush=True); al+=o[-1]
    pickle.dump(al,open(L+'stubcrops.pkl','wb')); print('END',len(al))
