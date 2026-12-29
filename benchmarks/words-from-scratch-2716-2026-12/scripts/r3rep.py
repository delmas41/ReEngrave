"""TEST on the old scores only (not in the frozen design): patterns from repeated ink the text reader misspells.
boxes of one score whose ink is the same mark (fit >= .80), 3 copies or more, are one word; its name is the list word nearest to all their spellings together."""
from r3lib import *; import sys,pickle,collections,time
from tools.omr import direction_lexicon as DL
from shape import ncc,NORM
from score2 import left
def ed(a,b):
    r=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        q=[i]
        for j,y in enumerate(b,1): q.append(min(r[j]+1,q[-1]+1,r[j-1]+(x!=y)))
        r=q
    return r[-1]
VOC=sorted({fold(q) for t in DL.TERMS for q in t.split() if len(fold(q))>=3 and fold(q).isalpha()}|{'piu','vcl'})
def reps(pl,exactC):
    c=[]
    for p in pages(pl):
        im,s=page(pl,p); sp=np.median([q['sp'] for q in meta(pl,p)['staves']])
        for w in d.A[pl,p]:
            f=fold(w['t']); b=w['b']; h=(b[3]-b[1])/sp
            if exact(w) or left(pl,p,w) or len(f)<3 or not .8<h<3.4 or sum(q.isalpha() for q in f)<2: continue
            m=min(ed(f,v)/max(len(v),len(f)) for v in VOC)
            if m>.5: continue
            x,lab,keep,_=pieces(im,s,b)
            if keep:
                t=crop(x,lab,keep)
                if t.shape[1]>=1.2*NORM: c.append((f,p,t))
    cl=[]
    for f,p,t in sorted(c,key=lambda q:-q[2].size):
        for g in cl:
            if abs(g[0][2].shape[1]-t.shape[1])<.2*g[0][2].shape[1] and ncc(g[0][2],t)[0]>.80: g.append((f,p,t)); break
        else: cl.append([(f,p,t)])
    out=[]; rep=[]
    for g in cl:
        if len(g)<3 or len({q[1] for q in g})<2: continue
        sc=sorted((np.mean([ed(f,v)/max(len(v),len(f)) for f,_,_ in g]),v) for v in VOC)
        ok=sc[0][0]<=.55 and sc[1][0]-sc[0][0]>=.10; rep.append((len(g),sc[:3],collections.Counter(q[0] for q in g).most_common(5),ok))
        if ok: out+=[(sc[0][1],p,t) for _,p,t in g]
    return out,rep,len(c)
if __name__=='__main__':
    use('free',['bra','lit'])
    for pl in('lit','bra'):
        C=pickle.load(open(f'{L}/r3/copies.free.{pl}.pkl','rb')); t=time.time(); X,rep,n=reps(pl,C); print(pl,'misspelled boxes',n,'groups',len(rep),round(time.time()-t,1))
        for r in sorted(rep,key=lambda r:-r[0]): print('  ',r[0],r[3],[(round(a,2),b) for a,b in r[1]],r[2])
        pickle.dump(X,open(f'{L}/r3/rep.{pl}.pkl','wb'))
