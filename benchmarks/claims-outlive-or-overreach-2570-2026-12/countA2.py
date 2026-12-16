import json, collections
for plate in ('litolff', 'brahms'):
    R = json.load(open('out/%s.json' % plate)); S = R['strokes']
    fam = collections.defaultdict(lambda: [0, 0.0, set()]); tot = [0, 0.0]; allbox = [0, 0.0]
    for s in S:
        gl = [o for o in s['owners'] if o[2].startswith('glyph/')]
        if gl: allbox[0] += 1; allbox[1] += s['area']
        if not gl or any(o[0] == 'standing' for o in gl) or any(not o[2].startswith('glyph/') for o in s['owners']): continue
        if not any(o[0] == 'refused' for o in gl): continue
        key = (s['fam'], 'junk by nature' if (s['fam'] == 'arc' and any(o[1] == 'ink_is_a_staff_line' for o in gl)) or (s['fam'] == 'ledger' and any(o[1] in ('inside_the_staff','on_a_staff_line') for o in gl)) else 'other')
        f = fam[key]; f[0] += 1; f[1] += s['area']; f[2].update(o[2] for o in gl); tot[0] += 1; tot[1] += s['area']
    print('==', plate, 'strokes in the cell maps:', len(S), 'ink %.0f sp2' % sum(s['area'] for s in S), '| claimed by a box: %d strokes %.0f sp2' % tuple(allbox), '| claimed ONLY by refused boxes: %d strokes %.0f sp2 (%.1f%% of box-claimed strokes)' % (tot[0], tot[1], 100 * tot[0] / allbox[0]))
    for k, v in sorted(fam.items(), key=lambda x: -x[1][0]): print('   %-14s %-15s %5d strokes %7.1f sp2 %5d boxes' % (k[0], k[1], v[0], v[1], len(v[2])))
