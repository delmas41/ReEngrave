import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from cols import *
cols,lines,hosts=load()
import collections
c=collections.Counter()
far=lambda q:q is not None and (q<=-2 or q>=10)
for x in cols:
    if x['h'] and (far(x['his']) or far(x['h']['pos'])): c[(x['pl'][:3],x['verdict'], 'place' if x['his']!=x['h']['pos'] else 'same place')]+=1
    elif x['his'] is not None and far(x['his']) and not x['h']: c[(x['pl'][:3],'nohost',x['verdict'])]+=1
for k,v in sorted(c.items()): print(k,v)
for x in cols:
    if x['h'] and x['his']!=x['h']['pos'] and (far(x['his']) or far(x['h']['pos']) or x['his'] in(-1,9) or x['h']['pos'] in (-1,9)):
        r=x['h']['rows']; print(x['pl'][:3],x['p'],x['where'],x['truth'],x['got'],x['his'],x['h']['pos'],x['h']['boxpos'],x['flag'],{k:[(a[0],a[1],a[2]) for a in v] for k,v in r.items() if k in('far_head_ledger_position','notehead_position','off_staff_by_own_ink')})
pickle.dump((cols,lines,hosts),open(S+'probeEI/cols.pkl','wb'))
