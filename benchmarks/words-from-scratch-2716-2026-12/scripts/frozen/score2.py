"""score options against the located print list. accept rules: exact term list; nearest term by spelling (NEAR)"""
import sys,json,pickle,re,glob,collections,unicodedata,os
from opt import L,PAGES,staves
from tools.omr import direction_lexicon as DL
fold=lambda t:''.join(c for c in unicodedata.normalize('NFD',t.lower()) if c.isalnum())
W=json.load(open(L+'/r2/words_x.json'))
CHOOSE={('bra',1),('bra',5),('bra',14),('lit',1),('lit',3),('lit',7)}
TERMS={fold(t) for t in DL.TERMS}|{'a2','1','div','ten','vcl','basso','bassi','unis'}
DYNS=('ff','pp','mf','mp','sf','f','p')
def split_dyn(f):
    if f in TERMS: return [f]
    for d in DYNS:
        if f.startswith(d) and f[len(d):] in TERMS: return [f[len(d):]]
        if f.endswith(d) and f[:-len(d)] in TERMS: return [f[:-len(d)]]
    for d in DYNS:
        for e in DYNS:
            if f.startswith(d) and f.endswith(e) and f[len(d):-len(e)] in TERMS: return [f[len(d):-len(e)]]
    return [f]
def ov(a,b):
    ix=min(a[2],b[2])-max(a[0],b[0]); iy=min(a[3],b[3])-max(a[1],b[1]); return ix*iy/max(1,min((a[2]-a[0])*(a[3]-a[1]),(b[2]-b[0])*(b[3]-b[1]))) if ix>0 and iy>0 else 0
def toks(w):
    """one read box -> list of folded words; dynamics letters split off by the pipeline's own _unglue"""
    out=[]
    for q in re.split(r'[\s]+',w['t']):
        f=fold(q)
        if f: out+=split_dyn(f)
    return out
def join(ws,sp):
    """'a' then '2' beside it = a2; '1' needs its full stop"""
    ws=sorted(ws,key=lambda w:(w['b'][0])); res=[]; used=set()
    for i,w in enumerate(ws):
        if i in used: continue
        t=fold(w['t'])
        if t=='a':
            for j,v in enumerate(ws):
                if j!=i and fold(v['t'])=='2' and -.3*sp<v['b'][0]-w['b'][2]<1.6*sp and abs(v['b'][3]-w['b'][3])<.8*sp:
                    used.add(j); res.append(dict(t='a2',b=[w['b'][0],min(w['b'][1],v['b'][1]),v['b'][2],max(w['b'][3],v['b'][3])],c=min(w['c'],v['c']))); break
            else: res.append(w)
        else: res.append(w)
    return res
def exact(w):
    r=[]
    for f in toks(w):
        if f in ('1','2'): 
            if re.fullmatch(r'[1l]\.',w['t'].strip()): r.append('1')
        elif f=='a2' or (f in TERMS and f not in DL._DYNAMIC_LETTERS and len(f)>1): r.append(f)
    return r
from tools.omr.staged import word_near_miss as WN
CAT=WN.catalog(None); CUR={fold(t):t for t in DL.TERMS if len(fold(t))>=4}
def near(w,cat=CUR):
    r=exact(w)
    if r: return r
    f=fold(w['t'])
    if len(f)<4: return []
    c=WN.close_words(f,cat); return ['~'.join(c)] if len(c)>1 else c
def evaluate(R,acc=exact,pages=None):
    """per printed marking: right / misread (letters read there, not accepted) / missed; accepted boxes on no printed marking -> extras"""
    T=collections.Counter(); ex=[]; per={}
    for pl,p in pages or PAGES:
        sp=staves(pl,p)[0]['sp']; ws=join(R[pl,p],sp); A=[(w,acc(w)) for w in ws]; mine=[w for w in W if (w['pl'],w['p'])==(pl,p)]; hit=set()
        for m in mine:
            b=m['box']; bb=[b[0]-.3*sp,b[1]-.3*sp,b[2]+.3*sp,b[3]+.3*sp]; got=collections.Counter(); any_=False; wrong=[]
            for i,(w,a) in enumerate(A):
                if ov(w['b'],bb)>.5:
                    any_=any_ or len(fold(w['t']))>=2 or w['t'][:1]=='1'; hit.add(i); got.update(a)
            need=collections.Counter(q for q in m['toks'] if len(q)>1 or q=='1'); al={'dim':('dimin','dim'),'dimin':('dimin','dim'),'basso':('basso','bassi'),'bassi':('bassi','basso')}
            ok=all(sum(got[x] for x in al.get(k,(k,)))>=1 for k in need)
            wr=[g for g in got if g not in need and not any(g in al.get(k,()) for k in need) and g not in('1',)]
            st='right' if ok else ('wrongword' if wr else 'misread' if any_ else 'missed'); T[pl,st]+=1; T[pl,m['st'],st]+=1; per[pl,p,m['id'],tuple(m['toks'])]=st
        for i,(w,a) in enumerate(A):
            if a and i not in hit: ex.append((pl,p,a,w))
    return T,ex,per
def left(pl,p,w):
    s=min(staves(pl,p),key=lambda q:abs((q['top']+q['bottom'])/2-(w['b'][1]+w['b'][3])/2)); return w['b'][2]<s['x0']+.5*s['sp']
if __name__=='__main__':
    rows=[]
    for f in sorted(glob.glob(L+'/r2/res/*.pkl')):
        d=pickle.load(open(f,'rb')); T,ex,_=evaluate(d['R']); ex=[e for e in ex if not left(*e[:2],e[3])]
        rows.append((T['bra','right']+T['lit','right'],os.path.basename(f)[:-4],T,ex,d['sec']))
    print('%-22s %-22s %-22s %-12s %s'%('option','Brahms r/misr/miss','Litolff r/misr/miss','extras B L','sec  | of the 40 lost: C D E X right'))
    for r,n,T,ex,s in sorted(rows,key=lambda q:-q[0]):
        g=lambda pl:'%3d %3d %3d'%(T[pl,'right'],T[pl,'misread']+T[pl,'wrongword'],T[pl,'missed'])
        print('%-22s %-22s %-22s %3d %3d     %5.1f |'%(n,g('bra'),g('lit'),sum(e[0]=='bra' for e in ex),sum(e[0]=='lit' for e in ex),s),*[T['bra',k,'right']+T['lit',k,'right'] for k in 'CDEX'],'| ok kept',T['bra','ok','right']+T['lit','ok','right'])
