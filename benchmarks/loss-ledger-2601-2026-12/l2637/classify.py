"""ROADMAP 2.637 round 1: join the scorer's tie and slur items to the ink reading of the written arc (gate.py rows) and call each
agree / disagree / silent. usage: classify.py ITEMS ROWS OUT"""
import sys, json, collections, re
itemsp, rowsp, outp = sys.argv[1:4]
items = json.load(open(itemsp)); rows = json.load(open(rowsp))
PL = {'litolff-fullsize': 'fs', 'brahms': 'bra'}


def np_(p):
    return (p or '').replace('-', 'b')


def gb(g):
    a = g.split('/'); return int(a[1]), int(a[2]), int(a[3]), int(a[4])


by = collections.defaultdict(list)
for r in rows:
    p, s, st, c = gb(r['A'])
    by[(r['plate'], r['kind'], p, s, st)].append(r)


def find(it, kind):
    cands = by.get((PL[it['plate']], kind, it['page'], it['system'], it['staff']), [])
    if kind == 'tie':
        m = re.match(r'beat ([\d.]+) (\S+)', it['sub'])
        if not m:
            return None
        t, P = float(m.group(1)), np_(m.group(2))
        ok = [r for r in cands if abs(float(r['ta']) - t) < 1e-3 and np_(r['pa']) == P]
    else:
        m = re.match(r'slur bar (\d+) beat ([\d.]+) -> bar (\d+) beat ([\d.]+)', it['truth'])
        if not m:
            return None
        t = float(m.group(2))
        ok = [r for r in cands if abs(float(r['ta']) - t) < 1e-3]
    if not ok:
        return None
    ok.sort(key=lambda r: abs(gb(r['A'])[3] - it['cell']))
    return ok[0]


def call(r, kind):
    """agree / disagree / silent, and why"""
    if r is None:
        return 'unmatched', 'no written arc found'
    if r['ink_ends'] == 'no_run':
        return 'silent', 'no traced curve at these notes'
    if r['ink_ends'] == 'other':
        L, R = r.get('ink_left') or {}, r.get('ink_right') or {}
        bad = []
        for side, e, want in (('left', L, set(r.get('gA') or [r['A']])), ('right', R, set(r.get('gB') or [r['B']]))):
            if want & set(e.get('twins') or ()):
                continue
            if e.get('why'):
                bad.append('%s silent: %s' % (side, e['why']))
            elif e.get('head'):
                bad.append('%s DISAGREE: ink names %s' % (side, e['head']))
            else:
                bad.append('%s silent: no head' % side)
        if any('DISAGREE' in b for b in bad):
            return 'disagree', '; '.join(bad)
        return 'silent', '; '.join(bad) or 'ends'
    rel = r['ink_relation']
    if rel is None:
        return 'silent', 'place not read from ink: %s | %s' % (r['srcA'], r['srcB'])
    if kind == 'tie':
        return ('agree', 'same place') if rel == 'same' else ('disagree', 'ink places differ %s/%s' % (r['placeA'], r['placeB']))
    if rel == 'different':
        return 'agree', 'places differ'
    if (r.get('between') or 0) > 0:
        return 'agree', 'one place, %d notes between' % r['between']
    return 'disagree', 'slur between one place %s, no note between' % r['placeA']


out = []
C = collections.Counter()
for it in items:
    if it['kind'] not in ('tie', 'slur'):
        continue
    if it['kind'] == 'tie' and it['got'] != 'tied':
        continue
    if it['kind'] == 'slur' and not str(it['got']).startswith('slur '):
        continue
    r = find(it, it['kind'])
    v, why = call(r, it['kind'])
    o = dict(plate=it['plate'][:3], page=it['page'], where=it['where'], kind=it['kind'], scorer=it['verdict'], flag=it.get('flag'), sub=it['sub'],
             truth=it['truth'], got=it['got'], call=v, why=why, row=r)
    out.append(o)
    C[(o['plate'], o['kind'], o['scorer'], v)] += 1
json.dump(out, open(outp, 'w'), default=str)
for k, n in sorted(C.items()):
    print(n, k)
