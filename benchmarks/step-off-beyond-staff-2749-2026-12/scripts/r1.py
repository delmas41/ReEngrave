import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from pic import *
far=lambda q:q is not None and (q<=-2 or q>=10)
# columns: his notes by (place,t); our heads for each
col=collections.defaultdict(list)
for x in cols: col[(x['pl'],x['p'],x['t'])].append(x)
C=[]
for (pl,p,t),v in col.items():
    if any(x['his'] is None for x in v): continue
    for side in (-1,1):
        his=sorted(x['his'] for x in v if (x['his']<=-1 if side<0 else x['his']>=9))
        our=sorted(x['h']['pos'] for x in v if x['h'] and x['h']['pos'] is not None and (x['h']['pos']<=-1 if side<0 else x['h']['pos']>=9))
        f=[x for x in v if x['h'] and x['h']['pos'] is not None and ((x['h']['pos']<=-1 or x['his']<=-1) if side<0 else (x['h']['pos']>=9 or x['his']>=9))]
        if not f or not (any(map(far,his)) or any(map(far,our))): continue
        hs=[x['h'] for x in f]; cx=np.median([(h['box'][0]+h['box'][2])/2 for h in hs])
        C.append(dict(pl=pl,p=p,t=t,side=side,his=his,our=our,cx=float(cx),items=f,where=v[0]['where'],box=[h['box'] for h in hs],n=len(v)))
print(len(C),'far columns')
by=collections.defaultdict(list)
for c in C: by[(c['pl'],c['p'][0],c['p'][1],c['p'][2],c['side'])].append(c)
out=[]; at=None
for k in sorted(by,key=str):
    pub='Brahms' if k[0]=='brahms' else 'Litolff'
    if at!=(pub,k[1]): at=(pub,k[1]); B=page(pub,k[1])<128
    L=lines[(k[0],)+k[1:4]]; sp=(L[-1]-L[0])/4; cs=sorted(by[k],key=lambda c:c['cx'])
    for c in cs: c['ey']=edge(B,L,c['cx'],c['side'],sp); c['sp']=sp
    for i,a in enumerate(cs):
        for b in cs[i+1:]:
            if b['p'][3]-a['p'][3]>1: break
            reach=max([(abs(y-a['ey']))/sp for bx in a['box'] for y in bx[1::2]]+[(abs(y-b['ey']))/sp for bx in b['box'] for y in bx[1::2]])+.6
            P,Q=patch(B,a['cx'],a['ey'],a['side'],reach,sp),patch(B,b['cx'],b['ey'],b['side'],reach,sp)
            if P is None or Q is None: continue
            R=compare(P,Q,sp); d=max(R,key=R.get); near=max(v for x,v in R.items() if abs(x)<=.2); off=max(v for x,v in R.items() if abs(x)>=.35)
            out.append((C.index(a),C.index(b),round(d,2),round(near,3),round(off,3)))
pickle.dump((C,out),open(S+'probeEI/r1.pkl','wb')); print(len(out),'pairs')
