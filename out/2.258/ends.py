"""cause of each unbound curve end in a saved record: ends.py REC"""
import sys, collections
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729')
from tools.omr.staged.record_io import load_record

OUT, IN, DY = 1.6, 0.8, 2.5
for path in sys.argv[1:]:
    whole = load_record(path)
    rec = whole.get('record', whole)
    heads = collections.defaultdict(list)
    sysarc = {}
    for o in rec['observations']:
        q = o['quantity']
        if q == 'glyph_box' and (o.get('detail') or {}).get('category') == 'notehead' and o['detail'].get('bbox_page_px'):
            b = o['detail']['bbox_page_px']
            p = o['subject'].split('/')
            heads[(p[1], p[2])].append(dict(key=o['subject'], staff=p[3], cx=(b[0] + b[2]) / 2, cy=(b[1] + b[3]) / 2))
        elif q == 'system_arc':
            sysarc[o['id']] = o
    refused = {v['subject'] for v in rec['verdicts'] if v['quantity'] == 'notehead_is_not_a_notehead' and v['outcome'] == 'decided' and v['value'] is True}
    cur = {}
    for v in rec['verdicts']:
        if v['quantity'] != 'arc_kind':
            continue
        pb = ((v.get('detail') or {}).get('grammar') or {}).get('page_binding') or (v.get('detail') or {}).get('page_binding')
        if pb:
            cur.setdefault(pb['curve'], pb)
    C = collections.Counter()
    W = []
    for c, pb in cur.items():
        if pb.get('why') != 'end_unbound':
            continue
        d = sysarc[pb['sysarc_id']]['detail']
        sp = d['space_page_px']
        home = pb['home'].split('/')[-1]
        p = c.split('/')
        for side, sgn, ex, ey in (('left', -1, d['x_left_page'], d['y_left_page']), ('right', 1, d['x_right_page'], d['y_right_page'])):
            e = pb[side]
            if e.get('head') or e.get('unbound') == 'two_columns_at_end':
                continue
            hs = [h for h in heads[(p[1], p[2])] if -IN * sp <= (h['cx'] - ex) * sgn <= OUT * sp and abs(h['cy'] - ey) <= DY * sp and h['key'] not in refused]
            if any(h['staff'] == home for h in hs):
                k = 'own_staff_head_present'
            elif hs:
                k = 'head_on_other_staff'
            else:
                near = [h for h in heads[(p[1], p[2])] if h['staff'] == home and abs(h['cx'] - ex) <= 3.5 * sp and abs(h['cy'] - ey) <= 5 * sp]
                k = 'own_head_just_outside_window' if near else 'no_head_boxed_near_end'
            C[k] += 1
    print(path.split('/')[-1], dict(C))
