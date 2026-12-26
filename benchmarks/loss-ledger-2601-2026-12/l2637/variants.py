"""ROADMAP 2.637 round 3 (dry run, OURS): V1 (heads' ink alone), V2 (curve asked only in the trouble class), V3 (round 2: both always), on
the same right arcs; silent arcs under (a) blue, (b) the curve alone where clear, (c) today's answer kept (box).
usage: variants.py [END]   END: tip|core|edge (heights file key)"""
import sys, json, collections, re, os
L = '/private/tmp/claude-501/s/939606582134/scratchpad/l2637'
TAGS = ['f013', 'f0259', 'f078', 'br014']
END = sys.argv[1] if len(sys.argv) > 1 else 'tip'
LEVEL = 1.0                     # "less than one line or space" (round 2)
pub = lambda t: 'Brahms' if t == 'br014' else 'Litolff'
HT = {}
for t in TAGS:
    for f in ('heights3', 'heights4'):
        p = '%s/%s.%s.json' % (L, f, t)
        if os.path.exists(p):
            for k, v in json.load(open(p)).items():
                HT.setdefault(k, {}).update(v)


def acc(p):
    m = re.match(r'([A-G])([b#x]*)(-?\d+)', p or ''); return m.group(2) if m else None


def d_of(r):
    h = HT.get('%s|%s|%s' % (r['A'], r['B'], r['kind']), {})
    e = h.get(END) or h.get('core')
    return abs(e[0] - e[1]) if e and None not in e else None


def iv(x):
    return None if x in (None, 'None', '') else int(x)


def L_(x):
    return eval(x) if isinstance(x, str) and x[:1] in '[{(' else x


def heads_kind(r):
    pa, pb = iv(r.get('placeA')), iv(r.get('placeB'))
    if pa is None or pb is None:
        return None
    b = iv(r.get('between'))
    if pa == pb and b and b > 0:
        return 'slur'
    if pa == pb and acc(r['pa']) != acc(r['pb']):
        return 'slur'
    return 'tie' if pa == pb else 'slur'


def trouble(r):
    """an end whose head box overlaps another head's box by a third (box), or whose ink touches another head's ink (ink), or a place left
    between two readings"""
    box = bool(L_(r.get('dupA')) or L_(r.get('dupB')))
    ink = bool(L_(r.get('mergeA')) or L_(r.get('mergeB')))
    nar = bool(L_(r.get('candsA')) or L_(r.get('candsB')))
    return box, ink, nar


def curve_agrees(k, d):
    if d is None:
        return None
    return (d < LEVEL) == (k == 'tie')


def variant(r, v, silent):
    k = heads_kind(r) if r.get('ink_ends') == 'both_named' else None
    d = d_of(r) if r.get('ink_ends') == 'both_named' else None
    if k is not None:
        if v == 'V1':
            return k
        box, ink, nar = trouble(r)
        if v == 'V2' and not (box or nar):
            return k
        if v == 'V2ink' and not (ink or nar):
            return k
        a = curve_agrees(k, d)
        if a is None:
            return 'blue'
        b = iv(r.get('between'))
        if k == 'slur' and (iv(r.get('placeA')) == iv(r.get('placeB'))):
            return k             # notes between / another accidental decide; the curve is not their witness
        return k if a else 'blue'
    # silent
    if silent == 'a':
        return 'blue'
    if silent == 'c':
        return 'today'
    if silent == 'b':
        if d is None:
            return 'blue'
        if d >= CLEAR_SLUR:
            return 'slur'
        if d <= CLEAR_TIE:
            return 'tie'
        return 'blue'


# the curve-alone CLEAR bounds, from every right arc of BOTH publishers (never one alone): a slur only past every right tie's end
# difference; a tie only under every right slur-between-different-places' end difference
STEP = {c: i for i, c in enumerate('CDEFGAB')}
def dia(p):
    m = re.match(r'([A-G])([b#x]*)(-?\d+)', p); return 7 * int(m.group(3)) + STEP[m.group(1)]
right = []
for t in TAGS:
    rows = json.load(open('%s/rows2.%s.json' % (L, t)))
    for o in json.load(open('%s/cls2.%s.json' % (L, t))):
        if o['scorer'] != 'right' or not o.get('row'):
            continue
        r0 = L_(o['row']) if isinstance(o['row'], str) else o['row']
        alts = [x for x in rows if x['A'] == r0['A'] and x['kind'] == o['kind']]
        r = next((x for x in alts if x['B'] == r0['B']), r0)
        if o['kind'] == 'slur':
            m_ = re.search(r'-> bar \d+ beat (\S+)', str(o.get('truth')))
            if m_ and len(alts) > 1:
                r = next((x for x in alts if abs(float(x['tb']) - float(m_.group(1))) < 1e-3), r)
        right.append((t, o['kind'], r, o))
tie_d = [d_of(r) for t, k, r, o in right if k == 'tie' and r.get('ink_ends') == 'both_named' and d_of(r) is not None]
slur_d = [d_of(r) for t, k, r, o in right if k == 'slur' and r.get('ink_ends') == 'both_named' and d_of(r) is not None and dia(r['pa']) != dia(r['pb'])]
CLEAR_SLUR = max(tie_d) + 1e-9
CLEAR_TIE = min(slur_d) - 1e-9
print('END', END, '| curve-alone clear: slur when the ends stand at least %.2f lines-or-spaces apart (every right tie under it); tie when under %.2f (every right slur between two places over it)' % (CLEAR_SLUR, max(CLEAR_TIE, 0)))
sep = collections.Counter()
for t, k, r, o in right:
    d = d_of(r) if r.get('ink_ends') == 'both_named' else None
    if d is None:
        continue
    if k == 'tie':
        sep[(pub(t), 'tie', 'level' if d < LEVEL else 'not level')] += 1
    elif dia(r['pa']) != dia(r['pb']):
        sep[(pub(t), 'slur, two places', 'level' if d < LEVEL else 'not level')] += 1
print('separation at one line or space:', dict(sorted(sep.items())))
# the trouble class counted both ways (right ties with both places filed plain)
tc = collections.Counter()
for t, k, r, o in right:
    if k != 'tie' or r.get('ink_ends') != 'both_named':
        continue
    box, ink, nar = trouble(r)
    hk = heads_kind(r)
    tc[(pub(t), 'box overlap' if box else 'no box overlap', 'ink touch' if ink else 'no ink touch', 'narrowed' if nar else '',
        'heads: ' + str(hk))] += 1
print('trouble class, right ties named by ink:')
for kk, n in sorted(tc.items()):
    print('   ', n, kk)
for silent in ('a', 'b', 'c'):
    print('\n=== silent treatment', silent)
    for v in ('V1', 'V2', 'V2ink', 'V3'):
        C = collections.defaultdict(collections.Counter)
        wrong = []
        for t, k, r, o in right:
            got = variant(r, v, silent)
            cat = 'decided right' if got in (k, 'today') and got != 'today' else ('kept today (box)' if got == 'today' else ('blue' if got == 'blue' else 'DECIDED WRONG'))
            if r.get('ink_ends') != 'both_named' or heads_kind(r) is None:
                cat = 'silent -> ' + cat
            C[(pub(t), k)][cat] += 1
            if cat.endswith('DECIDED WRONG'):
                wrong.append((t, k, o['where'], o['sub'], r['A'], r.get('placeA'), r.get('placeB'), d_of(r)))
        for kk in sorted(C):
            print('  ', v, kk, dict(sorted(C[kk].items())))
        for w in wrong:
            print('      WRONG', w)
