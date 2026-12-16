import json, collections, random, math
LOST = ('duration_narrowed', 'chord_value_undecided')
BOXK = ('rest', 'whole_rest', 'accidental', 'dynamic', 'dot', 'beam', 'articulation')
def cen(b): return ((b[0]+b[2])/2, (b[1]+b[3])/2)
pools = {'A': [], 'B': []}; summ = collections.Counter()
for plate in ('litolff', 'brahms'):
    R = json.load(open('out/%s.json' % plate)); G = R['gbox']
    written = collections.defaultdict(list)
    for k, (cls, bb, fate) in G.items():
        if cls.startswith('notehead') and fate in ('written',) + LOST + ('mark_group_duplicate',): written[k.split('/')[1]].append((cen(bb), k))
        if cls.startswith('rest') and fate == 'written': written[k.split('/')[1]].append((cen(bb), k))
    def twin(k):
        c = cen(G[k][1])
        return any(k2 != k and math.hypot(c[0]-c2[0], c[1]-c2[1]) < 14 for c2, k2 in written[k.split('/')[1]])
    for r in R['claimed_by']:
        k = r['key']
        if r['fam'] != 'head' or r['K'] not in BOXK or k not in G or not str(r['fate']).startswith('not_a_notehead'): continue
        cl = r['claimers']; sts = [v[0] for v in cl.values()]
        t = twin(k)
        if cl and any(s in ('refused', 'copy') for s in sts): grp = 'A'; sub = 'all refused' if all(s in ('refused','copy') for s in sts) else 'some refused'
        elif cl: grp = 'B'; sub = 'claimer stands'
        else: grp = 'B'; sub = 'claimer unfound'
        summ[(plate, grp, 'head refused claimed_by:' + r['K'], sub, 'twin written' if t else 'NO twin')] += 1
        if not t:
            pools[grp].append(dict(plate=plate, kind='head', key=k, K=r['K'], sub=sub, claimers={c: v for c, v in cl.items()}, fate=r['fate']))
    # lost notes whose stem is claimed
    for s in R['stems']:
        if s['fate'] not in LOST or s['state'] not in ('decided', 'merged'): continue
        own = s['owners']
        if any(o[2] == s['g'] for o in own): continue
        if s['fam'] in ('head', 'ledger') and not any(o[0] in ('refused', 'copy') for o in own): fam = 'another head'
        else: fam = s['fam']
        stat = 'refused' if any(o[0] in ('refused', 'copy') for o in own) else 'stands'
        grp = 'A' if stat == 'refused' else 'B'
        summ[(plate, grp, 'LOST note, stem claimed by', fam, stat)] += 1
        pools[grp].append(dict(plate=plate, kind='lost note', key=s['g'], K=fam, sub=stat, claimers={o[2]: o[:2] for o in own}, fate=s['fate']))
for k, v in sorted(summ.items()): print(v, k)
print({g: collections.Counter((p['plate'], p['kind']) for p in v) for g, v in pools.items()})
rnd = random.Random(2570)
sample = []
def strat(heads, quotas):
    out = []
    for ks, n in quotas:
        pp = [p for p in heads if p['K'] in ks]
        out += rnd.sample(pp, min(n, len(pp)))
    return out
lostA = [p for p in pools['A'] if p['kind'] == 'lost note']; headA = [p for p in pools['A'] if p['kind'] == 'head']
lostB = [p for p in pools['B'] if p['kind'] == 'lost note']; headB = [p for p in pools['B'] if p['kind'] == 'head']
pickA = lostA + rnd.sample(headA, 12 - len(lostA))
pickB = rnd.sample(lostB, 4) + strat(headB, [(('dot',), 1), (('rest',), 3), (('accidental',), 2), (('beam', 'articulation', 'dynamic'), 2)])
for g, pk in (('A', pickA), ('B', pickB)):
    for p in pk: p['grp'] = g
    sample += pk
print(len(pickA), len(pickB))
json.dump(sample, open('out/sample.json', 'w'), indent=1)
json.dump(pools, open('out/pools.json', 'w'))
