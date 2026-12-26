import json,sys
sys.path.insert(0,'.')
import inkarc as IA, crop as CR
tag, rowsf, outd, sel = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(',')
pl='bra' if tag=='br014' else 'fs'
V,O=IA.load_facts('arms/%s.unset.facts.json'%tag)
runs={o['id']:o for o in O['page_arc']}
heads={o['subject']:o['detail']['bbox_page_px'] for o in O['glyph_box'] if (o.get('detail') or {}).get('bbox_page_px')}
for r in json.load(open(rowsf)):
    if r['A'] not in sel: continue
    run=runs.get(r.get('run')); pts=run['detail']['points'] if run else []
    sp=run['detail']['space_page_px'] if run else 30
    bx=[(heads[r['A']],(0,180,0)),(heads[r['B']],(255,0,0))]
    for s in ('ink_left','ink_right'):
        h=(r.get(s) or {}).get('head')
        if h and h not in (r['A'],r['B']) and h in heads: bx.append((heads[h],(0,0,255)))
    lab='%s %s %s/%s'%(r['A'],r['pa'],r['placeA'],r['placeB'])
    CR.crop(pl,r['page'],bx,pts,'%s/%s.png'%(outd,r['A'].replace('/','_')),sp,label=lab)
