"""2.568 step 1 sheet: twelve notes of the largest pair in (a) -- the stem's own stroke count settled the beams, the page beam band
reader could not tell -- from the PRINT at 600 dpi, one staff, the whole bar (its cell), the staff's own clef and key pasted at the left;
the reader's real boxes drawn as 2.563 round 2 drew them (green written, orange a detector box refused or dropped, blue a rescue
reader's box not written) and one red tick above the staff over the note. KEY.txt beside it.
    python3 sheet.py OUTDIR"""
import collections, json, os, pickle, random, sys
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-abf34729547cde430')
from tools.omr.preprocessing import render_page
from lib import S, D
from classify import truth_of
LIB = '/Users/seanjohnson/Desktop/ReEngrave/library'
SL = {'litolff': S + '/2564/lit/slices', 'brahms': S + '/bf/slices'}
FONT = ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc', 64)
GREEN, ORANGE, BLUE, RED = (0, 150, 0), (235, 120, 0), (31, 111, 235), (210, 0, 0)
RESCUE = {'yolo_rescue_stem_head', 'yolo_rescue_lowconf'}
SEED = 2568

def page_geo(plate, pg):
    geo = {'lines': {}, 'sp': {}, 'ext': {}, 'cell': {}, 'box': {}, 'reader': {}, 'cls': {}, 'cat': {}, 'pdf': None}
    for line in open('%s/doc.observations.jsonl' % SL[plate]):
        if '"document_identity"' in line:
            geo['pdf'] = os.path.join(LIB, json.loads(line)['detail']['edition_path'])
    for line in open('%s/p%d.observations.jsonl' % (SL[plate], pg)):
        if not any(q in line for q in ('"staff_lines"', '"staff_spacing"', '"staff_extent"', '"cell_box"', '"glyph_box"')):
            continue
        o = json.loads(line); q = o['quantity']; s = o['subject']
        if q == 'staff_lines': geo['lines'][s] = [float(v) for v in o['value']]
        elif q == 'staff_spacing': geo['sp'][s] = float(o['value'])
        elif q == 'staff_extent': geo['ext'][s] = [float(v) for v in o['value']]
        elif q == 'cell_box': geo['cell'][s] = [float(v) for v in o['value']]
        elif q == 'glyph_box':
            bb = (o.get('detail') or {}).get('bbox_page_px')
            if bb:
                geo['box'][s] = [float(v) for v in bb]; geo['reader'][s] = o.get('reader')
                geo['cls'][s] = o['value'][0] if isinstance(o['value'], list) else o['value']
                geo['cat'][s] = (o.get('detail') or {}).get('category')
    return geo

def tile(plate, g, label, geo, im):
    p = g.split('/'); staff = 'staff/%s/%s/%s' % tuple(p[1:4]); cell = 'cell/%s/%s/%s/%s' % tuple(p[1:5])
    u = geo['sp'].get(staff, 20.0); L = geo['lines'][staff]; cb = geo['cell'][cell]; nb = geo['box'][g]
    F = D[plate]['fates']
    bars = []
    for s, b in geo['box'].items():
        if '/'.join(s.split('/')[:5]) != 'glyph/' + '/'.join(p[1:5]): continue
        if geo['cat'].get(s) not in ('notehead', 'rest') and geo['reader'].get(s) not in RESCUE: continue
        f = F.get(s)
        if f == 'owned_by_another_staff': continue
        if f in ('written', 'written_relocated'): col, why = GREEN, 'written'
        elif geo['reader'].get(s) in RESCUE: col, why = BLUE, 'rescue reader %s, not written' % geo['reader'][s]
        else: col, why = ORANGE, f or 'not written'
        bars.append((s, b, col, why))
    x0, x1 = cb[0] - 1.0 * u, cb[2] + 1.0 * u
    tick_y1 = min(L[0], min(b[1] for _, b, _, _ in bars)) - 0.5 * u; tick_y0 = tick_y1 - 1.2 * u
    y0 = min(L[0] - 4 * u, tick_y0 - 0.5 * u)
    y1 = max(L[-1] + 4 * u, max(b[3] for _, b, _, _ in bars) + 0.5 * u)
    ex = geo['ext'].get(staff)
    pieces = []
    kend = ex[0] + 8 * u if ex else None
    if ex and x0 > kend + u:
        pieces.append(im.crop((int(ex[0] - 1.0 * u), int(y0), int(kend), int(y1))))
    elif ex:
        x0 = min(x0, ex[0] - 1.0 * u)
    main = im.crop((int(x0), int(y0), int(x1), int(y1))).copy()
    d = ImageDraw.Draw(main); lw = max(1, int(round(0.09 * u)))
    for _s, b, col, _w in sorted(bars, key=lambda t: {GREEN: 0, BLUE: 1, ORANGE: 2}[t[2]]):
        d.rectangle([b[0] - x0, b[1] - y0, b[2] - x0, b[3] - y0], outline=col, width=lw)
    tx = (nb[0] + nb[2]) / 2
    d.rectangle([tx - x0 - lw, tick_y0 - y0, tx - x0 + lw, tick_y1 - y0], fill=RED)
    pieces.append(main)
    sep = int(0.6 * u)
    W = sum(q.width for q in pieces) + sep * (len(pieces) - 1); H = max(q.height for q in pieces)
    body = Image.new('RGB', (W, H), 'white'); x = 0
    for q in pieces: body.paste(q, (x, 0)); x += q.width + sep
    sc = 28.0 / u
    body = body.resize((max(1, int(body.width * sc)), max(1, int(body.height * sc))), Image.LANCZOS)
    T = Image.new('RGB', (body.width, body.height + 80), 'white'); T.paste(body, (0, 80))
    ImageDraw.Draw(T).text((6, 2), label, fill=(0, 0, 0), font=FONT)
    return T, bars

