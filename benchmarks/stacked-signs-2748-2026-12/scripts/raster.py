import numpy as np,sys,pathlib,PIL.Image
sys.path.insert(0,'.')
from tools.omr.staged import cell_map as CM, claim_readout as CR
P={'lit':('editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf',[7,8,9]),
   'bra':('editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf',[1,4,5,14,19])}
O=pathlib.Path('/private/tmp/claude-501/s/856574397030/scratchpad/probeEH/ras'); O.mkdir(exist_ok=True)
from tools.omr.staged import sign_before_note_ink as SB
for k,(pdf,pgs) in P.items():
    for pg in pgs:
        root=pathlib.Path('/private/tmp/claude-501/s/856574397030/scratchpad/probeEH/cm') if k=='lit' else CM.ROOT_DEFAULT
        try: r=CM.load_prepared(CR.LIB/pdf,[pg],root=root)
        except Exception as e:
            print('fallback',k,pg,type(e).__name__,str(e)[:100]); r=CM.load_prepared(CR.LIB/pdf,[pg])
        (pws,cells),=r
        ink=np.asarray(pws.page.binary)>0
        if ink.mean()>.5: ink=~ink
        try: st=SB.staff_line_ink(ink,cells)
        except Exception as e: st=np.zeros_like(ink); print('nostaff',e)
        g=getattr(pws.page,'gray',None)
        np.savez_compressed(O/f'{k}{pg}.npz',ink=ink,staff=st); print(k,pg,ink.shape,round(ink.mean(),3),g is not None,flush=True)
