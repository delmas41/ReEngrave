"""real-case fixture for the join tests: the two runs' details, the page strokes (barline/vertical) and notehead boxes within 6 spaces of the junction."""
import json, gzip, sys
S = "/private/tmp/claude-501/s/939606582134/scratchpad/l2594"
CASES = [("brahms", 1, 101, 118, "a slur cut by a half note's stem: one arc"), ("litolff", 2, 8, 10, "two ties meeting at a note: two arcs"),
         ("litolff", 3, 28, 38, "two ties meeting at a note across a barline: two arcs"), ("brahms", 1, 41, 42, "two arcs meeting at a note: two arcs"),
         ("brahms", 1, 134, 147, "one slur cut where it crosses a staff line: no stem or barline between (not joined by this rule)")]
out = []
recs = {}
for pl, pg, oa, ob, what in CASES:
    if pl not in recs:
        R = json.load(open("%s/r3/stem/%s.stem.readj.record.json" % (S, pl))); recs[pl] = R.get("record", R)
    R = recs[pl]; page = "page/%d" % pg
    rows = {o["detail"].get("ordinal"): o for o in R["observations"] if o["quantity"] == "page_arc" and o["subject"] == page and o["value"] == "run"}
    a, b = rows[oa], rows[ob]
    sp = float(a["detail"]["space_page_px"])
    jx = (a["detail"]["ends"][1][0] + b["detail"]["ends"][0][0]) / 2; jy = (a["detail"]["ends"][1][1] + b["detail"]["ends"][0][1]) / 2
    def near(bb): return bb[2] > jx - 6 * sp and bb[0] < jx + 6 * sp and bb[3] > jy - 6 * sp and bb[1] < jy + 6 * sp
    strokes = [dict(o["detail"], kind=o["value"]) for o in R["observations"] if o["quantity"] == "page_stroke" and o["subject"] == page and o["value"] in ("barline", "vertical") and near(o["detail"]["bbox_page_px"])]
    heads = [o["detail"]["bbox_page_px"] for o in R["observations"] if o["quantity"] == "glyph_box" and o["subject"].startswith("glyph/%d/" % pg)
             and (o.get("detail") or {}).get("category") == "notehead" and o["detail"].get("bbox_page_px") and near(o["detail"]["bbox_page_px"])]
    out.append(dict(plate=pl, page=pg, a=dict(row=a["id"], detail=a["detail"]), b=dict(row=b["id"], detail=b["detail"]), strokes=strokes, heads=heads, what=what))
json.dump(out, gzip.open(sys.argv[1], "wt"))
print(len(out), [len(c["strokes"]) for c in out])
