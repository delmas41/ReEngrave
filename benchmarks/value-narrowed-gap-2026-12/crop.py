"""ROADMAP 2.459 -- crops of value-undecided notes from the print, for OUR look (a thin red box marks the head we mean; ours, never a tile).
usage: crop.py PLATE NOTES_JSON OUT_PREFIX [subject ...]   (no subjects: every row of NOTES_JSON). Sheets of 12, numbered; a .key.json beside."""
import json, pathlib, sys
from PIL import Image, ImageDraw
from tools.omr.staged import lane_report as LR
from tools.omr.preprocessing import render_page

plate, notes, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
rows = {r["subject"]: r for r in json.load(open(notes))}
subs = sys.argv[4:] or sorted(rows, key=lambda s: [int(x) for x in s.split("/")[1:]])
u = LR.PLATES[plate]["unit"]
cache = {}
crops = []
for s in subs:
    r = rows[s]
    gb = [o for o in r["obs"] if o["quantity"] == "glyph_box"]
    bb = (gb[-1]["detail"] or {}).get("bbox_page_px") if gb else None
    if not bb:
        print(s, "no box"); continue
    pg = int(s.split("/")[1])
    if pg not in cache:
        cache.clear()
        cache[pg] = Image.fromarray(render_page(str(LR.LIB / LR.PLATES[plate]["pdf"]), pg, dpi=600).rgb).convert("RGB")
    im = cache[pg]
    cx, cy = (bb[0] + bb[2]) / 2, (bb[1] + bb[3]) / 2
    x0, y0, x1, y1 = int(cx - 9 * u), int(cy - 8 * u), int(cx + 9 * u), int(cy + 8 * u)
    cr = im.crop((max(0, x0), max(0, y0), x1, y1)).copy()
    d = ImageDraw.Draw(cr)
    d.rectangle((bb[0] - x0 - 2, bb[1] - y0 - 2, bb[2] - x0 + 2, bb[3] - y0 + 2), outline=(230, 0, 0), width=1)
    cr = cr.resize((cr.width * 2, cr.height * 2))
    crops.append((s, cr))
key = {}
for k in range(0, len(crops), 12):
    part = crops[k:k + 12]
    W = max(c.width for _, c in part) + 10
    H = max(c.height for _, c in part) + 18
    sh = Image.new("RGB", (3 * W + 10, ((len(part) + 2) // 3) * H + 10), (255, 255, 255))
    dr = ImageDraw.Draw(sh)
    for n, (s, c) in enumerate(part):
        x, y = 5 + (n % 3) * W, 5 + (n // 3) * H
        dr.text((x, y), "%d  %s" % (k + n + 1, s), fill=(0, 0, 0))
        sh.paste(c, (x, y + 16))
        key[k + n + 1] = s
    out = "%s_%02d.png" % (prefix, k // 12 + 1)
    sh.save(out)
    print(out, sh.size)
pathlib.Path(prefix + ".key.json").write_text(json.dumps(key, indent=0))
