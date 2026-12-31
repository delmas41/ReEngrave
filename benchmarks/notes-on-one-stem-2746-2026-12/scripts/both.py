import json,collections,pathlib,re
from tools.omr.staged import judged as J
W='/private/tmp/claude-501/s/856574397030/scratchpad/probeEF'; S='/private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/saved'
A='/private/tmp/claude-501/s/856574397030/scratchpad/l2743/arm'
exec(open(W+'/common.py').read())
B1='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/claim-readout-slices-bra01.unset/observations.jsonl'
SETS=[('litolff-fullsize',[1,2,3],S+'/lit03.rec.json',W+'/arm/litolff-fullsize.lit03'),('litolff-fullsize',[5],S+'/lit45.rec.json',W+'/arm/litolff-fullsize.lit45'),
('brahms',[4,5],S+'/bra35.rec.json',W+'/arm/brahms.bra35'),('brahms',[14],S+'/bra1314.rec.json',A+'/brahms.bra1419'),('brahms',[1],B1,A+'/brahms.bra01')]
items={tuple(k):v for k,v in json.load(open(W+'/items.json'))}
QS=('far_chord_stem_walk','stacked_head_fit','notehead_staff_position','half_note_heads_along_stem')
allrows=[]
for plate,pages,rec,arm in SETS:
    sym=json.load(open(arm+'.symbols.json'))
    hosts=[dict(h,pitch=np_(h['pitch'])) for h in sym['hosts']+sym.get('unprinted',[]) if h.get('pitch') and h.get('rg','').startswith('glyph/')]
    obs=collections.defaultdict(dict)
    if rec.endswith('jsonl'):
        it=(json.loads(l) for l in open(rec))
    else: it=J.iter_array(pathlib.Path(rec),'observations')
    for o in it:
        if o['quantity'] in QS: obs[o['subject']][o['quantity']]=o
    # clef constant per (page,sys,staff,cell): dia(pitch)+step
    K=collections.defaultdict(collections.Counter); seg=collections.defaultdict(collections.Counter)
    for h in hosts:
        p=tuple(map(int,h['rg'].split('/')[1:5])); q=obs.get(h['rg'],{}).get('notehead_staff_position')
        if q is None: continue
        s=float(q['value'])
        if abs(s-round(s))<0.3 and -1<=s<=9: K[p][dia(h['pitch'])+round(s)]+=1; seg[p[:3]][dia(h['pitch'])+round(s)]+=1
    done=set()
    for h in hosts:
        p=tuple(map(int,h['rg'].split('/')[1:5]))
        if p[0] not in pages or h['rg'] in done: continue
        done.add(h['rg'])
        ks=K.get(p) or seg.get(p[:3])
        if not ks: continue
        k=ks.most_common(1)[0][0]
        o=obs.get(h['rg'],{})
        walk=None
        w=o.get('far_chord_stem_walk')
        if w:
            d=w['detail']
            if w['value']!=-1000: walk=w['value']
            else:
                n=(d.get('heads_of') or {}).get(h['rg'])
                if n is not None and n<len(d.get('heads') or []): walk=d['heads'][n].get('place')
        fit=o.get('stacked_head_fit'); fit=fit['value'][2] if fit else None
        if walk is None and fit is None: continue
        its=[i for i in items.get((plate,)+p,[]) if i['kind']=='pitch' and i.get('got')==h['pitch']]
        if not its: continue
        it0=its[0]
        cur=k-dia(h['pitch'])
        allrows.append(dict(plate=plate,page=p[0],p=p,rg=h['rg'],pitch=h['pitch'],truth=it0['truth'],verdict=it0['verdict'],cur=cur,walk=walk,walkv=w['value'] if w else None,fit=fit,his=k-dia(it0['truth']),where=it0['where']))
json.dump(allrows,open(W+'/both.json','w'))
print(len(allrows))
def side(r): return 'B' if r['plate']=='brahms' else 'L'
for name,f in [('walk',lambda r:r['walk']),('fit',lambda r:r['fit']),('walk&fit agree',lambda r:r['walk'] if r['walk'] is not None and r['walk']==r['fit'] else None)]:
    c=collections.Counter()
    for r in allrows:
        v=f(r)
        if v is None: continue
        far=r['cur']<=-2 or r['cur']>=10
        rd='agrees' if v==r['cur'] else 'differs'
        if rd=='agrees': c[(side(r),'far' if far else 'near',rd,'note right' if r['verdict']=='right' else 'note wrong')]+=1
        else:
            out='new==his' if v==r['his'] else 'new!=his'
            c[(side(r),'far' if far else 'near',rd,'right->WRONG' if r['verdict']=='right' else ('lost->right' if v==r['his'] else 'lost, still wrong'))]+=1
    print('==',name)
    for k,v in sorted(c.items()): print('  ',k,v)
