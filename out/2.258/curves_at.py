"""curves with a piece in PAGE/SYS/STAFF cells lo..hi: curves_at.py REC PAGE SYS STAFF LO HI"""
import sys
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729')
from tools.omr.staged.record_io import load_record

whole = load_record(sys.argv[1])
rec = whole.get('record', whole)
pg, sy, st, lo, hi = (int(v) for v in sys.argv[2:7])
box = {o['subject']: o for o in rec['observations'] if o['quantity'] == 'arc_box'}
seen = set()
for o in rec['observations']:
    if o['quantity'] != 'system_arc':
        continue
    d = o['detail']
    ps = [p for p in d['pieces'] if p.split('/')[1:4] == [str(pg), str(sy), str(st)] and lo <= int(p.split('/')[4]) <= hi]
    if not ps:
        continue
    print('CURVE', o['subject'], d['piece_classes'], 'cells', d['cells'], 'w=%.1f' % d['width_spaces'], 'x', d['x_left_page'], d['x_right_page'], 'shape', o['value'])
    for p in d['pieces']:
        v = [x for x in rec['verdicts'] if x['subject'] == p and x['quantity'] == 'arc_kind']
        v = v[-1] if v else None
        pb = ((v or {}).get('detail') or {}).get('page_binding') or (((v or {}).get('detail') or {}).get('grammar') or {}).get('page_binding') or {}
        tp = [x for x in rec['verdicts'] if x['subject'] == p and x['quantity'] == 'tie_pair']
        tp = tp[-1] if tp else None
        print('   piece', p.split('/', 2)[2], box[p]['value'], 'verdict', v and (v['outcome'], v['value'], v.get('reason')), 'pb kind/why', pb.get('kind'), pb.get('why'),
              'start', (pb.get('start') or '')[6:], 'stop', (pb.get('stop') or '')[6:], '| tie_pair', tp and (tp['outcome'], tp.get('reason')))
