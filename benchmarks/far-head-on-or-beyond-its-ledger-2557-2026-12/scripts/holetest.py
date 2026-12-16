"""2.557 step 0 (b): a hollow far head ON a line shows that line through its hole (the hole is cut in two, each half touching the line);
a hollow head IN a space shows one clear hole. Read at the head's own columns against the walk's own printed rungs."""
import json, sys, collections
import numpy as np, cv2
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR

def holes(B, box, sp):
    x0, y0, x1, y1 = box
    xa, xb = int(np.floor(x0 - 0.4 * sp)), int(np.ceil(x1 + 0.4 * sp)) + 1
    ya, yb = int(y0 - 0.7 * sp), int(y1 + 0.7 * sp)
    W = (~B[ya:yb, xa:xb]).astype(np.uint8)
    n, lab, stats, cent = cv2.connectedComponentsWithStats(W, connectivity=4)
    out = []
    for i in range(1, n):
        x, y, w, h, a = stats[i]
        if x == 0 or y == 0 or x + w >= W.shape[1] or y + h >= W.shape[0]:
            continue
        if a < 3 or h > 0.8 * sp or w < 0.15 * sp:
            continue
        out.append(dict(top=ya + y, bot=ya + y + h - 1, cy=ya + cent[i][1], cx=xa + cent[i][0], area=int(a), w=int(w), h=int(h)))
    return out

def line_rows(B, y, cx, sp):
    """the ink rows of the printed line at about y (centre column of the head +- 0.5 sp), as (first,last)"""
    y = int(round(y)); x = int(round(cx))
    rows = [yy for yy in range(y - 3, y + 4) if B[yy, x - int(0.5 * sp):x + int(0.5 * sp)].mean() > 0.5]
    if not rows:
        return (y, y)
    return (min(rows), max(rows))

def evidence(B, r, tol=1):
    c = r['cap']; box, sp, sign = c['box'], c['sp'], c['sign']
    lines = r['lines']; edge = c['edge']
    cx = (box[0] + box[2]) / 2
    rungs = sorted(set([edge] + list(c['rungs'])), key=lambda v: sign * v)
    hl = holes(B, box, sp)
    ev = []
    used = set()
    for ry in rungs:
        a, b = line_rows(B, ry, cx, sp)
        for i, h in enumerate(hl):
            if abs(h['cx'] - cx) > 0.5 * sp:
                continue
            if -1 <= a - h['bot'] <= tol or -1 <= h['top'] - b <= tol:
                ev.append(('on', ry, h['cy'])); used.add(i)
    for i, h in enumerate(hl):
        if i in used or abs(h['cx'] - cx) > 0.5 * sp:
            continue
        ev.append(('space', h['cy'], h['cy']))
    return ev, hl, rungs

def position_of(kind, y, rungs, lines, sign, sp):
    """the step of a line in the chain (on) or of a space between chain lines (space)"""
    edge_pos = 0 if sign < 0 else 8
    ys = rungs   # edge first, outward
    if kind == 'on':
        k = min(range(len(ys)), key=lambda i: abs(ys[i] - y))
        return edge_pos + sign * 2 * k
    # a space: between which chain lines
    for k in range(len(ys) - 1):
        if min(ys[k], ys[k + 1]) < y < max(ys[k], ys[k + 1]):
            return edge_pos + sign * (2 * k + 1)
    if sign * (y - ys[-1]) > 0:
        return edge_pos + sign * (2 * (len(ys) - 1) + 1)
    return None

def decide(B, r):
    c = r['cap']; box, sp, sign = c['box'], c['sp'], c['sign']
    ev, hl, rungs = evidence(B, r)
    bc = (box[1] + box[3]) / 2
    cand = []
    for kind, y, anchor in ev:
        p = position_of(kind, y, rungs, r['lines'], sign, sp)
        if p is None:
            continue
        cand.append((abs(anchor - bc) / sp, p, kind, y))
    cand.sort()
    return cand, hl

