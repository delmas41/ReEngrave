exec(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2591/load.py').read())
plate=sys.argv[1]
rows=json.load(open('%s/bnd_%s_off.json'%(S,plate)))
rec=load(plate,'off'); obs=rec['observations']
gb={o['subject']:o for o in obs if o['quantity']=='glyph_box'}
pos={o['subject']:o['detail'].get('rounded') for o in obs if o['quantity']=='notehead_staff_position'}
def cx(g): b=gb[g]['detail']['bbox_page_px']; return (b[0]+b[2])/2
def col(g,sp):
    pre='/'.join(g.split('/')[:5])+'/'
    return [k for k,o in gb.items() if k.startswith(pre) and o['detail'].get('category')=='notehead' and abs(cx(k)-cx(g))<0.9*sp and k!=g]
parows={o['id']:o for o in obs if o['quantity']=='page_arc'}
for r in rows:
    sp=parows[r['row']]['detail']['space_page_px']
    pa=set(pos.get(k) for k in col(r['start'],sp))-{None,r['pa']}; pz=set(pos.get(k) for k in col(r['stop'],sp))-{None,r['pz']}
    hold=bool(pa&pz)
    print('%-7s %-18s %-14s partnerA %s partnerZ %s other-note-holds %s arcpartner %s'%(r.get('label2'),r['where'],str(r['kind'] or r['why'])[:14],sorted(pa),sorted(pz),hold,[(q['kind'] or q['why'])[:8]+(':same' if q['same'] else ':diff') for q in r['partner']]))
