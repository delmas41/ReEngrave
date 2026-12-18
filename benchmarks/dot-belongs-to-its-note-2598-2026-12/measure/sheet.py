"""2.598 r1: two crop sheets from the PRINT (600 dpi). Each tile: ONE staff, the staff's opening clef and key pasted at the left, ONE thin box drawn at the EXACT size of the mark asked about (the box is OURS: the
detector's box of the mark, or, for unboxed ink, the box of its page-stroke blob), nothing else drawn. A caption under each tile names the mark and what Sean said. KEY.txt beside the sheets.
    python3 sheet.py X(dir with the extracts) OUTDIR"""
import json, sys, pathlib
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import pg, geom_run as G
from tools.omr.staged import lane_report as L
X = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
FONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 40); SMALL = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 34)
EX = {k: G.load(X / (k + ".extract.json")) for k in ("brahms", "litolff", "brahms.p58", "litolff.p11")}
# (sheet, extract, plate, head glyph, mark box, caption)
T = [
 (1, "litolff.p11", "litolff", "glyph/11/0/1/10/7", [1648, 624, 1654, 629], "1  Litolff p11 Oboe bar 212: the speck right of the half note. Sean: no dot, the end of a tie cut by the staff line"),
 (1, "brahms.p58", "brahms", "glyph/5/1/12/9/12", [5369, 6831, 5387, 6849], "2  Brahms p5 Cello bar 45: the knob right of the quarter. Sean: definitely no dot (it is the eighth rest's)"),
 (1, "brahms.p58", "brahms", "glyph/8/0/2/0/10", [1013, 1274, 1026, 1290], "3  Brahms p8 Clarinet bar 46: Sean: there is a dot"),
 (1, "brahms.p58", "brahms", "glyph/8/0/3/5/19", [2870, 1575, 2884, 1590], "4  Brahms p8 Bassoon bar 51: Sean: there is a dot"),
 (1, "brahms.p58", "brahms", "glyph/8/0/7/12/0", [5344, 2697, 5358, 2718], "5  Brahms p8 Violin bar 58: Sean: there is a dot (no detector box; box = its ink blob)"),
 (1, "brahms.p58", "brahms", "glyph/8/0/8/10/4", [4619, 2952, 4635, 2975], "6  Brahms p8 Viola bar 56: Sean: there is a dot (no detector box; box = its ink blob)"),
 (2, "litolff", "litolff", "glyph/3/0/3/1/11", [705, 882, 714, 889], "7  Litolff p3 Bassoons bar 50: the speck right of the half note. His bar: plain half notes (no dot)"),
 (2, "brahms", "brahms", "glyph/1/0/13/5/11", [4547, 3784, 4566, 3802], "8  Brahms p1 bar 13 (staff 13): the round box right of the note. 2.151 tile 11, Sean: part of an eighth rest"),
 (2, "litolff", "litolff", "glyph/2/0/9/1/0", [678, 1727, 686, 1735], "9  Litolff p2 Viola bar 18: a dot he prints, standing farthest from its note on the judged plates (0.63 sp)"),
 (2, "brahms", "brahms", "glyph/1/0/9/0/13", [1624, 2717, 1641, 2730], "10  Brahms p1 Violin bar 8: a dot he prints, 0.55 sp from its note"),
 (2, "brahms", "brahms", "glyph/1/1/6/7/2", [5075, 5612, 5090, 5626], "11  Brahms p1 Horn bar 22, lower voice: a dot he prints that main does not write (no detector box; box = its ink blob)"),
]
sheets = {1: [], 2: []}; key = []
for sh, ex, plate, head, mbox, cap in T:
    d, boxes, byid, strokes, hink = EX[ex]
    pgn = int(head.split("/")[1]); im = Image.fromarray(__import__("numpy").array(pg.page(plate, pgn))).convert("RGB")
    sp = G.sp_near(strokes, pgn, mbox[0], mbox[1], L.PLATES[plate]["unit"])
    pre = "/".join(head.split("/")[:5]) + "/"
    stf = [r["detail"]["bbox_page_px"] for k, r in boxes.items() if k.startswith(pre) and r["value"][0] == "staff"]
    if not stf:                                  # the cell's own staff box is missing: use the head's height
        y0, y1 = mbox[1] - 3 * sp, mbox[3] + 3 * sp
    else:
        sb = stf[0]; y0, y1 = sb[1] - 1.2 * sp, sb[3] + 1.2 * sp
    ck = [r["detail"]["bbox_page_px"] for k, r in boxes.items() if k.startswith("/".join(head.split("/")[:5]).rsplit("/", 1)[0] + "/") and k.split("/")[5] and
          k.split("/")[4] == "0" and (r["value"][0].startswith("clef") or r["value"][0].startswith("key"))]
    x0, x1 = mbox[0] - 9 * sp, mbox[2] + 6 * sp
    pieces = []
    if ck and x0 > max(b[2] for b in ck) + 2 * sp:
        pieces.append(im.crop((int(min(b[0] for b in ck) - 0.5 * sp), int(y0), int(max(b[2] for b in ck) + 0.5 * sp), int(y1))))
    main = im.crop((int(x0), int(y0), int(x1), int(y1))).copy()
    ImageDraw.Draw(main).rectangle([mbox[0] - x0, mbox[1] - y0, mbox[2] - x0, mbox[3] - y0], outline=(210, 0, 0), width=2)
    pieces.append(main)
    gap = int(sp)
    body = Image.new("RGB", (sum(p.width for p in pieces) + gap * (len(pieces) - 1), max(p.height for p in pieces)), "white")
    x = 0
    for p in pieces:
        body.paste(p, (x, 0)); x += p.width + gap
    sc = 1500.0 / body.width if body.width > 1500 else 1.0
    body = body.resize((int(body.width * sc), int(body.height * sc)))
    lab = Image.new("RGB", (max(body.width, 1500), 60), "white"); ImageDraw.Draw(lab).text((6, 8), cap[:118], fill=(0, 0, 0), font=SMALL)
    t = Image.new("RGB", (max(body.width, 1500), body.height + 60), "white"); t.paste(body, (0, 0)); t.paste(lab, (0, body.height))
    sheets[sh].append(t); key.append("%s  head %s, mark box %s (ours: %s)" % (cap, head, mbox, "detector box" if "blob" not in cap else "box of the page-stroke blob"))
for sh, tiles in sheets.items():
    W = max(t.width for t in tiles); H = sum(t.height + 30 for t in tiles)
    sheet = Image.new("RGB", (W, H + 70), "white"); ImageDraw.Draw(sheet).text((6, 6), "2.598 r1 sheet %d: the thin RED box on each tile is OURS (the reader's box, or the ink blob's box), drawn at its exact size; nothing else drawn." % sh, fill=(0, 0, 0), font=FONT)
    y = 70
    for t in tiles:
        sheet.paste(t, (0, y)); y += t.height + 30
    sheet.save(OUT / ("sheet_%d.png" % sh))
(OUT / "KEY.txt").write_text("2.598 r1 -- print crops, 600 dpi; the red box is OURS on every tile; whose box: the detector's box of the mark, except tiles 5, 6, 11 (no detector box: the box of the unread ink blob).\nSheet 1 = the six bars he judged (tiles 1-6). Sheet 2 = tiles 7-11.\n" + "\n".join(key) + "\n")
print("\n".join(key))
