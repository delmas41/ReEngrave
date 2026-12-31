"""ROUND 3: as round 2, but a chord is the same print only when EVERY head of it matches."""
import sys; sys.path.insert(0,'/private/tmp/claude-501/s/856574397030/scratchpad/probeEI')
from r4 import *
def whole(L,HD):
    d=collections.defaultdict(dict)
    for a,b,i,n in L: d[(a,b)][i]=n
    return [(a,b,i,min(v.values())) for (a,b),v in d.items() if len(v)==len(HD[a]) for i in v]
if __name__=='__main__':
    L,HD=pickle.load(open(S+'probeEI/r4.pkl','rb')); W=whole(L,HD)
    # pair his places to ours inside a chord by order, when the counts agree
    for i,H in HD.items():
        if len(C[i]['his'])==len(H):
            for h,m in zip(C[i]['his'],H): m['his']=h
    for T in (.88,.90,.91,.92,.93,.94,.95,.96): rule(W,HD,T,2,T==.92)
