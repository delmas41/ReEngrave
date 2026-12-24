"""L2631 r4 STEP B driver (read-only): round 3's placing with step A's head count and head rows given. usage: s4.py fs|bra TAG
STEPA_TAG = the step-A measure file tag (m.{PL}.{STEPA_TAG}.json)."""
import json, sys, os, collections
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r2")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r3")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r4")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r5")
import numpy as np
import finder5 as F
import count5 as C4
import inkkind as IK
import s3helper
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG = sys.argv[1], sys.argv[2]
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}, "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
r3 = json.load(open(f"{L}/r3/run.{PL}.fin.json"))
A = json.load(open(f"{L}/r4/m.{PL}.{os.environ.get('STEPA_TAG', 't')}.json") if PL != "nov" else open(f"{L}/r5/m.nov.json"))
key = lambda r: (r["page"], r["sys"], r["staff"], r["cell"], r.get("t"), r.get("his"), str(r["box"]))
AM = {key(a): a for a in A}
import pickle
CP = f"{L}/r4/cache.{PL}.pkl"
if os.path.exists(CP): F.CACHE.update(pickle.load(open(CP, 'rb')))
out = []
for p in sorted(set(r["page"] for r in r3)):
    z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"])
    B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    d = pf[PF[p]]; sz0 = s3helper.sizes(d, p)
    for r in r3:
        if r["page"] != p or not r.get("box"): continue
        st = d["pages"][str(p)]["staves"].get(f"staff/{p}/{r['sys']}/{r['staff']}")
        if not st: continue
        a = AM.get(key(r))
        m = a["m"] if a else {}
        n, why, stack = C4.heads_of(m) if m else (None, "cannot:no_step_a", [])
        enc_ = IK.enclosed(B, m) if m else None; ik_ = IK.kind_of(enc_)
        if os.environ.get("R5_KIND", "0") == "1" and n is not None and ik_ is not None and ik_ != r["kind"]:
            # r5 step 4: black or hollow from the head's own ink; where the ink and the record's type disagree: cannot tell
            f = dict(ok=False, why="kind:ink_" + ik_ + "_record_" + r["kind"])
        elif n is None:
            f = dict(ok=False, why="count_" + why)
        else:
            D = m["D"]; given = []
            for (y0, y1, k) in stack:
                ya_, yb_ = y0 - D // 2, y1 + D // 2
                step = (yb_ - ya_ + 1) / float(k)
                for j in range(k): given.append((ya_ + j * step, ya_ + (j + 1) * step - 1))
            F.GIVEN = given
            sz = dict(sz0, key=(p, tuple(r["box"]), r["side"], "r4"), kind=r["kind"])
            try:
                f = F.find(B, r["box"], st["staff_lines"], r["side"], sz)
            except Exception as e:
                f = dict(ok=False, why="error:" + repr(e)[:100])
            F.GIVEN = None
            f["stepA_n"] = n
        f["enc"] = enc_; f["ink_kind"] = ik_
        out.append(dict({k_: r.get(k_) for k_ in ("page", "sys", "staff", "cell", "t", "his", "got", "lab", "where", "box", "type", "kind", "side",
                                               "clef_used", "q_his", "q_ours", "his_mass", "ours", "ours_pos", "rg")}, f=f, f3=r["f"], hc=a["hc"] if a else None, m=m))
    print(p, len(out), file=sys.stderr, flush=True)
    del B, z
pickle.dump(F.CACHE, open(CP, "wb"))
json.dump(out, open(f"{L}/r5/run.{PL}.{TAG}.json", "w"), default=float)
