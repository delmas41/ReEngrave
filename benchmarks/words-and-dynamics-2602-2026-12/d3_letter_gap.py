"""2.602 r2 D(iii) PROBE (no build): a letter of a printed word spelled as a dynamic. Is the white between the letter's ink and its
neighbour's ink on the same line of type the gap BETWEEN LETTERS of a word (small) or BETWEEN WORDS (wide)? Sized by the letter's own
height h. W = the extras looked at in round 1 (letters of `sempre più`, `pizz.`, `espr.`, `dim.`, `cresc.`: face_probe.WORDCELLS);
R = letters of dynamics he has and we wrote right. For each letter box (where to look): the ink's own left and right edge in the box's
rows, then the white run to the next ink outward (up to 2h; none -> 2h). Both ways, both plates. Run from this directory."""
import sys, json, collections
import numpy as np
sys.path.insert(0, '.')
from crop import binimg
src = open('face_probe.py').read()
WORDCELLS = eval(src.split("WORDCELLS = ")[1].split("\ndef ")[0])
d = json.load(open('/private/tmp/claude-501/s/939606582134/scratchpad/r2602/joined.json'))
def gaps(plate, page, bb):
    B = binimg(plate, page)
    x0, y0, x1, y1 = [int(round(v)) for v in bb]
    h = max(4, y1 - y0)
    yb, ye = y0 + h // 6, y1 - h // 6            # the letter's own rows, clear of a staff line grazing the box edge
    win = np.asarray(B[yb:ye, max(0, x0 - 2 * h):x1 + 2 * h]) > 0
    off = max(0, x0 - 2 * h)
    cols = win.any(axis=0)
    inner = np.where(cols[x0 - off:x1 - off])[0]
    if inner.size == 0:
        return None
    L, R = x0 + inner[0], x0 + inner[-1]
    left = cols[:L - off][::-1]; right = cols[R - off + 1:]
    gl = (np.argmax(left) if left.any() else 2 * h) / h
    gr = (np.argmax(right) if right.any() else 2 * h) / h
    return round(float(gl), 2), round(float(gr), 2)
T = collections.Counter(); rows = []
for i in d:
    if i['kind'] != 'mark:dynamic':
        continue
    key = (i['plate'], i['page'], i['where'])
    if key in WORDCELLS and (i['sub'].startswith('extra') or 'unnamed' in i['sub']):
        boxes, grp = [b['bbox'] for b in i['det_dynamic']], 'W letter of a word'
    elif i['verdict'] == 'right':
        boxes, grp = [(v.get('detail') or {}).get('bbox_page_px') for v in i['lean']['dynamic_letter']], 'R right dynamic'
    else:
        continue
    for bb in boxes:
        if not bb:
            continue
        g = gaps(i['plate'], i['page'], bb)
        if g is None:
            continue
        m = min(g)
        T[(i['plate'], grp, 'nearest white < 0.15h' if m < 0.15 else ('0.15-0.4h' if m < 0.4 else '>= 0.4h'))] += 1
        rows.append((i['plate'], grp, g))
for k, v in sorted(T.items()):
    print(k, v)
