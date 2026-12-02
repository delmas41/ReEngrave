import re, json, collections
R = '/Users/seanjohnson/Desktop/ReEngrave-measure-raw-1201/'
P = '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aa8efa1517c8a8959/out/print/size-rules-2372/'
key = json.load(open(P + 'key.json'))
ans = json.load(open(P + 'answers_holds_17.json'))['answers']
tiles = {t['glyph']: t['tile'] for t in key}


def parse(p):
    x = open(p).read()
    out = {}
    for m in re.finditer(r'<note rg="([^"]+)"([^>]*)>(.*?)</note>', x, re.S):
        b = m.group(3)
        k = m.group(1)
        kind = 'rest' if '<rest' in b else 'note'
        pm = re.search(r'<step>(\w)</step>(?:\s*<alter>(-?\d)</alter>)?\s*<octave>(\d)', b)
        tp = re.search(r'<type>(\w+)</type>', b)
        out[k] = (kind, (pm.group(1) + (pm.group(2) or '') + pm.group(3)) if pm else '-',
                  tp.group(1) if tp else '-', 'blue' if '1F6FEB' in m.group(2) else 'plain')
    return out


def place(k):
    return tuple(k.split('/')[1:5])


for run in ('out-2.372-r2', 'out-2.372-r2-tiles'):
    for pl in ('litolff', 'brahms'):
        a = parse('%s%s/work/%s.off.musicxml' % (R, run, pl))
        b = parse('%s%s/work/%s.on.musicxml' % (R, run, pl))
        byplace = collections.defaultdict(list)
        for k, v in b.items():
            byplace[place(k)].append((k, v))
        cnt = collections.Counter()
        for k in sorted(set(a) - set(b), key=lambda s: [int(t) for t in s.split('/')[1:]]):
            v = a[k]
            t = tiles.get(k)
            cands = byplace[place(k)]
            same = [c for c in cands if c[1][:3] == v[:3] and c[0] not in a]
            samepl = [c for c in cands if c[1][:2] == v[:2] and c[0] not in a]
            if same:
                cls = 'SHIFTED_KEY same place/kind/pitch/value ON as %s' % same[0][0]
            elif samepl:
                cls = 'REVALUED same kind+pitch ON as %s type %s' % (samepl[0][0], samepl[0][1][2])
            else:
                cls = 'REMOVED'
            cnt[cls.split(' ')[0]] += 1
            print(run, pl, k, v[:3], v[3], cls,
                  ('| SEAN TILE %d: %s' % (t, ans[str(t)][:50])) if t else '')
        for k in sorted(set(b) - set(a)):
            cnt['GAINED_KEY'] += 1
            if k in tiles:
                print(run, pl, k, b[k], 'WRITTEN IN ON, SEAN TILE %d' % tiles[k])
        rv = collections.Counter((a[k][2], b[k][2]) for k in set(a) & set(b)
                                 if a[k][0] == 'rest' and b[k][0] == 'rest' and a[k][2] != b[k][2])
        print(run, pl, 'SUMMARY', dict(cnt), 'rest re-values (same key):', dict(rv))
for t in key:
    k = t['glyph']
    for run in ('out-2.372-r2', 'out-2.372-r2-tiles'):
        a = parse('%s%s/work/brahms.off.musicxml' % (R, run))
        b = parse('%s%s/work/brahms.on.musicxml' % (R, run))
        if k in a or k in b:
            print('TILE', t['tile'], k, run, 'OFF', a.get(k), 'ON', b.get(k), '|', ans[str(t['tile'])][:40])
