import json, collections, os
L = '/private/tmp/claude-501/s/939606582134/scratchpad/l2637'
C = collections.Counter()
for t in os.environ.get('TAGS', 'f013,f0259,f078,br014').split(','):
    rows = {(r['A'], r['B'], r['kind']): r for r in json.load(open('%s/rows2.%s.json' % (L, t)))}
    for o in json.load(open('%s/cls2.%s.json' % (L, t))):
        if o['kind'] != 'tie' or o['scorer'] != 'right' or not o.get('row'):
            continue
        r0 = eval(o['row']) if isinstance(o['row'], str) else o['row']
        r = rows.get((r0['A'], r0['B'], 'tie'), r0)
        P = 'Brahms' if t == 'br014' else 'Litolff'
        dup = bool(r.get('dupA') or r.get('dupB'))
        mg = bool(r.get('mergeA') or r.get('mergeB'))
        pa, pb = r.get('placeA'), r.get('placeB')
        narrowed = bool(r.get('candsA') or r.get('candsB'))
        if pa is not None and pb is not None:
            st = 'one place' if pa == pb else 'TWO PLACES'
        elif narrowed:
            st = 'an end narrowed (two readings)'
        else:
            st = 'an end with no ink place'
        C[(P, 'a head boxed twice' if dup else ('touches a chord neighbour' if mg else 'clear'), st)] += 1
for k in sorted(C):
    print(C[k], k)
