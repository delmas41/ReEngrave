"""ROADMAP 2.369 r5b -- one plain crop of a 600-dpi page (for LOOKING; nothing drawn unless --box x0,y0,x1,y1 is given).

    python3 benchmarks/hairpin-claim-2026-12/crop_page.py PLATE PAGE X0 Y0 X1 Y1 OUT.png [--box x0,y0,x1,y1 ...] [--scale S]
"""
import os
import sys

sys.path.insert(0, os.getcwd())
from PIL import Image, ImageDraw  # noqa: E402

from tools.omr.preprocessing import render_page  # noqa: E402

LIB = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/"
PDF = {"brahms": LIB + "brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf",
       "litolff": LIB + "beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"}

if __name__ == "__main__":
    a = sys.argv
    plate, page = a[1], int(a[2])
    x0, y0, x1, y1 = map(int, a[3:7])
    out = a[7]
    boxes = [tuple(map(float, a[i + 1].split(","))) for i, v in enumerate(a) if v == "--box"]
    sc = float(a[a.index("--scale") + 1]) if "--scale" in a else 1.0
    im = Image.fromarray(render_page(PDF[plate], page, dpi=600).rgb).convert("RGB").crop((x0, y0, x1, y1))
    dr = ImageDraw.Draw(im)
    for b in boxes:
        dr.rectangle([b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0], outline=(255, 120, 0), width=3)
    if sc != 1.0:
        im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    im.save(out)
    print(im.size)
