"""columns of written notes on the truth pages: his notes, ours, places, boxes, how the place was read"""
import json,collections,pickle,re
from fractions import Fraction as F
from tools.omr.staged import bar_truth as B, judged as J
import pathlib
S='/private/tmp/claude-501/s/856574397030/scratchpad/'
EI=S+'probeEI/arm/'; EF=S+'probeEF/arm/'
READS=[('lit03','litolff-fullsize',[1,2,3],EF+'litolff-fullsize.lit03'),('lit45','litolff-fullsize',[5],EF+'litolff-fullsize.lit45'),('lit69','litolff-fullsize',[7,8,9],EI+'litolff-fullsize.lit69'),
('bra01','brahms',[1],S+'l2743/arm/brahms.bra01'),('bra35','brahms',[4,5],EF+'brahms.bra35'),('bra1314','brahms',[14],EI+'brahms.bra1314'),('bra1819','brahms',[19],EI+'brahms.bra1819')]
SD=dict(C=0,D=1,E=2,F=3,G=4,A=5,B=6)
def np_(p):
    m=re.match(r'^([A-G])(-?\d?)(\d)$',p)
    if not m: return p
    return m.group(1)+{'':'','1':'#','-1':'b','2':'x','-2':'bb'}.get(m.group(2),'')+m.group(3)
def dia(p):
    m=re.match(r'([A-G])[#bxn]*(-?\d)',p); return int(m.group(2))*7+SD[m.group(1)]
def load():
    ext=pickle.load(open(S+'probeEI/ext.pkl','rb')); cols=[]; lines={}; hostsall=[]
    for n,pl,pg,stem in READS:
        if n not in ext: print('no ext',n); continue
        H,L=ext[n]
        for s,v in L['staff_lines'].items(): lines[(pl,)+tuple(map(int,s.split('/')[1:]))]=v[0]
        sym=json.load(open(stem+'.symbols.json')); K=collections.defaultdict(collections.Counter); Ks=collections.defaultdict(collections.Counter)
        hs=collections.defaultdict(list); Kf=collections.defaultdict(collections.Counter)
        for h in sym['hosts']+sym.get('unprinted',[]):
            if not h.get('pitch') or not h.get('rg','').startswith('glyph/'): continue
            p=tuple(map(int,h['rg'].split('/')[1:5]))
            if p[0] not in pg: continue
            h=dict(h,pitch=np_(h['pitch'])); r=H.get(h['rg'],{})
            q=(r.get('notehead_staff_position') or [(0,None)])[0][1]; h['boxpos']=q; h['rows']=r
            if q is not None and abs(q-round(q))<.3 and 0<=q<=8: K[p][dia(h['pitch'])+round(q)]+=1; Ks[p[:3]][dia(h['pitch'])+round(q)]+=1
            if q is not None: Kf[p[:3]][dia(h['pitch'])+round(q)]+=1
            hs[p].append(h)
        for p in hs:
            k=(K.get(p) or Ks.get(p[:3]) or Kf.get(p[:3]) or collections.Counter({None:1})).most_common(1)[0][0]
            for h in hs[p]: h['pos']=None if k is None else k-dia(h['pitch']); h['k']=k
        for it in B.score_file(open(stem+'.musicxml').read(),pl,pg)['items']:
            if it['kind']!='pitch' or it['truth'] in (None,'','rest'): continue
            p=(it['page'],it['system'],it['staff'],it['cell']); 
            cand=[h for h in hs.get(p,[]) if it['got'] and h['pitch']==it['got']]
            t=F(it['t']).limit_denominator(96)
            cand.sort(key=lambda h:abs(F(h['onset'] or 0)-t)); h=cand[0] if cand else None
            k=hs[p][0]['k'] if hs.get(p) else None
            cols.append(dict(pl=pl,p=p,t=it['t'],truth=it['truth'],got=it['got'],verdict=it['verdict'],flag=it['flag'],where=it['where'],h=h,his=None if k is None else k-dia(it['truth'])))
        for p in hs:
            for h in hs[p]: hostsall.append(dict(h,pl=pl,p=p))
    return cols,lines,hostsall
