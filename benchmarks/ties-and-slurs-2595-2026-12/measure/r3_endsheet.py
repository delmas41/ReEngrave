"""2.595 r3: crops of open ends for OUR look (rows of three). python3 r3_endsheet.py ENDS.json PROBE.json RASTER_DIR PLATE OUT.png INK[,INK] [MAX]"""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw
E = json.load(open(sys.argv[1])); P = json.load(open(sys.argv[2])); RD, PL, OUT = sys.argv[3], sys.argv[4], sys.argv[5]
kinds = set(sys.argv[6].split(",")); MAX = int(sys.argv[7]) if len(sys.argv) > 7 else 12
sel = [e for e in E if e["ink"] in kinds and e["word"] != "edge"][:MAX]
ims = []
for e in sel:
    ras = np.load(os.path.join(RD, "%s_%d.npy" % (PL, e["page"])), mmap_mode="r"); H, W = ras.shape
    sp = e["sp"]; ex, ey = e["end"]
    X0, X1, Y0, Y1 = int(max(0, ex - 4 * sp)), int(min(W, ex + 4 * sp)), int(max(0, ey - 3 * sp)), int(min(H, ey + 3 * sp))
    im = Image.fromarray(np.where(np.asarray(ras[Y0:Y1, X0:X1]), 0, 255).astype(np.uint8)).convert("RGB").resize(((X1 - X0) * 2, (Y1 - Y0) * 2))
    d = ImageDraw.Draw(im)
    pts = (P["rows"].get(e["row"]) or {}).get("points") or []
    d.line([((x - X0) * 2, (y - Y0) * 2) for x, y, *_ in pts if X0 <= x < X1], fill=(220, 0, 0), width=1)
    d.ellipse([(ex - X0) * 2 - 5, (ey - Y0) * 2 - 5, (ex - X0) * 2 + 5, (ey - Y0) * 2 + 5], outline=(0, 0, 255), width=2)
    d.text((2, 2), "%s %s %s %s | %s" % (e["row"][-5:], e["side"], e["word"][:22], e["ink"], e.get("truth")), fill=(0, 120, 0))
    ims.append(im)
w = max(i.width for i in ims); h = max(i.height for i in ims)
s = Image.new("RGB", (3 * w, ((len(ims) + 2) // 3) * h), "white")
for k, i in enumerate(ims):
    s.paste(i, ((k % 3) * w, (k // 3) * h))
s.save(OUT); print(OUT, len(ims))
