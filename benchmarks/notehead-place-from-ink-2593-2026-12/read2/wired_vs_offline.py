"""Read 2: every judged head -- the ON gather record's answer (placed / blue / unread) against the offline table's, by subject. Run from the repo root
with PLATES=litolff|brahms. Prints the heads the two disagree on, with the record's why and readings."""
import json, os, sys
sys.path.insert(0, 'benchmarks/notehead-place-from-ink-2593-2026-12/micro')
from table import *   # noqa
from tools.omr.staged import head_place_ink as H2
S = '/private/tmp/claude-501/s/939606582134/scratchpad/read2593r3'
for plate in os.environ.get('PLATES', 'litolff').split(','):
    r = json.load(open(f'{S}/on/{plate}.on.gathered.record.json'))['record']
    pos = {o['subject']: o for o in r['observations'] if o['quantity'] == 'notehead_staff_position'}
    ab = {a['subject']: a for a in r.get('abstentions', ()) if a.get('quantity') == 'notehead_staff_position'}
    n = 0
    for b in test.heads:
        if b['plate'] != plate: continue
        t = test.truth.get((plate, b['subj']))
        if not t or not (-1 <= round(b['pos']) <= 9): continue
        I = ink(plate, b['page']); sp = b['u']; pool = ALL[(plate, b['page'], staff_of(b))]; col = column_of(b, pool)
        xa = min(c['box'][0] for c in col); xb = max(c['box'][2] for c in col); L = local_lines(I, nominal_lines(b), sp, (xa + xb) / 2)
        o = H2.head_place(I, xa, xb, [(c['box'][1], c['box'][3]) for c in col], L, sp, others=others_of(b, pool, col), hollow=any(test.grp(c['cls']) == 'hollow' for c in col))
        off = o['place'][0] if o.get('place') else ('blue' if o.get('candidates') else 'unread')
        s = b['subj']
        if s in pos:
            d = pos[s].get('detail') or {}
            on = d.get('head_place_from_ink', 'blue' if 'head_place_candidates' in d else 'box?%s' % pos[s]['value'])
        elif s in ab: on = 'unread'
        else: on = 'absent'
        if (on == 'unread') != (off == 'unread') or (isinstance(on, int) and isinstance(off, int) and on != off) or on == 'absent':
            n += 1
            d = (ab.get(s) or pos.get(s) or {}).get('detail') or {}
            print(plate, t[2], s, 'truth', t[0], 'offline', off, 'wired', on, '|', d.get('head_place_why'), str(d.get('head_place_readings'))[:120])
    print(plate, 'disagreements', n)
