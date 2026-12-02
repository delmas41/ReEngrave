"""ROADMAP 2.379 step 0 -- the ink components of a page region, each in its own colour, with the claim rectangle given drawn (reading only).

    python3 benchmarks/arc-unwitnessed-2026-11/r5_components.py PLATE PAGE X0 Y0 X1 Y1 OUT_PNG [RX0 RY0 RX1 RY1] [--carve BX0,BX1 ...]

`--carve` blanks barline columns first (the page arc reader's canvas carves them); prints each component's box and whether it is wholly inside the rectangle.
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from r5_crop import page_binary  # noqa: E402


def main(a):
    import cv2
    from PIL import Image, ImageDraw
    carve = []
    if "--carve" in a:
        i = a.index("--carve")
        carve = [tuple(int(v) for v in s.split(",")) for s in a[i + 1:]]
        a = a[:i]
    plate, page = a[0], int(a[1])
    x0, y0, x1, y1 = map(int, a[2:6])
    out = pathlib.Path(a[6])
    rect = [float(v) for v in a[7:11]] if len(a) >= 11 else None
    b = page_binary(plate, page)
    ink = (b[y0:y1, x0:x1] == 0).astype(np.uint8)
    for c0, c1 in carve:
        ink[:, max(0, c0 - x0):max(0, c1 - x0 + 1)] = 0
    n, lab, st, _ = cv2.connectedComponentsWithStats(ink, connectivity=8)
    rng = np.random.RandomState(3)
    col = rng.randint(40, 220, size=(n, 3)).astype(np.uint8)
    col[0] = 255
    im = Image.fromarray(col[lab])
    k = 3
    im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    d = ImageDraw.Draw(im)
    if rect:
        d.rectangle([(rect[0] - x0) * k, (rect[1] - y0) * k, (rect[2] - x0) * k, (rect[3] - y0) * k], outline=(255, 0, 0), width=2)
    for i in range(1, n):
        bx, by, bw, bh, area = st[i]
        if area < 20:
            continue
        inside = None
        if rect:
            inside = bx + x0 >= rect[0] - 1 and by + y0 >= rect[1] - 1 and bx + x0 + bw <= rect[2] + 1 and by + y0 + bh <= rect[3] + 1
        print(i, [bx + x0, by + y0, bx + x0 + bw, by + y0 + bh], area, "inside" if inside else "")
    im.save(out)


if __name__ == "__main__":
    main(sys.argv[1:])
