"""2.418 sheets again, each tile with ONE orange box whose inner edge is the detector's own box (Sean 11-26 rule)."""
import sys, json, pathlib
sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as L
from tools.omr.staged.record_io import load_record
key = json.load(open("out/print/lane-2.418/cands/key.json"))
want = {r["subject"] for r in key}
box = {}
for rp in sys.argv[2:]:
    for o in (lambda R: R.get("record", R))(load_record(rp))["observations"]:
        if o["quantity"] == "glyph_box" and o["subject"] in want and o["subject"] not in box:
            box[o["subject"]] = o["detail"]["bbox_page_px"]
miss = want - set(box); print("missing", len(miss))
P = L.PLATES["litolff"]; PDF = str(L.LIB / P["pdf"]); U = P["unit"]
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
W = 480; cache = {}; tiles = []
for r in key:
    pg = int(r["subject"].split("/")[1])
    if pg not in cache:
        cache.clear(); cache[pg] = Image.fromarray(render_page(PDF, pg, dpi=600).rgb).convert("RGB")
    x0, y0, x1, y1 = box[r["subject"]]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hw, hh = 3.0 * U, 3.6 * U
    L0, T0 = cx - hw, cy - hh
    s = W / (2 * hw)
    c = cache[pg].crop((int(L0), int(T0), int(cx + hw), int(cy + hh))).resize((W, int(2 * hh * s)), Image.LANCZOS)
    d = ImageDraw.Draw(c)
    bx0, by0, bx1, by1 = (x0 - L0) * s, (y0 - T0) * s, (x1 - L0) * s, (y1 - T0) * s
    for k in range(1, 8):  # 7 px line growing outward from the box edge
        d.rectangle((bx0 - k, by0 - k, bx1 + k, by1 + k), outline=(255, 120, 0))
    t = Image.new("RGB", (W, c.height + 36), "white"); t.paste(c, (0, 0))
    ImageDraw.Draw(t).text((6, c.height + 4), "%d   (Litolff p%d)" % (r["n"], pg), fill="black", font=font)
    tiles.append(t)
per = 9
for k in range(0, len(tiles), per):
    g = tiles[k:k + per]; H = max(t.height for t in g)
    sh = Image.new("RGB", (W * 3 + 20, (H + 10) * ((len(g) + 2) // 3)), (150, 150, 150))
    for i, t in enumerate(g):
        sh.paste(t, ((i % 3) * (W + 10), (i // 3) * (H + 10)))
    sh.save(out / ("sheet_%d_tiles_%02d-%02d.png" % (k // per + 1, k, k + len(g) - 1)))
print(len(tiles))
