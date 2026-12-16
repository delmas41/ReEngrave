"""2.557 step 0: where is the head's middle against the PRINTED lines (the walk's rungs), read on the head's own ink in its own columns."""
import json, sys, collections
import numpy as np, cv2
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR

def stem_cols(B, xa, xb, ya, yb, sp):
    """columns of [xa,xb) whose longest vertical ink run in a tall window is >= 3 sp (a stem, not a head)"""
    out = set()
    for x in range(xa, xb):
        col = B[max(0, ya - int(3 * sp)):yb + int(3 * sp), x]
        best = cur = 0
        for v in col:
            cur = cur + 1 if v else 0
            best = max(best, cur)
        if best >= 3.0 * sp:
            out.add(x)
    return out

def blob(B, box, sp):
    x0, y0, x1, y1 = box
    xa, xb = int(round(x0)), int(round(x1)) + 1
    ya, yb = int(y0 - 1.5 * sp), int(y1 + 1.5 * sp)
    st = stem_cols(B, xa, xb, int(y0), int(y1), sp)
    cols = [x for x in range(xa, xb) if x not in st]
    if len(cols) < 3:
        return None
    sub = B[ya:yb, cols]
    cnt = sub.sum(axis=1)
    has = cnt >= 2
    cy = int((y0 + y1) / 2) - ya
    if not has[cy]:
        near = [i for i in range(len(has)) if has[i]]
        if not near:
            return None
        cy = min(near, key=lambda i: abs(i - cy))
    a = cy
    while a > 0 and has[a - 1]:
        a -= 1
    b = cy
    while b < len(has) - 1 and has[b + 1]:
        b += 1
    return dict(top=ya + a, bot=ya + b + 1, stem=len(st), cols=len(cols))

def chain(rungs, edge, sign, sp):
    out, prev = [], edge
    for r in sorted(rungs, key=lambda v: sign * v):
        g = sign * (r - prev) / sp
        if g < 0.5:
            continue
        if g > 1.5:
            break
        out.append(r); prev = r
    return out

def place(c, lines, ch, sign, sp):
    """candidate (pos, y) for every line and space from the staff edge out along the printed chain, plus the space beyond the last"""
    hs_pos = []
    edge_pos = 0 if sign < 0 else 8
    ys = [lines[0] if sign < 0 else lines[-1]] + ch
    for k, y in enumerate(ys):
        hs_pos.append((edge_pos + sign * 2 * k, y))
        if k + 1 < len(ys):
            hs_pos.append((edge_pos + sign * (2 * k + 1), (y + ys[k + 1]) / 2))
    pitch = (sign * (ys[-1] - ys[-2]) if len(ys) > 1 else sp)
    last = ys[-1]
    hs_pos.append((edge_pos + sign * (2 * (len(ys) - 1) + 1), last + sign * pitch / 2))
    hs_pos.append((edge_pos + sign * (2 * (len(ys) - 1) + 2), last + sign * pitch))  # a line NOT printed: only to measure a margin
    # inside the staff: the first space and line
    hs_pos.append((edge_pos - sign * 1, (lines[0] + lines[1]) / 2 if sign < 0 else (lines[-1] + lines[-2]) / 2))
    d = sorted((abs(c - y), p, y) for p, y in hs_pos)
    return d

def test(B, r, h0):
    c = r['cap']
    box, sign, sp, rungs, edge = c['box'], c['sign'], c['sp'], c['rungs'], c['edge']
    lines = r['lines']
    bl = blob(B, box, sp)
    if bl is None:
        return None
    H = bl['bot'] - bl['top']
    out_edge = bl['top'] if sign < 0 else bl['bot']
    in_edge = bl['bot'] if sign < 0 else bl['top']
    bc = (box[1] + box[3]) / 2
    if H <= 1.55 * h0:
        mid, how = (bl['top'] + bl['bot']) / 2, 'one'
    else:
        # merged with a mate: the boxed head is at the end its box centre is nearer; it is h0 tall from that free edge
        if abs(bc - out_edge) <= abs(bc - in_edge):
            mid, how = out_edge - sign * h0 / 2, 'outer_edge'
        else:
            mid, how = in_edge + sign * h0 / 2, 'inner_edge'
    ch = chain(rungs, edge, sign, sp)
    d = place(mid, lines, ch, sign, sp)
    return dict(pos=d[0][1], margin=(d[1][0] - d[0][0]) / sp, second=d[1][1], mid=mid, H=H / sp, how=how, nchain=len(ch), top=bl['top'], bot=bl['bot'])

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
        # the page's head height: one-head blobs of far heads (median)
        hs = []
        for s in pages[p]:
            r = d['heads'][s]; bl = blob(B, r['cap']['box'], r['cap']['sp'])
            if bl:
                H = (bl['bot'] - bl['top']) / r['cap']['sp']
                if 0.9 <= H <= 1.6:
                    hs.append(H * r['cap']['sp'])
        h0 = float(np.median(hs)) if hs else 1.25 * 15.75
        print(plate, 'page', p, 'h0 px %.1f from %d' % (h0, len(hs)), flush=True)
        for s in pages[p]:
            t = test(B, d['heads'][s], h0)
            out[s] = dict(t or {}, reader=d['heads'][s]['got'][1], h0=h0)
    json.dump(out, open(sys.argv[3], 'w'))
