"""ROADMAP 2.478 step 0 (READ ONLY): the left end of one system, every staff, from the page raster, for OUR look at the printed clefs.
Thin marks drawn: GREEN vertical = the record's cell 0 left edge, RED vertical = cell 1's left edge (cell 0's right), BLUE tick = staff index
at the left margin. No reading is drawn.
    python3 system_strip.py --pdf PDF --page N --record REC --system S --out FILE.png [--width 1100] [--scale 0.5]"""
import argparse, json, sys
sys.path.insert(0, ".")
import numpy as np, cv2
from tools.omr.preprocessing import render_page
from tools.omr.staged.record_io import load_record

ap = argparse.ArgumentParser()
ap.add_argument("--pdf"); ap.add_argument("--page", type=int); ap.add_argument("--record"); ap.add_argument("--system", type=int)
ap.add_argument("--out"); ap.add_argument("--width", type=int, default=1100); ap.add_argument("--scale", type=float, default=0.5)
ap.add_argument("--x0", type=int, default=None)
a = ap.parse_args()
R = load_record(a.record)["record"]
lines, cells = {}, {}
for o in R["observations"]:
    p = o["subject"].split("/")
    if o["quantity"] == "staff_lines" and int(p[1]) == a.page and int(p[2]) == a.system:
        lines[int(p[3])] = o["value"]
    if o["quantity"] == "cell_box" and int(p[1]) == a.page and int(p[2]) == a.system and int(p[4]) in (0, 1):
        cells[(int(p[3]), int(p[4]))] = o["value"]
rgb = render_page(a.pdf, a.page, dpi=600).rgb.copy()
H, W = rgb.shape[:2]
ys = [v for l in lines.values() for v in l]
y0, y1 = int(max(0, min(ys) - 120)), int(min(H, max(ys) + 120))
x0 = a.x0 if a.x0 is not None else int(max(0, min(c[0] for c in cells.values()) - 150))
for (st, k), c in cells.items():
    ls = lines.get(st)
    if not ls: continue
    col = (0, 160, 0) if k == 0 else (220, 0, 0)
    cv2.line(rgb, (int(c[0]), int(ls[0]) - 10), (int(c[0]), int(ls[-1]) + 10), col, 2)
for st, ls in lines.items():
    cv2.putText(rgb, str(st), (x0 + 5, int(ls[2]) + 10), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 230), 3)
crop = rgb[y0:y1, x0:min(W, x0 + a.width)]
crop = cv2.resize(crop, None, fx=a.scale, fy=a.scale, interpolation=cv2.INTER_AREA)
cv2.imwrite(a.out, cv2.cvtColor(crop, cv2.COLOR_RGB2BGR))
print(a.out, crop.shape)
