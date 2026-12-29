# for right staccatos (dots): where does the dot ink stand at the written note? measure size & place on both publishers
import pickle,numpy as np,collections
from ink import *
from fractions import Fraction
rows,H=pickle.load(open('base.pkl','rb'))
def hosts(r,tol=.01):
    return [h for h in H.get((r['pl'],r['p'])+r['key'],[]) if h['kind']=='note' and h.get('box') and r['t'] is not None and h['onset'] is not None and abs(float(Fraction(h['onset']))-float(r['t']))<tol]
def near(r,h,Q,sp,maxd=3.0):
    b=h['box'];cx=(b[0]+b[2])/2;out=[]
    for q in Q:
        if abs(q['cx']-cx)>0.8*sp: continue
        d=(b[1]-q['b'][3])/sp if q['cy']<b[1] else (q['b'][1]-b[3])/sp if q['cy']>b[3] else None
        if d is None or d>maxd: continue
        out.append((d,'up' if q['cy']<b[1] else 'dn',(q['cx']-cx)/sp,q))
    return sorted(out,key=lambda t:t[0])
if __name__=='__main__':
    for pl in('bra','lit'):
        A=[];none=0;n=0
        for r in rows:
            if r['pl']!=pl or r['verdict']!='right' or r['wedge']: continue
            hs=hosts(r); pc=pieces(pl,r['p']); n+=1
            c=[x for h in hs for x in near(r,h,pc['P'],pc['sp']) if x[3]['w']>.2 and x[3]['h']>.2 and x[3]['fill']>.6]
            if not c: none+=1; continue
            A.append(min(c,key=lambda t:t[0]))
        f=lambda v:np.round(np.percentile(v,[2,10,50,90,98]),2)
        print(pl,'right dots',n,'no piece',none); 
        for k in('w','h','fill','area'): print('  ',k,f([a[3][k] for a in A]))
        print('   gap',f([a[0] for a in A]),'dx',f([a[2] for a in A]),'alone',np.mean([a[3]['alone'] for a in A]))
