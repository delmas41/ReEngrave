"""ROADMAP 2.471: print crops. One staff, its clef and key in view (header strip, left), the subject zone below it with a
thin box. Nothing of ours is drawn except the box (BLUE) -- and no reading is printed ON the crop (the reading goes in the file name / report).
    python3 crop.py --pdf PDF --page N --record REC --staff SYS.ST --out FILE.png [--box x0,y0,x1,y1] [--pad 1200]
"""
import argparse, sys
sys.path.insert(0, ".")
import numpy as np, cv2
from tools.omr.preprocessing import render_page

ap = argparse.ArgumentParser()
ap.add_argument("--pdf"); ap.add_argument("--page", type=int); ap.add_argument("--record", default=None)
ap.add_argument("--staff"); ap.add_argument("--box", default=None); ap.add_argument("--out")
ap.add_argument("--pad", type=int, default=900); ap.add_argument("--header", type=int, default=900)
ap.add_argument("--lines", default=None, help="5 comma separated page ys of the staff (skips the record)")
a = ap.parse_args()
sy, st = (int(x) for x in a.staff.split("."))
if a.lines:
    ys = [float(v) for v in a.lines.split(",")]; ext = (0, 99999)
else:
    from tools.omr.staged.record_io import load_record
    R = load_record(a.record)["record"]
    ys = ext = None
    for o in R["observations"]:
        if o["subject"] == f"staff/{a.page}/{sy}/{st}":
            if o["quantity"] == "staff_lines": ys = o["value"]
            if o["quantity"] == "staff_extent": ext = o["value"]
img = render_page(a.pdf, a.page, dpi=600)
rgb = img.rgb if hasattr(img, "rgb") else None
H, W = rgb.shape[:2]
sp = (ys[-1] - ys[0]) / 4.0
y0 = int(max(0, ys[0] - 3.2 * sp)); y1 = int(min(H, ys[-1] + 3.2 * sp))
x_left = int(max(0, ext[0] - 80))
strips = [rgb[y0:y1, x_left:min(W, x_left + a.header)].copy()]
if a.box:
    bx0, by0, bx1, by1 = (float(v) for v in a.box.split(","))
    cx = (bx0 + bx1) / 2
    xs = int(max(0, cx - a.pad / 2)); xe = int(min(W, xs + a.pad))
    zone = rgb[y0:y1, xs:xe].copy()
    cv2.rectangle(zone, (int(bx0 - xs), int(by0 - y0)), (int(bx1 - xs), int(by1 - y0)), (31, 111, 235)[::-1] if False else (235, 111, 31), 3)
    strips.append(zone)
w = max(s.shape[1] for s in strips)
pad = [np.pad(s, ((0, 6), (0, w - s.shape[1]), (0, 0)), constant_values=255) for s in strips]
out = np.vstack(pad)
cv2.imwrite(a.out, cv2.cvtColor(out, cv2.COLOR_RGB2BGR))
print(a.out, out.shape)
