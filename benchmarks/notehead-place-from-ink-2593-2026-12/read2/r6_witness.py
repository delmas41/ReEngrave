"""Round 6: a SECOND WITNESS from another mark's ink, measured before it may do anything (no repo change).

1. THE TIE'S OWN SHAPE. For every page-arc run bound at both ends (`page_arc_binding`), the height of each END of its traced ink
   (the page run's traced ink, `Q.PAGE_ARC` points: the mean centre row of the columns within END_BAND spaces of that end), each against the top line of its own
   staff measured AT that end's x (`head_place_ink.local_lines`), their difference in this staff's spaces. Two populations from the owner's
   bar truth: TIES (the start note tied in his truth, the stop at one pitch) and STEP SLURS (not tied, the two notes one step apart). The
   notes are named through the OFF file (`symbols.json`: glyph -> pitch, onset) and kept only where that pitch is the truth's at that onset.
2. THE CHORD. For every head the ON record wrote GUESSED (`head_place_candidates`) and every judged-right head written plain: the other
   heads on its stem (`Q.HEAD_STEM`, one stem id) that are DECIDED, on the SAME side of the stem (side from the head's own ink: the mean x of
   its ink rows in its box, the stem's columns out, against the stem's x). The rule: two heads on one side of a stem are never one step nor a
   second apart -- the candidates it strikes, and on the control whether it would strike the right step.
Args: SCRATCH (on/<plate>.on.gathered.record.json, off/<plate>.off.symbols.json) RASTERS (<plate>_<page>.npy). Run from the repo root."""
import json, sys, os, collections
from fractions import Fraction
import numpy as np
sys.path.insert(0, '.')
sys.path.insert(0, 'benchmarks/notehead-place-from-ink-2593-2026-12/micro')
from tools.omr.staged import bar_truth as BT, head_place_ink as H
import test as JT

S, RAS = sys.argv[1], sys.argv[2]
REC = os.environ.get('REC', 'gathered')
PAGES = {'litolff': (2, 3), 'brahms': (1,)}
END_BAND = 0.75


def onset_f(v):
    try:
        return float(Fraction(str(v)))
    except Exception:
        return None


def levelness(trace, Lstaff, I, sp):
    tr = sorted((int(x), float(a), float(b)) for x, a, b in trace)
    if len(tr) < 4:
        return None
    xl, xr = tr[0][0], tr[-1][0]
    band = END_BAND * sp
    left = [(a + b) / 2 for x, a, b in tr if x <= xl + band]
    right = [(a + b) / 2 for x, a, b in tr if x >= xr - band]
    Ll = H.local_lines(I, Lstaff, sp, xl); Lr = H.local_lines(I, Lstaff, sp, xr)
    spl = (Ll[4] - Ll[0]) / 4.0; spr = (Lr[4] - Lr[0]) / 4.0
    return ((np.mean(right) - Lr[0]) / spr) - ((np.mean(left) - Ll[0]) / spl)


