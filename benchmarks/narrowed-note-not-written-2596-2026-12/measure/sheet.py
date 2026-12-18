"""2.596 r1: one crop sheet from the PRINT (600 dpi) of the heads where the 11-09 ruling's first candidate would be WRONG (or where the
head is not a printed note at all). Each tile: one staff, the bar (his truth's cell box) with the staff's opening clef and key pasted at
the left, ONE thin box = the reader's own detector box for the head (a BOX, not its ink), nothing else drawn. KEY.txt beside it.

    python3 sheet.py POPA.json OUTDIR"""
import json, os, pathlib, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from tools.omr.staged import lane_report as L
from tools.omr.staged import bar_truth as B
from tools.omr.preprocessing import render_page

rows = json.loads(pathlib.Path(sys.argv[1]).read_text())
out = pathlib.Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
W = pathlib.Path(sys.argv[1]).parent
FONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 56)
LIB = ROOT / "library"
pick = [r for r in rows if r.get("r3_right") is False and r.get("candidates")] + [r for r in rows if not r.get("truth_note")]
pick += [r for r in rows if r["fate"] == "chord_value_undecided" and r.get("truth_note") is None]
seen, tiles, key = set(), [], []
cache = {}
for r in pick:
    if r["glyph"] in seen:
        continue
    seen.add(r["glyph"])
    plate, pg = r["plate"], r["page"]
    if (plate, pg) not in cache:
        cache[(plate, pg)] = Image.fromarray(render_page(str(LIB / L.PLATES[plate]["pdf"]), pg, dpi=600).rgb).convert("RGB")
    im = cache[(plate, pg)]
    X = json.loads((W / ("%s.fates.extract.json" % plate)).read_text())
    tb = {(b["place"]["system"], b["place"]["staff"], b["place"]["cell"]): b for b in B.load_truth(plate)[(plate, pg)]}
    cb = tb[(r["system"], r["staff"], r["cell"])]["place"]["cell_box_page_px"]
    u = 2.0 * L.PLATES[plate]["unit"]
    y0, y1 = cb[1] - 1.5 * u, cb[3] + 1.5 * u
    pre = "glyph/%d/%d/%d/0/" % (pg, r["system"], r["staff"])
    ck = [o["detail"]["bbox_page_px"] for o in X["glyph_boxes"] if o["subject"].startswith(pre)
          and (o["value"][0].startswith("clef") or o["value"][0].startswith("key"))]
    pieces = []
    if ck and r["cell"] > 0:
        pieces.append(im.crop((int(min(b[0] for b in ck) - u), int(y0), int(max(b[2] for b in ck) + u), int(y1))))
    x0, x1 = cb[0] - 2 * u, cb[2] + 2 * u
    main = im.crop((int(x0), int(y0), int(x1), int(y1))).copy()
    b = r["box"]
    lw = max(2, int(round(0.12 * u)))
    ImageDraw.Draw(main).rectangle([b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0], outline=(210, 0, 0), width=lw)
    pieces.append(main)
    gap = int(u)
    body = Image.new("RGB", (sum(p.width for p in pieces) + gap * (len(pieces) - 1), max(p.height for p in pieces)), "white")
    x = 0
    for p in pieces:
        body.paste(p, (x, 0))
        x += p.width + gap
    n = len(tiles) + 1
    lab = Image.new("RGB", (body.width, 80), "white")
    ImageDraw.Draw(lab).text((10, 8), str(n), fill=(0, 0, 0), font=FONT)
    t = Image.new("RGB", (body.width, body.height + 80), "white")
    t.paste(lab, (0, 0))
    t.paste(body, (0, 80))
    t.save(out / ("tile_%02d.png" % n))
    tiles.append(t)
    tn = r.get("truth_note") or {}
    key.append("%d  %s p%d %s %s | record pitch %s, fate %s, reader %s/%s, candidates (beats) %s | ruling's first pick %s | his truth: %s"
               % (n, plate, pg, r["glyph"], r.get("truth_where"), r["pitch_record"], r["fate"], r["reader"], r["reason"],
                  [c[0] for c in r["candidates"]], r["r3_pick"], ("%s %g" % (tn.get("pitch"), tn.get("q"))) if tn else
                  "no note at this pitch; his bar: %s" % r.get("truth_bar")))
wmax = max(t.width for t in tiles)
sheet = Image.new("RGB", (wmax, sum(t.height for t in tiles) + 40 * len(tiles)), "white")
y = 0
for t in tiles:
    sheet.paste(t, (0, y))
    y += t.height + 40
scale = min(1.0, 2400 / sheet.width)
sheet = sheet.resize((int(sheet.width * scale), int(sheet.height * scale)))
sheet.save(out / "sheet_1.png")
(out / "KEY.txt").write_text("2.596 r1 sheet_1: the red box on each tile is the READER'S OWN detector box for the head (a box, not its ink); "
                              "nothing else is drawn. Clef and key are the staff's own, pasted at the left.\n" + "\n".join(key) + "\n")
print("\n".join(key))
