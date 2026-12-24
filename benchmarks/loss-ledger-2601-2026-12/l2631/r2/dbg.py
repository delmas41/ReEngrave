import json, sys, gc, os
sys.path.insert(0, "/Users/seanjohnson/Desktop/ReEngrave/.claude/worktrees/agent-a09cc9245e3b9c6b2"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, cv2, importlib
from tools.omr import preprocessing as PP
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG, SEL = sys.argv[1], sys.argv[2], sys.argv[3]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 3
MOD = os.environ.get("MOD", "finder2"); F = importlib.import_module(MOD)
exec(open(L + "/r2/s2.py").read().split("out = []")[0].split("import finder2 as F")[1].replace('PL = sys.argv[1]; TAG = sys.argv[2] if len(sys.argv) > 2 else "v1"', ""))
run = json.load(open(f"{L}/r2/run.{PL}.{TAG}.json"))
sel = [r for r in run if eval(SEL, {}, dict(r=r, f=r["f"]))][:N]
for p in sorted(set(r["page"] for r in sel)):
    d = pf[PF[p]]; pi = PP.render_page(d["pdf"], p, d["dpi"]); g = cv2.cvtColor(pi.rgb, cv2.COLOR_RGB2GRAY); del pi
    _t, bw = cv2.threshold(g, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU); B = bw < 128
    for r in sel:
        if r["page"] != p: continue
        st = d["pages"][str(p)]["staves"][f"staff/{p}/{r['sys']}/{r['staff']}"]["staff_lines"]
        sz = dict(sizes(p), kind=r["kind"])
        f = F.find(B, r["box"], st, r["side"], sz, debug=True)
        print(p, r["where"], r["his"], r["kind"], r["side"], "q_his", r["q_his"], {k: v for k, v in f.items() if k != "prof"})
        x0, y0, x1, y1 = r["box"]
        rows = list(range(int(f.get("edge", y0)) - 3 * int(sz["lt"]), int(f.get("edge", y0)) + 1)) if False else None
        prof = f.get("prof") or ""
        [print("   ", i // 4, int(f["rows0"]) + (-1 if r["side"]=="above" else 1) * (i // 4), prof[i:i + 4]) for i in range(0, len(prof), 4)]
