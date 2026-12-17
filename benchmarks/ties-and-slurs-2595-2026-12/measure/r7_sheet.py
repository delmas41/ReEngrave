"""2.595 r7: crop sheet of the hidden wrong arcs, from the PRINT (the page raster), for the lane's own look and the manager's.

    python3 r7_sheet.py SPEC.json RASTER_DIR OUT.png TITLE

SPEC: [{"plate", "page", "record", "label", "arc": <page_arc obs id or arc box glyph key>, "notes": [glyph keys]}, ...].
Each tile: the arc's region and its notes, 3 spaces around. ONE thin box per tile, sized to the arc: for a page-ink run the box of its traced
ink (`page_arc` obs `bbox_page_px`, ink); for a box-path curve the detector's arc box (box). Said on the sheet. Nothing else drawn."""
import json, sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.getcwd())
from tools.omr.staged.record_io import load_record

SPEC, RD, OUT, TITLE = sys.argv[1:5]
spec = json.load(open(SPEC))
cache = {}
def geo(path):
    if path in cache:
        return cache[path]
    r = load_record(path)
    r = r.get("record", r)
    boxes, arcs = {}, {}
    for o in r["observations"]:
        d = o.get("detail") or {}
        b = d.get("bbox_page_px")
        if not (isinstance(b, list) and len(b) == 4):
            continue
        sub = o.get("subject") or ""
        if o.get("quantity") == "page_arc":
            arcs[o["id"]] = dict(box=b, sp=d.get("sp") or d.get("spacing"))
        elif sub.startswith("glyph/") and (o.get("quantity") == "glyph_box" or sub not in boxes):
            boxes[sub] = b
    cache.clear()
    cache[path] = (boxes, arcs)
    return cache[path]
tiles = []
for s in spec:
    boxes, arcs = geo(s["record"])
    a = s["arc"]
    if a.startswith("obs:"):
        ab, src = arcs[a]["box"], "ink"
    else:
        ab, src = boxes.get(a), "box"
    allb = [ab] + [boxes[k] for k in s.get("notes", ()) if k in boxes]
    allb = [b for b in allb if b]
    sp = float(s.get("sp") or 30)
    x0 = min(b[0] for b in allb) - 3 * sp; x1 = max(b[2] for b in allb) + 3 * sp
    y0 = min(b[1] for b in allb) - 4 * sp; y1 = max(b[3] for b in allb) + 4 * sp
    f = os.path.join(RD, "%s_%d.npy" % (s["plate"], s["page"]))
    R = np.load(f, mmap_mode="r"); H, W = R.shape
    X0, Y0, X1, Y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
    im = Image.fromarray(np.where(np.asarray(R[Y0:Y1, X0:X1]), 0, 255).astype("uint8")).convert("RGB")
    d = ImageDraw.Draw(im)
    if ab:
        d.rectangle([ab[0] - X0, ab[1] - Y0, ab[2] - X0, ab[3] - Y0], outline=(0, 90, 255), width=2)
    lab = "%s  [%s, box = %s]" % (s["label"], a, src)
    cap = Image.new("RGB", (max(im.width, 9 * len(lab)), im.height + 24), "white")
    cap.paste(im, (0, 24))
    ImageDraw.Draw(cap).text((4, 4), lab, fill=(0, 0, 0))
    tiles.append(cap)
W_ = max(t.width for t in tiles)
H_ = sum(t.height + 10 for t in tiles) + 40
sheet = Image.new("RGB", (W_, H_), "white")
ImageDraw.Draw(sheet).text((4, 8), TITLE + "  -- the thin blue box is the arc we WROTE (ink = the traced curve's own extent; box = the detector's arc box)", fill=(0, 0, 0))
y = 40
for t in tiles:
    sheet.paste(t, (0, y)); y += t.height + 10
os.makedirs(os.path.dirname(OUT), exist_ok=True)
sheet.save(OUT)
print(OUT, sheet.size)
