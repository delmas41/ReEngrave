import sys, json, collections, pathlib
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a7cab08865c0b69d7')
from tools.omr.staged import judged as J
p = pathlib.Path(sys.argv[1]); c = collections.Counter(); keep = []
for r in J.iter_array(p, 'abstentions'):
    s = json.dumps(r)
    if 'clef' in s:
        c[(r.get('quantity'), r.get('reason'), (r.get('detail') or {}).get('source'))] += 1
        if (r.get('detail') or {}).get('source') == 'clef_pagewide' or 'clef_pagewide' in s: keep.append(r)
for k, v in c.most_common(25): print(v, k)
json.dump(keep, open(sys.argv[2], 'w'))
print(len(keep))
