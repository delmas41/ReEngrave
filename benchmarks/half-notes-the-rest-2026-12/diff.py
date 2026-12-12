import json, sys, collections
off=json.load(open(sys.argv[1])); on=json.load(open(sys.argv[2]))
def idx(S): return {(h.get('rg') or (h['page'],round(h['cx']),round(h['cy']))): h for h in S['hosts']}
A,B=idx(off),idx(on)
gained=[B[k] for k in B if k not in A]; lost=[A[k] for k in A if k not in B]
changed=[(A[k],B[k]) for k in A if k in B and (A[k].get('type'),A[k].get('pitch'),A[k].get('blue'))!=(B[k].get('type'),B[k].get('pitch'),B[k].get('blue'))]
print('gained',len(gained),collections.Counter((h.get('kind'),h.get('type'),h.get('blue')) for h in gained))
print('lost',len(lost),collections.Counter((h.get('kind'),h.get('type')) for h in lost))
print('changed',len(changed),collections.Counter(((a.get('type'),b.get('type'))) for a,b in changed))
for k in ('red_bars','notes_not_written'):
    f=lambda v: len(v) if isinstance(v,(list,dict)) else v
    print(k, f(off.get(k)), f(on.get(k)))
json.dump(dict(gained=gained,lost=lost,changed=changed),open(sys.argv[3],'w'))
