"""2.719 dry reader, accents: two straight strokes, apart on the left, running together to one point on the right, paper between them and around them.
Nothing is learnt from a page: the shape is drawn from the wording, in staff spaces and the page's own line thickness."""
from marks import *
import sys
from multiprocessing import Pool
def masks(w,h,t,k):
    """stroke up, stroke down, paper between, paper outside, ink just past the open end; w,h,t in px at scale k; apex at right middle"""
    P=int(.45*k*1)+t; W,H=int(w)+2*P,int(h)+2*P; ax,ay=P+w,P+h/2; Y,X=np.mgrid[0:H,0:W].astype(np.float32)
    def seg(x0,y0,x1,y1):
        L=np.hypot(x1-x0,y1-y0); u=((X-x0)*(x1-x0)+(Y-y0)*(y1-y0))/L; v=np.abs((X-x0)*(y1-y0)-(Y-y0)*(x1-x0))/L; return u,v,L
    ua,va,L=seg(P,P,ax,ay); ub,vb,_=seg(P,P+h,ax,ay); c=max(.6,t*.3)
    up=(va<=c)&(ua>=0)&(ua<=L*.93); dn=(vb<=c)&(ub>=0)&(ub<=L*.93)
    ina=(X>=P)&(X<=P+w*.62)&(np.abs(Y-ay)<(h/2*(1-(X-P)/w))-t*.95)
    out=(X>=P)&(X<=P+w*.85)&(np.abs(Y-ay)>(h/2*(1-(X-P)/w))+t*1.25)&(np.abs(Y-ay)<(h/2*(1-(X-P)/w))+t*1.25+.22*k)
    nose=(X>ax+t*1.1)&(X<ax+t*1.1+.25*k)&(np.abs(Y-ay)<.2*k)
    ea=(va<=c)&(ua<-.2*k)&(ua>-.42*k); eb=(vb<=c)&(ub<-.2*k)&(ub>-.42*k)
    return [m.astype(np.float32)/max(1,m.sum()) for m in(up,dn,ina,out,nose,ea,eb)],(P,W,H)
def find(d,thr=.80):
    sp=d['sp']; k=12.0; f=k/sp; rs=lambda a:cv2.resize(a.astype(np.float32),None,fx=f,fy=f,interpolation=cv2.INTER_AREA)
    B=(rs(d['bw'])>.42).astype(np.float32); N=(rs(d['nl'])>.42).astype(np.float32); B=cv2.dilate(B,np.ones((2,2),np.uint8)); t=max(1.6,d['T']*f); C=[]
    for w in(1.5,1.75,2.05):
        for h in(.75,.9,1.05):
            M,(P,W,H)=masks(w*k,h*k,t,k); g=lambda I,m:cv2.filter2D(I,-1,m,anchor=(0,0),borderType=cv2.BORDER_CONSTANT)
            a,b=g(B,M[0]),g(B,M[1]); cov=np.minimum(a,b)
            i,o,n=g(N,M[2]),g(N,M[3]),g(N,M[4]); s=cov-.9*i-.45*o-.25*n
            dl=cv2.dilate(s,np.ones((3,3),np.uint8)); ys,xs=np.nonzero((s==dl)&(s>.62)&(cov>.8))
            if not len(ys): continue
            na,nb=g(cv2.dilate(N,np.ones((2,2),np.uint8)),M[0]),g(cv2.dilate(N,np.ones((2,2),np.uint8)),M[1])
            ea,eb=g(B,M[5]),g(B,M[6])
            for y,x in zip(ys,xs): C.append(dict(lift=float(min(na[y,x],nb[y,x])),s=float(s[y,x]),cov=float(cov[y,x]),inn=float(i[y,x]),out=float(o[y,x]),nose=float(n[y,x]),ext=float(min(ea[y,x],eb[y,x])),w=w,h=h,b=(int((x+P)/f),int((y+P)/f),int((x+P+w*k)/f),int((y+P+h*k)/f))))
    C.sort(key=lambda c:-(c['s']+.12*c['w']+.05*c['h'])); K=[]
    n,lab,sta,_=cv2.connectedComponentsWithStats(d['nl'],connectivity=8); small_=np.array([int(a[2]<=2.7*sp and a[3]<=1.7*sp) for a in sta]); small_[0]=0
    for c in C:
        c['cx']=(c['b'][0]+c['b'][2])/2;c['cy']=(c['b'][1]+c['b'][3])/2
        if c['lift']>=.45 and not any(abs(c['cx']-q['cx'])<.2*sp and abs(c['cy']-q['cy'])<.15*sp for q in K):
            x0,y0,x1,y1=c['b']; z=lab[max(0,y0):y1,max(0,x0):x1]; m=z>0; c['own']=float(small_[z][m].mean()) if m.any() else 0; ids,ct=np.unique(z[m],return_counts=True); c['np']=int((ct>.05*m.sum()).sum()); c['ink']=float(m.mean()); K.append(c)
    return K
def ownacc(q,ev,sp):
    c=[]
    for e in ev:
        lo,hi=min(e['Xs']),max(e['Xs'])
        for up in(True,False):
            edge=e['T'] if up else e['B']; st=e['up'] if up else e['dn']
            if (q['cy']>edge if up else q['cy']<edge): continue
            dx=max(lo-q['cx'],q['cx']-hi,0)/sp; end=edge; z='head'
            if st: dx=min(dx,abs(st[1]-q['cx'])/sp); end=st[2]; z='tip'
            g=((end-q['b'][3]) if up else (q['b'][1]-end))/sp
            if g<-.6 : z='stem'; g=min(((edge-q['b'][3]) if up else (q['b'][1]-edge))/sp,99)
            if dx>.95 or g>4.5: continue
            c.append((max(g,0)+1.2*dx+(1.3 if z!='head' else 0),z,round(g,2),round(dx,2),e,up))
    c.sort(key=lambda t:t[0]); return c
def one(a):
    pl,p=a; d=prep(pl,p); sp=d['sp']; ev=ready(written(pl,p),d['nl'],sp); tr,J=truth(pl,p); at=tr.get('accent',{}); out=[]
    from refuse import text_at
    for q in find(d):
        o=ownacc(q,ev,sp); q.update(pl=pl,p=p,k=None,t=None,v='no note',word=text_at(q['cx'],q['cy'],dict(pl=pl,p=p)))
        if o:
            z=o[0]; e=z[4]; q.update(k=e['k'],t=e['t'],zone=z[1],gap=z[2],dx=z[3],over=z[5]); r=at.get((e['k'],e['t'])); q['v']=r['verdict'] if r else 'head not written' if not e['written'] else 'extra' if J.get(e['k'],{}).get('marks') else 'not judged'
        out.append(q)
    return pl,p,out,at
if __name__=='__main__':
    PG=[(z.split(':')[0],int(z.split(':')[1])) for z in sys.argv[1].split(',')] if len(sys.argv)>1 else TRUTH
    with Pool(4) as po: R=po.map(one,PG,chunksize=1)
    pickle.dump(R,open('accent.pkl','wb')); J=truth('bra',1)[1]
