"""Stream a whole-movement record; keep clef verdicts, pitch verdicts, page-wide clef claims/candidates, header clef observations."""
import sys, json, pathlib
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a7cab08865c0b69d7')
from tools.omr.staged import judged as J
p = pathlib.Path(sys.argv[1]); out = {'pitch': {}, 'clef': [], 'claims': [], 'cands': [], 'clefobs': []}
for v in J.iter_array(p, 'verdicts'):
    q = v.get('quantity')
    if q == 'pitch':
        out['pitch'][v['subject']] = [v.get('value'), v.get('reason'), v.get('basis'), v.get('outcome'), bool(v.get('candidates'))]
    elif q == 'clef':
        out['clef'].append({k: v.get(k) for k in ('id', 'subject', 'value', 'outcome', 'reason', 'decider', 'candidates')})
for o in J.iter_array(p, 'observations'):
    q = o.get('quantity')
    if q == 'claimed_area' and (o.get('detail') or {}).get('source') == 'clef_pagewide':
        out['claims'].append({k: o.get(k) for k in ('id', 'subject', 'value', 'detail')})
    elif q in ('clef_glyph', 'clef_located'):
        d = o.get('detail') or {}
        out['clefobs'].append({'q': q, 'id': o.get('id'), 'subject': o.get('subject'), 'value': o.get('value'), 'score': o.get('score'), 'frame': o.get('frame'),
                               'bbox': d.get('bbox_page_px'), 'reader': o.get('reader')})
for r in J.iter_array(p, 'refusals'):
    if r.get('quantity') == 'claimed_area' and (r.get('detail') or {}).get('source') == 'clef_pagewide':
        out['cands'].append({k: r.get(k) for k in ('id', 'subject', 'reason', 'detail')})
json.dump(out, open(sys.argv[2], 'w'))
print({k: len(v) for k, v in out.items()})
