"""L2631 r3: render each truth page once and keep its binarised raster (packed bits) in the scratchpad, so dry runs take seconds.
usage: raster.py fs|bra|nov"""
import json, sys, gc, os
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a17c11b09f6b9e8e1")
import numpy as np, cv2
from tools.omr import preprocessing as PP
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL = sys.argv[1]
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"},
      "nov": {4: "nov", 5: "nov"}}[PL]
os.makedirs(f"{L}/r3/ras", exist_ok=True)
for p, k in sorted(PF.items()):
    out = f"{L}/r3/ras/{PL}.p{p}.npz"
    if os.path.exists(out): continue
    d = json.load(open(f"{L}/pf.{k}.json"))
    pi = PP.render_page(d["pdf"], p, d["dpi"]); gray = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY); del pi; gc.collect()
    _t, bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    np.savez_compressed(out, bits=np.packbits(bw < 128), shape=np.array(bw.shape), gray=gray)
    print(p, bw.shape, flush=True); del gray, bw; gc.collect()
