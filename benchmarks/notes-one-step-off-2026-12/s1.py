import json, sys
sys.argv=[sys.argv[0]]
import geo
R=json.load(open('rows.json'))
out=[]
for r in R:
    if r['plate']!='litolff' or not r['rg']: continue
    if r['verdict']=='wrong' and r['cls'].startswith('step'):
        d=int(r['cls'][4:])
    else: continue
    o=geo.head(r['rg']); 
    if o is None: continue
    o.update(where=r['where'],sub=r['sub'],truth=r['truth'],got=r['got'],seen=r['seen'],d=d)
    o['truth_pos']=o['rec_detail']['rounded']+d
    out.append(o)
json.dump(out,open('cases.json','w'))
for o in out:
    f=lambda v: '  -  ' if v is None else '%5.2f'%v
    print('%-22s %-9s %-5s->%-5s %-6s d%+d rec %5.2f tp %2d | box_loc %s trim_loc %s inkc_loc %s | %s %s sz%s clip%s fit%s off%s'%(o['where'],o['sub'],o['truth'],o['got'],o['seen'],o['d'],o['rec_pos'],o['truth_pos'],f(o['pos_box_local']),f(o.get('pos_trim_local')),f(o.get('pos_inkc_local')),o['cls'][8:],o['head_how'],o['mg_size'],o['stack_clipped'],o['stack_fit'] and o['stack_fit'][2],o['offset'] and o['offset'].get('offset_px')), {k:v for k,v in o['rec_detail'].items() if k not in ('residual','rounded')})
