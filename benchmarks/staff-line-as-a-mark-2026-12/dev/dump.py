"""2.430 study: dump raw page, erased canvas (before carve), carved canvas, cell geometry for a page. Read-only."""
import os
import json, sys, pathlib, time
import numpy as np
from tools.omr.staged import cell_map as CM
from tools.omr.staged import page_strokes as PS
from tools.omr.staged import barline_columns as BC
L = "/Users/seanjohnson/Desktop/ReEngrave/library/"
PDF = {"litolff": L+"editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf",
       "brahms": L+"editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf"}
out = pathlib.Path(os.environ.get("STUDY_2430_DIR", "out/2430/dump/"))
out.mkdir(exist_ok=True)
plate = sys.argv[1]
for p in [int(x) for x in sys.argv[2].split(",")]:
    t0 = time.time()
    [(pws, cells)] = CM.load_prepared(PDF[plate], [p])
    asm = PS.assemble(pws, cells)
    erased = asm.canvas.copy()
    sp = PS.page_spacing(pws)
    cols = BC.fit_columns(pws)
    took = []
    PS.carve_columns(asm.canvas, cols, sp, took)
    raw = pws.page.binary == 0
    np.savez_compressed(out / f"{plate}_{p}.npz", raw=np.packbits(raw, axis=1), erased=np.packbits(erased == 0, axis=1),
                        carved=np.packbits(asm.canvas == 0, axis=1), shape=np.array(raw.shape))
    geo = dict(sp=sp, stats={k: v for k, v in asm.stats.items() if k != "per_staff"},
               cells=[dict(staff=c.staff_index, system=getattr(c, "system_index", None), measure=c.measure_index, rect=list(map(float, c.bbox_page_px)), up=c.upscale_factor,
                           lys=[float(v) for v in (getattr(c, "staff_line_ys_canonical", None) or [])], ishape=list(c.image.shape[:2])) for c in cells],
               staves=[dict(i=s.staff_index, sys=getattr(s, "system_index", None), lines=[float(v) for v in getattr(s, "line_ys", []) or []],
                            spacing=float(s.line_spacing_px), x0=float(getattr(s, "x_start", 0) or 0), x1=float(getattr(s, "x_end", 0) or 0)) for s in pws.staves],
               bands=[[int(s.staff_index), int(a), int(b)] for s, a, b in PS.bands(pws)])
    (out / f"{plate}_{p}.json").write_text(json.dumps(geo))
    print(plate, p, raw.shape, "sp %.2f" % sp, "up", sorted(set(round(c.upscale_factor, 2) for c in cells))[:5], "%.1fs" % (time.time() - t0), flush=True)
