"""2.546 step 3: the BOX level. BASE against each shifted arm, from the extracted pickles (STAGED GATHER rows, no page read).
    python3 boxes.py PKLDIR > boxes.json   (summary printed to stderr)
A box is matched by place and overlap on the page, never by id: both boxes inflated by INFL px (the crop moved by at most 2 px) then IoU."""
import json, pickle, sys, pathlib, collections, random
import numpy as np
PKL = pathlib.Path(sys.argv[1])
INFL = 1.5
IOU = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
PLATES = {"litolff": ["xp1", "xm1", "xp2"], "brahms": ["xp1", "xm1", "xp2"]}
UNMATCHABLE = {"staff", "brace"}

def fam(b):
    c, cat = b["cls"], b["cat"]
    if cat == "structural":
        return {"ledgerLine": "ledger", "slur": "arc", "tie": "arc", "beam": "beam", "augmentationDot": "dot", "staff": "staff", "brace": "staff"}.get(c, "structural")
    if cat == "ornament":
        return {"arpeggiato": "arpeggiato", "fermataAbove": "fermata"}.get(c, "articulation" if c.startswith("artic") else "ornament")
    if cat in ("stem", "flag"):
        return "stem/flag"
    return cat or "other"

def page_of(b):
    return int(b["subject"].split("/")[1])

def arr(bs):
    return np.array([b["box"] for b in bs], dtype=float).reshape(-1, 4)

def iou_matrix(A, B, infl=INFL):
    A = A + np.array([-infl, -infl, infl, infl]); B = B + np.array([-infl, -infl, infl, infl])
    x0 = np.maximum(A[:, None, 0], B[None, :, 0]); y0 = np.maximum(A[:, None, 1], B[None, :, 1])
    x1 = np.minimum(A[:, None, 2], B[None, :, 2]); y1 = np.minimum(A[:, None, 3], B[None, :, 3])
    inter = np.clip(x1 - x0, 0, None) * np.clip(y1 - y0, 0, None)
    aa = ((A[:, 2] - A[:, 0]) * (A[:, 3] - A[:, 1]))[:, None]; ab = ((B[:, 2] - B[:, 0]) * (B[:, 3] - B[:, 1]))[None, :]
    return inter / (aa + ab - inter + 1e-9), inter / aa  # IoU, share of A inside B

def classify(A_boxes, B_boxes, shift=0.0):
    """For each box of A (arm), what is there in B (BASE): same / relabel / inside / new."""
    out = [None] * len(A_boxes)
    pages = sorted(set(page_of(b) for b in A_boxes))
    for p in pages:
        ia = [i for i, b in enumerate(A_boxes) if page_of(b) == p]
        jb = [j for j, b in enumerate(B_boxes) if page_of(b) == p]
        if not ia:
            continue
        A = arr([A_boxes[i] for i in ia]) + np.array([shift, 0, shift, 0])
        if not jb:
            for i in ia: out[i] = ("new", None)
            continue
        B = arr([B_boxes[j] for j in jb])
        I, inside = iou_matrix(A, B)
        for r, i in enumerate(ia):
            a = A_boxes[i]
            same = other = None
            best_same = 0; best_other = 0; other_cls = None; in_cls = None; best_in = 0
            for c, j in enumerate(jb):
                b = B_boxes[j]
                v = I[r, c]
                if b["cls"] == a["cls"]:
                    if v > best_same: best_same = v
                elif b["cls"] not in UNMATCHABLE or a["cls"] in UNMATCHABLE:
                    if v > best_other: best_other, other_cls = v, b["cls"]
                if b["cls"] not in UNMATCHABLE and b["cls"] != a["cls"] and inside[r, c] >= 0.5 and inside[r, c] > best_in:
                    best_in, in_cls = inside[r, c], b["cls"]
            if best_same >= IOU: out[i] = ("same", None)
            elif best_other >= IOU: out[i] = ("relabel", other_cls)
            elif in_cls and a["cls"] not in UNMATCHABLE: out[i] = ("inside", in_cls)
            else: out[i] = ("new", None)
    return out

def cbin(c):
    for lo, hi, n in ((0.25, 0.30, "0.25-0.30"), (0.30, 0.40, "0.30-0.40"), (0.40, 0.50, "0.40-0.50"), (0.50, 0.70, "0.50-0.70"), (0.70, 9, "0.70+")):
        if lo <= c < hi: return n
    return "<0.25"

def ink_state(box, strokes):
    x0, y0, x1, y1 = box
    st = [s["state"] for s in strokes if s["box"] and x0 - 1 <= (s["box"][0] + s["box"][2]) / 2 <= x1 + 1 and y0 - 1 <= (s["box"][1] + s["box"][3]) / 2 <= y1 + 1
          and (s["box"][2] - s["box"][0]) < 3 * (x1 - x0 + 4) and (s["box"][3] - s["box"][1]) < 3 * (y1 - y0 + 4)]
    if not st: return "no_stroke"
    if all(s == "owned" for s in st): return "all_owned"
    if all(s == "unowned" for s in st): return "all_unowned"
    return "mixed"

