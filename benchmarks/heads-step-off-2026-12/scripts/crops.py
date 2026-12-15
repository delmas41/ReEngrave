import json, os, sys, pathlib
sys.path.insert(0, os.getcwd())
from PIL import Image, ImageDraw, ImageFont
import numpy as np
from tools.omr.preprocessing import render_page
from tools.omr.staged import lane_report as L
plate, trace, outdir = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3])
outdir.mkdir(parents=True, exist_ok=True)
cache = {}
def page(pg):
    p = outdir / ('page%d.png' % pg)
    if pg not in cache:
        if not p.exists():
            Image.fromarray(render_page(str(L.LIB / L.PLATES[plate]['pdf']), pg, dpi=600).rgb).convert('RGB').save(p)
        cache[pg] = Image.open(p).convert('RGB')
    return cache[pg]
unit = L.PLATES[plate]['unit']
for n, r in enumerate(json.load(open(trace))):
    it = r['item']
    if not r['written']:
        continue
    im = page(it['page'])
    boxes = [w['box'][0]['detail']['bbox_page_px'] for w in r['written'] if isinstance(w['box'], list) and w['box']]
    x0 = min(b[0] for b in boxes) - 5 * unit; x1 = max(b[2] for b in boxes) + 5 * unit
    y0 = min(b[1] for b in boxes) - 6 * unit; y1 = max(b[3] for b in boxes) + 6 * unit
    cr = im.crop((int(x0), int(y0), int(x1), int(y1))).copy()
    sc = 3
    cr = cr.resize((cr.width * sc, cr.height * sc), Image.NEAREST)
    dr = ImageDraw.Draw(cr)
    for w in r['written']:
        b = w['box'][0]['detail']['bbox_page_px']
        dr.rectangle([(b[0] - x0) * sc, (b[1] - y0) * sc, (b[2] - x0) * sc, (b[3] - y0) * sc], outline=(255, 0, 0), width=1)
        dr.text(((b[2] - x0) * sc + 3, (b[1] - y0) * sc - 12), str(w['glyph'][4]), fill=(255, 0, 0))
    cr.save(outdir / ('%02d_%s_%s_T%s_G%s.png' % (n, it['where'].replace(' ', ''), it['sub'].replace(' ', ''), it['truth'], it['got'])))
