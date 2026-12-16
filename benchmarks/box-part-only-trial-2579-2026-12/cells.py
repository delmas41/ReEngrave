"""ROADMAP 2.571 -- the bar picture, cut as the pipeline cuts it. Read-only.

`measure_extractor._build_measure_cell` crops the deskewed 600 dpi page render (`preprocessing.render_page`) at the cell's own box
(`Q.CELL_BOX`, filed by `gather_detections` from `cell.bbox_page_px`), scales it so the staff spans 400 px (`_upscale_to_canonical`,
width cap 2048), and `staff_line_removal.remove_staff_lines_from_cell` erases the lines on the scaled binary. This module does the same
from the record's own cell box and staff lines; `verify()` proves the cut by re-running the production detector at the production floor
(0.25) and matching every production box the record filed for that cell (class, score, canonical box)."""
import sys
import types

import cv2
import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
from tools.omr.measure_extractor import MAX_CELL_WIDTH_PX, _upscale_to_canonical  # noqa: E402
from tools.omr.preprocessing import binarize  # noqa: E402
from tools.omr.staff_line_removal import remove_staff_lines_from_cell  # noqa: E402

import c2571 as C  # noqa: E402

_PAGES = {}


def page(plate, pg):
    """the page render the pipeline read: render_page(pdf, pg, dpi=600) (binarize + deskew); cached."""
    k = (plate, pg)
    if k not in _PAGES:
        from tools.omr.preprocessing import render_page
        P = render_page(C.PDF[plate], pg, dpi=600)
        _PAGES[k] = (P.rgb, P.binary)
    return _PAGES[k]


def build(plate, P, cell_key):
    p = [int(v) for v in cell_key.split("/")[1:]]
    rgb, binary = page(plate, p[0])
    x0, y0, x1, y1 = (int(round(v)) for v in P.cellbox[cell_key])
    lines = P.lines["staff/%d/%d/%d" % tuple(p[:3])]
    crop = rgb[y0:y1, x0:x1].copy()
    span = int(round(lines[-1] - lines[0]))
    local = [int(round(y - y0)) for y in lines]
    up, scale, up_ys = _upscale_to_canonical(crop, span, local, MAX_CELL_WIDTH_PX)
    up_bin = cv2.resize(binary[y0:y1, x0:x1], (up.shape[1], up.shape[0]), interpolation=cv2.INTER_NEAREST)
    c = types.SimpleNamespace(page_index=p[0], system_index=p[1], staff_index=p[2], measure_index=p[3], image=up, image_no_staff=None,
                              bbox_page_px=(x0, y0, x1, y1), staff_line_ys_canonical=up_ys, upscale_factor=scale,
                              staff_line_thickness_canonical=None)
    c.__dict__["binary"] = up_bin
    remove_staff_lines_from_cell(c, in_place=True)
    return c


def to_page(c, xywh):
    s = c.upscale_factor
    x0, y0 = c.bbox_page_px[0], c.bbox_page_px[1]
    x, y, w, h = xywh
    return [x0 + x / s, y0 + y / s, x0 + (x + w) / s, y0 + (y + h) / s]


def to_canon(c, box):
    s = c.upscale_factor
    x0, y0 = c.bbox_page_px[0], c.bbox_page_px[1]
    return [(box[0] - x0) * s, (box[1] - y0) * s, (box[2] - x0) * s, (box[3] - y0) * s]


_DET = []


def detector():
    if not _DET:
        from tools.omr.yolo_detector import YoloDetector
        _DET.append(YoloDetector(C.WEIGHTS))
    return _DET[0]


def detect(c, floor):
    return detector().detect(c, conf_threshold=floor)


def verify(P, c, cell_key, dets25):
    """match the record's production boxes for this cell against a fresh run at 0.25: (n_record, n_fresh, n_matched, worst |dconf|,
    worst box offset in canonical px). A record box is matched by a fresh box of the same class whose canonical box differs by <= 2 px."""
    rec = [b for b in P.boxes if b["reader"] == "detector" and b["subj"].startswith("glyph/" + cell_key[5:] + "/")
           and not b["detail"].get("split_from") and not b["detail"].get("one_ink_split")]
    # boxes the arc strip (2.273) appended from the staff-row strip are another picture's, not this cell's detector pass
    rec = [b for b in rec if not b.get("source")]
    used, worst_c, worst_b, m = set(), 0.0, 0.0, 0
    for b in rec:
        best = None
        for i, d in enumerate(dets25):
            if i in used or d.smufl_name != b["cls"]:
                continue
            off = max(abs(d.x_canonical - b["canon"][0]), abs(d.y_canonical - b["canon"][1]),
                      abs(d.width_canonical - b["canon"][2]), abs(d.height_canonical - b["canon"][3]))
            if best is None or off < best[0]:
                best = (off, i, abs(float(d.confidence) - b["conf"]))
        if best and best[0] <= 2.0:
            used.add(best[1])
            m += 1
            worst_b = max(worst_b, best[0])
            worst_c = max(worst_c, best[2])
    return dict(n_record=len(rec), n_fresh=len(dets25), matched=m, worst_dconf=round(worst_c, 4), worst_dbox=round(worst_b, 2))
