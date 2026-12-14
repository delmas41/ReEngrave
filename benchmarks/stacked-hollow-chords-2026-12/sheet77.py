import truth77 as T, truth as TR, finder as F
from PIL import Image, ImageDraw
OUT = '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a14e3dc20ec4e8b19/out/print/2497/truth77_wrong.png'
S = 2; tiles = []
for page in (2, 3):
    rgb = F.rgb_page('lit', page)
    for (b, c, rank) in T.chords_of(page):
        row = [r for r in T.rows if r['page'] == page and r['bar'] == b['bar'] and r['instrument'] == b['name'] and r['printed'] == ' '.join(c['pitches']) and r['system'] == b['system']][0]
        if row['result_off'] != 'WRONG': continue
        st = T.staff_for(page, b); sp = (st['line_ys'][4] - st['line_ys'][0]) / 4
        tp = [T.tparse(p) for p in c['pitches']]
        cl, clef, cov, hy, allb = T.boxing('off', page, b, st, tp, rank)
        top = int(st['line_ys'][0] - 4 * sp); bot = int(st['line_ys'][4] + 4 * sp)
        if allb: cx = int(sum((v['box'][0] + v['box'][2]) / 2 for v in allb) / len(allb))
        else: cx = int((b['box'][0] + b['box'][2]) / 2)
        x0 = max(int(st['x_start'] + 7 * sp), cx - int(4 * sp)); x1 = cx + int(4 * sp)
        a = Image.fromarray(rgb[top:bot, int(st['x_start']):int(st['x_start'] + 7 * sp)]).convert('RGB'); bd = Image.fromarray(rgb[top:bot, x0:x1]).convert('RGB')
        t = Image.new('RGB', (a.width + bd.width + 4, a.height), 'white'); t.paste(a, (0, 0)); t.paste(bd, (a.width + 4, 0)); t = t.resize((t.width * S, t.height * S), Image.LANCZOS)
        d = ImageDraw.Draw(t); ox = a.width + 4
        for v in allb:
            col = (0, 120, 255) if T.refusal(v) else (220, 0, 0)
            bb = v['box']; d.rectangle(((ox + bb[0] - x0) * S, (bb[1] - top) * S, (ox + bb[2] - x0) * S, (bb[3] - top) * S), outline=col, width=1)
        d.rectangle((0, 0, t.width, 14), fill='white')
        d.text((2, 1), 'p%d %s b%s  truth %s  written %s  [%s, %s]' % (page, b['name'][:6], b['bar'], row['printed'], row['written_off'], row['wrong_kind_off'], row['boxing_off']), fill=(0, 0, 0)); tiles.append(t)
W = max(t.width for t in tiles); cols = 3; rows_ = (len(tiles) + cols - 1) // cols
H = [max(t.height for t in tiles[i * cols:(i + 1) * cols]) + 4 for i in range(rows_)]
sh = Image.new('RGB', (cols * (W + 6), sum(H)), 'white'); y = 0
for i in range(rows_):
    for j, t in enumerate(tiles[i * cols:(i + 1) * cols]): sh.paste(t, (j * (W + 6), y))
    y += H[i]
sh.save(OUT); print(len(tiles), sh.size)
