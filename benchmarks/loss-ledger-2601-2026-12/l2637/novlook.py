"""2.637 round 2 (d): Novello (probe-BI's saved record, its own run; NOT re-adjudicated) -- every traced piece on pp 4, 5: the ink's two ends,
their heads' ink places, the curve's end heights; crops of 20 for our own look."""
import sys, json, collections, random
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2637')
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e')
import inkarc as IA, crop as CR
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged import head_place_ink as H
V, O = IA.load_facts('/private/tmp/claude-501/s/939606582134/scratchpad/l2637/nov.facts.json')
binding = {}
for v in V['page_arc_binding']:
    for r in (v.get('detail') or {}).get('runs') or ():
        binding[(r.get('row'), r.get('piece'))] = r
out = []
for pg in (4, 5):
    P = IA.Page('nov', pg, V, O)
    ink = P.gray < IA.DARK
    hb_ = [P.heads[k] for k in P.heads if k not in P.refused]
    for o in O['page_arc']:
        if o['subject'] != 'page/%d' % pg or o.get('value') != 'run' or not (o.get('detail') or {}).get('ends'):
            continue
        d0 = o['detail']; sp = float(d0.get('space_page_px') or 0)
        if sp <= 0 or not d0.get('points'):
            continue
        ps = [q for pc in PB.pieces_of(dict(d0), sp) for q in PB.split_at_meeting_heads(pc, hb_, sp)]
        for d in ps:
            b = binding.get((o['id'], d.get('piece') if len(ps) > 1 else None)) or binding.get((o['id'], None)) or {}
            home = b.get('home') or ('staff/%d/%d/%d' % (pg, d['staff'][0], d['staff'][1]) if d.get('staff') else None)
            if home is None:
                continue
            core = d.get('core_ends') or [d['points'][0][:2], d['points'][-1][:2]]
            ends = []; hts = []
            for xy in core:
                got, why = IA.bind_end_by_ink(P, d, (float(xy[0]), float(xy[1])), home, sp)
                ends.append((got or {}).get('head') if not why else None); ends.append(why)
                L = P.lines.get(home)
                if L and len(L) == 5:
                    Ll = H.local_lines(ink, L, sp, float(xy[0])); hts.append((float(xy[1]) - Ll[0]) / ((Ll[4] - Ll[0]) / 8.0))
            pa = P.place.get(ends[0]) if ends[0] else None; pb = P.place.get(ends[2]) if ends[2] else None
            out.append(dict(page=pg, row=o['id'], piece=d.get('piece'), A=ends[0], whyA=ends[1], B=ends[2], whyB=ends[3], placeA=pa, placeB=pb,
                            heights=hts, sp=sp, binder=dict(status=b.get('status'), kind=b.get('kind'), why=b.get('why'), start=b.get('start'), stop=b.get('stop')),
                            points=d['points']))
print(len(out), collections.Counter((r['binder']['status'], r['binder']['kind']) for r in out).most_common(8))
print('ends named both', sum(1 for r in out if r['A'] and r['B'] and r['A'] != r['B']))
random.seed(0)
named = [r for r in out if r['A'] and r['B'] and r['A'] != r['B']]
pick = random.sample(named, min(20, len(named)))
for i, r in enumerate(pick):
    bx = [(P.heads[r['A']] if r['A'] in P.heads else None, (0, 180, 0)), (None, None)]
    Pp = IA.Page('nov', r['page'], V, O)
    bx = [(Pp.heads[r['A']], (0, 180, 0)), (Pp.heads[r['B']], (255, 0, 0))]
    dh = abs(r['heights'][0] - r['heights'][1]) if len(r['heights']) == 2 else None
    lab = '%d p%d %s->%s place %s/%s endsdiff %s binder %s/%s' % (i, r['page'], r['A'].split('/', 1)[1], r['B'].split('/', 1)[1], r['placeA'], r['placeB'],
                                                         None if dh is None else round(dh, 2), r['binder']['status'], r['binder']['kind'])
    CR.crop('nov', r['page'], bx, r['points'], '/private/tmp/claude-501/s/939606582134/scratchpad/l2637/nov/%02d.png' % i, r['sp'], label=lab)
    r['look'] = i
json.dump([{k: v for k, v in r.items() if k != 'points'} for r in out], open('/private/tmp/claude-501/s/939606582134/scratchpad/l2637/nov.rows.json', 'w'), default=str)
