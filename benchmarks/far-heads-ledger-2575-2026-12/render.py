"""Render the three owner pages once (600 dpi, the pipeline's own render_page: deskewed, the frame the record's boxes are in) and cache grey."""
import sys, numpy as np, cv2
from common import *
from tools.omr.preprocessing import render_page

def page_gray(plate, page):
    f = OUT / ("raster_%s_%d.npy" % (plate, page))
    if f.exists():
        return np.load(f)
    pi = render_page(PDF[plate], page, dpi=600)
    g = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY)
    np.save(f, g)
    return g

if __name__ == "__main__":
    for pl, d in PLATES.items():
        for p in d["pages"]:
            g = page_gray(pl, p); print(pl, p, g.shape, flush=True)
