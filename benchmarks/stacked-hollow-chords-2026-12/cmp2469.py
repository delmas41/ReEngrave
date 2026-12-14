"""2.469 round 2 saved OFF/ON mini-records (Litolff p2,p3), read only: boxing class of each finder site in each arm"""
import json, collections, classify as C, union as U
D = '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-af2783835ba3c96e0/out/lane-report/2469/litolff.r2a/work/litolff.%s.mini-record.json'
def ref(arm):
    d = json.load(open(D % arm)); R = {}
    for o in d['observations']:
        if o['quantity'] == 'glyph_box' and str(o['value'][0]).startswith('notehead'):
            sj = o['subject']; R.setdefault(sj, dict(page=int(sj.split('/')[1]), cls=o['value'][0], box=o['detail']['bbox_page_px'], conf=o.get('score'), pos=None, verdicts=[], reader=o['reader']))
    for v in d['verdicts']:
        if v['subject'] in R and v['quantity'] == 'notehead_is_not_a_notehead':
            R[v['subject']]['verdicts'].append((v['quantity'], v['outcome'], v['value'], v['reason']))
    return R
base = C.REF['lit']
res = {}
for arm in ('off', 'on'):
    C.REF['lit'] = ref(arm); C._by.clear()
    res[arm] = {}
    for p in (2, 3):
        for s in U.v1_sites('lit', p):
            res[arm][(p, round(float(s['cx'])), round(float(s['cy'])))] = C.classify('lit', s)[0]
C.REF['lit'] = base
keys = list(res['off']); tr = collections.Counter((res['off'][k], res['on'][k]) for k in keys)
print(len(keys), 'sites; OFF classes', collections.Counter(res['off'].values()), 'ON', collections.Counter(res['on'].values()))
for (a, b), n in sorted(tr.items()): print(a, '->', b, n)
