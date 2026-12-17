"""2.568: a test fixture of REAL rows: every Q.STROKE row of one cell, the cell's stroke-owner verdict value, the head's box and the stem the
stem reader joined (Q.HEAD_STEM's stem box), from 2.564's per-page row files of a 20261216-night record. usage: mkfixture.py SLICEDIR GLYPH OUT NOTE"""
import json, sys
d, g, out, note = sys.argv[1:5]
p = g.split('/')[1]; cell = '/'.join(g.split('/')[:5]) + '/'
rows, box, own, hs, sd = [], None, None, None, None
for line in open('%s/p%s.observations.jsonl' % (d, p)):
    if cell not in line: continue
    o = json.loads(line)
    if o['quantity'] == 'stroke' and o['subject'].startswith(cell):
        o['detail'].pop('tip_columns', None); rows.append({k: o[k] for k in ('id', 'subject', 'value', 'detail')})
    if o['subject'] == g and o['quantity'] == 'glyph_box': box = o['value'][1:]
for line in open('%s/p%s.verdicts.jsonl' % (d, p)):
    if '"cell/%s"' % cell[6:-1] in line and '"stroke_owner"' in line: own = json.loads(line)
    if '"%s"' % g in line:
        o = json.loads(line)
        if o['subject'] == g and o['quantity'] == 'head_stem' and o['outcome'] == 'decided': hs = o['detail']['stem_box']
        if o['subject'] == g and o['quantity'] == 'stem_direction' and o['outcome'] == 'decided': sd = o['value']
json.dump({'source': note, 'glyph': g, 'head_box': box, 'joined_stem_box': hs, 'side': sd, 'strokes': rows,
           'owner_value': own['value'] if own else {"owned": [], "contested": []}}, open(out, 'w'))
print(len(rows), box, hs, sd)