def main(out):
    os.makedirs(out, exist_ok=True)
    C = pickle.load(open(S + '/l2568/work/classified.pkl', 'rb'))
    pop = sorted([(plate, g, fx) for plate, g, fate, k, name, fx in C['lost'] if name.startswith("stem's own stroke count settled")],
                 key=lambda r: (r[0], r[1]))
    rng = random.Random(SEED)
    pick = sorted(rng.sample(pop, 12), key=lambda r: (r[0], int(r[1].split('/')[1])))
    tiles, key = [], ['ROADMAP 2.568 step 1 sheet: the largest pair in (a) -- the stem\'s own stroke count settled the beams on the note, the page beam band reader',
                      'could not tell (open) and the note\'s length was left open; %d such notes in the two night records, a seeded %d (seed %d).' % (len(pop), 12, SEED),
                      'Print at 600 dpi, one staff, the whole bar (the cell), the staff\'s opening clef and key pasted at the left. Colours: green = the reader\'s box',
                      'the file wrote; orange = a detector box refused or dropped; blue = a rescue reader\'s box not written; red tick above the staff = the note.',
                      'Nothing else of ours is drawn. FOR THE MANAGER ONLY (never drawn):', '']
    geo_c, img_c = {}, {}
    for i, (plate, g, fx) in enumerate(pick):
        pg = int(g.split('/')[1])
        if (plate, pg) not in geo_c:
            geo_c[(plate, pg)] = page_geo(plate, pg)
            img_c.clear(); img_c[(plate, pg)] = Image.fromarray(render_page(geo_c[(plate, pg)]['pdf'], pg, dpi=600).rgb).convert('RGB')
        T, bars = tile(plate, g, str(i + 1), geo_c[(plate, pg)], img_c[(plate, pg)])
        T.save(os.path.join(out, 'tile_%02d.png' % (i + 1)))
        tiles.append(T)
        f = fx['final']; t = truth_of(plate, g)
        st = [(s['was'][0], (s['pb'].get('certain'), s['pb'].get('possible')), s['pb'].get('why'), s['side']) for s in fx['stems']]
        key.append('%-3d %s p%d %s  candidates %s  | stems: own count, page band (certain, possible), why, side: %s%s' % (
            i + 1, plate, pg, g, '/'.join(str(c['value']['beats']) for c in f['candidates']), st,
            ('  | Sean bar truth %s quarters' % t['q']) if t else ''))
    cols = 3; cw = min(1100, max(t.width for t in tiles))
    tiles = [t if t.width <= cw else t.resize((cw, int(t.height * cw / t.width)), Image.LANCZOS) for t in tiles]
    rows_h = [max(t.height for t in tiles[i:i + cols]) for i in range(0, len(tiles), cols)]
    SH = Image.new('RGB', (cols * (cw + 24) + 24, sum(rows_h) + 24 * (len(rows_h) + 1)), 'white'); y = 24
    for ri, i in enumerate(range(0, len(tiles), cols)):
        for j, t in enumerate(tiles[i:i + cols]):
            SH.paste(t, (24 + j * (cw + 24), y))
            ImageDraw.Draw(SH).rectangle([24 + j * (cw + 24) - 2, y - 2, 24 + j * (cw + 24) + t.width + 1, y + t.height + 1], outline=(180, 180, 180), width=2)
        y += rows_h[ri] + 24
    SH.save(os.path.join(out, 'sheet_2568_page_band_open.png'))
    open(os.path.join(out, 'KEY.txt'), 'w').write('\n'.join(key) + '\n')
    print('\n'.join(key))

if __name__ == '__main__':
    main(sys.argv[1])
