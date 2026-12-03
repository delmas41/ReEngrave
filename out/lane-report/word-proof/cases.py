import json
W = 'out/lane-report/word-proof/work/'
def load(pl, a): return json.load(open(W + '%s.%s.symbols.json' % (pl, a)))
for a in ('off', 'on'):
    s = load('brahms', a)
    for h in s['hosts']:
        if h['rg'] in ('glyph/5/0/3/7', 'glyph/5/1/3/0'):
            print('BRAHMS', a, h['rg'], h['kind'], h['measure'], (h.get('sub') or {}).get('slur'), h['type'], h['pitch'])
for pl in ('litolff', 'brahms'):
    off = load(pl, 'off'); on = load(pl, 'on')
    io = {h['rg'] + h['kind']: h for h in off['hosts']}
    in_ = {h['rg'] + h['kind']: h for h in on['hosts']}
    for k in sorted(set(io) | set(in_)):
        a, b = io.get(k), in_.get(k)
        if not a or not b:
            x = a or b
            print(pl, 'ONLY', 'off' if a else 'on', k, 'm', x['measure'], x['type'], x['pitch'], x['box'])
        else:
            d = {f: (a[f], b[f]) for f in ('type', 'pitch', 'blue', 'measure', 'sub', 'chord') if a[f] != b[f]}
            if d:
                print(pl, 'DIFF', k, 'm', a['measure'], d, a['box'])
    lo = [json.dumps(d, sort_keys=True) for d in off['loose']]
    ln = [json.dumps(d, sort_keys=True) for d in on['loose']]
    for d in sorted(set(lo) - set(ln)): print(pl, 'LOOSE only off', d[:200])
    for d in sorted(set(ln) - set(lo)): print(pl, 'LOOSE only on', d[:200])
