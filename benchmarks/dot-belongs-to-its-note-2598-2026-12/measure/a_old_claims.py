"""2.598 A: which claim rows name given page-stroke ordinals (frozen-sample record of 2026-11-05, READ ONLY; an older gather).  a_old_claims.py PLATE PAGE ord,ord,..."""
import json, sys
F={'litolff':'beethoven5-litolff-mvt1-whole-m4b-sample.record.json','brahms':'brahms1-breitkopf-mvt1-whole-m4b-sample.record.json'}
plate,pgn,ords=sys.argv[1],sys.argv[2],{int(x) for x in sys.argv[3].split(',')}
d=json.load(open('/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/'+F[plate])); r=d.get('record',d)
def pg(s):
    p=s.split('/'); return p[1] if len(p)>1 else ''
for o in r['observations']:
    if o['quantity']!='claimed_area' or pg(o['subject'])!=pgn: continue
    dt=o.get('detail') or {}
    ps={int(x[0] if isinstance(x,(list,tuple)) else x) for x in dt.get('page_strokes') or ()}
    if ps&ords:
        print(o['id'],o['subject'],o['value'],o.get('reader'),{k:(v if k!='page_strokes' else sorted(ps&ords)) for k,v in dt.items() if k in('owner','kind','area','page_strokes','claim','box','source')})
