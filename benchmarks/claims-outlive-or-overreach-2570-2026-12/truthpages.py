import json, collections
S = '/private/tmp/claude-501/s/939606582134/scratchpad'
BT = {('litolff', 2): S + '/2564/lit/exp/bt2.json', ('litolff', 3): S + '/2564/lit/exp/bt3.json', ('brahms', 1): S + '/bf/exp/bt1.json'}
P = json.load(open('out/pools.json')); 
sample = {(s['plate'], s['key']): i + 1 for i, s in enumerate(json.load(open('out/sample.json')))}
miss = {}
for (plate, pg), f in BT.items():
    bt = json.load(open(f))
    for i in bt['items']:
        if i['verdict'] == 'unread' and i['kind'] in ('pitch', 'rest'):
            miss.setdefault((plate, 'cell/%d/%d/%d/%d' % (i['page'], i['system'], i['staff'], i['cell'])), collections.Counter())[i['kind']] += 1
    print(plate, pg, 'truth-missing marks', sum(1 for k in miss if k[0] == plate and ('/%d/' % pg) in k[1][:7]), 'cells')
tab = collections.Counter(); ids = collections.defaultdict(list)
for g in ('A', 'B'):
    for p in P[g]:
        pg = int(p['key'].split('/')[1])
        if (p['plate'], pg) not in BT: continue
        cell = '/'.join(p['key'].split('/')[:5]).replace('glyph', 'cell')
        m = miss.get((p['plate'], cell))
        tab[(g, p['kind'], p['K'], 'bar missing a mark' if m else 'bar missing nothing')] += 1
        ids[(g, p['kind'], 'bar missing a mark' if m else 'nothing')].append(p['key'])
for k, v in sorted(tab.items()): print(v, k)
json.dump({'|'.join(k): v for k, v in ids.items()}, open('out/truthpage_ids.json', 'w'))
