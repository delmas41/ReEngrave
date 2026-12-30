import json,sys,pickle,collections
name=sys.argv[1]
d=json.load(open('/private/tmp/claude-501/s/856574397030/scratchpad/l2726/reads/saved/%s.rec.json'%name))
r=d.get('record',d)
obs=collections.defaultdict(list); ver=collections.defaultdict(list); ab=collections.defaultdict(list)
for o in r['observations']:
    if o['subject'].startswith(('glyph/','cell/','staff/','page/')): obs[o['subject']].append(o)
for v in r['verdicts']: ver[v['subject']].append(v)
for a in r.get('abstentions',[]): ab[a['subject']].append(a)
pickle.dump((dict(obs),dict(ver),dict(ab)),open(name+'.pkl','wb'),protocol=4)
print(name,len(obs),len(ver),len(ab),collections.Counter(o['quantity'] for l in obs.values() for o in l if 'sign' in o['quantity'] or 'accid' in o['quantity']))
