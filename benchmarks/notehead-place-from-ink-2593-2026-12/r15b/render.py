import sys, glob, os, numpy as np
sys.path.insert(0, ".")
from tools.omr.preprocessing import render_page
D = "/private/tmp/claude-501/s/939606582134/scratchpad/r15b/bin/"; P = "/private/tmp/claude-501/s/939606582134/scratchpad/probe-S/"
pdf = {'litolff': glob.glob('library/editions/beethoven/symphony-5-op67/*imslp984073.pdf')[0], 'brahms': glob.glob('library/editions/brahms/symphony-1-op68/*imslp317803.pdf')[0]}
for plate, pgs in (("litolff", [1, 2, 4, 6, 8, 9, 10, 11, 16]), ("brahms", [0, 4, 5, 8, 12, 14, 19, 25])):
    for p in pgs:
        f = "bin_%s_%d.npy" % (plate, p)
        if os.path.exists(P + f): os.symlink(P + f, D + f) if not os.path.exists(D + f) else None; continue
        im = render_page(pdf[plate], p, dpi=600); np.save(D + f, im.binary.astype(np.uint8)); print(plate, p, im.binary.shape, flush=True)
