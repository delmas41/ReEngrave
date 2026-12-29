from trill import *
Z,SD=pickle.load(open('trill.pkl','rb')); SD=dict(SD)
def wavy(d,x,y):
    """a thin line that goes up and down, beginning just after the sign, at its height"""
    sp=d['sp']; nl=d['nl']; best=0
    ya,yb=int(y-.75*sp),int(y+.75*sp); c=[]
    for X in range(int(x+.75*sp),int(x+3.2*sp)):
        if X>=nl.shape[1] or ya<0 or yb>=nl.shape[0]: break
        q=np.flatnonzero(np.diff(np.concatenate([[0],nl[ya:yb,X],[0]]))); r=[(s,e) for s,e in zip(q[::2],q[1::2]) if .08*sp<e-s<=.42*sp and s>0 and e<yb-ya]
        c.append(min(r,key=lambda t:abs((t[0]+t[1])/2-(c[-1] if c and c[-1] is not None else .75*sp))) if r else None); c[-1]=(c[-1][0]+c[-1][1])/2 if c[-1] else None
    v=np.array([z for z in c if z is not None])/sp
    if len(v)<.8*sp: return 0
    v=np.convolve(v,np.ones(5)/5,'valid'); t=0; last=v[0]; dr=0                     # turns of at least .08 space
    for z in v:
        if dr>=0 and z<last-.08: t+=dr!=0; dr=-1; last=z
        elif dr<=0 and z>last+.08: t+=dr!=0; dr=1; last=z
        elif (dr>0 and z>last) or (dr<0 and z<last): last=z
    return t
def go(a):
    pl,p,seeds,head=a; 
    if not head:
        import trill; keep=trill.allheads; trill.allheads=lambda *_:[]; r=one((pl,p,seeds)); trill.allheads=keep
    else: r=one((pl,p,seeds))
    d=prep(pl,p); hb=[b for b,s in allheads(pl,p)]
    return pl,p,{n:[o+(wavy(d,o[3],o[4]),) for o in v] for n,v in r[2].items()}
if __name__=='__main__':
    PG=[('bra',p) for p in(1,2,4,5,6,7,8,10,12,14,15,16,17,18,19,20,21,22,24,25)]+[('lit',p) for p in range(16)]
    with Pool(4) as po: R=po.map(go,[(pl,p,[('b',SD['b'])],hd) for pl,p in PG for hd in(True,False)],chunksize=1)
    F={}
    for i,(pl,p,k) in enumerate(R):
        for o in k['b']:
            if (o[0]>=.82) or (i%2==0 and o[0]>=.70 and o[5]>=1):
                if not any(abs(o[3]-z[3])<25 and abs(o[4]-z[4])<25 for z in F.get((pl,p),[])): F.setdefault((pl,p),[]).append(o)
    pickle.dump((F,R),open('trill2.pkl','wb')); J=truth('bra',1)[1]; T=[]
    print('not taken, over .70:',sorted([(round(o[0],2),pl,p,o[5]) for i,(pl,p,k) in enumerate(R) if i%2==0 for o in k['b'] if o[0]>=.72 and not any(abs(o[3]-z[3])<25 and abs(o[4]-z[4])<25 for z in F.get((pl,p),[]))],reverse=True)[:12]); print('false over .82 with heads kept in: ',[(pl,p,round(o[0],2)) for i,(pl,p,k) in enumerate(R) if i%2 for o in k['b'] if o[0]>=.78])
    for (pl,p),v in F.items():
        ev=ready(written(pl,p),prep(pl,p)['nl'],prep(pl,p)['sp']) if (pl,p) in TRUTH else []; tt=truth(pl,p)[0].get('trill',{}) if (pl,p) in TRUTH else {}; sp=prep(pl,p)['sp']
        for o in v:
            c=[(o[4]<e['T'] and (e['T']-o[4])/sp or 99,e) for e in ev if abs(e['X']-o[3])<1.6*sp and -.3*sp<e['T']-o[4]<7*sp]; c.sort(key=lambda t:t[0]); e=c[0][1] if c else None; r=tt.get((e['k'],e['t'])) if e else None
            print(pl,p,round(o[0],2),'wavy turns',o[5],(J.get(e['k'],{}).get('bar'),J.get(e['k'],{}).get('name'),e['t'],r['verdict'] if r else 'EXTRA') if e else 'unjudged page' if (pl,p) not in TRUTH else 'no note'); T.append(crop(pl,p,o[3],o[4],240,260,1.2,[],'%s%d %.2f w%d'%(pl[0],p,o[0],o[5])))
    sheet(T,8,'tr_final.png')
