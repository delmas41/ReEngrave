"""2.528 checks: a print-only sheet, one column, one bar per row, numbered large in a left margin, the staff's own left end (clef, key) beside the whole bar.
usage: sheet.py PDF RECORD OUT.png KEYS.txt  page/system/staff/cell [label ...]
Nothing of ours is drawn on the print."""
import sys, json
sys.path.insert(0, ".")
from PIL import Image, ImageDraw, ImageFont
from tools.omr.preprocessing import render_page
from tools.omr.staged.record_io import load_record
pdf, recp, out, keyp, *keys = sys.argv[1:]
rec = load_record(recp)["record"]
want = {tuple(map(int, k.split("/"))) for k in keys}
box, ext, lines = {}, {}, {}
for o in rec["observations"]:
    s = o["subject"]
    if s.startswith("cell/") and o["quantity"] == "cell_box":
        k = tuple(int(x) for x in s.split("/")[1:]);  box[k] = o["value"] if k in want else None
    elif s.startswith("staff/") and o["quantity"] == "staff_extent":
        ext[tuple(int(x) for x in s.split("/")[1:])] = o["value"]
pages = {}
rows = []
for n, k in enumerate(keys, 1):
    t = tuple(map(int, k.split("/")))
    p, sy, st, ce = t
    if p not in pages: pages[p] = render_page(pdf, p, dpi=600).rgb
    img = pages[p]
    x0, y0, x1, y1 = box[t]; ex = ext[(p, sy, st)]
    left = img[int(y0):int(y1), max(0, int(ex[0]) - 15):int(ex[0]) + 330]
    bar = img[int(y0):int(y1), max(0, int(x0) - 20):int(x1) + 20]
    rows.append((n, k, Image.fromarray(left), Image.fromarray(bar)))
W = 170 + max(r[2].width + 30 + r[3].width for r in rows) + 30
H = sum(max(r[2].height, r[3].height) + 40 for r in rows)
sheet = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(sheet)
try: font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 110)
except Exception: font = ImageFont.load_default()
y = 0; key = []
for n, k, l, b in rows:
    h = max(l.height, b.height)
    d.text((15, y + 20 + h // 2 - 70), str(n), fill="black", font=font)
    sheet.paste(l, (170, y + 20)); sheet.paste(b, (170 + l.width + 30, y + 20))
    d.line([(0, y + h + 35), (W, y + h + 35)], fill=(190, 190, 190), width=2)
    y += h + 40; key.append(f"{n}\t{k}")
sheet.save(out)
open(keyp, "w").write("\n".join(key) + "\n")
print(out, sheet.size)
