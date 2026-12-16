"""ROADMAP 2.563 r2 part B: every rest box refused `rest_has_a_stem` on Sean's Litolff pages 2-3 (the night record's slice; the
movement's 128 need a whole-movement traced export, not run): is a note written from a head box standing on the same ink?"""
import pickle, sys, json
sys.path.insert(0, '.')
from ledger import Page, written, PLATES, overlap
X = pickle.load(open(PLATES['litolff']['x'], 'rb'))
W = written(PLATES['litolff']['xml'])
out = []
for pg in (2, 3):
    P = Page(X, pg)
    for s, g in P.G.items():
        if g['cat'] != 'rest':
            continue
        ref = P.refused(s)
        if not ref or ref['reason'] != 'rest_has_a_stem':
            continue
        b = g['box']
        cen = lambda q: ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
        # a head standing on the SAME ink: its centre within 0.6 space of the rest box's centre across, inside it up and down (a neighbour that only touches its edge does not count)
        u = P.sp.get(tuple(g['key'][:2]), 16.0)
        heads = [h for h, gh in P.G.items() if gh['cat'] == 'notehead' and abs(cen(gh['box'])[0] - cen(b)[0]) <= 0.6 * u and b[1] - 2 <= cen(gh['box'])[1] <= b[3] + 2]
        wr = [h for h in heads if h in W]
        out.append(dict(rest=s, cls=g['cls'], heads=heads, written=[(h, W[h]) for h in wr]))
n = len(out); k = sum(1 for o in out if not o['written'])
print('rest_has_a_stem on pages 2-3: %d; with a note written from a head box centred on the same ink: %d; with none: %d' % (n, n - k, k))
for o in out:
    print(' ', o['rest'], o['cls'], 'heads under it:', len(o['heads']), 'written:', o['written'])
json.dump(out, open('r2_rest_stem.json', 'w'))
