"""Scratch: cache Litolff page binaries + per-staff line ys (page px) via the master cell map."""
import sys, pickle, time, numpy as np
sys.path.insert(0, '/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a6df1b353fd0b1dba')
from tools.omr.staged import cell_map as CM
S='/private/tmp/claude-501/s/885800263654/scratchpad/2444/'
pdf='/Users/seanjohnson/Desktop/ReEngrave/library/editions/beethoven/symphony-5-op67/beethoven--symphony-5-op67--henry-litolff-s-verlag-1870--imslp984073.pdf'
for p in [int(a) for a in sys.argv[1:]]:
    t=time.time()
    (pws,cells),=CM.load_prepared(pdf,[p])
    b=np.asarray(pws.page.binary)
    st=[]
    for c in cells:
        ls=getattr(c,'staff_line_ys_canonical',None); up=float(c.upscale_factor); bx=c.bbox_page_px
        if not ls: continue
        st.append(dict(bbox=[float(v) for v in bx], lines=[bx[1]+y/up for y in ls], sp=(ls[-1]-ls[0])/(len(ls)-1)/up))
    np.save(S+'p%d.npy'%p, b.astype(np.uint8))
    pickle.dump(st, open(S+'p%d.cells.pkl'%p,'wb'))
    print(p, b.shape, b.dtype, b.max(), len(st), round(time.time()-t,1), flush=True)
