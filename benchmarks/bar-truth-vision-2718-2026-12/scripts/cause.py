from dry import *
import lost as LL
from lost2 import wide
K=pickle.load(open('dry.pkl','rb')); L=pickle.load(open('lost.pkl','rb')); C=collections.Counter(); out=[]
beat={('bra',5,'86','Contrabass'),('bra',5,'90','Contrabass'),('bra',25,'473','Violin'),('bra',25,'478','Cello'),('bra',25,'475','Contrabass'),('bra',25,'485','Cello'),('bra',25,'491','Cello')}
for r in L:
    pl,p=r['pl'],r['p']; k=(pl,p)+tuple(r['key'][-3:]); t=round(float(r['t']),3); q=K[(pl,p)].get((k,t)); sp=pieces(pl,p)['sp']
    boxes=[(c,sc,s) for s,c,x,sc in LL.gb(pl,p) if c in LL.DOTC and q is not None and abs((x[0]+x[2])/2-q['cx'])<.4*sp and abs((x[1]+x[3])/2-q['cy'])<.5*sp]
    if r['k'][0]=='boxed': c='boxed, then dropped'
    elif r['k'][0] not in('never boxed','boxed'): c='its note is not written at its beat'
    elif q is not None: c='boxed on the ink find' if boxes else 'never boxed: '+('stands past or beside the stem' if q['zone'] in('tip','stem') else 'plain at the head')
    else: c='never boxed: touches a slur, line or letter, or no mark seen'
    C[(c,pl)]+=1; out.append((c,pl,p,r['bar'],r['name'],t,'W' if r['wedge'] else 'D',r['k'],'read' if q is not None else 'not read',boxes[:1]))
for k,v in sorted(C.items()): print(v,k)
for o in out:
    if 'plain' not in o[0] and 'past' not in o[0]: print(o)
print(collections.Counter((o[1],o[-2],o[6]) for o in out))
