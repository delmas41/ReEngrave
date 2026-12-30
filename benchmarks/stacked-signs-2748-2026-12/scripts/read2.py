"""ROUND 2: as round 1, and (a) nothing left of the note before counts, (b) an upright broken by the print is followed over a small gap, (c) a flat has no foot on its right."""
import read1; from read1 import *
PR=pickle.load(open(S+'prof2.pkl','rb'))
def cand(p,kind,mod,veto=True,use_lim=True):
    x=p['x'];U=p['U'];D=p['D'];Ub=p['Ub'];Db=p['Db'];on=p['core']>=.6
    M=mod[kind]; best=(9e9,None,None); lo=max(-2.7,p['lim']-.02) if use_lim else -2.7
    def err(m,s,ok2=True):
        a=np.where(on,np.abs(U-m[0])/s[0]+np.abs(D-m[1])/s[1],99)
        b=np.abs(Ub-m[0])/s[0]+np.abs(Db-m[1])/s[1]+1.0
        return np.minimum(a,b) if ok2 else a
    e1=err(M['L'],M['sL'],kind!='flat'); 
    if kind!='flat': e2=err(M['R'],M['sR'])
    for i in np.nonzero((x>=lo)&(x<=-.25)&(e1<=9))[0]:
        if kind=='flat':
            m=(x>=x[i]+.3)&(x<=x[i]+.85)&(x<-.03)
            if not m.any(): continue
            ok=(U[m]<=1.05)&(D[m]<=.85)&on[m]&(U[m]>.2)
            c=e1[i]+(0 if ok.sum()*(x[1]-x[0])>=.08 else 4)
            if veto and ((Db[m]>=1.15)&(Db[m]<=2.4)).any(): c+=6
            if c<best[0]: best=(c,x[i],None)
        else:
            m=np.nonzero((x>=x[i]+M['d']-.22)&(x<=x[i]+M['d']+.22)&(x<-.03))[0]
            if not len(m): continue
            j=m[np.argmin(e2[m])]; c=e1[i]+e2[j]
            if c<best[0]: best=(c,x[i],x[j])
    return best
if __name__=='__main__':
    M=models(); pickle.dump(M,open(S+'mod.pkl','wb'))
    K={i:{k:cand(PR[i],k,M[(n['pub'],n['page'])]) for k in INIT} for i,n in enumerate(C)}
    pickle.dump(K,open(S+'r2.pkl','wb'))
    for ac,mg in((5,2),(6,2),(6,3),(8,3)): bad=report({i:name(K[i],ac,mg) for i in K},title=f'accept {ac} margin {mg}')
    from sheet import *
    Q=report({i:name(K[i],6,2) for i in K}); Q=[b for b in Q if b[0]=='WRONG']+[b for b in Q if b[0]!='WRONG'][:30]
    sheet([b[3] for b in Q],'bad2.png',lambda i,n:'%d %s %s%d %s %s %s>%s'%(i,Q[i][0][:3],n['pub'],n['page'],n['ins'][:8],n['bar'],n['his']['pitch'],Q[i][4]),cols=10,W=190,H=280)
