"""2.497 finder: stacked hollow chords found from the PAGE'S INK ONLY (no detector box, no record verdict is read here).

What it uses: the 600-dpi binarised page (tools.omr.preprocessing.render_page, the shared reader), and the shared cell map's staff
lines and barlines (staff geometry, not the notehead boxes under test).

The shape: a hollow head is a ring of ink round a small enclosed white lens (its hole). Litolff's staff lines slice a head's hole in two
when the head sits on a line, so two slivers one line apart are ONE head. Heads that share one stem (or, stemless, one column) and
stand at most a fifth apart are one stack; two or more heads in a stack is a site.
"""
import json, gzip, functools, os, sys
import numpy as np
from scipy import ndimage as ndi

ROOT = '/Users/seanjohnson/Desktop/ReEngrave'
CM = {'lit': ROOT + '/library/_shared-records/cell-maps/55d95838e0709b92-dpi600/pages/p%03d.json.gz',
      'brah': ROOT + '/library/_shared-records/cell-maps/be40c09fbd9f55f0-dpi600/pages/p%03d.json.gz'}
DEBUG = []
DEBUGH = []
FILL_MAX = 0.62
LINE_GAP = 5.5
SYM_MIN = 0.3
PARTNER_FILL = 0.8
PARTNER_A = 22
PARTNER_W = 8
PARTNER_DY = 1.3
BLOB_THR = 0.4
HB_MIN = 1.85
LENS_H_MAX = 1.0
LENS_A_MAX = 200
STEM_VWIN = 1.3
ATTACH_MIN = 0.45
SLIVER_H = 0.5
LENS_A_MIN = 30
LENS_W_MIN = 9
HEADER_SP = 8.5
CACHE = '/private/tmp/claude-501/s/939606582134/scratchpad/w/bin/%s%d.npz'


@functools.lru_cache(2)
def ink_page(who, p):
    f = CACHE % (who, p)
    if not os.path.exists(f):
        os.system('python3 /private/tmp/claude-501/s/939606582134/scratchpad/w/render.py %s %d' % (who, p))
    return np.load(f)['ink']


@functools.lru_cache(2)
def rgb_page(who, p):
    return np.load(CACHE % (who, p))['rgb']


@functools.lru_cache(None)
def cmap(who, p):
    d = json.load(gzip.open(CM[who] % p))
    return d['staves'], d['barlines']


def staff_pos(y, L):
    """position in steps (half spaces) from the bottom line, up positive, against five local line centres L (top to bottom)"""
    g = (L[4] - L[0]) / 4.0
    return (L[4] - y) / (g / 2.0)


def local_lines(ink, x, ys, sp, mask_cols=()):
    """each staff line's centre row, read on columns 1.5-4 sp left and right of x (never under the head)"""
    H, W = ink.shape
    cols = [c for c in list(range(int(x - 4 * sp), int(x - 1.5 * sp))) + list(range(int(x + 1.5 * sp), int(x + 4 * sp)))
            if 0 <= c < W and not any(abs(c - m) <= 4 for m in mask_cols)]
    out = []
    for y in ys:
        lo, hi = max(0, int(y - 0.7 * sp)), int(y + 0.7 * sp) + 1
        if len(cols) < 8:
            out.append(float(y)); continue
        prof = ink[lo:hi][:, cols].mean(axis=1)
        m = prof.max()
        if m < 0.5:
            out.append(None); continue
        sel = prof >= 0.6 * m
        r = np.arange(lo, hi)[sel]
        out.append(float(np.average(r, weights=prof[sel])))
    good = [(i, v) for i, v in enumerate(out) if v is not None]
    if len(good) < 2:
        return [float(y) for y in ys]
    (i0, v0), (i1, v1) = good[0], good[-1]
    g = (v1 - v0) / (i1 - i0)
    return [v if v is not None else v0 + (i - i0) * g for i, v in enumerate(out)]


