import json,collections,pickle,sys
f=sys.argv[1]; out=sys.argv[2]
d=json.load(open(f)); r=d['record']
c=collections.Counter()
for k in ('observations','abstentions','verdicts'):
    for x in r[k]:
        s=x['subject'].split('/')[0]
        c[(k[0],s,x['quantity'])]+=1
for k,v in sorted(c.items()): print(k,v)
pickle.dump(r,open(out,'wb'))
