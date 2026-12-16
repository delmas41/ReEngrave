import json, collections
LOST = ('duration_narrowed', 'chord_value_undecided')
res = {}
for plate in ('litolff', 'brahms'):
    R = json.load(open('out/%s.json' % plate)); c = collections.Counter(); ex = collections.defaultdict(list)
    for s in R['stems']:
        g = s['g']; fate = s['fate']
        if fate is None or fate.startswith('not_a_') or fate in ('owned_by_another_staff','mark_group_duplicate'): continue   # only heads that stand as a note
        lost = fate in LOST
        if s['stroke'] is None: who = 'no stroke at the joined stem'
        elif s['state'] is None: who = 'unowned'   # no stroke_owner entry (unclaimed / plain)
        elif s['state'] in ('refused_claims', 'contested'): who = s['state']
        else:
            fams = sorted({s['fam']})
            own = s['owners']
            if any(o[2] == g for o in own): who = 'own head'
            else:
                stat = [o[0] for o in own]
                if s['fam'] in ('head', 'ledger') and any(o[0] == 'standing' for o in own): who = 'another head (stands)'
                elif s['fam'] == 'head': who = 'another head (refused/copy)'
                elif all(o[0] in ('area', 'page_head') or o[0] == 'unknown' for o in own): who = 'area/page claim:%s' % s['fam']
                elif any(o[0] == 'standing' for o in own): who = '%s (stands)' % s['fam']
                elif any(o[0] in ('refused','copy') for o in own): who = '%s (REFUSED later)' % s['fam']
                else: who = '%s (%s)' % (s['fam'], '/'.join(sorted({o[0] for o in own})))
        c[(who, 'LOST' if lost else 'written')] += 1
        if lost: ex[who].append((g, fate, s['owners'][:2]))
    res[plate] = ex
    print('==', plate)
    for k, v in sorted(c.items(), key=lambda x: (x[0][0] in ('unowned','own head'), -x[1])): print(v, k)
json.dump(res, open('out/stems_lost_ex.json', 'w'))
