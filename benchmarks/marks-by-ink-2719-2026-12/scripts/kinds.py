import pickle,collections
R=pickle.load(open('run.pkl','rb')); c=collections.Counter()
for r in R:
    for (k,t),q in r[3]:
        z=r[6].get((k,t))
        if z: c[(q['pl'],q['p'],'his '+('wedge' if z['wedge'] else 'dot'),'ours '+q['kind'], 'part' if q.get('part') else 'on line' if q['online']>.12 else '')]+=1
for k,v in sorted(c.items()):
    if k[2][4:]!=k[3][5:]: print(k,v)
