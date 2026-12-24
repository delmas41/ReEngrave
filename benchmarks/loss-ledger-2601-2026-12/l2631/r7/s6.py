"""L2631 r4 STEP B driver (read-only): round 3's placing with step A's head count and head rows given. usage: s4.py fs|bra TAG
STEPA_TAG = the step-A measure file tag (m.{PL}.{STEPA_TAG}.json)."""
import json, sys, os, collections
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r2")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r3")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r4")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r5")
sys.path.insert(0, "/private/tmp/claude-501/s/939606582134/scratchpad/l2631/r7")
import numpy as np
import finder6 as F
import count6 as C4
import inkkind as IK
import s3helper
from inklib import vrun
L = "/private/tmp/claude-501/s/939606582134/scratchpad/l2631"
PL, TAG = sys.argv[1], sys.argv[2]
PF = {"fs": {1: "f013", 3: "f013", 2: "f0259", 5: "f0259", 9: "f0259", 7: "f078", 8: "f078"}, "bra": {1: "br014", 4: "br014"}, "nov": {4: "nov", 5: "nov"}}[PL]
pf = {k: json.load(open(f"{L}/pf.{k}.json")) for k in set(PF.values())}
r3 = json.load(open(f"{L}/r3/run.{PL}.fin.json"))
A = json.load(open(f"{L}/r4/m.{PL}.{os.environ.get('STEPA_TAG', 't')}.json") if PL != "nov" else open(f"{L}/r5/m.nov.json"))
key = lambda r: (r["page"], r["sys"], r["staff"], r["cell"], r.get("t"), r.get("his"), str(r["box"]))
AM = {key(a): a for a in A}
import pickle
CP = f"{L}/r7/cache.{PL}.{os.environ.get('CTAG', 'a')}.pkl"
if os.path.exists(CP): F.CACHE.update(pickle.load(open(CP, 'rb')))
out = []
for p in sorted(set(r["page"] for r in r3)):
    z = np.load(f"{L}/r3/ras/{PL}.p{p}.npz"); shp = tuple(z["shape"])
    B = np.unpackbits(z["bits"])[:shp[0] * shp[1]].reshape(shp).astype(bool)
    d = pf[PF[p]]; sz0 = s3helper.sizes(d, p)
    for r in r3:
        if r["page"] != p or not r.get("box"): continue
        if os.environ.get("SEL") and not eval(os.environ["SEL"], {}, dict(r=r)): continue
        st = d["pages"][str(p)]["staves"].get(f"staff/{p}/{r['sys']}/{r['staff']}")
        if not st: continue
        a = AM.get(key(r))
        m = a["m"] if a else {}
        if m and "touch" in m and os.environ.get("R6_LINEGAP", "0") == "1":
            # r6: two heads touch where their OWN ink meets; a gap filled only because a ledger (or staff) line runs between them --
            # a stroke reaching out past the head's side on both sides (or one side, the stem standing at the other) -- is not the
            # heads touching (a fourth on Litolff's tall heads touches the line between, Bassoons 79). Such a pair is not chained.
            m = dict(m); m["touch"] = [list(t) for t in m["touch"]]
            hl_, hr_ = int(np.floor(m["hl"])), int(np.ceil(m["hr"])); lt_ = m["lt"]; H_ = m["H"]
            def stemcol(x):
                return any(0 <= xx < B.shape[1] and B[int(m["ya"]), xx] and vrun(B, int(m["ya"]), xx)[0] > 1.5 * H_ for xx in (x - 1, x, x + 1)) if m.get("ya") is not None else False
            def out_ink(y, x0, d):
                # thin ink (no thicker than two lines) out past the head's side; the stem's own columns are passed over
                for k in range(2, int(2 * lt_) + 3):
                    x = x0 + d * k
                    if not (0 <= x < B.shape[1]) or not B[y, x]: continue
                    L_ = vrun(B, y, x)[0]
                    if L_ <= 2 * lt_ + 1: return True
                return False
            st_l = any(0 <= x < B.shape[1] and max(vrun(B, y_, x)[0] for y_ in range(int(m["ya"]), int(m["yb"]) + 1, 3)) > 1.5 * H_ for x in range(hl_ - 2, hl_ + 4)) if m.get("ya") is not None else False
            st_r = any(0 <= x < B.shape[1] and max(vrun(B, y_, x)[0] for y_ in range(int(m["ya"]), int(m["yb"]) + 1, 3)) > 1.5 * H_ for x in range(hr_ - 3, hr_ + 3)) if m.get("ya") is not None else False
            C_ = m["cores"]
            for j in range(len(C_) - 1):
                if m["touch"][j][0] != 0: continue
                for y in range(C_[j][1] + 1, C_[j + 1][0]):
                    lft = out_ink(y, hl_, -1); rgt = out_ink(y, hr_, 1)
                    if lft or rgt:      # Sean 2026-10-01/05: the line must touch the head's ink -- on either side is enough
                        m["touch"][j][0] = -1; break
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
            patch = None
            if os.environ.get("R7_OWNFIRST", "0") == "1":
                # r7 (Sean's guess, ownership before placement): the gap's ink past THIS head, on the neighbouring staff's half of the
                # gap, is the neighbour's -- whitened in the finder's window before the head is read (stems kept); restored after.
                import own7lib as OL
                patch = OL.whiten_neighbour(B, r, st, m, d["pages"][str(p)]["staves"], p)
            sz = dict(sz0, key=(p, tuple(r["box"]), r["side"], "r6"), kind=r["kind"])
            try:
                f = F.find(B, r["box"], st["staff_lines"], r["side"], sz)
            except Exception as e:
                import traceback; traceback.print_exc() if os.environ.get("TB") else None; f = dict(ok=False, why="error:" + repr(e)[:100])
            F.GIVEN = None
            if patch is not None: OL.restore(B, patch); f["ownfirst_px"] = patch[-1]
            f["stepA_n"] = n
        f["enc"] = enc_; f["ink_kind"] = ik_
        out.append(dict({k_: r.get(k_) for k_ in ("page", "sys", "staff", "cell", "t", "his", "got", "lab", "where", "box", "type", "kind", "side",
                                               "clef_used", "q_his", "q_ours", "his_mass", "ours", "ours_pos", "rg")}, f=f, f3=r["f"], hc=a["hc"] if a else None, m=m))
    print(p, len(out), file=sys.stderr, flush=True)
    del B, z
pickle.dump(F.CACHE, open(CP, "wb"))
json.dump(out, open(f"{L}/r7/run.{PL}.{TAG}.json", "w"), default=float)
