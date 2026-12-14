"""2.505 step 0(c): every written head on Sean's answered bars (night 12-13, tag-all export), its written step, Sean's step, the box
centre, and candidate INK measures read off the page raster (no detector box beyond 'where to look').
Rows -> heads.pkl. READ ONLY."""
import sys, json, re, pickle, gzip, collections
import numpy as np
from scipy import ndimage as ndi
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a680dbac47e69d171')
P = '/private/tmp/claude-501/s/939606582134/scratchpad/p505/'
W = '/private/tmp/claude-501/s/939606582134/scratchpad/w/'
ROOT = '/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/'
RANK = ROOT + 'overnight-20261213-night/compare/rank/'
CM = {'litolff': ROOT + 'cell-maps/55d95838e0709b92-dpi600/pages/p%03d.json.gz',
      'brahms': ROOT + 'cell-maps/be40c09fbd9f55f0-dpi600/pages/p%03d.json.gz'}
RAST = {('litolff', 2): W + 'bin/lit2.npz', ('litolff', 3): W + 'bin/lit3.npz', ('brahms', 1): P + 'brah1.npz'}
IDX = {'litolff': P + 'lit_idx.pkl', 'brahms': P + 'bra_idx.pkl'}
L = 'CDEFGAB'
CELLS = {}


def dia(p):
    m = re.match(r'([A-G])([#b]*)(-?\d+)$', p)
    return int(m.group(3)) * 7 + L.index(m.group(1)) if m else None


def host_pitch(p):
    """lane_report spelling: E5, E-15 (Eb5), E15 (E#5)"""
    if not p: return None
    m = re.match(r'([A-G])(-?1)?(\d)$', p)
    if not m: return None
    a = {'-1': 'b', '1': '#', None: ''}[m.group(2)]
    return m.group(1) + a + m.group(3)


def frac(s):
    if '/' in s:
        a, b = s.split('/'); return float(a) / float(b)
    return float(s)


def local_lines(ink, x, ys, sp, x_excl):
    """five line centres read on columns 1.5-4 sp either side of x (never under the head)"""
    H, Wd = ink.shape
    cols = [c for c in list(range(int(x - 4 * sp), int(x - 1.5 * sp))) + list(range(int(x + 1.5 * sp), int(x + 4 * sp)))
            if 0 <= c < Wd and not (x_excl[0] - 2 <= c <= x_excl[1] + 2)]
    out = []
    for y in ys:
        lo, hi = max(0, int(y - 0.6 * sp)), int(y + 0.6 * sp) + 1
        prof = ink[lo:hi][:, cols].mean(axis=1) if cols else None
        if prof is None or prof.max() < 0.5:
            out.append(float(y)); continue
        sel = prof >= 0.6 * prof.max()
        r = np.arange(lo, hi)[sel]
        out.append(float(np.average(r, weights=prof[sel])))
    return out


def pos_of(y, LL):
    """steps down from the top line"""
    hs = (LL[4] - LL[0]) / 8.0
    return (y - LL[0]) / hs


def holes(ink, box, sp, LL, reach=0.6):
    """white lenses enclosed by ink near the box (box x-range, rows widened by `reach` sp); pieces either side of one line merged"""
    x0, y0, x1, y1 = box
    rx0, rx1 = int(x0 - 0.2 * sp), int(x1 + 0.2 * sp) + 1
    ry0, ry1 = int(y0 - reach * sp), int(y1 + reach * sp) + 1
    reg = ink[ry0:ry1, rx0:rx1]
    hl = ndi.binary_fill_holes(reg) & ~reg
    lab, n = ndi.label(hl)
    f = []
    for i, sl in enumerate(ndi.find_objects(lab), 1):
        hh, ww = (sl[0].stop - sl[0].start), (sl[1].stop - sl[1].start)
        area = (lab[sl] == i).sum()
        if area < 0.03 * sp * sp or hh > 0.9 * sp or ww > 1.3 * sp:
            continue
        ys, xs = np.nonzero(lab[sl] == i)
        cx = rx0 + sl[1].start + xs.mean() + .5
        if not (x0 <= cx <= x1):
            continue
        f.append(dict(cx=cx, y0=ry0 + sl[0].start, y1=ry0 + sl[0].stop, area=area))
    f.sort(key=lambda t: t['y0'])
    out = []
    for h in f:
        if out:
            a = out[-1]
            gap = h['y0'] - a['y1']
            line = [ly for ly in LL if a['y1'] - 1 <= ly <= h['y0'] + 1]
            if gap <= 0.45 * sp and (line or gap <= 2) and (h['y1'] - a['y0']) <= 1.15 * sp:
                out[-1] = dict(cx=(a['cx'] + h['cx']) / 2, y0=a['y0'], y1=h['y1'], area=a['area'] + h['area'], pieces=a.get('pieces', 1) + 1)
                continue
        out.append(dict(h, pieces=1))
    for h in out:
        h['cy'] = (h['y0'] + h['y1']) / 2.0
    return out


