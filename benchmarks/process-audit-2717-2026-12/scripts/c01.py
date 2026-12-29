import collections,json
from order import load
R=[r for v in json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/ledger-1228/causes.sc.json')).values() for r in v if r['first_loss']]
W=collections.defaultdict(list)
for r in R:
    e=r['evidence'] if isinstance(r['evidence'],dict) else {}
    if e.get('box') and str(r['cause'])[:3] in('C01','C02','C03','C04','C13'): W[('lit' if 'lit' in r['src'] else 'bra') if 'src' in r else r['publisher'][:3].lower(),int(r['page'])].append((r['cause'][:4],e['box'],r['hanging'],r['where']))
T=collections.Counter()
for (pl,p),L in W.items():
    pl={'lit':'lit','bre':'bra','bra':'bra'}.get(pl,pl)
    d=load('%s.p%d'%(pl,p)); I={}; B={}
    for o in d['observations']:
        if o['quantity']=='notehead_staff_position_ink': I[o['subject']]=o
        if o['quantity']=='notehead_staff_position': B[o['subject']]=o['value']
    for c,b,h,w in L:
        o=I.get(b)
        if o is None: k='no head place row'
        else:
            v=o['value']; far=not(-1.5<v<9.5); dt=o['detail']
            k='far: ledger lines' if far else 'ink' if 'head_place_from_ink' in dt else 'box centre (ink reader refused)'
            if k=='ink' and b in B and round(B[b])!=round(v): k='ink, box place differs'
        T[(pl,c,k)]+=1; T[(pl,c,k,'hanging')]+=(h if isinstance(h,int) else len(h) if h else 0)
for k,v in sorted(T.items(),key=str): print(v,k)
