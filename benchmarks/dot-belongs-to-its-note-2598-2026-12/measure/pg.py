"""2.598 helper: render a library page at 600 dpi (the pipeline's page frame), cache as npy gray in the scratch dir, and crop."""
import os, sys, pathlib, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import lane_report as L
from tools.omr.preprocessing import render_page
SCR = pathlib.Path("/private/tmp/claude-501/s/939606582134/scratchpad/pages"); SCR.mkdir(exist_ok=True)
LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library")
def page(plate, pg):
    f = SCR / ("%s_%d.npy" % (plate, pg))
    if f.exists():
        return np.load(f, mmap_mode="r")
    rgb = render_page(str(LIB / L.PLATES[plate]["pdf"]), pg, dpi=600).rgb
    g = rgb.mean(axis=2).astype(np.uint8) if rgb.ndim == 3 else rgb
    np.save(f, g)
    return np.load(f, mmap_mode="r")
if __name__ == "__main__":
    plate, pg = sys.argv[1], int(sys.argv[2]); x0, y0, x1, y1 = map(int, sys.argv[3:7]); out = sys.argv[7]; k = int(sys.argv[8]) if len(sys.argv) > 8 else 6
    from PIL import Image
    g = page(plate, pg)
    print(g.shape, L.PLATES[plate])
    im = Image.fromarray(np.array(g[y0:y1, x0:x1])).convert("RGB")
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    im.save(out)
