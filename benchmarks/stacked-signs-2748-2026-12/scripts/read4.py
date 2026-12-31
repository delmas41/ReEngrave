"""ROUNDS 4 and 5 (OPT rim: a flat's bowl falls away on the right, a natural's right side stands square): round 3, with the flat held to its whole shape: a bowl standing at the note's height beside its upright (a line, a ledger line, a flag or a barline is no bowl),
and nothing hanging below it on the right where a natural's tail hangs, even a broken piece of one."""
import read1,read3; from read3 import *
OPT.update(nobowl=8,frag=6,fmin=.22)
def frag(p):
    """per column: height (spaces) of ink, bare line ink set aside, standing 0.95-1.95 spaces below the head's height"""
    if 'F' in p: return p['F'],p['T']
    H,W=p['sh']; a=np.unpackbits(p['a'])[:H*W].reshape(H,W).astype(bool)&~np.unpackbits(p['st'])[:H*W].reshape(H,W).astype(bool)
    sp=p['sp'];h=p['h']; c=max(1,int(.06*sp)); w=np.zeros_like(a)
    for d in range(-c,c+1): w|=np.roll(a,d,1)
    p['F']=w[h+int(.95*sp):h+int(1.95*sp)].sum(0)/sp; p['T']=w[h-int(1.95*sp):h-int(1.0*sp)].sum(0)/sp
    return p['F'],p['T']
def cand(p,kind,mod,used=()):
    if kind!='flat': return read3.cand(p,kind,mod,used)
    x=p['x'];U=p['U'];D=p['D'];Ub=p['Ub'];Db=p['Db'];on=p['core']>=.6; F,T=frag(p)
    M=mod[kind]; best=(9e9,None,None); lo=max(-2.7,p['lim']-.02); taken=np.zeros(len(x),bool)
    for ux,t,f in used: taken|=np.abs(x-ux)<=.13
    a=np.where(on,np.abs(U-M['L'][0])/M['sL'][0]+np.abs(D-M['L'][1])/M['sL'][1],99); b=np.abs(Ub-M['L'][0])/M['sL'][0]+np.abs(Db-M['L'][1])/M['sL'][1]+OPT['bridge']
    e1=np.where(taken,99,np.minimum(a,b))
    for i in np.nonzero((x>=lo)&(x<=-.25)&(e1<=9))[0]:
        m=(x>=x[i]+.3)&(x<=x[i]+.85)&(x<-.03)&~taken
        if not m.any(): continue
        ok=(U[m]<=1.05)&(D[m]<=.85)&on[m]&(U[m]+D[m]>=.45)
        c=e1[i]+(0 if ok.sum()*(x[1]-x[0])>=.08 else OPT['nobowl'])
        m2=m&(x<=x[i]+.75)
        if ((Db[m]>=1.15)&(Db[m]<=2.6)).any() or (F[m2]>=OPT['fmin']).any(): c+=OPT['frag']
        if ((Ub[m]>=OPT['tr'])&(Ub[m]<=2.6)).any(): c+=3
        if OPT.get('rim') and (on[m2]&(U[m2]>=.95)&(D[m2]>=.6)).any(): c+=6
        if c<best[0]: best=(c,x[i],None)
    return best
def show(ans,dbg,only=None):
    for i,n in enumerate(C):
        if is18(n) and ans[i]!=n['printed']: print('  ',n['pub'],n['ins'],n['bar'],n['his']['pitch'],n['printed'],'->',ans[i],{k:(float(round(v[0],1)),None if v[1] is None else float(round(v[1],2)),None if v[2] is None else float(round(v[2],2))) for k,v in dbg[i].items()})
if __name__=='__main__':
    M=pickle.load(open(S+'mod.pkl','rb'))
    for ac,mg in((5,2),(6,2),(7,2),(8,2),(8,3),(10,3)):
        ans,dbg=read_all(M,ac,mg,cand); bad=report(ans,title=f'accept {ac} margin {mg}')
        if (ac,mg)==(8,2): keep=(ans,dbg); Q=bad
    pickle.dump(keep,open(S+'r4.pkl','wb')); show(*keep)
    from sheet import *
    sheet([b[3] for b in Q][:40],'bad4.png',lambda i,n:'%d %s %s%d %s %s %s>%s'%(i,Q[i][0][:3],n['pub'],n['page'],n['ins'][:8],n['bar'],n['his']['pitch'],Q[i][4]),cols=10,W=190,H=280)
