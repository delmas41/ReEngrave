"""2.583: ink conditions per written head (from the saved gathered record + arm mini-record), cross-tabbed against Sean's bar-truth value
verdict at the note's place. Saved files only. usage: python3 conds.py PLATE ARM"""
import json, sys, collections, pathlib
SC = pathlib.Path('/private/tmp/claude-501/s/939606582134/scratchpad'); W = SC / 'l2583'
plate, arm = sys.argv[1], sys.argv[2]
rec = json.load(open(SC / ('read3/on/%s.on.gathered.record.json' % plate)))['record']
mini = json.load(open(SC / ('l2568r2/out/%s.%s.mini-record.json' % (plate, arm))))
HT = json.load(open(W / ('headtruth_%s.json' % plate)))
cells = {}; box = {}; reach = {}; flags = collections.defaultdict(list); dots = collections.defaultdict(list); arcs = collections.defaultdict(list); sp = {}
ledger = set()
for x in rec['observations']:
    q = x['quantity']; s = x['subject']
    if q == 'cell_box': cells[s] = x['value']
    elif q == 'cell_staff_space': sp['cell/' + '/'.join(s.split('/')[1:5])] = x['value']
    elif q == 'glyph_box' and x['reader'] == 'detector':
        c = x['value'][0]; bb = x['detail']['bbox_page_px']; cs = 'cell/' + '/'.join(s.split('/')[1:5])
        if c.startswith('notehead'): box[s] = bb
        elif c.startswith('flag'): flags[cs].append((c, bb))
        elif c in ('augmentationDot',) or c.startswith('aug'): dots[cs].append((c, bb))
        elif c in ('slur', 'tie'): arcs[cs].append((c, bb))
    elif q == 'head_stem_reach': reach[s] = x
    elif q == 'far_head_ledger_position': ledger.add(s)
dur = {v['subject']: v for v in mini['verdicts'] if v['quantity'] == 'duration'}
rows = []
for g, h in HT.items():
    if g not in box or g not in reach: continue
    cs = 'cell/' + '/'.join(g.split('/')[1:5]); cb = cells.get(cs); bb = box[g]; d = reach[g]['detail']; side = reach[g]['value']
    spg = 27.25 if plate == 'brahms' else 15.75
    spg = (sp.get(cs) or 85) * 0.3213 if False else spg
    up = side in ('up', 'both'); tip = d.get('up_tip_y') if up else d.get('down_tip_y')
    hx = (bb[0] + bb[2]) / 2; w = bb[2] - bb[0]; sx = bb[2] if side == 'up' else bb[0]
    out = False
    if cb and tip is not None: out = (tip < cb[1]) if up else (tip > cb[3])
    nfl = [c for c, f in flags[cs] if tip is not None and abs((f[0] + f[2]) / 2 - sx) <= 1.3 * spg and (f[1] - 1.5 * spg) <= tip <= (f[3] + 1.5 * spg)]
    dot = any((f[0] - bb[2]) >= -0.2 * spg and (f[0] - bb[2]) <= 1.6 * spg and abs((f[1] + f[3]) / 2 - (bb[1] + bb[3]) / 2) <= 0.9 * spg for c, f in dots[cs])
    arc = any(f[0] < sx + 1.0 * spg and f[2] > sx - 1.0 * spg and tip is not None and f[1] - 0.5 * spg <= tip <= f[3] + 0.5 * spg for c, f in arcs[cs])
    dv = dur.get(g)
    rows.append(dict(g=g, verdict=h['verdict'], got=h['got'], dots=h['dots'], truth=h['truth'], side=side, out=out, nflag=len(nfl), flagcls=sorted(set(nfl)), dot=dot,
                     arc=arc, far=g in ledger, beams=(dv['value'].get('beam_levels') if dv and dv['outcome'] == 'decided' else None), reason=dv['reason'] if dv else None))
json.dump(rows, open(W / ('conds_%s.json' % plate), 'w'))
R = [r for r in rows if r['verdict'] in ('right', 'wrong')]
def tab(name, f):
    a = [r for r in R if f(r)]; print('  %-44s heads %4d  right %4d  wrong %d' % (name, len(a), sum(r['verdict'] == 'right' for r in a), sum(r['verdict'] == 'wrong' for r in a)))
print(plate, arm, 'matched heads', len(R))
tab('stem tip outside the cell crop', lambda r: r['out'])
tab('stem read, tip inside crop', lambda r: not r['out'] and r['side'] in ('up', 'down', 'both'))
tab('a flag box at the stem tip (1)', lambda r: r['nflag'] == 1)
tab('two or more flag boxes at the stem tip', lambda r: r['nflag'] >= 2)
tab('no flag box at the tip', lambda r: r['nflag'] == 0)
tab('a dot box right of the head', lambda r: r['dot'])
tab('an arc box at the stem tip', lambda r: r['arc'])
tab('far head (ledger reader row)', lambda r: r['far'])
tab('beamed (beam_levels>0)', lambda r: (r['beams'] or 0) > 0)
tab('written eighth/16th with no flag box and no beam', lambda r: r['got'] in ('eighth', '16th') and r['nflag'] == 0 and not (r['beams'] or 0))
tab('written quarter, truth eighth (wrong)', lambda r: r['got'] == 'quarter' and r['verdict'] == 'wrong')
