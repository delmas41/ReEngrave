"""a dot that touches other ink: its ROUND PART, read where the whole piece is no dot. Only over or under a head; only touching its own head, a slur's end or a staff line."""
from marks import *
DBG=None
def arms(lo,cx,cy,rho,neutral=None):
    n=64; a=np.arange(n)*2*np.pi/n; X=np.clip((cx+rho*np.cos(a)).round().astype(int),0,lo.shape[1]-1);Y=np.clip((cy+rho*np.sin(a)).round().astype(int),0,lo.shape[0]-1); v=lo[Y,X]>0
    if v.all(): return 1.0,[(0,1.0)]
    s=int(np.nonzero(~v)[0][0]); v2=np.roll(v,-s); d=np.diff(np.concatenate([[0],v2.astype(int),[0]])); st=np.nonzero(d==1)[0];en=np.nonzero(d==-1)[0]
    return float(v.mean()),[(float(((u+w)/2+s)*360/n%360),float((w-u)/n)) for u,w in zip(st,en)]
ENDS=[]
def touching(d,P,lab,sta,D,ev,at=None):
    ENDS[:]=[z for o in gather(*at).get('page_arc',[]) if o.get('detail') and o['detail'].get('width_spaces',0)>=1.5 for z in o['detail'].get('ends',[])] if at else []
    nl,bw,sp,T,M=d['nl'],d['bw'],d['sp'],d['T'],d['M']; out=[]; r0=D/2*sp
    for e in ev:
        for up in(True,False):
            if (e['up'] if up else e['dn']) : continue           # head side only
            hx=e['Xt'] if up else e['Xb']; edge=e['T'] if up else e['B']; ya,yb=(int(edge-1.15*sp),int(edge+.12*sp)) if up else (int(edge-.12*sp),int(edge+1.15*sp)); xa,xb=int(hx-1.1*sp),int(hx+1.1*sp); pad=int(.4*sp)
            if ya-pad<0 or yb+pad>=nl.shape[0] or xa<0 or xb>=nl.shape[1]: continue
            lo=nl[ya-pad:yb+pad,xa:xb]; ln=M[ya-pad:yb+pad,xa:xb]; dt=cv2.distanceTransform(np.pad(lo,1),cv2.DIST_L2,5)[1:-1,1:-1]; mx=cv2.dilate(dt,np.ones((int(.35*sp)|1,int(.35*sp)|1),np.uint8)); ys,xs=np.nonzero((dt==mx)&(dt>=.72*r0)&(dt<=1.35*r0))
            best=None
            for y,x in zip(ys,xs):
                if not pad<=y<lo.shape[0]-pad or abs(x+xa-hx)>.36*sp: continue
                r=float(dt[y,x]); f,A=arms(lo&(1-ln),x,y,r*1.42+1)
                if f>.42 or len(A)>2: continue
                if len(A)==2:
                    g=abs(A[0][0]-A[1][0]);g=min(g,360-g)
                    if g>120: continue                    # ink runs through it: no end, no dot
                l=lab[y+ya-pad,x+xa]; X,Y,w,h,a=sta[l]
                if any(q['lab']==l and q.get('kind') and q.get('why')!='slur end' for q in P) and w<.7*sp and h<.8*sp and f==0: continue       # a mark of its own already
                X,Y,w,h,a=map(int,sta[l]); yy,xx=np.ogrid[-int(r):int(r)+1,-int(r):int(r)+1]; dk=(xx*xx+yy*yy)<=r*r*.8; m=M[y+ya-pad-int(r):y+ya-pad+int(r)+1,x+xa-int(r):x+xa+int(r)+1]
                online=float(m[dk].mean()); hb=min(e['bs'],key=lambda b:b[1]) if up else max(e['bs'],key=lambda b:b[3]); toward=90 if up else 270
                own_=(not A or (len(A)==1 and abs(A[0][0]-toward)<=32 and A[0][1]<=.30)) and X<=(hb[0]+hb[2])/2<=X+w and Y<=(hb[1]+hb[3])/2<=Y+h and r>=.84*r0 and online<=.3
                arc=any(abs(z[0]-(x+xa))<.9*sp and abs(z[1]-(y+ya-pad))<.7*sp for z in ENDS); free=online<=.12 and len(A)<=1 and r>=.84*r0 and ((w<=sp and h<=sp and online==0 and (not A or A[0][1]<=.16)) or (arc and (w>1.9*sp) and A and A[0][1]<=.17 and not own_))
                if DBG is not None: DBG.append((e['k'],e['t'],round(r/r0,2),[(int(a_),round(b_,2)) for a_,b_ in A],round(online,2),'%.1fx%.1f'%(w/sp,h/sp),round(((edge-(y+ya-pad)) if up else ((y+ya-pad)-edge))/sp-r/sp,2),bool(own_),bool(free)))
                if not(own_ or free): continue
                sc=(f,-r); ow=bool(own_)
                if best is None or sc<best[0]: best=(sc,x+xa,y+ya-pad,r,A,l,ow)
            if best:
                _,x,y,r,A,l,own=best; b=(int(x-r),int(y-r),int(x+r)+1,int(y+r)+1); X,Y,w,h,a=map(int,sta[l])
                q=dict(b=b,w=2*r/sp,h=2*r/sp,fill=.8,area=0,cx=float(x),cy=float(y),r=r/sp,ell=1.0,wt=1,wb=1,touch=1,online=0.0,lab=int(l),kind='dot',point=None,arms=A,part=True,host=e if own else None,big=(w/sp,h/sp),row=None)
                out.append(q)
    return out
if __name__=='__main__':
    c=collections.Counter(); KEEP=[]
    for pl,p in TRUTH:
        d=prep(pl,p); P,lab,sta=small(d); D=dotsize(P); ev=ready(written(pl,p),d['nl'],d['sp']); tr,J=truth(pl,p); st=tr.get('st',{})
        for q in P: q['kind']=kind(q,D)
        globals()['DBG']=[]; L=touching(d,P,lab,sta,D,ev,(pl,p))
        for z in DBG:
            j=J.get(z[0],{})
            if (pl,p,j.get('bar'),j.get('name')) in (('bra',5,'85','Cello'),('bra',4,'65','Horn'),('bra',5,'84','Cello')): print('DBG',z)
        for q in L:
            z=[c_ for c_ in owner(q,ev,d['sp'])][:1]
            if not z: continue
            e=z[0][2]; r=st.get((e['k'],e['t'])); v=r['verdict'] if r else 'extra' if e['written'] and J.get(e['k'],{}).get('marks') else 'nj'
            j=J.get(e['k'],{}); c[v]+=1; q.update(pl=pl,p=p,k=e['k'],v=v)
            if v not in('right','nj') and q['big'][0]*q['big'][1]>.9 or v=='extra': KEEP.append(q)
            if v=='extra': print(pl,p,j.get('bar'),j.get('name'),e['t'],'r/r0 %.2f'%(q['r']/(D/2)),'gap %.2f'%z[0][1][1],[(int(a),round(b,2)) for a,b in q['arms']],'piece %.1f x %.1f'%q['big'])
    print(c)
    from see import crop,sheet,J_
    sheet([crop(q['pl'],q['p'],q['cx'],q['cy'],200,220,1.8,[(q['b'],(0,150,0))],'%s%d %s %s'%(q['pl'][0],q['p'],J_(q['k']),q['v'])) for q in KEEP],9,'touch.png')
