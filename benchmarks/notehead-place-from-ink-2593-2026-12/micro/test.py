import json, sys, collections, numpy as np
S='/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2593/'
A='/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/data_2593/'
B=json.load(open(S+'trace.json'))['boxes']
led=json.load(open(A+'ledger.json'))
INK={}
def ink(plate,page):
    k=(plate,page)
    if k not in INK:
        a=np.load(S+f'rgb_{plate}_{page}.npy'); INK[k]=(a[...,:3].mean(axis=2)<128)
    return INK[k]
def grp(c): return 'hollow' if ('Half' in c or 'Whole' in c) else ('black' if 'Black' in c else None)
# ---- truth for a box
truth={}   # subj -> (staff_pos, 'right'|'wrong', where)
for r in led['right']:
    if r['bt_kind']!='pitch' or r['staff_pos'] is None: continue
    for ob in r['own_boxes']:
        if ob.get('written') and any(w[1]==r['truth'] for w in ob['written']): truth[(r['plate'],ob['subj'])]=(r['staff_pos'],'right',r['where'])
heads=[b for b in B if grp(b['cls']) and b.get('pos') is not None and b.get('fate')=='written']
for r in led['lost']:
    if r['bt_kind']!='pitch' or r.get('loss')!='note one step off' or r['staff_pos'] is None: continue
    x0,y0,x1,y1=r['window']; u=r['u']; cx=(x0+x1)/2; cy=(y0+y1)/2; best=None
    for b in heads:
        if b['plate']!=r['plate'] or b['page']!=r['page']: continue
        bx=(b['box'][0]+b['box'][2])/2; by=(b['box'][1]+b['box'][3])/2
        if abs(bx-cx)<1.3*u and abs(by-cy)<1.2*u and abs(b['pos']-r['staff_pos'])<1.7 and any(w[1]==r['got'] for w in (b.get('written_as') or [])):
            d=abs(by-cy)
            if best is None or d<best[0]: best=(d,b)
    if best: truth[(r['plate'],best[1]['subj'])]=(r['staff_pos'],'wrong',r['where']+' '+r['truth']+' wrote '+r['got'])
# round 4: SETTLED by the owner (docs/DECISIONS.md 2026-12-15 "THE FOUR OBOE HEADS ON THE TOP LINE ARE F": "All F") -- the judged answer
# outranks bar truth: Oboes bars 18 and 32 (Litolff p2), the heads bar truth called G5 are F5 on the top line (step 0)
for _k,_v in list(truth.items()):
    if _k[0]=='litolff' and _v[1]=='wrong' and _v[2].startswith(('Oboes bar 18 ','Oboes bar 32 ')): truth[_k]=(0,'wrong',_v[2]+' [SETTLED F: All F]')
# ---- the measure
def measure(b, occ_thr=0.22, mask_px=None):
    I=ink(b['plate'],b['page']); x0,y0,x1,y1=b['box']; u=b['u']; hs=u/2; pos=b['pos']; yc=(y0+y1)/2; w=x1-x0
    H,W=I.shape; xa=max(0,int(round(x0)));xb=min(W,int(round(x1)))
    ya=int(max(0,yc-3.6*u)); yb=int(min(H,yc+3.6*u))
    win=I[ya:yb,xa:xb].copy()
    # stem columns: ink in >= 60% of the rows of a 2.2u stretch above the box top or below the box bottom
    t0=int(max(0,y0-2.4*u)); t1=int(max(0,y0-0.4*u)); b0=int(min(H,y1+0.4*u)); b1=int(min(H,y1+2.4*u))
    def stemcols(a0,a1):
        if a1-a0<8: return np.zeros(xb-xa,bool)
        return I[a0:a1,xa:xb].mean(axis=0)>=0.6
    sc=stemcols(t0,t1)|stemcols(b0,b1)
    sc=sc|np.roll(sc,1)|np.roll(sc,-1)
    keep=~sc
    if keep.sum()<0.5*len(keep): keep[:]=True
    frac=win[:,keep].mean(axis=1)
    occ=frac>=occ_thr
    m=mask_px if mask_px is not None else max(2.0,0.17*u)
    ys=np.arange(ya,yb); p=pos+(ys-yc)/hs
    near=np.abs(p-2*np.round(p/2))*hs<=m       # rows at a line or ledger-line height
    masked=near&(frac>=0.85)                   # ...and inked right across: a line (or the head on it)
    i0=int(round(yc))-ya
    cand=[i for i in range(max(0,int(y0)-ya),min(len(ys),int(y1)-ya+1)) if occ[i] and not masked[i]]
    if not cand: return None
    i=min(cand,key=lambda k:abs(k-i0))
    def walk(i,step):
        j=i; last=i
        while 0<=j+step<len(ys):
            j+=step
            if masked[j]: continue
            if occ[j]: last=j
            else: break
        return last
    top=walk(i,-1); bot=walk(i,1)
    pt=pos+(ys[top]-0.5-yc)/hs; pb=pos+(ys[bot]+0.5-yc)/hs
    return pt,pb
def newpos(b,**kw):
    r=measure(b,**kw)
    if r is None: return None,None,None
    pt,pb=r; Hh=pb-pt; mid=(pt+pb)/2
    if Hh<1.2 or Hh>9.5: return None,Hh,mid
    n=1 if Hh<3.3 else (2 if Hh<5.4 else (3 if Hh<7.4 else 4))
    cands=[mid+(2*k-(n-1)) for k in range(n)]
    c=min(cands,key=lambda c:abs(c-b['pos']))
    return c,Hh,mid
if __name__=='__main__':
    res=collections.Counter(); lines=collections.defaultdict(list); fr=collections.defaultdict(list)
    for b in heads:
        t=truth.get((b['plate'],b['subj']))
        if not t: continue
        g=grp(b['cls']); c,Hh,mid=newpos(b)
        tp,was,where=t
        if c is None: new='abstain'
        else:
            new='right' if round(c)==tp else 'wrong'; fr[(b['plate'],g)].append(abs(c-round(c)))
        res[(b['plate'],g,was,new)]+=1
        if was!=new and new!='abstain' or (was=='wrong' and new=='wrong') or '-v' in sys.argv:
            lines[(was,new)].append(f"   {b['plate']} p{b['page']} {where:34s} {g:6s} truth {tp:>3} box-centre {b['pos']:6.2f} -> ink {c if c is None else round(c,2)} (ink runs {None if Hh is None else round(Hh,2)} steps, middle {None if mid is None else round(mid,2)}) {b['subj']}")
    for pl in ('litolff','brahms'):
        for g in ('hollow','black'):
            row={k[2:]:v for k,v in res.items() if k[0]==pl and k[1]==g}
            print(f"{pl:8s}{g:7s} was right: stays right {row.get(('right','right'),0):4d}  GOES WRONG {row.get(('right','wrong'),0):3d}  no reading {row.get(('right','abstain'),0):3d} | was a step off: FIXED {row.get(('wrong','right'),0):3d}  still wrong {row.get(('wrong','wrong'),0):3d}  no reading {row.get(('wrong','abstain'),0):3d} | median distance from a line or space {np.median(fr[(pl,g)]) if fr[(pl,g)] else float('nan'):.2f}")
    for k in (('right','wrong'),('wrong','right'),('wrong','wrong')):
        if '-q' in sys.argv and k!=('wrong','right') : 
            print('\n',k,len(lines[k])); continue
        print('\n',k,len(lines[k])); print('\n'.join(lines[k][:60]))
