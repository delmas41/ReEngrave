"""ROADMAP 2.471: Sean's 17 answered 2.101 tiles (2026-10-12) replayed on today's record, matched by PLACE (page + the subject's
page box), never by box id. READ ONLY.  python3 replay17.py REC_DVORAK REC_SCHUMANN REC_TCHAIK [OUT.json]
Sean's reading is `out/print/2.101-review/answers.json` (his words). Verdict per tile: RIGHT (today's reading is what he said),
WRONG (today's reading decides something else), GONE (nothing decided at that place: abstained / narrowed / no glyph / refused)."""
import json, sys, collections
sys.path.insert(0, ".")
from tools.omr.staged.record_io import load_record

plan = json.load(open("benchmarks/omr-held-out-2026-10/plan.json"))["tiles"]
man = json.load(open("out/print/2.101-review/manifest.json"))["tiles"]
ans = json.load(open("out/print/2.101-review/answers.json"))["tiles"]
num = {t["subject"]: t["n"] for t in man}
recs = dict(zip(("dvorak", "schumann", "tchaikovsky"), sys.argv[1:4]))
R = {}
for d, p in recs.items():
    if p != "none":
        R[d] = load_record(p)["record"]

def index(rec):
    g = {}
    for o in rec["observations"]:
        if o["quantity"] == "glyph_box":
            g[o["subject"]] = o
    ver = collections.defaultdict(list)
    for v in rec["verdicts"]:
        ver[v["subject"]].append(v)
    return g, ver
IDX = {d: index(r) for d, r in R.items()}
CELLV = {}

def near(o, box, pad):
    b = o["detail"].get("bbox_page_px")
    if not b: return False
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    return box[0] - pad <= cx <= box[2] + pad and box[1] - pad <= cy <= box[3] + pad

def describe(d, page, box, pad=18, subject=None):
    g, ver = IDX[d]
    rows = []
    for sid, o in g.items():
        if int(sid.split("/")[1]) != page or not near(o, box, pad):
            continue
        r = {"glyph": sid, "class": o["value"][0], "verdicts": {}}
        for v in ver.get(sid, []):
            if v["quantity"] in ("duration", "unboxed_ink_is_a_rest", "notehead_is_not_a_notehead", "rest_is_not_a_rest",
                                 "notehead_is_a_whole_rest", "notehead_is_an_eighth_rest"):
                r["verdicts"][v["quantity"]] = [v["outcome"], v["value"] if not isinstance(v["value"], dict) else
                                               {k: v["value"].get(k) for k in ("beats", "written", "is_rest")}, v["decider"], v["reason"]]
        rows.append(r)
    # unboxed-ink rest rows are subjects with no glyph_box observation: look them up by verdict subject
    for sid, vs in ver.items():
        if sid in g or not sid.startswith(f"glyph/{page}/"): continue
        for v in vs:
            if v["quantity"] == "unboxed_ink_is_a_rest":
                bb = (v.get("detail") or {}).get("bbox_page_px") or (v.get("detail") or {}).get("box")
                if bb and box[0]-pad <= (bb[0]+bb[2])/2 <= box[2]+pad and box[1]-pad <= (bb[1]+bb[3])/2 <= box[3]+pad:
                    rows.append({"glyph": sid, "class": "unboxed", "verdicts": {"unboxed_ink_is_a_rest": [v["outcome"], v["value"], v["decider"], v["reason"]]}})
    if subject and not any(r["glyph"] == subject for r in rows):
        # unboxed-ink rows carry no box: keep the 2.101 subject (same page/system/staff/cell cut, same ink index) as the place key
        r = {"glyph": subject, "class": "by_subject", "verdicts": {}}
        for v in ver.get(subject, []):
            if v["quantity"] in ("duration", "unboxed_ink_is_a_rest", "notehead_is_not_a_notehead", "rest_is_not_a_rest"):
                r["verdicts"][v["quantity"]] = [v["outcome"], v["value"] if not isinstance(v["value"], dict) else
                    {k: v["value"].get(k) for k in ("beats", "written", "is_rest")}, v["decider"], v["reason"]]
        if r["verdicts"]: rows.append(r)
    return rows

def dur(rows):
    out = []
    for r in rows:
        d = r["verdicts"].get("duration")
        if d and d[0] == "decided" and isinstance(d[1], dict):
            out.append((d[1].get("beats"), bool(d[1].get("is_rest"))))
        u = r["verdicts"].get("unboxed_ink_is_a_rest")
        if u and u[0] == "decided":
            out.append(("unboxed_rest" if u[1] else "unboxed_not_rest", None))
    return out

def judge(n, sean, rows):
    s = sean.lower()
    d = dur(rows)
    rests = [b for b, r in d if r is True]
    notes = [b for b, r in d if r is False]
    unb = [b for b, r in d if isinstance(b, str)]
    want = {"4 rest": 1.0, "8 rest": 0.5, "1 rest": 4.0}.get(s)
    if want is not None:
        if want in rests: return "RIGHT"
        if rests or notes: return "WRONG"
        return "GONE"
    if s.startswith("flat"):
        return "WRONG" if rests else "RIGHT"
    if s in ("4",) or s.startswith("4 (part"):
        want = 1.0
        if want in notes: return "RIGHT"
        return "WRONG" if (notes or rests) else "GONE"
    if "meter" in s or "trem" in s:
        return "WRONG" if notes else "RIGHT"
    return "?"

res = {}
for t in plan:
    if t["doc"] not in R: continue
    n = num[t["subject"]]; k = "tile_%02d" % n
    page = int(t["subject"].split("/")[1])
    rows = describe(t["doc"], page, t["box"], subject=t["subject"])
    sean = ans[k]["sean"]
    res[k] = {"doc": t["doc"], "sean": sean, "oct12_verdict": ans[k]["verdict"], "today": judge(n, sean, rows),
              "today_reading": dur(rows), "rows": rows}
c = collections.Counter(v["today"] for v in res.values())
for k in sorted(res):
    v = res[k]
    print(k, v["doc"], "| Sean:", v["sean"], "| oct12:", v["oct12_verdict"], "| TODAY:", v["today"], v["today_reading"])
print(dict(c))
if len(sys.argv) > 4:
    json.dump(res, open(sys.argv[4], "w"), indent=1, default=str)
