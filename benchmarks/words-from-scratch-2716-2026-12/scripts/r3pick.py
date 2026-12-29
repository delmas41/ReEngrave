"""page choice by rule, before anything is read: title page, first music page, the two darkest music pages, the rest spread evenly"""
import pickle,cv2,json
from r3lib import *
O={}
for pl in('dvo','sai'):
    P=pages(pl); dark={p:float((cv2.imread(f'{L}/r2/mv/{pl}.p{p}.R.png',0)[::3,::3]<128).mean()) for p in P}
    front=[p for p in range(P[0]) if os.path.exists(f'{L}/r2/mv/{pl}.p{p}.R.png') and (cv2.imread(f'{L}/r2/mv/{pl}.p{p}.R.png',0)[::4,::4]<128).mean()>.004]
    top=sorted(P,key=lambda p:-dark[p])[:2]; got=[P[0]]+top; n=8-len(got)
    for i in range(1,n+1):
        q=P[round(i*(len(P)-1)/(n+1))]
        while q in got: q=P[(P.index(q)+1)%len(P)]
        got.append(q)
    O[pl]=dict(title=front[-1:],eight=sorted(got),full=sorted([P[0],top[0],got[4],got[6]]),dense=top); print(pl,len(P),O[pl],{p:round(dark[p],3) for p in got},'front',front)
json.dump(O,open(L+'/r3/pick.json','w'))
