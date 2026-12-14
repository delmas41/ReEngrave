"""2.477 probe: per header cell, the meter slot edge and the template read, base vs variants. READ ONLY."""
import sys, json, dataclasses
sys.path.insert(0, ".")
import cv2, numpy as np
from tools.omr.measure_extractor import detect_barlines
from tools.omr.preprocessing import render_page
from tools.omr.staff_detector import detect_staves
from tools.omr.staff_header import header_cells_for_page, header_windows_for_page
from tools.omr import key_signature_template as K
from tools.omr import time_signature_locator as T
from tools.omr.header_ink import staff_metrics
pdf, pages, out = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3]
cfg = K.DEFAULT_TEMPLATE_CONFIG
C48 = dataclasses.replace(T.DEFAULT_LOCATOR_CONFIG, meters=T.DEFAULT_METERS + ((4, 8, "4/8"),))
Xs = (3, 4, 5, 6, 8)
def edge_variant(c, xmax_sp):
    m = staff_metrics(c)
    if m is None: return None, None
    spacing = m[0]
    image = c.image_no_staff if c.image_no_staff is not None else c.image
    if image.ndim == 3: image = image[:, :, 0]
    space = cfg.template_em_px / 4.0; scale = space / spacing
    ink = cv2.resize((255 - image).astype(np.uint8), None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    Tm = K._templates(cfg.template_em_px)
    best = None
    for name in ("gClef", "fClef", "cClef"):
        t = Tm.get(name)
        if t is None or t.shape[0] > ink.shape[0] or t.shape[1] > ink.shape[1]: continue
        r = cv2.matchTemplate(ink, t, cv2.TM_CCOEFF_NORMED)
        if xmax_sp is not None:
            r[:, int(xmax_sp * space) + 1:] = -1.0
        _, s, _, loc = cv2.minMaxLoc(r)
        if best is None or s > best[0]: best = (float(s), loc[0] + t.shape[1], name, loc[0])
    if best is None or best[0] < cfg.clef_min_score: return None, best
    edge = float(best[1]); gap = 2.0 * space; cands = []
    for _sign, glyph in K.ACCIDENTAL_GLYPHS:
        t = Tm.get(glyph)
        if t is None or t.shape[0] > ink.shape[0] or t.shape[1] > ink.shape[1]: continue
        r = cv2.matchTemplate(ink, t, cv2.TM_CCOEFF_NORMED)
        ys, xs = np.where(r >= cfg.min_score)
        cands.extend((int(x), int(x) + t.shape[1]) for x in set(xs.tolist()))
    for x0, x1 in sorted(cands):
        if x0 < edge - space * 0.5: continue
        if x0 - edge <= gap: edge = max(edge, float(x1))
    return edge / scale, best
f = lambda r: None if r is None else r.raw
rows = []
for pi in pages:
    try:
        pws = detect_barlines(detect_staves(render_page(pdf, pi, dpi=600)))
        cells = header_cells_for_page(pws, windows=header_windows_for_page(pws))
    except Exception as e:
        print("ERR", pi, e, flush=True); continue
    for si in sorted(cells):
        c = cells[si]; m = staff_metrics(c)
        if m is None: continue
        sp = m[0]
        e0 = K.claimed_header_edge(c)
        row = {"page": pi, "system": pws.staves[si].system_index, "staff": si,
               "edge0": None if e0 is None else round(e0 / sp, 2),
               "read0": f(T.locate_time_signature(c, x_min_canonical=e0)),
               "read0_48": f(T.locate_time_signature(c, x_min_canonical=e0, config=C48)),
               "noslot": f(T.locate_time_signature(c, x_min_canonical=None))}
        _, b = edge_variant(c, None)
        row["clef_free"] = None if b is None else [b[2], round(b[0], 3), round(b[3] / (cfg.template_em_px / 4.0), 2)]
        for X in Xs:
            e, b = edge_variant(c, X)
            row[f"edge{X}"] = None if e is None else round(e / sp, 2)
            row[f"read{X}"] = f(T.locate_time_signature(c, x_min_canonical=e))
            row[f"read{X}_48"] = f(T.locate_time_signature(c, x_min_canonical=e, config=C48))
        rows.append(row)
    print("page", pi, "done", flush=True)
    json.dump(rows, open(out, "w"))
