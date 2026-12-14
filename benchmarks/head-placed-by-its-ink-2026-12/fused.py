import pickle,numpy as np,collections,sys
sys.path.insert(0,'.')
P='/private/tmp/claude-501/s/939606582134/scratchpad/'
res=pickle.load(open(P+'p505/heads2.pkl','rb'))
INK={2:np.load(P+'w/bin/lit2.npz')['ink'],3:np.load(P+'w/bin/lit3.npz')['ink']}
c=collections.Counter()
for r in res['litolff']:
    if r.get('_k','').startswith('stack-upper-hollow'):
        h=r['host']; ub=h['box']
        lows=[m for m in r['mates'] if (m['box'][1]+m['box'][3])/2>(ub[1]+ub[3])/2 and abs((m['box'][1]+m['box'][3])/2-(ub[1]+ub[3])/2)<2.2*r['sp']]
        lb=min(lows,key=lambda m:m['box'][1])['box']
        x0=int(max(ub[0],lb[0])); x1=int(min(ub[2],lb[2]))
        w=x1-x0
        if w<3: c['no_overlap']+=1; continue
        ink=INK[h['page']]
        ya=int((ub[1]+ub[3])/2); yb=int((lb[1]+lb[3])/2)
        # is there a row between the two centres where the ring's ink is broken: each column-run? use: white path left-right? simpler: rows mostly white
        rows=[ink[y,x0:x1].mean() for y in range(ya,yb)]
        # fused if every row between has ink in at least one column -> look for a row with ink < 0.15
        sep=min(rows) if rows else 1
        fused = sep>=0.15
        ok='R' if r['_d']==0 else 'W'
        c[(ok,'fused' if fused else 'separate')]+=1
        if ok=='W': print(r['item']['page'],r['item']['where'],r['item']['got'],'min row ink %.2f'%sep, 'gap boxes %.2f sp'%((lb[1]-ub[3])/r['sp']))
print(c)
