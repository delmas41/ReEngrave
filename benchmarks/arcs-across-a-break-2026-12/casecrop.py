"""casecrop.py plate case_n run_suffix [run_suffix...] -> crops/<plate>-<n>.png : A/B note boxes red, run bboxes and its traced ends blue (ours, for reading)."""
import sys, json, fitz
from PIL import Image, ImageDraw
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a62217677c793c0e5")
from tools.omr.staged import lane_report as LR
S = "/private/tmp/claude-501/s/939606582134/scratchpad"
plate, n = sys.argv[1], int(sys.argv[2]); sufs = sys.argv[3:]
key = {t["n"]: t for t in json.load(open(S + "/l2484/key-%s.json" % plate))}
t = key[n]
obs = [json.loads(l) for l in open(S + "/slices/%s/observations.jsonl" % plate)]
boxes = {o["subject"]: o["detail"]["bbox_page_px"] for o in obs if o.get("quantity") == "glyph_box" and (o.get("detail") or {}).get("bbox_page_px")}
runs = [o for o in obs if o.get("quantity") == "page_arc" and any(o["id"].endswith(s) for s in sufs)]
pg = int(t["A"][0].split("/")[1]) if t["A"] else int(t["B"][0].split("/")[1])
bx = [boxes[g] for g in t["A"] + t["B"] if g in boxes] + [r["detail"]["bbox_page_px"] for r in runs]
sp = 34 if plate == "brahms" else 16
x0 = min(b[0] for b in bx) - 3 * sp; x1 = max(b[2] for b in bx) + 3 * sp; y0 = min(b[1] for b in bx) - 3 * sp; y1 = max(b[3] for b in bx) + 3 * sp
doc = fitz.open(str(LR.LIB / LR.PLATES[plate]["pdf"]))
pix = doc[pg].get_pixmap(dpi=600, colorspace=fitz.csGRAY, clip=fitz.Rect(x0 * .12, y0 * .12, x1 * .12, y1 * .12))
im = Image.frombytes("L", (pix.width, pix.height), pix.samples).convert("RGB"); d = ImageDraw.Draw(im)
for g in t["A"] + t["B"]:
    if g in boxes:
        b = boxes[g]; d.rectangle([b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0], outline=(220, 0, 0), width=2)
for r in runs:
    dd = r["detail"]
    for k in ("left", "right"):
        x, y = dd.get("x_%s_page" % k), dd.get("y_%s_page" % k)
        if x is not None:
            d.ellipse([x - x0 - 5, y - y0 - 5, x - x0 + 5, y - y0 + 5], outline=(0, 90, 255), width=2)
im = im.resize((int(im.width * 1.5), int(im.height * 1.5))) if plate == "litolff" else im
im.save(S + "/l2484/crops/%s-%d.png" % (plate, n)); print(t["where"], im.size)
