"""Print-only numbered sheet: each row = the staff's opening (clef + key) and the bar, a thin box at the head's exact box."""
import json, numpy as np
from PIL import Image, ImageDraw, ImageFont
tr = json.load(open('trace_lit.json'))
CLEFS = json.load(open('clefs.json'))
pick = [(1, 0), (2, 0), (2, 1), (2, 2), (0, 0), (5, 0), (9, 0), (10, 0), (15, 0), (17, 0), (18, 0), (19, 0), (20, 0)]
u = 15.75
rows = []; key = []
try:
    font = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 64)
except Exception:
    font = ImageFont.load_default()
for num, (n, wi) in enumerate(pick, 1):
    r = tr[n]; it = r['item']; w = r['written'][wi]; b = w['box'][0]['detail']['bbox_page_px']
    pg = Image.open('crops_lit/page%d.png' % it['page']).convert('RGB'); B = np.asarray(pg.convert('L')) < 128
    lines = r['lines'][0]['value']; row = int(lines[0])
    xs = np.where(B[row - 1:row + 2].any(axis=0))[0]
    # staff start: first x of a run of >= 5 sp of line ink
    run = 0; x_start = 0
    for x in range(B.shape[1]):
        run = run + 1 if B[row - 1:row + 2, x].any() else 0
        if run >= 5 * u: x_start = x - run; break
    ya, yb = int(min(lines[0], b[1]) - 4 * u), int(max(lines[-1], b[3]) + 4 * u)
    cb = CLEFS.get('%d/%d/%d' % (it['page'], it['system'], it['staff']))
    x_start = int(cb[0]) if cb else x_start
    opening = pg.crop((x_start - 5, ya, int(x_start + 9 * u), yb))
    xa, xb = int(b[0] - 6 * u), int(b[2] + 6 * u)
    bar = pg.crop((xa, ya, xb, yb)).copy(); d = ImageDraw.Draw(bar)
    d.rectangle([b[0] - xa - 1, b[1] - ya - 1, b[2] - xa + 1, b[3] - ya + 1], outline=(255, 140, 0), width=2)
    h = yb - ya
    strip = Image.new('RGB', (160 + opening.width + 30 + bar.width, h), 'white'); ds = ImageDraw.Draw(strip)
    ds.text((20, h // 2 - 40), str(num), fill=(0, 0, 0), font=font)
    strip.paste(opening, (160, 0)); ds.line([(160 + opening.width + 15, 0), (160 + opening.width + 15, h)], fill=(150, 150, 150), width=3)
    strip.paste(bar, (160 + opening.width + 30, 0))
    rows.append(strip)
    key.append('%d  Litolff p%d %s, glyph %s: the file writes %s; Sean\'s bar says %s (%s, %s)' % (
        num, it['page'], it['where'], '/'.join(map(str, w['glyph'])), it['got'], it['truth'], it['sub'], it['flag']))
W = max(s.width for s in rows); H = sum(s.height for s in rows) + 10 * len(rows)
sheet = Image.new('RGB', (W, H), 'white'); y = 0
for s in rows:
    sheet.paste(s, (0, y)); y += s.height + 10
out = '/Users/seanjohnson/Desktop/ReEngrave-manager-briefs/2026-12-14/2532-sheets/'
sheet.save(out + 'step0_truth_and_ledger_13.png')
open(out + 'step0_key.txt', 'w').write('2.532 step 0, print-only sheet (orange box = the head the file writes; left = the staff\'s opening clef and key).\n'
    '1-4: the head\'s ink is centred on the top line (ours); his bar says a step higher.\n5-13: far heads whose ledger count disagrees with his bar.\n' + '\n'.join(key) + '\n')
print(sheet.size)
