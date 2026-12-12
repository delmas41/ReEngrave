import json, numpy as np, collections
d=json.load(open('strokes.json'))
for plate,rows in d.items():
    kinds=collections.Counter(); gaps_in=[]; ex=[]
    for r in rows:
        sp=r['sp']; x=r['x']
        # per staff: chain of strokes containing the stroke nearest x, edge gaps <= 1.2 sp
        descr=[]
        for s in r['per']:
            st=sorted(s['strokes'])
            if not st: descr.append(None); continue
            i=min(range(len(st)),key=lambda k:abs((st[k][0]+st[k][1])/2-x))
            if abs((st[i][0]+st[i][1])/2-x)>0.8*sp: descr.append(None); continue
            ch=[st[i]]; j=i
            while j>0 and st[j][0]-st[j-1][1]-1<=1.2*sp: j-=1; ch.insert(0,st[j])
            j=i
            while j+1<len(st) and st[j+1][0]-st[j][1]-1<=1.2*sp: j+=1; ch.append(st[j])
            w=tuple('K' if (c-a+1)>=0.35*sp else 't' for a,c in ch)
            g=[(ch[k+1][0]-ch[k][1]-1)/sp for k in range(len(ch)-1)]
            descr.append((w,g,s['dl'],s['dr'],[(a+c)/2 for a,c in ch]))
        ws=collections.Counter(''.join(t[0]) for t in descr if t)
        if not ws: continue
        mode=ws.most_common(1)[0][0]
        dl=sum(1 for t in descr if t and t[2]); dr=sum(1 for t in descr if t and t[3]); n=len(descr)
        lab=mode+(':L' if dl*2>=n else '')+(':R' if dr*2>=n else '')
        kinds[lab]+=1
        if len(mode)>1:
            gs=[gg for t in descr if t and ''.join(t[0])==mode for gg in t[1]]
            cc=[ (t[4][-1]-t[4][0])/sp for t in descr if t and ''.join(t[0])==mode]
            gaps_in.append((max(gs),np.median(cc),r['page'],r['system'],x,lab))
            ex.append((r['page'],r['system'],x,lab,'edge gap med %.2f max %.2f sp; centre span %.2f sp'%(np.median(gs),max(gs),np.median(cc)),'dots L/R %d/%d of %d'%(dl,dr,n)))
    print(plate,dict(kinds))
    for e in ex: print('  ',e)
    # barline separations
    seps=[]
    for r in rows:
        xs=r['xs']; i=xs.index(r['x'])
        if i+1<len(xs): seps.append(((xs[i+1]-xs[i])/r['sp'],r['page'],r['system'],r['x'],xs[i+1]))
    seps.sort(); print('  narrowest barline separations (sp):',[(round(a,2),p,s,x) for a,p,s,x,_ in seps[:6]])
