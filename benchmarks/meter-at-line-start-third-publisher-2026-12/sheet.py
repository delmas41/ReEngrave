"""2.477 step 0: the left end of every system (all staves), print only, nothing of ours drawn."""
import sys, collections
sys.path.insert(0, ".")
import numpy as np, cv2
from tools.omr.preprocessing import render_page
from tools.omr.staged.record_io import load_record
pdf, rec, out, tag = sys.argv[1:5]
width = int(sys.argv[5]) if len(sys.argv) > 5 else 1500
R = load_record(rec)["record"]
lines = collections.defaultdict(dict); ext = {}
for o in R["observations"]:
    p = o["subject"].split("/")
    if p[0] == "staff" and o["quantity"] == "staff_lines":
        lines[(int(p[1]), int(p[2]))][int(p[3])] = o["value"]
    if p[0] == "staff" and o["quantity"] == "staff_extent":
        ext[(int(p[1]), int(p[2]), int(p[3]))] = o["value"]
pages = sorted({k[0] for k in lines})
for pg in pages:
    img = render_page(pdf, pg, dpi=600); rgb = img.rgb
    for (p, s), st in sorted(lines.items()):
        if p != pg: continue
        ys = [y for v in st.values() for y in v]
        x0 = min(ext.get((p, s, k), (99999,))[0] for k in st)
        sp = (st[min(st)][-1] - st[min(st)][0]) / 4
        y0 = int(max(0, min(ys) - 4 * sp)); y1 = int(max(ys) + 4 * sp)
        xa = int(max(0, x0 - 250)); crop = rgb[y0:y1, xa:xa + width]
        f = f"{out}/{tag}_p{p}_s{s}.png"
        cv2.imwrite(f, cv2.cvtColor(crop, cv2.COLOR_RGB2BGR)); print(f, crop.shape, "x0", x0)
