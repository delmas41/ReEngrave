import json
A=json.load(open('all.json'))
def ev(name, rule):
    rw=wr=ww=rr=0; changed_right=[]; fixed=[]
    for o in A:
        new=rule(o); old=o['rec_detail']['rounded']
        if new is None: new=old
        if o['verdict']=='right':
            if new!=old: changed_right.append(o)
        else:
            if new==o['truth_pos']: fixed.append(o)
    W=[o for o in A if o['verdict']!='right']
    print('%-40s right %d: moved wrong %d | step-off %d: fixed %d (hidden %d)'%(name,sum(o['verdict']=='right' for o in A),len(changed_right),len(W),len(fixed),sum(o['seen']=='hidden' for o in fixed)))
    return changed_right,fixed
P=lambda o: o.get('pick')
ev('any pick', lambda o: None if P(o) is None else round(P(o)))
for tol in (0.35,0.3,0.25,0.2):
    ev('pick on grid <=%.2f'%tol, lambda o,t=tol: None if P(o) is None or abs(P(o)-round(P(o)))>t else round(P(o)))
    ev('n>=2 and on grid <=%.2f'%tol, lambda o,t=tol: None if P(o) is None or o['st']['n']<2 or abs(P(o)-round(P(o)))>t else round(P(o)))
print('--- hollow (Half) heads only')
H=lambda o: o['cls'].startswith('noteheadHalf')
from collections import Counter
print(Counter((o['verdict'],H(o)) for o in A))
for tol in (0.35,0.25):
    cr,fx=ev('half & grid<=%.2f'%tol, lambda o,t=tol: None if not H(o) or P(o) is None or abs(P(o)-round(P(o)))>t else round(P(o)))
    cr,fx=ev('half & n>=2 & grid<=%.2f'%tol, lambda o,t=tol: None if not H(o) or P(o) is None or o['st']['n']<2 or abs(P(o)-round(P(o)))>t else round(P(o)))
for o in cr: print('  R->', o['where'], o['sub'], o['truth'], o['rec_pos'], o['st'], round(o['pick'],2))
