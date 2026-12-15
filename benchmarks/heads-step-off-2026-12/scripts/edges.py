import json, sys, numpy as np
from PIL import Image
sys.path.insert(0, 'probe')
from measure import local_lines, pos_of, TOP
def edges(B, box, lines, sp):
    x0, y0, x1, y1 = box
    L = local_lines(B, x0 - 1.6 * sp, x0 - 0.25 * sp, lines, sp)
    R = local_lines(B, x1 + 0.25 * sp, x1 + 1.6 * sp, lines, sp)
    loc = [(a + b) / 2 for a, b in zip(L, R)] if (L and R) else (L or R)
    if loc is None: return None
    hs = (loc[-1] - loc[0]) / 8.0
    w = x1 - x0
    # per column in the middle half: the ink run through the box centre row band; head top = median of run tops, bottom likewise
    tops, bots = [], []
    cyc = (y0 + y1) / 2
    for x in range(int(x0 + 0.3 * w), int(x1 - 0.3 * w) + 1):
        col = B[:, x]
        # nearest ink row to the box centre
        ys = [y for y in range(int(y0 - 0.5 * sp), int(y1 + 0.5 * sp)) if col[y]]
        if not ys: continue
        c = min(ys, key=lambda y: abs(y - cyc))
        a = c
        while col[a - 1]: a -= 1
        b = c
        while col[b + 1]: b += 1
        tops.append(a); bots.append(b + 1)
    if not tops: return dict(why='no_ink')
    top, bot = float(np.median(tops)), float(np.median(bots))
    return dict(loc0=round(loc[0], 1), hs=round(hs, 2), top_hs=round((top - loc[0]) / hs, 2), bot_hs=round((bot - loc[0]) / hs, 2),
                mid=round(((top + bot) / 2 - loc[0]) / hs, 2), h=round((bot - top) / hs, 2))
trace, pagedir = sys.argv[1], sys.argv[2]
pages = {}
for n, r in enumerate(json.load(open(trace))):
    it = r['item']; clef = (r['clef'] or [{}])[0].get('value')
    if it['page'] not in pages:
        pages[it['page']] = (np.asarray(Image.open('%s/page%d.png' % (pagedir, it['page'])).convert('L')) < 128)
    B = pages[it['page']]; lines = r['lines'][0]['value']; sp = (lines[-1] - lines[0]) / 4.0
    tp = pos_of(it['truth'], clef) if clef in TOP else None; gp = pos_of(it['got'], clef) if clef in TOP else None
    for w in r['written']:
        box = w['box'][0]['detail']['bbox_page_px']
        print('%02d' % n, it['where'], it['sub'].split()[1], 'T', tp, 'G', gp, 'g%d' % w['glyph'][4], w['box'][0]['value'][0][8:], 'rec', round(w['pos'][0]['value'], 2), edges(B, box, lines, sp))
