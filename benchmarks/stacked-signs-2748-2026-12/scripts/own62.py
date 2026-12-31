import own6 as own; from own6 import *; from sheet import *
import sheet as SH
pp,ans,dbg=pickle.load(open(S+'own6U.pkl','rb'))
AL={'#':'sharp','b':'flat','natural':'natural','##':'dsharp','bb':'dflat',None:None}
T=collections.Counter(); D=[]
for i,n in enumerate(pp):
    a=n['acc']; val=AL.get(a[0],a[0]) if a else None; src=a[1] if a else 'none'
    pr=[AL.get(v,v) for v,r in n['accs'] if any(k in r for k in('printed','sign_read','sign_by','sign_before'))]; n['today']=pr[-1] if pr else None; n['src']=src; n['eff']=val or 'natural'
    g=ans[i]; k=('chord' if n['n']>1 else 'single')
    if n['today']: v='same sign' if g==n['today'] else 'silent' if not g else 'DIFFERS'
    else: v='silent' if not g else 'adds, same spelling' if g==n['eff'] else 'ADDS'
    T[(n['pub'],k,'sign today' if n['today'] else 'no sign today',v)]+=1
    if v in('DIFFERS','ADDS','adds, same spelling'): D.append((v,i))
for a in sorted(T.items()): print(*a)
D.sort(key=lambda t:t[0]!='DIFFERS'); Q=[(v,pp[i],ans[i]) for v,i in D if v!='adds, same spelling']
print(len(Q))
for v,n,g in Q: print(v,n['pub'],n['page'],n['ins'],n['bar'],n['pitch'],'today',n['today'],n['src'],'eff',n['eff'],'read',g,'n',n['n'])
sheet([q[1] for q in Q][:48],'own6U.png',lambda i,n:'%d %s%d %s %s %s>%s'%(i,n['pub'],n['page'],n['ins'],n['bar'],n['today'] or '-'+n['eff'],Q[i][2]),cols=10,W=190,H=270)
