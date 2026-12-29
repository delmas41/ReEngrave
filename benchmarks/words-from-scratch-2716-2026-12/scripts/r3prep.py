"""round 3: page pictures (raw, staff lines out), staves and bars of a NEW score, two pages a process. usage: r3prep.py PL P P"""
import sys,os,time,pickle,shutil
for k in [k for k in os.environ if k.startswith('OMR_')]: del os.environ[k]
import numpy as np,cv2,glob
from tools.omr.staged.pipeline import prepare_pages
from panel import nolines
L='/private/tmp/claude-501/s/939606582134/scratchpad/l2716'; ED='/Users/seanjohnson/Desktop/ReEngrave/library/editions'
PDF={'dvo':glob.glob(ED+'/**/*simrock-1888--imslp174094.pdf',recursive=True)[0],'sai':glob.glob(ED+'/**/*symphony-2-op55--durand-1878--imslp21419.pdf',recursive=True)[0]}
if __name__=='__main__':
    pl=sys.argv[1]
    for p in map(int,sys.argv[2:]):
        o=f'{L}/r2/mv/{pl}.p{p}'
        if os.path.exists(o+'.pkl') or os.path.exists(o+'.bad'): continue
        if shutil.disk_usage('/System/Volumes/Data').free<35e9: sys.exit('disk')
        t=time.time()
        try: (pws,cells),=list(prepare_pages(PDF[pl],[p],dpi=600))
        except Exception as e: open(o+'.bad','w').write(repr(e)); print(pl,p,'BAD',repr(e)[:200],flush=True); continue
        g=pws.page.rgb if pws.page.rgb.ndim==2 else cv2.cvtColor(pws.page.rgb,cv2.COLOR_BGR2GRAY)
        d=dict(staves=[dict(i=s.staff_index,sys=s.system_index,lines=[float(y) for y in getattr(s,'line_ys',None) or [s.top_y,s.bottom_y]],top=s.top_y,bottom=s.bottom_y,x0=s.x_start,x1=s.x_end,sp=s.line_spacing_px) for s in pws.staves],shape=g.shape,words=[],cells=[(c.staff_index,c.measure_index,[int(v) for v in c.bbox_page_px]) for c in cells if getattr(c,'bbox_page_px',None)])
        t1=time.time()
        if d['staves']:
            d['ink']=pws.page.binary==0; k=nolines(d,[300,0,g.shape[1],g.shape[0]]); rm=d['ink']&~k; N=g.copy(); N[cv2.dilate(rm.astype(np.uint8),np.ones((3,1),np.uint8)).astype(bool)&~k]=255; del d['ink']
        else: N=g
        cv2.imwrite(o+'.R.png',g); cv2.imwrite(o+'.N.png',N)
        for q in 'RN':
            if not os.path.lexists(f'{L}/r2/{pl}.p{p}.{q}.png'): os.symlink(f'{o}.{q}.png',f'{L}/r2/{pl}.p{p}.{q}.png')
        pickle.dump(d,open(o+'.pkl','wb')); print(pl,p,'staves',len(d['staves']),'bars',len(d['cells']),'dark %.3f'%((g<128).mean()),round(t1-t),round(time.time()-t),flush=True)
