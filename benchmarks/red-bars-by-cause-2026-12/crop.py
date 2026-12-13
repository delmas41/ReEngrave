"""Crop bars from the print (600 dpi) for the look: crop.py PLATE OUTFILE.png cell_key [cell_key ...]  (cell_key = page/system/staff/cell).
Nothing of ours drawn on the crop; the key is printed in the sheet's margin only. All crops go on one sheet (two columns)."""
import json, pathlib, sys
from PIL import Image
from tools.omr.staged import lane_report as LR
from tools.omr.preprocessing import render_page
plate, out = sys.argv[1], pathlib.Path(sys.argv[2]); out.parent.mkdir(parents=True, exist_ok=True); crops = []
slim = json.load(open('out/census2457/%s.slim.json' % plate))
u = LR.PLATES[plate]["unit"]; cache = {}
for ck in sys.argv[3:]:
    pg = int(ck.split('/')[0]); cc = slim[ck]
    bbs = [o['bb'] for o in cc['obs'] if o['bb']]
    if not bbs:
        print(ck, 'no box of any kind in the cell: not cropped'); continue
    st = [o['bb'] for o in cc['obs'] if o['val'][0] == 'staff' and o['bb']]
    box = st[0] if st else None
    if box:      # the staff box is the cell: its x extent is the bar; look 3.5 spaces above and below for ledger notes
        xs0, xs1, ys0, ys1 = box[0], box[2], box[1] - 3.5 * u, box[3] + 3.5 * u
    else:
        xs0 = min(b[0] for b in bbs); xs1 = max(b[2] for b in bbs); ys0 = min(b[1] for b in bbs) - u; ys1 = max(b[3] for b in bbs) + u
    if pg not in cache:
        cache.clear(); cache[pg] = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), pg, dpi=600).rgb).convert("RGB")
    im = cache[pg]
    y0 = int(ys0); y1 = int(ys1)
    x0 = int(xs0 - 1 * u); x1 = int(xs1 + 1 * u)
    cr = im.crop((max(0, x0), max(0, y0), x1, y1))
    W = 440
    cr = cr.resize((W, int(cr.height * W / cr.width)))
    if cr.height > 520: cr = cr.resize((int(cr.width * 520 / cr.height), 520))
    crops.append((ck, cr))
    print(ck, cr.size, (x0, y0, x1, y1))

from PIL import ImageDraw
H = max(c.height for _, c in crops) + 16
cols = 2; rows = (len(crops) + 1) // 2
sh = Image.new("RGB", (cols * 450 + 10, sum(1 for _ in range(rows)) * H + 10), (255, 255, 255))
d = ImageDraw.Draw(sh)
for n, (ck, c) in enumerate(crops):
    x, y = 5 + (n % cols) * 450, 5 + (n // cols) * H
    d.text((x, y), "%d  %s" % (n + 1, ck), fill=(0, 0, 0)); sh.paste(c, (x, y + 14))
sh.save(out); print(out, sh.size)