def holes_of(ink, f=1.0):
    """enclosed white components that could be a hollow head's lens (or a sliver of it): returns list of dicts"""
    white = ~ink
    lab, n = ndi.label(white)
    sizes = ndi.sum(white, lab, range(1, n + 1))
    sl = ndi.find_objects(lab)
    out = []
    for i in range(1, n + 1):
        a = int(sizes[i - 1])
        if a < 4 * f * f or a > 260 * f * f:
            continue
        s = sl[i - 1]
        h = s[0].stop - s[0].start
        w = s[1].stop - s[1].start
        if s[0].start == 0 or s[1].start == 0:
            continue
        out.append(dict(a=a, w=w, h=h, x0=s[1].start, x1=s[1].stop, y0=s[0].start, y1=s[0].stop, fill=a / float(w * h), lab=i))
    # centroids
    for o in out:
        sub = lab[o['y0']:o['y1'], o['x0']:o['x1']] == o['lab']
        ys, xs = np.nonzero(sub)
        o['cx'] = o['x0'] + xs.mean(); o['cy'] = o['y0'] + ys.mean()
        r = sub[::-1, ::-1]; o['sym'] = float((sub & r).sum()) / max(1.0, float((sub | r).sum()))
    return out, lab


def vruns(ink):
    """vertical ink run length through every ink pixel (stems are long thin runs)"""
    H, W = ink.shape
    V = np.zeros((H, W), np.int16)
    run = np.zeros(W, np.int16)
    for y in range(H):
        run = np.where(ink[y], run + 1, 0)
        V[y] = run
    # propagate the run length downwards-to-upwards: run length at the END of the run
    out = V.copy()
    for y in range(H - 2, -1, -1):
        m = ink[y] & ink[y + 1]
        out[y] = np.where(m, np.maximum(out[y], out[y + 1]), out[y])
    return out


