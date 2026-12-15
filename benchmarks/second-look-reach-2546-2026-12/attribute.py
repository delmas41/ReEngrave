"""2.546 step 5: ATTRIBUTION. For each thing the +1/-1/+2 file writes or loses against BASE, is there a GAINED detector box (one BASE has no same-class box
for) in the window of the host it hangs on?  A union can only deliver what a gained box can reach: a gain with no gained box near it came from the
crop move reaching the CV readers (strokes, ink), which a union of boxes on the normal crop does not reproduce.
    python3 attribute.py WORK PKLDIR FILES_JSON > attribute.json
Window: the host's box grown by 1 staff space sideways and 2.5 up/down (ties/slurs: 6 spaces to the right).
Classes for a located item: HOST_BOX (a gained head/rest box on the host itself), SUPPORT (a gained ledger / accidental / beam / flag / arc / dot / articulation
box in the window), ONLY_LOST (BASE had boxes in the window that the arm lacks, and none gained: the arm gained BY DROPPING a box a union keeps),
SUPPORT_LA = the gained support box is a ledger line or accidental (the boxes that decide a pitch); NEITHER (no box differs in the window), NOT_LOCATED."""
import json, sys, pickle, pathlib, collections, random
from fractions import Fraction
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib.util
spec = importlib.util.spec_from_file_location("boxlib", str(pathlib.Path(__file__).resolve().parent / "boxlib.py"))
BL = importlib.util.module_from_spec(spec); spec.loader.exec_module(BL)
WORK, PKL, FILES = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), json.load(open(sys.argv[3]))
UNIT = {"litolff": 15.75, "brahms": 32.0}
ARMS = ["xp1", "xm1", "xp2"]
def written(x): return x is not None and x["verdict"] in ("right", "wrong")
def printed(r): return r["key"][0] != "extra" and "extra" not in r["key"][5]
def cell_of_key(k): return tuple(int(v) for v in k[1:5])
SUPPORT = {"ledger", "accidental", "beam", "stem/flag", "arc", "dot", "articulation"}
def hosts_at(hosts, cell, t):
    pre = "glyph/%d/%d/%d/%d/" % cell
    res = []
    for h in hosts:
        if (h.get("rg") or "").startswith(pre) and h.get("onset") is not None and t is not None:
            try:
                if Fraction(h["onset"]) == Fraction(t).limit_denominator(64): res.append(h)
            except (ValueError, ZeroDivisionError): pass
    return res
def locate(hosts, r, rec):
    if rec is None or rec.get("t") is None: return None
    hs = hosts_at(hosts, cell_of_key(r["key"]), rec["t"])
    k = r["key"][0]
    sub = r["key"][5]
    if k in ("pitch", "value", "tie"):
        pit = sub.split()[-1] if sub.startswith("beat") else None
        hs2 = [h for h in hs if h.get("pitch") in (pit, rec.get("got"))]
        hs = hs2 or hs
    elif k == "rest":
        hs = [h for h in hs if h.get("kind") == "rest"] or hs
    return hs[0] if hs else None
def window(h, plate, arc):
    u = UNIT[plate]; x0, y0, x1, y1 = h["box"]
    return (x0 - u, y0 - 2.5 * u, x1 + (6 * u if arc else u), y1 + 2.5 * u)
def inside(b, w):
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    return w[0] <= cx <= w[2] and w[1] <= cy <= w[3]
def attribute(h, plate, page, gained, lost, arc=False):
    if h is None: return "NOT_LOCATED"
    w = window(h, plate, arc)
    g = [b for b in gained if int(b["subject"].split("/")[1]) == page and inside(b["box"], w)]
    if any(b["cat"] in ("notehead", "rest") and BL.iou_matrix(BL.arr([b]), BL.arr([dict(box=h["box"])]))[0][0][0] >= 0.3 for b in g): return "HOST_BOX"
    if any(BL.fam(b) in ("ledger", "accidental") for b in g): return "SUPPORT_LA"
    if any(BL.fam(b) in SUPPORT for b in g): return "SUPPORT"
    if g: return "OTHER_BOX"
    l = [b for b in lost if int(b["subject"].split("/")[1]) == page and inside(b["box"], w)]
    if l: return "ONLY_LOST"
    return "NEITHER"
