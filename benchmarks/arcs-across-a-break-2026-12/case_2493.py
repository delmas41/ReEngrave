"""2.493: a line start of one staff, print + every track the replay judged, side by side with the end of the line above.
usage: case_2493.py plate page system staff out.png [scale_px_per_sp]
LEFT  = end of the previous line (same staff index): print, tracks drawn thin.
RIGHT = start of this line: print, tracks drawn thin; labels = verdict (A arc-run, s short, S sparse, r rough, t straight, ...).
Colours (ours, for reading): green = became a run; orange = verdict arc but refused by a claim (hug / short_flat / fermata); red = short; blue = other verdicts.
"""
import sys, json, fitz, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-ab0f5a9652f04e117")
from tools.omr.staged import lane_report as LR

R = "/private/tmp/claude-501/s/939606582134/scratchpad/r2493"
plate, page, system, staff, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
SC = float(sys.argv[6]) if len(sys.argv) > 6 else 28.0
starts = json.load(open(__import__("os").environ.get("STARTS", "starts-%s.json" % plate)))
row = [r for r in starts if r["page"] == page and r["system"] == system and r["staff"] == staff][0]
doc = fitz.open(str(LR.LIB / LR.PLATES[plate]["pdf"]))

def tracks_of(pg):
    try:
        return json.load(open("%s/%s-p%d.json" % (R, plate, pg)))
    except OSError:
        return None

import os
CACHE = "/private/tmp/claude-501/s/939606582134/scratchpad/c2493"
def blank_crop(pg, x0, y0, x1, y1):
    f = "%s/%s-p%d.blank.npz" % (CACHE, plate, pg)
    if not os.path.exists(f):
        return None
    z = np.load(f)
    H, W = [int(v) for v in z["shape"]]
    pk = z["blank"]
    xa, xb, ya, yb = max(0, int(x0)), min(W, int(x1)), max(0, int(y0)), min(H, int(y1))
    rows = np.unpackbits(pk[ya:yb], axis=1)[:, :W][:, xa:xb].astype(bool)
    return rows

def crop(pg, x0, y0, x1, y1, sp, label):
    k = 600 / 72.0
    pix = doc[pg].get_pixmap(dpi=600, colorspace=fitz.csGRAY, clip=fitz.Rect(x0 / k, y0 / k, x1 / k, y1 / k))
    im = Image.frombytes("L", (pix.width, pix.height), pix.samples).convert("RGB")
    bk = blank_crop(pg, x0, y0, x1, y1)
    if bk is not None:
        a = np.array(im); g = a[:, :, 0] < 140
        m = bk[:g.shape[0], :g.shape[1]] if bk.shape[0] >= g.shape[0] and bk.shape[1] >= g.shape[1] else None
        if m is None:
            mm = np.zeros(g.shape, bool); mm[:bk.shape[0], :bk.shape[1]] = bk; m = mm
        a[g & m] = (200, 60, 200)
        im = Image.fromarray(a)
    sc = SC / sp
    im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    t = tracks_of(pg)
    if t:
        runbox = [rr["box"] for rr in t["runs"]]
        hugs = {}
        last = None
        for e in t["log"]:
            if e["ev"] == "judge":
                last = e
            elif e["ev"] == "hug" and last is not None and e["r"]:
                hugs[id(last)] = e["r"]
        for e in t["log"]:
            if e["ev"] != "judge":
                continue
            if e["x1"] < x0 or e["x0"] > x1 or e["y1"] < y0 or e["y0"] > y1 or (e["x1"] - e["x0"]) < 0.4 * sp:
                continue
            isrun = e["v"] == "arc" and not hugs.get(id(e))
            col = (0, 170, 0) if isrun else (255, 140, 0) if e["v"] == "arc" else (230, 0, 0) if e["v"] == "short" else (0, 90, 255)
            pts = [((px - x0) * sc, (py - y0) * sc) for px, py in e["pts"]]
            if len(pts) >= 2:
                d.line(pts, fill=col, width=2)
            lab = "A" if isrun else (hugs.get(id(e)) or "arc")[:6] if e["v"] == "arc" else e["v"][:6]
            d.text((pts[0][0], pts[0][1] + 3), lab, fill=col)
    d.text((2, 2), label, fill=(0, 0, 0))
    return im

sp = row["sp"]; lines = row["lines"]
hx = row["hdr_x"]; head = row["head"]
pp, ps = row["prev"]
pl = row["prev_lines"]; pe = row["prev_extent"]
L = crop(pp, pe[1] - 12 * sp, pl[0] - 3.5 * sp, pe[1] + 2.5 * sp, pl[-1] + 3.5 * sp, sp, "end of p%d s%d t%d" % (pp, ps, staff))
R_ = crop(page, hx - float(os.environ.get("LEAD", "7")) * sp, lines[0] - 3.5 * sp, min(head[2] + 5 * sp, hx + 22 * sp), lines[-1] + 3.5 * sp, sp, "start of p%d s%d t%d (hdr x=%.0f first head x=%.0f)" % (page, system, staff, hx, head[0]))
if os.environ.get("ARR") == "1":
    R_.save(out); print(out, R_.size); sys.exit(0)
W = L.width + R_.width + 20; H = max(L.height, R_.height)
s = Image.new("RGB", (W, H), (235, 235, 235)); s.paste(L, (0, 0)); s.paste(R_, (L.width + 20, 0)); s.save(out); print(out, s.size)
