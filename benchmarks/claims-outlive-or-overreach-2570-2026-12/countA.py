import json, collections, sys
for plate in ('litolff', 'brahms'):
    R = json.load(open('out/%s.json' % plate))
    S = R['strokes']
    tot = collections.Counter(); box_fam = collections.Counter()
    cl = collections.defaultdict(lambda: [set(), 0, 0.0])   # (fam, status, reason) -> boxes, strokes, ink
    orphan_boxes = {}
    for s in S:
        tot['strokes'] += 1; tot['ink'] += s['area']
        gl = [o for o in s['owners'] if o[2].startswith('glyph/')]
        if not gl: continue
        tot['box_claimed'] += 1
        # orphan = every owner box refused (not a copy), none standing, no page head / area co-owner
        others = [o for o in s['owners'] if not o[2].startswith('glyph/')]
        st = [o[0] for o in gl]
        if any(x == 'standing' for x in st) or others: kind = 'co-owner stands'
        elif all(x in ('refused', 'copy', 'unknown') for x in st):
            if any(x == 'refused' for x in st): kind = 'orphan:refused'
            elif all(x == 'copy' for x in st): kind = 'orphan:copy'
            else: kind = 'orphan:unknown'
        else: kind = 'other'
        tot[kind] += 1
        if kind.startswith('orphan') :
            for o in gl:
                k = (kind, s['fam'], o[0], o[1])
                cl[k][0].add(o[2]); cl[k][1] += 1; cl[k][2] += s['area']
    print('==', plate, dict(tot))
    for k, v in sorted(cl.items(), key=lambda kv: -len(kv[1][0]))[:45]:
        print('%5d boxes %6d strokes %8.1f sp2' % (len(v[0]), v[1], v[2]), k)
