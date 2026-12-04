"""ROADMAP 2.378 stage 6i: a crop of the print at one changed mark, with ONE thin box at the mark's own page box (taken from the default-order file's boxes), nothing else drawn.
    python3 benchmarks/claim-order-2026-12/stage6i_crop.py PLATE PAGE BOXES_JSON GLYPH OUT_PNG
The picture is the scan, not an engraving of the written file (the written file's place is the box); who says it is right: Sean."""
import json
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abb96d4c4000e6aa3")
from tools.omr.preprocessing import render_page            # noqa: E402
from tools.omr.staged import lane_report as LR              # noqa: E402

plate, page, boxes_path, glyph, out = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], sys.argv[5]
b = json.load(open(boxes_path))[glyph]["box"]
im = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), page, dpi=600).rgb).convert("RGB")
u = LR.PLATES[plate]["unit"]
cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
x0, y0, x1, y1 = max(0, int(cx - 7 * u)), max(0, int(cy - 4 * u)), int(cx + 7 * u), int(cy + 4 * u)
crop = im.crop((x0, y0, x1, y1)).copy()
ImageDraw.Draw(crop).rectangle([b[0] - x0 - 2, b[1] - y0 - 2, b[2] - x0 + 2, b[3] - y0 + 2], outline=(255, 140, 0), width=2)
crop.save(out)
print("saved", out, crop.size)
