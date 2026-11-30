"""for unbound ends with an own-staff head within 3.5sp/5sp: where is the nearest head relative to the trace end? ends2.py REC"""
import sys, collections
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729')
from tools.omr.staged.record_io import load_record

OUT, IN, DY = 1.6, 0.8, 2.5
whole = load_record(sys.argv[1])
rec = whole.get('record', whole)
heads = collections.defaultdict(list)
sysarc = {}
for o in rec['observations']:
    q = o['quantity']
    if q == 'glyph_box' and (o.get('detail') or {}).get('category') == 'notehead' and o['detail'].get('bbox_page_px'):
        b = o['detail']['bbox_page_px']
        p = o['subject'].split('/')
        heads[(p[1], p[2], p[3])].append(dict(key=o['subject'], cx=(b[0] + b[2]) / 2, cy=(b[1] + b[3]) / 2, w=b[2] - b[0]))
    elif q == 'system_arc':
        sysarc[o['id']] = o
cur = {}
for v in rec['verdicts']:
    if v['quantity'] != 'arc_kind':
        continue
    pb = ((v.get('detail') or {}).get('grammar') or {}).get('page_binding') or (v.get('detail') or {}).get('page_binding')
    if pb:
        cur.setdefault(pb['curve'], pb)
C = collections.Counter()
rows = []
for c, pb in cur.items():
    if pb.get('why') != 'end_unbound':
        continue
    d = sysarc[pb['sysarc_id']]['detail']
    sp = d['space_page_px']
    p = pb['home'].split('/')
    for side, sgn, ex, ey in (('left', -1, d['x_left_page'], d['y_left_page']), ('right', 1, d['x_right_page'], d['y_right_page'])):
        e = pb[side]
        if e.get('head') or e.get('unbound') == 'two_columns_at_end':
            continue
        hs = heads[(p[1], p[2], p[3])]
        if not hs:
            continue
        h = min(hs, key=lambda h: abs(h['cx'] - ex) + abs(h['cy'] - ey))
        dx = (h['cx'] - ex) * sgn / sp          # + = head lies OUTSIDE the trace end
        dy = (h['cy'] - ey) / sp
        if abs(dx) > 4 or abs(dy) > 6:
            continue
        inwin = (-IN <= dx <= OUT) and abs(dy) <= DY
        if inwin:
            continue
        k = ('dx_out' if not (-IN <= dx <= OUT) else 'dx_ok') + '/' + ('dy_out' if abs(dy) > DY else 'dy_ok')
        C[k] += 1
        rows.append((round(dx, 2), round(dy, 2)))
print(C)
import statistics
print('dx', sorted(r[0] for r in rows)[::4])
print('dy', sorted(r[1] for r in rows)[::4])
