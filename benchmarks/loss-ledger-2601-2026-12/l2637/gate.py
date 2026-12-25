"""ROADMAP 2.637 round 1 (b)/(c): every tie and slur of the scorer's items, re-read from ink only (inkarc.py), set against the written file.
usage: gate.py ARMDIR ARM ITEMS OUT   (ITEMS: items.py's output on the same arm)"""
import sys, json, collections, re, pathlib
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2637')
import inkarc as IA
import xarcs as XA
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e')
from tools.omr.staged import page_arc_bind as PB
armdir, arm, itemsp, outp = sys.argv[1:5]
TAGS = {'f013': ('fs', [1, 3]), 'f0259': ('fs', [2, 5, 9]), 'f078': ('fs', [7, 8]), 'br014': ('bra', [1, 4])}
items = json.load(open(itemsp))


def npitch(p):
    if p is None:
        return None
    return p.replace('-', 'b')


def rec_cross(a, b):
    return glyph_bar(a)[:2] != glyph_bar(b)[:2]


def glyph_bar(g):
    a = g.split('/')
    return int(a[1]), int(a[2]), int(a[3]), int(a[4])


rows = []
import os
for tag, (plate, pages) in TAGS.items():
    if os.environ.get('TAGS') and tag not in os.environ['TAGS'].split(','):
        continue
    V, O = IA.load_facts('%s/%s.%s.facts.json' % (armdir, tag, arm))
    xml = open('%s/%s.%s.musicxml' % (armdir, tag, arm)).read()
    written = XA.arcs(xml)
    runs_by_row = {o['id']: o for o in O['page_arc']}
    # one head boxed twice is one note (2.290's page head: the file writes one of its boxes); used only to say which written note an ink end names
    mg = collections.defaultdict(list)
    for o in O['mark_group']:
        if (o.get('detail') or {}).get('family') == 'notehead':
            mg[o['value']].append(o['subject'])
    group = {k: v for v in mg.values() for k in v}
    binding = {}
    for v in V['page_arc_binding']:
        for r in (v.get('detail') or {}).get('runs') or ():
            binding[(r.get('row'), r.get('piece'))] = r
    for pg in pages:
        P = IA.Page(plate, pg, V, O)
        # every traced run on the page, its two ends re-bound from ink on its home staff (the binder's home where it filed one, else the run's own staff)
        derived = []
        hb_ = [P.heads[k] for k in P.heads if k not in P.refused]
        for o in O['page_arc']:
            if o['subject'] != 'page/%d' % pg or o.get('value') != 'run' or not (o.get('detail') or {}).get('ends'):
                continue
            d0 = o['detail']; sp = float(d0.get('space_page_px') or 0)
            if sp <= 0 or not d0.get('points'):
                continue
            ps = [q for pc in PB.pieces_of(dict(d0), sp) for q in PB.split_at_meeting_heads(pc, hb_, sp)]
            for k_, d in enumerate(ps):
              b = binding.get((o['id'], d.get('piece') if len(ps) > 1 else None)) or binding.get((o['id'], None)) or {}
              if True:
                home = b.get('home') or ('staff/%d/%d/%d' % (pg, d['staff'][0], d['staff'][1]) if d.get('staff') else None)
                if home is None:
                    continue
                core = d.get('core_ends') or [d['points'][0][:2], d['points'][-1][:2]]
                ends = {}
                for side, xy in (('left', core[0]), ('right', core[1])):
                    got, why = IA.bind_end_by_ink(P, d, (float(xy[0]), float(xy[1])), home, sp)
                    ends[side] = dict(got or {}, why=why)
                    ends[side].pop('ink', None)
                derived.append(dict(row=o['id'], piece=d.get('piece'), home=home, sp=sp, ends=ends, binder=dict(status=b.get('status'), kind=b.get('kind'), why=b.get('why'),
                                    start=b.get('start'), stop=b.get('stop'), relation=b.get('relation'), lk=(b.get('left') or {}).get('head'),
                                    rk=(b.get('right') or {}).get('head')), x=[float(d['points'][0][0]), float(d['points'][-1][0])],
                                    side=IA.side_of(d)))
        # the written arcs starting on this page
        for w in written:
            if not w.get('start') or not w['start'].startswith('glyph/%d/' % pg) or not w.get('stop') or not w['stop'].startswith('glyph/'):
                continue
            A, B = w['start'], w['stop']
            gA, gB = set(group.get(A, [A])), set(group.get(B, [B]))
            sp_ = next((dr['sp'] for dr in derived), 30.0)
            ax_ = P.heads[A][0] if A in P.heads else None
            for dr in derived:
                if ax_ is None or not (min(dr['x']) - 3 * sp_ <= ax_ <= max(dr['x']) + 3 * sp_ or (B in P.heads and min(dr['x']) - 3 * sp_ <= P.heads[B][0] <= max(dr['x']) + 3 * sp_)):
                    continue
                for e in (dr['ends']['left'], dr['ends']['right']):
                    for k in e.get('twins') or ():
                        if k not in gA and IA.one_head(P, k, A, sp_):
                            gA.add(k)
                        if k not in gB and glyph_bar(B)[0] == pg and IA.one_head(P, k, B, sp_):
                            gB.add(k)
            # the ink reading of this arc: a run whose ink ends name A and B (or their twins); else the run the binder bound to A/B
            hit = None; near = []
            for dr in derived:
                L, R = dr['ends']['left'], dr['ends']['right']
                lt, rt = set(L.get('twins') or ()), set(R.get('twins') or ())
                if (gA & lt) and (gB & rt) and not L['why'] and not R['why']:
                    hit = dr; break
                if dr['binder']['start'] in (A,) or dr['binder']['stop'] in (B,) or dr['binder']['lk'] == A or dr['binder']['rk'] == B \
                        or (gA & lt) or (gB & rt):
                    near.append(dr)
            rec = dict(tag=tag, plate=plate, page=pg, kind=w['kind'], A=A, B=B, pa=w.get('start_pitch'), pb=w.get('stop_pitch'),
                       ta=w.get('start_onset'), tb=w.get('stop_onset'), color=w.get('arc_color'), line=w.get('line_type'),
                       between=w.get('between'), crosses_system=glyph_bar(A)[:2] != glyph_bar(B)[:2], gA=sorted(gA), gB=sorted(gB))
            pA, sA = IA.place_of(P, [A]) if A in P.place else IA.place_of(P, sorted(gA))
            if glyph_bar(B)[0] == pg:
                pB, sB = IA.place_of(P, [B]) if B in P.place else IA.place_of(P, sorted(gB))
            else:
                pB, sB = None, ['stop_on_another_page']
            rec.update(placeA=pA, srcA=sA, placeB=pB, srcB=sB)
            if hit is None and glyph_bar(A)[:2] != glyph_bar(B)[:2]:
                # across a line break: two pieces, the first leaving A, the second arriving at B (the join itself is EXPORT's; here only the ink of each end)
                la = [dr for dr in derived if gA & set(dr['ends']['left'].get('twins') or ()) and not dr['ends']['left']['why']]
                rb = [dr for dr in derived if gB & set(dr['ends']['right'].get('twins') or ()) and not dr['ends']['right']['why']]
                if la and rb:
                    hit = dict(la[0], ends=dict(left=la[0]['ends']['left'], right=rb[0]['ends']['right']), across=True)
            if hit is not None:
                rec['ink_ends'] = 'both_named'
                rec['run'] = hit['row']; rec['binder'] = hit['binder']
                tl = set(hit['ends']['left']['twins']); tr = set(hit['ends']['right']['twins'])
                tl |= {m for k in tl for m in group.get(k, [k])}; tr |= {m for k in tr for m in group.get(k, [k])}
                pA, sA = IA.place_of(P, [A]) if A in tl and A in P.place else IA.place_of(P, sorted(tl))
                pB, sB = IA.place_of(P, [B]) if B in tr and B in P.place else IA.place_of(P, sorted(tr))
                rec.update(placeA=pA, srcA=sA, placeB=pB, srcB=sB)
            if hit is None and rec_cross(A, B):
                near = []          # across a line break with no piece named at each note: silent
            if hit is None and near and not rec_cross(A, B):
                # the ink of THIS arc: a run whose two ends stand at the two written notes (within two spaces across, the page's own space); a run that
                # only starts or ends at one of them is another arc (a stacked tie under a slur, a slur from the same note) -- never this one's ink
                def at(x, k):
                    b = P.heads.get(k)
                    return b is not None and abs(x - (b[0] + b[2]) / 2) <= 2 * near[0]['sp']
                near = [dr for dr in near if at(dr['x'][0], A) and at(dr['x'][1], B)]
            if hit is None and near and near[0]['ends']['left'].get('head') and near[0]['ends']['left'].get('head') == near[0]['ends']['right'].get('head'):
                near = []          # both ends name one head: a piece, not an arc's two ends
            if hit is not None:
                pass
            elif near:
                dr = near[0]
                rec['ink_ends'] = 'other'
                rec['run'] = dr['row']; rec['binder'] = dr['binder']
                rec['ink_left'] = {k: v for k, v in dr['ends']['left'].items()}
                rec['ink_right'] = {k: v for k, v in dr['ends']['right'].items()}
            else:
                rec['ink_ends'] = 'no_run'
            if pA is not None and pB is not None:
                rec['ink_relation'] = 'same' if pA == pB else 'different'
            else:
                rec['ink_relation'] = None
            rows.append(rec)
        del P
json.dump(rows, open(outp, 'w'), default=str)
print(len(rows), collections.Counter((r['plate'], r['kind'], r['ink_ends'], r['ink_relation']) for r in rows).most_common(40))
