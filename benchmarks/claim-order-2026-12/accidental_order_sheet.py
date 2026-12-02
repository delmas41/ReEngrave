"""ROADMAP 2.378 -- the accidentals-before-or-after-the-notes test (Sean 2026-12-01: "we may need to just test it"). STAGED, reading only.
One sheet of every NOTE the bench gains or loses when the missed-accidental ink claim (`accidental_ink`) is ranked AFTER the heads instead of before
(`order_accidentals_after_heads.json` against the default), on the eight saved pages run. Each tile: one staff, the detector's own box of that note drawn
exactly (thin red), nothing else. The number is the tile's; `sheet.json` beside the PNG maps it to plate, page, glyph and gained/lost.

    python3 benchmarks/claim-order-2026-12/accidental_order_sheet.py RUNS_DIR OUT.png
"""
from __future__ import annotations
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
ZOOM = 3

def main(runs: str, out: str) -> None:
    from PIL import Image, ImageDraw
    from tools.omr.staged import cell_map as CM, lane_report as LR
    items = []
    for txt in sorted(pathlib.Path(runs).glob("*.p*.txt")):
        plate, page = txt.name.split(".")[0], int(txt.name.split(".")[1][1:])
        block = txt.read_text().split("order_accidentals_before_heads  against")[0]
        for m in re.finditer(r"^\s+note\s+(gained|lost)\s+(\S+)\s+page.*?(glyph/\S+)", block, re.M):
            items.append((plate, page, m.group(1), m.group(2), m.group(3)))
    tiles, meta, cache = [], [], {}
    for n, (plate, page, how, value, key) in enumerate(items, 1):
        arm = "order_accidentals_after_heads" if how == "gained" else "default"
        boxes = json.loads((pathlib.Path(runs) / ("%s.p%d" % (plate, page)) / arm / ("%s.p%d.boxes.json" % (plate, page))).read_text())
        box = boxes[key]["box"]
        if (plate, page) not in cache:
            cache[(plate, page)] = CM.load_prepared(LR.LIB / LR.PLATES[plate]["pdf"], [page], root=CM.ROOT_DEFAULT)[0]
        pws, cells = cache[(plate, page)]
        cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
        cell = min(cells, key=lambda c: (0 if c.bbox_page_px[0] <= cx <= c.bbox_page_px[2] else 1, abs((c.bbox_page_px[1] + c.bbox_page_px[3]) / 2 - cy)))
        ys = [cell.bbox_page_px[1] + y / cell.upscale_factor for y in cell.staff_line_ys_canonical]
        sp = (ys[-1] - ys[0]) / 4.0
        win = (int(cx - 7 * sp), int(min(ys[0] - 3.5 * sp, box[1] - sp)), int(cx + 7 * sp), int(max(ys[-1] + 3.5 * sp, box[3] + sp)))
        im = Image.fromarray(pws.page.rgb).convert("RGB").crop(win)
        im = im.resize((im.width * ZOOM, im.height * ZOOM), Image.NEAREST)
        d = ImageDraw.Draw(im)
        d.rectangle([(box[0] - win[0]) * ZOOM, (box[1] - win[1]) * ZOOM, (box[2] - win[0]) * ZOOM, (box[3] - win[1]) * ZOOM], outline=(220, 40, 40), width=2)
        d.rectangle([0, 0, 46, 30], fill=(255, 255, 255)); d.text((6, 8), str(n), fill=(0, 0, 0))
        tiles.append(im)
        meta.append({"tile": n, "plate": plate, "page": page, "glyph": key, "change": how, "value": value, "box": box, "cls": boxes[key].get("cls")})
    cols = 5; w = max(t.width for t in tiles); h = max(t.height for t in tiles); rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 8), rows * (h + 8)), (255, 255, 255))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * (w + 8), (i // cols) * (h + 8)))
    p = pathlib.Path(out); p.parent.mkdir(parents=True, exist_ok=True); sheet.save(p)
    p.with_suffix(".json").write_text(json.dumps(meta, indent=1))
    print("wrote %s  %d tiles  %dx%d" % (p, len(tiles), sheet.width, sheet.height))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
