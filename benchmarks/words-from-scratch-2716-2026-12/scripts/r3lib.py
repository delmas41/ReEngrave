"""the FROZEN round-2 design (frozen/design5.py, shape2.py, score2.py) fed with another text reader or another score. nothing here changes a setting.
arm 'mac': first reader = Apple (untouched page, pieces), second = Tesseract (untouched page, half size, words of 4+ letters)
arm 'free': the same design with Tesseract (staff lines out, gaps) in Apple's place"""
import pickle,glob,re,os,collections,numpy as np
import opt,shape2,score2,design5 as d
from shape2 import meta,page,pieces,crop,molds,scan,fold
from score2 import exact,join,ov
L=opt.L
def pages(pl): return sorted(int(re.search(r'p(\d+)\.pkl',f).group(1)) for f in glob.glob(f'{L}/r2/mv/{pl}.p*.pkl') if meta(pl,int(re.search(r'p(\d+)\.pkl',f).group(1)))['staves'])
st=lambda pl,p:[dict(q) for q in meta(pl,p)['staves']]
opt.staves=score2.staves=d.staves=st
def rd(w,pl,p):
    f=f'{L}/r3/read/{w}.{pl}.p{p}.pkl'; return pickle.load(open(f,'rb'))['r'] if os.path.exists(f) else None
ARM=dict(mac=('V','T'),free=('G','T'))
def use(arm,pls):
    a,b=ARM[arm]; d.A.clear(); d.T_.clear(); d.SH.clear(); d.SB.clear()
    for pl in pls:
        for p in pages(pl):
            x=rd(a,pl,p); y=rd(b,pl,p)
            if x is not None and y is not None: d.A[pl,p]=x; d.T_[pl,p]=y
        f=f'{L}/r3/shape.{arm}.{pl}.pkl'
        if os.path.exists(f): d.SH.update(pickle.load(open(f,'rb')))
        f=f'{L}/r3/second.{arm}.{pl}.pkl'
        if os.path.exists(f): d.SB.update(pickle.load(open(f,'rb')))
def sure(pl,p,minlen=0):
    sp=np.median([q['sp'] for q in meta(pl,p)['staves']]); r=[]
    for src,D in((0,d.A),(1,d.T_)):
        for w in join(D[pl,p],sp):
            e=exact(w)
            if src and not any(len(q)>=4 for q in e): continue
            if e and not score2.left(pl,p,w) and not any(ov(w['b'],q[1])>.3 for q in r): r.append((e,w['b'],w['t']))
    return r
def copies(pl):
    out=[]
    for p in pages(pl):
        if (pl,p) not in d.A: continue
        im,s=page(pl,p)
        for e,b,t in sure(pl,p):
            if len(e)!=1 or len(e[0])<2 or fold(t)!=e[0]: continue
            c,lab,keep,_=pieces(im,s,b)
            if keep: out.append((e[0],p,crop(c,lab,keep)))
    return out
