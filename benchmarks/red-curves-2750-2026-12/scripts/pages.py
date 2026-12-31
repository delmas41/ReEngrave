import json,sys,gc
for f in sys.argv[1:]:
    r=json.load(open(f)); r=r.get('record',r)
    v=[x for x in r['verdicts'] if x['quantity']=='page_arc_binding']
    n=sum(len(((x.get('detail') or {}).get('runs')) or []) for x in v)
    print(f.split('scratchpad/')[1], sorted({x['subject'] for x in v})[:12], len(v), n, flush=True)
    del r,v; gc.collect()
