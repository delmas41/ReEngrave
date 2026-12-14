import sys, json, fitz
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/sc"); sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a3d8a66d0f3a7060d")
import bt
from tools.omr.staged import lane_report as LR
from PIL import Image
plate, spec, out = sys.argv[1], json.loads(sys.argv[2]), sys.argv[3]   # spec: [[page,sys,staff,[cells]], ...] stacked
truth = bt.load_truth(plate); tb = {}
for (pl, page), bars in truth.items():
    for b in bars:
        p = b["place"]; tb[(page, p["system"], p["staff"], p["cell"])] = b
doc = fitz.open(str(LR.LIB / LR.PLATES[plate]["pdf"]))
ims = []
for page, sy, st, cells in spec:
    bx = [tb[(page, sy, st, c)]["place"]["cell_box_page_px"] for c in cells]
    x0 = min(b[0] for b in bx) - 20; x1 = max(b[2] for b in bx) + 20; y0 = min(b[1] for b in bx); y1 = max(b[3] for b in bx)
    h = y1 - y0; y0 -= 0.15 * h; y1 += 0.15 * h
    pix = doc[page].get_pixmap(dpi=600, colorspace=fitz.csGRAY, clip=fitz.Rect(x0 * .12, y0 * .12, x1 * .12, y1 * .12))
    ims.append(Image.frombytes("L", (pix.width, pix.height), pix.samples).convert("RGB"))
W = max(i.width for i in ims); H = sum(i.height + 8 for i in ims)
o = Image.new("RGB", (W, H), (180, 180, 180)); y = 0
for i in ims: o.paste(i, (0, y)); y += i.height + 8
if o.width > 1500: o = o.resize((1500, int(o.height * 1500 / o.width)))
o.save(out); print(o.size)
