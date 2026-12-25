"""2.637 r2 wall 1 (ii): the curve's end heights by three definitions of "the end" -- core_ends (where the binder's own ink stops), ends
(the traced points' two ends), tip_ends (where the line's own tip ends, filed by GATHER; only where the piece's end is the run's end).
Each measured against the home staff's five lines AT that end's x. Writes heights3.<tag>.json {A|B|kind: {core, ends, tip}}.
usage: heights3.py TAG"""
import sys, json
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/l2637')
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab48fc2588ec9eb7e')
import inkarc as IA
from tools.omr.staged import page_arc_bind as PB
from tools.omr.staged import head_place_ink as H
L = '/private/tmp/claude-501/s/939606582134/scratchpad/l2637'
tag = sys.argv[1]
plate = 'bra' if tag == 'br014' else 'fs'
V, O = IA.load_facts('%s/arms3/%s.unset.facts.json' % (L, tag))
runs = {o['id']: o for o in O['page_arc']}
rows = json.load(open('%s/rows2.%s.json' % (L, tag)))
Ps = {}; ink = {}
out = {}
for r in rows:
    if r.get('ink_ends') != 'both_named' or not r.get('run') or r.get('crosses_system') in (True, 'True'):
        continue
    pg = int(r['page'])
    if pg not in Ps:
        Ps[pg] = IA.Page(plate, pg, V, O); ink[pg] = Ps[pg].gray < IA.DARK
    P = Ps[pg]
    o = runs[r['run']]; d0 = o['detail']; sp = float(d0['space_page_px'])
    hb_ = [P.heads[k] for k in P.heads if k not in P.refused]
    ps = [q for pc in PB.pieces_of(dict(d0), sp) for q in PB.split_at_meeting_heads(pc, hb_, sp)]
    pc = r.get('piece')
    d = next((q for q in ps if str(q.get('piece')) == str(pc)), ps[0] if len(ps) == 1 else None)
    if d is None:
        continue
    home = (r.get('binder') or {}) if isinstance(r.get('binder'), dict) else {}
    st = 'staff/%s' % '/'.join(r['A'].split('/')[1:4])
    Ls = P.lines.get(st)
    if not Ls or len(Ls) != 5:
        continue

    def h(xy):
        Ll = H.local_lines(ink[pg], Ls, sp, float(xy[0]))
        return (float(xy[1]) - Ll[0]) / ((Ll[4] - Ll[0]) / 8.0)
    core = d.get('core_ends') or [d['points'][0][:2], d['points'][-1][:2]]
    ends = [d['points'][0][:2], d['points'][-1][:2]]
    res = dict(core=[h(core[0]), h(core[1])], ends=[h(ends[0]), h(ends[1])])
    # round 3, a better end height: the curve's own ink at two stations set in from each NOTE by the same share of the span between the two
    # notes (a quarter of it): a tip the trace cut early at a barline or gap no longer moves the station; a box only says where the note is
    pts = sorted((float(p[0]), float(p[1])) for p in d['points'])
    ca = (P.heads[r['A']][0] + P.heads[r['A']][2]) / 2 if r['A'] in P.heads else None
    cb = (P.heads[r['B']][0] + P.heads[r['B']][2]) / 2 if r['B'] in P.heads else None
    if ca is not None and cb is not None and cb > ca:
        import numpy as np
        xs = np.array([p[0] for p in pts]); ys = np.array([p[1] for p in pts])
        st_ = []
        for x in (ca + 0.25 * (cb - ca), cb - 0.25 * (cb - ca)):
            if xs.min() <= x <= xs.max():
                st_.append((x, float(np.interp(x, xs, ys))))
        if len(st_) == 2:
            res['station'] = [h(st_[0]), h(st_[1])]
    te = d0.get('tip_ends')
    if te and len(ps) == 1:
        res['tip'] = [h(te[0]), h(te[1])]
    res['sp'] = sp
    out['%s|%s|%s' % (r['A'], r['B'], r['kind'])] = res
json.dump(out, open('%s/heights4.%s.json' % (L, tag), 'w'))
print(tag, len(out))
