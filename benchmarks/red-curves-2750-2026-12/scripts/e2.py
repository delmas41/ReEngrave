from s1 import *
from wm import rows as R_
def both(read,pub,a,b):
    A=truthbar(read,pub,a); B=truthbar(read,pub,b)
    if not A or not B: return 'not on his bars'
    na,nb=N[(read,a)],N[(read,b)]
    ta,_=settle(A,na); tb,_=settle(B,nb)
    s=has(A,('slur-start','slur2-start'),ta) and has(B,('slur-stop','slur2-stop'),tb)
    t=any(tt==ta and p==na['pitch'] and td for tt,p,td in notes_of(A)) and na['pitch']==nb['pitch']
    return {(1,1):'his tie AND slur',(1,0):'his slur only',(0,1):'his tie only',(0,0):'neither both-ends'}[(int(s),int(t))]
S1=pickle.load(open('S1.pkl','rb'))
c=collections.Counter()
for r in S1:
    if r['cause']!='E2 curve already on these two notes': continue
    a,b,_=r['pairAB']; drawn=sorted({x[2] for x in P.get((r['read'],a),[]) if x[0]=='start' and x[1]==b})
    c[(both(r['read'],r['pub'],a,b),'drawn '+'+'.join(drawn))]+=1
print('E2',sorted(c.items()))
import sys
from tools.omr.staged import arc_seen_not_joined as AS
c=collections.Counter()
for r in rows:
    if 'second curve read on the same two notes' not in r['fullwhy'] or not r.get('li'): continue
    a,b=r['arc']['ends']
    o=[o for o in rows if o is not r and o['read']==r['read'] and o['arc']['ends']==[a,b] and o.get('li') and not o['end'].startswith('not written')]
    if o and max(AS.same_ink_share(r['li'],q['li']) for q in o)<0.5 and (r['read'],a) in N and (r['read'],b) in N:
        drawn=sorted({x[2] for x in P.get((r['read'],a),[]) if x[0]=='start' and x[1]==b})
        c[(both(r['read'],r['pub'],a,b),'drawn '+'+'.join(drawn))]+=1
print('S2',sorted(c.items()))
