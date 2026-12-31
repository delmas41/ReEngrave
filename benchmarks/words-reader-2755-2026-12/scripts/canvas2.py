import sys,pickle,pathlib,numpy as np
from tools.omr.staged import claim_readout as C
P=pathlib.Path('/Users/seanjohnson/Desktop/ReEngrave/library/_manager-reads-1231/probeEL')
n,pages,root=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],pathlib.Path(sys.argv[3])
src=[d for d in P.glob('claim-readout-slices-%s*'%n)][0]
r=C.run_ink(str(src),pages,keep_canvas=True,cm_root=root)
for p,c in r['canvases'].items():
    np.savez_compressed(P/('canvas.%s.p%d.npz'%(n,p)),ink=c.ink,fam=c.fam,led=c.led,afam=c.afam,weak=c.weak,pfam=c.pfam,staff=c.staff,incell=c.incell)
print(C.FINE_KINDS)
