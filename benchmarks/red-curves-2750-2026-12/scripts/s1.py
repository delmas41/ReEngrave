from dry import *
from wm import glyphs_of
from pairs import pairs
P=pairs()
def joined(r):
    s,t=((r['arc'] or {}).get('ends') or [None,None])
    if r['cause']!='B system edge half': return False
    g,side=(s,'start') if s else (t,'stop')
    return bool(g) and any(x[0]==side and x[1] and x[1].split('/')[1:3]!=g.split('/')[1:3] for x in P.get((r['read'],g),[]))
def two_notes(r):
    (a,b),how=candidate(r)
    if not (a and b) or a==b: return None
    A,B=N[(r['read'],a)],N[(r['read'],b)]
    if (A['m'],A['on'],A['part'])==(B['m'],B['on'],B['part']): return None
    if A['part']!=B['part']: return None
    if order(r,a)>order(r,b): a,b=b,a
    return a,b,how