def find_page(who, p, P=None):
    """returns list of sites; each site = dict(staff, sy, heads=[dict(cx,cy,pos,kind)], stem_x, ...)"""
    P = P or {}
    ink = ink_page(who, p)
    staves, barlines = cmap(who, p)
    sps_ = [(s_['line_ys'][4] - s_['line_ys'][0]) / 4.0 for s_ in staves]
    FP_ = float(np.median(sps_)) / 16.0
    hs, lab = holes_of(ink, FP_)
    V = vruns(ink)
    bl_x = [b['x'] for b in barlines]
    # staff geometry
    st_info = []
    for s in sorted(staves, key=lambda s: s['line_ys'][0]):
        ys = s['line_ys']; sp = (ys[4] - ys[0]) / 4.0
        st_info.append(dict(s=s, ys=ys, sp=sp, top=ys[0], bot=ys[4]))
    def staff_of(cy, cx):
        best = None
        for k, si in enumerate(st_info):
            if not (si['s']['x_start'] - 40 <= cx <= si['s']['x_end'] + 40):
                continue
            d = 0 if si['top'] <= cy <= si['bot'] else min(abs(cy - si['top']), abs(cy - si['bot']))
            if d <= 5.0 * si['sp'] and (best is None or d < best[0]):
                best = (d, k)
        return None if best is None else best[1]
    cand = []
    for o in hs:
        k = staff_of(o['cy'], o['cx'])
        if k is None: continue
        sp = st_info[k]['sp']
        if o['cx'] < st_info[k]['s']['x_start'] + HEADER_SP * sp:
            continue      # clef, key signature and meter stand here: flats and clef loops are holes with a stem too
        if o['h'] > LENS_H_MAX * sp or o['w'] > 1.45 * sp or o['fill'] > 0.9 or o['a'] > LENS_A_MAX * (sp / 16.0) ** 2:
            continue
        o['st'] = k
        o['lens'] = o['sym'] >= SYM_MIN and o['fill'] <= FILL_MAX and o['a'] >= LENS_A_MIN * (sp / 16.0) ** 2 and o['w'] >= LENS_W_MIN * (sp / 16.0)
        cand.append(o)
    # a weaker lens (fill up to PARTNER_FILL) is accepted beside a clear one in the same column: a stack's heads differ in how well the scan kept the slit
    for o in cand:
        o['partner'] = False
        if (not o['lens']) and o['sym'] >= SYM_MIN and o['fill'] <= PARTNER_FILL and o['a'] >= PARTNER_A * (st_info[o['st']]['sp'] / 16.0) ** 2 and o['w'] >= PARTNER_W * (st_info[o['st']]['sp'] / 16.0):
            for q in cand:
                if q is not o and q['st'] == o['st'] and q['lens'] and abs(q['cx'] - o['cx']) <= 0.6 * st_info[o['st']]['sp'] and 0.5 * st_info[o['st']]['sp'] <= abs(q['cy'] - o['cy']) <= PARTNER_DY * st_info[o['st']]['sp']:
                    o['partner'] = True; break
    for o in cand:
        if o['partner']: o['lens'] = True
    # sliver merge across a staff line: two lenses one line apart, same column, belong to one head on that line
    per = {}
    for o in cand: per.setdefault(o['st'], []).append(o)
    heads = []
    for k, L in per.items():
        sp = st_info[k]['sp']
        L.sort(key=lambda o: o['cy'])
        used = set()
        for i, a in enumerate(L):
            if i in used: continue
            mate = None
            for j in range(i + 1, len(L)):
                b = L[j]
                if j in used: continue
                dy = b['cy'] - a['cy']
                if dy > 1.2 * sp: break
                gapy = b['y0'] - a['y1']                  # ink between the two lenses: a staff line is 4-5 px thick, a pair of ring walls is not
                if dy >= 0.3 * sp and dy <= 0.95 * sp and gapy <= LINE_GAP * (sp / 16.0) and a['h'] <= SLIVER_H * sp and b['h'] <= SLIVER_H * sp and abs(b['cx'] - a['cx']) <= 0.6 * sp:
                    mate = j; break
            if mate is not None:
                b = L[mate]; used.add(i); used.add(mate)
                heads.append(dict(fill=0.0, cx=(a['cx'] + b['cx']) / 2, cy=(a['cy'] + b['cy']) / 2, st=k, w=max(a['w'], b['w']), parts=2, area=a['a'] + b['a'],
                                  x0=min(a['x0'], b['x0']), x1=max(a['x1'], b['x1']), y0=a['y0'], y1=b['y1']))
            else:
                used.add(i)
                if not a['lens']: continue
                heads.append(dict(fill=a['fill'], cx=a['cx'], cy=a['cy'], st=k, w=a['w'], parts=1, area=a['a'], x0=a['x0'], x1=a['x1'], y0=a['y0'], y1=a['y1']))
    # stem for each head: the long thin vertical run whose column is within 1.5 sp, at the head's rows
    H_, W_ = ink.shape
    for h in heads:
        sp = st_info[h['st']]['sp']
        h['sp'] = sp
        y0, y1 = int(h['cy'] - STEM_VWIN * sp), int(h['cy'] + STEM_VWIN * sp) + 1
        xa, xb = int(h['cx'] - 1.5 * sp), int(h['cx'] + 1.5 * sp) + 1
        sub = V[y0:y1, max(0, xa):min(W_, xb)]
        cols = sub.max(axis=0)
        # a barline is not a stem
        xs = np.arange(max(0, xa), min(W_, xb))
        ok = (cols >= 2.4 * sp)
        for bx in bl_x:
            ok &= ~(abs(xs - bx) <= 4)
        # width of the column (stem is ~3-5 px; a head's thick ink is not a run this long)
        h['stem_x'] = None; h['cands'] = []
        if ok.any():
            cands = xs[ok]
            groups = np.split(cands, np.where(np.diff(cands) > 1)[0] + 1)
            for g in groups:
                if len(g) <= 8 * (sp / 16.0):
                    h['cands'].append((float(g.mean()), int(g.min()), int(g.max()), float(cols[ok][np.isin(cands, g)].max())))
    # a stem shared by the most heads wins them (a head's nearest stem may be a neighbour's)
    by_staff0 = {}
    for h in heads: by_staff0.setdefault(h['st'], []).append(h)
    for k, L in by_staff0.items():
        allc = sorted({round(c[0]) for h in L for c in h['cands']})
        votes = []
        for xc in allc:
            mem = [h for h in L if any(abs(c[0] - xc) <= 3 for c in h['cands'])]
            votes.append((len(mem), xc, mem))
        for n_, xc, mem in sorted(votes, key=lambda v: (-v[0], v[1])):
            for h in mem:
                if h['stem_x'] is None:
                    c = min((c for c in h['cands'] if abs(c[0] - xc) <= 3), key=lambda c: abs(c[0] - xc))
                    h['stem_x'] = c[0]; h['sx0'] = c[1]; h['sx1'] = c[2]; h['stem_len'] = c[3]
    # the owner of a stack is the staff the STEM runs through (heads on ledger lines sit nearer the next staff than their own)
    for h in heads:
        if h['stem_x'] is None: continue
        col = ink[:, h['sx0']:h['sx1'] + 1].any(axis=1)
        sp0 = h['sp']
        yc = int(h['cy']); lo = yc; hi = yc; gap = 0
        while lo > yc - 9 * sp0 and lo > 0 and gap <= 2:
            lo -= 1; gap = 0 if col[lo] else gap + 1
        gap = 0
        while hi < yc + 9 * sp0 and hi < H_ - 1 and gap <= 2:
            hi += 1; gap = 0 if col[hi] else gap + 1
        best = None
        for k2, si2 in enumerate(st_info):
            if not (si2['s']['x_start'] - 40 <= h['cx'] <= si2['s']['x_end'] + 40): continue
            ov = min(hi, si2['bot'] + 0.5 * si2['sp']) - max(lo, si2['top'] - 0.5 * si2['sp'])
            if ov > 0 and (best is None or ov > best[0]): best = (ov, k2)
        if best is not None and best[0] >= 1.0 * h['sp']:
            h['st'] = best[1]; h['sp'] = st_info[best[1]]['sp']
    DEBUGH.extend(heads)
    # group into stacks (by the stem the heads share)
    by_staff = {}
    for h in heads: by_staff.setdefault(h['st'], []).append(h)
    first = {}
    for si in st_info:
        sy_ = si['s']['system_index']; first[sy_] = min(first.get(sy_, 10 ** 9), si['s']['staff_index'])
    out = []
    for k, L in by_staff.items():
        si = st_info[k]; sp = si['sp']
        stem = [h for h in L if h['stem_x'] is not None]
        cl = []
        for h in sorted(stem, key=lambda h: h['stem_x']):
            if cl and abs(cl[-1][-1]['stem_x'] - h['stem_x']) <= 3.5:
                cl[-1].append(h)
            else:
                cl.append([h])
        stemclusters = []
        for c in cl:
            c.sort(key=lambda h: h['cy'])
            chain = [c[0]]
            for h in c[1:]:
                if h['cy'] - chain[-1]['cy'] <= 3.6 * sp:
                    chain.append(h)
                else:
                    stemclusters.append(chain); chain = [h]
            stemclusters.append(chain)
        runs = []
        for chain0 in stemclusters:
            cx0 = float(np.mean([h['cx'] for h in chain0]))
            sx0_ = chain0[0]['stem_x']
            lines0 = local_lines(ink, cx0, si['ys'], sp, mask_cols=[sx0_])
            g0 = (lines0[4] - lines0[0]) / 4.0
            lrows0 = set()
            for m in range(-5, 10):
                ly = lines0[0] + m * g0
                for dy in range(-3, 4): lrows0.add(int(round(ly)) + dy)
            cur = [chain0[0]]
            for h in chain0[1:]:
                a = cur[-1]
                attached = (h['cy'] - a['cy']) <= 0.75 * sp
                if not attached:
                    best_f = 0.0
                    for side in (-1, 1):
                        xs_ = (chain0[0].get('sx1', sx0_ + 2) + 1, chain0[0].get('sx1', sx0_ + 2) + 1 + int(1.2 * sp)) if side > 0 else (chain0[0].get('sx0', sx0_ - 2) - 1 - int(1.2 * sp), chain0[0].get('sx0', sx0_ - 2) - 1)
                        ya, yb = int(a['cy']), int(h['cy'])
                        rows = [y for y in range(ya, yb + 1) if y not in lrows0]
                        if len(rows) < 3: continue
                        best_f = max(best_f, float(ink[rows][:, xs_[0]:xs_[1]].mean()))
                    attached = best_f >= ATTACH_MIN
                if attached: cur.append(h)
                else:
                    runs.append(cur); cur = [h]
            runs.append(cur)
        for chain in runs:
            cx = float(np.mean([h['cx'] for h in chain])); cy = float(np.mean([h['cy'] for h in chain]))
            sx = chain[0]['stem_x']
            lines = local_lines(ink, cx, si['ys'], sp, mask_cols=[sx])
            g = (lines[4] - lines[0]) / 4.0
            lrows = set()
            for m in range(-5, 10):
                ly = lines[0] + m * g
                for dy in range(-3, 4): lrows.add(int(round(ly)) + dy)
            ext = {}
            for side in (-1, 1):
                ext[side] = blob_extent(ink, sx, side, sp, cy, lrows, chain[0].get('sx0', sx - 2), chain[0].get('sx1', sx + 2))
            n_h = len(chain)
            how = None; n = n_h; steps = None
            for h in chain: h['pos'] = staff_pos(h['cy'], lines)
            if n_h >= 2:
                how = 'holes'
                steps = [int(round(chain[i]['pos'] - chain[i + 1]['pos'])) for i in range(n_h - 1)]
            else:
                eL, eR = ext[-1], ext[1]
                one = max((e for e in (eL, eR) if e), key=lambda e: e[1] - e[0], default=None)
                hb = (one[1] - one[0]) / sp if one else 0
                two_sided = bool(eL and eR and (eL[1] - eL[0]) >= 0.8 * sp and (eR[1] - eR[0]) >= 0.8 * sp)
                if two_sided:
                    u0, u1 = min(eL[0], eR[0]), max(eL[1], eR[1])
                    if (u1 - u0) / sp <= 2.1 and abs(((eL[0] + eL[1]) - (eR[0] + eR[1])) / 2.0) >= 0.2 * sp:
                        how = 'two_sided'; n = 2; steps = [1]
                if how is None and hb >= HB_MIN:
                    how = 'height'; n = 2 if hb < 3.3 else 3
                    steps = [max(1, int(round((hb * sp - 1.25 * sp) / (sp / 2.0))))] if n == 2 else [2, 2]
            DEBUG.append(dict(p=p, cx=cx, cy=cy, sx=sx, ext=ext, n_h=n_h, how=how, sp=sp))
            if how is None:
                continue
            x0 = min(h['x0'] for h in chain); x1 = max(h['x1'] for h in chain)
            y0 = min(h['y0'] for h in chain); y1 = max(h['y1'] for h in chain)
            for e in ext.values():
                if e: y0 = min(y0, e[0]); y1 = max(y1, e[1])
            out.append(dict(page=p, staff_k=k, system=si['s']['system_index'], staff_page=si['s']['staff_index'],
                            staff=si['s']['staff_index'] - first[si['s']['system_index']], stemmed=True, how=how,
                            stem_x=sx, n=n, x0=x0, x1=x1, y0=y0, y1=y1, cx=cx, cy=cy, sp=sp, lines=lines, steps=steps,
                            heads=[dict(cx=h['cx'], cy=h['cy'], pos=h['pos'], parts=h['parts'], w=h['w'], fill=h['fill']) for h in chain]))
    # stemless wholes: wide holes in one column (no stem within 1.5 sp)
    for k, L in by_staff.items():
        si = st_info[k]; sp = si['sp']
        nost = sorted([h for h in heads if h['st'] == k and h['stem_x'] is None and h['w'] >= 0.55 * sp], key=lambda h: (h['cx'], h['cy']))
        used = set()
        for i, a in enumerate(nost):
            if i in used: continue
            chain = [a]
            for j2 in range(i + 1, len(nost)):
                b = nost[j2]
                if j2 in used: continue
                if abs(b['cx'] - a['cx']) <= 0.6 * sp and 0.3 * sp <= b['cy'] - chain[-1]['cy'] <= 2.1 * sp:
                    chain.append(b); used.add(j2)
            if len(chain) >= 2:
                chain.sort(key=lambda h: h['cy'])
                cx = float(np.mean([h['cx'] for h in chain]))
                lines = local_lines(ink, cx, si['ys'], sp)
                for h in chain: h['pos'] = staff_pos(h['cy'], lines)
                out.append(dict(page=p, staff_k=k, system=si['s']['system_index'], staff_page=si['s']['staff_index'],
                                staff=si['s']['staff_index'] - first[si['s']['system_index']], stemmed=False, how='holes_stemless', stem_x=None, n=len(chain),
                                x0=min(h['x0'] for h in chain), x1=max(h['x1'] for h in chain), y0=min(h['y0'] for h in chain), y1=max(h['y1'] for h in chain),
                                cx=cx, cy=float(np.mean([h['cy'] for h in chain])), sp=sp, lines=lines,
                                steps=[int(round(chain[i]['pos'] - chain[i + 1]['pos'])) for i in range(len(chain) - 1)],
                                heads=[dict(cx=h['cx'], cy=h['cy'], pos=h['pos'], parts=h['parts'], w=h['w']) for h in chain]))
    return out


