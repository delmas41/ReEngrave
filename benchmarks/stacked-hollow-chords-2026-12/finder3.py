"""2.497 finder v3 (ink only): stem -> the ink attached beside it -> a blob tall enough for two heads, with a hollow head's white inside.
Hollow evidence: enclosed white slivers (holes) inside the blob or, failing that, a white share of the blob window.  Nothing here reads a detector box."""
import numpy as np
from scipy import ndimage as ndi
import finder as F

HEADER_SP = 8.5

def find_page(who, p):
    ink = F.ink_page(who, p)
    staves, barlines = F.cmap(who, p)
    H, W = ink.shape
    V = F.vruns(ink)
    hs, lab = F.holes_of(ink)
    # relaxed holes for hollow evidence only
    bl_x = [b['x'] for b in barlines]
    st_info = []
    for s in sorted(staves, key=lambda s: s['line_ys'][0]):
        ys = s['line_ys']; sp = (ys[4] - ys[0]) / 4.0
        st_info.append(dict(s=s, ys=ys, sp=sp, top=ys[0], bot=ys[4]))
    first = {}
    for si in st_info:
        sy_ = si['s']['system_index']; first[sy_] = min(first.get(sy_, 10 ** 9), si['s']['staff_index'])
    out = []
    for k, si in enumerate(st_info):
        s = si['s']; sp = si['sp']
        ya, yb = int(si['top'] - 5.5 * sp), int(si['bot'] + 5.5 * sp)
        xa, xb = int(s['x_start'] + HEADER_SP * sp), int(s['x_end'])
        # nearest-staff ownership: this staff owns rows closer to it than to a neighbour staff
        def owns(y):
            d = 0 if si['top'] <= y <= si['bot'] else min(abs(y - si['top']), abs(y - si['bot']))
            for o in st_info:
                if o is si: continue
                if not (o['s']['x_start'] - 40 <= (xa + xb) / 2 <= o['s']['x_end'] + 40): continue
                d2 = 0 if o['top'] <= y <= o['bot'] else min(abs(y - o['top']), abs(y - o['bot']))
                if d2 < d: return False
            return True
        sub = V[ya:yb, xa:xb]
        colmax = sub.max(axis=0)
        ok = colmax >= 2.6 * sp
        xs = np.arange(xa, xb)
        for bx in bl_x: ok &= ~(abs(xs - bx) <= 5)
        if not ok.any(): continue
        cands = xs[ok]
        groups = np.split(cands, np.where(np.diff(cands) > 1)[0] + 1)
        for g in groups:
            if len(g) > 9: continue        # a wider vertical mass is not a stem (clef, brace, heavy barline)
            sx0, sx1 = int(g.min()), int(g.max()); sx = (sx0 + sx1) / 2.0
            col = ink[ya:yb, sx0:sx1 + 1].any(axis=1)
            # longest vertical run of this stem column inside the band
            idx = np.where(col)[0]
            if not len(idx): continue
            runs = np.split(idx, np.where(np.diff(idx) > 2)[0] + 1)
            run = max(runs, key=len)
            stem_top, stem_bot = ya + int(run[0]), ya + int(run[-1])
            lines = F.local_lines(ink, sx, si['ys'], sp, mask_cols=[sx])
            gsp = (lines[4] - lines[0]) / 4.0
            lrows = set()
            for m in range(-6, 11):
                ly = lines[0] + m * gsp
                for dy in range(-3, 4): lrows.add(int(round(ly)) + dy)
            blobs = {}
            for side in (-1, 1):
                c0 = (sx1 + 1) if side > 0 else (sx0 - 1)
                nw = int(round(1.7 * sp))
                rows = {}
                for y in range(max(0, stem_top - int(0.6 * sp)), min(H, stem_bot + int(0.6 * sp) + 1)):
                    w = 0; gap = 0
                    for x in range(c0, c0 + side * nw, side):
                        if not (0 <= x < W): break
                        if ink[y, x]: w += 1; gap = 0
                        else:
                            gap += 1
                            if gap > (3 if w == 0 else 5): break
                    rows[y] = w
                thr = 0.4 * sp
                # blob runs: rows with width >= thr; line rows and gaps <= 3 bridged
                ys_ = sorted(rows)
                cur = None; found = []
                for y in ys_:
                    good = rows[y] >= thr
                    if good:
                        if cur is None: cur = [y, y, 0]
                        else: cur[1] = y; cur[2] = 0
                    else:
                        if cur is not None:
                            cur[2] += 1
                            if cur[2] > (6 if y in lrows else 3):
                                found.append((cur[0], cur[1])); cur = None
                if cur is not None: found.append((cur[0], cur[1]))
                blobs[side] = [b for b in found if (b[1] - b[0]) >= 0.75 * sp]
            for side, bl in blobs.items():
                for (b0, b1) in bl:
                    hb = (b1 - b0) / sp
                    cy = (b0 + b1) / 2.0
                    if not owns(cy): continue
                    # hollow evidence: enclosed white slivers whose centre is in the blob window
                    c0 = (sx1 + 1) if side > 0 else (sx0 - 1)
                    wx0, wx1 = (c0, c0 + int(1.7 * sp)) if side > 0 else (c0 - int(1.7 * sp), c0)
                    nh = [o for o in hs if wx0 <= o['cx'] <= wx1 and b0 <= o['cy'] <= b1 and o['h'] <= 0.8 * sp and o['w'] <= 1.5 * sp and o['a'] <= 140 and o['fill'] <= F.FILL_MAX]
                    win = ink[b0:b1 + 1, min(wx0, wx1):max(wx0, wx1)]
                    keep = np.array([y not in lrows for y in range(b0, b1 + 1)])
                    wf = float((~win[keep]).mean()) if keep.sum() >= 4 else 0.0
                    out.append(dict(page=p, staff_k=k, system=s['system_index'], staff=s['staff_index'] - first[s['system_index']], staff_page=s['staff_index'],
                                    sx=sx, side=side, b0=b0, b1=b1, hb=hb, cx=(wx0 + wx1) / 2.0, cy=cy, x0=min(wx0, wx1, sx0), x1=max(wx0, wx1, sx1), y0=b0, y1=b1,
                                    sp=sp, lines=lines, n_holes=len(nh), hole_ys=sorted(o['cy'] for o in nh), white_frac=wf, stem_top=stem_top, stem_bot=stem_bot))
    # two-sided seconds: a left and a right blob on one stem, rows overlapping
    return out

