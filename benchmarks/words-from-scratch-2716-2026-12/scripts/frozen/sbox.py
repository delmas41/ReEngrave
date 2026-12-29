"""Surya and Tesseract (one line) on every box Apple's reader found and did not read exactly; the crop is cut from the untouched page"""
import os,pickle,cv2,numpy as np,sys,time
os.environ['OMR_SURYA_KEEP_ALIVE']='0'
from score2 import *
from tools.omr import direction_text as DT
from tools.omr.staff_labels_surya import worker_session
R=pickle.load(open(L+'/r2/res/V_R_tile100.pkl','rb'))['R']; J=[]
for pl,p in PAGES:
    im=cv2.imread(f'{L}/r2/{pl}.p{p}.R.png',0); sp=staves(pl,p)[0]['sp']
    for i,w in enumerate(R[pl,p]):
        b=w['b']; h=(b[3]-b[1])/sp
        if exact(w) or left(pl,p,w) or len(fold(w['t']))<2 or not .6<h<3.4 or not any(c.isalpha() for c in w['t']) and fold(w['t']) not in('22','82','42','12'): continue
        q=int(.35*sp); c=im[max(0,b[1]-q):b[3]+q,max(0,b[0]-q):b[2]+q]; k=80/sp; c=cv2.resize(c,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); c=cv2.copyMakeBorder(c,60,60,60,60,cv2.BORDER_CONSTANT,value=255); J.append((pl,p,i,cv2.cvtColor(c,cv2.COLOR_GRAY2BGR)))
print('boxes',len(J),flush=True); rd=dict(DT.default_readers(None)); t=time.time(); T=list(rd['tesseract']([j[3] for j in J])); print('tes',time.time()-t,flush=True); out={}
with worker_session() as ws:
    for a in range(0,len(J),40):
        s=list(rd['surya'].tight([j[3] for j in J[a:a+40]]))
        for j,x,y in zip(J[a:a+40],s,T[a:a+40]): out[j[:3]]=(x,y)
        pickle.dump(out,open(L+'/r2/sbox.pkl','wb')); print(a,round(time.time()-t),flush=True)
print('SBOXDONE',(time.time()-t)/13)
