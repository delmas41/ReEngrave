"""2.546 step 7: for the printed pitch / value / rest things the arm writes and BASE does not, where BASE's reading first stopped.
Placed by the ARM's host (head/rest box) -> BASE head/rest box on the same ink -> that box's own verdicts in BASE's saved record.
    python3 refine.py WORK PKLDIR FILES_JSON > refine.json"""
import json, sys, pickle, pathlib, collections
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib.util
def load(name):
    spec = importlib.util.spec_from_file_location(name, str(pathlib.Path(__file__).resolve().parent / (name + ".py"))); m = importlib.util.module_from_spec(spec); return spec, m
WORK, PKL, FILES = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), json.load(open(sys.argv[3]))
sp, BL = load("boxlib"); sp.loader.exec_module(BL)
sys.argv = [sys.argv[0], str(WORK), str(PKL), sys.argv[3]]
from fractions import Fraction
def written(x): return x is not None and x["verdict"] in ("right", "wrong")
def printed(r): return r["key"][0] != "extra" and "extra" not in r["key"][5]
def cell_of_key(k): return tuple(int(v) for v in k[1:5])
def hosts_at(hosts, cell, t):
    pre = "glyph/%d/%d/%d/%d/" % cell; res = []
    for h in hosts:
        if (h.get("rg") or "").startswith(pre) and h.get("onset") is not None and t is not None:
            try:
                if Fraction(h["onset"]) == Fraction(t).limit_denominator(64): res.append(h)
            except (ValueError, ZeroDivisionError): pass
    return res
out = {}
for plate in ("litolff", "brahms"):
    rec = json.load(open(WORK / ("%s.base1.gathered.record.json" % plate)))["record"]
    V = collections.defaultdict(list)
    for v in rec["verdicts"]:
        if v["subject"].startswith("glyph/"): V[v["subject"]].append((v["quantity"], v["outcome"], json.dumps(v.get("value"))[:60], v.get("reason")))
    del rec
    Bb = [b for b in pickle.load(open(PKL / ("%s.base1.pkl" % plate), "rb"))["boxes"] if b["cls"] not in BL.UNMATCHABLE and b["cat"] in ("notehead", "rest")]
    for arm in ("xp1", "xm1", "xp2"):
        hosts_a = json.loads((WORK / ("%s.%s.symbols.json" % (plate, arm))).read_text())["hosts"]
        hosts_b = json.loads((WORK / ("%s.base1.symbols.json" % plate)).read_text())["hosts"]
        T = collections.Counter(); ex = []
        for r in FILES[plate]:
            b, a = r["base1"], r[arm]
            if not (printed(r) and (b is None or b["verdict"] == "unread") and written(a) and r["key"][0] in ("pitch", "value", "rest")): continue
            hs = hosts_at(hosts_a, cell_of_key(r["key"]), a.get("t"))
            if r["key"][0] == "pitch": hs = [h for h in hs if h.get("pitch") == a.get("got")] or hs
            if r["key"][0] == "rest": hs = [h for h in hs if h.get("kind") == "rest"] or hs
            if not hs: T["not_located"] += 1; continue
            h = hs[0]
            near = [x for x in Bb if x["subject"].split("/")[1] == str(h["page"]) and BL.iou_matrix(BL.arr([x]), BL.arr([dict(box=h["box"])]))[0][0][0] >= 0.3]
            if not near: T["1_no_head_or_rest_box_in_BASE"] += 1; continue
            if hosts_at(hosts_b, cell_of_key(r["key"]), a.get("t")): T["2_BASE_wrote_a_host_at_that_beat_but_not_this_one"] += 1; continue
            vs = [v for x in near for v in V.get(x["subject"], [])]
            why = "6_no_refusal_found_on_the_box_dropped_after_gather_or_by_export"
            for q, o, val, rs in vs:
                if q == "notehead_is_not_a_notehead" and o == "decided" and val.startswith("true"): why = "3_box_refused_as_not_a_notehead(" + str(rs).split(":")[0] + ")"; break
            else:
                for q, o, val, rs in vs:
                    if q in ("glyph_owner", "notehead_position", "pitch", "duration", "head_stem", "stem_value") and o in ("abstained", "narrowed"):
                        why = "4_box_kept_but_%s_%s(%s)" % (q, o, rs); break
            T[why] += 1
        out["%s.%s" % (plate, arm)] = dict(T)
        print(plate, arm, dict(T), file=sys.stderr, flush=True)
json.dump(out, sys.stdout, indent=1)
