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
EX = {k: G.load(X / (k + ".extract.json")) for k in ("brahms", "litolff", "brahms058", "mozart48")}
MOZ = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf"
# (sheet, extract, plate, head glyph, mark glyph (its detector box), caption)
T = [
 (1, "brahms058", "brahms", "glyph/5/1/12/9/12", "glyph/5/1/12/9/1", "1  Brahms p5 Cello bar 45 (judged: no dot): the knob right of the quarter; rule REFUSES (the eighth rest's own ink, decided)"),
 (1, "litolff", "litolff", "glyph/3/0/3/1/11", "glyph/3/0/3/1/8", "2  Litolff p3 Bassoons bar 50 (his bar: plain half): the tip of the tie; rule REFUSES (the page arc claim holds the whole blob)"),
 (1, "brahms", "brahms", "glyph/1/0/13/5/11", "glyph/1/0/13/5/8", "3  Brahms p1 staff 13 (2.151 tile 11: part of an 8 rest): rule REFUSES (the box is refused, held by the rest's claim)"),
 (1, "brahms058", "brahms", "glyph/0/0/9/0/7", "glyph/0/0/9/0/12", "4  Brahms p0 staff 9 (not judged): a mark under the word; rule REFUSES (a word's letters hold the whole blob)"),
 (1, "brahms058", "brahms", "glyph/5/1/13/2/3", "glyph/5/1/13/2/8", "5  Brahms p5 staff 13 (not judged): a mark by an eighth rest; rule REFUSES (the page rest claim holds the whole blob)"),
 (2, "brahms058", "brahms", "glyph/5/0/0/6/3", "glyph/5/0/0/6/4", "6  Brahms p5 staff 0 (not judged): dot at a tie's start; rule KEEPS (its blob is one stroke with the arc: cannot tell)"),
 (2, "brahms058", "brahms", "glyph/5/0/2/1/5", "glyph/5/0/2/1/7", "7  Brahms p5 staff 2 (not judged): dot at a tie's start; rule KEEPS (same)"),
 (2, "brahms058", "brahms", "glyph/5/0/11/1/3", "glyph/5/0/11/1/15", "8  Brahms p5 staff 11 (not judged): dot at a tie's start; rule KEEPS (same)"),
 (2, "mozart48", "mozart", "glyph/4/1/3/3/0", "glyph/4/1/3/3/6", "9  Mozart p4 (no truth): a dot after a stem-up note; the head reader ALSO claims its blob; rule KEEPS (a head claim is not built)"),
 (2, "brahms", "brahms", "glyph/1/0/2/2/10", None, "10  Brahms p1 Clarinet bar 10 (his bar: right): a real dot under a tie's box; rule KEEPS"),
]
BOX10 = [2594.975, 1077.35, 2609.55, 1091.1]
sheets = {1: [], 2: []}; key = []
for sh, ex, plate, head, mglyph, cap in T:
    d, boxes, byid, strokes, hink = EX[ex]
    mbox = [float(v) for v in boxes[mglyph]["detail"]["bbox_page_px"]] if mglyph else BOX10
    pgn = int(head.split("/")[1])
    if plate == "mozart":
        import numpy as np
        from tools.omr.preprocessing import render_page
        g = np.asarray(render_page(MOZ, pgn, dpi=600).rgb); g = g.mean(axis=2).astype(np.uint8) if g.ndim == 3 else g
        im = Image.fromarray(g).convert("RGB")
    else:
        im = Image.fromarray(__import__("numpy").array(pg.page(plate, pgn))).convert("RGB")
    sp = G.sp_near(strokes, pgn, mbox[0], mbox[1], 24.0 if plate == "mozart" else L.PLATES[plate]["unit"])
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
    sheets[sh].append(t); key.append("%s  head %s, mark box %s (ours: %s)" % (cap, head, mbox, "detector box"))
for sh, tiles in sheets.items():
    W = max(t.width for t in tiles); H = sum(t.height + 30 for t in tiles)
    sheet = Image.new("RGB", (W, H + 70), "white"); ImageDraw.Draw(sheet).text((6, 6), "2.598 r2 sheet %d: the thin RED box on each tile is OURS (the detector's box of the mark the rule asks about), at its exact size; nothing else drawn." % sh, fill=(0, 0, 0), font=FONT)
    y = 70
    for t in tiles:
        sheet.paste(t, (0, y)); y += t.height + 30
    sheet.save(OUT / ("sheet_%d.png" % sh))
(OUT / "KEY.txt").write_text("2.598 r2 -- print crops, 600 dpi; the red box is OURS on every tile and is the DETECTOR's box of the mark (tile 10: the dot box of the judged dot).\nSheet 1 = dots the rule refuses (tiles 1-3 judged by Sean; 4-5 not judged). Sheet 2 = dots it keeps.\n" + "\n".join(key) + "\n")
print("\n".join(key))
