"""2.574 debug picture: slit pixels (cyan), stems by ink (green), held head boxes (blue), candidates (red = read, magenta = refused)."""
import sys, json, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '.'); sys.path.insert(0, '../..')
import pop2574 as PP
import reader_proto as W
from tools.omr.staged.stem_end_heads import is_head
S = '/private/tmp/claude-501/s/939606582134/scratchpad/'
def show(plate, pg, cx, cy, name, scale=8, half=3.5, held_drop=True):
    b = np.load(S + 'l2573/bin_%s_%d.npy' % (plate, pg)); ink = b == 0
    P = PP.plate(plate); sp = float(np.median([v for k, v in P.sp.items() if k.startswith('staff/%d/' % pg)]))
    reg = [cx - half * sp - 3 * sp, cy - half * sp - 6 * sp, cx + half * sp + 3 * sp, cy + half * sp + 6 * sp]
    pre = W.prepare(ink, sp, reg)
    held = [bb['box'] for bb in P.boxes if int(bb['subj'].split('/')[1]) == pg and is_head(bb['cls'])]
    if held_drop: held = [h for h in held if not (h[0] - 3 <= cx <= h[2] + 3 and h[1] - 3 <= cy <= h[3] + 3)]
    got = W.read_page(ink, sp, held=held, pre=pre)
    x0, y0, x1, y1 = int(cx - half * sp), int(cy - half * sp), int(cx + half * sp), int(cy + half * sp)
    rgb = np.stack([b[y0:y1, x0:x1]] * 3, -1).copy()
    ox, oy = pre['origin']; sm = pre['slits'][y0 - oy:y1 - oy, x0 - ox:x1 - ox]
    rgb[sm] = (0, 220, 255)
    im = Image.fromarray(rgb).resize(((x1 - x0) * scale, (y1 - y0) * scale), Image.NEAREST); d = ImageDraw.Draw(im)
    T = lambda q: [(q[0] - x0) * scale, (q[1] - y0) * scale, (q[2] - x0) * scale, (q[3] - y0) * scale]
    for st in pre['stems']: d.rectangle(T([st['x0'], st['yt'], st['x1'], st['yb']]), outline=(0, 170, 0), width=2)
    for h in held: d.rectangle(T(h), outline=(0, 0, 255), width=2)
    for c in got['heads'] + got['refused']:
        m = c['mid']; col = (255, 0, 0) if c['why'] is None else (255, 0, 255)
        d.ellipse([(m[0] - x0) * scale - 5, (m[1] - y0) * scale - 5, (m[0] - x0) * scale + 5, (m[1] - y0) * scale + 5], outline=col, width=3)
        if abs(m[0] - cx) < half * sp and abs(m[1] - cy) < half * sp: print(name, c['mid'], c['why'], c['slit_sp2'], c['dx_sp'], c['end'], c['near_sp'], c['far_sp'])
    im.save(S + 'l2574/look/dbg_' + name + '.png')
if __name__ == '__main__':
    pop = {r['where'] + ' ' + r['pitch']: r for r in PP.rows()[0]}
    for w in sys.argv[1:]:
        r = pop[w]; show(r['plate'], r['page'], r['cx'], r['cy'], w.replace(' ', '_'))
