"""Round 3: write the PIPELINE's own page binary (`pipeline.prepare_pages(pdf, [p], dpi=600)` -> `pws.page.binary`, the raster GATHER's head reader
reads) for the three judged pages, as bool ink arrays, to RASTER_DIR (default: the session scratch). `core.ink` reads them with INK=pipeline.
Round 3 found the earlier harness raster (Sauvola on data_2593's rgb arrays) differs from it on ~6% of the ink pixels. Run from the repo root."""
import os, sys, numpy as np
sys.path.insert(0, '.')
from tools.omr.staged import lane_report as L, pipeline as P
OUT = os.environ.get('RASTER_DIR', '/private/tmp/claude-501/s/939606582134/scratchpad/rasters')
os.makedirs(OUT, exist_ok=True)
for plate, page in (('litolff', 2), ('litolff', 3), ('brahms', 1)):
    x = list(P.prepare_pages(str(L.LIB / L.PLATES[plate]['pdf']), [page], dpi=600))[0]
    pws = x[0] if isinstance(x, tuple) else x
    np.save(f'{OUT}/{plate}_{page}.npy', pws.page.binary == 0)
    print(plate, page, pws.page.binary.shape)
