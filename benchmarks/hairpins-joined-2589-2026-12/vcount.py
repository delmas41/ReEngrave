"""2.589 r2 count: traced page arcs ('slurs') that are two straight lines meeting at a point, not a curve."""
import json, numpy as np
arcs = json.load(open('pages/arcs.json'))
def fit(xs, ys):
    if len(xs) < 3: return 0.0
    a, b = np.polyfit(xs, ys, 1); return float(np.sqrt(((ys - (a * xs + b)) ** 2).mean())), a
tot = 0; hits = []
for k, lst in sorted(arcs.items()):
    n = 0
    for d in lst:
        pts = d.get('points') or []
        if len(pts) < 8: continue
        sp = float(d.get('space_page_px') or 27.5)
        P = np.array(pts, float); xs, ys = P[:, 0], P[:, 1]
        if np.any(np.diff(xs) < 0): continue
        one, _ = fit(xs, ys)
        best = None
        for i in range(3, len(xs) - 3):
            r1, a1 = fit(xs[:i + 1], ys[:i + 1]); r2, a2 = fit(xs[i:], ys[i:])
            if (xs[i] - xs[0]) < 1.5 * sp or (xs[-1] - xs[i]) < 1.5 * sp: continue
            m = max(r1, r2)
            if best is None or m < best[0]: best = (m, a1, a2, i)
        if best is None: continue
        m, a1, a2, i = best
        # two straight pieces (each within 0.06 sp of a line), a real corner (slopes differ by > 0.08), one line does not fit (> 0.15 sp)
        if m / sp <= 0.06 and abs(a1 - a2) > 0.08 and one / sp > 0.15 and abs(a1) < 0.3 and abs(a2) < 0.3:
            n += 1; hits.append((k, [round(v) for v in d['bbox_page_px']], round(m / sp, 3), round(a1, 3), round(a2, 3)))
    tot += n; print(k, len(lst), 'two-straight-lines', n)
print('TOTAL', tot); json.dump(hits, open('vhits.json', 'w'))
for h in hits: print(h)
