"""crop(plate, page, A, B, run_points, heads{key:box}, out): the staff around two heads, both ends of the arc in view; A green, B blue, the ink's
named heads red, the traced run thin orange. For our own look only (never a tile for Sean)."""
import numpy as np, cv2
RAS = '/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r3/ras'
_cache = {}
def gray(plate, page):
    k = (plate, page)
    if k not in _cache:
        _cache.clear(); _cache[k] = np.load('%s/%s.p%d.npz' % (RAS, plate, page))['gray']
    return _cache[k]
def crop(plate, page, boxes, pts, out, sp, lines=None, label=''):
    g = gray(plate, page)
    xs = [b[0] for b, _ in boxes] + [b[2] for b, _ in boxes] + [p[0] for p in pts]
    ys = [b[1] for b, _ in boxes] + [b[3] for b, _ in boxes] + [p[1] for p in pts]
    if lines:
        ys += [lines[0], lines[-1]]
    x0, x1 = int(min(xs) - 3 * sp), int(max(xs) + 3 * sp)
    y0, y1 = int(min(ys) - 2.5 * sp), int(max(ys) + 2.5 * sp)
    x0, y0 = max(x0, 0), max(y0, 0)
    im = cv2.cvtColor(g[y0:y1, x0:x1], cv2.COLOR_GRAY2BGR)
    for b, col in boxes:
        cv2.rectangle(im, (int(b[0] - x0), int(b[1] - y0)), (int(b[2] - x0), int(b[3] - y0)), col, 2)
    for i in range(len(pts) - 1):
        cv2.line(im, (int(pts[i][0] - x0), int(pts[i][1] - y0)), (int(pts[i + 1][0] - x0), int(pts[i + 1][1] - y0)), (0, 140, 255), 1)
    s = 900.0 / max(im.shape[1], 1)
    if s < 1:
        im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    cv2.putText(im, label[:90], (5, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 200), 1)
    cv2.imwrite(out, im)
