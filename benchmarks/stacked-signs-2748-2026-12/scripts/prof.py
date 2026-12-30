"""per chord note: U(x), D(x), on(x) profile at the head's own height on the raster with the staff lines in (raw) or lifted (del)"""
from pop import *
import sys
def profile(n,raw=True):
    ink,staff=img(n['pub'],n['page']); sp=n['sp']; yy=int(round(n['y'])); h=int(3.6*sp)
    x0=int(n['lx']-3.2*sp); x1=int(n['lx']+0.05*sp)
    a=np.zeros((2*h+1,x1-x0),bool); s=ink[max(0,yy-h):yy+h+1,x0:x1]
    if not raw: s=s&~staff[max(0,yy-h):yy+h+1,x0:x1]
    a[max(0,h-yy):max(0,h-yy)+s.shape[0]]=s
    H,W=a.shape; c=max(1,int(round(0.06*sp))); w=np.zeros_like(a)
    for d in range(-c,c+1): w|=np.roll(a,d,1)
    k=int(.3*sp); core=a[h-k:h+k+1].mean(0)
    up=a[:h+1][::-1]; dn=a[h:]
    # longest unbroken run in the corridor from the head's height; bridging nothing
    def ext(m): 
        z=~m; f=np.where(z.any(0),z.argmax(0),m.shape[0]); return f/sp
    wU=ext(w[:h+1][::-1]); wD=ext(w[h:])
    # the run must be the column's own ink for at least 80 % of the way (corridor only carries small wobbles)
    return dict(x=(np.arange(W)+x0-n['lx'])/sp,core=core,U=np.where(core>=.6,wU,0),D=np.where(core>=.6,wD,0),a=a,sp=sp,h=h)
if __name__=='__main__':
    C=pickle.load(open(S+'cases.pkl','rb')); out=[]
    for i,n in enumerate(sorted(range(len(C)),key=lambda i:(C[i]['pub'],C[i]['page']))):
        p=profile(C[n]); q=profile(C[n],raw=False)
        out.append((n,dict(raw=p,lift=q)))
    pickle.dump(dict(out),open(S+'prof.pkl','wb')); print(len(out))
