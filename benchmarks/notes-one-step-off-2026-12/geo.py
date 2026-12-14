"""Per head: what set its position, the grid used (cell comb, page px) and the head's own ink against the staff's lines AT ITS OWN X."""
import json, gzip, pickle, sys, functools
import numpy as np
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ac83f2a161378cecd')
from tools.omr import preprocessing as PP
PDF = '/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf'
CM = '/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/cell-maps/55d95838e0709b92-dpi600/pages/p%03d.json.gz'
by = pickle.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/l/by.pkl', 'rb'))

@functools.lru_cache(None)
def page(p):
    import os
    f = '/private/tmp/claude-501/s/939606582134/scratchpad/l/bin%d.npy' % p
    if os.path.exists(f): return ~np.load(f)
    b = (PP.render_page(PDF, p, dpi=600).binary > 0)
    np.save(f, b); return ~b

@functools.lru_cache(None)
def cmap(p):
    d = json.load(gzip.open(CM % p))
    staves = d['staves']
    # page-wide staff index -> (system, local index)
    loc = {}
    for s in sorted(staves, key=lambda s: (s['system_index'], s['line_ys'][0])):
        n = sum(1 for k in loc.values() if k[0] == s['system_index'])
        loc[s['staff_index']] = (s['system_index'], n)
    cells = {}
    for c in d['cells']:
        v = c['v']; sy, st = loc[v['staff_index']]
        cells[(sy, st, v['measure_index'])] = v
    st = {loc[s['staff_index']]: s for s in staves}
    return cells, st

def rows(g, q):
    return [r for r in by.get(g, []) if r['quantity'] == q]

def local_lines(b, x0, x1, ys, sp, exclude):
    """Each staff line's centre row, read on columns just left and right of the head (never under it)."""
    H, W = b.shape
    cols = [x for x in list(range(int(x0 - 2.0 * sp), int(x0 - 0.2 * sp))) + list(range(int(x1 + 0.2 * sp), int(x1 + 2.0 * sp)))
            if 0 <= x < W and not any(e[0] - 1 <= x <= e[2] + 1 for e in exclude)]
    out = []
    for y in ys:
        lo, hi = int(y - 0.6 * sp), int(y + 0.6 * sp) + 1
        if not cols: out.append(None); continue
        prof = b[lo:hi, cols].mean(axis=1)
        m = prof.max()
        if m < 0.5: out.append(None); continue
        sel = prof >= 0.5 * m
        r = np.arange(lo, hi)[sel]
        # the band holding the max
        out.append(float(np.average(r, weights=prof[sel])))
    return out, len(cols)

def pos_against(y, L):
    L = [l for l in L]
    if any(l is None for l in L):
        good = [(i, l) for i, l in enumerate(L) if l is not None]
        if len(good) < 2: return None
        (i0, l0), (i1, l1) = good[0], good[-1]
        g = (l1 - l0) / (i1 - i0)
        L = [l0 + (i - i0) * g for i in range(5)]
    g = (L[-1] - L[0]) / 4
    if y <= L[0]: return (y - L[0]) / g * 2
    if y >= L[-1]: return 8 + (y - L[-1]) / g * 2
    for i in range(4):
        if L[i] <= y <= L[i + 1]: return 2 * i + 2 * (y - L[i]) / (L[i + 1] - L[i])

def head(g):
    p, sy, st, c, k = [int(x) for x in g.split('/')[1:]]
    box = rows(g, 'glyph_box')
    if not box: return None
    bb = box[0]['detail']['bbox_page_px']; cls = box[0]['value'][0]
    posr = rows(g, 'notehead_staff_position')
    pr = posr[-1] if posr else None
    cells, staves = cmap(p)
    v = cells.get((sy, st, c)); S = staves.get((sy, st))
    up = v['upscale_factor']; y0 = v['bbox_page_px']['$t'][1]
    comb = [y0 + yc / up for yc in v['staff_line_ys_canonical']]
    sp = (S['line_ys'][-1] - S['line_ys'][0]) / 4
    b = page(p)
    others = []
    for kk in by:
        if kk.startswith('glyph/%d/%d/%d/%d/' % (p, sy, st, c)) and kk != g:
            gb = rows(kk, 'glyph_box')
            if gb and str(gb[0]['value'][0]).startswith('notehead'): others.append(gb[0]['detail']['bbox_page_px'])
    L, ncol = local_lines(b, bb[0], bb[2], comb, sp, others)
    hi = rows(g, 'head_ink'); mg = rows(g, 'mark_group'); sf = rows(g, 'stacked_head_fit')
    trim = hi[0]['detail'].get('trimmed') if hi else None
    inkc = (mg[0]['detail'] or {}).get('ink_centre') if mg else None
    boxy = (bb[1] + bb[3]) / 2
    o = dict(g=g, cls=cls, box=[round(x, 1) for x in bb], rec_pos=pr and pr['value'], rec_detail=pr and {k: v for k, v in pr['detail'].items()},
             offset=v.get('line_grid_localized'), comb=[round(x, 1) for x in comb], staff_lines=S['line_ys'], local=[None if x is None else round(x, 1) for x in L], ncol=ncol,
             sp=sp, pos_box_comb=pos_against(boxy, comb), pos_box_local=pos_against(boxy, L),
             head_how=mg and mg[0]['detail'].get('head_how'), mg_size=mg and mg[0]['detail'].get('size'),
             stack_clipped=hi and hi[0]['detail'].get('stack_clipped'), stack_fit=sf and sf[0].get('value'),
             trim=trim, inkc=inkc)
    if trim: o['pos_trim_local'] = pos_against((trim[1] + trim[3]) / 2, L); o['pos_trim_comb'] = pos_against((trim[1] + trim[3]) / 2, comb)
    if inkc: o['pos_inkc_local'] = pos_against(inkc[1], L); o['pos_inkc_comb'] = pos_against(inkc[1], comb)
    return o

if __name__ == '__main__':
    for g in sys.argv[1:]:
        print(json.dumps(head(g)))
