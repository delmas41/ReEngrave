"""ROUND 1: is the same note (or chord) printed again beside it?  Two columns of one staff compared as PICTURES, staff's own edge line against edge line."""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from crop import page
import pickle,collections,numpy as np,cv2,json
S='/private/tmp/claude-501/s/856574397030/scratchpad/'
cols,lines,hosts=pickle.load(open(S+'probeEI/cols.pkl','rb'))
def edge(B,L,cx,side,sp):
    """the staff's own edge line at this x: the five lines matched to the ink within 4 spaces each side"""
    x0,x1=int(max(0,cx-4*sp)),int(cx+4*sp); best=None
    prof=B[int(L[0]-3*sp):int(L[-1]+3*sp),x0:x1].sum(1).astype(float); off=int(L[0]-3*sp)
    for d in range(-int(.7*sp),int(.7*sp)+1):
        s=sum(prof[int(round(y+d))-off-1:int(round(y+d))-off+2].sum() for y in L)
        if best is None or s>best[0]: best=(s,d)
    y=(L[0] if side<0 else L[-1])+best[1]
    # refine the edge line itself
    r=[(prof[int(round(y+k))-off-1:int(round(y+k))-off+2].sum(),-abs(k),k) for k in range(-int(.18*sp),int(.18*sp)+1)]
    return y+max(r)[2]
def patch(B,cx,ey,side,reach,sp,wx=1.0):
    """rows counted outward from the edge line (0.35 space inside it left out); columns about the head"""
    w=int(wx*sp); xs=np.arange(int(cx)-w,int(cx)+w+1); ys=(ey+side*np.arange(int(.35*sp),int(reach*sp))).astype(int)
    if ys.min()<0 or ys.max()>=B.shape[0] or xs[0]<0 or xs[-1]>=B.shape[1]: return None
    return B[np.ix_(ys,xs)]
def compare(P,Q,sp):
    """best overlap of Q laid over P for every up/down shift; returns shift (in spaces) and score list"""
    k=np.ones((3,3),np.uint8); Pd=cv2.dilate(P.astype(np.uint8),k); Qd=cv2.dilate(Q.astype(np.uint8),k); R={}
    H,W=P.shape; m=int(.25*sp)
    for dy in range(-int(1.1*sp),int(1.1*sp)+1):
        bb=0
        for dx in range(-m,m+1,2):
            a0,a1=max(0,dy),min(H,H+dy); b0=a0-dy; b1=a1-dy; c0,c1=max(0,dx),min(W,W+dx); d0=c0-dx; d1=c1-dx
            p=P[a0:a1,c0:c1]; q=Q[b0:b1,d0:d1]; pd=Pd[a0:a1,c0:c1]; qd=Qd[b0:b1,d0:d1]
            n=p.sum()+q.sum()
            if n<50: continue
            s=((p&(qd>0)).sum()+(q&(pd>0)).sum())/n*( (a1-a0)/H)**0.5
            bb=max(bb,s)
        R[dy/sp]=bb
    return R
