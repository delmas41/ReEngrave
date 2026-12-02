"""ROADMAP 2.378 stage 4 design -- crops of the counted cases, for the MANAGER's look (nothing goes to Sean). STAGED, reading only.

    python3 benchmarks/claim-order-2026-12/stage4_crops.py

What it draws, per case: the page (600 dpi, the pixels every reader saw), ONE staff -- the box's own staff, from a little above its top line to a little
below its bottom line -- and a few staff spaces either side of the box; ONE thin red box drawn EXACTLY on the detector's own box (from the bench's default
`.boxes.json`), nothing else (no arrow, no label on the image). The case list and why each was picked is `stage4/crops.json`.
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
ZOOM = 3
OUT = ROOT / "benchmarks/claim-order-2026-12/stage4"

#: (plate, page, glyph, what the count says) -- every case whose box ink is mostly held, plus the unclaimed-clef-box cases, in the order of the FINDINGS table
CASES = [
    ("brahms", 2, "glyph/2/0/5/1/4", "rest; all its box ink on a stroke contested between the barline and a time-signature box"),
    ("brahms", 8, "glyph/8/1/5/9/3", "rest; the stage-3 sliver: all its box ink contested between the barline and a time-signature box"),
    ("litolff", 2, "glyph/2/0/7/4/12", "note; 0.88 of its box ink is the barline's (owned, and on the carved rule)"),
    ("litolff", 2, "glyph/2/1/7/12/2", "note; 0.62 of its box ink owned by the barline"),
    ("litolff", 2, "glyph/2/1/3/3/3", "note; 0.71 of its box ink owned by the clef"),
    ("brahms", 7, "glyph/7/0/3/1/9", "rest; 0.46 of its box ink owned by the clef"),
    ("brahms", 8, "glyph/8/0/2/7/11", "note; 0.41 of its box ink owned by the barline"),
    ("brahms", 3, "glyph/3/1/3/1/5", "note; 0.93 of its box ink under a detector clef box no clef claim holds"),
    ("brahms", 3, "glyph/3/0/10/3/6", "rest; all its box ink under a detector clef box no clef claim holds"),
    ("brahms", 3, "glyph/3/1/12/2/7", "note; 0.88 of its box ink under a detector clef box no clef claim holds"),
    ("brahms", 6, "glyph/6/0/3/0/20", "note; all its box ink under a detector clef box no clef claim holds"),
    ("litolff", 10, "glyph/10/1/4/3/3", "note; all its box ink under a detector clef box no clef claim holds"),
]


def main() -> None:
    from PIL import Image, ImageDraw
    from tools.omr.staged import cell_map as CM
    from tools.omr.staged import lane_report as LR
    import stage4_count as SC
    OUT.mkdir(parents=True, exist_ok=True)
    loaded = {}
    made = []
    for n, (plate, page, g, why) in enumerate(CASES, 1):
        d = next(x[2] for x in SC.PAGES if x[0] == plate and x[1] == page)
        box = json.loads((d / ("%s.p%d.boxes.json" % (plate, page))).read_text())[g]["box"]
        if (plate, page) not in loaded:
            pdf = LR.LIB / LR.PLATES[plate]["pdf"]
            (pws, cells), = CM.load_prepared(pdf, [page], root=CM.ROOT_DEFAULT)
            loaded = {(plate, page): (pws, cells)}
        pws, cells = loaded[(plate, page)]
        _p, sysi, li, mi = (int(v) for v in g.split("/")[1:5])
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        cand = [c for c in cells if c.measure_index == mi and c.bbox_page_px[0] <= cx <= c.bbox_page_px[2] and c.bbox_page_px[1] <= cy <= c.bbox_page_px[3]]
        cell = min(cand or cells, key=lambda c: abs((c.bbox_page_px[1] + c.bbox_page_px[3]) / 2 - cy))
        y0 = cell.bbox_page_px[1]
        ys = [y0 + y / cell.upscale_factor for y in cell.staff_line_ys_canonical]
        sp = (ys[-1] - ys[0]) / 4.0
        win = (int(min(box[0], cx) - 5 * sp), int(min(ys[0], box[1]) - 2.0 * sp), int(max(box[2], cx) + 5 * sp), int(max(ys[-1], box[3]) + 2.0 * sp))
        im = Image.fromarray(pws.page.rgb).convert("RGB").crop(win)
        im = im.resize((im.width * ZOOM, im.height * ZOOM), Image.NEAREST)
        dr = ImageDraw.Draw(im)
        dr.rectangle([(box[0] - win[0]) * ZOOM, (box[1] - win[1]) * ZOOM, (box[2] - win[0]) * ZOOM, (box[3] - win[1]) * ZOOM], outline=(220, 40, 40), width=2)
        name = "%02d_%s_p%d_%s.png" % (n, plate, page, g.replace("glyph/", "").replace("/", "_"))
        im.save(OUT / name)
        made.append(dict(n=n, file=name, plate=plate, page=page, glyph=g, count_says=why, box=[round(v, 1) for v in box], window=list(win),
                         staff_space_px=round(sp, 1)))
        print(name, why)
    (OUT / "crops.json").write_text(json.dumps(made, indent=1))


if __name__ == "__main__":
    main()
