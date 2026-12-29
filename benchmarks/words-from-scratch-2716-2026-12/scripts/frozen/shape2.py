"""shape reader over the whole movement: molds from every page the score has (never the page under test), copies = the night's exactly-read words"""
import json,cv2,numpy as np,pickle,collections,sys,os,re,glob
import shape as S0
from shape import ncc,over,NORM,L
fold=lambda t:re.sub('[^a-z0-9]','',t.lower().replace('ù','u').replace('ì','i').replace('é','e').replace('ç','c').replace('è','e'))
PG={}; MV=L+'/r2/mv/'
def pages(pl): return sorted(int(re.search(r'p(\d+)\.pkl',f).group(1)) for f in glob.glob(f'{MV}{pl}.p*.pkl'))
def meta(pl,p):
    if (pl,p) not in PG: PG[pl,p]=pickle.load(open(f'{MV}{pl}.p{p}.pkl','rb'))
    return PG[pl,p]
IM={}
def page(pl,p,pic='N'):
    im=cv2.imread(f'{MV}{pl}.p{p}.{pic}.png',0); s=NORM/np.median([q['sp'] for q in meta(pl,p)['staves']]); return 255-cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA),s
def pieces(im,s,b):
    x0,y0,x1,y1=[int(round(v*s)) for v in b]; ox,oy=max(0,x0-2),max(0,y0-2); c=im[oy:y1+3,ox:x1+3]; m=(c>90).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(m,8)
    return c,lab,[i for i in range(1,n) if st[i][4]>=6 and st[i][0]>0 and st[i][0]+st[i][2]<m.shape[1] and st[i][3]<2.4*NORM],st
def crop(c,lab,k):
    k=np.isin(lab,k); ys,xs=np.where(k); return np.where(cv2.dilate(k.astype(np.uint8),np.ones((3,3)))>0,c,0)[ys.min():ys.max()+1,xs.min():xs.max()+1]
SINGLE=None
def copies(pl):
    """single words, and each word of a phrase cut at its widest gaps (count of gaps = count of words - 1; a leading/closing dynamic letter goes the same way)"""
    f=f'{L}/r2/copies.{pl}.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    from tools.omr import direction_lexicon as DL
    out=[]
    for p in pages(pl):
        im,s=page(pl,p)
        for t,b,sub in meta(pl,p)['words']:
            t=re.sub(r'\ba\.? ?2\b\.?','a2',t); tk=[q for q in (fold(x) for x in t.split()) if q]
            if tk!=['a2'] and not all(q in DL.TERMS or q in DL._DYNAMIC_LETTERS or q in DL.CONNECTIVE or q=='a' for q in tk): continue
            c,lab,keep,st=pieces(im,s,b)
            if not keep: continue
            it=sorted([(st[i][0],st[i][0]+st[i][2],i) for i in keep]); 
            if len(tk)==1:
                if tk[0] in DL._DYNAMIC_LETTERS or len(tk[0])<2: continue
                out.append((tk[0],p,crop(c,lab,keep))); continue
            gaps=[]; r=it[0][1]
            for j in range(1,len(it)): gaps.append((it[j][0]-r,j)); r=max(r,it[j][1])
            cut=sorted(j for g,j in sorted(gaps,reverse=True)[:len(tk)-1]); g=[a for a,_ in sorted(gaps,reverse=True)]
            if len(cut)!=len(tk)-1 or g[len(tk)-2]<.3*NORM: continue
            seg=[it[a:b2] for a,b2 in zip([0]+cut,cut+[len(it)])]
            for q,sg in zip(tk,seg):
                if len(q)>1 and q not in DL._DYNAMIC_LETTERS: out.append((q,p,crop(c,lab,[i for *_,i in sg])))
    pickle.dump(out,open(f,'wb')); return out
def molds(pl,skip,minc=2,allc=None):
    by=collections.defaultdict(list)
    for k,p,t in allc or copies(pl):
        if p!=skip and t.shape[1]>5: by[k].append(t)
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
            for c in g[:30]:
                v,dx,dy=ncc(r,c)
                if v<.6: continue
                x,y=dx+2,dy+2; X0,Y0=max(0,x),max(0,y); X1,Y1=min(acc.shape[1],x+c.shape[1]),min(acc.shape[0],y+c.shape[0]); acc[Y0:Y1,X0:X1]+=c[Y0-y:Y1-y,X0-x:X1-x]; n+=1
            m=acc/max(1,n); ys,xs=np.where(m>60); out.append((k,m[ys.min():ys.max()+1,xs.min():xs.max()+1],len(g)))
    # a mold much narrower than the same word's main mold is a cut piece of it, not the word
    main={}
    for k,m,n in out:
        if n>main.get(k,(0,0))[0]: main[k]=(n,m.shape[1])
    out=[(k,m,n) for k,m,n in out if m.shape[1]>=.75*main[k][1]]
    # a mold that is another word's mold under a wrong name (a misread copy) is dropped: the name with fewer copies goes
    drop=set()
    for i,a in enumerate(out):
        for j,b in enumerate(out):
            if i<j and a[0]!=b[0] and abs(a[1].shape[1]-b[1].shape[1])<4 and ncc(a[1],b[1])[0]>.85: drop.add(i if a[2]<b[2] else j)
    return [m for i,m in enumerate(out) if i not in drop]
def scan(pl,p,M,cut=.55,pic='N'):
    im,s=page(pl,p,pic); A=cv2.GaussianBlur(im.astype(np.float32),(0,0),1); hits=[]
    for k,m,n in M:
        t=cv2.GaussianBlur(cv2.copyMakeBorder(m,2,2,2,2,cv2.BORDER_CONSTANT,value=0).astype(np.float32),(0,0),1); r=cv2.matchTemplate(A,t,cv2.TM_CCOEFF_NORMED)
        for _ in range(200):
            _,v,_,(x,y)=cv2.minMaxLoc(r)
            if v<cut: break
            hits.append(dict(k=k,v=float(v),n=n,b=[x/s,y/s,(x+t.shape[1])/s,(y+t.shape[0])/s],ink=float(m.sum()))); r[max(0,y-6):y+7,max(0,x-10):x+11]=-1
    keep=[]
    for h in sorted(hits,key=lambda h:-(h['v']+.12*np.log10(h['ink']))):
        o=[q for q in keep if over(h['b'],q['b'])>.3]
        if not o: keep.append(h)
        else:
            q=o[0]
            if h['k']!=q['k'] and h['v']>q.get('riv',(0,))[0]: q['riv']=(h['v'],h['k'])
    return keep
if __name__=='__main__':
    out,pic,which=sys.argv[1:4]; R={}
    from opt import PAGES
    for pl in('lit','bra'):
        C=copies(pl)
        for p in pages(pl):
            if which=='truth' and (pl,p) not in PAGES: continue
            R[pl,p]=scan(pl,p,molds(pl,p,allc=C),pic=pic); print(out,pl,p,flush=True)
    pickle.dump(R,open(f'{L}/r2/{out}.pkl','wb')); print('DONE',out)
