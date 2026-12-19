"""2.589 micro test: the CV hairpin reader on saved real page ink, base vs variants; prints finds added / lost per page."""
import json, sys, numpy as np
sys.path.insert(0, '.')
from tools.omr import hairpin_detection as H
from tools.omr.staged import hairpin_reach as HR
P = '/private/tmp/claude-501/s/939606582134/scratchpad/l2589/pages/'
PAGES = [('brahms', 0), ('brahms', 1), ('brahms', 5), ('brahms', 8), ('brahms', 19), ('brahms', 25), ('litolff', 2), ('litolff', 3)]
import cv2
ARCS = json.load(open(P + 'arcs.json'))
def erase_arcs(img, arcs, extra):
    out = img.copy()
    for a in arcs:
        if not a.get('points'): continue
        pts = np.array([[int(round(x)), int(round(y))] for x, y in a['points']], np.int32)
        th = max(2, int(round(float(a.get('thickness_spaces') or 0.3) * float(a.get('space_page_px') or 27.5))) + extra)
        cv2.polylines(out, [pts], False, 0, th)
    return out
def run(ink, blanked, rows, v, arcs=()):
    if 'S' in v and arcs:
        ink = erase_arcs(ink, arcs, 2); blanked = erase_arcs(blanked, arcs, 2)
    old = (H.REACH_LINE_SPACES, H.REACH_LINE_STEP_DEG)
    if 'L' in v: H.REACH_LINE_SPACES, H.REACH_LINE_STEP_DEG = float(v.split('L')[1][:3]), 1.5
    orig = H.reach_inks
    if 'R' in v: H.reach_inks = lambda page_ink, search, staves: orig(search, search, staves)
    try:
        return H.detect_hairpins(blanked if 'B' in v else ink, rows, blanked, reach=True, no_beams=True, refused=[], two_arms=True, one_stroke=[], straight_arms=True)
    finally:
        H.REACH_LINE_SPACES, H.REACH_LINE_STEP_DEG = old
        H.reach_inks = orig
key = lambda h: (h.staff_index, h.kind, h.x, h.y, h.width, h.height)
def same(a, b):  # one hairpin: same staff and kind, boxes overlap most of the narrower one
    if a[0] != b[0]: return False
    ov = min(a[2] + a[4], b[2] + b[4]) - max(a[2], b[2])
    return ov > 0.8 * min(a[4], b[4])
out = {}
for plate, p in PAGES:
    ink = np.load(P + '%s_%d_ink.npy' % (plate, p)); bl = np.load(P + '%s_%d_blanked.npy' % (plate, p)); meta = json.load(open(P + '%s_%d.json' % (plate, p)))
    rows = meta['rows']; local = {int(k): v for k, v in meta['local'].items()}
    arcs = ARCS.get('%s_%d' % (plate, p), [])
    base = [key(h) for h in run(ink, bl, rows, 'base')]
    out[(plate, p)] = {'base': base}
    line = '%s p%d base %d' % (plate, p, len(base))
    for v in sys.argv[1:]:
        f = [key(h) for h in run(ink, bl, rows, v, arcs)]
        add = [h for h in f if not any(same(h, b) for b in base)]; lost = [b for b in base if not any(same(b, h) for h in f)]
        out[(plate, p)][v] = dict(add=add, lost=lost)
        line += ' | %s +%d -%d' % (v, len(add), len(lost))
    print(line, flush=True)
    for v in sys.argv[1:]:
        for h in out[(plate, p)][v]['add']: print('    %s + %s %s %s x%d-%d y%d w%.1fsp' % (v, plate, p, local.get(h[0]), h[2], h[2] + h[4], h[3], h[4] / meta['med']) + ' ' + h[1][:4])
        for h in out[(plate, p)][v]['lost']: print('    %s - %s %s %s x%d-%d y%d' % (v, plate, p, local.get(h[0]), h[2], h[2] + h[4], h[3]) + ' ' + h[1][:4])
json.dump({'%s_%d' % k: v for k, v in out.items()}, open('/private/tmp/claude-501/s/939606582134/scratchpad/l2589/variants_out.json', 'w'))
