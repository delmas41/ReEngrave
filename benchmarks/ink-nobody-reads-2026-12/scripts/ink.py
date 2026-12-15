"""2.524 step 3: connected ink no reader claimed. Staff lines removed locally; masks from the page index."""
import numpy as np, pickle, sys, collections, json
from scipy import ndimage as ndi
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/2524')
from idx import index
SCR = '/private/tmp/claude-501/s/939606582134/scratchpad/'
UNIT = {'litolff': 15.75, 'brahms': 32.0}
NOT_CLAIMS = {'staff', 'brace'}          # a staff box holds the staff, not its marks
def raster(pl, pg):
    a = np.load(SCR + 'rgb_%s_%d.npy' % (pl, pg))
    return a.mean(axis=2) < 140
def vrun(ink):
    """length of the vertical run through each ink pixel"""
    h, w = ink.shape
    up = np.zeros((h, w), np.int32); dn = np.zeros((h, w), np.int32)
    for y in range(h):
        up[y] = np.where(ink[y], (up[y-1] + 1) if y else 1, 0)
    for y in range(h - 1, -1, -1):
        dn[y] = np.where(ink[y], (dn[y+1] + 1) if y < h - 1 else 1, 0)
    return up + dn - 1
def remove_lines(ink, I, u):
    out = ink.copy(); vr = vrun(ink); lim = max(3, int(round(0.30 * u)))
    for (s, st), lines in I['staves'].items():
        xs = [b for (ss, t, c), b in I['cells'].items() if ss == s and t == st]
        if not xs: continue
        x0, x1 = int(min(b[0] for b in xs)) - int(2*u), int(max(b[2] for b in xs)) + int(2*u)
        x0 = max(0, x0); x1 = min(ink.shape[1], x1)
        for y in lines:
            for bx in range(x0, x1, 40):
                bx1 = min(x1, bx + 40); best, by = -1, y
                for dy in range(-4, 5):
                    yy = y + dy
                    if 0 <= yy < ink.shape[0]:
                        c = ink[yy, bx:bx1].sum()
                        if c > best: best, by = c, yy
                for yy in range(by - lim, by + lim + 1):
                    if 0 <= yy < ink.shape[0]:
                        seg = out[yy, bx:bx1] & (vr[yy, bx:bx1] <= lim + 1)
                        out[yy, bx:bx1] &= ~seg
    return out
def masks(I, shape):
    cl = np.zeros(shape, bool); seen = np.zeros(shape, bool); strk = np.zeros(shape, bool)
    def put(m, b, pad=1):
        try: x0, y0, x1, y1 = [int(round(float(v))) for v in b[:4]]
        except Exception: return
        m[max(0, y0-pad):y1+pad+1, max(0, x0-pad):x1+pad+1] = True
    for o in I['objs']:
        if o['src'] == 'detector':
            if o['kind'] in NOT_CLAIMS: continue
            put(seen, o['box'])
            if o['status'] in ('decided', 'kept'): put(cl, o['box'])
        elif o['src'] in ('hairpin_reader', 'word_reader', 'cell_stem', 'cell_beam_stroke', 'page_beam_ink'):
            put(cl, o['box']); put(seen, o['box'])
        elif o['src'] == 'cell_stroke':
            put(strk, o['box'], 0)
        else:
            put(seen, o['box'])
    for c in I['claims']:
        for b in c['boxes']: put(cl, b)
    for s, (b, comp, L, v) in I['strokes'].items(): put(strk, b, 0)
    return cl, seen, strk
def run(pl, pg, floor_sp2=0.12):
    I = index(pl, pg); u = UNIT[pl]
    f = SCR + '2524/ink_%s_%d.pkl' % (pl, pg)
    ink = raster(pl, pg); ink2 = remove_lines(ink, I, u)
    cl, seen, strk = masks(I, ink.shape)
    lab, n = ndi.label(ink2 & ~cl, structure=np.ones((3, 3)))
    idx = np.arange(1, n + 1)
    area = ndi.sum(np.ones_like(lab), lab, idx)
    a_cl = ndi.sum(cl, lab, idx); a_seen = ndi.sum(seen | cl, lab, idx); a_st = ndi.sum(strk, lab, idx)
    objs = ndi.find_objects(lab)
    comps = []
    for i in range(n):
        sl = objs[i]; b = [sl[1].start, sl[0].start, sl[1].stop, sl[0].stop]
        A = area[i]
        st = 'seen' if a_seen[i] >= 0.5 * A else ('stroke_only' if a_st[i] >= 0.5 * A else 'none')
        comps.append(dict(i=i + 1, box=b, area=int(A), sp2=A / u / u, status=st, f_cl=a_cl[i] / A, f_seen=a_seen[i] / A, f_st=a_st[i] / A))
    pickle.dump(dict(comps=comps), open(f, 'wb'))
    big = [c for c in comps if c['sp2'] >= floor_sp2]
    C = collections.Counter(c['status'] for c in big); Ar = collections.Counter()
    for c in big: Ar[c['status']] += c['sp2']
    tot = ink2.sum() / u / u; print(pl, pg, 'ink (lines removed) sp2', round(tot, 1), 'unclaimed sp2', round((ink2 & ~cl).sum() / u / u, 1))
    print(pl, pg, 'components', n, '>=floor', len(big), dict(C), {k: round(v, 1) for k, v in Ar.items()})
    np.save(SCR + '2524/ink2_%s_%d.npy' % (pl, pg), np.packbits(ink2))
    return comps
if __name__ == '__main__':
    run(sys.argv[1], int(sys.argv[2]))
