"""2.546 step 4: the FILE level joined to the BOX level. From saved 2.535 arms only (no page read).
    python3 reach_files.py WORK PKLDIR FILES_JSON > reach.json
Per arm A in xp1/xm1/xp2 (each is one candidate 'second pass'; the union is BASE+A):
  * every cell (page, system, staff, cell) is CLASSED by its box sets: SUBSET (A holds a same-class box for every BASE box: union == A in that cell),
    SUPERSET-OF-A (A has nothing BASE lacks: union == BASE, nothing gained), MIXED (each has boxes the other lacks: the union is neither file), SAME.
  * every truth item in BASE-unread is placed: written / right in A; by cell class; where the first loss was in BASE (no box / box but nothing written).
  * cost: extras and wrong things written in A where BASE wrote nothing; right in BASE and not right in A.
  * a SHUFFLE control (the same-kind truth swapped between unread items) for the 'right in A' rate."""
import json, sys, pickle, pathlib, collections, random
from fractions import Fraction
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importlib.util
spec = importlib.util.spec_from_file_location("boxes_mod", str(pathlib.Path(__file__).resolve().parent / "boxlib.py"))
BL = importlib.util.module_from_spec(spec); spec.loader.exec_module(BL)
WORK, PKL, FILES = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), json.load(open(sys.argv[3]))
ARMS = ["xp1", "xm1", "xp2"]
def written(x): return x is not None and x["verdict"] in ("right", "wrong")
def printed(r): return r["key"][0] != "extra" and "extra" not in r["key"][5]
def cell_of(subject):
    s = subject.split("/"); return tuple(int(v) for v in s[1:5])
def cell_of_key(k): return tuple(int(v) for v in k[1:5])
def inflate_iou(a, b, infl=1.5):
    ax0, ay0, ax1, ay1 = a[0]-infl, a[1]-infl, a[2]+infl, a[3]+infl; bx0, by0, bx1, by1 = b[0]-infl, b[1]-infl, b[2]+infl, b[3]+infl
    iw, ih = min(ax1, bx1)-max(ax0, bx0), min(ay1, by1)-max(ay0, by0)
    if iw <= 0 or ih <= 0: return 0.0
    i = iw*ih; return i/((ax1-ax0)*(ay1-ay0)+(bx1-bx0)*(by1-by0)-i)
