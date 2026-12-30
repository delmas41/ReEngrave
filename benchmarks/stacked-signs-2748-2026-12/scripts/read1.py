"""ROUND 1: each head read at its own height from the uprights standing there. Shapes learned on the edition's OTHER pages (single signs written right)."""
from pop import *
import warnings; warnings.filterwarnings('ignore')
C=pickle.load(open(S+'cases.pkl','rb')); PR=pickle.load(open(S+'prof.pkl','rb'))
CFG=dict(src='raw')
from lost18 import L18
def is18(n): return n['printed'] and n['status']=='lost' and (n['pub'],n['ins'],str(n['bar'])) in L18
def at(p,x,f,r=0.08):
    m=np.abs(p['x']-x)<=r
    return f(m)
INIT={'natural':[(1.7,.9),(.9,1.7)],'sharp':[(1.35,1.4),(1.5,1.25)],'flat':[(1.95,.7),None]}
def cand(p,kind,mod):
    """best place for this kind: cost and x"""
    x=p['x'];U=p['U'];D=p['D'];on=p['core']>=.6
    M=mod[kind]; best=(9e9,None,None)
    idx=[i for i in range(len(x)) if on[i] and x[i]>=-2.7 and x[i]<=-0.25]
    e1=np.abs(U-M['L'][0])/M['sL'][0]+np.abs(D-M['L'][1])/M['sL'][1]
    if kind!='flat':
        e2=np.abs(U-M['R'][0])/M['sR'][0]+np.abs(D-M['R'][1])/M['sR'][1]
    for i in idx:
        if e1[i]>9: continue
        if kind=='flat':
            m=(x>=x[i]+.3)&(x<=x[i]+.85)
            if m.sum()==0: continue
            # bowl: ink at the right standing at the height, short above and below
            ok=(U[m]<=1.05)&(D[m]<=.85)&(p['core'][m]>=.6)&(U[m]>.2)
            tail=(D[m]>=1.2)
            c=e1[i]+(0 if ok.sum()*(x[1]-x[0])>=.08 else 4)+(3 if tail.any() else 0)
            if c<best[0]: best=(c,x[i],None)
        else:
            m=np.nonzero(on&(x>=x[i]+M['d']-.22)&(x<=x[i]+M['d']+.22))[0]
            if not len(m): continue
            j=m[np.argmin(e2[m])]; c=e1[i]+e2[j]
            if c<best[0]: best=(c,x[i],x[j])
    return best
def learn(train,mod=None):
    mod=mod or {k:dict(L=v[0],R=v[1],sL=(.2,.15),sR=(.2,.15),d={'natural':.6,'sharp':.5,'flat':0}[k]) for k,v in INIT.items()}
    new={}
    for k in INIT:
        F=[]
        for i in train:
            n=C[i]
            if n['printed']!=k: continue
            p=PR[i][CFG['src']]; c,a,b=cand(p,k,mod)
            if a is None or c>8: continue
            ia=np.argmin(abs(p['x']-a)); r=[p['U'][ia],p['D'][ia]]
            if b is not None: ib=np.argmin(abs(p['x']-b)); r+=[p['U'][ib],p['D'][ib],b-a]
            F.append(r)
        F=np.array(F); md=np.median(F,0); s=np.maximum(1.48*np.median(abs(F-md),0),.1)
        new[k]=dict(L=tuple(md[:2]),sL=tuple(s[:2]),R=tuple(md[2:4]) if k!='flat' else None,sR=tuple(s[2:4]) if k!='flat' else None,d=md[4] if k!='flat' else 0,n=len(F))
    return new
def models():
    out={}
    for pub in('bra','lit'):
        for pg in sorted({n['page'] for n in C if n['pub']==pub}):
            tr=[i for i,n in enumerate(C) if n['pub']==pub and n['page']!=pg and n['n']==1 and n['status']=='right' and n['printed'] in INIT]
            out[(pub,pg)]=learn(tr,learn(tr))
    return out
def name(costs,accept,margin):
    o=sorted(costs.items(),key=lambda t:t[1][0]); 
    if o[0][1][0]<=accept and o[1][1][0]-o[0][1][0]>=margin: return o[0][0]
    return None
def report(ans,verbose=True,title=''):
    T=collections.Counter(); bad=[]
    for i,n in enumerate(C):
        if i not in ans: continue
        g=ans[i]; sit='18' if is18(n) else ('stack' if sum(1 for m in n['mates'] if m['printed'])>1 else 'chord' if n['n']>1 else 'single')
        if n['printed']: r='reads' if g==n['printed'] else 'silent' if not g else 'WRONG'
        else: r='silent' if not g else 'samespell' if g==n['spell'] else 'INVENTS'
        T[(n['pub'],sit,'printed' if n['printed'] else 'none',n['status'],r)]+=1
        if r in('WRONG','INVENTS'): bad.append((r,sit,i,n,g))
    print('==',title)
    for pub in('bra','lit'):
        print(pub,'18: reads %d wrong %d silent %d'%tuple(T[(pub,'18','printed','lost',r)] for r in('reads','WRONG','silent')),end=' | ')
        for sit in('stack','chord','single'):
            print('%s right: %d/%d/%d'%((sit,)+tuple(T[(pub,sit,'printed','right',r)] for r in('reads','WRONG','silent'))),end=' | ')
        print('none(right notes): silent %d same %d INVENTS %d'%tuple(sum(T[(pub,s,'none','right',r)] for s in('stack','chord','single')) for r in('silent','samespell','INVENTS')))
    return bad
if __name__=='__main__':
    M=models()
    for k in(('bra',14),('lit',5)): 
        for q in INIT: print(k,q,{a:(np.round(b,2).tolist() if b is not None else None) for a,b in M[k][q].items()})
    K={}
    for i,n in enumerate(C): K[i]={k:cand(PR[i]['raw'],k,M[(n['pub'],n['page'])]) for k in INIT}
    pickle.dump(K,open(S+'r1.pkl','wb'))
    for ac,mg in((6,2),(8,3),(12,4),(12,8),(20,8)): report({i:name(K[i],ac,mg) for i in K},title=f'accept {ac} margin {mg}')
