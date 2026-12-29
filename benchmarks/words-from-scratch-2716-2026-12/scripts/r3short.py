"""short marks ("1.", "a 2", and any exact word of 3 letters or fewer) read by the first reader: does Surya, on the same small picture, say the same? usage: r3short.py ARM PL PAGES"""
import cv2,sys,pickle; from r3lib import *
from tools.omr import direction_text as DT
from tools.omr.staff_labels_surya import worker_session
arm=sys.argv[1]; J=[]; f=f'{L}/r3/short.{arm}.pkl'; out=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
for a in sys.argv[2:]:
    pl,ps=a.split(':'); use(arm,[pl])
    for p in map(int,ps.split(',')):
        im=cv2.imread(f'{L}/r2/{pl}.p{p}.R.png',0); 
        if im is None: im=cv2.imread(f'{L}/r2/mv/{pl}.p{p}.R.png',0)
        sp=st(pl,p)[0]['sp']
        for r in d.words_for(pl,p,cut=.8,use=('exact',)):
            if r['how']!='exact' or max(map(len,r['k']))>3: continue
            b=[int(v) for v in r['b']]; k=(pl,p,tuple(b))
            if k in out: continue
            q=int(.35*sp); c=im[max(0,b[1]-q):b[3]+q,max(0,b[0]-q):b[2]+q]; z=80/sp; c=cv2.resize(c,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC); c=cv2.copyMakeBorder(c,60,60,60,60,cv2.BORDER_CONSTANT,value=255); J.append((k,r['k'],cv2.cvtColor(c,cv2.COLOR_GRAY2BGR)))
print(arm,len(J),flush=True)
if J:
    rr=dict(DT.default_readers(None))
    with worker_session() as ws: s=list(rr['surya'].tight([j[2] for j in J]))
    for j,t in zip(J,s): out[j[0]]=(j[1],t)
    pickle.dump(out,open(f,'wb'))
for k,v in out.items():
    if k[0] in ('bra','lit'):
        t=[(w['id'],' '.join(w['toks'])) for w in d.W if (w['pl'],w['p'])==k[:2] and ov(w['box'],k[2])>.3]; print(k,v,t or 'NOT PRINTED (truth)')
