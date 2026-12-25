"""ROADMAP 2.637 round 2 (dry run, OURS): the three walls, the combined rule, the lost by their own curve, and every traced curve's fate.
Reads gate2.py's rows2.<tag>.json / runs2.<tag>.json, classify's cls.<tag>.unset.json, items, the written musicxml.
usage: anal2.py LEVEL   (LEVEL: the curve-level cut in lines-or-spaces, a half-step = one line-or-space; printed both ways)"""
import sys, json, collections, re, os
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2637')
import xarcs as XA
L = '/private/tmp/claude-501/s/939606582134/scratchpad/l2637'
AD = L + '/arms2'
import os
TAGS = os.environ.get('TAGS', 'f013,f0259,f078,br014').split(',')
LEVEL = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
pub = lambda t: 'Brahms' if t == 'br014' else 'Litolff'
STEP = {c: i for i, c in enumerate('CDEFGAB')}


def dia(p):
    """diatonic number of a written pitch ('Eb4' -> 7*4+2): the line or space, whatever the accidental"""
    m = re.match(r'([A-G])([b#x]*)(-?\d+)', p or '')
    return 7 * int(m.group(3)) + STEP[m.group(1)] if m else None


def alt(p):
    m = re.match(r'([A-G])([b#x]*)(-?\d+)', p or '')
    return m.group(2) if m else None


HT = {}
for _t in ['f013', 'f0259', 'f078', 'br014']:
    try:
        HT.update(json.load(open(L + '/heights3.%s.json' % _t)))
    except FileNotFoundError:
        pass
END = os.environ.get('END', 'tip')


def lvl(r):
    k = '%s|%s|%s' % (r['A'], r['B'], r['kind'])
    if k in HT:
        h = HT[k].get(END) or HT[k].get('core')
        return abs(h[0] - h[1])
    h = r.get('heights')
    if isinstance(h, str):
        h = eval(h)
    if not h or len(h) != 2 or None in h:
        return None
    return abs(h[0] - h[1])


def L_(x):
    return eval(x) if isinstance(x, str) and x[:1] in '[{(' else x


def combined(r):
    """the combined rule (OURS): the heads' ink places and the curve's own end heights, two witnesses from two sources.
    same place AND level AND no note between AND the same accidental -> tie DECIDED; places differ AND not level -> slur DECIDED;
    notes between or another accidental -> slur DECIDED (a tie joins two neighbouring notes of one pitch; Sean's convention, page-facts);
    the two witnesses disagree, or one is missing -> undecided: written as a seen curve, blue (2.621), never from the box"""
    pa, pb = r.get('placeA'), r.get('placeB')
    pa = None if pa in (None, 'None') else int(pa); pb = None if pb in (None, 'None') else int(pb)
    d = lvl(r)
    betw = r.get('between'); betw = None if betw in (None, 'None') else int(betw)
    if pa is None or pb is None or d is None:
        return 'blue', 'a witness missing'
    level = d < LEVEL
    if pa == pb and betw and betw > 0:
        return 'slur', 'one place, notes between'
    if pa == pb and alt(r['pa']) != alt(r['pb']):
        return 'slur', 'one place, another accidental'
    if pa == pb and level:
        return 'tie', 'one place, curve level'
    if pa != pb and not level:
        return 'slur', 'two places, curve not level'
    return 'blue', 'heads say %s, curve says %s' % ('one place' if pa == pb else 'two places', 'level' if level else 'not level')


out = collections.defaultdict(collections.Counter)
dist = collections.defaultdict(list)
lists = collections.defaultdict(list)
for t in TAGS:
    rows = json.load(open('%s/rows2.%s.json' % (L, t)))
    cls = json.load(open('%s/cls2.%s.json' % (L, t)))
    byA = collections.defaultdict(list)
    for r in rows:
        byA[(r['A'], r['B'])].append(r)
    for o in cls:
        if o['scorer'] != 'right' or not o.get('row'):
            continue
        r = L_(o['row']) if isinstance(o['row'], str) else o['row']
        r = next((x for x in byA.get((r['A'], r['B']), []) if x['kind'] == o['kind']), r)
        if o['kind'] == 'slur':
            # round 2: join a scored slur to the written slur that ends where HIS ends (round 1 joined by the start alone: Brahms Viola 11's
            # tie-shaped arc to F4's slur)
            m_ = re.search(r'-> bar \d+ beat (\S+)', str(o.get('truth')))
            alts = [x for x in rows if x['A'] == r['A'] and x['kind'] == 'slur']
            if m_ and len(alts) > 1:
                r = next((x for x in alts if abs(float(x['tb']) - float(m_.group(1))) < 1e-3), r)
        P = pub(t)
        k = o['kind']
        if r.get('ink_ends') != 'both_named':
            out[(P, k)]['not named by ink (silent)'] += 1
            continue
        d = lvl(r)
        # ---- wall 1 (ii): the curve's own ends against the staff
        if d is not None and not r.get('crosses_system') in (True, 'True'):
            betw = r.get('between'); betw = None if betw in (None, 'None') else int(betw)
            sub = k if k == 'tie' else ('slur, one written place' if dia(r['pa']) == dia(r['pb']) else 'slur, %d apart' % min(abs(dia(r['pa']) - dia(r['pb'])), 3))
            dist[(P, sub)].append(round(d, 2))
        # ---- wall 1 (i): merged chord neighbour, both ways
        if k == 'tie' and r.get('placeA') not in (None, 'None') and r.get('placeB') not in (None, 'None'):
            mg = bool(L_(r.get('mergeA')) or L_(r.get('mergeB')))
            same = str(r['placeA']) == str(r['placeB'])
            out[(P, 'tie ink places')][('merged with a chord neighbour' if mg else 'not merged') + (': one place' if same else ': two places')] += 1
            if not same:
                lists['wall1 two places'].append((t, o['where'], o['sub'], r['A'], r['B'], r['placeA'], r['placeB'], mg, d))
        # ---- the combined rule
        dec, why = combined(r)
        if dec == 'blue':
            out[(P, k)]['blue (cost)'] += 1
            lists['blue %s' % P].append((t, k, o['where'], o['sub'], why, r['A'], r['B']))
        elif dec == k:
            out[(P, k)]['decided right'] += 1
        else:
            out[(P, k)]['DECIDED WRONG'] += 1
            lists['decided wrong'].append((t, k, o['where'], o['sub'], why, r['A'], r['B'], r['placeA'], r['placeB'], d))
        # ---- wall 2: chord ties -- how many traced arcs leave the chord
        if k == 'tie':
            lv = L_(r.get('leaving')) or []
            col = r.get('colA'); col = None if col in (None, 'None') else int(col)
            if col and col >= 2:
                out[(P, 'chord ties (right, named)')]['chord of %d, arcs leaving its column %d' % (col, len({(x['row'], x['piece']) for x in lv}))] += 1
for k in sorted(out):
    print(k, dict(out[k]))
print('\nCURVE END HEIGHT DIFFERENCE (lines-or-spaces), right arcs named both ends by ink:')
for k in sorted(dist):
    v = sorted(dist[k])
    if not v:
        continue
    q = lambda f: v[min(len(v) - 1, int(f * len(v)))]
    print(' ', k, 'n', len(v), 'median', q(0.5), 'p90', q(0.9), 'max', v[-1], '| under %.2f:' % LEVEL, sum(1 for x in v if x < LEVEL), 'at or over:', sum(1 for x in v if x >= LEVEL))
for k, v in lists.items():
    print('\n' + k, len(v))
    for x in v[:60]:
        print('  ', x)