res = {}
rng = random.Random(2546)
for plate, arms in PLATES.items():
    base = pickle.load(open(PKL / ("%s.base1.pkl" % plate), "rb"))
    Bb = base["boxes"]; strokes = base["strokes"]
    # strokes by page for speed
    for arm in arms:
        p = PKL / ("%s.%s.pkl" % (plate, arm))
        if not p.exists(): continue
        Ab = pickle.load(open(p, "rb"))["boxes"]
        cl = classify(Ab, Bb)            # arm vs BASE: what the arm has that BASE lacks
        cl_rev = classify(Bb, Ab)        # BASE vs arm: what the arm lost
        cl_disp = classify(Ab, Bb, shift=40.0)   # CONTROL: arm boxes displaced 40 px; must say 'new' for nearly all
        R = dict(n_base=len(Bb), n_arm=len(Ab))
        R["arm_vs_base"] = dict(collections.Counter(c[0] for c in cl))
        R["base_vs_arm"] = dict(collections.Counter(c[0] for c in cl_rev))
        R["control_displaced"] = dict(collections.Counter(c[0] for c in cl_disp))
        non_struct = lambda b: b["cls"] not in UNMATCHABLE
        # gained = new + relabel + inside, by family and confidence
        for kind in ("new", "relabel", "inside"):
            g = [(b, c) for b, c in zip(Ab, cl) if c[0] == kind and non_struct(b)]
            R["gained_" + kind] = dict(n=len(g), by_family=dict(collections.Counter(fam(b) for b, _ in g)),
                                       by_conf=dict(collections.Counter(cbin(b["conf"]) for b, _ in g)),
                                       by_family_conf={f: dict(collections.Counter(cbin(b["conf"]) for b, _ in g if fam(b) == f)) for f in sorted(set(fam(b) for b, _ in g))},
                                       by_reader=dict(collections.Counter(b["reader"] for b, _ in g)),
                                       median_conf=round(float(np.median([b["conf"] for b, _ in g])), 3) if g else None)
        newb = [b for b, c in zip(Ab, cl) if c[0] == "new" and non_struct(b)]
        R["gained_new_ink"] = dict(collections.Counter(ink_state(b["box"], [s for s in strokes if s["cell"].split("/")[1] == b["subject"].split("/")[1]]) for b in newb)) if len(newb) < 4000 else None
        R["gained_new_ink_by_family"] = {}
        for f in sorted(set(fam(b) for b in newb)):
            R["gained_new_ink_by_family"][f] = dict(collections.Counter(ink_state(b["box"], [s for s in strokes if s["cell"].split("/")[1] == b["subject"].split("/")[1]]) for b in newb if fam(b) == f))
        lost = [b for b, c in zip(Bb, cl_rev) if c[0] == "new" and non_struct(b)]
        R["lost_new"] = dict(n=len(lost), by_family=dict(collections.Counter(fam(b) for b in lost)), by_conf=dict(collections.Counter(cbin(b["conf"]) for b in lost)),
                             median_conf=round(float(np.median([b["conf"] for b in lost])), 3) if lost else None)
        # all-arm-box confidence distribution (what a gained box would look like if drawn at random from the arm)
        allconf = [b["conf"] for b in Ab if non_struct(b)]
        gconf = [b["conf"] for b in newb]
        R["arm_all_conf_median"] = round(float(np.median(allconf)), 3)
        R["gained_new_share_below_0.40"] = round(sum(1 for c in gconf if c < 0.40) / max(1, len(gconf)), 3)
        # SHUFFLE CONTROL (can fail): draw as many boxes at random from the arm's non-structural boxes of the same families; their share below 0.40
        shares = []
        byfam = collections.defaultdict(list)
        for b in Ab:
            if non_struct(b): byfam[fam(b)].append(b["conf"])
        for _ in range(1000):
            s = []
            for b in newb: s.append(rng.choice(byfam[fam(b)]))
            shares.append(sum(1 for c in s if c < 0.40) / max(1, len(s)))
        shares.sort()
        R["shuffle_share_below_0.40"] = dict(mean=round(sum(shares) / len(shares), 3), p5=round(shares[50], 3), p95=round(shares[949], 3), max=round(shares[-1], 3),
                                             real=R["gained_new_share_below_0.40"], n_ge_real=sum(1 for s in shares if s >= R["gained_new_share_below_0.40"]))
        # matched pairs: confidence change under the move (sd), same class
        res[(plate, arm)] = R
        # confidence agreement on same-class matches (needs a pairing; recompute by best IoU)
        out_pairs = []
        for p in sorted(set(page_of(b) for b in Ab)):
            ia = [i for i, b in enumerate(Ab) if page_of(b) == p and Ab[i]["cls"] not in UNMATCHABLE]; jb = [j for j, b in enumerate(Bb) if page_of(b) == p and Bb[j]["cls"] not in UNMATCHABLE]
            I, _ = iou_matrix(arr([Ab[i] for i in ia]), arr([Bb[j] for j in jb]))
            for r, i in enumerate(ia):
                best, bj = 0, None
                for c, j in enumerate(jb):
                    if Bb[j]["cls"] == Ab[i]["cls"] and I[r, c] > best: best, bj = I[r, c], j
                if best >= IOU: out_pairs.append(Ab[i]["conf"] - Bb[bj]["conf"])
        d = np.array(out_pairs)
        R["pair_dconf"] = dict(n=len(d), mean=round(float(d.mean()), 4), sd=round(float(d.std()), 4), p5=round(float(np.percentile(d, 5)), 3), p95=round(float(np.percentile(d, 95)), 3),
                               share_abs_lt_005=round(float((abs(d) < 0.05).mean()), 3)) if len(d) else None
        print(plate, arm, json.dumps(R)[:1800], file=sys.stderr, flush=True)
json.dump({"%s.%s" % k: v for k, v in res.items()}, sys.stdout, indent=1)
