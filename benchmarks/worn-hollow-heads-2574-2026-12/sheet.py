"""2.574 print sheet: the hollow heads of his judged pages the slit rule still cannot read (knock-out, every other head box held).
Print only, nothing of ours drawn (the rule read nothing there); each tile is the staff's start (clef and key) beside the mark, the mark
centred. Numbered; the key is in KEY.txt beside it.  python3 sheet.py"""
import json, sys, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '.')
import pop2574 as PP
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
OUT = '../../out/print/2574-worn-hollow/'
K = json.load(open(S + 'l2574/knock.json'))
rows = {r['id']: r for r in PP.rows()[0]}
miss = [m for m in K['missed'] if m['group'] == 'lost'] + [m for m in K['missed'] if m['group'] == 'read'][:8]
tiles, key = [], []
for i, m in enumerate(miss, 1):
    r = rows[m['id']]; P = PP.plate(r['plate']); sp = r['sp']
    rgb = np.load(S + 'rgb_%s_%d.npy' % (r['plate'], r['page']))
    ln = P.lines['staff/%d/%d/%d' % (r['page'], r['system'], r['staff'])]
    c0 = P.cellbox['cell/%d/%d/%d/0' % (r['page'], r['system'], r['staff'])]
    y0, y1 = int(ln[0] - 3 * sp), int(ln[-1] + 3 * sp)
    start = rgb[y0:y1, max(0, int(c0[0] - 1 * sp)):int(c0[0] + 7 * sp)]
    mark = rgb[y0:y1, int(r['cx'] - 4 * sp):int(r['cx'] + 4 * sp)]
    gap = np.full((y1 - y0, 6, 3), 160, dtype=np.uint8)
    t = Image.fromarray(np.hstack([start, gap, mark]))
    sc = 3 if r['plate'] == 'litolff' else 2
    t = t.resize((t.size[0] * sc, t.size[1] * sc), Image.LANCZOS)
    ImageDraw.Draw(t).text((4, 4), str(i), fill=(200, 0, 0))
    tiles.append(t)
    key.append('%d  %s %s p%d %s %s (judged %s; our rule: %s)' % (i, r['plate'], r['where'], r['page'], r['pitch'], 'half', m['group'], ','.join(m['why'])))
w = max(t.size[0] for t in tiles); h = max(t.size[1] for t in tiles); cols = 2
sheet = Image.new('RGB', (cols * w, ((len(tiles) + cols - 1) // cols) * h + 40), (255, 255, 255))
ImageDraw.Draw(sheet).text((6, 10), '2.574: hollow heads the worn-head slit rule still cannot read. Print only; no boxes (our reader read nothing here). Left of each tile: the staff start (clef, key).', fill=(0, 0, 0))
for k, t in enumerate(tiles): sheet.paste(t, ((k % cols) * w, 40 + (k // cols) * h))
sheet.save(OUT + 'sheet_unread_hollow_heads.png')
open(OUT + 'KEY.txt', 'w').write('\n'.join(key) + '\n')
print('\n'.join(key))
