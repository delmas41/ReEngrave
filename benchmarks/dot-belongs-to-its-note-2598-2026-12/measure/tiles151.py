"""2.598 B: place Sean's 2.151 tile answers (2026-10-16, out/print/2.151-review/answers.json; 31 tiles, a blue box on one head) in today's re-adjudicated page records by glyph id, and
measure the dot each dotted one carries (ink, inkgeom). The tile glyph ids are the 2026-10 ids (the 2.128 ids still name the same heads on Brahms p1: checked on Horn bar 21).
    python3 tiles151.py X(dir of litolff/brahms .extract.json) ANSWERS.json OUT.json"""
import json, sys, pathlib
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parents[2]))
import pg, inkgeom, geom_run as G
from tools.omr.staged import lane_report as L
X = pathlib.Path(sys.argv[1]); A = json.load(open(sys.argv[2]))
E = {p: G.load(X / (p + ".extract.json")) for p in ("litolff", "brahms")}
res = []
for t in A["tiles"]:
    g_ = t["glyph"]; found = []
    for plate, (d, boxes, byid, strokes, hink) in E.items():
        if g_ in boxes: found.append(plate)
    row = dict(tile=t["n"], glyph=g_, sean=t["sean"], role=t["role"], plates=found)
    for plate in found:
        d, boxes, byid, strokes, hink = E[plate]
        hb = boxes[g_]; hbox = hb["detail"]["bbox_page_px"]; pgn = int(g_.split("/")[1])
        dur = [v for v in d["verdicts"] if v["subject"] == g_ and v["quantity"] == "duration"]
        cx, cy = (hbox[0] + hbox[2]) / 2, (hbox[1] + hbox[3]) / 2
        sp = G.sp_near(strokes, pgn, cx, cy, L.PLATES[plate]["unit"])
        ds = G.dots_of(g_, d, boxes, byid)
        gimg = pg.page(plate, pgn)
        row[plate] = dict(head_class=hb["value"][0], head_box=hbox, sp=sp, now=[(v["outcome"], (v["value"] or {}).get("beats"), (v["value"] or {}).get("dots"), v["reason"]) for v in dur],
                          dots=[dict(x, ink=inkgeom.measure(gimg, hbox, x["box"], sp, hink.get(g_))) for x in ds])
    res.append(row)
pathlib.Path(sys.argv[3]).write_text(json.dumps(res, default=str))
for r in res:
    print(r["tile"], r["glyph"], r["sean"], r["plates"], {p: (r[p]["head_class"], r[p]["now"][-1:] , [(d["src"], round(d["ink"].get("gap_sp", 99), 2), round(d["ink"].get("gap_hw", 99), 2), round(d["ink"].get("dy_sp", 99), 2)) for d in r[p]["dots"]]) for p in r["plates"] if p in r})
