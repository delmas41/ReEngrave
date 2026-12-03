"""ROADMAP 2.378 stage 5 follow-up -- the crops of the two rests that moved on Litolff p4 with `OMR_WORD_OWN_INK` ON, for the MANAGER's look (nothing goes to Sean).

    python3 benchmarks/claim-order-2026-12/stage5_followup_crops.py      # from the repo root; loads the page (take the replay lock)

ONE staff each (the box's own staff, from a little above its top line to a little below its bottom line), a few staff spaces either side of the box, and ONE thin red box drawn
EXACTLY on the detector's own box (the `boxes.json` of the replay's `saved` arm): nothing else drawn. Page px of Litolff p4 (600 dpi, the pixels every reader saw).
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
ZOOM = 3
OUT = pathlib.Path(__file__).resolve().parent / "stage5_crops"
#: (name, glyph, the detector's box in page px from `litolff.p4.boxes.json`, its class)
CASES = [
    ("p4_bar1_staff0_restWhole", "glyph/4/0/0/1/2", (662.525, 442.21, 686.705, 452.595), "restWhole"),
    ("p4_bar3_staff0_noteheadBlackInSpace", "glyph/4/0/0/3/1", (943.365, 437.25, 970.955, 449.495), "noteheadBlackInSpace"),
]


def main() -> None:
    from PIL import Image, ImageDraw
    from tools.omr.staged import cell_map as CM
    from tools.omr.staged import lane_report as LR
    OUT.mkdir(parents=True, exist_ok=True)
    (pws, cells), = CM.load_prepared(LR.LIB / LR.PLATES["litolff"]["pdf"], [4], root=CM.ROOT_DEFAULT)
    for name, g, box, _cls in CASES:
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        cand = [c for c in cells if c.bbox_page_px[0] <= cx <= c.bbox_page_px[2] and c.bbox_page_px[1] <= cy <= c.bbox_page_px[3]]
        cell = min(cand or cells, key=lambda c: abs((c.bbox_page_px[1] + c.bbox_page_px[3]) / 2 - cy))
        y0 = cell.bbox_page_px[1]
        ys = [y0 + y / cell.upscale_factor for y in cell.staff_line_ys_canonical]
        sp = (ys[-1] - ys[0]) / 4.0
        win = (int(box[0] - 14 * sp), int(min(ys[0], box[1]) - 2.0 * sp), int(box[2] + 14 * sp), int(max(ys[-1], box[3]) + 2.0 * sp))
        im = Image.fromarray(pws.page.rgb).convert("RGB").crop(win)
        im = im.resize((im.width * ZOOM, im.height * ZOOM), Image.NEAREST)
        dr = ImageDraw.Draw(im)
        dr.rectangle([(box[0] - win[0]) * ZOOM, (box[1] - win[1]) * ZOOM, (box[2] - win[0]) * ZOOM, (box[3] - win[1]) * ZOOM], outline=(220, 40, 40), width=2)
        im.save(OUT / (name + ".png"))
        print(name, g, win, round(sp, 1))


if __name__ == "__main__":
    main()