out = {}
shuf = random.Random(2546)
for plate in ("litolff", "brahms"):
    base = pickle.load(open(PKL / ("%s.base1.pkl" % plate), "rb"))
    Bb = base["boxes"]
    sym = {a: json.loads((WORK / ("%s.%s.symbols.json" % (plate, a))).read_text()) for a in ["base1"] + ARMS}
    rows = FILES[plate]
    for arm in ARMS:
        Ab = pickle.load(open(PKL / ("%s.%s.pkl" % (plate, arm)), "rb"))["boxes"]
        cl = BL.classify(Ab, Bb); clr = BL.classify(Bb, Ab)
        cells = collections.defaultdict(lambda: dict(gain=0, lose=0, nb=0))
        for b, c in zip(Ab, cl):
            if b["cls"] in BL.UNMATCHABLE: continue
            if c[0] != "same": cells[cell_of(b["subject"])]["gain"] += 1
        for b, c in zip(Bb, clr):
            if b["cls"] in BL.UNMATCHABLE: continue
            cells[cell_of(b["subject"])]["nb"] += 1
            if c[0] != "same": cells[cell_of(b["subject"])]["lose"] += 1
        def cclass(cell):
            c = cells.get(cell)
            if c is None: return "no_boxes"
            if c["gain"] == 0 and c["lose"] == 0: return "SAME"
            if c["lose"] == 0: return "SUBSET"          # arm holds every BASE box (+ more): union == arm
            if c["gain"] == 0: return "SUPERSET"       # BASE holds every arm box: union == BASE
            return "MIXED"
        cc = collections.Counter(cclass(c) for c in set(cells))
        # --- items
        ids = collections.defaultdict(list)
        T = dict(un_printed=0, un_w=0, un_r=0, un_wr=0, by_kind=collections.defaultdict(lambda: collections.Counter()))
        L = collections.defaultdict(lambda: collections.Counter())          # by cell class
        cost = collections.Counter()
        un_items = []
        for r in rows:
            b, a = r["base1"], r[arm]
            cell = cell_of_key(r["key"])
            k = r["key"][0]
            if printed(r) and (b is None or b["verdict"] == "unread"):
                T["un_printed"] += 1
                ck = "unread" if b else "absent"
                bk = T["by_kind"][k]; bk["n"] += 1; bk[ck] += 1
                cls_ = cclass(cell)
                L[cls_]["unwritten"] += 1
                if written(a):
                    bk["w"] += 1; T["un_w"] += 1; L[cls_]["w"] += 1
                    if a["verdict"] == "right": bk["r"] += 1; T["un_r"] += 1; L[cls_]["r"] += 1
                    else: T["un_wr"] += 1; L[cls_]["wrong"] += 1
                    if a.get("flag") == "blue": bk["w_blue"] += 1
                un_items.append((r, cls_))
            if not printed(r) and not written(b) and written(a):
                cost["extra_gained"] += 1; cost["extra_gained_" + cclass(cell)] += 1
                if a.get("flag") == "blue": cost["extra_gained_blue"] += 1
            if printed(r) and written(b) and b["verdict"] == "right":
                cost["base_right"] += 1
                if a is None or a["verdict"] == "unread": cost["right_lost_unread"] += 1; cost["right_lost_unread_" + cclass(cell)] += 1
                elif a["verdict"] == "wrong": cost["right_to_wrong"] += 1; cost["right_to_wrong_" + cclass(cell)] += 1
                elif a.get("got") != b.get("got"): cost["right_changed"] += 1
                elif (a.get("flag") == "blue") != (b.get("flag") == "blue"): cost["right_flag_flip"] += 1
            if printed(r) and written(b) and b["verdict"] == "wrong" and a is not None and a["verdict"] == "right":
                cost["wrong_to_right"] += 1
            if printed(r) and (b is None or b["verdict"] == "unread") and written(a) and a["verdict"] == "wrong":
                cost["printed_gained_wrong"] += 1; cost["printed_gained_wrong_" + cclass(cell)] += 1
            if printed(r) and written(b) and b["verdict"] == "wrong" and (a is None or a["verdict"] == "unread"):
                cost["wrong_lost"] += 1
        # --- first loss in BASE for the unwritten things A writes (note / rest hosts only)
        first = collections.Counter()
        hosts_a, hosts_b = sym[arm]["hosts"], sym["base1"]["hosts"]
        def hosts_at(hosts, cell, t):
            pre = "glyph/%d/%d/%d/%d/" % cell
            res = []
            for h in hosts:
                if (h.get("rg") or "").startswith(pre) and h.get("onset") is not None and t is not None:
                    try:
                        if Fraction(h["onset"]) == Fraction(t).limit_denominator(64): res.append(h)
                    except (ValueError, ZeroDivisionError): pass
            return res
        Bn = [b for b in Bb if b["cls"] not in BL.UNMATCHABLE and b["cat"] in ("notehead", "rest")]
        for r, cls_ in un_items:
            a = r[arm]
            if not written(a) or r["key"][0] not in ("pitch", "value", "rest"): continue
            hs = hosts_at(hosts_a, cell_of_key(r["key"]), a.get("t"))
            if r["key"][0] == "pitch": hs = [h for h in hs if h.get("pitch") == a.get("got")] or hs
            if not hs: first["no_host_located"] += 1; continue
            h = hs[0]
            near = [b for b in Bn if b["subject"].split("/")[1] == str(h["page"]) and inflate_iou(b["box"], h["box"]) >= 0.3]
            hb = hosts_at(hosts_b, cell_of_key(r["key"]), a.get("t"))
            if not near: first["BASE_no_head_or_rest_box_there"] += 1
            elif hb: first["BASE_box_there_and_a_host_at_that_beat_written_differently"] += 1
            else: first["BASE_box_there_no_host_written_at_that_beat"] += 1
        # --- right-rate shuffle control: swap the TRUTH between unread items of one kind, score A's written value against it
        ctrl = {}
        for kind in ("pitch", "value", "rest", "tie"):
            its = [r for r, _ in un_items if r["key"][0] == kind and written(r[arm])]
            if len(its) < 5: continue
            truths = [r[arm]["truth"] for r in its]; gots = [r[arm]["got"] for r in its]
            real = sum(1 for t, g in zip(truths, gots) if t == g) / len(its)
            sh = []
            for _ in range(1000):
                tt = truths[:]; shuf.shuffle(tt); sh.append(sum(1 for t, g in zip(tt, gots) if t == g) / len(its))
            sh.sort()
            ctrl[kind] = dict(n=len(its), real=round(real, 3), shuffled_mean=round(sum(sh)/1000, 3), p95=round(sh[949], 3), max=round(sh[-1], 3), n_ge_real=sum(1 for s in sh if s >= real))
        out["%s.%s" % (plate, arm)] = dict(cells=dict(cc), unread=dict(un_printed=T["un_printed"], written=T["un_w"], right=T["un_r"], wrong=T["un_wr"]),
            by_kind={k: dict(v) for k, v in T["by_kind"].items()}, by_cell_class={k: dict(v) for k, v in L.items()}, cost=dict(cost), first_loss=dict(first), ctrl=ctrl)
        print(plate, arm, json.dumps(out["%s.%s" % (plate, arm)])[:900], file=sys.stderr, flush=True)
json.dump(out, sys.stdout, indent=1)
