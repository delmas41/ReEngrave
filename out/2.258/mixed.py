"""curves whose pieces mix tie and slur classes (stacked arcs read as one?) with their joins: mixed.py REC"""
import sys
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729')
from tools.omr.staged.record_io import load_record

whole = load_record(sys.argv[1])
rec = whole.get('record', whole)
n = 0
tot = 0
for o in rec['observations']:
    if o['quantity'] != 'system_arc':
        continue
    d = o['detail']
    tot += 1
    cls = d.get('piece_classes') or []
    if len(set(cls)) > 1:
        n += 1
        if n <= int(sys.argv[2]) if len(sys.argv) > 2 else 8:
            print(o['subject'], cls, 'width', d['width_spaces'], 'cells', d['cells'])
            for j in d.get('joins') or []:
                print('    ', j['a'].split('/', 2)[2], j['b'].split('/', 2)[2], 'shared', j['shared_cols'], 'agree', j['agree_cols'], 'sp=%.1f' % d['space_page_px'])
print('curves', tot, 'mixed-class', n)
