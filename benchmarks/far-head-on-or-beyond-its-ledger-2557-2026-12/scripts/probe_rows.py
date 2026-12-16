"""2.557 step 0 probe: per row around a far head, the ink run through the head's centre column (left/right ends), against the
local staff lines the reader used; writes a 6x crop."""
import json, sys, os
import numpy as np, cv2
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR
S = '/private/tmp/claude-501/s/939606582134/scratchpad/2557'
plate = sys.argv[1]; d = json.load(open(sys.argv[2])); only = set(sys.argv[3:])
pdf = str(LR.LIB / LR.PLATES[plate]['pdf'])
pages = {}
def run(B, y, x):
    if not B[y, x]:
        # nearest ink in the row within 3 px
        for dx in (1, -1, 2, -2, 3, -3):
            if B[y, x + dx]:
                x = x + dx; break
        else:
            return None
    a = x
    while B[y, a - 1]: a -= 1
    b = x
    while B[y, b + 1]: b += 1
    return a, b
for s, r in d['heads'].items():
    if only and s not in only: continue
    p = int(s.split('/')[1])
    if p not in pages:
        g = cv2.cvtColor(render_page(pdf, p, dpi=600).rgb, cv2.COLOR_RGB2GRAY)
        _, b = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        pages[p] = (g, b == 0)
    g, B = pages[p]
    c = r['cap']; box = c['box']; lines = r['lines']; sp = c['sp']; sign = c['sign']
    hs = (lines[-1] - lines[0]) / 8.0
    cx = int(round((box[0] + box[2]) / 2))
    print('==', s, 'got', r['got'][1], 'box', box, 'local lines', lines, 'half-step %.2f' % hs)
    y0, y1 = int(box[1] - 1.6 * sp), int(box[3] + 1.6 * sp)
    for y in range(y0, y1):
        rr = run(B, y, cx)
        pos = (y - lines[0]) / hs
        if rr is None:
            print('  y%5d pos%6.2f  -' % (y, pos)); continue
        a, b_ = rr
        print('  y%5d pos%6.2f  run %4d..%4d w%3d  left of box %5.1f right of box %5.1f' % (y, pos, a, b_, b_ - a + 1, box[0] - a, b_ - box[2]))
    # crop
    X0, X1 = int(box[0] - 3 * sp), int(box[2] + 3 * sp)
    Y0, Y1 = int(min(box[1], lines[0]) - 2 * sp), int(max(box[3], lines[-1]) + 2 * sp)
    crop = cv2.cvtColor(g[Y0:Y1, X0:X1], cv2.COLOR_GRAY2BGR)
    crop = cv2.resize(crop, None, fx=5, fy=5, interpolation=cv2.INTER_NEAREST)
    cv2.imwrite(os.path.join(S, 'crops', s.replace('/', '_') + '.png'), crop)
