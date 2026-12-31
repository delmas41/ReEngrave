import sys,pathlib,pickle; sys.path.insert(0,'/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a9d7314a401c88bc4')
from tools.omr.staged import cell_map as CM, claim_readout as CR
S='/private/tmp/claude-501/s/856574397030/scratchpad/'
P={'lit':('editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp575951.pdf',[1,2,3,5,7,8,9]),'bra':('editions/brahms/symphony-1-op68/brahms--symphony-1-op68--breitkopf-hartel-brahms--imslp317803.pdf',[1,4,5,14,19])}
out={}
for k,(pdf,pgs) in P.items():
    for pg in pgs:
        root=CM.ROOT_DEFAULT if k=='bra' else pathlib.Path(S+('probeEH/cm' if pg>=7 else 'probeEF/cellmaps'))
        (pws,cells),=CM.load_prepared(CR.LIB/pdf,[pg],root=root)
        loc={};cnt={}
        for s in pws.staves: loc[s.staff_index]=(s.system_index,cnt.get(s.system_index,0)); cnt[s.system_index]=cnt.get(s.system_index,0)+1
        for c in cells:
            y0=c.bbox_page_px[1]; out[(k,pg)+loc[c.staff_index]+(c.measure_index,)]=[y0+v/c.upscale_factor for v in c.staff_line_ys_canonical]
        print(k,pg,len(cells),flush=True)
pickle.dump(out,open(S+'probeEH/cl.pkl','wb'))
