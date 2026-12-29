"""every printed word on the list: whose is it by his truth -- the staff above the gap or the staff below? and which bar holds its first letter / its centre?"""
import json,collections,re
from opt import L,PAGES,staves
W=json.load(open(L+'/r2/words_x.json')); ED={'bra':'imslp317803','lit':'imslp575951'}; T=collections.defaultdict(collections.Counter); ex=collections.defaultdict(list); B=collections.Counter()
norm=lambda s:re.sub('[^a-z0-9]','',s.lower())
for pl,p in PAGES:
    tr={}
    S=sorted(staves(pl,p),key=lambda s:s['top']); loc=collections.Counter(); key={}
    sys_=-1; last=None
    for s in S:
        if s['sys']!=last: sys_+=1; n=0; last=s['sys']
        key[s['i']]=(sys_,n); n+=1
    bars=json.load(open(f'data/hand-truth/bars/{ED[pl]}/{p}.json'))['bars']
    for b in bars:
        q=b['place']; tr.setdefault((q['system'],q['staff']),[]).append((q['cell_box_page_px'],b.get('marks') or '',q['bar']))
    def marks(k,x):
        for bx,m,n in tr.get(k,[]):
            if bx[0]<=x<bx[2]: return [norm(t.split('@')[0]) for t in m.split()],n
        return None,None
    for w in W:
        if (w['pl'],w['p'])!=(pl,p): continue
        y=(w['box'][1]+w['box'][3])/2; up=[s for s in S if (s['top']+s['bottom'])/2<y]; dn=[s for s in S if (s['top']+s['bottom'])/2>=y]
        a=up[-1] if up else None; b=dn[0] if dn else None
        if a and b and a['sys']!=b['sys']: 
            if y-a['bottom']<b['top']-y: b=None
            else: a=None
        xc=w['box'][0]+.6*30 if len(w['toks'])>1 else (w['box'][0]+w['box'][2])/2; k0=w['toks'][0]; 
        key0=norm(k0)[:3] if k0 not in('a2','1') else k0
        def has(s,x):
            if s is None: return None
            m,_=marks(key[s['i']],x)
            return None if m is None else any(t.startswith(key0) or (key0 in('poc',) and 'poco' in t) for t in m)
        ha,hb=has(a,xc),has(b,xc); lab=('only below' if a is None else 'only above' if b is None else {(True,False):'ABOVE staff',(False,True):'BELOW staff',(True,True):'both have it',(False,False):'neither'}.get((ha,hb),'no truth'))
        T[k0][lab]+=1; ex[k0,lab].append((pl,p,w['id'],[round(v) for v in w['box'][:2]]))
for k,c in sorted(T.items(),key=lambda q:-sum(q[1].values())): print(k,dict(c))
for k in ex:
    if k[1]=='neither' or (k[1]=='BELOW staff' and len(ex[k])<6): print(k,ex[k][:8])
