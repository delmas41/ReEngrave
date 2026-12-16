"""2.574 study step 2: the slit with and without the four-sides test, at every judged head's own place. Read only."""
import json, sys, numpy as np
sys.path.insert(0, '.')
import slit as SL, pop2574 as PP
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
B = {}
def ink(plate, pg):
    if (plate, pg) not in B: B[(plate, pg)] = np.load(S + 'l2573/bin_%s_%d.npy' % (plate, pg)) == 0
    return B[(plate, pg)]
pop, drop = PP.rows()
sides = [float(a) for a in sys.argv[1:]] or [0.6, 0.75, 1.0]
res = []
for r in pop:
    sp = r['sp']; win = [r['cx'] - 0.65 * sp, r['cy'] - 0.5 * sp, r['cx'] + 0.65 * sp, r['cy'] + 0.5 * sp]
    m = ink(r['plate'], r['page'])
    res.append(dict(id=r['id'], plate=r['plate'], group=r['group'], hollow=r['hollow'], where=r['where'], pitch=r['pitch'],
                    s={str(sd): SL.slit(m, win, sp, sides=sd)['slit_sp2'] for sd in sides}, fill=SL.fill(m, win)))
json.dump(res, open(S + 'l2574/study2.json', 'w'))
for sd in sides:
    for plate in ('litolff', 'brahms'):
        h = sorted(o['s'][str(sd)] for o in res if o['plate'] == plate and o['hollow'])
        b = sorted(o['s'][str(sd)] for o in res if o['plate'] == plate and not o['hollow'])
        for t in (0.03, 0.05, 0.08, 0.1):
            print(sd, plate, 't=%.2f hollow>=t %d/%d  black>=t %d/%d' % (t, sum(v >= t for v in h), len(h), sum(v >= t for v in b), len(b)))
