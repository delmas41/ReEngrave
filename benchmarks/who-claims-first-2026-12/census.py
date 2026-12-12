"""2.431 census (needs run_on_trial.patch applied; reads a tremin_<plate>_<page>.npz saved by a one-page --through gather probe): stems whose ink runs on past their stroke through ink crossing both sides, and the detector head boxes standing there."""
import os, sys, numpy as np
sys.path.insert(0, os.getcwd())
from tools.omr.staged import page_tremolo as PT, gather as G
P = (sys.argv[3] if len(sys.argv) > 3 else ".") + "/"
plate, pg = sys.argv[1], int(sys.argv[2])
z = np.load(P + "tremin_%s_%d.npz" % (plate, pg)); H, W = z["shape"]
ink = np.unpackbits(z["ink"], axis=1)[:, :W].astype(bool); sp = float(z["sp"]); lp = float(z["line_px"])
stems = [(int(r[0]), tuple(float(v) for v in r[1:])) for r in z["stems"]]
heads = [tuple(r) for r in z["heads"]]
ri = PT.lines_aside(ink, lp, sp)
os.environ[PT.RUN_ON_ENV] = "0"
sl, _ = PT.read_page(ink, stems, heads, sp, lp, [tuple(r) for r in z["held"]], None)
slb = [s["box"] for s in sl]
n_run = n_cross = 0; boxes = []
for o, b in stems:
    look, core = PT.stem_run_on(ri, b, sp)
    if core is None: continue
    n_run += 1
    c0, c1 = core; nb = max(2, int(round(0.12 * sp)))
    for (ya, yb) in ((int(look[1]), int(b[1])), (int(b[1] + b[3]), int(look[1] + look[3]))):
        if yb - ya < 0.3 * sp: continue
        L = ri[ya:yb, c0 - 2 - nb:c0 - 2].mean(axis=1) >= 0.6; R = ri[ya:yb, c1 + 1:c1 + 1 + nb].mean(axis=1) >= 0.6
        if (L & R).sum() < 0.2 * sp: continue
        n_cross += 1
        for hx, hy, hw, hh in heads:
            cx, cy = hx + hw / 2, hy + hh / 2
            if c0 - 1.0 * sp <= cx <= c1 + 1.0 * sp and ya <= cy <= yb:
                if not any(s[0] <= cx <= s[2] and s[1] <= cy <= s[3] for s in slb):
                    boxes.append((o, [int(hx), int(hy), int(hx + hw), int(hy + hh)], (ya, yb)))
print(plate, pg, "stems run on:", n_run, "run-on stretches crossed both sides:", n_cross, "head boxes there (no slash claim):", len(boxes))
for x in boxes[:60]: print("  ", x)
