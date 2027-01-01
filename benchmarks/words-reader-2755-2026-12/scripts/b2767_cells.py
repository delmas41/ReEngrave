"""usage: cells.py NAME...  Re-cut the saved record's pages (no detector, no read) and measure every accidental-family row's strokes again.
Saves, per row, the stroke map's strokes (+masks), the box, blocked strokes: everything read_type's experiments need."""
import sys, os, json, pickle, copy, types
sys.path.insert(0, os.getcwd())
os.environ['OMR_SURYA_KEEP_ALIVE'] = '0'
from tools.omr.staged import pipeline, gather as G, stroke_map as SM, record as R
W = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-0101/l2767/'
A = '/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/landing/'
ED = '/Users/seanjohnson/Desktop/ReEngrave/library/editions'
SL = {'bra01': [1], 'bra35': [4, 5], 'bra78': [8], 'bra1314': [14], 'bra1819': [19], 'bra2425': [25], 'lit03': [1, 2, 3], 'lit45': [5], 'lit69': [7, 8, 9]}


class Det(types.SimpleNamespace):
    pass


def det_of(r):
    v, d = r['value'], r.get('detail') or {}
    riv = [(x['class'], x['conf']) for x in ((d.get('one_ink') or {}).get('rivals') or [])]
    return Det(smufl_name=v[0], category=d.get('category'), x_canonical=v[1], y_canonical=v[2], width_canonical=v[3], height_canonical=v[4],
               one_ink_rivals=riv, one_ink_absorbed_by=d.get('one_ink_absorbed_by'), confidence=0.5, source=d.get('source'), detail=d)


for n in sys.argv[1:]:
    rec = json.load(open(A + n + '.unset.rec.json'))['record']
    PDF = ED + ('/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf' if n.startswith('bra') else '/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf')
    dets = {}
    for r in rec['observations']:
        if r['quantity'] == 'glyph_box':
            _, p, s, st, c, gi = r['subject'].split('/')
            dets.setdefault('cell/%s/%s/%s/%s' % (p, s, st, c), {})[int(gi)] = det_of(r)
    dets = {k: [v[i] for i in sorted(v)] for k, v in dets.items()}
    rows = [r for r in rec['observations'] if r['quantity'] == 'accidental_staff_position' and (r.get('detail') or {}).get('family') and int(r['subject'].split('/')[1]) in SL[n]]
    out = []
    for p in SL[n]:
        pws, cells = pipeline.prepare_pages(PDF, [p])[0]
        local = G._system_local(pws.staves)
        by = {(c.page_index, local[c.staff_index][0], local[c.staff_index][1], c.measure_index): c for c in cells}
        cache = {}
        for r in rows:
            _, pp, s, st, ci, gi = r['subject'].split('/')
            if int(pp) != p:
                continue
            key = (p, int(s), int(st), int(ci))
            c = by[key]
            sub = R.cell(*key)
            dl = dets.get(sub.to_key(), [])
            grid = G._cell_grid(c)
            sp = grid[1] * 2.0
            if key not in cache:
                cache[key] = SM.map_strokes(c.image_no_staff, sp, list(c.staff_line_ys_canonical or []), c.binary,
                                            keep_whole=G._split_keep_whole(dets, sub), touch_boxes=G._split_touch_boxes(dets, sub))
            res = cache[key]
            d = dl[int(gi)] if int(gi) < len(dl) and dl[int(gi)].smufl_name == r['detail']['detector_class'] else None
            if d is None or res is None:
                out.append({'subject': r['subject'], 'stored': r['detail']['family'], 'row': r['detail'], 'miss': 'no_det'})
                continue
            blocked = set()
            for h in dl:
                if h.category == 'notehead' and not G._POH_found(h):
                    for i, sh in SM.strokes_in_box(res, (h.x_canonical, h.y_canonical, h.x_canonical + h.width_canonical, h.y_canonical + h.height_canonical)):
                        if sh >= SM.COVER_SHARE_MIN:
                            blocked.add(i)
            box = (float(d.x_canonical), float(d.y_canonical), float(d.x_canonical + d.width_canonical), float(d.y_canonical + d.height_canonical))
            rivals = [x[0] for x in d.one_ink_rivals]
            fam = G._family_row_on(res, d.smufl_name, box, blocked, rivals, sp)
            x0, y0, x1, y1 = [int(v) for v in fam['box']]
            pad = int(sp)
            ox, oy = max(0, x0 - pad), max(0, y0 - pad)
            out.append({'subject': r['subject'], 'plate': n, 'stored': r['detail']['family'], 'row': r['detail'], 'cls': d.smufl_name, 'box': box, 'blocked': sorted(blocked),
                        'rivals': rivals, 'sp': sp, 'res': res, 'fam': fam, 'crop': c.image_no_staff[oy:y1 + pad, ox:x1 + pad].copy(), 'raw': c.binary[oy:y1 + pad, ox:x1 + pad].copy() if c.binary is not None else None,
                        'origin': (ox, oy), 'page_box': r['detail'].get('bbox_page_px'), 'lines': list(c.staff_line_ys_canonical or [])})
    same = sum(1 for o in out if 'fam' in o and (o['fam']['type'], o['fam']['why']) == (o['stored']['type'], o['stored']['why']))
    print(n, 'rows', len(out), 'same type+why', same, 'no det', sum(1 for o in out if o.get('miss')), flush=True)
    pickle.dump(out, open(W + n + '.cells.pkl', 'wb'))
