import json, sys
sys.argv=[sys.argv[0]]
import geo, stack
R=json.load(open('rows.json'))
out=[]
for r in R:
    if r['plate']!='litolff' or not r['rg'] or r['kind']!='pitch': continue
    if r['verdict']=='right': d=0
    elif r['verdict']=='wrong' and r['cls'].startswith('step'): d=int(r['cls'][4:])
    else: continue
    g=r['rg']; p=int(g.split('/')[1])
    pr=geo.rows(g,'notehead_staff_position')
    bx=geo.rows(g,'glyph_box')
    if not pr or not bx: continue
    o=geo.head(g)
    L=o['local'] if all(x is not None for x in o['local']) else o['comb']
    st=stack.stack_heads(geo.page(p),o['box'],o['sp'],lambda y: geo.pos_against(y,L))
    o.update(where=r['where'],sub=r['sub'],truth=r['truth'],got=r['got'],seen=r.get('seen'),d=d,truth_pos=o['rec_detail']['rounded']+d,verdict=r['verdict'])
    if st:
        bp=o['pos_box_local'] if o['pos_box_local'] is not None else o['rec_pos']
        o['st']=dict(E=st['E'],n=st['n'],heads=st['heads']); o['pick']=min(st['heads'],key=lambda h:abs(h-bp))
    out.append(o)
json.dump(out,open('all.json','w'))
print(len(out))
