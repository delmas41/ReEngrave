"""ROADMAP 2.554 step 0 Q3: what `f_dot_places` took for the two dots at a header, drawn on the crop (green squares = the two places it
measured, with its two fills), and how many separate ink pieces stand in the dot window. TEST TOOLING.
   python3 fdots.py SCORE PAGE SYSTEM STAFF OUT.png"""
import sys, os, json
import numpy as np, cv2
sys.path.insert(0, "."); sys.path.insert(0, "benchmarks/c-clef-by-its-ink-2554-2026-12")
import probe as P
from tools.omr.staged import clef_pagewide as CP
os.environ[CP.ENV_F_NEVER_ON_C_UPRIGHTS] = "0"      # show what the F reader sees WITHOUT 2.539's refusal

def fdots(k, page, si, li, outpng=None, b=None):
    h = P.header(k, page, si, li, b=b)
    ink, ll, sp, xa, xb = h["ink"], h["lines"], h["sp"], h["xa"], h["xb"]
    place = [xa, ll[0] - 2.5 * sp, xb, ll[4] + 2.5 * sp]
    bl = CP.barline_left_of(ink, ll, sp, place[0] - 0.5 * sp, place[0] + 0.8 * sp)
    if bl is not None and bl + 1 < place[2]:
        place = [float(bl + 1), place[1], place[2], place[3]]
    pc = CP.glyph_piece(ink, place, ll, sp)
    if pc is None:
        return None
    box = pc["box"]
    core = CP.f_body(ink, box, ll, sp, wide=True, core=True)
    right = float(core[2]) if core else float(CP.f_body(ink, box, ll, sp, wide=True)[2])
    fp = CP.f_dot_places(ink, [box[0], box[1], right, box[3]], ll, sp)
    # the two places the reader measured: x = fp["x"], one square in each of the two spaces above and below line 4 (ll[1])
    half = max(1, int(round(CP.F_DOT_SQUARE_SPACES * sp / 2.0)))
    res = {"piece_box": [round(v) for v in box], "right_used": round(right), "x": fp["x"], "upper": fp["upper"], "lower": fp["lower"],
           "passed": fp["passed"], "sp": round(sp, 1)}
    # the F dots as separate pieces: ink (lines cleared) in a 1.3-sp-wide window at x, rows from line 1 to line 3, split by paper
    if fp["x"] is not None:
        x = int(fp["x"]); sub = ink[int(ll[0]):int(ll[2]) + 1, max(0, x - half - int(0.3 * sp)):x + half + int(0.3 * sp)].astype(np.uint8)
        sub = CP._without_lines(sub.astype(bool), [int(round(l - ll[0])) for l in ll[:3]], max(1, int(round(0.08 * sp))), full_rows_only=True).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(sub, connectivity=8)
        res["pieces_in_dot_window"] = int(n - 1)
        res["piece_heights_sp"] = sorted([round(float(st[i, 3]) / sp, 2) for i in range(1, n)], reverse=True)[:4]
    if outpng:
        y0, y1 = int(ll[0] - 3 * sp), int(ll[4] + 3 * sp); x0 = int(xa - 1.5 * sp); x1 = int(xb + 1.0 * sp)
        im = (255 - h["b"][y0:y1, x0:x1].astype(np.uint8) * 255) if h["b"].max() == 1 else h["b"][y0:y1, x0:x1].copy()
        im = cv2.cvtColor(im, cv2.COLOR_GRAY2BGR); f = 3
        im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_NEAREST)
        if fp["x"] is not None:
            for lo, hi, col in ((ll[0], ll[1], (0, 160, 0)), (ll[1], ll[2], (0, 160, 0))):
                cy = (lo + hi) / 2.0; cx = fp["x"]
                cv2.rectangle(im, (int((cx - half - x0) * f), int((cy - half - y0) * f)), (int((cx + half - x0) * f), int((cy + half - y0) * f)), col, 2)
        cv2.rectangle(im, (int((box[0] - x0) * f), int((box[1] - y0) * f)), (int((box[2] - x0) * f), int((box[3] - y0) * f)), (255, 0, 0), 1)
        cv2.imwrite(outpng, im)
    return res

if __name__ == "__main__":
    a = sys.argv[1:]
    print(json.dumps(fdots(a[0], int(a[1]), int(a[2]), int(a[3]), a[4] if len(a) > 4 else None)))
