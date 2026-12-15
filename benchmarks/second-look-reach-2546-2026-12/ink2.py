"""2.546 step 3b: did the BASE read leave the ink under a gained box UNCLAIMED?  Better test than boxes.py's centre-in-box: a BASE cv_stroke counts
as under the box when its box overlaps the gained box by >= 30% of the GAINED box's area (merged strokes are bigger than the box).  A stroke is OWNED /
CONTESTED / UNOWNED by BASE's own stroke_owner verdict of its cell.  The control that can fail: the same test on BASE's own detector boxes (which
have ink) and on the arm's boxes displaced 40 px (which mostly do not).
    python3 ink2.py PKLDIR > ink2.json"""
import json, sys, pickle, pathlib, collections
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib.util
spec = importlib.util.spec_from_file_location("boxlib", str(pathlib.Path(__file__).resolve().parent / "boxlib.py"))
BL = importlib.util.module_from_spec(spec); spec.loader.exec_module(BL)
PKL = pathlib.Path(sys.argv[1]); out = {}
def states(box, strokes_by_page, page):
    x0, y0, x1, y1 = box; a = max(1e-6, (x1 - x0) * (y1 - y0)); st = []
    for s in strokes_by_page[page]:
        sx0, sy0, sx1, sy1 = s["box"]
        iw, ih = min(x1, sx1) - max(x0, sx0), min(y1, sy1) - max(y0, sy0)
        if iw > 0 and ih > 0 and iw * ih >= 0.3 * a: st.append(s["state"])
    if not st: return "no_ink_under"
    if all(s == "owned" for s in st): return "all_claimed"
    if all(s == "unowned" for s in st): return "all_unclaimed"
    return "mixed"
for plate in ("litolff", "brahms"):
    base = pickle.load(open(PKL / ("%s.base1.pkl" % plate), "rb")); Bb = base["boxes"]
    sp = collections.defaultdict(list)
    for s in base["strokes"]:
        if s["box"]: sp[int(s["cell"].split("/")[1])].append(s)
    for arm in ("xp1",):
        Ab = pickle.load(open(PKL / ("%s.%s.pkl" % (plate, arm)), "rb"))["boxes"]
        cl = BL.classify(Ab, Bb)
        R = {}
        for kind in ("new", "relabel", "inside"):
            g = [b for b, c in zip(Ab, cl) if c[0] == kind and b["cls"] not in BL.UNMATCHABLE]
            R[kind] = {f: dict(collections.Counter(states(b["box"], sp, int(b["subject"].split("/")[1])) for b in g if BL.fam(b) == f)) for f in sorted(set(BL.fam(b) for b in g))}
            R[kind]["ALL"] = dict(collections.Counter(states(b["box"], sp, int(b["subject"].split("/")[1])) for b in g))
        same = [b for b, c in zip(Ab, cl) if c[0] == "same" and b["cls"] not in BL.UNMATCHABLE]
        R["CONTROL_boxes_BASE_also_holds"] = dict(collections.Counter(states(b["box"], sp, int(b["subject"].split("/")[1])) for b in same))
        R["CONTROL_by_family"] = {f: dict(collections.Counter(states(b["box"], sp, int(b["subject"].split("/")[1])) for b in same if BL.fam(b) == f)) for f in ("notehead", "rest", "accidental", "dot", "articulation", "arc", "beam", "ledger")}
        disp = [dict(b, box=[b["box"][0] + 40, b["box"][1], b["box"][2] + 40, b["box"][3]]) for b in same]
        R["CONTROL_same_boxes_displaced_40px"] = dict(collections.Counter(states(b["box"], sp, int(b["subject"].split("/")[1])) for b in disp))
        out["%s.%s" % (plate, arm)] = R
        print(plate, arm, json.dumps({k: R[k].get("ALL", R[k]) for k in R}), file=sys.stderr)
json.dump(out, sys.stdout, indent=1)
