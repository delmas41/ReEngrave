"""second scan of the free arm with the repeated-ink patterns added. usage: r3repscan.py PL PAGES"""
import sys,pickle,time; from r3lib import *
pl=sys.argv[1]; C=pickle.load(open(f'{L}/r3/copies.free.{pl}.pkl','rb'))+pickle.load(open(f'{L}/r3/rep.{pl}.pkl','rb')); f=f'{L}/r3/shape.freerep.{pl}.pkl'; R={}
for p in map(int,sys.argv[2].split(',')): t=time.time(); M=molds(pl,p,minc=3,allc=C); R[pl,p]=scan(pl,p,M); print(pl,p,sorted(m[0] for m in M),round(time.time()-t,1),flush=True)
pickle.dump(R,open(f,'wb'))
