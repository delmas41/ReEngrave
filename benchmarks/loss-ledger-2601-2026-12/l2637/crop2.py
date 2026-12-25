import json, sys
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2637')
import inkarc as IA, crop as CR, cv2
tag, outd, sel = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
pl = 'bra' if tag == 'br014' else 'fs'
V, O = IA.load_facts('/private/tmp/claude-501/s/939606582134/scratchpad/l2637/arms2/%s.unset.facts.json' % tag)
runs = {o['id']: o for o in O['page_arc']}
heads = {o['subject']: o['detail']['bbox_page_px'] for o in O['glyph_box'] if (o.get('detail') or {}).get('bbox_page_px')}
for r in json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/l2637/rows2.%s.json' % tag)):
    if r['A'] not in sel:
        continue
    run = runs.get(r.get('run')); pts = run['detail']['points'] if run else []
    sp = run['detail']['space_page_px'] if run else 30
    core = r.get('core') or []
    bx = [(heads[r['A']], (0, 180, 0)), (heads[r['B']], (255, 0, 0))]
    for xy in core:
        bx.append(([xy[0] - 3, xy[1] - 3, xy[0] + 3, xy[1] + 3], (255, 0, 255)))
    h = r.get('heights') or []
    lab = '%s %s %s/%s h %s' % (r['A'], r['pa'], r['placeA'], r['placeB'], [round(x, 2) for x in h if x is not None])
    CR.crop(pl, int(r['page']), bx, pts, '%s/%s.png' % (outd, r['A'].replace('/', '_')), sp, label=lab)
