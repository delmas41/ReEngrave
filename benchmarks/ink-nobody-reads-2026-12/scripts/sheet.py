"""2.524 crop sheets. Tile: the region the census searched; BLUE = reader objects of the item's kind found there (any status),
RED = unclaimed ink components >= the floor. Numbered large. Usage: sheet.py KIND[,KIND] OUT.png [cat,cat] [--max N]"""
import pickle, sys, os, numpy as np, random
PO = os.environ.get('PRINT_ONLY') == '1'
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/private/tmp/claude-501/s/939606582134/scratchpad/2524')
from idx import index
from classify import residual, UNIT, overl
SCR = '/private/tmp/claude-501/s/939606582134/scratchpad/'
F = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 30); f2 = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 15)
_P = {}
def page(pl, pg):
    if (pl, pg) not in _P: _P[(pl, pg)] = Image.fromarray(np.load(SCR + 'rgb_%s_%d.npy' % (pl, pg))).convert('RGB')
    return _P[(pl, pg)]
KINDMATCH = {'hairpin': lambda o: o['src'] in ('hairpin_reader', 'abstain:wedge_box') or 'Hairpin' in o['kind'],
             'dynamic letter': lambda o: o['src'] == 'detector' and o['cat'] == 'dynamic',
             'word': lambda o: o['src'] in ('word_reader', 'abstain:direction_word'),
             'slur': lambda o: o['src'] in ('page_arcs',) or (o['src'] == 'detector' and o['kind'] in ('slur', 'tie')),
             'tie': lambda o: o['src'] in ('page_arcs',) or (o['src'] == 'detector' and o['kind'] in ('slur', 'tie')),
             'head': lambda o: o['src'] == 'detector' and o['cat'] == 'notehead',
             'head (grace)': lambda o: o['src'] == 'detector' and o['cat'] == 'notehead',
             'rest': lambda o: o['src'] == 'detector' and o['cat'] == 'rest',
             'articulation': lambda o: o['src'] == 'detector' and o['cat'] == 'ornament' and o['kind'] != 'arpeggiato',
             'tremolo slash': lambda o: o['src'] == 'detector' and o['kind'] == 'arpeggiato'}
def tile(r, n, W=560):
    I = index(r['plate'], r['page']); u = UNIT[r['plate']]; R = r['R']
    x0, y0, x1, y1 = R[0] - 2 * u, R[1] - u, R[2] + 2 * u, R[3] + u
    if x1 - x0 < 14 * u: c = (x0 + x1) / 2; x0, x1 = c - 7 * u, c + 7 * u
    if x1 - x0 > 40 * u: x1 = x0 + 40 * u
    im = page(r['plate'], r['page']).crop((int(x0), int(y0), int(x1), int(y1))).copy(); d = ImageDraw.Draw(im)
    km = KINDMATCH.get(r['kind'], lambda o: False)
    for o in ([] if PO else I['objs']):
        if km(o) and isinstance(o['box'], (list, tuple)) and overl(o['box'], (x0, y0, x1, y1)):
            b = [float(v) for v in o['box'][:4]]
            d.rectangle([b[0] - x0 - 2, b[1] - y0 - 2, b[2] - x0 + 2, b[3] - y0 + 2], outline=(30, 90, 255), width=2)
    for c in ([] if PO else residual(r['plate'], r['page'], (x0, y0, x1, y1))):
        b = c['box']; d.rectangle([b[0] - x0 - 1, b[1] - y0 - 1, b[2] - x0 + 1, b[3] - y0 + 1], outline=(230, 0, 0), width=2)
    s = W / im.width; im = im.resize((W, max(1, int(im.height * s))))
    T = Image.new('RGB', (W, im.height + 58), 'white'); T.paste(im, (0, 58)); d = ImageDraw.Draw(T)
    d.text((4, 0), str(n), fill=(0, 120, 0), font=F)
    d.text((60, 2), '%s p%d %s | %s' % (r['plate'][:3], r['page'], r['where'], r['sub'])[:70], fill=(0, 0, 0), font=f2)
    if not PO: d.text((60, 20), 'truth %s  got %s' % (str(r['truth'])[:25], str(r['got'])[:25]), fill=(0, 0, 0), font=f2)
    if not PO: d.text((60, 38), '[%s] %s' % (r['cat'], r['why'][:60]), fill=(150, 0, 0), font=f2)
    return T
def sheet(rows, out, title):
    T = [tile(r, i + 1) for i, r in enumerate(rows)]
    if not T: return
    cols = 4; h = [max(t.height for t in T[i:i + cols]) for i in range(0, len(T), cols)]
    S = Image.new('RGB', (cols * 566, sum(h) + 6 * len(h) + 40), 'white'); ImageDraw.Draw(S).text((6, 6), title, fill=(0, 0, 0), font=f2)
    y = 40
    for ri, i in enumerate(range(0, len(T), cols)):
        for j, t in enumerate(T[i:i + cols]): S.paste(t, (j * 566, y))
        y += h[ri] + 6
    S.save(out); print(out, len(T))
if __name__ == '__main__':
    rows = pickle.load(open(SCR + '2524/fl_final.pkl', 'rb'))
    kinds = sys.argv[1].split(','); out = sys.argv[2]; cats = sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] != '-' else None
    sel = [r for r in rows if r['kind'] in kinds and r['R'] and (cats is None or r['cat'] in cats) and not (str(r['truth']) in ('none', '') )]
    sheet(sel, out, 'kinds %s  cats %s   BLUE = a reader object of this kind (any status); RED = unclaimed ink >= floor' % (kinds, cats))
    pickle.dump([(i + 1, r['plate'], r['where'], r['sub']) for i, r in enumerate(sel)], open(out + '.key.pkl', 'wb'))
