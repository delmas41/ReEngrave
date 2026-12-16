import ijson, json, sys
src, out = sys.argv[1], sys.argv[2]
subs = set(a for a in sys.argv[3:] if a.startswith('glyph/'))
cells = tuple(a[5:] for a in sys.argv[3:] if a.startswith('CELL:'))   # e.g. CELL:2/1/8/1 -> any subject whose key holds p/s/st/c
qs_full = {'duration', 'notehead_is_not_a_notehead', 'rest_is_not_a_rest', 'empty_bar_whole_rest', 'stem_value', 'head_stem'}
res = []
with open(src, 'rb') as f:
    for pre in ('record.verdicts.item', ):
        pass
for coll in ('verdicts', 'abstentions', 'observations'):
    with open(src, 'rb') as f:
        for o in ijson.items(f, 'record.%s.item' % coll):
            s = str(o.get('subject', ''))
            parts = s.split('/')
            key = '/'.join(parts[1:5])
            if s in subs and (coll != 'observations' or o.get('quantity') not in ('page_stroke',)):
                res.append((coll, o))
            elif cells and any(key == c or ('/'.join(parts[1:4]) == '/'.join(c.split('/')[:3]) and parts[0] == 'staff') for c in cells) \
                    and coll != 'observations':
                res.append((coll, o))
            elif cells and coll == 'observations' and any(key == c for c in cells) and o.get('quantity') not in ('page_stroke', 'glyph_conf', 'notehead_class'):
                res.append((coll, o))
json.dump([[c, o] for c, o in res], open(out, 'w'), default=str)
print(len(res))
