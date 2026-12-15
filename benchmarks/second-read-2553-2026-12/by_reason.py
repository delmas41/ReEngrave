import json, sys, collections, re
from fractions import Fraction
sys.path.insert(0, '.')
from tools.omr.staged import bar_truth as BT
S='/private/tmp/claude-501/s/939606582134/scratchpad/2553/m/'
plate, arm = sys.argv[1], sys.argv[2]
pages = {'litolff':[2,3],'brahms':[1]}[plate]
diff = json.load(open(S+f'{plate}.{arm}.diff.json'))
off = json.load(open(S+f'{plate}.{arm}.off.symbols.json'))['hosts']
on = json.load(open(S+f'{plate}.{arm}.on.symbols.json'))['hosts']
xo = open(S+f'{plate}.{arm}.off.musicxml').read()
items = BT.score_file(xo, plate, pages)['items']
idx = collections.defaultdict(list)
for it in items:
    if it['verdict'] in ('right','wrong'):
        idx[(it['page'],it['system'],it['staff'],it['cell'])].append(it)
def F(x):
    try: return Fraction(str(x))
    except Exception: return None
agg = collections.defaultdict(collections.Counter)
for a, b in zip(off, on):
    if a.get('blue') or not b.get('blue'): continue
    m = re.match(r'glyph/(\d+)/(\d+)/(\d+)/(\d+)/', a['rg'] or '')
    if not m or int(m.group(1)) not in pages: continue
    cell = tuple(int(x) for x in m.groups())
    g = diff['marks'].get(a['rg'])
    reason = '+'.join(g['differs']) if g else '?'
    its = [it for it in idx[cell] if it.get('t') is not None and F(it['t']) == F(a['onset'])]
    w = [it for it in its if it['verdict']=='wrong']; r = [it for it in its if it['verdict']=='right']
    c = agg[reason]; c['hosts']+=1; c['wrong_items']+=len(w); c['right_items']+=len(r); c['hosts_with_a_wrong_item']+=bool(w)
    c['hidden']+=sum(1 for it in w if it.get('seen')=='hidden')
tot=collections.Counter()
for k,v in sorted(agg.items(), key=lambda kv:-kv[1]['hosts']):
    print(k, dict(v)); tot.update(v)
print('TOTAL', dict(tot))
