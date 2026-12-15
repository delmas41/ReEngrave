import sys,collections
sys.path.insert(0,'.'); sys.path.insert(0,'/private/tmp/claude-501/s/939606582134/scratchpad')
from an2552 import V,r
by=collections.defaultdict(list)
for v in V: by[v['quantity']].append(v)
print('movement_spans',[ (v['outcome'],str(v.get('value'))[:300],v.get('reason')) for v in by['movement_spans']])
print('part_partition',[(v['outcome'],str(v.get('value'))[:300],v.get('reason')) for v in by['part_partition']])
sysct={tuple(v['subject'].split('/')[1:]):v for v in by['system_staff_count']}
for k in sorted(sysct,key=lambda k:tuple(map(int,k))):
    v=sysct[k]; p,s=k
    sts=sorted([x for x in by['staff_ordinal'] if x['subject'].startswith(f'staff/{p}/{s}/')],key=lambda x:int(x['subject'].split('/')[3]))
    print(f'--- p{p} s{s} staves {v.get("value")} ({v["reason"]}) ordinals {len(sts)}')
    for x in sts:
        sub=x['subject']
        def g(q):
            for y in by[q]:
                if y['subject']==sub: return y
        i=g('instrument');c=g('clef');k_=g('key_signature');pn=g('part_name');sl=g('slot_index')
        f=lambda y:(None if y is None else (y['outcome'][:3], (str(y.get('value'))[:24] if y['outcome']!='abstained' else y.get('reason'))))
        print(sub.split('/')[3], 'inst',(i['value']['name'] if i and i['outcome']=='decided' else f(i)), (i or {}).get('reason') if i and i['outcome']=='decided' else '', '| clef',f(c),'| key',f(k_),'| slot',f(sl))
    for q in ('meter','system_key'):
        for y in by[q]:
            if y['subject']==f'system/{p}/{s}': print('  ',q,y['outcome'],str(y.get('value'))[:60],y.get('reason'))
