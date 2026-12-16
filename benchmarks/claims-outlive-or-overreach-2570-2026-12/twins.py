import json, collections, math
def cen(b): return ((b[0]+b[2])/2, (b[1]+b[3])/2)
out = {}
for plate in ('litolff', 'brahms'):
    R = json.load(open('out/%s.json' % plate)); G = R['gbox']
    written = collections.defaultdict(list); restw = collections.defaultdict(list)
    for k, (cls, bb, fate) in G.items():
        pg = k.split('/')[1]
        if cls.startswith('notehead') and fate in ('written', 'duration_narrowed', 'chord_value_undecided', 'mark_group_duplicate'): written[pg].append((cen(bb), k))
        if cls.startswith('rest') and fate in ('written',): restw[pg].append((cen(bb), k))
    def twin(k, pool, d):
        cls, bb, fate = G[k]; c = cen(bb); pg = k.split('/')[1]
        h = max(bb[3]-bb[1], 1)
        for c2, k2 in pool[pg]:
            if k2 != k and math.hypot(c[0]-c2[0], c[1]-c2[1]) < d: return k2
        return None
    tab = collections.Counter(); ex = collections.defaultdict(list)
    for r in R['claimed_by']:
        k = r['key']
        if r['fam'] != 'head' or k not in G: continue
        K = r['K']; cl = r['claimers']
        sts = [v[0] for v in cl.values()]
        if K in ('page_claim','barline','clef','key_signature','meter','leading_column','bracket','word'): ck = 'page/area claim:' + K
        elif not cl: ck = 'box claim:%s / claimer unfound' % K
        elif all(s in ('refused','copy') for s in sts): ck = 'box claim:%s / ALL claimers refused' % K
        elif any(s in ('refused','copy') for s in sts): ck = 'box claim:%s / some refused' % K
        else: ck = 'box claim:%s / claimer stands' % K
        t = twin(k, written, 14)   # 14 page px ~ 0.9 sp (space ~ 15-16 px)
        t2 = twin(k, restw, 14) if not t else None
        kind = 'head twin written' if t else ('rest written there' if t2 else 'NO twin')
        tab[(ck, kind)] += 1
        if kind == 'NO twin': ex[ck].append(k)
    out[plate] = {k: v for k, v in ex.items()}
    print('==', plate)
    agg = collections.defaultdict(lambda: collections.Counter())
    for (ck, kind), n in tab.items(): agg[ck][kind] += n
    for ck, c in sorted(agg.items(), key=lambda x: -sum(x[1].values())):
        if sum(c.values()) >= 3: print('%5d' % sum(c.values()), ck, dict(c))
json.dump(out, open('out/notwin_ex.json', 'w'))
