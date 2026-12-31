"""EK: the head's own ink = the round ink at the box. Holes filled, strokes thinner than a head's body (lines, stems, slurs) opened away; the body the box looks at.
Returns every number, so a rule is chosen by looking, not here."""
import numpy as np,cv2
def thick(B):
    """the page's line thickness in px: commonest vertical run"""
    s=B[::1,::7]; d=np.diff(np.vstack([np.zeros((1,s.shape[1]),np.int8),s.astype(np.int8),np.zeros((1,s.shape[1]),np.int8)]),axis=0)
    cs=[]; 
    for c in range(s.shape[1]):
        a=np.nonzero(d[:,c]==1)[0]; b=np.nonzero(d[:,c]==-1)[0]; cs.append(b-a)
    r=np.concatenate(cs); return int(np.argmax(np.bincount(r[(r>1)&(r<25)])))
def fill(I,maxarea):
    n,l,st,_=cv2.connectedComponentsWithStats((~I).astype(np.uint8),connectivity=4); O=I.copy(); H,W=I.shape
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if a<=maxarea and x>0 and y>0 and x+w<W and y+h<H: O[l==i]=True
    return O
def body(B,box,sp,lt,disc=.5,reach=2.2,side=1.1,holes=.55):
    x0,y0,x1,y1=box; cx,cy=(x0+x1)/2,(y0+y1)/2; H,W=B.shape
    a0,b0=int(max(0,cx-(side+.7)*sp)),int(max(0,cy-reach*sp)); a1,b1=int(min(W,cx+(side+.7)*sp)),int(min(H,cy+reach*sp))
    I=B[b0:b1,a0:a1]; F=fill(I,holes*sp*sp)
    d=max(lt+3,int(round(disc*sp)))|1; k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d)); O=cv2.morphologyEx(F.astype(np.uint8),cv2.MORPH_OPEN,k)
    n,l,st,ce=cv2.connectedComponentsWithStats(O,connectivity=8); best=None
    bx=[int(max(0,x0-a0)),int(max(0,y0-b0)),int(x1-a0)+1,int(y1-b0)+1]
    for i in range(1,n):
        ov=int((l[bx[1]:bx[3],bx[0]:bx[2]]==i).sum())
        if ov and (best is None or ov>best[0]): best=(ov,i)
    if best is None: return None
    m=l==best[1]; ys,xs=np.nonzero(m); e=(a0+xs.min(),b0+ys.min(),a0+xs.max()+1,b0+ys.max()+1)
    return dict(e=tuple(float(v) for v in e),h=(e[3]-e[1])/sp,w=(e[2]-e[0])/sp,mid=(e[1]+e[3])/2,cen=b0+ys.mean(),area=m.sum()/sp/sp,mask=m,org=(a0,b0),cut=min(ys.min(),m.shape[0]-1-ys.max())<=0)