def blob_extent(ink, sx, side, sp, y_seed, lrows, sx0, sx1):
    """rows of the ink attached to the stem on one side, contiguous from the seed row (staff / ledger line rows are wild: they cross everything).
    returns (ytop, ybot) or None"""
    H, W = ink.shape
    c0 = (sx1 + 1) if side > 0 else (sx0 - 1)
    nw = int(round(1.7 * sp))
    def width(y):
        """ink pixels in the head window beside the stem, a white gap (a hollow head's slit) up to 5 px is read across"""
        if y < 0 or y >= H: return 0
        w = 0; gap = 0
        for x in range(c0, c0 + side * nw, side):
            if not (0 <= x < W): break
            if ink[y, x]:
                w += 1; gap = 0
            else:
                gap += 1
                if gap > (3 if w == 0 else 5): break
        return w
    thr = BLOB_THR * sp
    ys = int(round(y_seed))
    # the seed row may be a hole row (white): look within +-0.5 sp for an attached row
    seed = None
    for d in range(0, int(0.6 * sp) + 1):
        for yy in (ys - d, ys + d):
            if width(yy) >= thr and yy not in lrows: seed = yy; break
        if seed is not None: break
    if seed is None: return None
    def grow(step):
        y = seed; last = seed; gap = 0
        while True:
            y += step
            if y < 0 or y >= H: break
            if width(y) >= thr: last = y; gap = 0
            elif y in lrows: gap += 1
            else:
                gap += 1
                if gap > 3: break
            if gap > 6: break
        return last
    return (grow(-1), grow(1))


if __name__ == '__main__':
    who, p = sys.argv[1], int(sys.argv[2])
    ss = find_page(who, p)
    print(len(ss))
    for s in ss[:40]:
        print(s['system'], s['staff'], s['n'], s['steps'], round(s['cx']), round(s['cy']), s['stemmed'])


def narrow(site):
    """the narrow part of a site: the maximal run of consecutive heads each at most a fourth (3 steps) and at least a second (1 step) from the next.
    returns dict(kind, interval, n_narrow, run) or None. interval: 1 second, 2 third, 3 fourth (the smallest gap in the run decides the class)"""
    st = site['steps']; best = None; i = 0
    while i < len(st):
        if 1 <= st[i] <= 3:
            j = i
            while j + 1 < len(st) and 1 <= st[j + 1] <= 3: j += 1
            run = st[i:j + 1]
            if best is None or len(run) > len(best[1]): best = (i, run)
            i = j + 1
        else:
            i += 1
    if best is None:
        return None
    return dict(first=best[0], run=best[1], n_narrow=len(best[1]) + 1, interval=min(best[1]))
