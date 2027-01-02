"""Re-file, on a saved record, the accidental rows whose GATHER reading the 2.767 switch changes -- the pipeline's own functions doing the reading and the filing."""
import os, json, types
from tools.omr.staged import pipeline, gather as G, stroke_map as SM, record as R, accidental_family as AF, sign_before_note_ink as _x
from tools.omr.staged.record import Q


class Det(types.SimpleNamespace):
    pass


def det_of(r):
    v, d = r['value'], r.get('detail') or {}
    riv = [(x['class'], x['conf']) for x in ((d.get('one_ink') or {}).get('rivals') or [])]
    return Det(smufl_name=v[0], category=d.get('category'), x_canonical=v[1], y_canonical=v[2], width_canonical=v[3], height_canonical=v[4],
               one_ink_rivals=riv, one_ink_absorbed_by=d.get('one_ink_absorbed_by'), confidence=0.5, source=d.get('source'), detail=d)


def patch(rec, PDF, pages):
    dets = {}
    for r in rec['observations']:
        if r['quantity'] == 'glyph_box':
            _, p, s, st, c, gi = r['subject'].split('/')
            dets.setdefault('cell/%s/%s/%s/%s' % (p, s, st, c), {})[int(gi)] = det_of(r)
    changed = []
    for p in pages:
        pws, cells = pipeline.prepare_pages(PDF, [p])[0]
        local = G._system_local(pws.staves)
        by = {(c.page_index, local[c.staff_index][0], local[c.staff_index][1], c.measure_index): c for c in cells}
        cache = {}
        for name in sorted(dets):
            _, pp, s, st, ci = name.split('/')
            if int(pp) != p:
                continue
            key = (p, int(s), int(st), int(ci))
            c = by.get(key)
            mine = dets[name]
            acc = [i for i in mine if mine[i].smufl_name.lower().startswith('accidental')]
            if c is None or not acc:
                continue
            sub = R.cell(*key)
            dl = [mine[i] for i in sorted(mine)]
            lst = {name: dl}
            grid = G._cell_grid(c)
            sp = grid[1] * 2.0
            res = SM.map_strokes(c.image_no_staff, sp, list(c.staff_line_ys_canonical or []), c.binary,
                                 keep_whole=G._split_keep_whole(lst, sub), touch_boxes=G._split_touch_boxes(lst, sub))
            if res is None:
                continue
            blocked = set()
            for h in dl:
                if h.category == 'notehead' and not G._POH_found(h):
                    for i, sh in SM.strokes_in_box(res, (h.x_canonical, h.y_canonical, h.x_canonical + h.width_canonical, h.y_canonical + h.height_canonical)):
                        if sh >= SM.COVER_SHARE_MIN:
                            blocked.add(i)
            lines_at = G._cell_lines_at(c, res)
            for gi in acc:
                d = mine[gi]
                box = (float(d.x_canonical), float(d.y_canonical), float(d.x_canonical + d.width_canonical), float(d.y_canonical + d.height_canonical))
                rivals = [x[0] for x in d.one_ink_rivals]
                got = {}
                for sw in ('0', '1'):
                    os.environ[AF.BROKEN_SHARP_ENV] = sw
                    fam = G._family_row_on(res, d.smufl_name, box, blocked, rivals, sp, c.image_no_staff)
                    own = G._sign_own_ink_reading(c, res, d, box, fam, blocked, sp, lines_at) if lines_at is not None else None
                    got[sw] = (fam, own)
                if json.dumps(got['0'], sort_keys=True, default=str) == json.dumps(got['1'], sort_keys=True, default=str):
                    continue
                subj = 'glyph/%d/%s/%s/%s/%d' % (p, s, st, ci, gi)
                fam, own = got['1']
                changed.append((subj, got['0'][0]['type'], fam['type'], fam['why']))
                for r in rec['observations']:
                    if r['subject'] != subj:
                        continue
                    if r['quantity'] == 'accidental_staff_position' and (r['detail'] or {}).get('family'):
                        det = r['detail']
                        f = dict(fam, head_right=det['family'].get('head_right'))
                        f['anchor_fraction'] = AF.anchor_fraction(f['type']) or G._ANCHOR_FRACTION.get(d.smufl_name.lower(), 0.5)
                        d.accidental_family = f
                        log = R.Log()
                        assert G.file_accidental_position(log, c, sub, gi, d)
                        new = [x for x in log.to_json()['observations'] if x['quantity'] == 'accidental_staff_position'][0]
                        old_d, new_d = r['detail'], dict(new['detail'])
                        new_d['confidence'] = old_d.get('confidence')
                        r['value'], r['detail'] = new['value'], dict(old_d, **new_d)
                    if r['quantity'] == 'sign_own_ink' and own is not None:
                        r['value'] = [[x['kind'], x['place']] for x in own['reads']]
                        r['detail'] = dict(r['detail'], **own)
    os.environ[AF.BROKEN_SHARP_ENV] = os.environ.get('SHARP', '0')
    return changed
