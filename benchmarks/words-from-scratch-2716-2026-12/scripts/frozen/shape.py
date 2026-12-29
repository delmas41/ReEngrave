"""words by shape: molds = mean of a score's own clean copies (read exactly by today's reader), per word and per type style; slid over the page (staff lines out), 24 px a space.
Molds for a page come from the OTHER pages of the score only."""
import json,cv2,numpy as np,pickle,collections,sys
from opt import L,PAGES,staves
NORM=16.0
W=json.load(open(L+'/r2/words.json')); IM={}
def page(pl,p,pic='N'):
    if (pl,p,pic) not in IM:
        im=cv2.imread(f'{L}/r2/{pl}.p{p}.{pic}.png',0); s=NORM/np.median([q['sp'] for q in staves(pl,p)]); IM[pl,p,pic]=(255-cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),s)
    return IM[pl,p,pic]
def trim(pl,p,b,toks):
    """the word's own ink inside its box: rows/cols bounds of the letter pieces (dynamic letters at the ends cut off by the gap)"""
    im,s=page(pl,p); x0,y0,x1,y1=[int(round(v*s)) for v in b]; c=im[max(0,y0-2):y1+3,max(0,x0-2):x1+3]; m=(c>90).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(m,8); keep=[i for i in range(1,n) if st[i][4]>=6 and st[i][0]>0 and st[i][0]+st[i][2]<m.shape[1] and st[i][3]<2.4*NORM]
    if not keep: return None
    k=np.isin(lab,keep); ys,xs=np.where(k); return np.where(cv2.dilate(k.astype(np.uint8),np.ones((3,3)))>0,c,0)[ys.min():ys.max()+1,xs.min():xs.max()+1]
def ncc(a,b):
    """best alignment of b on a (padded)"""
    P=6; H=max(a.shape[0],b.shape[0])+2*P; Wd=max(a.shape[1],b.shape[1])+2*P; A=np.zeros((H,Wd),np.float32); A[P:P+a.shape[0],P:P+a.shape[1]]=a
    r=cv2.matchTemplate(cv2.GaussianBlur(A,(0,0),1),cv2.GaussianBlur(b.astype(np.float32),(0,0),1),cv2.TM_CCOEFF_NORMED); _,v,_,xy=cv2.minMaxLoc(r); return v,xy[0]-P,xy[1]-P
def molds(pl,skip,minc=2):
    by=collections.defaultdict(list)
    for w in W:
        if w['pl']!=pl or w['p']==skip or w['st']!='ok' or len(w['toks'])!=1 and w['toks']!=['sempre','piu'] and w['toks'][:1]!=['poco']: continue
        if any(q in w.get('txt','').split() for q in('p','P','Pp','f')) and w['toks'][0] not in('sempre',): continue
        t=trim(pl,w['p'],w['box'],w['toks'])
        if t is not None: by[' '.join(w['toks'])].append(t)
    out=[]
    for k,cs in by.items():
        cl=[]
        for c in sorted(cs,key=lambda q:-q.size):
            for g in cl:
                if abs(g[0].shape[1]-c.shape[1])<.25*g[0].shape[1] and ncc(g[0],c)[0]>.72: g.append(c); break
            else: cl.append([c])
        for g in cl:
            if len(g)<minc: continue
            r=sorted(g,key=lambda q:q.size)[len(g)//2]; acc=np.zeros((r.shape[0]+4,r.shape[1]+4),np.float32); n=0
            for c in g:
                v,dx,dy=ncc(r,c); 
                if v<.6: continue
                x,y=dx+2,dy+2; X0,Y0=max(0,x),max(0,y); X1,Y1=min(acc.shape[1],x+c.shape[1]),min(acc.shape[0],y+c.shape[0])
                acc[Y0:Y1,X0:X1]+=c[Y0-y:Y1-y,X0-x:X1-x]; n+=1
            m=acc/max(1,n); ys,xs=np.where(m>60); out.append((k,m[ys.min():ys.max()+1,xs.min():xs.max()+1],len(g)))
    return out
def scan(pl,p,M,cut=.6,pic='N'):
    im,s=page(pl,p,pic); A=cv2.GaussianBlur(im.astype(np.float32),(0,0),1); hits=[]
    for k,m,n in M:
        t=cv2.copyMakeBorder(m,2,2,2,2,cv2.BORDER_CONSTANT,value=0); t=cv2.GaussianBlur(t.astype(np.float32),(0,0),1); r=cv2.matchTemplate(A,t,cv2.TM_CCOEFF_NORMED)
        while True:
            _,v,_,(x,y)=cv2.minMaxLoc(r)
            if v<cut: break
            hits.append(dict(k=k,v=float(v),b=[x/s,y/s,(x+t.shape[1])/s,(y+t.shape[0])/s],ink=float(m.sum()))); r[max(0,y-6):y+7,max(0,x-10):x+11]=-1
    # one mark one word: the shape that explains most ink at near the best likeness
    hits.sort(key=lambda h:-(h['v']*(1+.0*h['ink']))); keep=[]
    for h in sorted(hits,key=lambda h:-(h['v']+.12*np.log10(h['ink']))):
        if all(not over(h['b'],q['b'])>.3 for q in keep): keep.append(h)
        else:
            q=max(keep,key=lambda q:over(h['b'],q['b'])); 
            if h['k']!=q['k'] and h['v']>q.get('riv',(0,))[0]: q['riv']=(h['v'],h['k'])
    return keep
def over(a,b):
    ix=min(a[2],b[2])-max(a[0],b[0]); iy=min(a[3],b[3])-max(a[1],b[1]); return ix*iy/min((a[2]-a[0])*(a[3]-a[1]),(b[2]-b[0])*(b[3]-b[1])) if ix>0 and iy>0 else 0
if __name__=='__main__':
    import time
    R={}
    for pl,p in PAGES:
        t=time.time(); M=molds(pl,p); h=scan(pl,p,M,.55); R[pl,p]=h; print(pl,p,'molds',[(k,n) for k,_,n in M],'hits',len(h),round(time.time()-t,1),flush=True)
    pickle.dump(R,open(L+'/r2/shape.pkl','wb'))
