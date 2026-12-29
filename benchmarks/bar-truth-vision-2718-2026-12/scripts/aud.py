import json
from dry import *
D=json.load(open('../ledger-1228/causes.sc.json')); K=pickle.load(open('dry.pkl','rb')); L=pickle.load(open('lost.pkl','rb'))
C=collections.Counter()
for r in [r for v in D.values() for r in v if r['kind']=='staccato' and r['stage'].startswith('after')]:
    p=r['page'];g=staves('bra',p)[2]; sp=pieces('bra',p)['sp']
    b=next(o['detail']['bbox_page_px'] for o in g['glyph_box'] if o['subject']==r['evidence']['box'] and 'value' in o)
    bx,by=(b[0]+b[2])/2,(b[1]+b[3])/2; k=('bra',p,r['system'],r['staff'],r['cell']); t=round(float(r['t']),3)
    x=[l for l in L if l['pl']=='bra' and l['p']==p and tuple(l['key'][-3:])==k[2:] and abs(float(l['t'])-t)<.01]
    q=K[('bra',p)].get((k,t)); hs=x[0]['hs'] if x else []
    if q is not None: d=(round((bx-q['cx'])/sp,2),round((by-q['cy'])/sp,2))
    else: d=None
    hx=np.mean([(h['box'][0]+h['box'][2])/2 for h in hs]) if hs else None; T=min(h['box'][1] for h in hs) if hs else None;B=max(h['box'][3] for h in hs) if hs else None
    toh=None if hx is None else (round((bx-hx)/sp,2),'%.1f above'%((T-by)/sp) if by<T else '%.1f below'%((by-B)/sp) if by>B else 'within')
    # who else has a staccato at that box by our ink finding
    own=[(kk[2:],tt,qq['v']) for (kk,tt),qq in K[('bra',p)].items() if abs(qq['cx']-bx)<.35*sp and abs(qq['cy']-by)<.45*sp]
    same=d is not None and abs(d[0])<.4 and abs(d[1])<.5
    other=[o for o in own if not(o[0]==k[2:] and o[1]==t)]
    v='box on the lost mark itself' if same else 'box is another note\'s mark' if other else 'no ink find to compare' if d is None else 'box elsewhere'
    C[v]+=1; print(p,r['where'],t,'|',v,'| box',r['reason'][6:],r['evidence']['box'],'from ink',d,'from head',toh,'| ink owner of box',own)
print(C)
