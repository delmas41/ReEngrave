"""ROADMAP 2.637 round 2 (dry run, OURS): wall 2 (arcs per chord), the lost by their OWN curve, invents under the combined rule, and the fate
of every traced curve ("all ink accounted for and all ink claimed", Sean 2026-12-24).
usage: anal3.py LEVEL"""
import sys, json, collections, re
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2637')
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e')
import inkarc as IA, xarcs as XA
import xml.etree.ElementTree as ET
L = '/private/tmp/claude-501/s/939606582134/scratchpad/l2637'
AD = L + '/arms2'
TAGS = {'f013': ('fs', [1, 3]), 'f0259': ('fs', [2, 5, 9]), 'f078': ('fs', [7, 8]), 'br014': ('bra', [1, 4])}
LEVEL = float(sys.argv[1]) if len(sys.argv) > 1 else 0.5
ALT = {None: '', '0': '', '-1': 'b', '1': '#', '-2': 'bb', '2': 'x'}
pub = lambda t: 'Brahms' if t == 'br014' else 'Litolff'


def notes_of(xml):
    out = {}
    root = ET.fromstring(xml); div = 1
    for part in root.findall('part'):
        ev = {}
        for m in part.findall('measure'):
            pos = 0; last = 0
            for el in m:
                if el.tag == 'attributes' and el.find('divisions') is not None:
                    div = int(el.findtext('divisions'))
                if el.tag == 'backup':
                    pos -= int(el.findtext('duration') or 0)
                if el.tag == 'forward':
                    pos += int(el.findtext('duration') or 0)
                if el.tag != 'note':
                    continue
                ch = el.find('chord') is not None; vo = el.findtext('voice') or '1'
                if not ch:
                    ev[vo] = ev.get(vo, 0) + 1
                on = last if ch else pos
                if not ch:
                    last = pos
                    if el.find('grace') is None:
                        pos += int(el.findtext('duration') or 0)
                p = el.find('pitch')
                if p is not None and el.get('rg'):
                    a = p.find('alter')
                    out[el.get('rg')] = dict(p=p.findtext('step') + ALT.get(a.text if a is not None else None, '?') + p.findtext('octave'),
                                             t=round(on / div, 4), ev=(part.get('id'), vo, ev.get(vo, 0)), m=m.get('number'))
    return out


def cellk(g):
    a = g.split('/'); return (int(a[1]), int(a[2]), int(a[3]), int(a[4]))


def kind_of(pa, pb, d, betw, na, nb):
    if pa is None or pb is None or d is None:
        return 'blue', 'a witness missing'
    level = d < LEVEL
    if pa == pb and betw is not None and betw > 0:
        return 'slur', 'notes between'
    if pa == pb and re.sub(r'[^b#x]', '', na[:-1]) != re.sub(r'[^b#x]', '', nb[:-1]):
        return 'slur', 'another accidental'
    if pa == pb and level:
        return 'tie', 'one place, level'
    if pa != pb and not level:
        return 'slur', 'two places, not level'
    return 'blue', 'witnesses disagree'


