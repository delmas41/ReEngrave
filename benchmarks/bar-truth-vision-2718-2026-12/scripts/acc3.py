from acc2 import *
T=build(); K=[r for r in pickle.load(open('acc2.pkl','rb')) if r['s']>=.62 and not r['word']]
for pl,p in PG:
    bw,nl,sp=lifted(pl,p); 
    for r in K:
        if (r['pl'],r['p'])!=(pl,p): continue
        q=r['q'];x=int(q['cx']);y=int(q['cy']);R=int(1.6*sp); im=nl[max(0,y-R):y+R,max(0,x-R):x+R]
        r['nl']=max([s for w,h in((1.86,.93),(1.7,.85)) for s,a,b,_ in peaks(im,T,sp,w,h,.2) if abs(a-min(x,R))<.5*sp and abs(b-min(y,R))<.5*sp] or [0])
pickle.dump(K,open('acc3.pkl','wb'))
for thr in(.65,.7):
  for nlt in(0,.55,.6,.65,.7):
    c=collections.Counter();S=set()
    for r in sorted(K,key=lambda r:-r['s']):
        if r['s']<thr or r['nl']<nlt: continue
        if r['k'] and (r['k'],r['t']) in S: c[(r['pl'],'second')]+=1; continue
        if r['k']: S.add((r['k'],r['t']))
        c[(r['pl'],r['v'])]+=1
    print(thr,nlt,dict(c))
c=0;S=set()
for r in sorted(K,key=lambda r:-r['s']):
    if r['s']<.65 or r['nl']<.65 : continue
    if r['v']=='extra' and (r['k'],r['t']) not in S: print(r['pl'],r['p'],JD[r['k']]['bar'],JD[r['k']]['name'],r['t'],round(r['s'],2),round(r['nl'],2))
    if r['k']: S.add((r['k'],r['t']))
