"""2.546 step 6: would LOWERING THE CONFIDENCE FLOOR give the same boxes?  What the saved records can and cannot say.
    python3 floor.py PKLDIR > floor.json
The records hold no box under the production floor 0.25 (except the guided rescue rows, 0.10-0.25, notehead/rest only, bars with no head).  So the test is
indirect, from the four passes (BASE, +1, -1, +2): a box the +1 pass holds and BASE lacks is 'BASE below the floor' if the other shifted passes ALSO hold it
(BASE is the odd one out) and its confidence sits within the pass-to-pass noise of the floor; it is a different animal if only +1 holds it."""
import json, sys, pickle, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib.util
spec = importlib.util.spec_from_file_location("boxlib", str(pathlib.Path(__file__).resolve().parent / "boxlib.py"))
BL = importlib.util.module_from_spec(spec); spec.loader.exec_module(BL)
PKL = pathlib.Path(sys.argv[1])
CORE = {"notehead", "rest", "accidental", "dot", "arc", "articulation", "clef", "dynamic", "fermata", "time_sig_digit"}
out = {}
for plate in ("litolff", "brahms"):
    S = {a: [b for b in pickle.load(open(PKL / ("%s.%s.pkl" % (plate, a)), "rb"))["boxes"] if b["cls"] not in BL.UNMATCHABLE] for a in ("base1", "xp1", "xm1", "xp2")}
    def inn(X, Y):
        """boxes of X with a same-class box in Y"""
        return [c[0] == "same" for c in BL.classify(X, Y)]
    R = {}
    for core_only in (False, True):
        sel = (lambda b: BL.fam(b) in CORE) if core_only else (lambda b: True)
        P = {a: [b for b in S[a] if sel(b)] for a in S}
        key = "core" if core_only else "all"
        # gained by +1 (not in BASE): present in -1? in +2?
        inB = {a: inn(P[a], P["base1"]) for a in ("xp1", "xm1", "xp2")}
        g = [i for i, s in enumerate(inB["xp1"]) if not s]
        in_m = inn([P["xp1"][i] for i in g], P["xm1"]); in_p2 = inn([P["xp1"][i] for i in g], P["xp2"])
        both = sum(1 for a, b in zip(in_m, in_p2) if a and b); either = sum(1 for a, b in zip(in_m, in_p2) if a or b)
        # BASE-only boxes (lost in +1): present in -1? +2?
        inP1 = inn(P["base1"], P["xp1"]); lo = [i for i, s in enumerate(inP1) if not s]
        lm = inn([P["base1"][i] for i in lo], P["xm1"]); lp = inn([P["base1"][i] for i in lo], P["xp2"])
        # stable baseline: boxes in BASE and +1: present in -1?
        st = [i for i, s in enumerate(inP1) if s]
        sm = inn([P["base1"][i] for i in st], P["xm1"])
        conf_g = np.array([P["xp1"][i]["conf"] for i in g])
        # union growth: distinct boxes not in BASE after adding +1, then -1, then +2 (dedupe by same-class IoU)
        grown = []
        have = list(P["base1"]); added = []
        for a in ("xp1", "xm1", "xp2"):
            new = [b for b, s in zip(P[a], inn(P[a], have)) if not s]
            added.append(len(new)); have = have + new
        R[key] = dict(n_gained_by_p1=len(g), also_in_m1=round(sum(in_m) / len(g), 3), also_in_p2=round(sum(in_p2) / len(g), 3), in_both=round(both / len(g), 3), in_either=round(either / len(g), 3),
                      base_only_n=len(lo), base_only_in_m1=round(sum(lm) / max(1, len(lo)), 3), base_only_in_p2=round(sum(lp) / max(1, len(lo)), 3),
                      stable_in_m1=round(sum(sm) / len(st), 3),
                      gained_conf_pct={p: round(float(np.percentile(conf_g, p)), 3) for p in (10, 25, 50, 75, 90)},
                      gained_share_conf_lt_045=round(float((conf_g < 0.45).mean()), 3), gained_share_conf_ge_050=round(float((conf_g >= 0.50).mean()), 3),
                      union_growth_new_boxes_after_each_added_pass=added)
        # persistence by confidence band of gained boxes: are the high-confidence ones real in the other passes?
        bands = {}
        for lo_, hi_ in ((0.25, 0.30), (0.30, 0.40), (0.40, 0.50), (0.50, 9)):
            idx = [k for k, i in enumerate(g) if lo_ <= P["xp1"][i]["conf"] < hi_]
            if idx: bands["%.2f-%.2f" % (lo_, min(hi_, 1.0))] = dict(n=len(idx), in_either_other_pass=round(sum(1 for k in idx if in_m[k] or in_p2[k]) / len(idx), 3))
        R[key]["persistence_by_conf"] = bands
    out[plate] = R
    print(plate, json.dumps(R)[:1500], file=sys.stderr, flush=True)
json.dump(out, sys.stdout, indent=1)
