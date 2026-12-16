import json, collections
for plate in ('litolff', 'brahms'):
    R = json.load(open('out/%s.json' % plate))
    c = collections.Counter(); ex = collections.defaultdict(list)
    for r in R['claimed_by']:
        K = r['K']
        if K in ('page_claim', 'barline', 'clef', 'key_signature', 'meter', 'leading_column', 'bracket', 'word'): grp = 'area/page claim'
        else: grp = 'box claim:' + K
        cl = r['claimers']
        if grp == 'area/page claim': st = 'area'
        elif not cl: st = 'no claimer found'
        else:
            sts = [v[0] for v in cl.values()]
            st = 'all claimers refused' if all(s in ('refused', 'copy') for s in sts) else ('some refused' if any(s in ('refused','copy') for s in sts) else 'claimer stands')
        c[(r['fam'], grp, st, (r['fate'] or '')[:30])] += 1
        ex[(r['fam'], grp, st)].append(r['key'])
    print('==', plate)
    for k, v in sorted(c.items(), key=lambda x: -x[1]):
        if k[1].startswith('box claim'): print(v, k)
    json.dump({'%s|%s|%s' % k: v[:200] for k, v in ex.items() if k[1].startswith('box claim')}, open('out/%s.claimedby_ex.json' % plate, 'w'))
