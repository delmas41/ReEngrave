"""ROADMAP 2.561 Step 0, option 2 sized: the production detector shown ONLY the bar's empty place, enlarged.

    python3 look_again.py STEP0_NUMBERED.json OUTDIR [--scales 16,24,32] [--conf 0.10]

For every looked-at place of `step0.py` (the seeded 40 and his p2-p3 bars): crop the page's own raster (staff lines kept --
never erased before the detector) from 3 spaces left of the place to 3 right, the staff +/- 3.5 spaces beyond the place;
scale it so a staff space is S px (the production pass shows the model 16); call `YoloDetector.detect_image` (production
scan weights, read-only) and keep every box whose centre lies in the place. Reader-level only: no cell, no record, no
gather. Writes OUTDIR/look_again.json.
"""
import json
import pathlib
import sys

import cv2
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.omr.preprocessing import render_page  # noqa: E402
from tools.omr.yolo_detector import YoloDetector  # noqa: E402

LIB = pathlib.Path("/Users/seanjohnson/Desktop/ReEngrave/library")
WEIGHTS = ROOT / "omr-weights" / "deepscoresv2-yolov8l-hollow-graft-shift09-2026-09-04.pt"
PDF = LIB / "editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"


def main(src, outdir, scales=(16, 24, 32), conf=0.10):
    bars = [b for b in json.load(open(src)) if b.get("crop")]
    det = YoloDetector(WEIGHTS)
    out = []
    page = None
    for b in sorted(bars, key=lambda r: r["page"]):
        if b["page"] != page:
            page = b["page"]
            rgb = render_page(str(PDF), page, dpi=600).rgb
        S = b["space_page_px"]
        px0, py0, px1, py1 = b["place_px"]
        x0, x1 = int(px0 - 3 * S), int(px1 + 3 * S)
        y0, y1 = int(py0 - 3.5 * S), int(py1 + 3.5 * S)
        crop = rgb[max(0, y0):y1, max(0, x0):x1]
        row = {"look_no": b["look_no"], "cell": b["cell"], "seeded": b["seeded"], "by_scale": {}}
        for s in scales:
            k = s / S
            im = cv2.resize(crop, (int(crop.shape[1] * k), int(crop.shape[0] * k)), interpolation=cv2.INTER_CUBIC)
            imgsz = max(64, int(np.ceil(max(im.shape[:2]) / 32.0)) * 32)
            hits = []
            for name, cf, (a, bb, c, d) in det.detect_image(cv2.cvtColor(im, cv2.COLOR_RGB2BGR), conf, imgsz):
                cx = (a + c) / 2 / k + max(0, x0)
                cy = (bb + d) / 2 / k + max(0, y0)
                if px0 - 0.3 * S <= cx <= px1 + 0.3 * S and py0 <= cy <= py1:
                    hits.append((name, round(cf, 3)))
            row["by_scale"][s] = sorted(hits, key=lambda h: -h[1])
        out.append(row)
        print(row["look_no"], row["cell"], {s: [h for h in v if h[0].startswith("rest")] for s, v in row["by_scale"].items()}, flush=True)
    json.dump(out, open(pathlib.Path(outdir) / "look_again.json", "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1:]
    kw = {}
    if "--scales" in a:
        i = a.index("--scales")
        kw["scales"] = tuple(int(v) for v in a[i + 1].split(","))
        del a[i:i + 2]
    if "--conf" in a:
        i = a.index("--conf")
        kw["conf"] = float(a[i + 1])
        del a[i:i + 2]
    main(a[0], a[1], **kw)
