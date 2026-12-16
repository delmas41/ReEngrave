"""ours: printed lines that show past the head on BOTH sides (ledger juts), per row; offsets from the hole centre, signed outward."""
import sys, json, numpy as np
sys.path.insert(0, '.')
import measure as M
def runext(binr, y, cols):
    """(left, right) of the union of ink runs on row y holding any of cols (1-px gaps bridged)"""
    best = None
    for c in cols:
        r = M.run(binr, y, c, 60)
        if r: best = r if best is None else (min(best[0], r[0]), max(best[1], r[1]))
    return best
def jut_lines(o, hc, j_sp=0.15):
    p = int(o['glyph'].split('/')[1]); g, binr = M.page(p); sp = o['sp']; L = o['lines']
    x0, y0, x1, y1 = o['box']; w = x1 - x0
    lc = [int(x0 + k) for k in range(0, max(2, int(0.3 * w)))]
    rc = [int(x1 - k) for k in range(0, max(2, int(0.3 * w)))]
    above = (y0 + y1) / 2 < L[0]; sign = -1 if above else 1
    rows = []
    for y in range(int(hc - 1.6 * sp), int(hc + 1.6 * sp)):
        a = runext(binr, y, lc); b = runext(binr, y, rc)
        if a and b and a[0] <= x0 - j_sp * sp and b[1] >= x1 + j_sp * sp:
            rows.append(y)
    bands, cur = [], []
    for y in rows:
        if cur and y != cur[-1] + 1: bands.append(cur); cur = []
        cur.append(y)
    if cur: bands.append(cur)
    out = []
    for b in bands:
        yc = (b[0] + b[-1]) / 2
        if (above and yc > L[0] - 0.4 * sp) or (not above and yc < L[-1] + 0.4 * sp): continue
        out.append((round(sign * (yc - hc) / sp, 2), len(b)))
    return sorted(out)
if __name__ == '__main__':
    res = json.load(open('measured.json'))
    SL = {o['glyph']: o['lines'] for o in json.load(open('farpop.json'))}
    for r in res: r['lines'] = SL[r['glyph']]
    rows = []
    for r in res:
        if 'Viola bar 45' in r['where']: continue
        hc = M.hole_centre(r)
        if hc is None: continue
        rp = r['reader'][0]; wr = 'on' if rp % 2 == 0 else 'space'
        tk = wr if r['d'] == 0 else ('space' if wr == 'on' else 'on')
        jl = jut_lines(r, hc)
        rows.append(dict(where=r['where'], truth=r['truth'], d=r['d'], kind=tk, ink_ok=r['ink_ok'], how=r['reader'][1].split('(')[1].split(';')[0], juts=jl))
        print('%-22s %-4s d%+d true %-5s ink_ok %-5s %-34s %s' % (r['where'], r['truth'], r['d'], tk, r['ink_ok'], rows[-1]['how'], jl))
    json.dump(rows, open('juts.json', 'w'))
