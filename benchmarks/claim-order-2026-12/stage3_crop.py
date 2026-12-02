"""ROADMAP 2.378 stage 3 -- ONE crop for the manager: the Brahms p8 quarter rest `glyph/8/1/5/9/3` that is no longer written when the barline is listed before the
detector's time-signature box (stage 2's tile-17 swap). STAGED, reading only. Nothing is sent to Sean.

    python3 benchmarks/claim-order-2026-12/stage3_crop.py [BOXES.json] [OUT.png]

What it draws: the page (600 dpi, the pixels the detector and every reader saw), the bar the box stands in and a margin of staff around it, and ONE thin box (1 px
before the 3x enlargement) drawn EXACTLY on the rest's own box -- the detector's box `glyph/8/1/5/9/3` (class restQuarter), taken from the replay's `.boxes.json`
(`claim_order_bench`'s default-order run). No arrow, no second box, no colour key: nothing else is drawn.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

KEY = "glyph/8/1/5/9/3"
ZOOM = 3


def main(boxes_path: str, out: str) -> None:
    from PIL import Image, ImageDraw
    from tools.omr.staged import cell_map as CM
    from tools.omr.staged import lane_report as LR
    box = json.loads(pathlib.Path(boxes_path).read_text())[KEY]["box"]
    pdf = LR.LIB / LR.PLATES["brahms"]["pdf"]
    (pws, cells), = CM.load_prepared(pdf, [8], root=CM.ROOT_DEFAULT)
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    cell = [c for c in cells if c.bbox_page_px[0] <= cx <= c.bbox_page_px[2] and c.bbox_page_px[1] <= cy <= c.bbox_page_px[3]][0]
    x0, y0, x1, y1 = cell.bbox_page_px
    ys = [y0 + y / cell.upscale_factor for y in cell.staff_line_ys_canonical]       # the five lines of the bar's staff, in page pixels
    sp = (ys[-1] - ys[0]) / 4.0
    win = (int(x0 - 1.0 * sp), int(ys[0] - 2.5 * sp), int(x1 + 3.0 * sp), int(ys[-1] + 2.5 * sp))   # the whole bar, a little before it, its closing barline and the next bar's start
    im = Image.fromarray(pws.page.rgb).convert("RGB").crop(win)
    im = im.resize((im.width * ZOOM, im.height * ZOOM), Image.NEAREST)
    d = ImageDraw.Draw(im)
    r = [(box[0] - win[0]) * ZOOM, (box[1] - win[1]) * ZOOM, (box[2] - win[0]) * ZOOM, (box[3] - win[1]) * ZOOM]
    d.rectangle(r, outline=(220, 40, 40), width=2)
    out_p = pathlib.Path(out)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    im.save(out_p)
    print("wrote %s  %dx%d  window page px %s  box %s  staff space %.1f px" % (out_p, im.width, im.height, win, [round(v, 1) for v in box], sp))


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0] if a else str(ROOT / "out/claim-order-bench/brahms.p8/20261201-153751/default/brahms.p8.boxes.json"),
         a[1] if len(a) > 1 else str(ROOT / "out/print/claim-order-bench/brahms_p8_rest_glyph_8_1_5_9_3.png"))
