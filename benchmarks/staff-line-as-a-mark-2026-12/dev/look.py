"""My-look crops (NOT for Sean): left raw print | right: black kept, light grey erased inside the model band, red erased outside it (lost), blue line rows kept (fused)."""
import sys, json, numpy as np
from PIL import Image
import linemodel as M
plate, p = sys.argv[1], int(sys.argv[2]); out = sys.argv[3]
boxes = json.loads(sys.argv[4])
raw, er, ca, geo, mods = M.page_models(plate, p)
sp = geo["sp"]; S = 4 if plate == "litolff" else 2
core = np.zeros_like(raw); tolb = np.zeros_like(raw)
for si, ls in mods.items():
    for m in ls:
        if m is None: continue
        for i in range(m["x1"] - m["x0"]):
            t, bt = int(round(m["top"][i])), int(round(m["bot"][i]))
            core[t:bt + 1, m["x0"] + i] = True; tolb[t - 1:bt + 2, m["x0"] + i] = True
for n, (x0, y0, x1, y1) in enumerate(boxes):
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    hw = max((x1 - x0) // 2 + int(1.5 * sp), int(2 * sp)); hh = int(2.5 * sp)
    a, b, c, d = max(0, cy - hh), cy + hh, max(0, cx - hw), cx + hw
    R, E, C, T = raw[a:b, c:d], er[a:b, c:d], core[a:b, c:d], tolb[a:b, c:d]
    left = np.stack([np.where(R, 0, 255).astype(np.uint8)] * 3, -1)
    rgb = np.full(R.shape + (3,), 255, np.uint8)
    rgb[E] = 0; rgb[E & C] = (40, 90, 230)
    rgb[R & ~E & T] = (200, 200, 200); rgb[R & ~E & ~T] = (230, 40, 40)
    sep = np.full((R.shape[0], 4, 3), 160, np.uint8)
    im = np.concatenate([left, sep, rgb], 1)
    Image.fromarray(im).resize((im.shape[1] * S, im.shape[0] * S), Image.NEAREST).save(f"{out}_{n}.png")