CELLFAM = {"slur": {"arc"}, "mark:dynamic": {"dynamic"}, "mark:fermata": {"fermata"}, "mark:clef": {"clef"}, "mark:staccato": {"articulation"}, "mark:trill": {"ornament", "articulation"}}
def cell_attr(r, gained, lost, plate):
    k = r["key"][0]; fams = CELLFAM.get(k)
    if fams is None: return "NO_DETECTOR_CLASS"
    cell = cell_of_key(r["key"])
    g = [b for b in gained if BL.fam(b) in fams and tuple(int(v) for v in b["subject"].split("/")[1:5]) == cell]
    if g: return "CELL_BOX"
    l = [b for b in lost if BL.fam(b) in fams and tuple(int(v) for v in b["subject"].split("/")[1:5]) == cell]
    return "ONLY_LOST" if l else "NEITHER"
out = {}
for plate in ("litolff", "brahms"):
    base = pickle.load(open(PKL / ("%s.base1.pkl" % plate), "rb")); Bb = base["boxes"]
    sym = {a: json.loads((WORK / ("%s.%s.symbols.json" % (plate, a))).read_text())["hosts"] for a in ["base1"] + ARMS}
    for arm in ARMS:
        Ab = pickle.load(open(PKL / ("%s.%s.pkl" % (plate, arm)), "rb"))["boxes"]
        cl = BL.classify(Ab, Bb); clr = BL.classify(Bb, Ab)
        gained = [b for b, c in zip(Ab, cl) if c[0] in ("new", "relabel", "inside") and b["cls"] not in BL.UNMATCHABLE]
        lost = [b for b, c in zip(Bb, clr) if c[0] != "same" and b["cls"] not in BL.UNMATCHABLE]
        T = collections.defaultdict(collections.Counter)
        for r in FILES[plate]:
            b, a = r["base1"], r[arm]
            k = r["key"][0]
            page = int(r["key"][1])
            arc = k in ("tie", "slur")
            if printed(r) and (b is None or b["verdict"] == "unread") and written(a):
                tag = "gain_right" if a["verdict"] == "right" else "gain_wrong"
                if k in ("pitch", "value", "rest", "tie"):
                    att = attribute(locate(sym[arm], r, a), plate, page, gained, lost, arc)
                else:
                    att = cell_attr(r, gained, lost, plate)
                T[tag][att] += 1; T[tag + "|" + k][att] += 1
            if not printed(r) and not written(b) and written(a):
                if k in ("extra",) or True:
                    att = attribute(locate(sym[arm], r, a), plate, page, gained, lost) if r["key"][5].startswith("beat") else cell_attr(r, gained, lost, plate)
                    T["extra"][att] += 1; T["extra|" + ("note_or_rest" if r["key"][5].startswith("beat") else "mark_or_arc")][att] += 1
            if printed(r) and written(b) and b["verdict"] == "right" and not (a is not None and a["verdict"] == "right" and a.get("got") == b.get("got")):
                tag = "right_lost" if (a is None or a["verdict"] == "unread") else "right_to_wrong"
                if k in ("pitch", "value", "rest", "tie"):
                    att = attribute(locate(sym["base1"], r, b), plate, page, gained, lost, arc)
                else:
                    att = cell_attr(r, gained, lost, plate)
                T[tag][att] += 1; T[tag + "|" + k][att] += 1
        out["%s.%s" % (plate, arm)] = {k: dict(v) for k, v in T.items()}
        print(plate, arm, {k: dict(v) for k, v in T.items() if "|" not in k}, file=sys.stderr, flush=True)
json.dump(out, sys.stdout, indent=1)
