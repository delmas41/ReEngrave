import sys, numpy as np
from PIL import Image, ImageDraw, ImageFont
import finder as F

def tile(who, p, s, S=3, pad=6, label='', boxes=(), extra_marks=()):
    rgb = F.rgb_page(who, p); sp = s['sp']
    k = s['staff_k']; staves, _ = F.cmap(who, p)
    L = s['lines']
    x0 = int(s['x0'] - pad * sp); x1 = int(s['x1'] + pad * sp)
    y0 = int(L[0] - 5 * sp); y1 = int(L[4] + 5 * sp)
    # keep clef in view: also paste the staff start (clef) strip to the left
    t = Image.fromarray(rgb[max(0, y0):y1, max(0, x0):x1]).convert('RGB')
    stf = [st for st in staves if st['system_index'] == s['system'] and st['staff_index'] == s['staff']][0]
    cl = Image.fromarray(rgb[max(0, y0):y1, int(stf['x_start']):int(stf['x_start'] + 5.5 * sp)]).convert('RGB')
    W = cl.width + 8 + t.width
    T = Image.new('RGB', (W, t.height), 'white'); T.paste(cl, (0, 0)); T.paste(t, (cl.width + 8, 0))
    T = T.resize((T.width * S, T.height * S), Image.LANCZOS)
    d = ImageDraw.Draw(T); ox = cl.width + 8 - max(0, x0)
    for h in s['heads']:
        cx = (h['cx'] + ox) * S; cy = (h['cy'] - max(0, y0)) * S
        d.ellipse((cx - 4, cy - 4, cx + 4, cy + 4), outline=(0, 160, 0), width=2)
    for b, col in boxes:
        d.rectangle(((b[0] + ox) * S, (b[1] - max(0, y0)) * S, (b[2] + ox) * S, (b[3] - max(0, y0)) * S), outline=col, width=1)
    f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 18)
    d.rectangle((0, 0, T.width, 22), fill=(255, 255, 255))
    d.text((3, 2), label, fill=(0, 0, 0), font=f)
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

if __name__ == '__main__':
    who, p = sys.argv[1], int(sys.argv[2]); sel = sys.argv[3] if len(sys.argv) > 3 else None
    ss = F.find_page(who, p)
    out = [s for s in ss if (sel is None or str(s['system']) == sel)]
    ts = [tile(who, p, s, S=2, label='#%d sy%d st%d n%d %s' % (i, s['system'], s['staff'], s['n'], s['steps'])) for i, s in enumerate(out[:12])]
    sheet(ts, '/private/tmp/claude-501/s/939606582134/scratchpad/w/viz_%s%d.png' % (who, p), cols=3)
