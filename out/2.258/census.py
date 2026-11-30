"""binder outcome per CURVE for saved records: census.py REC [REC...]"""
import sys, collections, json
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-adc85d68bd29e9729')
from tools.omr.staged.record_io import load_record

tot = {}
for path in sys.argv[1:]:
    whole = load_record(path)
    rec = whole.get('record', whole)
    cur = {}
    n_box = 0
    for v in rec['verdicts']:
        if v['quantity'] != 'arc_kind':
            continue
        n_box += 1
        pb = ((v.get('detail') or {}).get('grammar') or {}).get('page_binding') or (v.get('detail') or {}).get('page_binding')
        if pb:
            cur.setdefault(pb['curve'], pb)
    C = collections.Counter((pb.get('why') or pb.get('kind')) for pb in cur.values())
    tot[path] = (n_box, len(cur), dict(C))
    print(path.split('/')[-1], 'arc boxes', n_box, 'curves', len(cur), dict(C))
