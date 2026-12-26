"""ROADMAP 2.637 round 3 (dry run, OURS): THE GAIN SIDE. For each variant, against TODAY'S written file on his truth pages:
wrong today -> right / -> blue; unwritten today -> right / -> blue; and every traced curve that is NOWHERE in today's file that the variant would
now write (plain or blue), by the binder's reason, with whether his page has that arc. Silent heads (no plain place) -> blue (treatment a) or
left as today (c).  usage: gain.py   (reads arms3 facts, runs2, items)"""
import sys, json, collections, re, os
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2637')
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e')
import inkarc as IA, xarcs as XA
from tools.omr.staged import head_place_ink as H
from util3 import notes_of, cellk
L = '/private/tmp/claude-501/s/939606582134/scratchpad/l2637'
AD = L + '/arms3'
TAGS = {'f013': ('fs', [1, 3]), 'f0259': ('fs', [2, 5, 9]), 'f078': ('fs', [7, 8]), 'br014': ('bra', [1, 4])}
LEVEL = 1.0
pub = lambda t: 'Brahms' if t == 'br014' else 'Litolff'


def acc(p):
    m = re.match(r'([A-G])([b#x]*)(-?\d+)', p or ''); return m.group(2) if m else None


def decide(v, pa, pb, betw, na, nb, trouble, d):
    """None = no plain place (silent)"""
    if pa is None or pb is None:
        return None
    if pa == pb and betw is not None and betw > 0:
        return 'slur'
    if pa == pb and acc(na) != acc(nb):
        return 'slur'
    k = 'tie' if pa == pb else 'slur'
    if v == 'V1' or (v == 'V2' and not trouble):
        return k
    if d is None:
        return 'blue'
    return k if (d < LEVEL) == (k == 'tie') else 'blue'


