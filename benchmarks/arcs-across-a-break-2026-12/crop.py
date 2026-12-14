"""crop.py plate out.png page:x0,y0,x1,y1[:box;box...] [page:...]  -- print crops side by side, thin red boxes (ours, for reading)."""
import sys, fitz
from PIL import Image, ImageDraw
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a62217677c793c0e5")
from tools.omr.staged import lane_report as LR
plate, out = sys.argv[1], sys.argv[2]
doc = fitz.open(str(LR.LIB / LR.PLATES[plate]["pdf"]))
tiles = []
for spec in sys.argv[3:]:
    parts = spec.split(":")
    pg = int(parts[0]); x0, y0, x1, y1 = [int(float(v)) for v in parts[1].split(",")]
    pix = doc[pg].get_pixmap(dpi=600, colorspace=fitz.csGRAY, clip=fitz.Rect(x0 * 72 / 600, y0 * 72 / 600, x1 * 72 / 600, y1 * 72 / 600))
    im = Image.frombytes("L", (pix.width, pix.height), pix.samples).convert("RGB")
    d = ImageDraw.Draw(im)
    if len(parts) > 2 and parts[2]:
        for b in parts[2].split(";"):
            bx = [float(v) for v in b.split(",")]
            d.rectangle([bx[0] - x0, bx[1] - y0, bx[2] - x0, bx[3] - y0], outline=(220, 0, 0), width=2)
    tiles.append(im)
W = sum(t.width for t in tiles) + 20 * (len(tiles) - 1); H = max(t.height for t in tiles)
sheet = Image.new("RGB", (W, H), "white"); x = 0
for t in tiles:
    sheet.paste(t, (x, 0)); x += t.width + 20
sheet.save(out); print(out, sheet.size)
