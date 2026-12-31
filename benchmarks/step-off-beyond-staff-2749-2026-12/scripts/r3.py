"""ROUND 1 whole rule: 'the same print beside it is the same note'.  python3 r3.py [threshold]"""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from pic import *
C,out=pickle.load(open(S+'probeEI/r1.pkl','rb')); REFUSED='ledger_not_read'
def heads(c):
    s=c['side']; r=[]
    for x in c['items']:
        h=x['h']
        if h['pos'] is None or not (h['pos']<=-1 if s<0 else h['pos']>=9): continue
        v=(h['rows'].get('notehead_position') or [(0,None,None)])[0]
        r.append(dict(pos=h['pos'],box=h['boxpos'],blue=x['flag']!='plain',refused=v[2]==REFUSED,his=x['his'],id=h['rg'],ref=x['truth']))
    u={}; [u.setdefault(z['id'],z) for z in r]; return sorted(u.values(),key=lambda z:z['pos'])
def local(P,A,B,lo,hi):
    sp=A['sp']; side=A['side']; k=np.ones((3,3),np.uint8); w=int(.95*sp)
    def win(c,dx=0,dy=0):
        x=int(c['cx'])+dx; ys=(c['ey']+side*np.arange(int(lo*sp),int(hi*sp))+dy).astype(int); return P[np.ix_(ys,np.arange(x-w,x+w+1))]
    U=win(A); Ud=cv2.dilate(U.astype(np.uint8),k)>0; m=int(.15*sp); bb=0
    for dy in range(-m,m+1):
        for dx in range(-int(.25*sp),int(.25*sp)+1,2):
            V=win(B,dx,dy); Vd=cv2.dilate(V.astype(np.uint8),k)>0; bb=max(bb,((U&Vd).sum()+(V&Ud).sum())/max(1,U.sum()+V.sum()))
    return bb
def links():
    L=[]; at=None
    for (a,b,*_) in sorted(out,key=lambda o:(C[o[0]]['pl'],C[o[0]]['p'])):
        A,B=C[a],C[b]; ha,hb=heads(A),heads(B)
        if not ha or len(ha)!=len(hb): continue
        pub='Brahms' if A['pl']=='brahms' else 'Litolff'
        if at!=(pub,A['p'][0]): at=(pub,A['p'][0]); P=page(pub,A['p'][0])<128
        s=A['side']; dist=lambda q:(-q if s<0 else q-8)/2
        for i,(x,y) in enumerate(zip(ha,hb)):
            if abs(x['pos']-y['pos'])>2: continue
            ds=[dist(x['pos']),dist(y['pos'])]
            if max(ds)<1: pass
            n=local(P,A,B,max(.35,min(ds)-.75),max(ds)+.75); L.append((a,b,i,round(float(n),3)))
    pickle.dump(L,open(S+'probeEI/r3.pkl','wb')); return L
if __name__=='__main__':
    import os
    L=pickle.load(open(S+'probeEI/r3.pkl','rb')) if os.path.exists(S+'probeEI/r3.pkl') and len(sys.argv)>1 else links()
    for T in ([float(sys.argv[1])] if len(sys.argv)>1 else [.90,.91,.92,.93,.94,.95,.96]):
        par={}
        def f(x):
            while par.setdefault(x,x)!=x: x=par[x]
            return x
        for a,b,i,n in L:
            if n>=T: par[f((a,i))]=f((b,i))
        G=collections.defaultdict(list)
        for x in list(par): G[f(x)].append(x)
        c=collections.Counter(); show=[]
        for g in G.values():
            M=[(x,heads(C[x[0]])[x[1]]) for x in g]; places={m['pos'] for _,m in M}
            c['groups']+=1; c['heads in groups']+=len(M)
            if len(places)==1:
                c['heads agreeing']+=len(M); c['agreeing but wrong']+=sum(m['his']!=m['pos'] for _,m in M); continue
            votes=collections.Counter()
            for _,m in M: votes[m['pos']]+=(0 if m['refused'] else 1)
            top=max(votes.values()); t=[p for p in votes if votes[p]==top]
            if len(t)>1:   # tie: the reading whose own box stands at its count
                e={p:min(abs((m['box'] if m['box'] is not None else 99)-p) for _,m in M if m['pos']==p) for p in t}; t=sorted(t,key=e.get)
            w=t[0]
            for x,m in M:
                pub=C[x[0]]['pl'][:3]
                k=('kept' if m['pos']==w else 'moved')+(' right->' if m['his']==m['pos'] else ' wrong->')+('right' if m['his']==w else 'wrong'); c[pub+' '+k]+=1
                if m['pos']!=w or m['his']!=m['pos']: show.append((pub,k,C[x[0]]['where'],C[x[0]]['t'],m['ref'],'his',m['his'],'ours',m['pos'],'box',m['box'],'set to',w,dict(votes),'blue' if m['blue'] else 'plain'))
        print(T,dict(c))
        if len(sys.argv)>1 or T==.94:
            for s in show: print('   ',*s)
