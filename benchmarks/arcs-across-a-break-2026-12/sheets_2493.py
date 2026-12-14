"""2.493 step 0: contact sheets of line starts. usage: sheets_2493.py plate starts.json page system outprefix [per_sheet]
One tile per staff: LEFT = the end of the previous line on that staff (what leaves), RIGHT = the start of this line (clef, key, first notes).
Overlays (ours, for reading only): red = first notehead box; blue = a page_arc run's box; green = a detector slur/tie box.
"""
import sys, json, fitz
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab0f5a9652f04e117")
from tools.omr.staged import lane_report as LR

plate, sj, page, system, outp = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
per = int(sys.argv[6]) if len(sys.argv) > 6 else 6
import os
SCALE = float(os.environ.get('SCALE','15'))
PLAIN = os.environ.get('PLAIN','0') == '1'
S = "/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261213-night"
rows = [r for r in json.load(open(sj)) if r["page"] == page and r["system"] == system]
doc = fitz.open(str(LR.LIB / LR.PLATES[plate]["pdf"]))
runs = {}
import glob
def load_runs(sdir):
    out = {}
    with open(sdir + "/observations.jsonl") as fh:
        for l in fh:
            if '"page_arc"' in l or '"glyph_box"' in l:
                o = json.loads(l)
                if o["quantity"] == "page_arc" and o["value"] in ("run", "seeded"):
                    out.setdefault(("run", int(o["subject"].split("/")[1])), []).append(o["detail"]["bbox_page_px"])
                elif o["quantity"] == "glyph_box" and (o.get("detail") or {}).get("bbox_page_px") and ("slur" in str(o["value"]) or "tie" in str(o["value"])):
                    p = int(o["subject"].split("/")[1])
                    out.setdefault(("box", p), []).append(o["detail"]["bbox_page_px"])
    return out
SD = {"litolff": S + "/litolff-keyed/178ab440dd25", "brahms": S + "/brahms-keyed/54bdfbe2bd80"}[plate]
if len(sys.argv) > 7:
    SD = sys.argv[7]
ov = load_runs(SD)

def render(pg, x0, y0, x1, y1, sp, boxes):
    k = 600 / 72.0
    pix = doc[pg].get_pixmap(dpi=600, colorspace=fitz.csGRAY, clip=fitz.Rect(x0 / k, y0 / k, x1 / k, y1 / k))
    im = Image.frombytes("L", (pix.width, pix.height), pix.samples).convert("RGB")
    d = ImageDraw.Draw(im)
    for col, bs in boxes:
        for b in bs:
            if b[2] < x0 or b[0] > x1 or b[3] < y0 or b[1] > y1:
                continue
            d.rectangle([b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0], outline=col, width=2)
    sc = SCALE / sp
    return im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)

tiles = []
for r in rows:
    sp = r["sp"]; top, bot = r["lines"][0], r["lines"][-1]
    y0, y1 = top - 5 * sp, bot + 5 * sp
    hx = r.get("hdr_x") or 700
    head = r.get("head")
    ax0 = hx - 6 * sp
    ax1 = (head[2] + 3 * sp) if head else hx + 14 * sp
    ax1 = min(ax1, hx + 17 * sp)
    pp = r["prev"][0]; pr = r.get("prev_extent") or [0, 0]
    pl = r.get("prev_lines") or r["lines"]
    py0, py1 = pl[0] - 5 * sp, pl[-1] + 5 * sp
    lx1 = pr[1] + 2 * sp; lx0 = lx1 - 11 * sp
    redh = [head] if head else []
    L = render(pp, lx0, py0, lx1, py1, sp, [] if PLAIN else [((0, 90, 255), ov.get(("run", pp), [])), ((0, 160, 0), ov.get(("box", pp), []))])
    R = render(page, ax0, y0, ax1, y1, sp, [((220, 0, 0), redh)] if PLAIN else [((0, 90, 255), ov.get(("run", page), [])), ((0, 160, 0), ov.get(("box", page), [])), ((220, 0, 0), redh)])
    W = L.width + R.width + 16; H = max(L.height, R.height) + 14
    t = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(t)
    d.text((2, 0), "%s p%d s%d t%d  (leaves from p%d s%d)" % (plate[:3], page, system, r["staff"], pp, r["prev"][1]), fill=(0, 0, 0))
    t.paste(L, (0, 14)); t.paste(R, (L.width + 16, 14)); d.line([(L.width + 8, 14), (L.width + 8, H)], fill=(120, 120, 120), width=2)
    tiles.append(t)
for si in range(0, len(tiles), per):
    chunk = tiles[si:si + per]
    cols = 2 if plate == "brahms" else 2
    rows_ = (len(chunk) + cols - 1) // cols
    cw = max(t.width for t in chunk); chh = max(t.height for t in chunk)
    sheet = Image.new("RGB", (cols * (cw + 10), rows_ * (chh + 10)), (235, 235, 235))
    for i, t in enumerate(chunk):
        sheet.paste(t, ((i % cols) * (cw + 10), (i // cols) * (chh + 10)))
    fn = "%s-%02d.png" % (outp, si // per)
    sheet.save(fn); print(fn, sheet.size)
