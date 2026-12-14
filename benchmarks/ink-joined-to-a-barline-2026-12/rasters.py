"""ROADMAP 2.476: render the pipeline's own page binary (`render_page`, the raster the gather reads) for the census pages and cache it packed.
    python3 benchmarks/ink-joined-to-a-barline-2026-12/rasters.py OUTDIR"""
import sys, pathlib, numpy as np
from tools.omr.preprocessing import render_page
from tools.omr.staged.lane_report import LIB, PLATES
WANT = {"litolff": [1, 2, 3, 4, 6, 8, 9, 10, 11, 16], "brahms": [0, 1, 4, 5, 8, 12, 14, 19, 25]}

def cached(outdir, plate, page):
    f = pathlib.Path(outdir) / f"{plate}.{page}.npz"
    if f.exists():
        z = np.load(f); sh = tuple(z["shape"]); return np.unpackbits(z["bits"])[:sh[0] * sh[1]].reshape(sh).astype(bool)
    b = render_page(str(LIB / PLATES[plate]["pdf"]), page).binary
    ink = np.asarray(b) == 0
    np.savez_compressed(f, bits=np.packbits(ink), shape=np.array(ink.shape))
    return ink

if __name__ == "__main__":
    for plate, pages in WANT.items():
        for p in pages:
            ink = cached(sys.argv[1], plate, p); print(plate, p, ink.shape, int(ink.sum()), flush=True)
