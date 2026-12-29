"""unjudged pages: every seen head is a note; what the reader finds, what it refuses, and what the detector boxed that it did not find"""
from marks import *; from refuse import refuse; from touch import touching; from see import crop,sheet
import sys,random
from multiprocessing import Pool
ART=('articStaccatoAbove','articStaccatoBelow','articStaccatissimoAbove','articStaccatissimoBelow')
def heads_events(pl,p,d):
    nl,sp=d['nl'],d['sp']; H=[]
    for b,s in sorted(allheads(pl,p),key=lambda t:t[0][1]):
        if b[2]-b[0]<.95*sp: continue
        if any(max(0,min(b[2],c[2])-max(b[0],c[0]))*max(0,min(b[3],c[3])-max(b[1],c[1]))>.35*min((b[2]-b[0])*(b[3]-b[1]),(c[2]-c[0])*(c[3]-c[1])) for c in H): continue
        H.append(b)
    ev=[]; used=set()
    for i,b in enumerate(H):
        if i in used: continue
        g=[b]; used.add(i)
        for j in range(i+1,len(H)):
            c=H[j]
            if j in used or abs((c[0]+c[2]-b[0]-b[2])/2)>1.3*sp or c[1]-g[-1][3]>4*sp: continue
            y0,y1=int(g[-1][3]),int(c[1]); 
            for x in list(range(int(c[0])-3,int(c[0])+6))+list(range(int(c[2])-6,int(c[2])+4)):
                if y1<=y0+2 or nl[y0:y1,x].mean()>.95: g.append(c); used.add(j); break
        ev.append(dict(k=(pl,p,len(ev)),t=0.0,bs=g,written=True))
    return ev
def one(a):
    pl,p=a; d=prep(pl,p); sp=d['sp']; P,lab,sta=small(d); D=dotsize(P); ev=ready(heads_events(pl,p,d),d['nl'],sp)
    for q in P: q['kind']=kind(q,D)
    Q=[q for q in P if q['kind']]; rows_of(Q,sp); ctx=dict(pl=pl,p=p,d=d,lab=lab,sta=sta,D=D,ev=ev,P=P); got={};ref=[]
    def put(q):
        c=[(0,places(q,q['host'],sp) or('head',0,True,0),q['host'])] if q.get('host') else owner(q,ev,sp)
        if not c: return
        g,z,e=c[0]; k=e['k']; q.pop('host',None); q.update(zone=z[0],gap=z[1],over=z[2],dx=z[3],k=k,t=0.0,pl=pl,p=p,v='')
        if q.get('part') and k in got: return
        q['why']=refuse(q,ctx)
        if q['why']: ref.append(q)
        else:
            q['sc']=g
            if k not in got or got[k]['sc']>g: got[k]=q
    for q in Q: put(q)
    for q in touching(d,P,lab,sta,D,ev,(pl,p)): put(q)
    bx=[(o['value'][0],tuple(o['detail']['bbox_page_px']),o.get('score') or 0) for o in gather(pl,p)['glyph_box'] if o.get('value') and o['value'][0] in ART]
    miss=[]
    for c,b,s in bx:
        x,y=(b[0]+b[2])/2,(b[1]+b[3])/2
        if s<.25 or any(abs(q['cx']-x)<.45*sp and abs(q['cy']-y)<.5*sp for q in got.values()) or any(abs(m[1][0]-b[0])<12 and abs(m[1][1]-b[1])<12 for m in miss): continue
        r=[q['why'] for q in ref if abs(q['cx']-x)<.45*sp and abs(q['cy']-y)<.5*sp]; miss.append((c,b,s,r[0] if r else None))
    n=len([1 for c,b,s in bx if s>=.25 and any(abs(q['cx']-(b[0]+b[2])/2)<.45*sp and abs(q['cy']-(b[1]+b[3])/2)<.5*sp for q in got.values())])
    ub=[q for q in got.values() if not any(abs(q['cx']-(b[0]+b[2])/2)<.45*sp and abs(q['cy']-(b[1]+b[3])/2)<.5*sp for c,b,s in bx)]
    return pl,p,D,list(got.values()),ref,miss,n,ub
if __name__=='__main__':
    PGS=[(a.split(':')[0],int(a.split(':')[1])) for a in sys.argv[1].split(',')]
    with Pool(4) as po: R=po.map(one,PGS,chunksize=1)
    pickle.dump(R,open('fresh.pkl','wb')); random.seed(5); F=[];M=[];U=[]
    for pl,p,D,g,ref,miss,n,ub in R:
        print(pl,p,'D %.2f'%D,'found',len(g),'boxes found too',n,'boxed, not found',collections.Counter(m[3] for m in miss),'found with no box',len(ub),'refused',dict(collections.Counter(q['why'] for q in ref)))
        for q in random.sample(ub,min(26,len(ub))): U.append(crop(pl,p,q['cx'],q['cy'],160,190,1.35,[(q['b'],(0,150,0))],'%s%d %s'%(pl[0],p,q['kind'])))
        for c,b,s,w in miss: M.append(crop(pl,p,(b[0]+b[2])/2,(b[1]+b[3])/2,160,190,1.35,[(tuple(map(int,b)),(0,0,230))],'%s%d %.2f %s'%(pl[0],p,s,(w or '-')[:8])))
        for q in random.sample([q for q in g if q not in ub],min(12,len(g)-len(ub))): F.append(crop(pl,p,q['cx'],q['cy'],160,190,1.35,[(q['b'],(0,150,0))],'%s%d %s'%(pl[0],p,q['kind'])))
    print(len(U),len(M),len(F)); sheet(U[:132],12,'fU.png'); sheet(M[:132],12,'fM.png'); sheet(F[:84],12,'fF.png')
