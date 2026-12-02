"""2.373 r3: from the EXPORTED files of the one-page arms, (1) each named glyph: written? as what, blue, ties; (2) per arm pair, the glyphs written in one
and not the other, and the tie count.  compare.py PLATE PAGE ARM_A ARM_B [GLYPH ...]"""
import json
import sys

plate, page, a, b = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
keys = sys.argv[5:]
d = 'benchmarks/claim-audit-2373/r3/work/%s.p%s/' % (plate, page)


def load(arm):
    hs = json.load(open(d + arm + '.symbols.json'))['hosts']
    return {h['rg']: h for h in hs if h.get('rg')}, hs


def ties(hs):
    n = 0
    for h in hs:
        for k, v in (h.get('sub') or {}).items():
            if 'tie' in k and v:
                n += len(v) if isinstance(v, list) else 1
    return n


def brief(h):
    if h is None:
        return 'NOT WRITTEN'
    t = {k: v for k, v in (h.get('sub') or {}).items() if 'tie' in k and v}
    return '%s %s %s m%s%s%s' % (h['kind'], h.get('pitch') or '', h.get('type'), h.get('measure'), ' BLUE' if h.get('blue') else '', ' ' + json.dumps(t) if t else '')


A, ha = load(a)
B, hb = load(b)
for k in keys:
    print(k, '|', a, ':', brief(A.get(k)), '|', b, ':', brief(B.get(k)))
print('ties', a, ties(ha), b, ties(hb), '| hosts', a, len(ha), b, len(hb))
only_a = sorted(set(A) - set(B))
only_b = sorted(set(B) - set(A))
print('written only in', a, len(only_a))
for k in only_a:
    print('   ', k, brief(A[k]))
print('written only in', b, len(only_b))
for k in only_b:
    print('   ', k, brief(B[k]))
chg = [k for k in set(A) & set(B) if brief(A[k]) != brief(B[k])]
print('changed', len(chg))
for k in sorted(chg):
    print('   ', k, brief(A[k]), '->', brief(B[k]))
