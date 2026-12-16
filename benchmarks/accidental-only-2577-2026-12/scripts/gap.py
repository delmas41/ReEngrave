"""2.577: gap between a printed accidental sign and its notehead, ink edge to ink edge, in staff spaces, measured on the
600 dpi binary page (staff lines and ledger lines taken out). Per head, in the rows of the head: walk left over the head's
own ink to its left edge, count the empty columns to the next ink, that ink is the sign.
usage: gap.py X_JSON BIN_PNG OUT_JSON  (X_JSON from extract.py; heads are chosen by the caller via LISTS below)"""
import json, sys, cv2, numpy as np
def prep(binpath, sp):
    im = cv2.imread(binpath, 0); ink = (im < 128).astype(np.uint8)
    k = cv2.getStructuringElement(cv2.MORPH_RECT, (int(1.9 * sp), 1))
    lines = cv2.dilate(cv2.morphologyEx(ink, cv2.MORPH_OPEN, k), np.ones((3, 1), np.uint8))
    return ink & (1 - lines)
def measure(nl, box, sp, bl_x1, win=2.2):
    x0, y0, x1, y1 = box; yc = int((y0 + y1) / 2); hb = int(0.65 * sp)
    band = nl[yc - hb: yc + hb + 1]
    occ = band.any(axis=0)
    if bl_x1 is not None: occ[: int(bl_x1) + 2] = False
    x = int(x1) + 2
    while x > 0 and not occ[x]: x -= 1          # first ink at or left of the head's right edge
    xr = x
    while x > 0 and occ[x - 1]: x -= 1          # head run's left edge
    head_left, head_run = x, (xr - x + 1) / sp
    g = 0; xx = x - 1
    while xx > 0 and not occ[xx] and g < win * sp: g += 1; xx -= 1
    if g >= win * sp or xx <= 0: return dict(head_left=head_left, head_run_sp=head_run, sign=None)
    sr = xx
    while xx > 0 and occ[xx - 1]: xx -= 1
    sl = xx
    col = nl[yc - int(2.4 * sp): yc + int(2.4 * sp) + 1, sl: sr + 1].any(axis=1)
    h = col.sum() / sp
    # 2D joins: sign pixel vs head pixel, and does the sign's piece reach the barline
    n, lab = cv2.connectedComponents(nl[yc - int(4 * sp): yc + int(4 * sp), max(0, sl - 4): int(x1) + 4], connectivity=8)
    sub = lab; ox = max(0, sl - 4); oy = yc - int(4 * sp)
    def lab_at(xs, ys0, ys1):
        v = sub[ys0 - oy: ys1 - oy + 1, xs - ox]; v = v[v > 0]
        return set(v.tolist())
    sl_labs = set(); hd_labs = set()
    for xs in range(sl, sr + 1): sl_labs |= lab_at(xs, yc - hb, yc + hb)
    for xs in range(head_left, xr + 1): hd_labs |= lab_at(xs, yc - hb, yc + hb)
    joined = bool(sl_labs & hd_labs)
    comp_w = 0; comp_h = 0
    for L in sl_labs:
        xs = np.where((sub == L).any(axis=0))[0]; comp_w = max(comp_w, (xs.max() - xs.min() + 1) / sp)
        ys = np.where((sub == L).any(axis=1))[0]; comp_h = max(comp_h, (ys.max() - ys.min() + 1) / sp)
    return dict(head_left=head_left, head_run_sp=head_run, sign=dict(left=sl, right=sr, w_sp=(sr - sl + 1) / sp, h_sp=float(h)),
                gap_px=g, gap_sp=g / sp, joined_2d=joined, comp_w_sp=float(comp_w), comp_h_sp=float(comp_h),
                touches_barline=(bl_x1 is not None and sl <= bl_x1 + 3))
