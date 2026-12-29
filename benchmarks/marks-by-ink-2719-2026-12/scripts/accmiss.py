"""the accents missed on the clean pages: which limit each one failed"""
from accfresh import *
for p in(9,23):
    pl,p,K,B,sp=job(('bra',p)); d=prep(pl,p); Q=find(d); G=[q for q in K if not q['why'] and q['note']]
    for z in B:
        if any(abs(q['cx']-z[0])<.9*sp and abs(q['cy']-z[1])<.8*sp for q in G): continue
        print(p,'box %.2f at %d %d'%(z[3],z[0],z[1]),'kept but',[(q['why'],q['note']) for q in K if abs(q['cx']-z[0])<1.2*sp and abs(q['cy']-z[1])<1*sp])
        C=[q for q in Q if abs(q['cx']-z[0])<1.3*sp and abs(q['cy']-z[1])<.9*sp]
        for q in sorted(C,key=lambda q:-q['s'])[:3]:
            m=measure(d,q); print('    s %.2f lift %.2f inn %.2f out %.2f'%(q['s'],q['lift'],q['inn'],q['out']),{k:(round(v,2) if isinstance(v,float) else v) for k,v in (m or {}).items() if k!='b'})
