import random,re,json,os
from dry import *
from fractions import Fraction
st=lambda j:[m for m in (j['m'] if isinstance(j['m'],str) else ' '.join(j['m'] or [])).split() if m.startswith('stacc')]
def notes(ev):
    """onsets of the note columns of one voice"""
    t=Fraction(0);out=[]
    for e in ev.split():
        m=re.match(r'^(.*)/(\d+)(\.*)(?:\*(\d+))?(~?)$',e)
        if not m: return None
        nm,den,d,n,_=m.groups(); q=Fraction(4,int(den)); q=q*{0:1,1:Fraction(3,2),2:Fraction(7,4)}[len(d)]
        for i in range(int(n or 1)):
            if not nm.startswith(('r','s')) : out.append(float(t))
            t+=q
    return out
DOUBT={('bra',4,'78'),('bra',4,'76'),('bra',4,'70'),('bra',5,'86'),('bra',4,'60'),('bra',19,'355'),('bra',25,'480'),('bra',25,'481'),('bra',25,'475')}
if __name__=='__main__':
    random.seed(7); A=[];B=[];C=[]
    for k,j in JD.items():
        if not j['marks'] or not isinstance(j['ev'],str) or '||' in j['ev'] or (k[0],k[1],str(j['bar'])) in DOUBT: continue
        n=notes(j['ev']); 
        if not n or len(n)>8: continue
        d=TR.get(k,{}); s=sorted({round(float(m.split('@')[1]),3) for m in st(j)})
        if any(x not in [round(y,3) for y in n] for x in s): continue
        if any(r['verdict']=='unread' for r in d.values()): A.append(k)
        elif s: B.append(k)
        elif re.search(r'/\d+\.',j['ev']) or 'fermata' in str(j['m']) or k[1] in(4,5): C.append(k)
    f=lambda L,pl:[k for k in L if k[0]==pl]
    print({x:(len(f(L,'bra')),len(f(L,'lit'))) for x,L in(('A',A),('B',B),('C',C))})
    # spread over pages
    def pick(L,n):
        g=collections.defaultdict(list); [g[k[1]].append(k) for k in L]; [random.shuffle(v) for v in g.values()]; o=[]
        while len(o)<n and any(g.values()):
            for p in sorted(g):
                if g[p] and len(o)<n: o.append(g[p].pop())
        return o
    P=[('A',k) for k in pick(f(A,'bra'),10)+pick(f(A,'lit'),4)]+[('B',k) for k in pick(f(B,'bra'),5)+pick(f(B,'lit'),5)]+[('C',k) for k in pick(f(C,'bra'),6)+pick(f(C,'lit'),6)]
    for c,k in P: print(c,k,JD[k]['bar'],JD[k]['name'],JD[k]['ev'],'|',JD[k]['m'],'| unread at',[t for t,r in TR.get(k,{}).items() if r['verdict']=='unread'])
    pickle.dump(P,open('blind.pkl','wb'))
