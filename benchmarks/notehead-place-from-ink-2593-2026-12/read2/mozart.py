"""Round 4, the third publisher: replay the WIRED reader (`gather._head_places_from_ink`, with the arcs' traced runs set aside) on Mozart 40
(Baerenreiter 1957, ROADMAP 2.525's whole-movement record, gathered flag OFF), pages PAGES (default 0,1), on the pipeline's own page binary.
No truth exists for this plate: it prints, per in-staff head, what the ink read against what the record holds (the box centre), and writes a
contact sheet of every disagreement and every head the ink left unread or blue, for a look on pixels. Untuned: no cut-off was set on Mozart.
Run from the repo root: python3 benchmarks/.../read2/mozart.py OUTDIR"""
import json, os, sys, types, collections
import numpy as np
sys.path.insert(0, '.')
from tools.omr.staged import gather as G, pipeline as P, head_place_ink as H2
from tools.omr.staged import lane_report as LR
REC = 'library/_shared-records/mozart40-barenreiter-mvt1-whole-20261214-third.record.json'
PDF = 'editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf'
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
PAGES = [int(v) for v in os.environ.get('PAGES', '0,1').split(',')]
want = tuple(f'/{p}/' for p in PAGES)
obs = json.load(open(REC))['record']['observations']
by = {}
for o in obs:
    s = o['subject']
    if any(s.startswith(k + w) for k in ('cell', 'glyph', 'staff') for w in want) or o['quantity'] == 'system_arc':
        by.setdefault(s, {})[o['quantity']] = o
arcs = [o for o in obs if o['quantity'] == 'system_arc']
del obs
C = collections.Counter(); look = []; rows = []; SIZES = collections.defaultdict(list)
sys.path.insert(0, 'benchmarks/notehead-place-from-ink-2593-2026-12/micro'); import pagesize
for pg in PAGES:
    x = list(P.prepare_pages(str(LR.LIB / PDF), [pg], dpi=600))[0]
    pws = x[0] if isinstance(x, tuple) else x
    I = pws.page.binary == 0
    m = np.zeros_like(I); RUNS = []
    for o in arcs:
        if o['subject'].startswith(f'glyph/{pg}/'):
            for xx, a, b in (o.get('detail') or {}).get('trace') or ():
                if 0 <= xx < I.shape[1]: m[max(0, a):b + 1, xx] = True; RUNS.append(b - a + 1)
    if RUNS and hasattr(H2, 'Claimed'): m = m.view(H2.Claimed); m.stroke = float(np.median(RUNS))
    cells = sorted({s[5:] for s in by if s.startswith(f'cell/{pg}/')}, key=lambda t: tuple(map(int, t.split('/'))))
    for cell in cells:
        q = by[f'cell/{cell}']
        if 'cell_box' not in q or 'cell_staff_space' not in q: continue
        cb = q['cell_box']['value']; hs = q['cell_staff_space']['detail']['half_step']
        _, sy, st, _ = map(int, cell.split('/'))
        L = (by.get(f'staff/{pg}/{sy}/{st}') or {}).get('staff_lines', {}).get('value')
        if not L: continue
        up = 2 * hs / ((L[4] - L[0]) / 4.0)
        c = types.SimpleNamespace(bbox_page_px=cb, upscale_factor=up, staff_line_ys_canonical=[(v - cb[1]) * up for v in L])
        dets = []; subs = []
        for gi in range(400):
            g = by.get(f'glyph/{cell}/{gi}', {})
            if 'glyph_box' in g:
                n, bx, byy, w, h = g['glyph_box']['value']
                dets.append(types.SimpleNamespace(smufl_name=n, x_canonical=bx, y_canonical=byy, width_canonical=w, height_canonical=h, y_center=byy + h / 2.0)); subs.append(f'glyph/{cell}/{gi}')
        top = c.staff_line_ys_canonical[0]
        got = G._head_places_from_ink(c, dets, I, top, hs, claimed=m)
        for k, v in got.items():
            d = dets[k]; bs = (d.y_center - top) / hs
            if not (-1.5 < bs < 9.5): continue
            rec = (by.get(subs[k]) or {}).get('notehead_staff_position')
            rv = rec['value'] if rec else None
            hollow = 'Half' in d.smufl_name or 'Whole' in d.smufl_name or 'Double' in d.smufl_name
            kind = 'hollow' if hollow else 'black'
            if v['step'] is not None:
                fate = 'same' if rv is not None and int(round(rv)) == v['step'] else 'differs'
            elif v.get('candidates'):
                fate = 'blue'
            else:
                fate = 'unread'
            C[(kind, fate)] += 1
            row = dict(subj=subs[k], kind=kind, fate=fate, record=rv, ink=v['step'], cands=v.get('candidates'), why=v['why'],
                       box=[cb[0] + d.x_canonical / up, cb[1] + d.y_canonical / up, cb[0] + (d.x_canonical + d.width_canonical) / up,
                            cb[1] + (d.y_canonical + d.height_canonical) / up], sp=2 * hs / up, page=pg)
            rows.append(row)
            if fate == 'same' and v['why'] == 'one reading fits' and sum(1 for kk, vv in got.items() if abs(dets[kk].x_canonical - d.x_canonical) < 0.5 * d.width_canonical) == 1:
                Lp = [cb[1] + yy / up for yy in c.staff_line_ys_canonical]
                mm = pagesize.measure(I, row['box'], Lp, row['sp'], v['step'])
                if mm: SIZES[kind].append(mm)
            if fate != 'same': look.append((row, I))
