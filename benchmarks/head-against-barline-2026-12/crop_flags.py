"""ROADMAP 2.462 -- OUR look at 2.463's eight Brahms bar-end flag bars: the bar's last ~5 spaces to just past its right barline. Orange = the
head boxes refused `claimed_by:*` (the barline claim), blue = the flag boxes; nothing else drawn. usage: crop_flags.py CELLS.json OUT.png"""
import json, sys, pathlib
from PIL import Image, ImageDraw
from tools.omr.staged import lane_report as LR
from tools.omr.preprocessing import render_page
cells = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2])
KEYS = ['5/1/10/0', '5/0/11/3', '5/0/12/0', '5/0/13/0', '5/0/13/7', '25/0/11/3', '25/0/12/9', '25/1/10/9']
u = 32.0; cache = {}; crops = []
for ck in KEYS:
    cc = cells[ck]; pg = int(ck.split('/')[0])
    bb = {o['subject']: (o['value'][0], o['detail']['bbox_page_px']) for o in cc['obs'] if o.get('quantity') == 'glyph_box' and o['detail'].get('bbox_page_px')}
    refused = {v['subject'] for v in cc['ver'] if v.get('quantity') == 'notehead_is_not_a_notehead' and v.get('value') is True and str(v.get('reason', '')).startswith('claimed_by')}
    flags = [s for s, (c, _) in bb.items() if c.startswith('flag')]
    heads = [b for s, (c, b) in bb.items() if c.startswith('notehead')]
    x1 = max(b[2] for b in heads) + 2 * u; x0 = x1 - 9 * u
    ys = [b[1] for b in heads] + [b[3] for b in heads]; y0 = min(ys) - 3 * u; y1 = max(ys) + 3 * u
    if pg not in cache:
        cache.clear(); cache[pg] = Image.fromarray(render_page(str(LR.LIB / LR.PLATES['brahms']['pdf']), pg, dpi=600).rgb).convert('RGB')
    cr = cache[pg].crop((int(x0), int(y0), int(x1), int(y1))).copy(); d = ImageDraw.Draw(cr)
    for s in refused:
        b = bb[s][1]; d.rectangle((b[0] - x0 - 2, b[1] - y0 - 2, b[2] - x0 + 2, b[3] - y0 + 2), outline=(255, 120, 0), width=2)
    for s in flags:
        b = bb[s][1]; d.rectangle((b[0] - x0 - 2, b[1] - y0 - 2, b[2] - x0 + 2, b[3] - y0 + 2), outline=(0, 90, 255), width=1)
    crops.append((ck, cr.resize((360, int(cr.height * 360 / cr.width)))))
H = max(c.height for _, c in crops) + 16
sh = Image.new('RGB', (2 * 370 + 10, 4 * H + 10), (255, 255, 255)); d = ImageDraw.Draw(sh)
for n, (t, c) in enumerate(crops):
    x, y = 5 + (n % 2) * 370, 5 + (n // 2) * H; d.text((x, y), '%d %s' % (n + 1, t), fill=(0, 0, 0)); sh.paste(c, (x, y + 13))
out.parent.mkdir(parents=True, exist_ok=True); sh.save(out); print(out)