if __name__ == '__main__':
    plate, js = sys.argv[1], sys.argv[2]
    d = json.load(open(js))
    pdf = str(LR.LIB / LR.PLATES[plate]['pdf'])
    pages = collections.defaultdict(list)
    for s, r in d['heads'].items():
        if r['got'][0] == 'pos' and 'nf' in r['cap']:
            pages[int(s.split('/')[1])].append(s)
    out = {}
    for p in sorted(pages):
        g = cv2.cvtColor(render_page(pdf, p, dpi=600).rgb, cv2.COLOR_RGB2GRAY)
        _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        B = (b == 0)
        for s in pages[p]:
            cand, hl = decide(B, d['heads'][s])
            out[s] = dict(reader=d['heads'][s]['got'][1], cand=cand, nholes=len(hl))
        print(plate, p, len(pages[p]), flush=True)
    json.dump(out, open(sys.argv[3], 'w'))

def decide_step(B, r, tol=1, pad=0.15):
    """one step either way of the reader's own reading, from the holes of hollow heads; returns (verdict, positions, detail)"""
    c = r['cap']; nf = c.get('nf') or {}
    if r['got'][0] != 'pos' or nf.get('line_y') is None:
        return ('no_reading', [], {})
    box, sp, sign = c['box'], c['sp'], c['sign']
    cx = (box[0] + box[2]) / 2
    L = float(nf['line_y']); kind = nf['kind']; p = int(r['got'][1])
    prev = (nf.get('between') or [c['edge']])[-1] if nf.get('between') else c['edge']
    nxt = [v for v in c['rungs'] if 0.7 <= sign * (v - L) / sp <= 1.5]
    Ln = min(nxt, key=lambda v: abs(v - L)) if nxt else None
    if kind == 'on':
        pos = {'on_L': p, 'sp_before': p - sign, 'sp_beyond': p + sign, 'on_prev': None, 'on_next': None}
    else:
        pos = {'sp_beyond': p, 'on_L': p - sign, 'on_next': p + sign, 'sp_before': None, 'on_prev': None}
    hl = [h for h in holes(B, box, sp) if abs(h['cx'] - cx) <= 0.5 * sp and box[1] - pad * sp <= h['cy'] <= box[3] + pad * sp]
    lines = {'on_L': L, 'on_next': Ln, 'on_prev': prev}
    ev = []
    for h in hl:
        touched = None
        for name, y in lines.items():
            if y is None:
                continue
            a, b = line_rows(B, y, cx, sp)
            if -1 <= a - h['bot'] <= tol or -1 <= h['top'] - b <= tol:
                touched = name; break
        if touched is None:
            # a clear hole: which space
            if Ln is not None and min(L, Ln) < h['cy'] < max(L, Ln) or (Ln is None and sign * (h['cy'] - L) > 0):
                touched = 'sp_beyond'
            elif min(L, prev) < h['cy'] < max(L, prev):
                touched = 'sp_before'
            else:
                touched = 'elsewhere'
        ev.append((touched, round(h['cy'], 1)))
    ps = sorted({pos.get(t) for t, _ in ev if pos.get(t) is not None})
    if not ps:
        return ('no_hole_evidence', [], dict(ev=ev))
    if ps == [p]:
        return ('confirms', ps, dict(ev=ev))
    if p in ps or len(ps) > 1:
        return ('both', ps, dict(ev=ev))
    return ('moves', ps, dict(ev=ev))

def run_all(plate, d):
    pdf = str(LR.LIB / LR.PLATES[plate]['pdf'])
    pages = collections.defaultdict(list)
    for s, r in d['heads'].items():
        if r['got'][0] == 'pos' and 'nf' in r['cap']:
            pages[int(s.split('/')[1])].append(s)
    out = {}
    for p in sorted(pages):
        g = cv2.cvtColor(render_page(pdf, p, dpi=600).rgb, cv2.COLOR_RGB2GRAY)
        _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        B = (b == 0)
        for s in pages[p]:
            v, ps, det = decide_step(B, d['heads'][s])
            out[s] = dict(reader=d['heads'][s]['got'][1], verdict=v, ps=ps, **det)
    return out