out = {'level': collections.defaultdict(list), 'chord': collections.Counter(), 'chord_rows': []}
for plate in ('litolff', 'brahms'):
    p = f'{S}/on/{plate}.on.{REC}.record.json'
    if not os.path.exists(p):
        continue
    rec = json.load(open(p))['record']
    obs = rec['observations']
    by_id = {o['id']: o for o in obs}
    lines = {o['subject']: o['value'] for o in obs if o['quantity'] == 'staff_lines'}
    pos = {}
    for o in obs:
        if o['quantity'] == 'notehead_staff_position':
            pos[o['subject']] = o
    boxes = {o['subject']: o for o in obs if o['quantity'] == 'glyph_box'}
    cells = {}
    for o in obs:
        if o['subject'].startswith('cell/') and o['quantity'] in ('cell_box', 'cell_staff_space'):
            cells.setdefault(o['subject'], {})[o['quantity']] = o
    stems = {o['id']: o for o in obs if o['quantity'] == 'stem'}
    sym = {h['rg']: h for h in json.load(open(f'{S}/off/{plate}.off.symbols.json'))['hosts'] if h.get('kind') == 'note'}
    truth = BT.load_truth(plate)
    tbar = {}
    for (pl, pg), bars in truth.items():
        for b in bars:
            pl_ = b['place']
            notes, _ = BT._items_of(BT.parse_bar(b['events']))
            tbar[(pg, pl_['system'], pl_['staff'], pl_['cell'])] = notes
    ras = {}

    def raster(pg):
        if pg not in ras:
            f = f'{RAS}/{plate}_{pg}.npy'
            ras[pg] = np.load(f) if os.path.exists(f) else None
        return ras[pg]

    def truth_note(g):
        h = sym.get(g)
        if not h:
            return None
        pg, sy, st, ce, _ = map(int, g.split('/')[1:])
        tn = tbar.get((pg, sy, st, ce))
        if tn is None:
            return None
        t = onset_f(h.get('onset'))
        for n in tn:
            if t is not None and abs(n[0] - t) < 1e-6 and n[1] == h.get('pitch'):
                return n
        return None

    # ---- 1. levelness
    for v in rec['verdicts']:
        if v['quantity'] != 'page_arc_binding':
            continue
        for r in (v.get('detail') or {}).get('runs') or ():
            s, t = r.get('start'), r.get('stop')
            if not (s and t) or s == t:
                continue
            pg = int(s.split('/')[1])
            if pg not in PAGES[plate]:
                continue
            ns, nt = truth_note(s), truth_note(t)
            if ns is None or nt is None:
                lab = 'unlabelled'
            elif ns[3] and ns[1] == nt[1]:
                lab = 'tie'
            elif not ns[3] and BT.pitch_distance(ns[1], nt[1])[0] == 1:
                lab = 'step_slur'
            else:
                lab = 'other'
            sa = by_id.get(r.get('row'))
            L = lines.get(r.get('home'))
            I = raster(pg)
            if sa is None or L is None or I is None:
                continue
            dd = sa.get('detail') or {}
            tr = dd.get('trace') or [(x, y, y) for x, y in (dd.get('points') or ())]     # the page run's traced ink (its centre line)
            sp = (L[4] - L[0]) / 4.0
            dy = levelness(tr, L, I, sp)
            if dy is None:
                continue
            out['level'][(plate, lab)].append(round(float(dy), 3))
            out.setdefault('level_rows', []).append((plate, lab, s, t, round(float(dy), 3), r.get('status'), r.get('kind'), bool(r.get('guessed_end'))))

    # ---- 2. the chord rule
    stem_of = {}
    for v in rec['verdicts']:
        if v['quantity'] == 'head_stem' and v['outcome'] == 'decided' and v.get('value'):
            stem_of[v['subject']] = v['value']
    by_stem = collections.defaultdict(list)
    for g, sid in stem_of.items():
        by_stem[sid].append(g)

    def page_box(g):
        b = boxes.get(g); c = cells.get('cell/' + '/'.join(g.split('/')[1:5]))
        if not b or not c or 'cell_box' not in c or 'cell_staff_space' not in c:
            return None, None
        cb = c['cell_box']['value']; hs = c['cell_staff_space']['detail']['half_step']
        L = lines.get('staff/' + '/'.join(g.split('/')[1:4]))
        if not L:
            return None, None
        up = 2 * hs / ((L[4] - L[0]) / 4.0)
        n, x, y, w, h = b['value']
        return [cb[0] + x / up, cb[1] + y / up, cb[0] + (x + w) / up, cb[1] + (y + h) / up], (cb, up, (L[4] - L[0]) / 4.0)

    def stem_x(sid, g):
        st = stems.get(sid)
        if st is None:
            return None
        _, fr = page_box(g)
        if fr is None:
            return None
        cb, up, _ = fr
        x, y, w, h = st['value'][:4]
        return cb[0] + (x + w / 2.0) / up

    def side(g, sx):
        pb, fr = page_box(g)
        I = raster(int(g.split('/')[1]))
        if pb is None or I is None or sx is None:
            return None
        sp = fr[2]
        y0, y1 = int(pb[1]), int(pb[3]) + 1
        x0, x1 = int(pb[0] - 0.3 * sp), int(pb[2] + 0.3 * sp) + 1
        sub = I[y0:y1, x0:x1]
        ys, xs = np.nonzero(sub)
        xs = xs + x0
        keep = np.abs(xs - sx) > 0.2 * sp
        if keep.sum() < 3:
            return None
        return 1 if xs[keep].mean() > sx else -1

    def decided_step(g):
        o = pos.get(g)
        if o is None:
            return None
        d = o.get('detail') or {}
        if d.get('head_place_candidates'):
            return None
        return int(round(o['value']))

    judged = {}
    for b in JT.heads:
        if b['plate'] != plate:
            continue
        t = JT.truth.get((plate, b['subj']))
        if not t:
            continue
        cx, cy = (b['box'][0] + b['box'][2]) / 2, (b['box'][1] + b['box'][3]) / 2
        best = None
        for g in pos:
            if int(g.split('/')[1]) != b['page']:
                continue
            pb, fr = page_box(g)
            if pb is None:
                continue
            sp = fr[2]
            gx, gy = (pb[0] + pb[2]) / 2, (pb[1] + pb[3]) / 2
            if abs(gx - cx) < 0.6 * sp and abs(gy - cy) < 0.5 * sp and (best is None or abs(gy - cy) < best[0]):
                best = (abs(gy - cy), g)
        if best:
            judged[best[1]] = t
    for g, o in pos.items():
        d = o.get('detail') or {}
        cands = d.get('head_place_candidates')
        t = judged.get(g)
        role = 'guessed' if cands else ('control' if t and decided_step(g) == t[0] else None)
        if role is None:
            continue
        sid = stem_of.get(g)
        if sid is None:
            out['chord'][(plate, role, 'no stem')] += 1
            continue
        sx = stem_x(sid, g)
        me = side(g, sx)
        nb = []
        for h in by_stem[sid]:
            if h == g:
                continue
            st = decided_step(h)
            if st is None:
                continue
            sh = side(h, sx)
            pa, _ = page_box(g); pbh, _ = page_box(h)
            if pa and pbh:
                ix = max(0, min(pa[2], pbh[2]) - max(pa[0], pbh[0])); iy = max(0, min(pa[3], pbh[3]) - max(pa[1], pbh[1]))
                small = min((pa[2] - pa[0]) * (pa[3] - pa[1]), (pbh[2] - pbh[0]) * (pbh[3] - pbh[1]))
                if small > 0 and ix * iy / small > 0.5:
                    continue            # the same printed head boxed twice: one head, not two
            if me is not None and sh == me:
                nb.append(st)
        if not nb:
            out['chord'][(plate, role, 'no decided neighbour on its side')] += 1
            continue
        if role == 'control':
            hit = any(abs(decided_step(g) - n) <= 1 for n in nb)
            out['chord'][(plate, role, 'rule would strike the RIGHT step' if hit else 'rule keeps it')] += 1
            if hit:
                out['chord_rows'].append((plate, 'CONTROL STRUCK', g, decided_step(g), nb, t and t[2]))
            continue
        left = [c for c in cands if not any(abs(c - n) <= 1 for n in nb)]
        tr = t[0] if t else None
        if tr is not None and tr in cands and tr not in left:
            k = 'struck the RIGHT step'
        elif len(left) == 1 and len(cands) > 1:
            k = 'one left' + ('' if tr is None else (' = right' if left[0] == tr else ' = WRONG'))
        elif len(left) < len(cands):
            k = 'narrowed'
        else:
            k = 'nothing struck'
        out['chord'][(plate, role, k)] += 1
        out['chord_rows'].append((plate, k, g, cands, nb, left, tr))

print('== 1. levelness |dy| (spaces) per plate and population')
for k in sorted(out['level']):
    a = sorted(abs(v) for v in out['level'][k])
    if not a:
        continue
    print(k, 'n=%d' % len(a), 'min %.2f  p10 %.2f  median %.2f  p90 %.2f  max %.2f' % (a[0], a[len(a) // 10], a[len(a) // 2], a[(9 * len(a)) // 10], a[-1]))
    print('   ', a)
print('== 2. the chord rule')
for k in sorted(out['chord']):
    print(k, out['chord'][k])
for r in out['chord_rows']:
    print('  ', r)
json.dump({'level_rows': out.get('level_rows', []), 'chord_rows': out['chord_rows']}, open(os.environ.get('OUT', '/dev/null'), 'w'), default=str)
