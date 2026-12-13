import json, collections, sys
plate=sys.argv[1]
d=json.load(open('out/census2457/%s.census.json'%plate)); c=json.load(open('out/census2457/%s.slim.json'%plate))
SCRAP=('clipped_fragment','claimed_by','on_a_dynamic_letter','notehead_is_a_duplicate_box','belongs_to_a_nearer_staff')
def isscrap(f): return f is None or any(s in f for s in SCRAP) or f.startswith('owned_by')
pk={(p['page'],p['system'],p['staff'],p['cell']):p for p in d['partial']}
cnt=collections.Counter(); out=[]
for b in d['red']:
    k=(b['page'],b['system'],b['staff'],b['cell']); ck="%d/%d/%d/%d"%k; cc=c.get(ck,{'obs':[],'fates':{}})
    cq=b['counted_quarters']; want=b['want_quarters']
    delta=[round(x-want,2) for x in cq]
    heads=[(o['sub'],o['val'][0]) for o in cc['obs'] if o['val'][0].startswith(('notehead','rest'))]
    refused=[(cc['fates'].get(s),cl) for s,cl in heads if cc['fates'].get(s) not in (None,'written','written_relocated')]
    real=[f for f,cl in refused if not isscrap(f)]
    why=pk.get(k,{}).get('why')
    sign='long' if min(delta)>0 else ('short' if max(delta)<0 else 'mixed')
    key=(sign, 'two_voice' if b['two_voice'] else 'one_voice', 'refused:'+','.join(sorted(set(real))) if real else 'nothing_refused')
    cnt[key]+=1; out.append(dict(k=ck,measure=b['measure'],key=key,delta=delta,why=why,rows=[(r['kind'],r['beats'],r['status']) for r in b['rows']],refused=refused))
for kk,v in sorted(cnt.items(), key=lambda x:-x[1]): print(v,kk)
print(collections.Counter((o['key'][0],tuple(o['delta'])) for o in out).most_common(20))
json.dump(out,open('out/census2457/%s.rb.json'%plate,'w'))
