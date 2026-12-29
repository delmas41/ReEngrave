"""r3read.py WHICH PL...: read pages and save each (r3/read/<WHICH>.<pl>.p<N>.pkl). WHICH = V (Apple raw tiles 100%), T (Tesseract raw page 50%), G (Tesseract lines out, gaps 75%). frozen settings of round 2"""
import sys,os,glob,re,pickle,time
from opt import run,L,staves
A=dict(V=('R','tile',1,'vis'),T=('R','full',.5,'tes'),G=('N','gap',.75,'tes')); os.makedirs(L+'/r3/read',exist_ok=True); w=sys.argv[1]; t0=time.time(); n=0
for pl in sys.argv[2:]:
    for f in sorted(glob.glob(f'{L}/r2/mv/{pl}.p*.pkl'),key=lambda f:int(re.search(r'p(\d+)\.pkl',f).group(1))):
        p=int(re.search(r'p(\d+)\.pkl',f).group(1)); o=f'{L}/r3/read/{w}.{pl}.p{p}.pkl'
        if os.path.exists(o): continue
        if w=='G' and not staves(pl,p): r,t=[],0
        else: r,t,_=run(pl,p,*A[w])
        pickle.dump(dict(r=r,sec=t),open(o,'wb')); n+=1; print(w,pl,p,len(r),t,flush=True)
print('READDONE',w,n,round(time.time()-t0))
