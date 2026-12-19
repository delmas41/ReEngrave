"""Round 3: a head read with the arc's claimed ink set aside. The claim is the PIPELINE's own trace (`arcs_system.trace_arc`) seeded from a
hand box on the arc (the stand-in for the detector's slur/tie box; the test data hold no arc boxes), on the page ink with the staff lines
removed where a column's run there is no thicker than a line (the stand-in for the cells' `image_no_staff`). Run from the repo root:
    python3 benchmarks/notehead-place-from-ink-2593-2026-12/micro/aside.py SUBJ x0,y0,x1,y1[;x0,y0,x1,y1...] [SUBJ boxes ...]"""
import sys, numpy as np
from table import *
from tools.omr.staged import head_place_ink as H2, arcs_system as AS

def no_staff(I, b):
    J=I.copy(); u=b['u']; L=nominal_lines(b); t=max(2,int(round(0.22*u)))
    for y in L:
        y0=int(round(y))-t; y1=int(round(y))+t
        for x in range(I.shape[1]):
            col=I[max(0,y0-2):y1+3,x]
            if not col.any(): continue
            ys=np.nonzero(I[y0:y1+1,x])[0]
            if len(ys)==0: continue
            a=y0+ys[0]; c=y0+ys[-1]
            while a>0 and I[a-1,x]: a-=1
            while c+1<I.shape[0] and I[c+1,x]: c+=1
            if c-a+1<=2*t+1: J[a:c+1,x]=False
    return J

def read(b, I, claimed=None):
    sp=b['u']; pool=ALL[(b['plate'],b['page'],staff_of(b))]; col=column_of(b,pool)
    xa=min(c['box'][0] for c in col); xb=max(c['box'][2] for c in col); L=local_lines(I,nominal_lines(b),sp,(xa+xb)/2)
    return H2.head_place(I,xa,xb,[(c['box'][1],c['box'][3]) for c in col],L,sp,others=others_of(b,pool,col),hollow=any(test.grp(c['cls'])=='hollow' for c in col),claimed=claimed)

a=sys.argv[1:]
for i in range(0,len(a),2):
    s=a[i]; boxes=[[float(v) for v in bx.split(',')] for bx in a[i+1].split(';')]
    b=[x for x in test.B if x['subj']==s][0]; I=ink(b['plate'],b['page']); u=b['u']
    cl=np.zeros_like(I); ncol=0
    for box in boxes:
        sub=(slice(int(box[1]-6*u),int(box[3]+6*u)),slice(int(box[0]-12*u),int(box[2]+12*u)))
        Ic=np.zeros_like(I); Ic[sub]=I[sub]
        J=no_staff(Ic,b)
        t=AS.trace_arc(J,box,u,x_min=box[0]-10*u,x_max=box[2]+10*u,raw=Ic)
        for x,(y0,y1) in (t or {}).get('points',{}).items(): cl[int(y0):int(y1)+1,int(x)]=True; ncol+=1
    r0=read(b,I); r1=read(b,I,cl)
    print('>>',s,'truth',test.truth.get((b['plate'],s)),'trace cols',ncol,'px claimed',int((I&cl).sum()))
    print('>>   after why:',[h for h in r1['hyp'] if h[0][0]==test.truth[(b['plate'],s)][0]][:2])
    print('>>   before:',r0.get('place'),r0.get('candidates'),r0['why'],'margin',r0['margin'])
    print('>>   after :',r1.get('place'),r1.get('candidates'),r1['why'],'margin',r1['margin'])
