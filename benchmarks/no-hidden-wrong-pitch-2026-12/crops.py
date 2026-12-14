"""Crops for OUR look: one staff, clef+key from the staff start on the left, the bar with a thin red box at the head."""
import json, pickle, sys, pathlib
import fitz
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a06c27483d230f212')
from tools.omr.staged import lane_report as LR
by = pickle.load(open('by.pkl', 'rb'))
items = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
pdf = fitz.open(str(LR.LIB / LR.PLATES['litolff']['pdf']))
imgs = {}
f = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
tiles = []
for i, it in enumerate(items):
    g = it['rg']; pg, s, st = [int(x) for x in g.split('/')[1:4]]
    if pg not in imgs:
        pix = pdf[pg].get_pixmap(dpi=600, colorspace=fitz.csGRAY)
        imgs[pg] = Image.frombytes("L", (pix.width, pix.height), pix.samples)
    img = imgs[pg]
    sk = 'staff/%d/%d/%d' % (pg, s, st)
    ln = [x for x in by[sk] if x['quantity'] == 'staff_lines'][0]['value']
    x0s = [x for x in by[sk] if x['quantity'] == 'staff_extent'][0]['value'][0]
    sp = (ln[-1] - ln[0]) / 4
    y0, y1 = int(ln[0] - 5 * sp), int(ln[-1] + 5 * sp)
    b = [x for x in by[g] if x['quantity'] == 'glyph_box'][0]['detail']['bbox_page_px']
    head = img.crop((int(x0s - sp), y0, int(x0s + 9 * sp), y1)).convert('RGB')
    bx0 = int(b[0] - 14 * sp); bar = img.crop((bx0, y0, int(b[2] + 10 * sp), y1)).convert('RGB')
    ImageDraw.Draw(bar).rectangle((b[0] - bx0 - 2, b[1] - y0 - 2, b[2] - bx0 + 2, b[3] - y0 + 2), outline=(230, 0, 0), width=2)
    t = Image.new('RGB', (head.width + 10 + bar.width, bar.height + 34), 'white')
    t.paste(head, (0, 34)); t.paste(bar, (head.width + 10, 34))
    ImageDraw.Draw(t).text((4, 4), '#%d %s %s %s' % (i + 1, it['where'], it['sub'], it['label']), fill=(0, 0, 0), font=f)
    tiles.append(t)
W = max(t.width for t in tiles); H = sum(t.height + 6 for t in tiles)
sheet = Image.new('RGB', (W, H), 'white'); y = 0
for t in tiles:
    sheet.paste(t, (0, y)); y += t.height + 6
sheet.save(out / 'sheet.png'); print(out / 'sheet.png', len(tiles))
