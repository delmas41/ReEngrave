"""ROADMAP 2.616 fixture: for each page, every notehead the page head read holds whose centre stands inside the staff, a crop of the page ink round
it (3 sp up/down, 2 sp left/right) and its head row with lines / centre moved into the crop; plus the page's own result (measure_page on the whole
page) to replay. Real pixels; no record, no PDF."""
import sys, json, numpy as np
sys.path.insert(0, '.')
from meas import load
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aebee325bd21cc5ed')
from tools.omr.staged import page_sizes as SZ
OUT = '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aebee325bd21cc5ed/tools/omr/tests/fixtures/page_sizes_2_616/'
PAGES = {'fs_7': 'Litolff full-size printing, truth page, pdf page 7', 'br_4': 'Breitkopf, truth page, pdf page 4', 'pk_1': 'Litolff pocket printing (regression control only), pdf page 1'}
doc = dict(pages={}, made_by='make_fixture.py (lane 2.616 scratch)')
arrays = {}
for pp in sys.argv[1:]:
    d, ink = load(pp)
    rows = SZ.measure_page(ink, d['heads'])
    whole = SZ.summarize(rows)
    heads = []
    for i, (h, r) in enumerate(zip(d['heads'], rows)):
        if h.get('kind') not in SZ.KINDS or not h.get('lines') or r.get('why') in ('outside_staff', 'between_places'):
            continue
        sp = (h['lines'][4] - h['lines'][0]) / 4.0
        y0 = int(max(0, h['cy'] - 3.0 * sp)); y1 = int(min(ink.shape[0], h['cy'] + 3.0 * sp + 1))
        x0 = int(max(0, h['cx'] - 2.0 * sp)); x1 = int(min(ink.shape[1], h['cx'] + 2.0 * sp + 1))
        crop = ink[y0:y1, x0:x1]
        name = '%s_%d' % (pp, i)
        arrays[name] = np.packbits(crop, axis=1)
        hh = dict(name=name, key=h['key'], kind=h['kind'], cls=h.get('cls'), cx=h['cx'] - x0, cy=h['cy'] - y0, lines=[y - y0 for y in h['lines']],
                  thick_px=h.get('thick_px'), neighbour=bool(h.get('neighbour')), shape=list(crop.shape),
                  box=[b - o for b, o in zip(next(it['box'] for it in d['items'] if it['key'] == h['key']), (x0, y0, x0, y0))],
                  page_row={k: r.get(k) for k in ('ok', 'why', 'w_sp', 'h_sp', 'place')})
        heads.append(hh)
    doc['pages'][pp] = dict(note=PAGES.get(pp, pp), heads=heads,
                            summary={k: dict(n=whole[k]['n'], width=whole[k]['width_sp'] and whole[k]['width_sp']['median'],
                                             height=whole[k]['height_sp'] and whole[k]['height_sp']['median']) for k in SZ.KINDS})
    print(pp, len(heads), doc['pages'][pp]['summary'])
np.savez_compressed(OUT + 'crops.npz', **arrays)
json.dump(doc, open(OUT + 'controls.json', 'w'), default=float, separators=(',', ':'))
