"""distance from each unbound trace end to the nearest own-staff head BOX edge (0 = inside): ends3.py REC"""
import sys, collections
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729')
from tools.omr.staged.record_io import load_record

whole = load_record(sys.argv[1])
rec = whole.get('record', whole)
heads = collections.defaultdict(list)
sysarc = {}
for o in rec['observations']:
    q = o['quantity']
    if q == 'glyph_box' and (o.get('detail') or {}).get('category') == 'notehead' and o['detail'].get('bbox_page_px'):
        heads[tuple(o['subject'].split('/')[1:4])].append((o['subject'], o['detail']['bbox_page_px']))
    elif q == 'system_arc':
        sysarc[o['id']] = o
cur = {}
for v in rec['verdicts']:
    if v['quantity'] != 'arc_kind':
        continue
    pb = ((v.get('detail') or {}).get('grammar') or {}).get('page_binding') or (v.get('detail') or {}).get('page_binding')
    if pb:
        cur.setdefault(pb['curve'], pb)


def dist(b, x, y):
    dx = max(b[0] - x, 0, x - b[2])
    dy = max(b[1] - y, 0, y - b[3])
    return (dx * dx + dy * dy) ** 0.5


C = collections.Counter()
ends = []
for c, pb in cur.items():
    if pb.get('why') != 'end_unbound':
        continue
    d = sysarc[pb['sysarc_id']]['detail']
    sp = d['space_page_px']
    p = pb['home'].split('/')
    for side, ex, ey in (('left', d['x_left_page'], d['y_left_page']), ('right', d['x_right_page'], d['y_right_page'])):
        e = pb[side]
        if e.get('head') or e.get('unbound') == 'two_columns_at_end':
            continue
        ds = sorted((dist(b, ex, ey) / sp, k) for k, b in heads[tuple(p[1:4])])
        if not ds:
            C['no_head_on_staff'] += 1
            continue
        d0 = ds[0][0]
        gap = (ds[1][0] - d0) if len(ds) > 1 else 9
        bucket = '<=0.5sp' if d0 <= 0.5 else '<=1.0sp' if d0 <= 1.0 else '<=2.0sp' if d0 <= 2.0 else '>2sp'
        C[bucket + (' unique' if gap > 1.0 else ' ambiguous')] += 1
print(dict(sorted(C.items())))