if __name__ == '__main__':
    import sys
    ss = find_page(sys.argv[1], int(sys.argv[2]))
    print(len(ss))
    import collections
    print(collections.Counter((round(s['hb'] * 2) / 2, s['n_holes'] > 0) for s in ss))


def sites_of(blobs, hb_min=1.85, wf_min=2.0):
    """derive sites from blobs: one-sided tall hollow blobs (third and wider) and two-sided pairs (second)"""
    sites = []
    by = {}
    for b in blobs: by.setdefault((b['page'], b['system'], b['staff'], round(b['sx'])), []).append(b)
    for key, L in by.items():
        done = set()
        for b in L:
            hollow = b['n_holes'] >= 1 or b['white_frac'] >= wf_min
            if b['hb'] >= hb_min and hollow:
                hb = b['hb']
                cls = 'third' if hb < 2.45 else ('fourth' if hb < 2.95 else 'fifth_or_wider')
                sites.append(dict(b, kind=cls, how='one_sided', n=2 if hb < 3.4 else 3))
                done.add(id(b))
        # seconds: a blob on each side of the stem, each head-sized, centres half a space apart
        Ls = [b for b in L if 0.8 <= b['hb'] < 1.85 and id(b) not in done and (b['n_holes'] >= 1 or b['white_frac'] >= wf_min)]
        for a in Ls:
            for c in Ls:
                if a['side'] < c['side'] and 0.25 * a['sp'] <= abs(a['cy'] - c['cy']) <= 0.9 * a['sp']:
                    sites.append(dict(a, kind='second', how='two_sided', n=2, y0=min(a['b0'], c['b0']), y1=max(a['b1'], c['b1']),
                                      x0=min(a['x0'], c['x0']), x1=max(a['x1'], c['x1']), cy=(a['cy'] + c['cy']) / 2, cx=a['sx'], hb=(max(a['b1'], c['b1']) - min(a['b0'], c['b0'])) / a['sp']))
    return sites
