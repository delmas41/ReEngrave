"""Read 2: replay the WIRED reader (`gather._head_places_from_ink`) on one cell from the ON record's own boxes, cell box and lines, on the micro
raster, and print what it read for each head: PLATES=litolff CELLS=2/1/9/2,... Run from the repo root."""
import json, os, sys, types
sys.path.insert(0, 'benchmarks/notehead-place-from-ink-2593-2026-12/micro'); sys.path.insert(0, '.')
import core
from tools.omr.staged import gather as G, head_place_ink as H2
S = os.environ.get('SCR', '/private/tmp/claude-501/s/939606582134/scratchpad/read2593r3')
plate = os.environ.get('PLATES', 'litolff')
r = json.load(open(f'{S}/on/{plate}.on.gathered.record.json'))['record']
obs = r['observations']
by = {}
for o in obs: by.setdefault(o['subject'], {})[o['quantity']] = o
for cell in os.environ['CELLS'].split(','):
    pg, sy, st, ms = map(int, cell.split('/'))
    cb = by[f'cell/{cell}']['cell_box']['value']; hs = by[f'cell/{cell}']['cell_staff_space']['detail']['half_step']
    L = by[f'staff/{pg}/{sy}/{st}']['staff_lines']['value']
    up = 2 * hs / ((L[4] - L[0]) / 4.0)
    c = types.SimpleNamespace(bbox_page_px=cb, upscale_factor=up, staff_line_ys_canonical=[(v - cb[1]) * up for v in L])
    dets = []; subs = []
    gi = 0
    while f'glyph/{cell}/{gi}' in by or gi < 200:
        q = by.get(f'glyph/{cell}/{gi}', {})
        if 'glyph_box' in q:
            n, x, y, w, h = q['glyph_box']['value']
            dets.append(types.SimpleNamespace(smufl_name=n, x_canonical=x, y_canonical=y, width_canonical=w, height_canonical=h, y_center=y + h / 2.0)); subs.append(f'glyph/{cell}/{gi}')
        gi += 1
        if gi > 400: break
    I = core.ink(plate, pg)
    top = c.staff_line_ys_canonical[0]
    import numpy as np
    m = np.zeros_like(I); RUNS = []
    for o in obs:
        if o['quantity'] == 'system_arc' and o['subject'].startswith(f'glyph/{pg}/'):
            for x, a, b in (o.get('detail') or {}).get('trace') or ():
                if 0 <= x < I.shape[1]: m[max(0, a):b + 1, x] = True; RUNS.append(b - a + 1)
    if RUNS and hasattr(H2, 'Claimed'): m = m.view(H2.Claimed); m.stroke = float(np.median(RUNS))
    got = G._head_places_from_ink(c, dets, I, top, hs, claimed=m if os.environ.get('CLAIMS', '1') == '1' else None)
    for k, v in got.items():
        print(subs[k], dets[k].smufl_name, 'box step %.2f' % ((dets[k].y_center - top) / hs), '->', v['step'], v['candidates'], v['why'], 'margin', v['margin'])
