# One refinement only. The rule under test, as a musician would say it:
#   a head in a space stays between its two lines; a head on a line shows on BOTH sides of its line.
#   A stack read "in the spaces" with head ink hanging under its lowest line (and none above its top line) is on the lines below; and the mirror cases.
import json, sys, collections, numpy as np
sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad/inkpos')
from test import B, truth, ink, grp, heads
T_K=float(sys.argv[1]) if len(sys.argv)>1 and sys.argv[1][0].isdigit() else 0.35
t_K=0.16
bykey=collections.defaultdict(list)
for b in heads: bykey[(b['plate'],b['page'],tuple(b['key'][:2]))].append(b)
def stacks(bs):
    par=list(range(len(bs)))
    def f(i):
        while par[i]!=i: par[i]=par[par[i]]; i=par[i]
        return i
    for i in range(len(bs)):
        for j in range(i+1,len(bs)):
            a,c=bs[i]['box'],bs[j]['box']; ov=min(a[2],c[2])-max(a[0],c[0]); w=min(a[2]-a[0],c[2]-c[0])
            if ov>=0.5*w and 0.9<=abs(bs[i]['pos']-bs[j]['pos'])<=2.7: par[f(i)]=f(j)
    g=collections.defaultdict(list)
    for i,b in enumerate(bs): g[f(i)].append(b)
    return list(g.values())
def base(b):
    t=truth.get((b['plate'],b['subj']))
    return t[0] if (t and t[1]=='right') else round(b['pos'])
ALLB=collections.defaultdict(list)
for o in B: ALLB[(o['plate'],o['page'])].append(o)
res=collections.Counter(); out=collections.defaultdict(list)
for k,bs in bykey.items():
    I=ink(k[0],k[1]); H,W=I.shape
    for st in stacks(bs):
        st=sorted(st,key=lambda b:b['pos']); r=[base(b) for b in st]
        scored=[(b,truth[(b['plate'],b['subj'])]) for b in st if (b['plate'],b['subj']) in truth]
        if not scored: continue
        g='hollow' if any(grp(b['cls'])=='hollow' for b in st) else 'black'
        def tally(shift,why):
            for b,t in scored:
                was=t[1]; new_ok=(base(b)+shift==t[0]); new='right' if new_ok else 'wrong'
                res[(k[0],g,was,new,'moved' if shift else 'kept')]+=1
                if shift or was=='wrong':
                    out[(was,new)].append(f"   {k[0]} p{k[1]} {t[2]:34s} {g:6s} stack of {len(st)} read {r} truth {t[0]:>3} shift {shift:+d}  {why}")
        if min(r)<-1 or max(r)>9 or len(set(x%2 for x in r))>1 or len(set(r))<len(r): tally(0,'not judged (outside the staff, mixed, or two boxes one place)'); continue
        u=st[0]['u']; hs=u/2
        yof=lambda p: float(np.mean([ (b['box'][1]+b['box'][3])/2 + (p-b['pos'])*hs for b in st ]))
        xa=max(0,int(round(min(b['box'][0] for b in st)))); xb=min(W,int(round(max(b['box'][2] for b in st))))
        ytop=min(b['box'][1] for b in st); ybot=max(b['box'][3] for b in st)
        def stemcols(a0,a1):
            a0=int(max(0,a0)); a1=int(min(H,a1))
            return I[a0:a1,xa:xb].mean(axis=0)>=0.6 if a1-a0>=8 else np.zeros(xb-xa,bool)
        sc=stemcols(ytop-2.6*u,ytop-0.9*u)|stemcols(ybot+0.9*u,ybot+2.6*u); sc=sc|np.roll(sc,1)|np.roll(sc,-1)
        keep=~sc
        if keep.sum()<0.5*len(keep): keep[:]=True
        ya=int(max(0,yof(min(r)-4))); yb=int(min(H,yof(max(r)+4)))
        frac=I[ya:yb,xa:xb][:,keep].mean(axis=1); occ=frac>=0.25
        def zone(L):
            yl=yof(L)-ya; rows=[i for i in range(max(0,int(yl-0.22*u)),min(len(frac),int(yl+0.22*u)+2)) if frac[i]>=0.8]
            return (min(rows),max(rows)) if rows else (int(round(yl))-1,int(round(yl))+1)
        def run(i,step):
            n=0
            while 0<=i<len(occ) and occ[i] and n<u: n+=1; i+=step
            return n
        odd=(r[0]%2==1)
        la,_=zone(min(r)-1 if odd else min(r)); _,lb=zone(max(r)+1 if odd else max(r))
        above=run(la-1,-1); below=run(lb+1,1); T=T_K*u; t=t_K*u
        ids={b['subj'] for b in st}; yt=yof(min(r)-1 if odd else min(r)); ybm=yof(max(r)+1 if odd else max(r)); wst=xb-xa
        def beside(o):
            if o['plate']!=k[0] or o['page']!=k[1] or o['subj'] in ids: return False
            ox0,oy0,ox1,oy1=o['box']; oc=(oy0+oy1)/2
            if min(ox1,xb)-max(ox0,xa) < 0.25*wst: return False
            return (yt-1.6*u<=oc<=yt-0.25*u) or (ybm+0.25*u<=oc<=ybm+1.6*u)
        nb=[o['cls'] for o in ALLB.get((k[0],k[1]),[]) if beside(o)]
        if nb: tally(0,'not judged: another boxed mark printed against it ('+nb[0]+')'); continue
        why=f"ink above the top line {above/u:.2f} sp, under the bottom line {below/u:.2f} sp"
        if odd: shift = 1 if (below>=T and above<=t) else (-1 if (above>=T and below<=t) else 0)
        else:   shift = -1 if (below<=t and above>=T) else (1 if (above<=t and below>=T) else 0)
        tally(shift,why)
for pl in ('litolff','brahms'):
    for g in ('hollow','black'):
        c=lambda was,new,mv: res.get((pl,g,was,new,mv),0)
        print(f"{pl:8s}{g:7s} read right: left alone {c('right','right','kept'):4d}  MOVED AND NOW WRONG {c('right','wrong','moved'):3d} | a step off: FIXED {c('wrong','right','moved'):3d}  moved the wrong way {c('wrong','wrong','moved'):3d}  left alone {c('wrong','wrong','kept'):3d}")
for kk in (('right','wrong'),('wrong','right'),('wrong','wrong')):
    print('\n',kk,len(out[kk])); print('\n'.join(out[kk][:40]))
