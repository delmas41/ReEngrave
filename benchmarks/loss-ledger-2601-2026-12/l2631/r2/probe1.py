import json, sys, os
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a09cc9245e3b9c6b2"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2
from tools.omr import preprocessing as PP
from inklib import vrun
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
d = json.load(open(f"{L}/pf.f013.json")); pi = PP.render_page(d["pdf"], 1, d["dpi"]); g = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY)
_t, bw = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); B = bw < 128
for y in range(5640, 5656):
    print(y, "".join(("#" if vrun(B, y, x)[0] > 17 else "x") if B[y, x] else "." for x in range(3380, 3480)))
