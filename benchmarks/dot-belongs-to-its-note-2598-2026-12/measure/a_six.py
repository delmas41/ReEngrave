"""2.598 A: trace the six judged dot bars in the saved mini-records (READ ONLY). Prints the duration verdict (used/detail) and the cell's boxes, OFF and ON."""
import json, sys
R='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/sample-read-2593-r8-20261217/out-full-%s/work/%s.%s.mini-record.json'
A=json.load(open('benchmarks/notehead-place-from-ink-2593-2026-12/answers/answers-2593-r9-dots.json'))
cache={}
def rec(plate,arm):
    k=(plate,arm)
    if k not in cache: cache[k]=json.load(open(R%(plate,plate,arm)))
    return cache[k]
want=[int(x) for x in sys.argv[1:]] or range(1,7)
for t in A['tiles']:
    if t['tile'] not in want: continue
    print('=== tile',t['tile'],t['plate'],t['page'],t['part'],t['bar'],t['ids'],'off',t['off'],'on',t['on'],'|',t['sean'])
    for arm in ('off','on'):
        r=rec(t['plate'],arm)
        obs={o['id']:o for o in r['observations']}
        for sid in t['ids']:
            for v in r['verdicts']:
                if v['subject']==sid and v['quantity']=='duration':
                    print(' ',arm,sid,v['value'],v['reason'],'missing',v.get('missing'),'used',[(u,obs[u]['subject'],obs[u]['value'][0]) if u in obs else u for u in v.get('used',[])])
                    dd=v.get('detail',{})
                    print('     detail keys',{k:(x if len(json.dumps(x,default=str))<200 else '...') for k,x in dd.items()})
