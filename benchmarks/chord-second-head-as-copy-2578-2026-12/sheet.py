"""ROADMAP 2.578 -- the print sheet for the owner (saved, not sent): the real notes thrown out as copies. Print only: one staff per tile, its clef and key at the
left, then the bar; THE READER'S OWN BOXES, thin at their own size: RED = the box refused or dropped as a copy, BLUE = the box that was kept (written) instead.
python3 sheet.py trace.json OUT_DIR   (needs SC rasters + 2563 extracts)"""
import json, os, pickle, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lib2563 as L
SC = "/private/tmp/claude-501/s/939606582134/scratchpad/"
R = json.load(open(sys.argv[1])); B = {b["subj"]: b for b in R["boxes"]}; out = sys.argv[2]; os.makedirs(out, exist_ok=True)
CASES = [  # (title, refused box, kept box, truth note named)
    ("Bassoons bar 67: the lower head (G3) of a third; RED box refused as a copy (stacked_head_duplicate)", "glyph/3/1/2/2/4", "glyph/3/1/2/2/9"),
    ("Viola bar 49: the upper head (F3) of a third; RED box dropped as a mark-group member at EXPORT", "glyph/3/0/9/0/9", "glyph/3/0/9/0/8"),
    ("Oboes bar 48: the lower head (F5) of a second; RED box dropped as a mark-group member at EXPORT", "glyph/2/1/1/14/5", "glyph/2/1/1/14/3"),
    ("Bassoons bar 48: the pair B2 + D3; RED box refused as a copy (notehead_is_a_duplicate_box), BLUE kept", "glyph/2/1/3/14/5", "glyph/2/1/3/14/6"),
    ("Violin II bar 20: the C5 above the head; RED box dropped as a mark-group member at EXPORT", "glyph/2/0/8/3/4", "glyph/2/0/8/3/3"),
]
X = {"litolff": pickle.load(open(SC + "2563/lit_x.pkl", "rb"))}
tiles = []
for title, rs, ks in CASES:
    r, k = B[rs], B[ks]; u = r["u"]; pg = r["page"]; st = tuple(r["key"][:2])
    P = L.Page(X[r["plate"]], pg); lines = P.lines[st]; ext = P.extent.get(st) or [0, 0]
    a = np.load(SC + "rgb_%s_%d.npy" % (r["plate"], pg), mmap_mode="r")
    y0, y1 = int(lines[0] - 4.5 * u), int(lines[-1] + 4.5 * u)
    cb = P.cells[tuple(r["key"])]
    bx0 = int(min(r["box"][0], k["box"][0]) - 3.5 * u); bx1 = int(max(r["box"][2], k["box"][2]) + 3.5 * u)
    lead = np.array(a[y0:y1, int(ext[0]) - 2:int(ext[0] + 9 * u)]); bar = np.array(a[y0:y1, bx0:bx1])
    f = 3
    gap = np.full((lead.shape[0], 10, 3), 255, np.uint8)
    im = Image.fromarray(np.hstack([lead, gap, bar])).resize(((lead.shape[1] + 10 + bar.shape[1]) * f, lead.shape[0] * f), Image.LANCZOS)
    d = ImageDraw.Draw(im); off = (lead.shape[1] + 10)
    for b, col in ((k, (0, 90, 255)), (r, (255, 0, 0))):
        d.rectangle([(b["box"][0] - bx0 + off) * f, (b["box"][1] - y0) * f, (b["box"][2] - bx0 + off) * f, (b["box"][3] - y0) * f], outline=col, width=1)
    T = Image.new("RGB", (im.width, im.height + 24), "white"); T.paste(im, (0, 24)); ImageDraw.Draw(T).text((4, 6), title, fill=(0, 0, 0))
    tiles.append(T)
W = max(t.width for t in tiles); H = sum(t.height + 6 for t in tiles)
S = Image.new("RGB", (W, H), "white"); y = 0
for t in tiles: S.paste(t, (0, y)); y += t.height + 6
S.save(out + "/sheet.png"); print(S.size)
