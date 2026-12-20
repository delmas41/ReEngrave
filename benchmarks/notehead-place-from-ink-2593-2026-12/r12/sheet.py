"""sheet.py: one tile per right->wrong head from the print (thin green box = the head box; label = case, box step, ink step, truth)."""
import sys, json, numpy as np
sys.path.insert(0, ".")
from PIL import Image, ImageDraw
from tools.omr.preprocessing import render_page
from tools.omr.staged.record_io import load_record
S = "/private/tmp/claude-501/s/939606582134/scratchpad/"
pdf = "library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf"
r = load_record(S + "r11/wide-litolff/work/litolff.on.gathered.record.json"); r = r.get("record", r); obs = r["observations"]
gb = {o["subject"]: o["detail"]["bbox_page_px"] for o in obs if o["quantity"] == "glyph_box"}
lines = {o["subject"]: o["value"] for o in obs if o["quantity"] == "staff_lines"}
cases = [l.split() for l in open(S + "r12/classify.txt") if l.startswith("right->wrong") and "glyph/" in l]
pages = {}; tiles = []
for c in cases:
    s = [x for x in c if x.startswith("glyph/")][0]; p = s.split("/"); pg = int(p[1])
    if pg not in pages: pages[pg] = render_page(pdf, pg, dpi=600).rgb
    img = pages[pg]; b = gb[s]; L = lines["staff/%s/%s/%s" % tuple(p[1:4])]; sp = (L[4] - L[0]) / 4
    cx = (b[0] + b[2]) / 2; X0, X1 = int(cx - 5 * sp), int(cx + 5 * sp); Y0, Y1 = int(L[0] - 4 * sp), int(L[4] + 4 * sp)
    Y0 = min(Y0, int(b[1] - sp)); Y1 = max(Y1, int(b[3] + sp))
    t = Image.fromarray(img[Y0:Y1, X0:X1]); K = 3; t = t.resize((t.width * K, t.height * K), Image.LANCZOS); d = ImageDraw.Draw(t)
    d.rectangle([(b[0] - X0) * K, (b[1] - Y0) * K, (b[2] - X0) * K, (b[3] - Y0) * K], outline=(0, 170, 0), width=2)
    T = Image.new("RGB", (t.width, t.height + 40), "white"); T.paste(t, (0, 40)); D = ImageDraw.Draw(T)
    D.text((4, 2), "%s p%d %s %s" % (c[1], pg, c[3], c[4]), fill=(0, 0, 0)); D.text((4, 20), "box %s ink %s truth %s ON %s  %s" % (c[-2], c[-1], c[-4], c[-3], s), fill=(0, 0, 0))
    tiles.append(T)
W = max(t.width for t in tiles); H = max(t.height for t in tiles); n = 4
sheet = Image.new("RGB", (W * n, H * ((len(tiles) + n - 1) // n)), "white")
for i, t in enumerate(tiles): sheet.paste(t, ((i % n) * W, (i // n) * H))
sheet.save(S + "r12/sheet17.png"); print(sheet.size, len(tiles))
for i, t in enumerate(tiles): t.save(S + "r12/t%02d.png" % i)
