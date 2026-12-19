import sys, numpy as np
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-aea7238d9621edd56")
from tools.omr.preprocessing import render_page
PDF = "/Users/seanjohnson/Desktop/ReEngrave/library/editions/mozart/symphony-40-in-g-minor-k550/mozart--symphony-40-in-g-minor-k550--barenreiter-neue-mozart-1957--imslp273434.pdf"
for p in (0, 6, 7):
    im = render_page(PDF, p, dpi=600)
    a = np.asarray(im.rgb if hasattr(im, "rgb") else im)
    g = a.mean(axis=2) if a.ndim == 3 else a
    np.save("bin_mozart_%d.npy" % p, g.astype(np.uint8)); print(p, g.shape, np.unique(g)[:5], len(np.unique(g)))
