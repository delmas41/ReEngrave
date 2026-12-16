"""2.583: every head whose stem (head_stem_reach) ends outside its bar's crop (the cell box), per plate/page, with the written value the
duration verdict gave, from the saved gathered record + the arm's mini-record. Saved files only."""
import json, sys, collections, pathlib
SC = pathlib.Path('/private/tmp/claude-501/s/939606582134/scratchpad'); W = SC / 'l2583'
plate, arm = sys.argv[1], sys.argv[2]
rec = json.load(open(SC / ('read3/on/%s.on.gathered.record.json' % plate)))['record']
mini = json.load(open(SC / ('l2568r2/out/%s.%s.mini-record.json' % (plate, arm))))
cells = {}; reach = {}; box = {}; stems = collections.defaultdict(list)
for x in rec['observations']:
    q = x['quantity']
    if q == 'cell_box': cells[x['subject']] = x['value']
    elif q == 'head_stem_reach': reach[x['subject']] = x
    elif q == 'glyph_box' and x['value'][0].startswith('notehead') and x['reader'] in ('detector',): box[x['subject']] = x
dur = {}; ref = {}
for v in mini['verdicts']:
    if v['quantity'] == 'duration': dur[v['subject']] = v
    elif v['quantity'] == 'notehead_is_not_a_notehead': ref[v['subject']] = v
rows = []
for g, x in reach.items():
    p = g.split('/'); cs = 'cell/' + '/'.join(p[1:5]); cb = cells.get(cs)
    if not cb or g not in box: continue
    if ref.get(g, {}).get('value') is True: continue          # refused as not a head
    d = x['detail']; side = x['value']
    if side == 'up' and d.get('up_tip_y') is not None: out = d['up_tip_y'] < cb[1]; tip = d['up_tip_y']; edge = cb[1]
    elif side == 'down' and d.get('down_tip_y') is not None: out = d['down_tip_y'] > cb[3]; tip = d['down_tip_y']; edge = cb[3]
    elif side == 'both':
        # a head read with a stem in both directions: check each
        o1 = d.get('up_tip_y') is not None and d['up_tip_y'] < cb[1]; o2 = d.get('down_tip_y') is not None and d['down_tip_y'] > cb[3]
        out = o1 or o2; tip = d.get('up_tip_y') if o1 else d.get('down_tip_y'); edge = cb[1] if o1 else cb[3]
    else: continue
    dv = dur.get(g); val = dv['value']['beats'] if dv and dv['outcome'] == 'decided' else None
    rows.append(dict(g=g, side=side, out=out, tip=tip, edge=edge, beats=val, outcome=dv['outcome'] if dv else None, reason=dv['reason'] if dv else None,
                     cell=cs, x=round(box[g]['detail']['x_center_page']), y=round(box[g]['detail']['y_center_page']), cls=box[g]['value'][0]))
json.dump(rows, open(W / ('outside_%s.json' % plate), 'w'))
c = collections.Counter((r['out'], r['side']) for r in rows)
print(plate, 'heads with a read stem', len(rows), dict(c))
o = [r for r in rows if r['out']]
print(' outside:', len(o), ' by decided beats', dict(collections.Counter((r['beats'], r['reason'] if r['beats'] is None else '') for r in o)))
print(' inside by decided beats', dict(collections.Counter(r['beats'] for r in rows if not r['out'])))
