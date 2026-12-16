"""2.574 study step 1: the slit and the fill at every judged head's own place (hollow and black, read and lost). Read only."""
import json, collections, sys, numpy as np
sys.path.insert(0, '.')
import slit as SL
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
import pop2574 as PP
pop, _ = PP.rows()
B = {}
def ink(plate, pg):
    if (plate, pg) not in B:
        B[(plate, pg)] = np.load(S + 'l2573/bin_%s_%d.npy' % (plate, pg)) == 0
    return B[(plate, pg)]
out = []
for r in pop:
    if r['kind'] != 'note' or r['page'] not in ((2, 3) if r['plate'] == 'litolff' else (1,)):
        continue
    sp = r['ink']['px_per_space']; ib = r['ink_box']; cx, cy = (ib[0] + ib[2]) / 2, (ib[1] + ib[3]) / 2
    win = [cx - 0.65 * sp, cy - 0.5 * sp, cx + 0.65 * sp, cy + 0.5 * sp]
    m = ink(r['plate'], r['page'])
    s = SL.slit(m, win, sp)
    out.append(dict(id=r['id'], plate=r['plate'], group=r['group'], hollow=r['value_q'] in (2.0, 3.0), value=r['value_q'], where=r['where'],
                    pitch=r['pitch'], chord=r['chord'], sp=sp, slit=s['slit_sp2'], fill=SL.fill(m, win)))
json.dump(out, open(S + 'l2574/study1.json', 'w'))
for plate in ('litolff', 'brahms'):
    for hol in (True, False):
        for g in ('read', 'lost'):
            v = sorted(o['slit'] for o in out if o['plate'] == plate and o['hollow'] == hol and o['group'] == g)
            if v:
                q = lambda f: v[min(len(v) - 1, int(f * len(v)))]
                print(plate, 'hollow' if hol else 'black', g, len(v), 'slit min/10%%/50%%/90%%/max %.3f %.3f %.3f %.3f %.3f' % (v[0], q(.1), q(.5), q(.9), v[-1]),
                      'zero:', sum(1 for x in v if x == 0))
