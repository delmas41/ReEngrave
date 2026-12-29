"""today's reader against my own list on the four full-look pages"""
import json; from r3lib import *; import collections
key=lambda t:{'1o':'1'}.get(fold(t),fold(t)); E=json.load(open(f'{L}/r3/eye.json'))
for k,e in E.items():
    pl,p=k.split('.'); f=f'{L}/r3/today.{pl}.p{p}.pkl'
    if not os.path.exists(f): print(k,'not yet'); continue
    T=pickle.load(open(f,'rb')); R=T['found']; used=set(); ok=[]; miss=[]
    for t,x,y in e:
        h=[i for i,r in enumerate(R) if i not in used and r['b'][0]-120<x<r['b'][2]+120 and r['b'][1]-60<y<r['b'][3]+60 and key(t)[:3] in fold(r['t'])]
        if h: used.add(h[0]); ok.append(t)
        else: miss.append((t,x,y,any(b[0]-60<x<b[2]+60 and b[1]-40<y<b[3]+40 for b,_,_ in T['cands'])))
    print(k,'list',len(e),'right',len(ok),collections.Counter(ok),'sec',round(T['sec']),'\n   other',[(R[i]['t'],R[i]['b']) for i in range(len(R)) if i not in used],'\n   missed (True = had a window)',miss)
