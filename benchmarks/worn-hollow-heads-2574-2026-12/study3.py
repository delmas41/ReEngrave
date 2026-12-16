"""2.574 study step 3: each judged head's stem by ink, where the head sits on it, how far its ink stands from the stem, and its slit
(the four-sides measure, 0.6 sp) at its own place. Hollow against black, read and lost. Read only. -> SCR/l2574/study3.json"""
import json, sys, collections, numpy as np
sys.path.insert(0, '.')
import slit as SL, pop2574 as PP, stems as ST
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
B = {}
def ink(plate, pg):
    if (plate, pg) not in B: B[(plate, pg)] = np.load(S + 'l2573/bin_%s_%d.npy' % (plate, pg)) == 0
    return B[(plate, pg)]
def gap_to_stem(m, st, cx, cy, sp):
    """white px between the stem's edge and the head's nearest ink, along the head's middle rows (smallest over rows), in sp"""
    best = None
    for y in range(int(cy - 0.3 * sp), int(cy + 0.3 * sp) + 1):
        if cx < st['x']:
            xs = range(st['x0'] - 1, int(cx - 0.9 * sp), -1)
        else:
            xs = range(st['x1'] + 1, int(cx + 0.9 * sp))
        n = 0
        for x in xs:
            if m[y, x]: break
            n += 1
        else:
            continue
        best = n if best is None else min(best, n)
    return None if best is None else round(best / sp, 2)
pop, drop = PP.rows()
out = []
for r in pop:
    sp, cx, cy = r['sp'], r['cx'], r['cy']; m = ink(r['plate'], r['page'])
    win = [cx - 0.65 * sp, cy - 0.5 * sp, cx + 0.65 * sp, cy + 0.5 * sp]
    sl = SL.slit(m, win, sp, sides=0.6)
    cand = ST.stems_in(m, [cx - 1.4 * sp, cy - 6 * sp, cx + 1.4 * sp, cy + 6 * sp], sp)
    cand = [s for s in cand if s['yt'] - 0.8 * sp <= cy <= s['yb'] + 0.8 * sp and abs(s['x'] - cx) >= 0.25 * sp]
    st = min(cand, key=lambda s: abs(s['x'] - cx)) if cand else None
    o = dict(id=r['id'], plate=r['plate'], page=r['page'], group=r['group'], hollow=r['hollow'], value=r['value_q'], where=r['where'],
             pitch=r['pitch'], chord=r['chord'], second=r['second_mate'], slit=sl['slit_sp2'], slit_ext=sl['ext'], fill=SL.fill(m, win), sp=sp,
             cx=cx, cy=cy)
    if st:
        o.update(stem_dx=round((st['x'] - cx) / sp, 2), stem_len=round((st['yb'] - st['yt']) / sp, 2),
                 end_near=round(min(abs(cy - st['yt']), abs(cy - st['yb'])) / sp, 2), end_far=round(max(abs(cy - st['yt']), abs(cy - st['yb'])) / sp, 2),
                 gap=gap_to_stem(m, st, cx, cy, sp), stem=[st['x0'], st['yt'], st['x1'], st['yb']])
        if sl['ext']:
            e = sl['ext']; o['slit_dx'] = round((st['x'] - (e[0] + e[2]) / 2) / sp, 2)
    out.append(o)
json.dump(out, open(S + 'l2574/study3.json', 'w'))
def q(v):
    v = sorted(x for x in v if x is not None)
    if not v: return '-'
    f = lambda p: v[min(len(v) - 1, int(p * len(v)))]
    return 'n%d min %.2f 10%% %.2f med %.2f 90%% %.2f max %.2f' % (len(v), v[0], f(.1), f(.5), f(.9), v[-1])
for plate in ('litolff', 'brahms'):
    for hol in (True, False):
        for g in ('read', 'lost'):
            sel = [o for o in out if o['plate'] == plate and o['hollow'] == hol and o['group'] == g]
            if not sel: continue
            print('==', plate, 'hollow' if hol else 'black', g, len(sel), 'no stem:', sum('stem_dx' not in o for o in sel))
            for k in ('slit', 'fill', 'stem_dx', 'gap', 'end_near', 'end_far', 'stem_len'):
                print('   ', k, q([abs(o[k]) if k == 'stem_dx' and o.get(k) is not None else o.get(k) for o in sel]))
