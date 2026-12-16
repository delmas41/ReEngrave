"""600 dpi crops of the 24 sampled marks: every WRITTEN head/rest box green, the claimer box(es) orange, the turned-away mark red.
Read-only render of the PDF page (no gather, no OCR). usage: python3 -m ... run from the worktree root."""
import json, sys, os, collections
sys.path.insert(0, '.')
from tools.omr.preprocessing import render_page
from PIL import Image, ImageDraw
HERE = 'benchmarks/claims-outlive-or-overreach-2570-2026-12'
PDF = {'litolff': '/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf',
       'brahms': '/Users/seanjohnson/Desktop/ReEngrave/library/editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf'}
sample = json.load(open(HERE + '/out/sample.json'))
G = {p: json.load(open('%s/out/%s.json' % (HERE, p)))['gbox'] for p in PDF}
os.makedirs('out/print/2570', exist_ok=True)
cache = {}; tiles = []
order = sorted(range(len(sample)), key=lambda i: (sample[i]['plate'], int(sample[i]['key'].split('/')[1])))
for i in order:
    s = sample[i]; plate = s['plate']; g = G[plate]; pg = int(s['key'].split('/')[1])
    if (plate, pg) not in cache:
        cache.clear(); cache[(plate, pg)] = Image.fromarray(render_page(PDF[plate], pg, dpi=600).rgb).convert('RGB')
    im = cache[(plate, pg)].copy(); d = ImageDraw.Draw(im)
    b = g[s['key']][1]
    x0, y0, x1, y1 = int(b[0] - 230), int(b[1] - 180), int(b[2] + 230), int(b[3] + 180)
    for k, (cls, bb, fate) in g.items():
        if k.split('/')[1] != str(pg) or bb[2] < x0 or bb[0] > x1 or bb[3] < y0 or bb[1] > y1: continue
        if fate == 'written' and (cls.startswith('notehead') or cls.startswith('rest')): d.rectangle([bb[0]-1, bb[1]-1, bb[2]+1, bb[3]+1], outline=(0, 170, 0), width=2)
    for c in s['claimers']:
        if c in g: bb = g[c][1]; d.rectangle([bb[0]-2, bb[1]-2, bb[2]+2, bb[3]+2], outline=(255, 140, 0), width=3)
    d.rectangle([b[0]-3, b[1]-3, b[2]+3, b[3]+3], outline=(230, 0, 0), width=2)
    t = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * 2, (y1 - y0) * 2), Image.LANCZOS)
    lab = '#%d %s p%d %s | %s %s' % (i + 1, plate, pg, s['key'].split('/', 2)[2], s['kind'], s['K'] + '/' + s['sub'])
    ImageDraw.Draw(t).rectangle([0, 0, t.width, 22], fill=(255, 255, 255)); ImageDraw.Draw(t).text((4, 4), lab, fill=(0, 0, 255))
    tiles.append((i + 1, t))
    t.save('out/print/2570/crop%02d.png' % (i + 1))
# contact sheets of 4
for j in range(0, len(tiles), 4):
    ts = [t for _, t in tiles[j:j+4]]
    W = max(t.width for t in ts); H = max(t.height for t in ts)
    sh = Image.new('RGB', (2 * (W + 8), 2 * (H + 8)), 'white')
    for q, t in enumerate(ts): sh.paste(t, ((q % 2) * (W + 8), (q // 2) * (H + 8)))
    sh.save('out/print/2570/sheet%d.png' % (j // 4 + 1))
print(len(tiles), [n for n, _ in tiles])
