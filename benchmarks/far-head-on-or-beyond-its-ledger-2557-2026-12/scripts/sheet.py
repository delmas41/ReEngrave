"""2.557 print sheet: each changed far head off his pages -- the staff's opening (clef, key) beside the head's place; a thin orange box the
size of the head's box; number large. Print only: nothing else of ours drawn. Key file beside it."""
import json, sys
import numpy as np, cv2
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as LR
from tools.omr.staff_detector import detect_staves
S = '/private/tmp/claude-501/s/939606582134/scratchpad/2557'
items = json.load(open(sys.argv[1]))      # [[plate, subject, off_pos, on_pos, reread_json]]
out = sys.argv[2]
tiles, key, cache = [], [], {}
for n, (plate, s, off, on, rj) in enumerate(items, 1):
    r = json.load(open(rj))['heads'][s]
    p = int(s.split('/')[1])
    if (plate, p) not in cache:
        pi = render_page(str(LR.LIB / LR.PLATES[plate]['pdf']), p, dpi=600)
        cache[(plate, p)] = (cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2BGR), detect_staves(pi))
    img, pws = cache[(plate, p)]
    sp = r['cap']['sp']; box = r['cap']['box']; L = r['lines']
    st = min(pws.staves, key=lambda t: abs(t.line_ys[0] - L[0]))
    xs0 = int(getattr(st, 'x_start', 0) or 0)
    y0 = int(min(L[0], box[1]) - 2 * sp); y1 = int(max(L[-1], box[3]) + 2 * sp)
    opening = img[y0:y1, max(0, xs0 - int(sp)):xs0 + int(9 * sp)].copy()
    hx0, hx1 = int(box[0] - 8 * sp), int(box[2] + 8 * sp)
    head = img[y0:y1, hx0:hx1].copy()
    cv2.rectangle(head, (int(box[0]) - hx0 - 1, int(box[1]) - y0 - 1), (int(box[2]) - hx0 + 1, int(box[3]) - y0 + 1), (0, 140, 255), 1)
    gap = np.full((head.shape[0], 20, 3), 255, np.uint8)
    num = np.full((head.shape[0], 90, 3), 255, np.uint8)
    cv2.putText(num, str(n), (5, head.shape[0] // 2 + 20), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (0, 0, 0), 4)
    row = np.hstack([num, opening, gap, head])
    tiles.append(row)
    key.append('%d %s %s OFF pos %s ON pos %s' % (n, plate, s, off, on))
W = max(t.shape[1] for t in tiles)
sheet = np.vstack([np.hstack([t, np.full((t.shape[0], W - t.shape[1], 3), 255, np.uint8)]) for t in tiles])
cv2.imwrite(out, sheet)
open(out.replace('.png', '_key.txt'), 'w').write('\n'.join(key) + '\n(positions: 0 = top line, +1 per step down)\n')
print(out, sheet.shape)