C = collections.defaultdict(collections.Counter)
LST = collections.defaultdict(list)
import os
for tag, (plate, pages) in [(k, v) for k, v in TAGS.items() if k in os.environ.get('TAGS', 'f013,f0259,f078,br014').split(',')]:
    P_ = pub(tag)
    V, O = IA.load_facts('%s/%s.unset.facts.json' % (AD, tag))
    xml = open('%s/%s.unset.musicxml' % (AD, tag)).read()
    notes = notes_of(xml)
    written = XA.arcs(xml)
    wstart = collections.defaultdict(list)
    for w in written:
        if w.get('start'):
            wstart[w['start']].append(w)
    mg = collections.defaultdict(list)
    for o in O['mark_group']:
        if (o.get('detail') or {}).get('family') == 'notehead':
            mg[o['value']].append(o['subject'])
    group = {k: v for v in mg.values() for k in v}
    items = json.load(open('%s/items.%s.unset.json' % (L, tag)))
    runs = json.load(open('%s/runs2.%s.json' % (L, tag)))
    rows = json.load(open('%s/rows2.%s.json' % (L, tag)))
    Ps = {pg: IA.Page(plate, pg, V, O) for pg in pages}

    def wnote(e):
        ks = set(e.get('twins') or ()) | {m for k in (e.get('twins') or ()) for m in group.get(k, [k])}
        w = [k for k in sorted(ks) if k in notes]
        return w[0] if w else None

    def place(P, k, e):
        ks = [k] if k in P.place else sorted(set(e.get('twins') or ()) | {m for x in (e.get('twins') or ()) for m in group.get(x, [x])})
        p, _ = IA.place_of(P, ks)
        return p

    # ---- every traced curve: what the ink reads, and its fate in the written file
    for dr in runs:
        P = Ps[int(dr['page'])]
        e0, e1 = dr['ends']['left'], dr['ends']['right']
        A = wnote(e0) if not e0.get('why') else None
        B = wnote(e1) if not e1.get('why') else None
        b = dr['binder']
        ws = wstart.get(b.get('start') or '', [])
        w = next((x for x in ws if x.get('stop') == b.get('stop')), ws[0] if ws else None)
        if b.get('status') == 'written' and w is not None:
            fate = 'written blue (a seen curve or a guess)' if w.get('arc_color') == '#1F6FEB' else ('marked red' if w.get('arc_color') == '#D00000' else 'written plain')
        elif b.get('status') == 'written':
            fate = 'NOWHERE: bound, not in the file'
        else:
            fate = 'NOWHERE: %s' % (b.get('why') or b.get('status') or 'no binding row')
        C[(P_, 'traced curves')][fate] += 1
        dr['_A'], dr['_B'] = A, B
        if A and B and A != B and cellk(A)[:2] == cellk(B)[:2]:
            na, nb = notes[A], notes[B]
            betw = nb['ev'][2] - na['ev'][2] - 1 if na['ev'][:2] == nb['ev'][:2] else None
            h = dr.get('heights') or []
            d = abs(h[0] - h[1]) if len(h) == 2 and None not in h else None
            k, why = kind_of(place(P, A, e0), place(P, B, e1), d, betw, na['p'], nb['p'])
            dr['_kind'] = k
            if k == 'tie':
                # invents: a tie the combined rule would DECIDE at a note where his page has none
                key = (cellk(A)[0], cellk(A)[1], cellk(A)[2], cellk(A)[3], 'beat %g %s' % (na['t'], na['p']))
                it = next((i for i in items if i['kind'] == 'tie' and (i['page'], i['system'], i['staff'], i['cell'], i['sub'].replace('-', 'b')) == key), None)
                pk = next((i for i in items if i['kind'] == 'pitch' and (i['page'], i['system'], i['staff'], i['cell'], i['sub'].replace('-', 'b')) == key), None)
                if it is not None and it['truth'] == 'tied':
                    C[(P_, 'combined-rule ties')]['his tie there'] += 1
                elif it is not None or pk is not None:
                    C[(P_, 'combined-rule ties')]['INVENTS (his note, no tie)'] += 1
                    LST['invents'].append((tag, A, B, na['p'], nb['p'], round(d, 2), b.get('status'), b.get('why')))
                else:
                    C[(P_, 'combined-rule ties')]['his note not found'] += 1
    # ---- the lost ties, each matched to ITS OWN curve: a traced curve leaving his note whose other end is the next note of the same pitch
    for it in items:
        if it['kind'] != 'tie' or it['verdict'] == 'right' or it.get('truth') != 'tied' or it.get('loss') != "tie's own":
            continue
        m = re.match(r'beat (\S+) (\S+)', it['sub']); t_, p_ = float(m.group(1)), m.group(2).replace('-', 'b')
        A = next((k for k, n in notes.items() if cellk(k) == (it['page'], it['system'], it['staff'], it['cell']) and abs(n['t'] - t_) < 1e-3 and n['p'] == p_), None)
        if A is None:
            C[(P_, 'lost ties (own)')]['his note not in our file at his pitch'] += 1; continue
        gA = set(group.get(A, [A])) | {A}
        own = [dr for dr in runs if dr.get('_A') in gA or gA & set(dr['ends']['left'].get('twins') or ())]
        own_tie = [dr for dr in own if dr.get('_B') and notes[dr['_B']]['p'] == p_ and notes[dr['_B']]['ev'][:2] == notes[A]['ev'][:2]
                   and notes[dr['_B']]['ev'][2] == notes[A]['ev'][2] + 1]
        if own_tie:
            k = own_tie[0].get('_kind', 'blue')
            res = {'tie': 'reads at his answer (tie)', 'slur': 'reads a slur (at ours or another wrong)', 'blue': 'own curve, undecided: blue'}[k]
        elif own and any(dr['binder'].get('why') == 'system_edge' or dr.get('_B') == dr.get('_A') for dr in own):
            res = 'a tie at the line end: its curve runs off the system (the test reads a page, not the movement)'
        elif own:
            res = 'a curve leaves his note, ends elsewhere'
            LST['lost tie ends elsewhere %s' % P_].append((tag, it['where'], it['sub'], [(dr.get('_B'), dr['ends']['right'].get('why'), dr['binder'].get('why')) for dr in own][:3]))
        else:
            P = Ps[it['page']]
            ax = P.heads.get(A)
            near = [dr for dr in runs if int(dr['page']) == it['page'] and ax and abs(dr['core'][0][0] - (ax[0] + ax[2]) / 2) < 2 * dr['sp']
                    and abs(dr['core'][0][1] - (ax[1] + ax[3]) / 2) < 3 * dr['sp']]
            res = 'silent: a curve starts beside the note, its end not given to it' if near else 'silent: no traced curve at the note'
            if near:
                LST['lost tie, curve beside, unnamed %s' % P_].append((tag, it['where'], it['sub'], A, near[0]['ends']['left'].get('why'), it['got']))
        C[(P_, 'lost ties (own)')][res] += 1
        LST['lost tie %s' % P_].append((tag, it['where'], it['sub'], res, it['got']))
    # ---- the lost slurs (first losses of the slur's own)
    for it in items:
        if it['kind'] != 'slur' or it['verdict'] == 'right' or it.get('loss') != "slur's own" or not str(it.get('truth', '')).startswith('slur '):
            continue
        m = re.match(r'slur bar (\d+) beat (\S+) -> bar (\d+) beat (\S+)', it['truth'])
        if not m:
            continue
        X, a, Y, bb = int(m.group(1)), float(m.group(2)), int(m.group(3)), float(m.group(4))
        cs = (it['page'], it['system'], it['staff'], it['cell']); ce = (it['page'], it['system'], it['staff'], it['cell'] + (Y - X))
        As = {k for k, n in notes.items() if cellk(k) == cs and abs(n['t'] - a) < 1e-3}
        Bs = {k for k, n in notes.items() if cellk(k) == ce and abs(n['t'] - bb) < 1e-3}
        As |= {m_ for k in As for m_ in group.get(k, [k])}; Bs |= {m_ for k in Bs for m_ in group.get(k, [k])}
        if not As:
            C[(P_, 'lost slurs (own)')]['his start note not in our file'] += 1; continue
        own = [dr for dr in runs if dr.get('_A') in As or As & set(dr['ends']['left'].get('twins') or ())]
        hit = [dr for dr in own if dr.get('_B') in Bs or Bs & set(dr['ends']['right'].get('twins') or ())]
        if hit:
            k = hit[0].get('_kind', 'blue')
            res = {'slur': 'reads at his answer (slur)', 'tie': 'reads a tie (wrong)', 'blue': 'own curve, undecided: blue'}.get(k, 'own curve, undecided: blue')
        elif own:
            res = 'a curve leaves his note, ends elsewhere'
        else:
            P = Ps[it['page']]
            near = []
            for k in As:
                ax = P.heads.get(k)
                near += [dr for dr in runs if int(dr['page']) == it['page'] and ax and abs(dr['core'][0][0] - (ax[0] + ax[2]) / 2) < 2 * dr['sp']
                         and abs(dr['core'][0][1] - (ax[1] + ax[3]) / 2) < 4 * dr['sp']]
            res = 'silent: a curve starts beside the note, its end not given to it' if near else 'silent: no traced curve at the note'
            if near:
                LST['lost slur, curve beside, unnamed %s' % P_].append((tag, it['where'], it['truth'], near[0]['ends']['left'].get('why'), it['got']))
        C[(P_, 'lost slurs (own)')][res] += 1
    # ---- wall 2: chord ties -- per chord column, the written right ties against the traced arcs leaving it
    cls = json.load(open('%s/cls2.%s.json' % (L, tag)))
    right = {(eval(o['row'])['A'] if isinstance(o['row'], str) else o['row']['A']) for o in cls if o['kind'] == 'tie' and o['scorer'] == 'right' and o.get('row')}
    byrow = {r['A']: r for r in rows if r['kind'] == 'tie'}
    chords = collections.defaultdict(list)
    for A in right:
        n = notes.get(A)
        if n:
            chords[(cellk(A), n['t'], n['ev'][:2])].append(A)
    for key, As in chords.items():
        if len(As) < 2:
            continue
        arcs = set()
        own = 0
        for A in As:
            r = byrow.get(A) or {}
            for x in (eval(r['leaving']) if isinstance(r.get('leaving'), str) else r.get('leaving') or []):
                arcs.add((x['row'], x['piece']))
            if r.get('ink_ends') == 'both_named':
                own += 1
        k = 'chord of %d right ties: %d arcs traced leaving it, %d ties with their own arc by ink' % (len(As), len(arcs), own)
        C[(P_, 'wall 2 chords')][k] += 1
        if len(arcs) < len(As):
            C[(P_, 'wall 2 chords')]['right chord ties resting on fewer arcs than ties'] += len(As) - len(arcs)
            LST['wall2 fewer arcs %s' % P_].append((tag, sorted(As), len(arcs)))
for k in sorted(C):
    print(k)
    for kk, v in sorted(C[k].items(), key=lambda x: -x[1]):
        print('   %4d  %s' % (v, kk))
for k, v in LST.items():
    print('\n' + k, len(v))
    for x in v[:40]:
        print('  ', x)
