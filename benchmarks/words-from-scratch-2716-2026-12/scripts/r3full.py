"""the four full-look pages: my own list (r3/eye.json, written before any output) against an arm. usage: r3full.py ARM PL"""
import sys,json; from r3count import *
def key(t):
    t=t.replace('º','o'); f=fold(t); return {'1o':'1'}.get(f,f)
arm,pl=sys.argv[1:3]; E=json.load(open(f'{L}/r3/eye.json')); W=written(arm,pl); print('==',arm,pl)
for k,e in E.items():
    a,p=k.split('.'); p=int(p)
    if a!=pl: continue
    R=[r for r in W[p] if r['k']]; used=set(); ok=[]; miss=[]
    for t,x,y in e:
        hit=[i for i,r in enumerate(R) if i not in used and abs((r['b'][0]+r['b'][2])/2-x)<130 and abs((r['b'][1]+r['b'][3])/2-y)<60 and any(q[:3]==key(t)[:3] or q==key(t) for q in r['k'])]
        if hit: used.add(hit[0]); ok.append(t)
        else:
            near=[(w['t']) for w in d.A[pl,p] if w['b'][0]-60<x<w['b'][2]+60 and w['b'][1]-40<y<w['b'][3]+40]; n2=[(w['t']) for w in d.T_[pl,p] if w['b'][0]-60<x<w['b'][2]+60 and w['b'][1]-40<y<w['b'][3]+40]
            sh=[(h['k'],round(h['v'],2)) for h in d.SH.get((pl,p),[]) if h['b'][0]-60<x<h['b'][2]+60 and h['b'][1]-40<y<h['b'][3]+40]
            miss.append((t,x,y,'first',near[:4],'second',n2[:3],'fit',sh[:3]))
    print(p,'on my list',len(e),'written',len(ok),collections.Counter(ok).most_common()); print('   not on my list:',[(R[i]['k'],[int(v) for v in R[i]['b']],R[i]['how']) for i in range(len(R)) if i not in used])
    for m in miss: print('   MISSED',m)
