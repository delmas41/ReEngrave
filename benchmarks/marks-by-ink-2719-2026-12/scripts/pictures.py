"""two pictures for the manager: six printed dots his truth does not have; six dots of his where the ink shows none. Staff above and below, thin blue box."""
from marks import *
R=pickle.load(open('run.pkl','rb')); J=truth('bra',1)[1]
A=[(4,'78','Clarinet',0.0),(4,'70','Viola',2.5),(4,'78','Cello',0.0),(4,'76','Contrabass',2.5),(5,'86','Viola',0.0),(5,'86','Contrabass',0.0)]
B=[(4,'60','Bassoon',0.0),(4,'78','Timpani',2.5),(19,'355','Flute',1.0),(25,'480','Contrabass',0.0),(25,'481','Contrabass',0.0),(25,'475','Viola',1.5)]
def pan(p,bar,nm,t,b,hb,letter):
    d=prep('bra',p); sp=d['sp']; st=staves('bra',p); H,W=d['bw'].shape
    ks=[k for k in J if k[:2]==('bra',p) and J[k].get('bar')==bar and J[k].get('name')==nm][0]; s=st[(ks[2],ks[3])][0]; up=st.get((ks[2],ks[3]-1)); dn=st.get((ks[2],ks[3]+1))
    y0=int((up[0][0] if up and s[0]-up[0][-1]<14*sp else s[0]-7*sp)-1.6*sp); y1=int((dn[0][-1] if dn and dn[0][0]-s[-1]<14*sp else s[-1]+7*sp)+1.6*sp); y0,y1=max(0,y0),min(H,y1)
    cx=(hb[0]+hb[2])/2; x0=max(0,int(cx-9*sp)); x1=min(W,int(cx+9*sp)); im=cv2.cvtColor(((1-d['bw'][y0:y1,x0:x1])*255).astype(np.uint8),cv2.COLOR_GRAY2BGR); f=2.0; im=cv2.resize(im,None,fx=f,fy=f,interpolation=cv2.INTER_AREA if f<1 else cv2.INTER_LINEAR)
    g=int(.35*sp); q=b or (hb[0],hb[1],hb[2],hb[3]); a=(int((q[0]-g-x0)*f),int((q[1]-g-y0)*f)); z=(int((q[2]+g-x0)*f),int((q[3]+g-y0)*f)); cv2.rectangle(im,a,z,(220,120,0),2)
    bar_=np.full((54,im.shape[1],3),255,np.uint8); cv2.putText(bar_,'%s.  Brahms page %d, bar %s, %s'%(letter,p,bar,nm),(8,38),cv2.FONT_HERSHEY_SIMPLEX,1.05,(0,0,0),2); return np.vstack([bar_,im])
def grid(P,fn):
    w=max(p.shape[1] for p in P); rows_=[]
    for i in range(0,len(P),2):
        r=P[i:i+2]; h=max(p.shape[0] for p in r); rows_.append(np.hstack([cv2.copyMakeBorder(p,10,h-p.shape[0]+30,14,w-p.shape[1]+14,cv2.BORDER_CONSTANT,value=(255,255,255)) for p in r]))
    cv2.imwrite(fn,np.vstack(rows_)); print(fn,np.vstack(rows_).shape)
def heads_of(p,bar,nm,t):
    ev=written('bra',p); c=[e for e in ev if e['written'] and J.get(e['k'],{}).get('bar')==bar and J[e['k']].get('name')==nm and abs(e['t']-t)<.01]; e=c[0]; return (min(b[0] for b in e['bs']),min(b[1] for b in e['bs']),max(b[2] for b in e['bs']),max(b[3] for b in e['bs']))
import os; D='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af6bf10a8e1ff65b1/benchmarks/marks-by-ink-2719-2026-12/pictures/'; os.makedirs(D,exist_ok=True)
P=[]
for i,(p,bar,nm,t) in enumerate(A):
    q=[q for r in R if r[:2]==('bra',p) for k,q in r[3] if q['v']=='extra' and J.get(k[0],{}).get('bar')==bar and J[k[0]].get('name')==nm and abs(k[1]-t)<.01][0]; P.append(pan(p,bar,nm,t,q['b'],heads_of(p,bar,nm,t),'ABCDEF'[i]))
grid(P,D+'printed-dots-not-in-truth.png')
P=[pan(p,bar,nm,t,None,heads_of(p,bar,nm,t),'ABCDEF'[i]) for i,(p,bar,nm,t) in enumerate(B)]
grid(P,D+'truth-dots-not-in-print.png')
