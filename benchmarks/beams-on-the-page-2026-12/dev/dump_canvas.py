"""Dev only (lane 2.402): the page canvas the page stroke map is built on (staff-erased bands + page raster, barline columns carved), from the master
cell map (no detector, no OCR), saved packed for offline work, with the cells' page rectangles and upscale factors."""
import json, sys, pathlib, time
import numpy as np
from tools.omr.staged import cell_map as CM
from tools.omr.staged import page_strokes as PS
from tools.omr.staged import barline_columns as BC

PDF = {"litolff": "library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": "library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
plate = sys.argv[1]
out = pathlib.Path("out/2402")
for p in [int(x) for x in sys.argv[2].split(",")]:
    t0 = time.time()
    [(pws, cells)] = CM.load_prepared(PDF[plate], [p], root="library/_shared-records/cell-maps")
    asm = PS.assemble(pws, cells)
    sp = PS.page_spacing(pws)
    cols = BC.fit_columns(pws)
    took = []
    PS.carve_columns(asm.canvas, cols, sp, took)
    ink = asm.canvas == 0
    raw = pws.page.binary == 0
    np.savez_compressed(out / ("canvas_%s_%d.npz" % (plate, p)), bits=np.packbits(ink, axis=1), raw=np.packbits(raw, axis=1), shape=np.array(ink.shape))
    geo = dict(sp=sp, cells=[dict(page=c.page_index, staff=c.staff_index, measure=c.measure_index, rect=list(c.bbox_page_px), up=c.upscale_factor)
                             for c in cells],
               staves=[dict(i=s.staff_index, sys=getattr(s, "system_index", None), lines=[float(v) for v in getattr(s, "line_ys", []) or []],
                            spacing=float(s.line_spacing_px)) for s in pws.staves])
    (out / ("geo_%s_%d.json" % (plate, p))).write_text(json.dumps(geo))
    print(plate, p, ink.shape, "sp %.1f" % sp, "%.1fs" % (time.time() - t0))
