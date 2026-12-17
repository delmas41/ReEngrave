"""Round 4: THE TABLE IS THE WIRED READER. Every judged head (the micro harness's truth, Oboes 18/32 settled F) matched BY PLACE to the
ON record's own glyph box (same page; centre within 0.6 sp across, 0.5 sp down; the nearest), and its fate read off the record's own
`notehead_staff_position` row as the pipeline filed it -- plain from ink / blue (candidates; `bound` where no reading passed) / unread
(an abstention) -- never recomputed. Args: SCRATCH (holds on/<plate>.on.gathered.record.json). Run from the repo root."""
import json, sys, collections, os
sys.path.insert(0, 'benchmarks/notehead-place-from-ink-2593-2026-12/micro')
import test
S = sys.argv[1]
PAGE = {'litolff': (2, 3), 'brahms': (1,)}
C = collections.Counter(); bad = []
for plate in ('litolff', 'brahms'):
    p = f'{S}/on/{plate}.on.gathered.record.json'
    if not os.path.exists(p): continue
    obs = json.load(open(p))['record']['observations']
    by = {}
    for o in obs: by.setdefault(o['subject'], {}).setdefault(o['quantity'], []).append(o)
    boxes = {}
    for s, q in by.items():
        if not s.startswith('glyph/') or 'glyph_box' not in q: continue
        pg, sy, st, ms, gi = map(int, s.split('/')[1:])
        cq = by.get(f'cell/{pg}/{sy}/{st}/{ms}', {})
        if 'cell_box' not in cq or 'cell_staff_space' not in cq: continue
        cb = cq['cell_box'][-1]['value']; hs = cq['cell_staff_space'][-1]['detail']['half_step']
        L = by.get(f'staff/{pg}/{sy}/{st}', {}).get('staff_lines')
        if not L: continue
        L = L[-1]['value']; up = 2 * hs / ((L[4] - L[0]) / 4.0)
        n, x, y, w, h = q['glyph_box'][-1]['value']
        if 'notehead' not in n: continue
        boxes.setdefault(pg, []).append((s, cb[0] + (x + w / 2) / up, cb[1] + (y + h / 2) / up, (L[4] - L[0]) / 4.0))
    refused = {o['subject'] for o in obs if o.get('quantity') == 'notehead_staff_position' and o.get('outcome') in ('abstained', 'refused')}
    for b in test.heads:
        if b['plate'] != plate: continue
        t = test.truth.get((b['plate'], b['subj']))
        if not t or not (-1 <= round(b['pos']) <= 9): continue
        pg = b['page'] - (1 if plate == 'litolff' else 0) if False else b['page']
        cx, cy = (b['box'][0] + b['box'][2]) / 2, (b['box'][1] + b['box'][3]) / 2
        cand = [(abs(cy - y), s, sp) for (s, x, y, sp) in boxes.get(pg, ()) if abs(cx - x) < 0.6 * sp and abs(cy - y) < 0.5 * sp]
        kind = 'hollow' if test.grp(b['cls']) == 'hollow' else 'black'
        if not cand:
            C[(plate, kind, 'no box matched')] += 1; continue
        s = min(cand)[1]; rows = by[s].get('notehead_staff_position') or []
        rows = [r for r in rows if 'value' in r and r.get('reader')]
        if not rows:
            C[(plate, kind, 'unread')] += 1; bad.append((plate, t[2], s, 'unread')); continue
        d = rows[-1].get('detail') or {}; v = int(round(rows[-1]['value']))
        if 'head_place_from_ink' in d:
            f = 'right' if v == t[0] else 'WRONG'
        elif 'head_place_candidates' in d:
            hc = d['head_place_candidates']
            f = ('blue right first' if hc[0] == t[0] else 'blue right among' if t[0] in hc else 'blue NOT among') + (' (bound)' if d.get('head_place_bound') else '')
        else:
            f = 'far / other reader: ' + ('right' if v == t[0] else 'WRONG')
        C[(plate, kind, f)] += 1
        if f not in ('right',) and not f.startswith('blue right first'): bad.append((plate, t[2], s, f, v, d.get('head_place_candidates')))
for k in sorted(C): print(k, C[k])
for x in bad: print(x)
