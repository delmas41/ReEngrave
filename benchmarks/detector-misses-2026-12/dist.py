import json,collections,numpy as np
SCR='/private/tmp/claude-501/-Users-seanjohnson-Desktop-ReEngrave--claude-worktrees-project-status-next-steps-cfb8e2/bc10530d-1c25-4811-96cb-f6261534b141/scratchpad/'
rows=json.load(open(SCR+'rows_cache.json'))
truth=json.load(open('/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a03cbe7c789404dd9/data/hand-truth/pages/imslp317803/0.json'))
by=collections.defaultdict(list)
for r in rows:
    if r['best']: by[r['kind'] if not r['kind'].startswith(('rest','accid')) else r['kind']].append(r['best']['score'])
for k,v in by.items():
    v=np.array(v); print(k,len(v),'min %.2f p5 %.2f p25 %.2f med %.2f'%(v.min(),np.percentile(v,5),np.percentile(v,25),np.median(v)),'<0.35: %d'%(v<0.35).sum(),'<0.30: %d'%(v<0.30).sum())
# origin split among heads and lowest-scoring ones
low=sorted([r for r in rows if r['best']],key=lambda r:r['best']['score'])[:12]
for r in low: print(r['kind'],r['cls'],r['origin'],round(r['best']['score'],3),r['cell'],[round(x) for x in r['rect']])
# staff space on page: median spacing of staff lines
import sys
sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a03cbe7c789404dd9')
print(truth['staves'][0])
heads=[r for r in rows if r['kind']in('black head','hollow head')]
w=np.median([r['rect'][2]-r['rect'][0] for r in heads]); h=np.median([r['rect'][3]-r['rect'][1] for r in heads]); print('median head box w,h px',w,h)
# ledger-line count by head: heads whose y is outside staves? use ledgerLine boxes
led=[b['rect'] for b in truth['boxes'] if b['cls']=='ledgerLine']
def has_ledger(r):
    t=r['rect']
    return any(l[0]<t[2] and l[2]>t[0] and l[1]<t[3] and l[3]>t[1] for l in led)
print('heads touching a labelled ledger line:',sum(has_ledger(r) for r in heads),'of',len(heads))
r=[x for x in rows if x['id']=='b4213'][0]; print('b4213 on ledger:',has_ledger(r))
for k in('black head','hollow head'):
    hs=[r for r in rows if r['kind']==k]
    print(k,'with ledger',sum(has_ledger(r) for r in hs),'of',len(hs),'min score with ledger',min([r['best']['score'] for r in hs if has_ledger(r) and r['best']] or [None]),'without',min([r['best']['score'] for r in hs if not has_ledger(r) and r['best']] or [None]))
