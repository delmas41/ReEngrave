"""2.602 r1 (read-only): join each scored word/dynamic item with what the saved reading holds at its cell:
the lean reads (direction / dynamic verdicts, direction_word and dynamic_letter rows, dynamic_is_not_a_dynamic) of d1f8983df,
and Probe W's GATHER-only rerun of the pipeline's text reader (run1.pkl: every candidate, accepted text, refused strings).
argv[1] = scratch dir holding items.json; writes joined.json there."""
import json, sys, pickle, collections
S = sys.argv[1]
B = "library/_shared-records/sample-baselines/d1f8983df4747699c96fe071a9145d10796fa6ec"
RECS = {("litolff", p): f"{B}/litolff/litolff.off.mini-record.json" for p in (2, 4, 6, 8, 9, 10)}
RECS[("litolff", 3)] = f"{B}/litolff/companion/litolff.off.mini-record.json"
RECS[("brahms", 4)] = f"{B}/brahms/brahms.off.mini-record.json"
RECS[("brahms", 1)] = f"{B}/brahms/companion/brahms.off.mini-record.json"
W = pickle.load(open("/private/tmp/claude-501/s/939606582134/scratchpad/probe-W/run1.pkl", "rb"))
Q = ("direction", "dynamic", "dynamic_letter", "direction_word", "dynamic_is_not_a_dynamic")
cells = collections.defaultdict(lambda: collections.defaultdict(list))
glyph_dyn = {}
for path in sorted(set(RECS.values())):
    plate = "litolff" if "litolff" in path else "brahms"
    d = json.load(open(path))
    for v in d["lean_reads"]:
        if v["quantity"] not in Q:
            continue
        s = v["subject"].split("/")
        if len(s) < 5:
            continue
        key = (plate, int(s[1]), int(s[2]), int(s[3]), int(s[4]))
        cells[key][v["quantity"]].append(v)
    for o in d["observations"]:
        if str(o["value"][0]).startswith("dynamic"):
            s = o["subject"].split("/")
            key = (plate, int(s[1]), int(s[2]), int(s[3]), int(s[4]))
            cells[key]["det_dynamic"].append(dict(cls=o["value"][0], score=o.get("score"), bbox=o["detail"].get("bbox_page_px"), id=o["subject"]))
    del d
items = json.load(open(S + "/items.json"))
out = []
for it in items:
    key = (it["plate"], it["page"], it["system"], it["staff"], it["cell"])
    c = cells.get(key, {})
    r = W.get((it["plate"], it["page"]))
    wrows = []
    if r:
        psf = {tuple(v): int(k) for k, v in r["local"].items()}
        ps = psf.get((it["system"], it["staff"]))
        wrows = [x for x in r["rows"] if x["staff"] == ps and x["meas"] == it["cell"]]
        wrows_n = [x for x in r["rows"] if x["staff"] == ps and abs(x["meas"] - it["cell"]) == 1]
    else:
        wrows_n = []
    def slim(v):
        return {k: v.get(k) for k in ("subject", "value", "outcome", "reason", "candidates", "score", "detail")}
    out.append(dict(it, lean={q: [slim(v) for v in c.get(q, [])] for q in Q}, det_dynamic=c.get("det_dynamic", []),
                    w_rows=wrows, w_rows_next=wrows_n))
json.dump(out, open(S + "/joined.json", "w"), default=str)
print(len(out), "items joined;", sum(1 for o in out if any(o["lean"].values())), "with lean reads at the cell")
