"""patterns of one score for one arm, slid over PAGES (all, or a list). usage: r3shape.py ARM PL [p,p,...]"""
import sys,pickle,time,collections
from r3lib import *
arm,pl=sys.argv[1:3]; use(arm,[pl]); f=f'{L}/r3/shape.{arm}.{pl}.pkl'; R=pickle.load(open(f,'rb')) if os.path.exists(f) else {}
g=f'{L}/r3/copies.{arm}.{pl}.pkl'
if os.path.exists(g): C=pickle.load(open(g,'rb'))
else: C=copies(pl); pickle.dump(C,open(g,'wb'))
print(arm,pl,len(C),collections.Counter(c[0] for c in C).most_common(),flush=True)
for p in (map(int,sys.argv[3].split(',')) if len(sys.argv)>3 else pages(pl)):
    if (pl,p) in R: continue
    t=time.time(); M=molds(pl,p,minc=3,allc=C); R[pl,p]=scan(pl,p,M); pickle.dump(R,open(f,'wb')); print(arm,pl,p,'patterns',len(M),round(time.time()-t,1),flush=True)
print('SHAPEDONE',arm,pl)
