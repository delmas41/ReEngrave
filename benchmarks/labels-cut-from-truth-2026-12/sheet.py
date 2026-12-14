"""2.510 review sheets: one staff per tile, the cut box drawn thin at exact size (red, 1 px outside the box at 4x), nothing else of
ours drawn.  A tile spans the staff (plus any ledger room the head needs) and 5 sp either side of the head.
    python3 sheet.py ROWS_PKL OUT_DIR [--seed 2510] [--debug WHY]
"""
import sys, pickle, random, pathlib, collections
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import cut_truth as CT

Z = 4


def tile(rgb, r, box, label):
    sp = r['spl']; LL = r['LL']
    cx = (box[0] + box[2]) / 2.0
    y0 = int(min(LL[0] - 1.5 * sp, box[1] - 1.0 * sp)); y1 = int(max(LL[4] + 1.5 * sp, box[3] + 1.0 * sp))
    x0 = int(cx - 5 * sp); x1 = int(cx + 5 * sp)
    H, W = rgb.shape[:2]
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    im = Image.fromarray(rgb[y0:y1, x0:x1]).resize(((x1 - x0) * Z, (y1 - y0) * Z), Image.NEAREST)
    d = ImageDraw.Draw(im)
    bx0, by0, bx1, by1 = [(v - o) * Z for v, o in zip(box, (x0, y0, x0, y0))]
    d.rectangle([bx0 - 1, by0 - 1, bx1, by1], outline=(220, 0, 0), width=1)
    return im, label


def compose(tiles, path, cols=4):
    w = max(t[0].width for t in tiles); h = max(t[0].height for t in tiles) + 16
    rows = (len(tiles) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (w + 8), rows * (h + 8)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for i, (im, lab) in enumerate(tiles):
        X = (i % cols) * (w + 8); Y = (i // cols) * (h + 8)
        sheet.paste(im, (X, Y + 16))
        d.text((X + 2, Y + 2), lab, fill=(0, 0, 0))
    sheet.save(path)


def seeded(rows, seed=2510):
    """the seeded 60: 20 stacked hollow uppers, 10 stacked lowers, 10 single hollow, 10 black, 10 beamed -- drawn from CUT heads"""
    want = [('stack-upper-hollow', 20), ('stack-lower-hollow', 10), ('single-hollow', 10), ('black', 10), ('beamed-black', 10)]
    rnd = random.Random(seed)
    out = []
    for cat, n in want:
        pool = [r for r in rows if r['cat'] == cat and r['ok']]
        pool.sort(key=lambda r: (r['plate'], r['page'], r['key'], r['h']['t'], r['h']['name']))
        out += [(cat, r) for r in rnd.sample(pool, min(n, len(pool)))]
    return out


if __name__ == '__main__':
    rows = pickle.load(open(sys.argv[1], 'rb')); OUT = pathlib.Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
    for r in rows:
        r['cat'] = CT.category(r); r['ok'] = bool(r.get('cut') and r['cut'].get('ok') and not r['why'])
    rgbs = {}

    def rgb(r):
        k = (r['plate'], r['page'])
        if k not in rgbs:
            rgbs[k] = CT.raster(*k)[1]
        return rgbs[k]
    if '--debug' in sys.argv:
        why = sys.argv[sys.argv.index('--debug') + 1]
        pool = [r for r in rows if r['why'] == why and r.get('cut') and r['cut'].get('box')]
        random.Random(1).shuffle(pool)
        tl = [tile(rgb(r), r, r['cut']['box'], '%s p%d %s b%s %s %s %s' % (r['plate'][:3], r['page'], r['staff_name'][:8], r['bar'], r['h']['name'],
              r['cat'][:12], r['cut'].get('fused', ''))) for r in pool[:20]]
        compose(tl, OUT / ('debug_%s.png' % why))
        sys.exit()
    sam = seeded(rows)
    lines = []
    for si in range(3):
        part = sam[si * 20:(si + 1) * 20]
        tl = []
        for j, (cat, r) in enumerate(part):
            n = si * 20 + j + 1
            tl.append(tile(rgb(r), r, r['cut']['box'], '%d' % n))
            lines.append('%d\t%s\t%s\tp%d\t%s\tbar %s\tbeat %g\t%s\t%s' % (n, cat, r['plate'], r['page'], r['staff_name'], r['bar'], r['h']['t'],
                         r['h']['name'], r['cut'].get('fused', '')))
        compose(tl, OUT / ('seeded60_sheet%d.png' % (si + 1)))
    (OUT / 'seeded60_key.tsv').write_text('n\tcategory\tplate\tpage\tstaff\tbar\tbeat\tpitch\tfused\n' + '\n'.join(lines) + '\n')
