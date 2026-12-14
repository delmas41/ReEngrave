import json,pickle,random
K=json.load(open('/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a06c27483d230f212/out/print/2486-cross-staff-letters/brahms/key.json'))
sel=[k for k in K if k['g'].startswith('glyph/19/')]
json.dump(sel,open('sel.json','w')); print(len(sel))
want=set(); 
for k in sel:
    g=k['g']; p=g.split('/'); want.add('cell/%s/%s/%s/%s'%tuple(p[1:5])); want.add('staff/%s/%s/%s'%tuple(p[1:4]))
D='/Users/seanjohnson/Desktop/ReEngrave/library/_shared-records/lane-report-slices-20261213-night/brahms-keyed/b28c9e88c183/'
by={}
for line in open(D+'observations.jsonl'):
    if '"glyph/19/' not in line and '"cell/19/' not in line and '"staff/19/' not in line: continue
    r=json.loads(line); s=r['subject']
    pp=s.split('/')
    if pp[0]=='glyph': ck='cell/%s/%s/%s/%s'%tuple(pp[1:5])
    elif pp[0]=='cell': ck=s
    else: ck=s
    if ck in want or s in want: by.setdefault(s,[]).append(r)
pickle.dump(by,open('by19.pkl','wb')); print(len(by))
