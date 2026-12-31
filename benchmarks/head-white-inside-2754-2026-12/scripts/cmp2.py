import json, sys, collections
T={'ms','seconds','peak_rss_gb','elapsed','secs','t_s'}
def strip(x):
    if isinstance(x,dict): return {k:strip(v) for k,v in x.items() if k not in T}
    if isinstance(x,list): return [strip(v) for v in x]
    return x
def load(p): return json.load(open(p))
a,b=load(sys.argv[1]),load(sys.argv[2])
def ob(r):
    ids={o['id']:(o['subject'],o['quantity'],o['reader'],o.get('value')) for o in r['record']['observations']}
    c=collections.Counter(json.dumps(strip([o['subject'],o['quantity'],o['reader'],o.get('value'),o.get('detail'),o.get('score')]),sort_keys=True) for o in r['record']['observations'])
    return c,ids,len(r['record']['observations'])
ca,ia,na=ob(a); cb,ib,nb=ob(b)
x=ca-cb; y=cb-ca
q=collections.Counter(tuple(json.loads(k)[1:3]) for k in x); print('observations',na,nb,'only off',q.most_common(), '\n only on',collections.Counter(tuple(json.loads(k)[1:3]) for k in y).most_common())
for k in x:
    j=json.loads(k)
    if j[1] in ('claimed_area','note_mark','page_arc','page_beam_ink'):
        for k2 in y:
            j2=json.loads(k2)
            if j2[:3]==j[:3]: print('STILL DIFF',j[:3],[kk for kk in (j[4] or {}) if (j[4] or {}).get(kk)!=(j2[4] or {}).get(kk)])
# verdicts
def verd(r):
    out=collections.Counter(); 
    for sec in ('adjudication','evaluation','inference'):
        def walk(z):
            if isinstance(z,dict):
                if 'subject' in z and 'quantity' in z:
                    out[json.dumps([sec,z['subject'],z['quantity'],strip(z.get('value')),z.get('state') or z.get('outcome'),z.get('reason')],sort_keys=True,default=str)]+=1; return
                for v in z.values(): walk(v)
            elif isinstance(z,list):
                for v in z: walk(v)
        walk(r.get(sec) or {})
    for v in r['record'].get('verdicts',[]):
        out[json.dumps(['rec',v.get('subject'),v.get('quantity'),strip(v.get('value')),v.get('state'),v.get('decider'),v.get('reason')],sort_keys=True,default=str)]+=1
    return out
va,vb=verd(a),verd(b)
print('record keys',list(a['record']), sum(va.values()), sum(vb.values()))
for tag,d in (('OFF',va-vb),('ON',vb-va)):
    print(tag,len(d))
    for k in sorted(d)[:80]: print('  ',k[:260])
