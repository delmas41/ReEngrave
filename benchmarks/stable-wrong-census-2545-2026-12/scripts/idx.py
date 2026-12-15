"""Index a 2.535 BASE gathered (adjudicated) record by cell: python3 idx.py plate -> plate.pkl"""
import json, pickle, sys, collections
W='/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a421747247311f11b/out/2535/w/'
plate=sys.argv[1]
d=json.load(open(W+plate+'.base1.gathered.record.json'))
r=d['record']
byc=collections.defaultdict(lambda: collections.defaultdict(list))
other=collections.defaultdict(list)
for kind in ('observations','verdicts','abstentions'):
    for o in r[kind]:
        s=o['subject']; p=s.split('/')
        o['_k']=kind[0]
        if p[0]=='glyph' and len(p)==6:
            byc[tuple(map(int,p[1:5]))][s].append(o)
        else:
            other[s].append(o)
pickle.dump(({k:dict(v) for k,v in byc.items()},dict(other)),open('/private/tmp/claude-501/s/939606582134/scratchpad/w/%s.pkl'%plate,'wb'))
print(len(byc),len(other))
