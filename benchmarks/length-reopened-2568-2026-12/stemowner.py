"""2.568 cause check: for every note where the stem reader joined a stem and the beam counter found none, who owns the stroke at the joined
stem's place in the cell's stroke map, and was that owner itself refused later?"""
import collections, json, pickle, sys
from lib import S, D
C = pickle.load(open(S + '/l2568/work/classified.pkl', 'rb'))
SL = {'litolff': S + '/2564/lit/slices', 'brahms': S + '/bf/slices'}
want = collections.defaultdict(list)
for plate, g, fate, lost, fx in C['rows']:
    if fx['P_STEM']:
        hs = [r for r in D[plate]['G'][g].get('head_stem', []) if r['outcome'] == 'decided'][-1]
        sb = (hs.get('detail') or {}).get('stem_box')
        want[(plate, int(g.split('/')[1]))].append((g, lost, [float(v) for v in sb] if sb else None))
res = collections.Counter(); ex = collections.defaultdict(list)
for (plate, pg), items in sorted(want.items()):
    cells = {'/'.join(g.split('/')[1:5]) for g, _, _ in items}
    strokes = collections.defaultdict(list); owner = {}
    for line in open('%s/p%d.observations.jsonl' % (SL[plate], pg)):
        if '"stroke"' not in line: continue
        o = json.loads(line)
        if o['quantity'] != 'stroke': continue
        c = '/'.join(o['subject'].split('/')[1:5])
        if c in cells: strokes[c].append(o)
    for line in open('%s/p%d.verdicts.jsonl' % (SL[plate], pg)):
        if '"stroke_owner"' not in line: continue
        o = json.loads(line)
        if o['quantity'] == 'stroke_owner' and o['subject'].startswith('cell/'):
            c = o['subject'][5:]
            if c in cells: owner[c] = (o.get('detail') or {}).get('strokes') or {}
    for g, lost, sb in items:
        c = '/'.join(g.split('/')[1:5])
        if not sb: res[(lost, 'no stem box')] += 1; continue
        best, bov = None, 0
        for o in strokes[c]:
            bx, by, bw, bh = o['detail']['stroke_box'][:4]
            if bx > sb[0] + sb[2] + 6 or bx + bw < sb[0] - 6: continue
            ov = min(by + bh, sb[1] + sb[3]) - max(by, sb[1])
            if ov > bov: best, bov = o, ov
        if best is None:
            res[(lost, 'no stroke at the joined stem')] += 1; ex[(lost, 'nostroke')].append(g); continue
        ordn = str(int(best['subject'].split('/')[-1]) - 375000)
        ow = owner.get(c, {}).get(ordn)
        if not ow:
            res[(lost, 'stroke %s, unowned' % best['value'])] += 1; ex[(lost, 'unowned')].append(g); continue
        fam = ow[1]; who = ow[2] if len(ow) > 2 else []
        fates = [D[plate]['fates'].get(w, '?') for w in who if str(w).startswith('glyph/')]
        refused = any(f and f != 'written' and f != '?' for f in fates)
        res[(lost, 'stroke owned by %s; owner %s' % (fam, 'REFUSED later' if refused else ('written' if fates else 'page mark')))] += 1
        ex[(lost, fam, refused)].append((g, who[:2], fates[:2]))
for k, n in sorted(res.items(), key=str): print(n, k)
for k, v in ex.items(): print(k, v[:4])