for k in sorted(C): print(k, C[k])
import statistics as _st
for k, v in sorted(SIZES.items()):
    print('SIZE', k, len(v), 'height %.2f width %.2f line %.3f sp' % (_st.median(x[0] for x in v), _st.median(x[1] for x in v), _st.median(x[2] for x in v if x[2])))
json.dump({'counts': {f'{a} {b}': n for (a, b), n in C.items()}, 'rows': [r for r in rows if r['fate'] != 'same']}, open(f'{OUT}/mozart_r4.json', 'w'), indent=0)
from PIL import Image, ImageDraw
tiles = []
for r, I in look[:120]:
    x0, y0, x1, y1 = [int(v) for v in r['box']]; m_ = int(2.5 * r['sp'])
    ya, yb, xa, xb = max(0, y0 - m_), y1 + m_, max(0, x0 - m_), x1 + m_
    im = Image.fromarray(np.where(I[ya:yb, xa:xb], 0, 255).astype(np.uint8)).convert('RGB')
    ImageDraw.Draw(im).rectangle([x0 - xa, y0 - ya, x1 - xa, y1 - ya], outline=(255, 0, 0))
    im = im.resize((120, int(120 * im.height / max(1, im.width))))
    lab = Image.new('RGB', (120, 14), 'white'); ImageDraw.Draw(lab).text((1, 1), f"{len(tiles)} {r['fate'][:4]} {r['record'] if r['record'] is None else int(round(r['record']))}>{r['ink'] if r['ink'] is not None else r['cands']}", fill=(0, 0, 0))
    t = Image.new('RGB', (120, im.height + 14), 'white'); t.paste(lab, (0, 0)); t.paste(im, (0, 14)); tiles.append(t)
if tiles:
    cols = 10; H = max(t.height for t in tiles); sheet = Image.new('RGB', (cols * 124, ((len(tiles) + cols - 1) // cols) * (H + 4)), 'white')
    for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * 124, (i // cols) * (H + 4)))
    sheet.save(f'{OUT}/mozart_r4_sheet.png')
for i, (r, _) in enumerate(look[:120]): print(i, r['subj'], r['kind'], r['fate'], r['record'], r['ink'], r['cands'], r['why'][:60])
