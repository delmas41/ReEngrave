from prof import *
P_=P
def bridged(w,h,sp,g=0.42):
    G=int(round(g*sp)); H,W=w.shape
    def reach(m):   # m[0]=height row
        out=np.full(W,-1.0)
        for x in range(W):
            r=np.nonzero(m[:,x])[0]
            if not len(r) or r[0]>G: out[x]=0; continue
            d=np.diff(r); j=np.nonzero(d>G+1)[0]; out[x]=(r[j[0]] if len(j) else r[-1])/sp
        return out
    return reach(w[:h+1][::-1]),reach(w[h:])
def prev_limit(n):
    """right edge of the nearest note head standing before this chord on its staff"""
    hb=P_[(n['pub'],n['page'])].setdefault('_h',None)
    if hb is None:
        hb=collections.defaultdict(list)
        for s,b in P_[(n['pub'],n['page'])]['boxes'].items():
            if str(b[0]).startswith('notehead'): hb[tuple(map(int,s.split('/')[1:4]))].append(b[1])
        P_[(n['pub'],n['page'])]['_h']=hb
    sp=n['sp']; ys=[m['y'] for m in n['mates']]; lim=-9
    for b in hb[(n['page'],n['sys'],n['staff'])]:
        w=b[2]-b[0]; cy=(b[1]+b[3])/2; cx=(b[0]+b[2])/2
        if w<.7*sp or w>2.2*sp: continue
        if cx<n['lx']-.45*sp and min(ys)-4*sp<cy<max(ys)+4*sp:
            lim=max(lim,(b[2]-n['lx'])/sp)
    return lim
if __name__=='__main__':
    C=pickle.load(open(S+'cases.pkl','rb')); out={}
    for i in sorted(range(len(C)),key=lambda i:(C[i]['pub'],C[i]['page'])):
        n=C[i]; p=profile(n); a=p['a']; c=max(1,int(round(0.06*p['sp']))); w=np.zeros_like(a)
        for d in range(-c,c+1): w|=np.roll(a,d,1)
        p['Ub'],p['Db']=bridged(w,p['h'],p['sp']); p['lim']=prev_limit(n); p['a']=np.packbits(a); p['sh']=a.shape
        out[i]=p
    pickle.dump(out,open(S+'prof2.pkl','wb')); L=[o['lim'] for o in out.values()]; print(np.percentile(L,[50,75,90,99]))
