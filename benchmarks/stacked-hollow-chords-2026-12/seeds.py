"""seeded systems: sheets of unmarked staff strips with an x ruler (page px), for reading stacks by eye BEFORE the finder is shown"""
import sys, os, numpy as np
from PIL import Image, ImageDraw, ImageFont
import finder as F
OUT = '/private/tmp/claude-501/s/939606582134/scratchpad/w/seed/'
os.makedirs(OUT, exist_ok=True)
f = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 14)
def strip(who, p, st, x0, x1, marks=()):
    rgb = F.rgb_page(who, p); ys = st['line_ys']; sp = (ys[4] - ys[0]) / 4.0
    y0 = int(ys[0] - 5 * sp); y1 = int(ys[4] + 5 * sp)
    t = Image.fromarray(rgb[max(0, y0):y1, x0:x1]).convert('RGB')
    T = Image.new('RGB', (t.width, t.height + 16), 'white'); T.paste(t, (0, 16)); d = ImageDraw.Draw(T)
    for x in range((x0 // 100 + 1) * 100, x1, 100):
        d.line((x - x0, 0, x - x0, 12), fill=(255, 0, 0)); d.text((x - x0 + 2, 0), str(x), fill=(255, 0, 0), font=f)
    d.text((2, 18), 'staff %d' % st['staff_index'], fill=(0, 0, 255), font=f)
    for m in marks:
        d.rectangle((m[0] - x0, m[1] - y0 + 16, m[2] - x0, m[3] - y0 + 16), outline=(0, 170, 0), width=2)
    return T
def sheet(who, p, sy, staff_range, half, name, marks_by_staff=None):
    staves, _ = F.cmap(who, p)
    S = sorted([s for s in staves if s['system_index'] == sy], key=lambda s: s['staff_index'])
    xs0 = min(s['x_start'] for s in S); xs1 = max(s['x_end'] for s in S)
    mid = (xs0 + xs1) // 2
    x0, x1 = (xs0, mid + 20) if half == 0 else (mid - 20, xs1)
    tiles = []
    for i in staff_range:
        st = S[i]; mk = (marks_by_staff or {}).get(i, ())
        tiles.append(strip(who, p, st, x0, x1, mk))
    H = sum(t.height + 4 for t in tiles); W = max(t.width for t in tiles)
    sh = Image.new('RGB', (W, H), 'white'); y = 0
    for t in tiles: sh.paste(t, (0, y)); y += t.height + 4
    sh.save(OUT + name); return x0, x1
if __name__ == '__main__':
    who, p, sy = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); rng = [int(v) for v in sys.argv[4].split(',')]
    for half in (0, 1): print(sheet(who, p, sy, rng, half, '%s%d_s%d_h%d.png' % (who, p, sy, half)))
