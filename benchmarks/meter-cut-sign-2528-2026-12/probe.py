"""2.528 trace probe: per staff, the best plain-C match (score, x, stroke fill) in the meter slot, and the cleared-floor read. READ ONLY."""
import sys, json
sys.path.insert(0, ".")
import cv2, numpy as np
from tools.omr.measure_extractor import detect_barlines
from tools.omr.preprocessing import render_page
from tools.omr.staff_detector import detect_staves
from tools.omr.staff_header import header_cells_for_page, header_windows_for_page
from tools.omr import time_signature_locator as T
from tools.omr import key_signature_template as K
from tools.omr.header_ink import staff_metrics
pdf, pages, out = sys.argv[1], [int(x) for x in sys.argv[2].split(",") if x.strip()], sys.argv[3]
cfg = dataclasses = None
import dataclasses
LS = dataclasses.replace(T.DEFAULT_LOCATOR_CONFIG, meters=T.LINE_START_METERS)
rows = []
for pi in pages:
    try:
        pws = detect_barlines(detect_staves(render_page(pdf, pi, dpi=600)))
        pws.staged_page_wide = True
        cells = header_cells_for_page(pws, windows=header_windows_for_page(pws))
    except Exception as e:
        print("ERR", pi, repr(e), flush=True); continue
    for si in sorted(cells):
        c = cells[si]
        try:
            x_min = K.claimed_header_edge(c, clef_within_spaces=T.LINE_START_CLEF_WITHIN_SPACES)
        except Exception as e:
            x_min = None
        tr = {}
        found = T.locate_time_signature(c, trace=tr, x_min_canonical=x_min, config=LS)
        prepared = T._ink_strip(c, LS)
        row = {"page": pi, "system": pws.staves[si].system_index, "staff": si, "x_min": x_min,
               "read": None if found is None else [found.raw, round(found.score, 3)],
               "table": tr.get("scores", [])[:3]}
        if prepared is not None:
            strip, pad, scale = prepared
            for (n, d, raw), tpl in T._meter_templates(LS.template_em_px, ((4, 4, "C"),)):
                resp = cv2.matchTemplate(strip, tpl, cv2.TM_CCOEFF_NORMED)
                if x_min is not None:
                    cut = int(np.ceil(x_min * scale)); resp[:, :max(cut, 0)] = -1.0
                _, sc, _, loc = cv2.minMaxLoc(resp)
                x, y = loc; h, w = tpl.shape
                box = strip[y:y + h, x:x + w]
                gt, gb = int(round(h * .25)), int(round(h * .75))
                half = LS.cut_stroke_centre_frac
                x0, x1 = int(round(w * (.5 - half))), int(round(w * (.5 + half)))
                col = box[gt:gb, x0:x1]
                fill = float((col.max(axis=1) > 127).mean()) if col.size else None
                bb = c.bbox_page_px
                row["C"] = {"score": round(float(sc), 3), "x_cell": round(x / scale, 1), "x_page": round((bb[0] if bb else 0) + (x / scale) / c.upscale_factor, 1),
                            "w_page": round(w / scale, 1), "fill": None if fill is None else round(fill, 2),
                            "space": round(staff_metrics(c)[0] / c.upscale_factor, 2)}
        rows.append(row)
    print("page", pi, "done", len(cells), flush=True)
json.dump(rows, open(out, "w"))
