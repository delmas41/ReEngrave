"""ROADMAP 2.476: the mechanism numbers for the leads (sliver beyond the sign along the rule; waist between two signs)."""
import sys, json
import numpy as np, cv2
sys.path.insert(0, "benchmarks/ink-joined-to-a-barline-2026-12"); sys.path.insert(0, ".")
import units as U, inklib as I, mechanism as M
L = json.load(open(I.SCR / "leads" / "leads.json"))
want = {"N4": 0, "N7": 0, "S11": 0}
cache = {}
for x in L:
    key = (x["plate"], x["page"])
    if key not in cache:
        cache.clear(); P = U.build(*key)[0]; cache[key] = (P, cv2.distanceTransform((~P.mi).astype(np.uint8), cv2.DIST_L2, 3))
    P, D = cache[key]
    pcs = x["pieces"]
    if x["tag"] in want:
        p = max(pcs[:3], key=lambda p: p["hug"])       # the piece hugging the claim
        print(x["tag"], "piece", p["bbox"], "hug", p["hug"], "px", p["px"], "w_sp", p["w_sp"], "h_sp", p["h_sp"], "sliver", M.sliver(P, D, p["bbox"]))
    if x["tag"] in ("N3", "N8", "N10", "N11"):
        # two signs: split the biggest piece in its two lobes by the 2 boxes the probe gave? use piece bbox halves along its long axis
        p = pcs[0]; b = p["bbox"]; sp = P.sp
        h = b[3] - b[1]; w = b[2] - b[0]
        if h >= 2.5 * w * 0.9:                      # tall piece: upper and lower sign
            A = [b[0], b[1], b[2], b[1] + 0.5 * h]; B = [b[0], b[1] + 0.5 * h, b[2], b[3]]
        else:
            A = [b[0], b[1], b[0] + 0.5 * w, b[3]]; B = [b[0] + 0.5 * w, b[1], b[2], b[3]]
        # centre-profile along the long axis of the piece
        sub = P.lab[b[1]:b[3] + 1, b[0]:b[2] + 1] == p["label"]
        prof = sub.sum(axis=1) if h >= w else sub.sum(axis=0)
        print(x["tag"], "piece", b, "w_sp", p["w_sp"], "h_sp", p["h_sp"], "profile(sp-steps)", [int(v) for v in prof[::max(1, int(sp // 4))]])
