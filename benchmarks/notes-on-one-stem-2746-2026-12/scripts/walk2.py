import json,collections,pathlib,re
from tools.omr.staged import judged as J
W='/private/tmp/claude-501/s/856574397030/scratchpad/probeEF'
exec(open(W+'/both.py').read().split("allrows=[]")[0])
exec(open(W+'/common.py').read())
allrows=json.load(open(W+'/both.json'))
rg2={r['rg']+r['plate']:r for r in allrows}
# boxes and walk rows
out=[]
for plate,pages,rec,arm in SETS:
    sym=json.load(open(arm+'.symbols.json'))
    hosts=[dict(h,pitch=np_(h['pitch'])) for h in sym['hosts']+sym.get('unprinted',[]) if h.get('pitch') and h.get('rg','').startswith('glyph/')]
    hb={h['rg']:h for h in hosts}
    obs={}; pos={}
    it=(json.loads(l) for l in open(rec)) if rec.endswith('jsonl') else J.iter_array(pathlib.Path(rec),'observations')
    for o in it:
        if o['quantity']=='far_chord_stem_walk': obs[o['subject']]=o
        if o['quantity']=='notehead_staff_position': pos[o['subject']]=float(o['value'])
    K=collections.defaultdict(collections.Counter); seg=collections.defaultdict(collections.Counter)
    for h in hosts:
        p=tuple(map(int,h['rg'].split('/')[1:5])); q=pos.get(h['rg'])
        if q is not None and abs(q-round(q))<0.3 and -1<=q<=9: K[p][dia(h['pitch'])+round(q)]+=1; seg[p[:3]][dia(h['pitch'])+round(q)]+=1
    for sub,o in obs.items():
        if sub not in hb: continue
        d=o['detail']; heads=[h for h in d.get('heads',[]) if isinstance(h.get('place'),(int,float))]
        if len(heads)<2 or d.get('why'): continue
        p=tuple(map(int,sub.split('/')[1:5]))
        if p[0] not in pages: continue
        ks=K.get(p) or seg.get(p[:3])
        if not ks: continue
        k=ks.most_common(1)[0][0]
        h=hb[sub]
        its=[i for i in items.get((plate,)+p,[]) if i['kind']=='pitch' and i.get('got')==h['pitch']]
        if not its: continue
        cur=k-dia(h['pitch']); his=k-dia(its[0]['truth'])
        cy=h['cy']; near=min(heads,key=lambda z:abs(z['yc']-cy))
        third=any(abs(a['place']-b['place'])==2 for a in heads for b in heads)
        out.append(dict(plate=plate,sub=sub,where=its[0]['where'],cur=cur,new=near['place'],his=his,verdict=its[0]['verdict'],dy=abs(near['yc']-cy)/(d.get('sp') or 30),third=third,split='split' in (d.get('runs') or []),unmatched=(d.get('heads_of') or {}).get(sub) is None))
json.dump(out,open(W+'/walk2.json','w'))
for cond,f in [('all',lambda r:True),('nearest head within 0.4 sp',lambda r:r['dy']<=0.4),('within .4 and the heads a third apart',lambda r:r['dy']<=.4 and r['third']),('within .4, box unmatched by the walk',lambda r:r['dy']<=.4 and r['unmatched'])]:
    c=collections.Counter()
    for r in out:
        if not f(r): continue
        s='B' if r['plate']=='brahms' else 'L'
        if r['new']==r['cur']: c[(s,'unchanged',r['verdict']=='right')]+=1
        else: c[(s,'moves', 'right->WRONG' if r['verdict']=='right' else ('lost->right' if r['new']==r['his'] else 'lost, still wrong'))]+=1
    print(cond,sorted(c.items()))
    for r in out:
        if f(r) and r['new']!=r['cur'] and r['verdict']!='right' and r['new']==r['his']: print('     fixes',r['where'],r['sub'])
