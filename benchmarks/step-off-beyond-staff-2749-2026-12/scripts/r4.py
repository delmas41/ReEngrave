"""ROUND 2: every print on the same staff of the same system that looks the same round this head votes with its LEDGER COUNT. No box."""
import sys,os; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from r3 import *
def patches(P,A,lo,hi):
    sp=A['sp']; side=A['side']; w=int(.95*sp)
    return lambda dx,dy: P[np.ix_((A['ey']+side*np.arange(int(lo*sp),int(hi*sp))+dy).astype(int),np.arange(int(A['cx'])+dx-w,int(A['cx'])+dx+w+1))]
def sim(P,A,B,lo,hi):
    k=np.ones((3,3),np.uint8); fa,fb=patches(P,A,lo,hi),patches(P,B,lo,hi); sp=A['sp']; U=fa(0,0).astype(np.uint8); Ud=cv2.dilate(U,k); m=int(.15*sp); bb=0; nu=U.sum()
    for dy in range(-m,m+1):
        for dx in range(-int(.25*sp),int(.25*sp)+1,2):
            V=fb(dx,dy).astype(np.uint8); bb=max(bb,(np.count_nonzero(U&cv2.dilate(V,k))+np.count_nonzero(V&Ud))/max(1,nu+V.sum()))
    return bb
def alllinks():
    by=collections.defaultdict(list)
    for i,c in enumerate(C): by[(c['pl'],)+tuple(c['p'][:3])+(c['side'],)].append(i)
    L=[]; at=None; HD={i:heads(c) for i,c in enumerate(C)}
    for k in sorted(by,key=str):
        pub='Brahms' if k[0]=='brahms' else 'Litolff'
        if at!=(pub,k[1]): at=(pub,k[1]); P=page(pub,k[1])<128
        s=k[4]; dist=lambda q:(-q if s<0 else q-8)/2; v=by[k]
        for n,a in enumerate(v):
            for b in v[n+1:]:
                if not HD[a] or len(HD[a])!=len(HD[b]) or abs(C[a]['cx']-C[b]['cx'])<C[a]['sp']: continue
                for i,(x,y) in enumerate(zip(HD[a],HD[b])):
                    if abs(x['pos']-y['pos'])>2: continue
                    ds=[dist(x['pos']),dist(y['pos'])]
                    L.append((a,b,i,round(float(sim(P,C[a],C[b],min(ds)-.75,max(ds)+.75)),3)))
    pickle.dump((L,HD),open(S+'probeEI/r4.pkl','wb')); return L,HD
def rule(L,HD,T,need=2,verbose=False,margin=0):
    nb=collections.defaultdict(list)
    for a,b,i,n in L:
        if n>=T: nb[(a,i)].append((b,i,n)); nb[(b,i)].append((a,i,n))
    c=collections.Counter(); show=[]
    for a,H in HD.items():
        for i,m in enumerate(H):
            pub=C[a]['pl'][:3]; right=m['his']==m['pos']; c[pub+(' right' if right else ' lost')]+=1
            v=collections.Counter()
            for b,j,n in nb.get((a,i),[]):
                o=HD[b][j]
                if not o['refused']: v[o['pos']]+=1
            own=0 if m['refused'] else 1
            if not v: c[pub+' no twin'+('' if right else ' LOST')]+=1; 
            if not v:
                if not right: show.append((pub,'no twin',a,i))
                continue
            p,nv=v.most_common(1)[0]; tot=sum(v.values())
            ok=p!=m['pos'] and nv==tot and nv>=(1 if m['refused'] else need)
            if ok: k='set to '+('RIGHT' if p==m['his'] else 'WRONG')+(' from right' if right else ' from lost')
            elif p==m['pos'] and nv==tot: k='confirmed '+('right' if right else 'WRONG')
            else: k='split, left'+('' if right else ' LOST')
            c[pub+' '+k]+=1
            if ok or not right or 'split' in k: show.append((pub,k,C[a]['where'],C[a]['t'],m['ref'],'his',m['his'],'ours',m['pos'],'votes',dict(v),'refused' if m['refused'] else 'counted','blue' if m['blue'] else 'plain'))
    print('T',T,'need',need); [print('   ',k,v) for k,v in sorted(c.items())]
    if verbose: [print('      ',*s) for s in show]
if __name__=='__main__':
    L,HD=alllinks() if 'go' in sys.argv else pickle.load(open(S+'probeEI/r4.pkl','rb'))
    for T in (.90,.92,.94,.96): rule(L,HD,T,2,T==.94)