def ink_rows(ink, box, sp, LL, reach=0.6):
    """the head's ink, centre columns (middle half of the box width, so no stem), rows widened by `reach`: the run of inked rows that
    holds the box centre, staff-line rows counted as ink only where the ink of that row stays inside the head columns"""
    x0, y0, x1, y1 = box
    w = x1 - x0
    c0, c1 = int(x0 + 0.25 * w), int(x1 - 0.25 * w) + 1
    ry0, ry1 = int(y0 - reach * sp), int(y1 + reach * sp) + 1
    col = ink[ry0:ry1, c0:c1].mean(axis=1) >= 0.5
    cy = int((y0 + y1) / 2) - ry0
    if not (0 <= cy < len(col)) or not col[cy]:
        # nearest inked row
        idx = np.nonzero(col)[0]
        if not len(idx): return None
        cy = idx[np.argmin(abs(idx - cy))]
    a = cy
    while a > 0 and col[a - 1]: a -= 1
    b = cy
    while b < len(col) - 1 and col[b + 1]: b += 1
    return (ry0 + a, ry0 + b + 1)


def main(plate, pages):
    S = json.load(open(RANK + plate + '.tag-all.symbols.json'))
    items = json.load(open(P + 'night_items.json'))[plate]
    by, vby = pickle.load(open(IDX[plate], 'rb'))
    hosts = collections.defaultdict(list)
    for h in S['hosts']:
        if h['kind'] == 'note' and h.get('rg') and h['page'] in pages:
            p = h['rg'].split('/')
            hosts[(int(p[1]), int(p[2]), int(p[3]), int(p[4]))].append(h)
    rows = []
    used = set()
    for it in items:
        if it['kind'] != 'pitch' or it['verdict'] not in ('right', 'wrong') or it['page'] not in pages:
            continue
        if not it['got'] or it['got'] == 'a rest':
            continue
        key = (it['page'], it['system'], it['staff'], it['cell'])
        t = float(it['sub'].split()[1])
        cand = [h for h in hosts[key] if host_pitch(h['pitch']) == it['got'] and abs(frac(h['onset']) - t) < 1e-6 and h['rg'] not in used]
        if not cand:
            cand = [h for h in hosts[key] if host_pitch(h['pitch']) == it['got'] and h['rg'] not in used]
        if not cand:
            rows.append(dict(item=it, host=None)); continue
        h = cand[0]; used.add(h['rg'])
        mates = [o for o in hosts[key] if o is not h and o['onset'] == h['onset'] and o['voice'] == h['voice']]
        rows.append(dict(item=it, host=h, mates=mates))
    # geometry
    out = []
    cache = {}
    for page in pages:
        CELLS[(plate, page)] = {(c['v']['system_index'], c['v']['staff_index'], c['v']['measure_index']): c['v']
                                for c in json.load(gzip.open(CM[plate] % page))['cells']}
    for r in rows:
        h = r['host']
        if h is None:
            out.append(r); continue
        page = h['page']
        if page not in cache:
            cache[page] = (np.load(RAST[(plate, page)])['ink'], json.load(gzip.open(CM[plate] % page))['staves'])
        ink, staves = cache[page]
        g = h['rg']
        pr = [o for o in by.get(g, []) if o['quantity'] == 'notehead_staff_position']
        cl = [o for o in by.get(g, []) if o['quantity'] == 'notehead_class']
        pv = [v for v in vby.get(g, []) if v['quantity'] == 'pitch']
        r['pos_row'] = (pr[-1]['value'], pr[-1].get('detail')) if pr else None
        r['cls'] = cl[-1]['value'] if cl else None
        r['pitch_v'] = (pv[-1]['value'], pv[-1]['reason'], pv[-1].get('detail')) if pv else None
        sysi, sti = int(g.split('/')[2]), int(g.split('/')[3])
        box = [float(v) for v in h['box']]
        cx, cyb = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        cand = [s for s in staves if s['system_index'] == sysi]
        st = min(cand, key=lambda s: abs((s['line_ys'][0] + s['line_ys'][4]) / 2 - cyb))
        sp = (st['line_ys'][4] - st['line_ys'][0]) / 4.0
        # the record's own grid: the cell's localized lines (cell map), page px
        gl = {}
        for s_ in staves:
            if s_['system_index'] == sysi: gl.setdefault(sysi, []).append(s_['staff_index'])
        gidx = sorted(gl[sysi])[sti]
        cv = CELLS[(plate, page)].get((sysi, gidx, int(g.split('/')[4])))
        if cv is not None:
            y0c = cv['bbox_page_px']['$t'][1]; upc = cv['upscale_factor']
            LL = [y0c + v / upc for v in cv['staff_line_ys_canonical']]
        else:
            LL = local_lines(ink, cx, st['line_ys'], sp, (box[0], box[2]))
        r['grid'] = 'cell' if cv is not None else 'local'
        r['sp'] = sp
        r['LL'] = LL
        r['box_pos'] = pos_of(cyb, LL)
        hs = holes(ink, box, sp, LL)
        r['holes'] = [(round(pos_of(x['cy'], LL), 2), round(x['cx'] - cx, 1), x['pieces'], int(x['area'])) for x in hs]
        r['holes_y'] = [(round(pos_of(x['y0'], LL), 2), round(pos_of(x['y1'], LL), 2)) for x in hs]
        ir = ink_rows(ink, box, sp, LL)
        r['ink_rows'] = ir
        r['ink_pos'] = pos_of((ir[0] + ir[1]) / 2, LL) if ir else None
        r['ink_h_sp'] = (ir[1] - ir[0]) / sp if ir else None
        out.append(r)
    return out


if __name__ == '__main__':
    res = {}
    for plate, pages in (('litolff', (2, 3)), ('brahms', (1,))):
        try:
            res[plate] = main(plate, pages)
            print(plate, len(res[plate]))
        except FileNotFoundError as e:
            print('skip', plate, e)
    pickle.dump(res, open(P + 'heads.pkl', 'wb'))
