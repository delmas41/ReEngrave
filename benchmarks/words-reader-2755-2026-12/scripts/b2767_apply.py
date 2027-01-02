"""Run the built function on every saved accidental row's strokes: which readings change (switch ON against unset)."""
import pickle, sys, os
import numpy as np
sys.path.insert(0, os.getcwd())
from tools.omr.staged import gather as G, accidental_family as AF
W = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/'
ALL = 'lit03 lit45 lit69 bra01 bra35 bra78 bra1314 bra1819 bra2425'.split()
tot = ch = flats = 0
for n in ALL:
    for o in pickle.load(open(W + n + '.cells.pkl', 'rb')):
        if 'fam' not in o:
            continue
        ox, oy = o['origin']
        img = np.full((oy + o['crop'].shape[0], ox + o['crop'].shape[1]), 255, np.uint8)
        img[oy:, ox:] = o['crop']
        os.environ.pop(AF.BROKEN_SHARP_ENV, None)
        a = G._family_row_on(o['res'], o['cls'], o['box'], set(o['blocked']), o['rivals'], o['sp'], img)
        os.environ[AF.BROKEN_SHARP_ENV] = '1'
        b = G._family_row_on(o['res'], o['cls'], o['box'], set(o['blocked']), o['rivals'], o['sp'], img)
        tot += 1; flats += a['why'] == 'one_stem_with_a_bowl'
        if (a['type'], a['why']) != (b['type'], b['why']):
            ch += 1; print(n, o['subject'], o['cls'], a['type'], '->', b['type'], b['features'])
print('rows', tot, 'flats', flats, 'changed', ch)