C = collections.defaultdict(collections.Counter)
EX = collections.defaultdict(list)
for tag, (plate, pages) in TAGS.items():
    if os.environ.get('TAGS') and tag not in os.environ['TAGS'].split(','):
        continue
    P_ = pub(tag)
    V, O = IA.load_facts('%s/%s.unset.facts.json' % (AD, tag))
    xml = open('%s/%s.unset.musicxml' % (AD, tag)).read()
    notes = notes_of(xml)
    mg = collections.defaultdict(list)
    for o in O['mark_group']:
        if (o.get('detail') or {}).get('family') == 'notehead':
            mg[o['value']].append(o['subject'])
    group = {k: v for v in mg.values() for k in v}
    runsobs = {o['id']: o for o in O['page_arc']}
    items = json.load(open('%s/items.%s.unset.json' % (L, tag)))
    runs = json.load(open('%s/runs2.%s.json' % (L, tag)))
    Ps = {pg: IA.Page(plate, pg, V, O) for pg in pages}
    ink = {pg: Ps[pg].gray < IA.DARK for pg in pages}

    def keys_of(e):
        return sorted(set(e.get('twins') or ()) | {m for k in (e.get('twins') or ()) for m in group.get(k, [k])})

    def wnote(e):
        w = [k for k in keys_of(e) if k in notes]
        return w[0] if w else None

    def place(P, k, e):
        ks = [k] if k in P.place else keys_of(e)
        return IA.place_of(P, ks)[0]

    def troubled(P, e):
        for k in keys_of(e):
            if k in P.cands:
                return True
            a = P.heads.get(k)
            if a is None:
                continue
            cell = '/'.join(k.split('/')[:5]) + '/'
            for o, b in P.heads.items():
                if o == k or not o.startswith(cell) or o in keys_of(e):
                    continue
                w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
                if w > 0 and h > 0 and w * h >= (1 / 3.) * min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1])):
                    return True
        return False

    def tip_d(dr, P, A):
        d0 = runsobs[dr['row']]['detail']; te = d0.get('tip_ends')
        st = 'staff/%s' % '/'.join(A.split('/')[1:4]); Ls = P.lines.get(st)
        if not Ls or len(Ls) != 5:
            return None
        sp = float(d0['space_page_px'])
        pts = te if (te and str(dr.get('piece')) in ('0', 'None') and len(d0['points']) and abs(dr['core'][1][0] - d0['points'][-1][0]) < 2 * sp) else dr['core']
        hs = []
        for xy in pts:
            Ll = H.local_lines(ink[P.page], Ls, sp, float(xy[0])); hs.append((float(xy[1]) - Ll[0]) / ((Ll[4] - Ll[0]) / 8.0))
        return abs(hs[0] - hs[1])

    # each traced curve: its two named notes and each variant's answer
    for dr in runs:
        P = Ps[int(dr['page'])]
        e0, e1 = dr['ends']['left'], dr['ends']['right']
        A = wnote(e0) if not e0.get('why') else None
        B = wnote(e1) if not e1.get('why') else None
        dr['_A'], dr['_B'], dr['_v'] = A, B, {}
        if not (A and B and A != B and cellk(A)[:2] == cellk(B)[:2]):
            continue
        na, nb = notes[A], notes[B]
        betw = nb['ev'][2] - na['ev'][2] - 1 if na['ev'][:2] == nb['ev'][:2] else None
        tr = troubled(P, e0) or troubled(P, e1)
        d = tip_d(dr, P, A)
        for v in ('V1', 'V2', 'V3'):
            dr['_v'][v] = decide(v, place(P, A, e0), place(P, B, e1), betw, na['p'], nb['p'], tr, d)
        # V2n: V2 where today's binder binds the curve; a curve the binder leaves unbound today (it found the evidence in conflict, or
        # could not bind an end) is never written plain -- at most blue, a seen curve
        g2 = dr['_v']['V2']
        dr['_v']['V2n'] = g2 if dr['binder'].get('status') == 'written' else ('blue' if g2 is not None else None)
    # his arcs not right today: find each one's own curve
    for it in items:
        if it['kind'] not in ('tie', 'slur') or it['verdict'] == 'right':
            continue
        today = 'wrong' if it['verdict'] == 'wrong' else 'unwritten'
        if it['kind'] == 'tie':
            if it.get('truth') != 'tied':
                continue
            m = re.match(r'beat (\S+) (\S+)', it['sub']); t_, p_ = float(m.group(1)), m.group(2).replace('-', 'b')
            As = {k for k, n in notes.items() if cellk(k) == (it['page'], it['system'], it['staff'], it['cell']) and abs(n['t'] - t_) < 1e-3 and n['p'] == p_}
            As |= {x for k in As for x in group.get(k, [k])}
            cand = [dr for dr in runs if dr.get('_A') in As and dr.get('_B') and notes[dr['_B']]['p'] == p_
                    and notes[dr['_B']]['ev'][:2] == notes[dr['_A']]['ev'][:2] and notes[dr['_B']]['ev'][2] == notes[dr['_A']]['ev'][2] + 1]
        else:
            m = re.match(r'slur bar (\d+) beat (\S+) -> bar (\d+) beat (\S+)', str(it.get('truth')))
            if not m:
                continue
            X, a, Y, bb = int(m.group(1)), float(m.group(2)), int(m.group(3)), float(m.group(4))
            cs = (it['page'], it['system'], it['staff'], it['cell']); ce = (it['page'], it['system'], it['staff'], it['cell'] + (Y - X))
            As = {k for k, n in notes.items() if cellk(k) == cs and abs(n['t'] - a) < 1e-3}
            Bs = {k for k, n in notes.items() if cellk(k) == ce and abs(n['t'] - bb) < 1e-3}
            As |= {x for k in As for x in group.get(k, [k])}; Bs |= {x for k in Bs for x in group.get(k, [k])}
            cand = [dr for dr in runs if dr.get('_A') in As and dr.get('_B') in Bs]
        for v in ('V1', 'V2', 'V2n', 'V3'):
            for sil in ('a', 'c'):
                if not cand:
                    res = 'no own curve'
                else:
                    g = cand[0]['_v'].get(v)
                    if g is None:
                        g = 'blue' if sil == 'a' else 'today'
                    res = 'right' if g == it['kind'] else ('blue' if g == 'blue' else ('stays' if g == 'today' else 'other kind'))
                    if res == 'other kind':
                        EX[(P_, v, sil, 'other kind')].append((tag, it['where'], it['sub'], cand[0]['_A'], cand[0]['_B'], g))
                C[(P_, v, sil)]['%s %s today -> %s' % (it['kind'], today, res)] += 1
    # NOWHERE in today's file: what each variant would write, and whether his page has a tie at that note
    tieitems = {(i['page'], i['system'], i['staff'], i['cell'], i['sub'].replace('-', 'b')): i for i in items if i['kind'] == 'tie'}
    for dr in runs:
        b = dr['binder']
        if b.get('status') == 'written':
            continue
        why = b.get('why') or 'no binding row'
        for v in ('V1', 'V2', 'V2n', 'V3'):
            for sil in ('a', 'c'):
                g = dr['_v'].get(v) if dr.get('_v') else None
                if g is None and dr.get('_A') and dr.get('_B') and dr['_A'] != dr['_B']:
                    g = 'blue' if sil == 'a' else None
                if g is None:
                    continue
                A = dr['_A']; na = notes[A]; B = dr['_B']; nb = notes[B]
                key = (cellk(A)[0], cellk(A)[1], cellk(A)[2], cellk(A)[3], 'beat %g %s' % (na['t'], na['p']))
                his = tieitems.get(key)
                hisslur = [i for i in items if i['kind'] == 'slur' and (i['page'], i['system'], i['staff'], i['cell']) == cellk(A)
                           and re.match(r'slur bar (\d+) beat (\S+) -> bar (\d+) beat (\S+)', str(i.get('truth')))]
                sl = None
                for i in hisslur:
                    m = re.match(r'slur bar (\d+) beat (\S+) -> bar (\d+) beat (\S+)', i['truth'])
                    if abs(float(m.group(2)) - na['t']) < 1e-3:
                        sl = 'his slur from this note, to %s' % ('this note' if (cellk(B)[3] - cellk(A)[3] == int(m.group(3)) - int(m.group(1)) and abs(float(m.group(4)) - nb['t']) < 1e-3) else 'another note')
                if his and his.get('truth') == 'tied':
                    hs = 'his tie there'
                elif sl:
                    hs = sl
                elif his or any(i['kind'] == 'pitch' and (i['page'], i['system'], i['staff'], i['cell'], i['sub'].replace('-', 'b')) == key for i in items):
                    hs = 'his note, no arc from it'
                else:
                    hs = 'his note not found'
                ok = (g == 'tie' and hs == 'his tie there') or (g == 'slur' and hs == 'his slur from this note, to this note')
                C[(P_, v, sil)]['nowhere now written %s (%s; %s)%s' % ('blue' if g == 'blue' else 'plain ' + g, why, hs, '' if ok or g == 'blue' else '  <-- NOT HIS')] += 1
                if g != 'blue' and not ok:
                    EX[(P_, v, sil)].append((tag, g, A, B, na['p'], nb['p'], why, hs))
    del Ps
for k in sorted(C):
    print(k)
    for kk, n in sorted(C[k].items()):
        print('    %4d  %s' % (n, kk))
for k, v in EX.items():
    print('LIST', k, len(v))
    for x in v[:25]:
        print('     ', x)
