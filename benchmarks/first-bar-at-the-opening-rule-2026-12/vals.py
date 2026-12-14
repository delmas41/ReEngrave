import sys,collections
sys.path.insert(0,'.')
from tools.omr.staged.record_io import load_record
R=load_record(sys.argv[1])['record']
out=collections.defaultdict(dict)
for v in R['verdicts']:
    if v['quantity'] in ('clef','key_signature') and v['subject'].startswith('staff/') and v['outcome']=='decided':
        p=v['subject'].split('/'); k=(int(p[1]),int(p[2]),int(p[3]))
        if v['quantity'] not in out[k]:
            val=v['value']; 
            if isinstance(val,dict): val={a:b for a,b in val.items() if a in ('kind','line','sign','fifths','raw','clef','count')} or str(val)[:60]
            out[k][v['quantity']]=(str(val)[:50], 'I' if str(v['decider']).startswith('infer') else 'R')
for k in sorted(out): print(k, out[k])
