import numpy as np, random
from PIL import Image, ImageDraw, ImageFont
import finder as F
f18 = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 17)
def site_tile(who, p, s, S=3, label='', boxes=(), pad=5, lw=1):
    """one staff, clef in view, thin box on the site (and optional extra boxes with colours)"""
    rgb = F.rgb_page(who, p); sp = s['sp']; L = s['lines']
    staves, _ = F.cmap(who, p)
    stf = [t for t in staves if t['system_index'] == s['system'] and t['staff_index'] - min(u['staff_index'] for u in staves if u['system_index'] == s['system']) == s['staff']][0]
    y0 = int(L[0] - 5 * sp); y1 = int(L[4] + 5 * sp)
    x0 = int(s['x0'] - pad * sp); x1 = int(s['x1'] + pad * sp)
    x0 = max(x0, int(stf['x_start'] + 5.6 * sp))
    t = Image.fromarray(rgb[max(0, y0):y1, max(0, x0):x1]).convert('RGB')
    cl = Image.fromarray(rgb[max(0, y0):y1, int(stf['x_start']):int(stf['x_start'] + 5.6 * sp)]).convert('RGB')
    T = Image.new('RGB', (cl.width + 6 + t.width, t.height), 'white'); T.paste(cl, (0, 0)); T.paste(t, (cl.width + 6, 0))
    T = T.resize((T.width * S, T.height * S), Image.LANCZOS)
    d = ImageDraw.Draw(T); ox = cl.width + 6 - max(0, x0)
    for b, col in [((s['x0'] - 3, s['y0'] - 3, s['x1'] + 3, s['y1'] + 3), (0, 170, 0))] + list(boxes):
        d.rectangle(((b[0] + ox) * S, (b[1] - max(0, y0)) * S, (b[2] + ox) * S, (b[3] - max(0, y0)) * S), outline=col, width=lw)
    d.rectangle((0, 0, T.width, 21), fill=(255, 255, 255)); d.text((3, 2), label, fill=(0, 0, 0), font=f18)
    return T
def sheet(tiles, path, cols=3):
    rows = [tiles[i:i + cols] for i in range(0, len(tiles), cols)]
    Wm = max(sum(t.width + 6 for t in r) for r in rows); Hs = sum(max(t.height for t in r) + 6 for r in rows)
    sh = Image.new('RGB', (Wm, Hs), 'white'); y = 0
    for r in rows:
        x = 0
        for t in r: sh.paste(t, (x, y)); x += t.width + 6
        y += max(t.height for t in r) + 6
    sh.save(path)
