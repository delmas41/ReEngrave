"""step 5, frozen: Surya and Tesseract on every box the first reader found and did not read exactly (same crop, same limits as sbox.py). usage: r3second.py ARM PL PAGES"""
import os,sys,pickle,cv2,time
os.environ['OMR_SURYA_KEEP_ALIVE']='0'
from r3lib import *
from score2 import exact,fold,left
from tools.omr import direction_text as DT
from tools.omr.staff_labels_surya import worker_session
arm,pl=sys.argv[1:3]; use(arm,[pl]); f=f'{L}/r3/second.{arm}.{pl}.pkl'; out=pickle.load(open(f,'rb')) if os.path.exists(f) else {}; J=[]; ps=[int(p) for p in sys.argv[3].split(',')]
done=set(out.get('done',[]))
for p in ps:
    if p in done: continue
    im=cv2.imread(f'{L}/r2/{pl}.p{p}.R.png',0); sp=st(pl,p)[0]['sp']; got=[r['b'] for r in d.words_for(pl,p,cut=.8,use=('exact','shape','near')) if r['k']]
    for i,w in enumerate(d.A[pl,p]):
        b=w['b']; h=(b[3]-b[1])/sp
        if exact(w) or left(pl,p,w) or len(fold(w['t']))<2 or not .6<h<3.4 or not any(c.isalpha() for c in w['t']) and fold(w['t']) not in('22','82','42','12'): continue
        if any(ov(b,g)>.4 for g in got): continue      # already read by steps 1-4: the answer would not be used
        q=int(.35*sp); c=im[max(0,b[1]-q):b[3]+q,max(0,b[0]-q):b[2]+q]; k=80/sp; c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); c=cv2.copyMakeBorder(c,60,60,60,60,cv2.BORDER_CONSTANT,value=255); J.append((pl,p,i,cv2.cvtColor(c,cv2.COLOR_GRAY2BGR)))
print(arm,pl,'boxes',len(J),flush=True)
if len(sys.argv)>4: sys.exit()
r=dict(DT.default_readers(None)); t=time.time()
with worker_session() as ws:
    for a in range(0,len(J),40):
        K=J[a:a+40]; T=list(r['tesseract']([j[3] for j in K])); s=list(r['surya'].tight([j[3] for j in K]))
        for j,x,y in zip(K,s,T): out[j[:3]]=(x,y)
        pickle.dump(out,open(f,'wb')); print(a+len(K),round(time.time()-t),flush=True)
out['done']=sorted(done|set(ps)); pickle.dump(out,open(f,'wb')); print('SECONDDONE',arm,pl,round(time.time()-t))
