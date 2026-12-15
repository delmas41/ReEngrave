"""2.546 step 6b: a PREDICTION that can fail.  If gained boxes are only boxes whose BASE twin sat just under the 0.25 floor, then
 (1) the pass-to-pass confidence noise sigma, measured on pairs far from the floor (both >= 0.45, so no truncation), predicts how many boxes of
     the arm have a BASE twin below 0.25: sum over the arm's boxes of Phi((0.25 - c)/sigma);
 (2) that sum must match the observed count of arm boxes with NO box of any class in BASE (class flips are another cause and are excluded).
    python3 floor2.py PKLDIR > floor2.json"""
import json, sys, pickle, pathlib, math
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib.util
spec = importlib.util.spec_from_file_location("boxlib", str(pathlib.Path(__file__).resolve().parent / "boxlib.py"))
BL = importlib.util.module_from_spec(spec); spec.loader.exec_module(BL)
PKL = pathlib.Path(sys.argv[1]); out = {}
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
for plate in ("litolff", "brahms"):
    B = [b for b in pickle.load(open(PKL / ("%s.base1.pkl" % plate), "rb"))["boxes"] if b["cls"] not in BL.UNMATCHABLE and b["reader"] == "detector"]
    for arm in ("xp1", "xm1", "xp2"):
        A = [b for b in pickle.load(open(PKL / ("%s.%s.pkl" % (plate, arm)), "rb"))["boxes"] if b["cls"] not in BL.UNMATCHABLE and b["reader"] == "detector"]
        cl = BL.classify(A, B)
        # pairs by best same-class IoU
        pairs = []
        for p in sorted(set(BL.page_of(b) for b in A)):
            ia = [i for i, b in enumerate(A) if BL.page_of(b) == p]; jb = [j for j, b in enumerate(B) if BL.page_of(b) == p]
            I, _ = BL.iou_matrix(BL.arr([A[i] for i in ia]), BL.arr([B[j] for j in jb]))
            for r, i in enumerate(ia):
                best, bj = 0, None
                for c, j in enumerate(jb):
                    if B[j]["cls"] == A[i]["cls"] and I[r, c] > best: best, bj = I[r, c], j
                if best >= BL.IOU: pairs.append((A[i]["conf"], B[bj]["conf"], A[i]["cls"]))
        far = np.array([a - b for a, b, _ in pairs if min(a, b) >= 0.45])
        sig = float(far.std()); mu = float(far.mean())
        # sigma may depend on the class family; use pooled; also report per-family sigma for the families that gain most
        pred_all = sum(Phi((0.25 - (b["conf"] - mu)) / sig) for b in A)
        nonew = [b for b, c in zip(A, cl) if c[0] == "new"]
        obs_new = len(nonew)
        # by band
        bands = {}
        for lo, hi in ((0.25, 0.30), (0.30, 0.40), (0.40, 0.50), (0.50, 9)):
            pred = sum(Phi((0.25 - (b["conf"] - mu)) / sig) for b in A if lo <= b["conf"] < hi)
            obs = sum(1 for b in nonew if lo <= b["conf"] < hi)
            bands["%.2f-%.2f" % (lo, min(hi, 1))] = dict(arm_boxes=sum(1 for b in A if lo <= b["conf"] < hi), predicted_twin_below_floor=round(pred, 1), observed_no_box_at_all=obs)
        out["%s.%s" % (plate, arm)] = dict(sigma=round(sig, 4), mu=round(mu, 4), n_far_pairs=len(far), predicted=round(pred_all, 1), observed_no_box_of_any_class=obs_new, bands=bands)
        print(plate, arm, json.dumps(out["%s.%s" % (plate, arm)]), file=sys.stderr, flush=True)
json.dump(out, sys.stdout, indent=1)
