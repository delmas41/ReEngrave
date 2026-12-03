"""ROADMAP 2.378 stage 5b -- look at what each real-pixel control gives up (from the test fixture alone, no page load).

    python3 benchmarks/claim-order-2026-12/stage5b_crops.py       # -> benchmarks/claim-order-2026-12/stage5b/crops/<case>.png

Black = the ink of the page strokes in the window (the page map's own masks, 16 px a space); RED = what the rule makes the word give up; BLUE = the note part's ink it runs into;
thin green box = the word's own rectangle (where the reader looked). One case a panel, nothing else drawn.
"""
import pathlib
import sys

import numpy as np

W = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(W))
from tools.omr.tests import test_word_yields_touch_2_378_s5b as T  # noqa: E402
from tools.omr.staged import word_ink as WI  # noqa: E402
import cv2  # noqa: E402

OUT = pathlib.Path(__file__).parent / "stage5b" / "crops"
OUT.mkdir(parents=True, exist_ok=True)
Z = 4
for name, c in T._meta().items():
    pm = T._pm(name)
    sp = c["sp"]
    x0, y0, x1, y1 = c["rect"]
    pad = 2.5 * sp
    wx0, wy0, wx1, wy1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    parts = T._parts(name)
    if c["kind"] == "dynamic":
        got = WI.yield_touch(pm, c["rect"], sp, parts)
        gave, to = got["page_strokes"], {y[2] for y in got["yielded"]}
    else:
        r = T._word(name)
        gave, to = [y[0] for y in r["yielded"]], {y[2] for y in r["yielded"] if y[2] >= 0}
    s = pm.scale
    h, w = int((wy1 - wy0) * s * Z) + 1, int((wx1 - wx0) * s * Z) + 1
    img = np.full((h, w, 3), 255, np.uint8)

    def paint(i, col):
        m, mx, my = pm.masks[i]
        if not getattr(m, "size", 0):
            return
        ys, xs = np.nonzero(m)
        px = ((mx + xs + 0.5) / s - wx0) * s * Z
        py = ((my + ys + 0.5) / s - wy0) * s * Z
        for a, b in zip(px.astype(int), py.astype(int)):
            if 0 <= a < w and 0 <= b < h:
                img[max(0, b - 1):b + 2, max(0, a - 1):a + 2] = col

    b = WI._boxes(pm)
    for i in range(len(pm.strokes)):
        if b[i, 2] >= wx0 and b[i, 0] <= wx1 and b[i, 3] >= wy0 and b[i, 1] <= wy1:
            paint(i, (0, 0, 0))
    for j in to:
        paint(int(j), (235, 90, 30))                        # BGR: blue
    for i in gave:
        paint(int(i), (40, 40, 230))                        # BGR: red
    cv2.rectangle(img, (int((x0 - wx0) * s * Z), int((y0 - wy0) * s * Z)), (int((x1 - wx0) * s * Z), int((y1 - wy0) * s * Z)), (60, 170, 60), 1)
    cv2.imwrite(str(OUT / ("%s.png" % name)), img)
    print(name, "gave", sorted(gave), "to", sorted(to))
