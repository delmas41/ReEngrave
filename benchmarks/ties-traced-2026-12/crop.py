"""crop.py plate page sys staff cellA cellB name : one-staff crop over bars cellA..cellB from the print (no marks of ours except a thin
grey line under the crop listing nothing). Boxes: none drawn -- plain print for reading."""
import sys, json, fitz
from PIL import Image
sys.path.insert(0, ".")
from tools.omr.staged import lane_report as LR
S = "/private/tmp/claude-501/s/939606582134/scratchpad"
plate, pg, sy, st, ca, cb, name = sys.argv[1], *map(int, sys.argv[2:7]), sys.argv[7]
obs = [json.loads(l) for l in open(S + "/slices/%s/observations.jsonl" % plate)]
bx = []
for o in obs:
    if o.get("quantity") == "glyph_box" and (o.get("detail") or {}).get("bbox_page_px"):
        p = o["subject"].split("/")
        if len(p) >= 6 and int(p[1]) == pg and int(p[2]) == sy and int(p[3]) == st and ca <= int(p[4]) <= cb:
            bx.append(o["detail"]["bbox_page_px"])
sp = 34 if plate == "brahms" else 16
x0 = min(b[0] for b in bx) - 2 * sp; x1 = max(b[2] for b in bx) + 2 * sp
ym = sorted((b[1] + b[3]) / 2 for b in bx)[len(bx) // 2]
y0 = ym - 7 * sp; y1 = ym + 7 * sp
doc = fitz.open(str(LR.LIB / LR.PLATES[plate]["pdf"]))
pix = doc[pg].get_pixmap(dpi=1800, colorspace=fitz.csGRAY, clip=fitz.Rect(x0 * .12, y0 * .12, x1 * .12, y1 * .12))
im = Image.frombytes("L", (pix.width, pix.height), pix.samples)
im.save("out/print/2491-ties/%s.png" % name); print(name, im.size, len(bx))
