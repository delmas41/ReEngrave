"""control that can fail: misread each RIGHT far head by one step (or refuse it) and ask the frozen rule to put it back; and what the closest DIFFERENT print scores"""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from r5 import *
L,HD=pickle.load(open(S+'probeEI/r4.keep.pkl','rb')); W=whole(L,HD); T=.93
nb=collections.defaultdict(list); worst=[]
for a,b,i,n in W:
    if n>=T: nb[(a,i)].append((b,i)); nb[(b,i)].append((a,i))
    x,y=HD[a][i],HD[b][i]
    if x['his']==x['pos'] and y['his']==y['pos'] and x['pos']!=y['pos']: worst.append((n,C[a]['where'],C[b]['where']))
c=collections.Counter()
for a,H in HD.items():
    for i,m in enumerate(H):
        if m['his']!=m['pos'] or not(m['pos']<=-2 or m['pos']>=10): continue
        p=C[a]['pl'][:3]; v=collections.Counter(HD[b][j]['pos'] for b,j in nb[(a,i)] if not HD[b][j]['refused']); c[p,'right beyond the staff']+=1
        c[p,'put back if refused']+=len(v)==1 and m['pos'] in v; c[p,'put back if miscounted']+=len(v)==1 and v[m['pos']]>=2
        c[p,'a wrong place given']+=len(v)==1 and m['pos'] not in v
print(dict(c)); print('closest different prints',sorted(worst,reverse=True)[:6],'of',len(worst))
