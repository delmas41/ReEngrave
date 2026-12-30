"""ROUND 3: round 2 plus the chord read together: one upright belongs to one sign, given to the head it fits best; a flat has nothing standing above its bowl."""
import read1; from read1 import *
PR=pickle.load(open(S+'prof3%s.pkl'%HELD,'rb')); read1.PR={i:dict(raw=p) for i,p in PR.items()}
OPT=dict(tr=1.15,bridge=1.0)
def cand(p,kind,mod,used=()):
    """used: [(x, top, foot)] uprights already another head's sign, heights in spaces from THIS head (up is minus)"""
    x=p['x'];U=p['U'];D=p['D'];Ub=p['Ub'];Db=p['Db'];on=p['core']>=.6
    M=mod[kind]; best=(9e9,None,None,None); lo=max(-2.7,p['lim']-.02)
    taken=np.zeros(len(x),bool)
    for ux,t,f in used: taken|=np.abs(x-ux)<=.13
    def err(m,s,both=True):
        a=np.where(on,np.abs(U-m[0])/s[0]+np.abs(D-m[1])/s[1],99); b=np.abs(Ub-m[0])/s[0]+np.abs(Db-m[1])/s[1]+OPT['bridge']
        e=np.minimum(a,b) if both else a
        return np.where(taken,99,e)
    e1=err(M['L'],M['sL'])
    if kind!='flat': e2=err(M['R'],M['sR'])
    for i in np.nonzero((x>=lo)&(x<=-.25)&(e1<=9))[0]:
        if kind=='flat':
            m=(x>=x[i]+.3)&(x<=x[i]+.85)&(x<-.03)&~taken
            if not m.any(): continue
            ok=(U[m]<=1.05)&(D[m]<=.85)&on[m]&(U[m]>.2)
            c=e1[i]+(0 if ok.sum()*(x[1]-x[0])>=.08 else 4)
            if ((Db[m]>=1.15)&(Db[m]<=2.6)).any(): c+=6
            if ((Ub[m]>=OPT['tr'])&(Ub[m]<=2.6)).any(): c+=3
            if c<best[0]: best=(c,x[i],None)
        else:
            m=np.nonzero((x>=x[i]+M['d']-.22)&(x<=x[i]+M['d']+.22)&(x<-.03))[0]
            if not len(m): continue
            j=m[np.argmin(e2[m])]; c=e1[i]+e2[j]
            if c<best[0]: best=(c,x[i],x[j])
    return best
def groups():
    g=collections.OrderedDict()
    for i,n in enumerate(C):
        k=(n['pub'],n['page'],n['group'],round(n['lx'])); g.setdefault(k,[]).append(i)
    return list(g.values())
def read_all(M,accept,margin,candf=cand,joint=True):
    ans={};dbg={}
    for G in groups():
        mod=M[(C[G[0]]['pub'],C[G[0]]['page'])]; todo=list(G); used=[]   # used: (x, abs top y, abs foot y)
        while todo:
            best=None; K={}
            for i in todo:
                sp=C[i]['sp']; u=[(x,(t-PR[i]['yy'])/sp,(f-PR[i]['yy'])/sp) for x,t,f in used]
                u=[(x,t,f) for x,t,f in u if f>-.45 and t<.45]     # stands at this head's height
                K[i]={k:candf(PR[i],k,mod,u) for k in INIT}
                o=sorted((v[0],k) for k,v in K[i].items()); ok=o[0][0]<=accept and o[1][0]-o[0][0]>=margin
                if ok and (best is None or o[0][0]<best[0]): best=(o[0][0],i,o[0][1])
            if best is None:
                for i in todo: ans[i]=None; dbg[i]=K[i]
                break
            c,i,k=best; ans[i]=k; dbg[i]=K[i]; todo.remove(i); sp=C[i]['sp']
            for xx,q in ((K[i][k][1],'L'),(K[i][k][2],'R')):
                if xx is not None: used.append((xx,PR[i]['yy']-mod[k][q][0]*sp,PR[i]['yy']+mod[k][q][1]*sp))
            if not joint: used=[]
    return ans,dbg
if __name__=='__main__':
    M=models(); pickle.dump(M,open(S+'mod.pkl','wb'))
    for ac,mg in((5,2),(6,2),(7,2),(8,3)):
        ans,dbg=read_all(M,ac,mg); bad=report(ans,title=f'accept {ac} margin {mg}')
        if (ac,mg)==(6,2): keep=(ans,dbg); Q=bad
    pickle.dump(keep,open(S+'r3.pkl','wb')); ans,dbg=keep
    for i,n in enumerate(C):
        if is18(n): print(n['pub'],n['ins'],n['bar'],n['his']['pitch'],n['printed'],'->',ans[i],'lim',round(PR[i]['lim'],2),{k:(float(round(v[0],1)),None if v[1] is None else float(round(v[1],2)),None if v[2] is None else float(round(v[2],2))) for k,v in dbg[i].items()})
    from sheet import *
    print(len(Q)); sheet([b[3] for b in Q][:40],'bad3.png',lambda i,n:'%d %s %s%d %s %s %s>%s'%(i,Q[i][0][:3],n['pub'],n['page'],n['ins'][:8],n['bar'],n['his']['pitch'],Q[i][4]),cols=10,W=190,H=280)
